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


class Scripted(Policy):
    """Plays a fixed action sequence and records (stage reached, observation) pairs."""

    name = "scripted"

    def __init__(self, actions):
        self.actions = actions

    def reset(self, model):
        self.t, self.stage, self.seen = 0, 0, []

    def act(self, stage):
        self.stage = stage
        a = self.actions[min(self.t, len(self.actions) - 1)]
        self.t += 1
        return a

    def observe(self, action, observation):
        landed = self.stage + 1 if action == cm.PROGRESS else self.stage
        self.seen.append((landed, observation))


@pytest.mark.parametrize("mode", ["telemetry", "model"])
def test_common_random_numbers_follow_stage_visits_across_trajectories(mode):
    # A holds twice at 1% before progressing; B progresses at once. Their trajectories
    # differ in timing, but their first window at 5% must be the same draw.
    a = Scripted([cm.HOLD, cm.HOLD, cm.PROGRESS, cm.ROLLBACK])
    b = Scripted([cm.PROGRESS, cm.HOLD, cm.ROLLBACK])
    for pol in (a, b):
        sim.run_episode(M, P, pol, health=1, seed=7, episode=3, observations=mode)
    first_at_5 = [next(o for c, o in pol.seen if c == 1) for pol in (a, b)]
    assert first_at_5[0] == first_at_5[1]


def test_telemetry_mode_never_emits_floor_only_symbols_for_healthy_high_stages():
    # With the planning model's 1e-3 floor, a healthy release at 50% could emit
    # err-severe symbols; raw telemetry essentially never does.
    severe_errors = {6, 7, 8}
    pol = Scripted([cm.PROGRESS] * 4 + [cm.HOLD] * 50 + [cm.ROLLBACK])
    seen = []
    for i in range(20):
        sim.run_episode(M, P, pol, health=0, seed=3, episode=i, observations="telemetry")
        seen += [o for c, o in pol.seen if c == 4]
    assert not severe_errors & set(seen)


def test_paired_difference_rejects_misaligned_runs():
    a = sim.run(M, P, FixedSchedule(windows=1), n=5, seed=1)
    b = sim.run(M, P, FixedSchedule(windows=1), n=6, seed=1)
    with pytest.raises(ValueError, match="same"):
        sim.paired_difference(a, b, P.prior)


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


def test_summary_reports_silent_escapes_and_tolerates_missing_healths():
    from dataclasses import replace

    p = replace(P, prior=(0.9, 0.0, 0.0, 0.1))  # only healthy and silent releases
    m = cm.canary_pomdp(p)
    s = sim.summarise(sim.run(m, p, FixedSchedule(windows=1), n=20, seed=2), p.prior)
    assert s["escape_rate_silent"] == 1.0  # nothing can tell a silent fault apart
    assert np.isnan(s["escape_rate_regression"]) and np.isnan(s["escape_rate_critical"])
