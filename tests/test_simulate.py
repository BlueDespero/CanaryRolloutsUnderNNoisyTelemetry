import numpy as np
import pytest

from canary import simulate as sim
from canary.models import canary as cm
from canary.policies import FixedSchedule, FlaggerThreshold, Policy

P = cm.CanaryParams()
M = cm.canary_pomdp(P)


def test_deterministic_schedule_return_matches_hand_computation():
    # B0 with one window per stage on a healthy release: hold at 1%, then progress
    # through 5, 10, 25, 50 and complete. Every step costs the time cost; the last
    # step also earns the healthy completion value.
    ep = sim.run_episode(M, P, FixedSchedule(windows=1), health=0, seed=0, episode=0)
    rewards = [-P.time_cost] * 5 + [P.healthy_completion - P.time_cost]
    expected = sum(P.gamma**t * r for t, r in enumerate(rewards))
    assert ep.outcome == "complete"
    assert ep.steps == 6 and ep.holds == 1
    assert ep.ret == pytest.approx(expected)


class Recorder(Policy):
    """Holds at 1% for three windows, then rolls back, recording what it saw."""

    name = "recorder"

    def reset(self, model):
        self.seen = []

    def act(self, stage):
        return cm.HOLD if len(self.seen) < 3 else cm.ROLLBACK

    def observe(self, action, observation):
        self.seen.append(observation)


def test_common_random_numbers_give_same_telemetry_per_stage_visit():
    a, b = Recorder(), Recorder()
    sim.run_episode(M, P, a, health=1, seed=7, episode=3)
    sim.run_episode(M, P, b, health=1, seed=7, episode=3)
    assert a.seen == b.seen
    c = Recorder()
    sim.run_episode(M, P, c, health=1, seed=7, episode=4)
    assert len(c.seen) == 4  # different episode, independent noise (no assertion on values)


def test_summary_and_paired_difference():
    eps_a = sim.run(M, P, FlaggerThreshold(passes=1, failures=2), n=200, seed=1)
    eps_b = sim.run(M, P, FixedSchedule(windows=1), n=200, seed=1)
    s = sim.summarise(eps_a, P.prior)
    assert 0 <= s["false_rollback_rate"] <= 1
    assert s["escape_rate_critical"] < 0.05  # critical is loud at every stage
    assert sim.summarise(eps_b, P.prior)["escape_rate_critical"] == 1.0  # B0 never rolls back
    diff, se = sim.paired_difference(eps_a, eps_b, P.prior)
    assert diff == pytest.approx(s["return"] - sim.summarise(eps_b, P.prior)["return"])
    assert se > 0 and np.isfinite(se)
