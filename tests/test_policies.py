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
    StageBeliefBand,
    StageBeliefThreshold,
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


def test_cusum_rolls_back_on_alarms_and_progresses_after_bake():
    from canary.policies import CusumPolicy
    bad = CusumPolicy(h=3.0, bake=2)
    bad.reset(M)
    assert bad.act(0) == cm.HOLD  # nothing seen yet
    for _ in range(50):
        bad.observe(cm.HOLD, REGRESSION_LIKE)
        if bad.act(0) == cm.ROLLBACK:
            break
    assert bad.act(0) == cm.ROLLBACK

    ok = CusumPolicy(h=3.0, bake=2)
    ok.reset(M)
    ok.observe(cm.HOLD, ALL_NORMAL)
    assert ok.act(0) == cm.HOLD  # one window, bake is 2
    ok.observe(cm.HOLD, ALL_NORMAL)
    assert ok.act(0) == cm.PROGRESS
    ok.observe(cm.PROGRESS, ALL_NORMAL)  # the landing window counts at the new stage
    assert ok.stage == 1 and ok.seen == 1


def test_cusum_sum_never_goes_below_zero_and_carries_over_stages():
    from canary.policies import CusumPolicy
    pol = CusumPolicy(h=100.0, bake=1)
    pol.reset(M)
    for _ in range(20):
        pol.observe(cm.HOLD, ALL_NORMAL)
    assert pol.llr == 0.0  # calm windows cannot bank evidence of health
    pol.observe(cm.HOLD, REGRESSION_LIKE)
    up = pol.llr
    assert up > 0
    pol.observe(cm.PROGRESS, cm.TERMINAL_SYMBOL)  # a stage change does not reset the sum
    assert pol.llr == up


def test_cusum_detects_a_late_fault_faster_than_sprt_after_calm_windows():
    # After many calm windows SPRT's sum sits far below 0 (it banks health evidence);
    # CUSUM's sits at 0, so it needs fewer alarm windows. Both see the same stream.
    from canary.policies import CusumPolicy
    sprt, cusum = SprtPolicy(alpha=1e-4, beta=1e-4), CusumPolicy(h=math.log(1e4))
    for pol in (sprt, cusum):
        pol.reset(M)
        for _ in range(30):
            pol.observe(cm.HOLD, ALL_NORMAL)
    sprt.llr = max(sprt.llr, sprt.lower + 1e-9)  # keep SPRT testing (it would have progressed)
    counts = []
    for pol in (sprt, cusum):
        n = 0
        while pol.llr < math.log(1e4) and n < 100:
            pol.observe(cm.HOLD, REGRESSION_LIKE)
            n += 1
        counts.append(n)
    assert counts[1] <= counts[0]


def test_cusum_smoke_simulation_completes():
    from canary.policies import CusumPolicy
    eps = simulate.run(M, P, CusumPolicy(), n=5, seed=1)
    assert eps and all(e.outcome != "truncated" for e in eps)


def test_points_table_scores_alarms_up_and_normal_windows_down():
    from canary.policies import points_table
    pts = points_table(M)
    assert pts.shape == (M.n_states // len(cm.HEALTH), len(M.observations))
    assert (pts[:5, ALARM] > 0).all() and (pts[:5, ALL_NORMAL] < 0).all()
    assert (pts[:, cm.TERMINAL_SYMBOL] == 0).all()
    rounded = points_table(M, step=0.5)
    assert np.allclose(rounded * 2, np.round(rounded * 2))


def test_distilled_table_follows_its_thresholds_and_keeps_the_score_across_stages():
    from canary.policies import DistilledTable, points_table
    n = M.n_states // len(cm.HEALTH)
    pol = DistilledTable(progress_at=(0.0,) * n, rollback_at=(3.0,) * n)
    pol.reset(M)
    assert pol.act(0) == cm.PROGRESS  # score 0 is at the progress threshold
    pol.observe(cm.PROGRESS, REGRESSION_LIKE)
    assert pol.stage == 1 and math.isclose(pol.score, points_table(M)[1, REGRESSION_LIKE])
    while pol.act(1) != cm.ROLLBACK:
        pol.observe(cm.HOLD, ALARM)
    assert pol.score >= 3.0


def test_additive_points_are_error_points_plus_latency_points():
    from canary.policies import points_table
    pts = points_table(M, additive=True)[:, :-1]  # the default alphabet: 3 levels per channel
    C = pts.shape[0]
    grid = pts.reshape(C, 3, 3)
    # rank-one in the additive sense: grid[c, e, l] = err[c, e] + lat[c, l]
    err = grid[:, :, 0] - grid[:, 0, 0][:, None]
    lat = grid[:, 0, :]
    assert np.allclose(grid, err[:, :, None] + lat[:, None, :])


def test_stage_threshold_with_equal_thresholds_is_b7():
    """D77: one threshold per stage, all equal, acts exactly as B7 on the same episodes."""
    n = len(P.stages)
    a = simulate.run(M, P, BeliefThreshold(theta=0.3), 30, 5)
    b = simulate.run(M, P, StageBeliefThreshold(thetas=(0.3,) * n), 30, 5)
    assert [e.ret for e in a] == [e.ret for e in b]


def test_stage_band_holds_between_its_thresholds():
    n = len(P.stages)
    pol = StageBeliefBand(progress_below=(0.01,) * n, rollback_above=(0.9,) * n)
    pol.reset(M)
    assert pol.act(0) == cm.HOLD  # the prior P(bad) is above 0.01 and below 0.9
    pol = StageBeliefBand(progress_below=(0.5,) * n, rollback_above=(0.9,) * n)
    pol.reset(M)
    assert pol.act(0) == cm.PROGRESS
    pol = StageBeliefBand(progress_below=(0.0,) * n, rollback_above=(0.001,) * n)
    pol.reset(M)
    assert pol.act(0) == cm.ROLLBACK
