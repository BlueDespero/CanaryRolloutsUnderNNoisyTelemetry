"""Decision D75 A1 and #5 (post hoc, pre-registered in docs/plans/d75-analyses.md).

A threshold-free evidence audit on the real labelled tests: T6 (corrected), T6b, T7 and
T8, plus the held-out T6h reported on its own.

**Statistics**, each computed window by window from the segment's first window:
- **Wald sum:** the cumulative B6 log likelihood ratio, with no limits or resets.
- **CUSUM statistic:** the same ratio, held at or above 0.
- **Static and onset P(bad):** SARSOP's filter with the static model or the onset model
  (q 0.002), with the tuned alphabet and the test's evidence view.
- **GLR (#5):** reads raw values.
  - Latency: the maximum over start windows k of max(0, S)^2 / (2m), where S is the sum
    of z = shift / se over windows k..t and m is their number.
  - Errors: the Poisson rate-ratio GLR, K ln(K/E) - (K - E) when K > E.

A case's score is a statistic's maximum over the windows at or after the change. The
maximum before the change is also stored, so that the GLR can be replayed as a rule at
any threshold (#2, #7).

**AUC:** within each test, the share of (regression, noise) pairs in which the regression
scores higher, with ties counted one half. The pooled AUC uses pairs within tests only,
weighted by their count. The bootstrap resamples cases within each test-by-class stratum
(2,000 resamples, seed 75). Contrasts are paired.

Writes results/<cal>/evidence_auc_{scores,auc,contrasts}.csv.

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/evidence_audit.py [--from-scores]
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import nightly_crash_test as t7
import numpy as np
import pandas as pd
import perfherder_test as t6
import series_tests as t8
from fair_tests import REPS, STAGE, main_solution
from latency_only import LatencyReplayer
from onset_real import Q_MAIN, OnsetViewReplayer
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS

from canary import real_windows as rw
from canary.models import canary as cm
from canary.policies import SprtPolicy, _BeliefTracking, p_bad

SEED_D75 = 75
SCORES = ("Wald sum", "CUSUM", "static P(bad)", "onset P(bad)", "GLR")
CONTRASTS = (("onset P(bad)", "CUSUM"), ("onset P(bad)", "GLR"), ("onset P(bad)", "Wald sum"),
             ("onset P(bad)", "static P(bad)"), ("static P(bad)", "CUSUM"))
POOLED = ("t6", "t6b", "t7", "t8")
VIEW = {"t6": "latency", "t6b": "latency", "t6h": "latency", "t7": "error", "t8": "latency"}


class _Tracker(_BeliefTracking):
    """Belief filter only (never acts)."""

    name = "tracker"


def segments(test: str, drift: float) -> list[tuple[str, str, float, pd.DataFrame]]:
    """(case id, label, change time, windows) for every usable case, as each test's replay builds them."""
    sol = main_solution(drift)
    n = int(sol.params.telemetry.n_requests(sol.params.stages[STAGE]))
    rate = sol.params.telemetry.error_rate[0]
    out = []
    if test in ("t6", "t6b", "t6h"):
        d = t6.DATA.parent / test
        for s in json.loads((d / "summaries.json").read_text())["kept"]:
            path = d / "series" / f"{s['summary_id']}.json"
            got = t6.segment(s, json.loads(path.read_text()), n, rate) if path.exists() else None
            if got is not None:
                out.append((f"{test}-{s['summary_id']}", s["label"], float(s["push_timestamp"]), got[0]))
    elif test == "t7":
        for sid, label, tb, w, _ in t7.segments():
            out.append((sid, label, float(tb), w))
    else:
        for key, label, _, values, spec in t8.cases_t8():
            got = None if values is None else t8.windows(values, *spec, n, rate)
            if got is not None:
                w, pre = got
                out.append((key, label, float(w.time.iloc[pre]), w))
    return out


def replayers(test: str, drift: float):
    sol = main_solution(drift)
    if VIEW[test] == "latency":
        return (LatencyReplayer(sol.params, STAGE), LatencyReplayer(sol.sarsop_params, STAGE),
                OnsetViewReplayer(sol.sarsop_params, STAGE, Q_MAIN, "latency"))
    return (t7.ErrorReplayer(sol.params, STAGE), t7.ErrorReplayer(sol.sarsop_params, STAGE),
            OnsetViewReplayer(sol.sarsop_params, STAGE, Q_MAIN, "error"))


def _beliefs(rep, w: pd.DataFrame) -> np.ndarray:
    n_bin, r_bin = rw.bins(w)
    params0, model0 = rep.calibrated(int(n_bin[0]), float(r_bin[0]))
    tr = _Tracker()
    tr.reset(model0)
    tr.b = rep.start_belief(params0)
    out = []
    for i, row in enumerate(w.itertuples(index=False)):
        params, model = rep.calibrated(int(n_bin[i]), float(r_bin[i]))
        tr.model = model
        tr.observe(cm.HOLD, rep.symbol(params, int(row.errors), float(row.latency_shift)))
        out.append(p_bad(tr.b))
    return np.array(out)


def _llrs(rep, w: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Per-window B6 log likelihood ratio on the rules' model, and each window's latency standard error."""
    n_bin, r_bin = rw.bins(w)
    _, model0 = rep.calibrated(int(n_bin[0]), float(r_bin[0]))
    sp = SprtPolicy()
    sp.reset(model0)
    llr, se = [], []
    for i, row in enumerate(w.itertuples(index=False)):
        params, model = rep.calibrated(int(n_bin[i]), float(r_bin[i]))
        sp.model, sp.stage = model, rep.stage
        o = rep.symbol(params, int(row.errors), float(row.latency_shift))
        llr.append(0.0 if o == sp.terminal else sp.log_ratio(cm.HOLD, o))
        tel = params.telemetry
        se.append(tel.latency_se(tel.n_requests(rep.share)))
    return np.array(llr), np.array(se)


def glr_latency(z: np.ndarray) -> np.ndarray:
    """GLR statistic after each window for an unknown positive mean shift (unit variance)."""
    out = np.zeros(len(z))
    c = np.concatenate([[0.0], np.cumsum(z)])
    for t in range(len(z)):
        s = c[t + 1] - c[: t + 1]  # sums over windows k..t, k = 0..t
        m = np.arange(t + 1, 0, -1)
        out[t] = np.max(np.maximum(s, 0.0) ** 2 / (2 * m))
    return out


def glr_errors(k: np.ndarray, e: np.ndarray) -> np.ndarray:
    """Poisson rate-ratio GLR after each window, increases only."""
    out = np.zeros(len(k))
    ck, ce = np.concatenate([[0.0], np.cumsum(k)]), np.concatenate([[0.0], np.cumsum(e)])
    for t in range(len(k)):
        K, E = ck[t + 1] - ck[: t + 1], ce[t + 1] - ce[: t + 1]
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.where((K > E) & (E > 0), K * np.log(K / E) - (K - E), 0.0)
        out[t] = np.max(g)
    return out


def traces(test: str, drift: float, w: pd.DataFrame) -> dict[str, np.ndarray]:
    """Every statistic after each window of ``w``."""
    base, static, onset = replayers(test, drift)
    llr, se = _llrs(base, w)
    cus = np.zeros(len(llr))
    s = 0.0
    for i, x in enumerate(llr):
        s = max(0.0, s + x)
        cus[i] = s
    if VIEW[test] == "latency":
        glr = glr_latency(w.latency_shift.to_numpy() / se)
    else:
        glr = glr_errors(w.errors.to_numpy(float), (w.requests * w.baseline_rate).to_numpy(float))
    return {"Wald sum": np.cumsum(llr), "CUSUM": cus, "static P(bad)": _beliefs(static, w),
            "onset P(bad)": _beliefs(onset, w), "GLR": glr, "z": w.latency_shift.to_numpy() / se}


def _score_job(job) -> list[dict]:
    test, drift = job
    rows = []
    for sid, label, t0, w in segments(test, drift):
        tr = traces(test, drift, w)
        post = w.time.to_numpy() >= t0
        row = {"test": test, "main_drift": drift, "case": sid, "label": label, "windows": len(w),
               "pre_windows": int((~post).sum())}
        for k in SCORES:
            row[k] = float(tr[k][post].max())
            row[f"{k} pre"] = float(tr[k][~post].max()) if (~post).any() else -np.inf
        rows.append(row)
    return rows


def _pairs(bad: np.ndarray, noise: np.ndarray) -> np.ndarray:
    return (bad[:, None] > noise[None, :]) + 0.5 * (bad[:, None] == noise[None, :])


def auc_tables(scores: pd.DataFrame, tests: tuple[str, ...], pooled_name: str, rng) -> tuple[list, list]:
    """Per test and pooled AUCs and contrasts, with the same bootstrap draws for every score (paired)."""
    auc_rows, con_rows = [], []
    for drift in MAIN_DRIFTS:
        g = scores[np.isclose(scores.main_drift, drift)]
        mats, cnts = {}, {}
        for t in tests:
            gt = g[g.test == t]
            b, n = gt[gt.label == "bad"], gt[gt.label == "noise"]
            mats[t] = {k: _pairs(b[k].to_numpy(), n[k].to_numpy()) for k in SCORES}
            nb, nn = len(b), len(n)
            cnts[t] = (np.array([np.bincount(rng.integers(0, nb, nb), minlength=nb) for _ in range(REPS)]),
                       np.array([np.bincount(rng.integers(0, nn, nn), minlength=nn) for _ in range(REPS)]))
        point, boot = {}, {}
        for k in SCORES:
            for t in tests:
                m = mats[t][k]
                point[t, k] = m.mean()
                cb, cn = cnts[t]
                boot[t, k] = np.einsum("ri,ij,rj->r", cb, m, cn) / (m.shape[0] * m.shape[1])
            w = np.array([mats[t][k].size for t in tests], float)
            point[pooled_name, k] = sum(point[t, k] * wt for t, wt in zip(tests, w)) / w.sum()
            boot[pooled_name, k] = sum(boot[t, k] * wt for t, wt in zip(tests, w)) / w.sum()
        for t in (*tests, pooled_name):
            gt = g[g.test.isin(tests)] if t == pooled_name else g[g.test == t]
            for k in SCORES:
                lo, hi = np.quantile(boot[t, k], [0.025, 0.975])
                auc_rows.append({"main_drift": drift, "test": t, "score": k, "auc": point[t, k], "auc_lo": lo,
                                 "auc_hi": hi, "n_bad": int((gt.label == "bad").sum()),
                                 "n_noise": int((gt.label == "noise").sum())})
            for a, b in CONTRASTS:
                d = boot[t, a] - boot[t, b]
                lo, hi = np.quantile(d, [0.025, 0.975])
                con_rows.append({"main_drift": drift, "test": t, "contrast": f"{a} - {b}",
                                 "diff": point[t, a] - point[t, b], "diff_lo": lo, "diff_hi": hi,
                                 "verdict": "higher" if lo > 0 else "lower" if hi < 0 else "no clear difference"})
    return auc_rows, con_rows


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    if "--from-scores" in sys.argv:  # recompute the AUCs from the saved per-case scores
        scores = pd.read_csv(CAL_RESULTS / "evidence_auc_scores.csv")
    else:
        jobs = [(t, d) for t in (*POOLED, "t6h") for d in MAIN_DRIFTS]
        with ProcessPoolExecutor(min(3, os.cpu_count() or 1)) as pool:
            scores = pd.DataFrame([r for rows in pool.map(_score_job, jobs) for r in rows])
        scores.to_csv(CAL_RESULTS / "evidence_auc_scores.csv", index=False, float_format="%.17g")  # full precision: beliefs near 1 must not tie
    rng = np.random.default_rng(SEED_D75)
    a1, c1 = auc_tables(scores, POOLED, "pooled", rng)
    a2, c2 = auc_tables(scores, ("t6h",), "t6h (alone)", rng)
    auc = pd.DataFrame(a1 + [r for r in a2 if r["test"] == "t6h"])
    con = pd.DataFrame(c1 + [r for r in c2 if r["test"] == "t6h"])
    auc.to_csv(CAL_RESULTS / "evidence_auc_auc.csv", index=False, float_format="%.4g")
    con.to_csv(CAL_RESULTS / "evidence_auc_contrasts.csv", index=False, float_format="%.4g")
    for drift in MAIN_DRIFTS:
        print(f"\ndrift {drift:g}")
        for t, g in auc[np.isclose(auc.main_drift, drift)].groupby("test", sort=False):
            print(f"  {t:<8} (n {g.n_bad.iloc[0]} bad, {g.n_noise.iloc[0]} noise): " + ", ".join(
                f"{r.score} {r.auc:.3f} [{r.auc_lo:.3f}, {r.auc_hi:.3f}]" for r in g.itertuples()))
        for r in con[np.isclose(con.main_drift, drift)].itertuples():
            print(f"  {r.test:<8} {r.contrast:<30} {r.diff:+.3f} [{r.diff_lo:+.3f}, {r.diff_hi:+.3f}] {r.verdict}")


if __name__ == "__main__":
    main()
