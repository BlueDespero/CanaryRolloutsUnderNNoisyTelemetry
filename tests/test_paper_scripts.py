"""Tests for the D57 analysis scripts' core functions (statistics, value ceiling, distillation)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import distill_policy  # noqa: E402
import paper_stats  # noqa: E402
import value_ceiling  # noqa: E402

from canary.models import canary as cm  # noqa: E402
from canary.solvers.qmdp import qmdp  # noqa: E402


def test_holm_matches_hand_computed_adjustment():
    p = np.array([0.01, 0.04, 0.03, 0.005])
    # sorted: 0.005*4=0.02, 0.01*3=0.03, 0.03*2=0.06, 0.04*1=0.04 -> kept monotone: 0.06
    assert np.allclose(paper_stats.holm(p), [0.03, 0.06, 0.06, 0.02])


def test_holm_caps_at_one():
    assert paper_stats.holm(np.array([0.6, 0.9])).max() == 1.0


def test_wilson_interval_contains_the_rate_and_stays_in_range():
    lo, hi = paper_stats.wilson(0, 1500)
    assert lo == pytest.approx(0.0, abs=1e-12) and 0 < hi < 0.005
    lo, hi = paper_stats.wilson(25, 1500)
    assert lo < 25 / 1500 < hi
    # textbook value: 10 of 100 -> about (0.055, 0.174)
    lo, hi = paper_stats.wilson(10, 100)
    assert lo == pytest.approx(0.0552, abs=1e-3) and hi == pytest.approx(0.1744, abs=1e-3)


def test_value_references_are_ordered():
    params = cm.CanaryParams(prior=(0.85, 0.07, 0.03, 0.05))
    model = cm.canary_pomdp(params)

    class Sol:  # the fields value_ceiling.references reads
        pass

    sol = Sol()
    sol.model, sol.params, sol.sarsop_model = model, params, model
    sol.qmdp = qmdp(model)
    sol.sarsop = type("R", (), {"lower": 0.0, "upper": 0.0})()
    ref = value_ceiling.references(sol)
    # ignoring telemetry <= seeing visible bugs <= seeing everything; QMDP's single first
    # action for the average state cannot beat choosing per state
    assert ref["blind"] <= ref["visible_oracle"] + 1e-12
    assert ref["visible_oracle"] <= ref["full_information"] + 1e-12
    assert ref["qmdp_at_b0"] <= ref["full_information"] + 1e-9


def test_stage_chain_value_of_a_single_health_is_its_mdp_value():
    params = cm.CanaryParams(prior=(1.0, 0.0, 0.0, 0.0))
    model = cm.canary_pomdp(params)
    v = value_ceiling.stage_chain_value(model, params, np.array([1.0, 0, 0, 0]))
    q = qmdp(model)
    # with the health known to be healthy, QMDP at the stage-0 healthy state is exact
    assert v == pytest.approx(q.value(model.b0), abs=1e-9)


def test_fit_thresholds_recovers_a_clean_three_way_split():
    rng = np.random.default_rng(0)
    score = rng.uniform(-5, 10, 3000)
    act = np.where(score <= 0, cm.PROGRESS, np.where(score >= 6, cm.ROLLBACK, cm.HOLD))
    log = np.column_stack([np.zeros_like(score), score, act])
    p, r, agree = distill_policy.fit_thresholds(log)
    assert agree == pytest.approx(1.0)
    assert p < 0.01 and r > 5.9
    assert p >= score[act == cm.PROGRESS].max() and r <= score[act == cm.ROLLBACK].min()


def test_fit_thresholds_matches_brute_force_on_noisy_data():
    rng = np.random.default_rng(1)
    score = np.round(rng.normal(0, 3, 400), 1)  # many ties
    act = rng.integers(0, 3, 400)
    p, r, agree = distill_policy.fit_thresholds(np.column_stack([np.zeros(400), score, act]))
    cuts = np.unique(np.concatenate([[-np.inf, np.inf], score]))
    best = 0
    for i, pc in enumerate(cuts):
        for rc in cuts[i + 1:]:
            pred = np.where(score <= pc, cm.PROGRESS, np.where(score >= rc, cm.ROLLBACK, cm.HOLD))
            best = max(best, int((pred == act).sum()))
    pred = np.where(score <= p, cm.PROGRESS, np.where(score >= r, cm.ROLLBACK, cm.HOLD))
    assert int((pred == act).sum()) == best
    assert agree == pytest.approx(best / 400)
