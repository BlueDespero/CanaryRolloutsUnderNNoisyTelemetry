"""Decision D83 (post hoc): a per-series calibrated drift on the real Mozilla alerts.

Plan fixed in docs/decisions.md (D83) before any run. Each Mozilla case (T6, T6b, T6h; latency
only) gets its own drift: tau_hat = 1.4826 x the median absolute deviation of its pre-alert
latency shifts (fewer than 5 pre-alert windows: the fitted 0.0344), snapped to the grid TAUS.
Per grid value, SARSOP is re-solved on the latency-only headline model with that drift (900 s,
cached in .cache/calibrated/), and the rules read the default-alphabet latency-only model with
that drift. Analyses:

(a) as solved: calibrated SARSOP against the calibrated tuned SPRT and CUSUM, and against the
    uncalibrated tuned SPRT (D68 verdict, D74 pooling) on T6+T6b and on T6h;
(b) held-out matched budgets (the D77 protocol of heldout_budget.py) with three calibrated
    families added: a dial on calibrated SARSOP's P(bad), the calibrated SPRT grid and the
    calibrated CUSUM grid; selection on T6+T6b, scored on T6h, budgets 10% and 15%.

The SPRT and CUSUM grids are replayed from each case's per-window log likelihood ratios with the
replay's exact rules (``sprt_alarm``, ``cusum_alarm``; checked against ``Replayer.run`` by
``--check``), so 272 settings cost one pass over the windows.

Writes results/<cal>/calibrated_{cases,runs,asolved,budget_points,budget_decisions}.csv.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/calibrated_real.py [solve|run|analyse|check]
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import cache
from pathlib import Path

import d75_curves
import d75_stats
import numpy as np
import pandas as pd
from cusum import GRID as CUSUM_GRID
from cusum import label as cusum_label
from d76_real import THETAS, dial_rows, t6h_grid_rows
from evidence_audit import _llrs, segments
from fair_tests import REPS, STAGE, _verdict, main_solution
from heldout_budget import as_solved, glr
from latency_only import LatencyReplayer
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS

from canary import experiment as ex
from canary.models import canary as cm
from canary.models.latency_only import latency_only
from canary.policies import AlphaVectorPolicy, CusumPolicy, SprtPolicy

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "calibrated"
D0 = MAIN_DRIFTS[0]
TAUS = (0.0086, 0.0172, 0.0344, 0.0688, 0.1376, 0.2752)
TESTS = ("t6", "t6b", "t6h")
BUDGETS, BOOT_REPS, BOOT_SEED = (0.10, 0.15), 2000, 83
# model (SARSOP-based) families; everything else is a rule family (code review, 3 Dec)
MODEL_FAMILIES = ("dial static / symbols", "SARSOP static", "calibrated SARSOP", "dial calibrated SARSOP")


def tuned_cusum_name(drift: float = D0) -> str:
    """The tuned CUSUM setting from cusum_tuned.json, written by the 'cusum' step before any post hoc step."""
    c = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{drift:g}"]
    return c["name"]


def tau_hat(w: pd.DataFrame, t0: float) -> float:
    pre = w.latency_shift[w.time < t0].to_numpy()
    if len(pre) < 5:
        return D0
    return float(1.4826 * np.median(np.abs(pre - np.median(pre))))


def snap(t: float) -> float:
    return TAUS[int(np.argmin(np.abs(np.log(TAUS) - np.log(max(t, 1e-9)))))]


def with_tau(params: cm.CanaryParams, tau: float) -> cm.CanaryParams:
    return replace(params, telemetry=replace(params.telemetry, latency_drift=tau))


@cache
def solve_tau(tau: float) -> dict:
    """SARSOP on the latency-only headline model (SARSOP's alphabet) with drift ``tau``; cached."""
    p = with_tau(main_solution(D0).sarsop_params, tau)
    model = latency_only(cm.canary_pomdp(p))[0]
    key = hashlib.sha256(repr((p, "calibrated-latency-only-v1")).encode()).hexdigest()[:24]
    path = CACHE / f"{key}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    res = ex.solve_sarsop(model, timeout=900.0)
    out = {"tau": tau, "policy": res.policy, "lower": res.lower, "upper": res.upper, "converged": res.converged,
           "relative_gap": res.relative_gap}
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


@cache
def replayers(tau: float):
    sol = main_solution(D0)
    return LatencyReplayer(with_tau(sol.sarsop_params, tau), STAGE), LatencyReplayer(with_tau(sol.params, tau), STAGE)


def sprt_alarm(llr: np.ndarray, alpha: float, beta: float) -> int | None:
    """Replayer.run's alarm index for the SPRT on a fixed stage (progress restarts the sum)."""
    upper, lower = np.log((1 - beta) / alpha), np.log(beta / (1 - alpha))
    s = 0.0
    for i, x in enumerate(llr):
        if s >= upper:
            return i - 1
        if s <= lower:
            s = 0.0
        s += x
    return len(llr) - 1 if s >= upper else None


def cusum_alarm(llr: np.ndarray, h: float, bake: int, clear: float) -> int | None:
    """Replayer.run's alarm index for CUSUM on a fixed stage (the sum carries over; progress resets the bake)."""
    s, seen = 0.0, 0
    for i, x in enumerate(llr):
        if s >= h:
            return i - 1
        if seen >= bake and s <= clear * h:
            seen = 0
        seen += 1
        s = max(0.0, s + x)
    return len(llr) - 1 if s >= h else None


def rule_grid() -> list[tuple[str, str, dict]]:
    out = [("SPRT", f"B6 SPRT (alpha={s['alpha']}, beta={s['beta']})", s) for s, _ in ex.configurations(ex.GRID["B6 SPRT"])]
    out += [("CUSUM", cusum_label(h, b, c), {"h": h, "bake": b, "clear": c}) for h, b, c in itertools.product(*CUSUM_GRID.values())]
    return out


def alarm_flags(times: np.ndarray, idx: int | None, t0: float) -> tuple[bool, bool]:
    """(flagged after the change, false alarm before it) for an alarm after window ``idx``."""
    if idx is None:
        return False, False
    t = times[0] if idx < 0 else times[idx]
    return t >= t0, t < t0


def case_job(args) -> list[dict]:
    test, sid, label, t0, w = args
    tau = snap(tau_hat(w, t0))
    srep, rrep = replayers(tau)
    sol_t = solve_tau(tau)
    times = w.time.to_numpy()
    base = {"test": test, "case": sid, "label": label, "tau_hat": tau_hat(w, t0), "tau": tau}
    rows = []
    pb, rb = srep.trace(AlphaVectorPolicy(sol_t["policy"], name="SARSOP"), w)
    first = int(np.argmax(rb)) if rb.any() else None
    f, fa = alarm_flags(times, None if first is None else first - 1, t0)
    rows.append({**base, "policy": "calibrated SARSOP", "family": "calibrated SARSOP", "flagged_after": f,
                 "false_alarm": fa})
    # dial: P(bad) after j windows (j = 0: before any window) -> an alarm at time of window j - 1
    t_at = np.concatenate([[times[0]], times])
    pre, post = pb[t_at < t0], pb[t_at >= t0]
    pre_max, post_max = (pre.max() if len(pre) else -1.0), (post.max() if len(post) else -1.0)
    for th in THETAS:
        fa = pre_max > th
        rows.append({**base, "policy": f"calibrated SARSOP P(bad) > {th:.4g}", "family": "dial calibrated SARSOP",
                     "flagged_after": (not fa) and post_max > th, "false_alarm": fa})
    llr, _ = _llrs(rrep, w)
    for fam, name, s in rule_grid():
        idx = sprt_alarm(llr, **s) if fam == "SPRT" else cusum_alarm(llr, **s)
        f, fa = alarm_flags(times, idx, t0)
        rows.append({**base, "policy": f"calibrated {name}", "family": f"calibrated {fam}", "flagged_after": f,
                     "false_alarm": fa})
    return rows


def all_segments() -> list:
    return [(t, sid, label, t0, w) for t in TESTS for sid, label, t0, w in segments(t, D0)]


def cmd_solve() -> None:
    segs = all_segments()
    used = sorted({snap(tau_hat(w, t0)) for _, _, _, t0, w in segs})
    counts = pd.Series([snap(tau_hat(w, t0)) for _, _, _, t0, w in segs]).value_counts().sort_index()
    print("cases per tau:", counts.to_dict(), flush=True)
    with ProcessPoolExecutor(min(2, len(used))) as pool:
        for r in pool.map(solve_tau, used):
            print(f"tau {r['tau']:g}: converged {r['converged']}, relative gap {r['relative_gap']:.2e}", flush=True)


def cmd_run() -> None:
    segs = all_segments()
    with ProcessPoolExecutor(3) as pool:
        rows = [r for rs in pool.map(case_job, segs, chunksize=4) for r in rs]
    runs = pd.DataFrame(rows).sort_values(["test", "case", "policy"], kind="stable")
    runs.to_csv(CAL_RESULTS / "calibrated_runs.csv", index=False, float_format="%.6g")
    cases = runs.drop_duplicates("case")[["test", "case", "label", "tau_hat", "tau"]]
    cases.to_csv(CAL_RESULTS / "calibrated_cases.csv", index=False, float_format="%.6g")
    print(f"{len(cases)} cases, {len(runs)} runs; tau counts {cases.tau.value_counts().sort_index().to_dict()}",
          flush=True)


def cmd_check(n: int = 12) -> None:
    """The fast SPRT/CUSUM alarms equal Replayer.run's on a sample of cases."""
    segs = all_segments()[::max(1, len(all_segments()) // n)][:n]
    bad = 0
    for test, sid, _, t0, w in segs:
        _, rrep = replayers(snap(tau_hat(w, t0)))
        llr, _ = _llrs(rrep, w)
        for fam, name, s in rule_grid()[::17]:
            pol = SprtPolicy(**s, name=name) if fam == "SPRT" else CusumPolicy(**s, name=name)
            want = rrep.run(pol, w)
            got = sprt_alarm(llr, **s) if fam == "SPRT" else cusum_alarm(llr, **s)
            if want != got:
                bad += 1
                print(f"MISMATCH {sid} {name}: replay {want}, fast {got}")
    print(f"check done: {bad} mismatches")
    if bad:
        raise SystemExit(1)


def cmd_analyse() -> None:
    runs = pd.read_csv(CAL_RESULTS / "calibrated_runs.csv")
    runs = runs.rename(columns={"case": "summary_id"})
    tuned = main_solution(D0).tuned["B6 SPRT"]
    tuned_cal = f"calibrated B6 SPRT (alpha={tuned.alpha}, beta={tuned.beta})"
    cus_name = tuned_cusum_name()
    unc = pd.concat([d75_curves.all_runs(), unc_t6h()], ignore_index=True)
    unc = unc[unc.policy == tuned.name]
    rows_rates, rows_dec = [], []
    rng = np.random.default_rng(BOOT_SEED)
    comps = {"SARSOP": "calibrated SARSOP", "calibrated tuned SPRT": tuned_cal,
             "calibrated tuned CUSUM": f"calibrated {cus_name}"}
    for tests in (("t6", "t6b"), ("t6h",)):
        per = {}
        for t in tests:
            g = runs[runs.test == t]
            piv = g[g.policy.isin(list(comps.values()))].pivot_table(index="summary_id", columns="policy",
                                                                     values="flagged_after", aggfunc="first")
            piv = piv.rename(columns={v: k for k, v in comps.items()})
            u = unc[unc.summary_id.isin(piv.index)].pivot_table(index="summary_id", columns="policy",
                                                                values="flagged_after", aggfunc="first")
            piv["uncalibrated tuned SPRT"] = u[tuned.name].reindex(piv.index)
            lab = g.drop_duplicates("summary_id").set_index("summary_id").label.reindex(piv.index)
            piv = piv.astype(float)
            per[t] = {"bad": piv[lab == "bad"], "noise": piv[lab == "noise"]}
        r, d = d75_stats.pooled_tables(per, D0, "calibrated", tests, rng, REPS)
        rows_rates += r
        rows_dec += d
    rates, dec = pd.DataFrame(rows_rates), pd.DataFrame(rows_dec)
    rates.to_csv(CAL_RESULTS / "calibrated_asolved_rates.csv", index=False, float_format="%.4g")
    dec.to_csv(CAL_RESULTS / "calibrated_asolved_decisions.csv", index=False, float_format="%.4g")
    print(rates[["test", "policy", "detected_share", "wrong_flag_share", "n_bad", "n_noise"]].to_string(index=False))
    print(dec[["test", "rule", "detected_diff", "detected_diff_lo", "detected_diff_hi", "wrong_flag_diff",
               "wrong_flag_diff_lo", "wrong_flag_diff_hi", "verdict"]].round(3).to_string(index=False))
    budget(runs)


@cache
def unc_t6h() -> pd.DataFrame:
    """The uncalibrated SPRT and CUSUM grids replayed on T6h (D77's rows)."""
    return t6h_grid_rows()


def budget(runs: pd.DataFrame) -> None:
    """(b) the D77 held-out matched-budget protocol with the calibrated families added."""
    tr = pd.read_csv(CAL_RESULTS / "d76_case_traces.csv")
    grids = d75_curves.all_runs()
    keep_unc = ("SPRT", "CUSUM", "GLR", "dial static / symbols", "SARSOP static")
    sel_unc = pd.concat([grids[grids.family.isin(["SPRT", "CUSUM"])], glr(("t6", "t6b")),
                         dial_rows(tr, ("t6", "t6b")), as_solved(tr, ("t6", "t6b"))], ignore_index=True)
    t6h = unc_t6h()
    test_unc = pd.concat([t6h[t6h.family != "GLR"], glr(("t6h",)), dial_rows(tr, ("t6h",)), as_solved(tr, ("t6h",))],
                         ignore_index=True)
    cal_cols = ["policy", "family", "summary_id", "label", "flagged_after"]
    sel = pd.concat([sel_unc[sel_unc.family.isin(keep_unc)][cal_cols],
                     runs[runs.test.isin(["t6", "t6b"])][cal_cols]], ignore_index=True)
    test = pd.concat([test_unc[test_unc.family.isin(keep_unc)][cal_cols], runs[runs.test == "t6h"][cal_cols]],
                     ignore_index=True)
    sel = sel[sel.summary_id.isin(set(runs.summary_id))]
    test = test[test.summary_id.isin(set(runs.summary_id))]
    policies = sorted(set(sel.policy) & set(test.policy))
    fams = sel.drop_duplicates("policy").set_index("policy").family.reindex(policies).to_numpy()
    families = sorted(set(fams))
    cols = {f: np.flatnonzero(fams == f) for f in families}

    def matrix(df):
        piv = df.pivot_table(index="summary_id", columns="policy", values="flagged_after", aggfunc="first")
        piv = piv[policies].astype(float)
        if piv.isna().any().any():
            raise SystemExit("a policy is missing cases")
        lab = df.drop_duplicates("summary_id").set_index("summary_id").label.reindex(piv.index)
        test_of = pd.Series([i.split("-")[0] for i in piv.index], index=piv.index)
        return piv[lab == "bad"].to_numpy(), piv[lab == "noise"].to_numpy(), test_of[lab == "bad"], test_of[lab == "noise"]

    Sb, Sn, sbt, snt = matrix(sel)
    Tb, Tn, _, _ = matrix(test)
    print(f"selection {len(Sb)} real, {len(Sn)} noise; held out {len(Tb)}, {len(Tn)}; {len(policies)} settings",
          flush=True)

    def choose(det, wrong, f, b):
        c = cols[f]
        ok = np.flatnonzero(wrong[c] <= b + 1e-12)
        if not len(ok):
            return None
        names = np.asarray(policies)[c[ok]]
        return c[ok[np.lexsort((names, wrong[c[ok]], -det[c[ok]]))[0]]]

    rng = np.random.default_rng(BOOT_SEED)
    gb = [np.flatnonzero(sbt.to_numpy() == t) for t in sorted(set(sbt))]
    gn = [np.flatnonzero(snt.to_numpy() == t) for t in sorted(set(snt))]
    draws = [(np.concatenate([rng.choice(g, len(g)) for g in gb]), np.concatenate([rng.choice(g, len(g)) for g in gn]),
              rng.choice(len(Tb), len(Tb)), rng.choice(len(Tn), len(Tn))) for _ in range(BOOT_REPS)]
    pts, dec = [], []
    model_fams = [f for f in families if f in MODEL_FAMILIES]
    rule_fams = [f for f in families if f not in MODEL_FAMILIES]
    for b in BUDGETS:
        pick = {f: choose(Sb.mean(0), Sn.mean(0), f, b) for f in families}
        held = {f: None if c is None else (Tb[:, c].mean(), Tn[:, c].mean()) for f, c in pick.items()}
        for f, c in pick.items():
            pts.append({"budget": b, "family": f, "chosen": None if c is None else policies[c],
                        "selection_detected": None if c is None else Sb[:, c].mean(),
                        "selection_wrong": None if c is None else Sn[:, c].mean(),
                        "heldout_detected": None if c is None else held[f][0],
                        "heldout_wrong": None if c is None else held[f][1]})
        boots = []
        for ib, inn, jb, jn in draws:
            d, w = Sb[ib].mean(0), Sn[inn].mean(0)
            boots.append({f: None if (c := choose(d, w, f, b)) is None else (Tb[jb][:, c].mean(), Tn[jn][:, c].mean())
                          for f in families})
        for mf, rf in itertools.product(model_fams, rule_fams):
            row = {"budget": b, "model_family": mf, "rule_family": rf}
            if held[mf] is None or held[rf] is None:
                dec.append({**row, "verdict": "no setting within the budget"})
                continue
            ok = [x for x in boots if x[mf] is not None and x[rf] is not None]
            bd = np.array([x[mf][0] - x[rf][0] for x in ok])
            bw = np.array([x[mf][1] - x[rf][1] for x in ok])
            dd, dw = held[mf][0] - held[rf][0], held[mf][1] - held[rf][1]
            (d_lo, d_hi), (w_lo, w_hi) = np.quantile(bd, [0.025, 0.975]), np.quantile(bw, [0.025, 0.975])
            dec.append({**row, "model_detected": held[mf][0], "model_wrong": held[mf][1], "rule_detected": held[rf][0],
                        "rule_wrong": held[rf][1], "detected_diff": dd, "detected_diff_lo": d_lo,
                        "detected_diff_hi": d_hi, "wrong_diff": dw, "wrong_diff_lo": w_lo, "wrong_diff_hi": w_hi,
                        "verdict": _verdict(d_lo, d_hi, w_lo, w_hi, dd, dw), "resamples_used": len(ok)})
    pd.DataFrame(pts).to_csv(CAL_RESULTS / "calibrated_budget_points.csv", index=False, float_format="%.4g")
    out = pd.DataFrame(dec)
    out.to_csv(CAL_RESULTS / "calibrated_budget_decisions.csv", index=False, float_format="%.4g")
    print(pd.DataFrame(pts).round(3).to_string(index=False))
    print(out[out.verdict != "no setting within the budget"][["budget", "model_family", "rule_family", "detected_diff",
                                                              "detected_diff_lo", "detected_diff_hi", "wrong_diff",
                                                              "verdict"]].round(3).to_string(index=False))


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    {"solve": cmd_solve, "run": cmd_run, "analyse": cmd_analyse, "check": cmd_check}[cmd]()


if __name__ == "__main__":
    main()
