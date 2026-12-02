import math

import numpy as np

from canary.models import canary as cm
from canary.policies import (
    ALL_NORMAL,
    AlphaVectorPolicy,
    BeliefThreshold,
    FixedSchedule,
    FlaggerThreshold,
    SprtPolicy,
)
from canary import simulate
from canary.solvers.qmdp import qmdp

P = cm.CanaryParams()
M = cm.canary_pomdp(P)
ALARM = 8  # err-severe/lat-severe
REGRESSION_LIKE = 3  # symbol with a large regression-vs-healthy likelihood ratio


def test_fixed_schedule_bakes_then_progresses_and_never_rolls_back():
    pol = FixedSchedule(windows=2)
    pol.reset(M)
    actions = []
    for _ in range(6):
        a = pol.act(stage=0)
        actions.append(a)
        pol.observe(a, ALARM)
    assert actions == [cm.HOLD, cm.HOLD, cm.PROGRESS, cm.HOLD, cm.PROGRESS, cm.HOLD]
    assert cm.ROLLBACK not in actions


def test_flagger_waits_for_a_window_then_advances_on_a_pass():
    pol = FlaggerThreshold(passes=1, failures=3)
    pol.reset(M)
    assert pol.act(0) == cm.HOLD
    pol.observe(cm.HOLD, ALL_NORMAL)
    assert pol.act(0) == cm.PROGRESS
    pol.observe(cm.PROGRESS, ALL_NORMAL)  # the window served at the new stage passed
    assert pol.act(1) == cm.PROGRESS


def test_flagger_rolls_back_after_cumulative_failures():
    pol = FlaggerThreshold(passes=1, failures=2)
    pol.reset(M)
    pol.observe(cm.HOLD, ALARM)
    assert pol.act(0) == cm.HOLD
    pol.observe(cm.HOLD, ALL_NORMAL)
    pol.observe(cm.PROGRESS, ALARM)  # failures accumulate across stages
    assert pol.act(1) == cm.ROLLBACK


def test_belief_threshold_rolls_back_after_alarms():
    pol = BeliefThreshold(theta=0.5)
    pol.reset(M)
    assert pol.act(0) == cm.PROGRESS
    pol.observe(cm.HOLD, ALARM)
    assert pol.act(0) == cm.ROLLBACK


def test_alpha_vector_policy_follows_its_belief():
    alphas = qmdp(M)
    pol = AlphaVectorPolicy(alphas)
    pol.reset(M)
    assert pol.act(0) == alphas.action(M.b0)
    pol.observe(cm.HOLD, ALARM)
    np.testing.assert_allclose(pol.b.sum(), 1.0)
    assert pol.act(0) == alphas.action(pol.b)


def test_sprt_boundaries_match_wald_formulas():
    pol = SprtPolicy(alpha=0.05, beta=0.2)
    assert math.isclose(pol.upper, math.log(0.8 / 0.05))
    assert math.isclose(pol.lower, math.log(0.2 / 0.95))


def test_sprt_rolls_back_on_alarms_and_progresses_on_normal():
    bad = SprtPolicy()
    bad.reset(M)
    assert bad.act(0) == cm.HOLD  # no evidence yet
    for _ in range(50):
        bad.observe(cm.HOLD, REGRESSION_LIKE)
        if bad.act(0) == cm.ROLLBACK:
            break
    assert bad.act(0) == cm.ROLLBACK

    ok = SprtPolicy()
    ok.reset(M)
    for _ in range(200):
        ok.observe(cm.HOLD, ALL_NORMAL)
        if ok.act(0) == cm.PROGRESS:
            break
    assert ok.act(0) == cm.PROGRESS


def test_sprt_llr_restarts_after_progress():
    pol = SprtPolicy()
    pol.reset(M)
    pol.act(0)
    pol.observe(cm.HOLD, REGRESSION_LIKE)
    assert pol.llr > 0
    pol.act(0)
    pol.observe(cm.PROGRESS, ALL_NORMAL)  # landing window at stage 1 is the first evidence
    C = M.n_states // len(cm.HEALTH)
    w_reg, w_crit = P.prior[1] / (P.prior[1] + P.prior[2]), P.prior[2] / (P.prior[1] + P.prior[2])
    p_bad = w_reg * M.O[cm.PROGRESS, C + 1, ALL_NORMAL] + w_crit * M.O[cm.PROGRESS, 2 * C + 1, ALL_NORMAL]
    expected = math.log(p_bad) - math.log(M.O[cm.PROGRESS, 1, ALL_NORMAL])
    assert math.isclose(pol.llr, expected)
    assert pol.stage == 1


def test_sprt_counts_critical_alarms_as_evidence_of_bad():
    # Severe-error/severe-latency windows are floored equally under healthy and
    # regression, so a regression-only H1 would ignore them; the mixed H1 must not.
    pol = SprtPolicy()
    pol.reset(M)
    pol.act(1)
    pol.observe(cm.HOLD, ALARM)
    assert pol.llr > pol.upper / 2
    pol.observe(cm.HOLD, ALARM)
    assert pol.act(1) == cm.ROLLBACK


def test_sprt_ignores_terminal_symbol():
    pol = SprtPolicy()
    pol.reset(M)
    pol.act(0)
    pol.observe(cm.HOLD, REGRESSION_LIKE)
    before = pol.llr
    pol.observe(cm.HOLD, cm.TERMINAL_SYMBOL)
    assert pol.llr == before


def test_sprt_smoke_simulation_completes():
    eps = simulate.run(M, P, SprtPolicy(), n=5, seed=1)
    assert eps and all(e.outcome != "truncated" for e in eps)
