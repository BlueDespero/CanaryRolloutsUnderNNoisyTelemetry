"""Decision D86 (post hoc): a heavy-tailed latency model on the real Mozilla alerts.

Plan fixed in docs/decisions.md (D86) before any run. The agent's latency model becomes a
Student-t with 3 degrees of freedom and the normal model's scale (se = sqrt(sigma^2/n + tau^2)),
as the D76 raw filter's t3 variant. Only O changes: each latency level's probability is the t3
tail beyond the same cut-offs; the rule that turns a window into a symbol is unchanged, so the
model expects calm windows to be flagged more often than 2.3%, as real calm windows are.
The model is built here (``heavy_model``) rather than through a new TelemetryParams field, so
the parameter fingerprints, and with them every cached solve, stay unchanged.

SARSOP is re-solved on the latency-only model (SARSOP's alphabet, fitted drift; cached in
.cache/heavytail/); the rules read the same t3 model on the 9 symbols (the SPRT and CUSUM
grids, replayed from per-window log likelihood ratios as in D83). Analyses as D83:
(a) as-solved verdicts on T6+T6b and T6h; (b) the D77 held-out matched-budget protocol.

Writes results/<cal>/heavytail_{runs,asolved_rates,asolved_decisions,budget_points,budget_decisions}.csv.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/heavytail_real.py [solve|run|analyse|check]
"""

from __future__ import annotations

import hashlib
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import cache
from pathlib import Path

import calibrated_real as cal
import numpy as np
import pandas as pd
from d76_real import THETAS
from evidence_audit import _llrs
from fair_tests import STAGE, main_solution
from latency_only import LatencyReplayer
from scipy import stats

from canary import experiment as ex
from canary.models import canary as cm
from canary.models import observation as obs
from canary.models.latency_only import latency_only
from canary.policies import AlphaVectorPolicy, CusumPolicy, SprtPolicy

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "heavytail"
DF = 3
D0 = cal.D0
PREFIX = "heavy-tailed"
MODEL_FAMILIES = ("dial static / symbols", "SARSOP static", f"{PREFIX} SARSOP", f"dial {PREFIX} SARSOP")


def heavy_symbol_probabilities(tel: obs.TelemetryParams, share: float, floor: float) -> np.ndarray:
    """obs.symbol_probabilities with the latency levels' probabilities from a t(DF) tail, same scale and cut-offs."""
    errors, _ = obs.channel_probabilities(tel, share)
    th = obs.thresholds(tel, share)
    se = tel.latency_se(tel.n_requests(share))
    reach = np.stack([stats.t.sf((t - tel.delta) / se, DF) for t in th.latency], axis=1)
    ones, zeros = np.ones((len(reach), 1)), np.zeros((len(reach), 1))
    latency = np.clip(-np.diff(np.hstack([ones, reach, zeros]), axis=1), 0, 1)
    P = (errors[:, :, None] * latency[:, None, :]).reshape(len(errors), -1)
    if floor > 0:
        P = np.maximum(P, floor)
    return P / P.sum(axis=1, keepdims=True)


def heavy_model(params: cm.CanaryParams):
    """cm.canary_pomdp(params) with the live states' symbol probabilities replaced by the t(DF) version."""
    model = cm.canary_pomdp(params)
    O = model.O.copy()
    term = O.shape[2] - 1
    for c, share in enumerate(params.stages):
        P = heavy_symbol_probabilities(params.telemetry, share, params.obs_floor)
        for h in range(len(cm.HEALTH)):
            O[:, cm.state_index(params, h, c), :term] = P[h]
    model = replace(model, O=O)
    model.validate()
    return model


class HeavyReplayer(LatencyReplayer):
    def build_model(self, params):
        return latency_only(heavy_model(params))[0]


@cache
def replayers():
    sol = main_solution(D0)
    return HeavyReplayer(sol.sarsop_params, STAGE), HeavyReplayer(sol.params, STAGE)


@cache
def solve() -> dict:
    p = main_solution(D0).sarsop_params
    model = latency_only(heavy_model(p))[0]
    key = hashlib.sha256(repr((p, f"heavy-t{DF}-latency-only-v1")).encode()).hexdigest()[:24]
    path = CACHE / f"{key}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    res = ex.solve_sarsop(model, timeout=900.0)
    out = {"policy": res.policy, "lower": res.lower, "upper": res.upper, "converged": res.converged,
           "relative_gap": res.relative_gap}
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


def case_job(args) -> list[dict]:
    test, sid, label, t0, w = args
    srep, rrep = replayers()
    times = w.time.to_numpy()
    base = {"test": test, "case": sid, "label": label}
    rows = []
    pb, rb = srep.trace(AlphaVectorPolicy(solve()["policy"], name="SARSOP"), w)
    first = int(np.argmax(rb)) if rb.any() else None
    f, fa = cal.alarm_flags(times, None if first is None else first - 1, t0)
    rows.append({**base, "policy": f"{PREFIX} SARSOP", "family": f"{PREFIX} SARSOP", "flagged_after": f,
                 "false_alarm": fa})
    t_at = np.concatenate([[times[0]], times])
    pre, post = pb[t_at < t0], pb[t_at >= t0]
    pre_max, post_max = (pre.max() if len(pre) else -1.0), (post.max() if len(post) else -1.0)
    for th in THETAS:
        fa = pre_max > th
        rows.append({**base, "policy": f"{PREFIX} SARSOP P(bad) > {th:.4g}", "family": f"dial {PREFIX} SARSOP",
                     "flagged_after": (not fa) and post_max > th, "false_alarm": fa})
    llr, _ = _llrs(rrep, w)
    for fam, name, s in cal.rule_grid():
        idx = cal.sprt_alarm(llr, **s) if fam == "SPRT" else cal.cusum_alarm(llr, **s)
        f, fa = cal.alarm_flags(times, idx, t0)
        rows.append({**base, "policy": f"{PREFIX} {name}", "family": f"{PREFIX} {fam}", "flagged_after": f,
                     "false_alarm": fa})
    return rows


def cmd_solve() -> None:
    r = solve()
    print(f"heavy-tailed SARSOP: converged {r['converged']}, relative gap {r['relative_gap']:.2e}", flush=True)


def cmd_run() -> None:
    segs = cal.all_segments()
    with ProcessPoolExecutor(3) as pool:
        rows = [r for rs in pool.map(case_job, segs, chunksize=4) for r in rs]
    runs = pd.DataFrame(rows).sort_values(["test", "case", "policy"], kind="stable")
    runs.to_csv(CAL_RESULTS() / "heavytail_runs.csv", index=False, float_format="%.6g")
    print(f"{runs.case.nunique()} cases, {len(runs)} runs", flush=True)


def CAL_RESULTS() -> Path:
    return cal.CAL_RESULTS


def cmd_check(n: int = 12) -> None:
    """The fast SPRT/CUSUM alarms equal Replayer.run's on the heavy-tailed model too."""
    segs = cal.all_segments()[:: max(1, len(cal.all_segments()) // n)][:n]
    _, rrep = replayers()
    bad = 0
    for _, sid, _, _, w in segs:
        llr, _ = _llrs(rrep, w)
        for fam, name, s in cal.rule_grid()[::17]:
            pol = SprtPolicy(**s, name=name) if fam == "SPRT" else CusumPolicy(**s, name=name)
            want = rrep.run(pol, w)
            got = cal.sprt_alarm(llr, **s) if fam == "SPRT" else cal.cusum_alarm(llr, **s)
            if want != got:
                bad += 1
                print(f"MISMATCH {sid} {name}: replay {want}, fast {got}")
    print(f"check done: {bad} mismatches")
    if bad:
        raise SystemExit(1)


def cmd_analyse() -> None:
    runs = pd.read_csv(CAL_RESULTS() / "heavytail_runs.csv").rename(columns={"case": "summary_id"})
    # (a) as solved, against the heavy-tailed tuned rules and the uncalibrated tuned SPRT
    tuned = main_solution(D0).tuned["B6 SPRT"]
    comps = {"SARSOP": f"{PREFIX} SARSOP", f"{PREFIX} tuned SPRT": f"{PREFIX} {tuned.name}",
             f"{PREFIX} tuned CUSUM": f"{PREFIX} {cal.tuned_cusum_name()}"}
    unc = pd.concat([cal.d75_curves.all_runs(), cal.unc_t6h()], ignore_index=True)
    unc = unc[unc.policy == tuned.name]
    rng = np.random.default_rng(cal.BOOT_SEED)
    rows_r, rows_d = [], []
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
        r, d = cal.d75_stats.pooled_tables(per, D0, PREFIX, tests, rng, cal.REPS)
        rows_r += r
        rows_d += d
    rates, dec = pd.DataFrame(rows_r), pd.DataFrame(rows_d)
    rates.to_csv(CAL_RESULTS() / "heavytail_asolved_rates.csv", index=False, float_format="%.4g")
    dec.to_csv(CAL_RESULTS() / "heavytail_asolved_decisions.csv", index=False, float_format="%.4g")
    print(rates[["test", "policy", "detected_share", "wrong_flag_share", "n_bad", "n_noise"]].to_string(index=False))
    print(dec[["test", "rule", "detected_diff", "detected_diff_lo", "detected_diff_hi", "wrong_flag_diff",
               "wrong_flag_diff_lo", "wrong_flag_diff_hi", "verdict"]].round(3).to_string(index=False))
    # (b) the held-out matched budgets, reusing D83's protocol with this script's families and file names
    cal.MODEL_FAMILIES = MODEL_FAMILIES
    out_points, out_dec = CAL_RESULTS() / "calibrated_budget_points.csv", CAL_RESULTS() / "calibrated_budget_decisions.csv"
    keep = {p: p.read_bytes() for p in (out_points, out_dec) if p.exists()}
    try:
        cal.budget(runs)
        out_points.replace(CAL_RESULTS() / "heavytail_budget_points.csv")
        out_dec.replace(CAL_RESULTS() / "heavytail_budget_decisions.csv")
    finally:
        for p, b in keep.items():  # D83's committed files stay as they were
            p.write_bytes(b)


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    {"solve": cmd_solve, "run": cmd_run, "analyse": cmd_analyse, "check": cmd_check}[cmd]()


if __name__ == "__main__":
    main()
