"""Pure statistics of the D75 evidence audit (docs/plans/d75-analyses.md), kept free of the
calibration imports so that they can be unit-tested: GLR change statistics, pairwise AUC with ties,
the pooled AUC over pairs within tests, and (D76) the D68 verdict and the case-weighted pooling of
D74 part B."""

from __future__ import annotations

import numpy as np
import pandas as pd

SCORES = ("Wald sum", "CUSUM", "static P(bad)", "onset P(bad)", "GLR")
CONTRASTS = (("onset P(bad)", "CUSUM"), ("onset P(bad)", "GLR"), ("onset P(bad)", "Wald sum"),
             ("onset P(bad)", "static P(bad)"), ("static P(bad)", "CUSUM"))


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


def _pairs(bad: np.ndarray, noise: np.ndarray) -> np.ndarray:
    return (bad[:, None] > noise[None, :]) + 0.5 * (bad[:, None] == noise[None, :])


def auc_tables(scores: pd.DataFrame, tests: tuple[str, ...], pooled_name: str, rng, drifts, reps: int) -> tuple[list, list]:
    """Per test and pooled AUCs and contrasts, with the same bootstrap draws for every score (paired)."""
    auc_rows, con_rows = [], []
    for drift in drifts:
        g = scores[np.isclose(scores.main_drift, drift)]
        mats, cnts = {}, {}
        for t in tests:
            gt = g[g.test == t]
            b, n = gt[gt.label == "bad"], gt[gt.label == "noise"]
            mats[t] = {k: _pairs(b[k].to_numpy(), n[k].to_numpy()) for k in SCORES}
            nb, nn = len(b), len(n)
            cnts[t] = (np.array([np.bincount(rng.integers(0, nb, nb), minlength=nb) for _ in range(reps)]),
                       np.array([np.bincount(rng.integers(0, nn, nn), minlength=nn) for _ in range(reps)]))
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


def verdict(d_lo, d_hi, f_lo, f_hi, ddet, dfa) -> str:
    """The D68 decision rule (SARSOP minus the rule; detection up and false alarms down are good).

    The same rule as ``fair_tests._verdict``, here so that it can be tested without the calibration.
    """
    if (d_lo > 0 and dfa <= 0) or (f_hi < 0 and ddet >= 0):
        return "SARSOP better"
    if (d_hi < 0 and dfa >= 0) or (f_lo > 0 and ddet <= 0):
        return "rule better"
    return "no clear difference"


def pooled_tables(per: dict, drift: float, variant: str, tests, rng, reps: int) -> tuple[list, list]:
    """D74 part B's arithmetic: case-weighted pooling over ``tests``, bootstrap within test-by-class strata.

    ``per[test][cls]`` is a cases x policies frame of 0/1 flags (cls "bad" or "noise"), with a "SARSOP"
    column. Every policy is resampled with the same indices, so the differences are paired.
    """
    rules = sorted(set.intersection(*(set(per[t]["bad"].columns) for t in tests)) - {"SARSOP"})
    idx = {t: {c: rng.integers(0, len(per[t][c]), size=(reps, len(per[t][c]))) for c in ("bad", "noise")}
           for t in tests}
    rates, decisions, point, boot = [], [], {}, {}
    name = "pooled (cases)" if len(tests) > 1 else tests[0]
    for p in ["SARSOP", *rules]:
        for c in ("bad", "noise"):
            vals = {t: per[t][c][p].to_numpy() for t in tests}
            total = sum(len(v) for v in vals.values())
            point[p, c] = sum(v.sum() for v in vals.values()) / total
            boot[p, c] = sum(vals[t][idx[t][c]].sum(axis=1) for t in tests) / total
        rates.append({"variant": variant, "main_drift": drift, "test": name, "policy": p,
                      "detected_share": point[p, "bad"], "wrong_flag_share": point[p, "noise"],
                      "n_bad": sum(len(per[t]["bad"]) for t in tests), "n_noise": sum(len(per[t]["noise"]) for t in tests)})
    for r in rules:
        dd, dw = point["SARSOP", "bad"] - point[r, "bad"], point["SARSOP", "noise"] - point[r, "noise"]
        d_lo, d_hi = np.quantile(boot["SARSOP", "bad"] - boot[r, "bad"], [0.025, 0.975])
        w_lo, w_hi = np.quantile(boot["SARSOP", "noise"] - boot[r, "noise"], [0.025, 0.975])
        decisions.append({"variant": variant, "main_drift": drift, "test": name, "rule": r, "detected_diff": dd,
                          "detected_diff_lo": d_lo, "detected_diff_hi": d_hi, "wrong_flag_diff": dw,
                          "wrong_flag_diff_lo": w_lo, "wrong_flag_diff_hi": w_hi,
                          "verdict": verdict(d_lo, d_hi, w_lo, w_hi, dd, dw)})
    return rates, decisions

