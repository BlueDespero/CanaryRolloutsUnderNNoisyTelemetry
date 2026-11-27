"""Decision D76 items 1 and 3a on the IBM incidents (T2; post hoc, docs/plans/d76-analyses.md).

Subcommands:

- ``replay``: for each (drift, incident), every filter (full view: errors and latency)
  over every data centre and both segment sets, by one trace per segment. Rows for
  SARSOP's alarm go to results/<cal>/d76_ibm_runs.csv; rows for every P(bad) threshold
  (item 3a, six filters, 40 thresholds) to d76_ibm_dial_runs.csv. At the fitted drift
  the SPRT and CUSUM grids (as the D68 curves, but with the headline calibration's
  rules) are replayed too, into d76_ibm_grid_runs.csv. Checkpointed per job.
- ``summary``: each filter against V0's tuned rules and against its symbol version (D68
  rule, bootstrap over incidents, seed 77) -> d76_ibm_{summary,decisions}.csv; the dial
  at 0.5, 1 and 2 false alarms per 100 calm windows -> d76_ibm_dial.csv.

The symbol filters must reproduce V0 (static), E1 (onset) and D75 #3 (offset+onset).

Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/d76_ibm.py replay|summary
"""

from __future__ import annotations

import argparse
import itertools
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import d76_solve as ds
import numpy as np
import offset_onset as oo
import onset_model as om1
import pandas as pd
from cache_io import atomic_write, tag
from cusum import GRID as CUSUM_GRID
from cusum import label as cusum_label
from d76_real import MODELS, MODES, THETAS
from fair_tests import (
    AFTER,
    DATA,
    REPS,
    STAGE,
    WARMUP,
    _rates,
    _verdict,
    frames,
    main_solution,
    utc,
)
from offset_model import OFFSETS
from run_iter2 import CAL_RESULTS, CALIBRATION, MAIN_DRIFTS

from canary import experiment as ex
from canary import replay
from canary.policies import AlphaVectorPolicy, CusumPolicy
from canary.rawfilter import RawAlphaPolicy

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "d76_ibm"
SEED_D76 = 77
Q = 0.002
FILTERS = tuple(f"{m} / {mode}" for m in MODELS for mode in MODES) + ("fine static / symbols", "fine onset / symbols")
DIAL = tuple(f"{m} / {mode}" for m in MODELS for mode in ("symbols", "raw"))
BUDGETS = (0.5, 1.0, 2.0)




def model_setup(model: str, drift: float):
    """(replayer, alpha vectors, offsets) in the full view."""
    sol = main_solution(drift)
    sp = sol.sarsop_params
    if model == "static":
        return replay.Replayer(sp, STAGE), sol.sarsop.policy, (0.0,)
    if model == "onset":
        return om1.OnsetReplayer(sp, STAGE, Q), om1.onset_policy("headline", drift, Q)["policy"], (0.0,)
    if model == "offset+onset":
        return oo.OffsetOnsetReplayer(sp, STAGE), oo.solved(drift)["policy"], OFFSETS
    if model == "fine static":
        return replay.Replayer(ds.fine_params(drift), STAGE), ds.solved("fine static", drift, "full")["policy"], (0.0,)
    if model == "fine onset":
        return (om1.OnsetReplayer(ds.fine_params(drift), STAGE, Q), ds.solved("fine onset", drift, "full")["policy"],
                (0.0,))
    raise ValueError(model)


def segments(number):
    anom = pd.read_csv(DATA / "ibm" / "anomaly_windows.csv")
    a = anom[anom.number == number].iloc[0]
    start, end = utc(a.anomaly_start), utc(a.anomaly_end)
    for dc, f in frames().items():
        for seg_name, t0 in (("preregistered", start - WARMUP), ("post hoc: from start", start)):
            seg = f[(f.time >= t0) & (f.time < end + AFTER)].reset_index(drop=True)
            if len(seg) >= 2:
                yield dc, seg_name, seg, start


def outcome(times, idx, start) -> dict:
    t_alarm = replay.first_alarm_times(times, idx)
    after = t_alarm is not None and t_alarm > start
    pre = int((times < start).sum())
    return {"alarm_time": t_alarm, "false_alarm": t_alarm is not None and not after, "detected": after,
            "pre_windows_observed": pre if t_alarm is None or after else int((times < t_alarm).sum()),
            "delay_min": (t_alarm - start) / 60 if after else np.nan}


def job_tag(drift: float, model: str) -> str:
    """Fingerprint of everything a cached job depends on: calibration, policy, thresholds, version."""
    if model == "grid":
        return tag(CALIBRATION, main_solution(drift).params, ex.GRID["B6 SPRT"], CUSUM_GRID, "v1")
    _, alphas, offsets = model_setup(model, drift)
    return tag(CALIBRATION, alphas, offsets, tuple(THETAS), "v1")


def _job(job) -> tuple[list, list, list]:
    """One (drift, model) over every incident: the replayer's calibrated models are built once per bin."""
    drift, model = job
    path = CACHE / f"{drift:g}_{model.replace(' ', '_').replace('+', '-')}_{job_tag(drift, model)}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    numbers = pd.read_csv(DATA / "ibm" / "anomaly_windows.csv").number.tolist()
    runs, dial, grid = [], [], []
    if model == "grid":
        base = replay.Replayer(main_solution(drift).params, STAGE)
        pols = [(p.name, "SPRT", p) for _, p in ex.configurations(ex.GRID["B6 SPRT"])]
        pols += [(cusum_label(h, b, c), "CUSUM", CusumPolicy(h=h, bake=b, clear=c, name=cusum_label(h, b, c)))
                 for h, b, c in itertools.product(*CUSUM_GRID.values())]
        for number in numbers:
            for dc, seg_name, seg, start in segments(number):
                if seg_name != "preregistered":
                    continue
                for name, fam, pol in pols:
                    grid.append({"main_drift": drift, "variant": seg_name, "incident": number, "data_centre": dc,
                                 "windows": len(seg), "policy": name, "kind": fam,
                                 **outcome(seg.time.to_numpy(), base.run(pol, seg), start)})
    else:
        rep, alphas, offsets = model_setup(model, drift)
        modes = MODES if model in MODELS else {"symbols": None}
        for number in numbers:
            for dc, seg_name, seg, start in segments(number):
                times = seg.time.to_numpy()
                key = {"main_drift": drift, "variant": seg_name, "incident": number, "data_centre": dc,
                       "windows": len(seg)}
                for mode, tail in modes.items():
                    filt = f"{model} / {mode}"
                    pol = (AlphaVectorPolicy(alphas, name=filt) if tail is None
                           else RawAlphaPolicy(alphas, name=filt, view="full", offsets=offsets, tail=tail))
                    pb, rb = rep.trace(pol, seg)
                    runs.append({**key, "policy": filt, "kind": "SARSOP",
                                 **outcome(times, replay.first_true(rb), start)})
                    if filt in DIAL and seg_name == "preregistered":
                        for th in THETAS:
                            dial.append({**key, "policy": f"{filt} P(bad) > {th:.4g}", "kind": f"dial {filt}",
                                         **outcome(times, replay.first_true(pb > th), start)})
            print(f"  {model} drift {drift:g}: incident {number} done", flush=True)
    out = (runs, dial, grid)
    atomic_write(path, out)
    return out


def cmd_replay() -> None:
    models = (*MODELS, "fine static", "fine onset")
    jobs = [(MAIN_DRIFTS[0], "grid")] + [(d, m) for m in models for d in MAIN_DRIFTS]
    runs, dial, grid = [], [], []
    with ProcessPoolExecutor(min(3, os.cpu_count() or 1)) as pool:
        futs = {pool.submit(_job, j): j for j in jobs}
        for f in as_completed(futs):
            r, d, g = f.result()
            runs += r
            dial += d
            grid += g
            print(f"job {futs[f]} done", flush=True)
    keys = ["main_drift", "policy", "incident", "data_centre", "variant"]  # job order varies: sort for stable files
    runs, dial, grid = (pd.DataFrame(x).sort_values(keys, kind="stable") for x in (runs, dial, grid))
    runs.to_csv(CAL_RESULTS / "d76_ibm_runs.csv", index=False, float_format="%.6g")
    dial.to_csv(CAL_RESULTS / "d76_ibm_dial_runs.csv", index=False, float_format="%.6g")
    grid.to_csv(CAL_RESULTS / "d76_ibm_grid_runs.csv", index=False, float_format="%.6g")
    check(runs)


def check(runs: pd.DataFrame) -> None:
    refs = (("static / symbols", "ibm_incidents_runs.csv", lambda r: r.policy == "SARSOP"),
            ("onset / symbols", "onset_ibm_runs.csv", lambda r: r.fair_variant == "E1 headline q 0.002"),
            ("offset+onset / symbols", "offset_onset_ibm_runs.csv", lambda r: r.policy == "SARSOP-offset-onset"))
    keys = ["main_drift", "variant", "incident", "data_centre"]
    for filt, file, sel in refs:
        reg = pd.read_csv(CAL_RESULTS / file)
        reg = reg[sel(reg)]
        m = runs[runs.policy == filt].merge(reg, on=keys, suffixes=("", "_reg"))
        diff = (m.detected != m.detected_reg) | (m.false_alarm != m.false_alarm_reg)
        print(f"check {filt}: {len(m)} of {(runs.policy == filt).sum()} rows matched, {int(diff.sum())} differ")
        if diff.any() or len(m) == 0 or len(m) != (runs.policy == filt).sum():
            raise SystemExit(f"check failed for {filt}")


def boot_rates(g: pd.DataFrame, draws) -> dict:
    by = {p: dict(tuple(gp.groupby("incident"))) for p, gp in g.groupby("policy")}
    return {p: np.array([_rates(pd.concat([by[p][i] for i in d if i in by[p]])) for d in draws]) for p in by}


def contrast(bs, br, s_point, r_point) -> dict:
    d_lo, d_hi = np.nanquantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
    f_lo, f_hi = np.nanquantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
    ddet, dfa = s_point[0] - r_point[0], s_point[1] - r_point[1]
    if np.isnan(dfa):
        verdict = "SARSOP better" if d_lo > 0 else "rule better" if d_hi < 0 else "no clear difference"
    else:
        verdict = _verdict(d_lo, d_hi, f_lo, f_hi, ddet, dfa)
    return {"detected_diff": ddet, "detected_diff_lo": d_lo, "detected_diff_hi": d_hi, "fa_diff": dfa,
            "fa_diff_lo": f_lo, "fa_diff_hi": f_hi, "verdict": verdict}


def cmd_summary() -> None:
    runs = pd.read_csv(CAL_RESULTS / "d76_ibm_runs.csv")
    v0 = pd.read_csv(CAL_RESULTS / "ibm_incidents_runs.csv")
    rng = np.random.default_rng(SEED_D76)
    summary, decisions = [], []
    for drift in MAIN_DRIFTS:
        g = pd.concat([runs[np.isclose(runs.main_drift, drift)],
                       v0[np.isclose(v0.main_drift, drift) & (v0.kind == "tuned")]])
        for seg, gs in g.groupby("variant"):
            incidents = gs.incident.unique()
            draws = [rng.choice(incidents, len(incidents)) for _ in range(REPS)]
            bs = boot_rates(gs, draws)
            pts = {p: _rates(gp) for p, gp in gs.groupby("policy")}
            for p in pts:
                summary.append({"main_drift": drift, "segments": seg, "policy": p, "detected_share": pts[p][0],
                                "false_alarms_per_100_calm": pts[p][1]})
            for filt in FILTERS:
                model, mode = filt.split(" / ")
                others = [p for p in pts if p in set(v0.policy)]
                if mode != "symbols":
                    others.append(f"{model} / symbols")
                if filt == "offset+onset / symbols":
                    others.append("onset / symbols")
                if model.startswith("fine"):
                    others.append(f"{model.split()[1]} / symbols")
                for r in others:
                    decisions.append({"main_drift": drift, "segments": seg, "filter": filt, "rule": r,
                                      **contrast(bs[filt], bs[r], pts[filt], pts[r])})
    s, dec = pd.DataFrame(summary), pd.DataFrame(decisions)
    s.to_csv(CAL_RESULTS / "d76_ibm_summary.csv", index=False, float_format="%.4g")
    dec.to_csv(CAL_RESULTS / "d76_ibm_decisions.csv", index=False, float_format="%.4g")
    for (drift, seg), g in dec.groupby(["main_drift", "segments"]):
        print(f"\n=== drift {drift:g}, {seg} ===")
        for filt in FILTERS:
            me = s[np.isclose(s.main_drift, drift) & (s.segments == seg) & (s.policy == filt)].iloc[0]
            gd = g[(g["filter"] == filt)]
            c = gd[gd.rule.isin(set(v0.policy))].verdict.value_counts()
            line = (f"  {filt:<24} {me.detected_share:6.1%}, {me.false_alarms_per_100_calm:5.2f}/100 calm: better than "
                    f"{c.get('SARSOP better', 0)}, rule better {c.get('rule better', 0)}, tie {c.get('no clear difference', 0)}")
            for r in gd[~gd.rule.isin(set(v0.policy))].itertuples():
                line += (f"; minus {r.rule}: {r.detected_diff:+.3f} [{r.detected_diff_lo:+.3f}, {r.detected_diff_hi:+.3f}]"
                         f" / {r.fa_diff:+.2f} [{r.fa_diff_lo:+.2f}, {r.fa_diff_hi:+.2f}] {r.verdict}")
            print(line)
    dial_summary(rng)


def dial_summary(rng) -> None:
    """Item 3a on IBM: each family's best setting within each budget, against the SPRT and CUSUM grids."""
    g = pd.concat([pd.read_csv(CAL_RESULTS / "d76_ibm_dial_runs.csv"), pd.read_csv(CAL_RESULTS / "d76_ibm_grid_runs.csv")])
    g = g[np.isclose(g.main_drift, MAIN_DRIFTS[0]) & (g.variant == "preregistered")]
    pts = pd.DataFrame([{"family": k, "policy": p, **dict(zip(("detected", "fa"), _rates(gp)))}
                        for (k, p), gp in g.groupby(["kind", "policy"])])
    incidents = g.incident.unique()
    draws = [rng.choice(incidents, len(incidents)) for _ in range(REPS)]
    rows = []
    for budget in BUDGETS:
        ok = pts[pts.fa <= budget]
        best = {f: ok[ok.family == f].sort_values(["detected", "fa"], ascending=[False, True]).iloc[0]
                for f in pts.family.unique() if (ok.family == f).any()}
        bs = boot_rates(g[g.policy.isin([b.policy for b in best.values()])], draws)
        for f in (f"dial {x}" for x in DIAL):
            for r in ("SPRT", "CUSUM"):
                row = {"budget": budget, "family": f, "rule_family": r}
                if f not in best or r not in best:
                    row["verdict"] = "no setting within the budget"
                else:
                    s_, r_ = best[f], best[r]
                    row.update(setting=s_.policy, detected=s_.detected, fa=s_.fa, rule=r_.policy,
                               rule_detected=r_.detected, rule_fa=r_.fa,
                               **contrast(bs[s_.policy], bs[r_.policy], (s_.detected, s_.fa), (r_.detected, r_.fa)))
                rows.append(row)
                print(f"budget {budget:g} {f:<26} vs {r}: " + (row["verdict"] if "setting" not in row else
                      f"{row['detected']:.3f}/{row['fa']:.2f} vs {row['rule_detected']:.3f}/{row['rule_fa']:.2f}: "
                      f"detection {row['detected_diff']:+.3f} [{row['detected_diff_lo']:+.3f}, {row['detected_diff_hi']:+.3f}] "
                      f"{row['verdict']}"))
    pts.to_csv(CAL_RESULTS / "d76_ibm_dial_points.csv", index=False, float_format="%.4g")
    pd.DataFrame(rows).to_csv(CAL_RESULTS / "d76_ibm_dial.csv", index=False, float_format="%.4g")


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    commands = {"replay": cmd_replay, "summary": cmd_summary}
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
