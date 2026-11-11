import numpy as np
import pytest

from canary.models import canary as cm

P = cm.CanaryParams()
M = cm.canary_pomdp(P)
DONE, BACK = cm.done_stage(P), cm.rolled_back_stage(P)


def s(h, c):
    return cm.state_index(P, h, c)


def test_model_is_valid_with_21_states_and_10_observations():
    M.validate()
    assert (M.n_states, M.n_actions, M.n_observations) == (21, 3, 10)
    assert M.terminal.sum() == 6
    np.testing.assert_allclose(M.b0[[s(0, 0), s(1, 0), s(2, 0)]], P.prior)


@pytest.mark.parametrize("h", range(3))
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
