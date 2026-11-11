import numpy as np

from canary.models import canary as cm
from canary.policies import (
    ALL_NORMAL,
    AlphaVectorPolicy,
    BeliefThreshold,
    FixedSchedule,
    FlaggerThreshold,
)
from canary.solvers.qmdp import qmdp

P = cm.CanaryParams()
M = cm.canary_pomdp(P)
ALARM = 8  # err-severe/lat-severe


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
