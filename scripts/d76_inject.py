"""Decision D76 item 4: known regressions injected into real calm series (post hoc, docs/plans/d76-analyses.md).

**Calm series:** the windows before the change point of every T6, T6b, T6h and T8 case
(both classes) with at least ``MIN_CALM`` such windows, at the fitted drift.

**Injection:** from a start window u, drawn once per series uniformly from window 12 to
the series' length minus 6 (seed 78), add ln(1 + d) to the log-latency shift, for each d
in ``SIZES``. The windows before u are untouched, so an alarm before u is the same for
every d: it is a false alarm. Detection is an alarm after a window at or after u; the delay
is the number of injected windows seen when the alarm comes.

**Methods** (latency-only view, fitted drift):
- the D76 filters (static, onset and offset+onset SARSOP with symbols and raw numbers,
  the Student-t check, and the fine alphabet), each acting with SARSOP's alpha vectors;
- the dial: P(bad) > theta for the six filters of item 3, 40 thresholds;
- the SPRT and CUSUM grids (as D74 part C) and the GLR grid (as D75 #5);
- T6's tuned rules (the registered latency-corrected set).

**Analysis:** each family's most sensitive setting whose false-alarm share is within
``BUDGET`` (selected on the untouched windows only, ties to higher mean detection);
detection and median delay at each d; paired bootstrap over series (2,000, seed 77) for
the differences between families at each d.

Writes results/<cal>/d76_inject_{points,selected,contrasts}.csv; raw outcomes are
cached in .cache/d76_inject/.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/d76_inject.py
"""

from __future__ import annotations

import itertools
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import latency_only as lo
import numpy as np
import pandas as pd
from cache_io import atomic_write, tag
from cusum import GRID as CUSUM_GRID
from cusum import label as cusum_label
from d75_curves import GLR_GRID
from d75_stats import glr_latency
from d76_real import DIAL_FILTERS, FILTERS, THETAS, setup
from evidence_audit import segments
from fair_tests import REPS, STAGE, _verdict, main_solution
from kayenta_benchmark import policies as t6_policies
from run_iter2 import CAL_RESULTS, CALIBRATION, MAIN_DRIFTS

from canary import experiment as ex
from canary import real_windows as rw
from canary import replay
from canary.policies import CusumPolicy

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "d76_inject"
D0 = MAIN_DRIFTS[0]
SIZES = (0.0, 0.02, 0.05, 0.10, 0.20)
MIN_CALM, FIRST_U, TAIL = 24, 12, 6
SEED_U, SEED_BOOT = 78, 77
BUDGET = 0.10
BUDGETS = (0.10, 0.15, 0.20)  # 0.10 pre-registered; 0.15 and 0.20 added after the first run (plan addendum)
CHUNKS = 3


def calm_series() -> list[tuple[str, pd.DataFrame, int]]:
    """(series id, calm windows, injection start u) for every usable case, u drawn with seed 78."""
    rng = np.random.default_rng(SEED_U)
    out = []
    for test in ("t6", "t6b", "t6h", "t8"):
        for sid, _, t0, w in segments(test, D0):
            calm = w[w.time < t0].reset_index(drop=True)
            if len(calm) >= MIN_CALM:
                out.append((sid if test != "t8" else f"t8-{sid}", calm,
                            int(rng.integers(FIRST_U, len(calm) - TAIL + 1))))
    return out


def injected(w: pd.DataFrame, u: int, d: float) -> pd.DataFrame:
    w = w.copy()
    w.loc[u:, "latency_shift"] = w.latency_shift.to_numpy()[u:] + np.log1p(d)
    return w


def rule_policies() -> list[tuple[str, str, object, object]]:
    """(name, family, policy, replayer): the SPRT and CUSUM grids and T6's tuned rules (latency-corrected)."""
    sol = main_solution(D0)
    base = lo.LatencyReplayer(sol.params, STAGE)
    out = [(p.name, "SPRT", p, base) for _, p in ex.configurations(ex.GRID["B6 SPRT"])]
    out += [(cusum_label(h, b, c), "CUSUM", CusumPolicy(h=h, bake=b, clear=c, name=cusum_label(h, b, c)), base)
            for h, b, c in itertools.product(*CUSUM_GRID.values())]
    _, corrected = lo.corrected_policies(D0)
    _, original = t6_policies(D0)
    names = {n for n, *_ in corrected}
    tuned = [p for p in corrected + [p for p in original if p[0] not in names] if p[1] == "tuned"]
    out += [(f"tuned {n}", "tuned rules", p, r) for n, _, p, r in tuned]
    return out


def _chunk(i: int) -> dict:
    filters = {f: setup(f, "latency", D0) for f in FILTERS}
    key = tag(CALIBRATION, *(p.alphas for _, p in filters.values()), SIZES, MIN_CALM, FIRST_U, TAIL, SEED_U,
              tuple(THETAS), tuple(GLR_GRID), CHUNKS, "v1")
    path = CACHE / f"chunk{i}_{key}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    series = calm_series()[i::CHUNKS]
    rules = rule_policies()
    out: dict[str, np.ndarray] = {}

    def put(name, j, k, idx):
        if name not in out:
            out[name] = np.full((len(series), len(SIZES)), -2, dtype=int)
        out[name][j, k] = -2 if idx is None else idx

    for j, (_, calm, u) in enumerate(series):
        for k, d in enumerate(SIZES):
            w = injected(calm, u, d)
            for f, (rep, pol) in filters.items():
                pb, rb = rep.trace(pol, w)
                put(f"SARSOP {f}", j, k, replay.first_true(rb))
                if f in DIAL_FILTERS:
                    for th in THETAS:
                        put(f"dial {f} > {th:.4g}", j, k, replay.first_true(pb > th))
            rep = filters["static / symbols"][0]
            n_bin, r_bin = rw.bins(w)
            params, _ = rep.calibrated(int(n_bin[0]), float(r_bin[0]))
            se = params.telemetry.latency_se(params.telemetry.n_requests(rep.share))
            g = glr_latency(w.latency_shift.to_numpy() / se)
            for h in GLR_GRID:
                hit = np.flatnonzero(g >= h)
                put(f"GLR > {h:.4g}", j, k, int(hit[0]) if len(hit) else None)
            for name, _, pol, rep in rules:
                put(name, j, k, rep.run(pol, w))
        print(f"chunk {i}: series {j + 1} of {len(series)}", flush=True)
    res = {"ids": [s[0] for s in series], "u": np.array([s[2] for s in series]),
           "n": np.array([len(s[1]) for s in series]), "idx": out}
    atomic_write(path, res)
    return res


def family_of(name: str, rule_family: dict[str, str]) -> str:
    if name in rule_family:
        return rule_family[name] if rule_family[name] != "tuned rules" else name
    if name.startswith("dial "):
        return "dial " + name[5:].rsplit(" > ", 1)[0]
    return "GLR" if name.startswith("GLR") else name  # each SARSOP filter is its own (fixed) family


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    with ProcessPoolExecutor(CHUNKS) as pool:
        parts = list(pool.map(_chunk, range(CHUNKS)))
    ids = [i for p in parts for i in p["ids"]]
    u = np.concatenate([p["u"] for p in parts])
    names = list(parts[0]["idx"])
    idx = {m: np.concatenate([p["idx"][m] for p in parts]) for m in names}
    rule_family = {n: f for n, f, *_ in rule_policies()}
    fams = {m: family_of(m, rule_family) for m in names}
    fa = {m: ((idx[m][:, 0] >= -1) & (idx[m][:, 0] < u[:, None].ravel())) for m in names}
    det = {m: (idx[m] >= u[:, None]) & ~fa[m][:, None] for m in names}  # (series, size)
    delay = {m: np.where(det[m], idx[m] - u[:, None] + 1, np.nan) for m in names}
    print(f"{len(ids)} calm series ({pd.Series([i.split('-')[0] for i in ids]).value_counts().to_dict()}); "
          f"median length {np.median([p for q in parts for p in q['n']]):.0f}, median u {np.median(u):.0f}")
    points = pd.DataFrame([{"method": m, "family": fams[m], "false_alarm_share": fa[m].mean(),
                            **{f"detected_{s:g}": det[m][:, k].mean() for k, s in enumerate(SIZES)},
                            **{f"median_delay_{s:g}": np.nanmedian(delay[m][:, k]) if det[m][:, k].any() else np.nan
                               for k, s in enumerate(SIZES)}} for m in names])
    points.to_csv(CAL_RESULTS / "d76_inject_points.csv", index=False, float_format="%.4g")
    rng = np.random.default_rng(SEED_BOOT)
    draws = rng.integers(0, len(ids), size=(REPS, len(ids)))
    sel_rows, rows = [], []
    for budget in BUDGETS:
        # Selection: within each family, the most sensitive setting whose false-alarm share is within the budget.
        selected = {}
        for f, g in points.groupby("family"):
            ok = g[g.false_alarm_share <= budget + 1e-12]
            if len(ok):
                mean_det = ok[[f"detected_{s:g}" for s in SIZES[1:]]].mean(axis=1)
                selected[f] = ok.assign(m=mean_det).sort_values(["false_alarm_share", "m", "method"],
                                                                ascending=[False, False, True]).iloc[0].method
        sel = points[points.method.isin(selected.values())].sort_values("family").assign(budget=budget)
        sel_rows.append(sel)
        print(f"\nselected within a {budget:.0%} false-alarm share (detected share at each injected size):")
        for r in sel.itertuples():
            row = points.set_index("method").loc[r.method]
            print(f"  {r.family[:44]:<44} {r.method[-28:]:<28} false alarms {r.false_alarm_share:5.1%}  "
                  + "  ".join(f"{s:g}: {row[f'detected_{s:g}']:5.1%}" for s in SIZES[1:]))
        pairs = [(f"dial {a}", b) for a in DIAL_FILTERS for b in ("SPRT", "CUSUM", "GLR")]
        pairs += [(f"dial {m} / raw", f"dial {m} / symbols") for m in ("static", "onset", "offset+onset")]
        if budget == BUDGET:  # the fixed SARSOP policies do not depend on the budget
            pairs += [(f"SARSOP {m} / {v}", f"SARSOP {m} / symbols") for m in ("static", "onset", "offset+onset")
                      for v in ("raw", "raw t3")]
        for a, b in pairs:
            ma = a if a.startswith("SARSOP") else selected.get(a)
            mb = b if b.startswith("SARSOP") else selected.get(b)
            if ma is None or mb is None:
                continue
            for k, s in enumerate(SIZES[1:], start=1):
                dd = det[ma][:, k].astype(float) - det[mb][:, k].astype(float)
                df = fa[ma].astype(float) - fa[mb].astype(float)
                bd, bf = dd[draws].mean(axis=1), df[draws].mean(axis=1)
                d_lo, d_hi = np.quantile(bd, [0.025, 0.975])
                f_lo, f_hi = np.quantile(bf, [0.025, 0.975])
                rows.append({"budget": budget, "a": a, "b": b, "setting_a": ma, "setting_b": mb, "size": s,
                             "detected_diff": dd.mean(), "detected_diff_lo": d_lo, "detected_diff_hi": d_hi,
                             "fa_diff": df.mean(), "fa_diff_lo": f_lo, "fa_diff_hi": f_hi,
                             "verdict": _verdict(d_lo, d_hi, f_lo, f_hi, dd.mean(), df.mean())})
    pd.concat(sel_rows).to_csv(CAL_RESULTS / "d76_inject_selected.csv", index=False, float_format="%.4g")
    con = pd.DataFrame(rows)
    con.to_csv(CAL_RESULTS / "d76_inject_contrasts.csv", index=False, float_format="%.4g")
    print("\ncontrasts (a minus b; detection at each size, false-alarm share):")
    for r in con.itertuples():
        print(f"  {r.budget:.0%} {r.a:<29} - {r.b:<29} d {r.size:4.0%}: detection {r.detected_diff:+.3f} "
              f"[{r.detected_diff_lo:+.3f}, {r.detected_diff_hi:+.3f}], false alarms {r.fa_diff:+.3f} "
              f"[{r.fa_diff_lo:+.3f}, {r.fa_diff_hi:+.3f}]  {r.verdict}")


if __name__ == "__main__":
    main()
