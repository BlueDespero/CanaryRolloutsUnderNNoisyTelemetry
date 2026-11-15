"""Harm in full-outage minutes (decision D48) and the harm weight for Pareto sweeps."""

from dataclasses import replace

import numpy as np
import pytest

from canary import simulate as sim
from canary.models import canary as cm
from canary.policies import FixedSchedule, Policy

P = replace(cm.CanaryParams(), prior=cm.split_prior(0.15, 0.3))
M = cm.canary_pomdp(P)


def test_schedule_harm_matches_hand_computation():
    # B0, one window per stage, on a regression: hold at 1%, then progress through 5, 10,
    # 25, 50 and complete. Each window costs excess error x share x 5 min; reaching 100%
    # costs the regression's share of the critical outage (cost ratio 1 x 2.94 minutes).
    ep = sim.run_episode(M, P, FixedSchedule(windows=1), health=1, seed=0, episode=0)
    excess = P.telemetry.error_rate[1] - P.telemetry.error_rate[0]
    windows = excess * 5 * (0.01 + 0.05 + 0.10 + 0.25 + 0.50)
    assert ep.outcome == "complete"
    assert ep.harm == pytest.approx(windows + P.regression_cost_ratio * P.cost_unit)
    assert P.cost_unit == pytest.approx(0.049 * 60)


def test_healthy_releases_do_no_harm_and_silent_harms_like_a_regression():
    H = cm.harm_table(P)
    C = cm.n_stages(P)
    assert (H[:C] == 0).all()  # healthy
    np.testing.assert_allclose(H[3 * C: 4 * C], H[C: 2 * C])  # silent = regression (D30, ratios 1)


class RollbackAt(Policy):
    name = "rollback-at"

    def __init__(self, stage):
        self.target = stage

    def reset(self, model):
        pass

    def act(self, stage):
        return cm.ROLLBACK if stage == self.target else cm.PROGRESS

    def observe(self, action, observation):
        pass


def test_rollback_harm_counts_canary_windows_and_the_shift_back():
    ep = sim.run_episode(M, P, RollbackAt(2), health=2, seed=0, episode=0)  # critical, back at 10%
    excess = P.telemetry.error_rate[2] - P.telemetry.error_rate[0]
    expected = excess * (5 * (0.05 + 0.10) + P.residual_rollback_minutes * 0.10)
    assert ep.outcome == "rollback" and ep.harm == pytest.approx(expected)


def test_harm_weight_scales_only_the_harm_terms_of_the_reward():
    heavy = cm.canary_pomdp(replace(P, harm_weight=2.0))
    H = cm.harm_table(P) / P.cost_unit  # harm in reward units
    np.testing.assert_allclose(heavy.R - M.R, -H, atol=1e-12)  # twice the harm = one more H
    np.testing.assert_array_equal(cm.harm_table(replace(P, harm_weight=2.0)), cm.harm_table(P))


def test_harm_stays_physical_when_the_reward_unit_is_pinned():
    # A milder critical bug (2% excess errors) priced in the assumed world's unit (D36):
    # the reward changes currency, but a shipped critical bug harms users for 2% x 60 min.
    rates = list(P.telemetry.error_rate)
    rates[2] = rates[0] + 0.02
    tel = replace(P.telemetry, error_rate=tuple(rates))
    world = replace(P, telemetry=tel, reward_unit=P.cost_unit)
    H = cm.harm_table(world)
    s = cm.state_index(world, 2, len(world.stages) - 1)  # critical at 50%
    assert H[s, cm.PROGRESS] == pytest.approx(0.02 * 60)
    assert world.cost_unit == pytest.approx(P.cost_unit)


def test_summary_reports_harm_per_100_releases():
    eps = sim.run(M, P, FixedSchedule(windows=1), 3, seed=1)
    out = sim.summarise(eps, P.prior)
    expected = 100 * sum(p * np.mean([e.harm for e in eps if e.health == h]) for h, p in enumerate(P.prior) if p > 0)
    assert out["harm_minutes_per_100"] == pytest.approx(expected)
