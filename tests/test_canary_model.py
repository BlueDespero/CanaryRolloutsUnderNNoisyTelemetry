import numpy as np
import pytest

from canary.models import canary as cm

P = cm.CanaryParams()
M = cm.canary_pomdp(P)
DONE, BACK = cm.done_stage(P), cm.rolled_back_stage(P)


def s(h, c):
    return cm.state_index(P, h, c)


def test_model_is_valid_with_28_states_and_10_observations():
    M.validate()
    assert (M.n_states, M.n_actions, M.n_observations) == (28, 3, 10)
    assert M.terminal.sum() == 8
    np.testing.assert_allclose(M.b0[[s(h, 0) for h in range(4)]], P.prior)


@pytest.mark.parametrize("h", range(4))
def test_transitions_keep_health_and_move_stage(h):
    for c in range(len(P.stages)):
        assert M.T[cm.PROGRESS, s(h, c), s(h, c + 1)] == 1.0
        assert M.T[cm.HOLD, s(h, c), s(h, c)] == 1.0
        assert M.T[cm.ROLLBACK, s(h, c), s(h, BACK)] == 1.0


def test_completion_rewards_use_the_normalisation():
    last = len(P.stages) - 1
    assert M.R[s(0, last), cm.PROGRESS] == pytest.approx(P.healthy_completion - P.time_cost)
    assert M.R[s(1, last), cm.PROGRESS] == pytest.approx(-P.regression_cost_ratio - P.time_cost)
    assert M.R[s(2, last), cm.PROGRESS] == pytest.approx(-1.0 - P.time_cost)


def test_exposure_matches_derived_per_step_costs():
    # Research: critical 0.083 x share, regression 0.0034 x share per 5-minute step.
    assert P.exposure(2, 1.0, 5) == pytest.approx(0.0833, abs=1e-4)
    assert P.exposure(1, 1.0, 5) == pytest.approx(0.0034, abs=1e-4)
    assert P.exposure(0, 1.0, 5) == 0.0


def test_rolling_back_a_healthy_release_costs_and_bad_ones_only_pay_residual():
    assert M.R[s(0, 2), cm.ROLLBACK] == pytest.approx(-P.false_rollback)
    assert M.R[s(2, 2), cm.ROLLBACK] == pytest.approx(-P.exposure(2, 0.10, 5))


def test_observations_come_from_the_landing_stage():
    # Holding at 1% vs progressing 1% -> 5% must draw from different stages' telemetry.
    assert not np.allclose(M.O[cm.HOLD, s(1, 0)], M.O[cm.HOLD, s(1, 1)])
    np.testing.assert_array_equal(M.O[:, s(0, DONE), cm.TERMINAL_SYMBOL], 1.0)
    assert (M.O[:, s(0, 0), cm.TERMINAL_SYMBOL] == 0).all()


def test_silent_faults_emit_healthy_telemetry_but_cost_at_completion():
    for c in range(len(P.stages)):
        np.testing.assert_allclose(M.O[cm.HOLD, s(3, c)], M.O[cm.HOLD, s(0, c)])
    last = len(P.stages) - 1
    assert M.R[s(3, last), cm.PROGRESS] == pytest.approx(-P.silent_cost_ratio - P.time_cost)


def test_inflight_cost_applies_to_bad_releases_only():
    from dataclasses import replace

    m = cm.canary_pomdp(replace(P, inflight_cost=0.01))
    assert m.R[s(0, 1), cm.HOLD] == pytest.approx(M.R[s(0, 1), cm.HOLD])
    for h in (1, 2, 3):
        assert m.R[s(h, 1), cm.HOLD] == pytest.approx(M.R[s(h, 1), cm.HOLD] - 0.01)
        assert m.R[s(h, 1), cm.ROLLBACK] == pytest.approx(M.R[s(h, 1), cm.ROLLBACK])


def test_deployed_silent_fault_harms_users_like_a_regression():
    # Decision D30: silent faults have healthy telemetry but still cost users per window.
    from dataclasses import replace

    params = replace(cm.CanaryParams(), prior=cm.split_prior(0.15, 0.3), inflight_cost=0.005)
    model = cm.canary_pomdp(params)
    for c in range(len(params.stages)):
        silent, regression = cm.state_index(params, 3, c), cm.state_index(params, 1, c)
        assert model.R[silent, cm.HOLD] == pytest.approx(model.R[regression, cm.HOLD])
        assert model.R[silent, cm.HOLD] < model.R[cm.state_index(params, 0, c), cm.HOLD]
    off = cm.canary_pomdp(replace(params, silent_harm_ratio=0.0))
    s0 = cm.state_index(params, 3, 2)
    assert off.R[s0, cm.HOLD] > model.R[s0, cm.HOLD]
