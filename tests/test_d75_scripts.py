"""Tests for the D75 statistics: GLR statistics, pairwise AUC with ties, pooled AUC within tests."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import d75_stats as ea


def test_glr_latency_matches_brute_force():
    rng = np.random.default_rng(0)
    z = rng.normal(size=12)
    z[7:] += 2.0
    got = ea.glr_latency(z)
    for t in range(len(z)):
        best = max(max(0.0, z[k:t + 1].sum()) ** 2 / (2 * (t - k + 1)) for k in range(t + 1))
        assert np.isclose(got[t], best)


def test_glr_latency_ignores_decreases():
    assert np.allclose(ea.glr_latency(-np.ones(5)), 0.0)


def test_glr_errors_matches_poisson_formula():
    k = np.array([1.0, 0.0, 5.0, 6.0])
    e = np.array([1.0, 1.0, 1.0, 1.0])
    got = ea.glr_errors(k, e)
    K, E = 11.0, 2.0  # windows 2..3
    assert np.isclose(got[-1], K * np.log(K / E) - (K - E))
    assert got[1] == 0.0  # no excess over the expected count yet (1 error in 2 expected)


def test_pairs_counts_ties_as_half():
    m = ea._pairs(np.array([2.0, 1.0]), np.array([1.0, 0.0]))
    assert np.isclose(m.mean(), (1 + 1 + 0.5 + 1) / 4)


def test_pooled_auc_uses_pairs_within_tests_only():
    # test a: perfect ranking (1 x 1 pairs); test b: reversed (2 x 2 pairs). Pooled = (1*1 + 0*4) / 5.
    rows = [("a", "bad", 5.0), ("a", "noise", 1.0),
            ("b", "bad", 0.0), ("b", "bad", 0.0), ("b", "noise", 9.0), ("b", "noise", 9.0)]
    df = pd.DataFrame([{"test": t, "main_drift": d, "case": f"{t}{i}", "label": lab, **{s: v for s in ea.SCORES}}
                       for d in (0.0344,) for i, (t, lab, v) in enumerate(rows)])
    auc, _ = ea.auc_tables(df, ("a", "b"), "pooled", np.random.default_rng(1), (0.0344,), 200)
    auc = pd.DataFrame(auc)
    row = auc[(auc.test == "pooled") & (auc.score == "CUSUM")].iloc[0]
    assert np.isclose(row.auc, 1 / 5)
    assert row.n_bad == 3 and row.n_noise == 3
