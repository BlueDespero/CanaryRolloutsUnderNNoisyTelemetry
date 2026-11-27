"""The D68 verdict and the case-weighted pooling of D74 part B (also used by D76)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import d75_stats as st


@pytest.mark.parametrize("args, want", [
    ((0.01, 0.2, -0.05, 0.03, 0.10, 0.0), "SARSOP better"),        # detection up, wrong flags not up
    ((0.01, 0.2, -0.05, 0.03, 0.10, 0.01), "no clear difference"),  # detection up but more wrong flags
    ((-0.1, 0.1, -0.08, -0.01, 0.0, -0.04), "SARSOP better"),       # fewer wrong flags, detection not down
    ((-0.2, -0.01, -0.02, 0.05, -0.1, 0.0), "rule better"),         # detection down, wrong flags not down
    ((-0.1, 0.1, 0.01, 0.05, -0.01, 0.03), "rule better"),          # more wrong flags, detection not up
    ((-0.1, 0.1, -0.05, 0.05, 0.0, 0.0), "no clear difference"),
])
def test_verdict_rule(args, want):
    assert st.verdict(*args) == want


def _per(rng, n_bad, n_noise, rates):
    return {c: pd.DataFrame({p: (rng.random(n) < r[i]).astype(float) for p, r in rates.items()})
            for i, (c, n) in enumerate((("bad", n_bad), ("noise", n_noise)))}


def test_pooling_is_case_weighted_and_paired():
    rng = np.random.default_rng(1)
    per = {"a": _per(rng, 30, 70, {"SARSOP": (0.6, 0.2), "rule": (0.4, 0.2)}),
           "b": _per(rng, 10, 90, {"SARSOP": (0.5, 0.1), "rule": (0.5, 0.3)})}
    rates, dec = st.pooled_tables(per, 0.0344, "v", ("a", "b"), np.random.default_rng(2), 500)
    sar = next(r for r in rates if r["policy"] == "SARSOP")
    want_bad = (per["a"]["bad"]["SARSOP"].sum() + per["b"]["bad"]["SARSOP"].sum()) / 40
    want_noise = (per["a"]["noise"]["SARSOP"].sum() + per["b"]["noise"]["SARSOP"].sum()) / 160
    assert sar["detected_share"] == pytest.approx(want_bad)
    assert sar["wrong_flag_share"] == pytest.approx(want_noise)
    assert sar["test"] == "pooled (cases)" and sar["n_bad"] == 40 and sar["n_noise"] == 160
    (d,) = dec
    assert d["rule"] == "rule"
    rule = next(r for r in rates if r["policy"] == "rule")
    assert d["detected_diff"] == pytest.approx(sar["detected_share"] - rule["detected_share"])
    assert d["detected_diff_lo"] <= d["detected_diff"] <= d["detected_diff_hi"]


def test_identical_policies_give_a_zero_width_interval():
    """Paired resampling: a rule identical to SARSOP differs by exactly 0 in every resample."""
    rng = np.random.default_rng(3)
    per = {"a": _per(rng, 20, 40, {"SARSOP": (0.5, 0.3)})}
    for c in ("bad", "noise"):
        per["a"][c]["twin"] = per["a"][c]["SARSOP"]
    _, (d,) = st.pooled_tables(per, 0.0344, "v", ("a",), np.random.default_rng(4), 200)
    assert d["test"] == "a"
    assert d["detected_diff_lo"] == d["detected_diff_hi"] == 0.0
    assert d["wrong_flag_diff_lo"] == d["wrong_flag_diff_hi"] == 0.0
    assert d["verdict"] == "no clear difference"
