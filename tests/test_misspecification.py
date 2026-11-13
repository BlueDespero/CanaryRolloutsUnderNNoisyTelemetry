"""Misspecification: policies prepared in an assumed world, evaluated in a true world."""

from dataclasses import replace

import numpy as np
import pytest

from canary.models import canary as cm

P = cm.CanaryParams()


def test_reward_unit_none_keeps_the_derived_cost_unit():
    assert P.reward_unit is None
    assert P.cost_unit == pytest.approx((0.05 - 0.001) * 60.0)


def test_reward_unit_pins_the_cost_unit_and_the_harm_prices():
    milder = replace(P.telemetry, error_rate=(0.001, 0.003, 0.02, 0.001))
    own = replace(P, telemetry=milder)
    pinned = replace(own, reward_unit=P.cost_unit)
    assert own.cost_unit == pytest.approx(0.019 * 60.0)
    assert pinned.cost_unit == P.cost_unit
    # A regression window costs the same in the pinned world as in the assumed one ...
    assert pinned.exposure(1, 0.5, 5.0) == pytest.approx(P.exposure(1, 0.5, 5.0))
    # ... and completion values are unchanged: critical at 100% is still -1.
    s = cm.state_index(pinned, 2, cm.done_stage(pinned) - 1)
    assert cm.canary_pomdp(pinned).R[s, cm.PROGRESS] == pytest.approx(-1.0 - P.time_cost)
    assert np.isfinite(cm.canary_pomdp(pinned).R).all()


# Simulator: the true world makes the telemetry and the rewards ---------------------------

from canary import simulate as sim  # noqa: E402
from canary.policies import FixedSchedule, FlaggerThreshold, SprtPolicy  # noqa: E402
from canary.static_policies import FlaggerStatic  # noqa: E402

# A realistic assumed world: drift, error-rate wobble, silent faults, in-flight cost.
REAL = replace(P, prior=cm.split_prior(0.15, 0.3), inflight_cost=0.005,
               telemetry=replace(P.telemetry, latency_drift=0.1, error_rate_cv=0.5))
REAL_M = cm.canary_pomdp(REAL)


def policies():
    return [FixedSchedule(windows=2), FlaggerThreshold(passes=1, failures=3), FlaggerStatic(), SprtPolicy()]


@pytest.mark.parametrize("pol", policies(), ids=lambda p: p.name)
def test_identical_world_reproduces_the_well_specified_episodes(pol):
    base = sim.run(REAL_M, REAL, pol, n=25, seed=5)
    assert sim.run(REAL_M, REAL, pol, n=25, seed=5, world=REAL) == base
    # Equal in every number but not ==, so the episodes go through the true-world path.
    same_numbers = replace(REAL, reward_unit=REAL.cost_unit)
    assert same_numbers != REAL
    assert sim.run(REAL_M, REAL, pol, n=25, seed=5, world=same_numbers) == base


def test_telemetry_comes_from_the_true_world():
    # Healthy releases that really fail like a critical bug: the Flagger gate, whose
    # thresholds are calibrated to the assumed world, rolls almost all of them back.
    loud = replace(P, telemetry=replace(P.telemetry, error_rate=(0.05, 0.003, 0.05, 0.001)),
                   reward_unit=P.cost_unit)  # its own unit would be 0 (no excess critical errors)
    pol = FlaggerThreshold(passes=1, failures=2)

    def rollbacks(world):
        eps = [sim.run_episode(cm.canary_pomdp(P), P, pol, 0, 1, i, world=world) for i in range(40)]
        return np.mean([e.outcome == "rollback" for e in eps])

    assert rollbacks(None) < 0.2
    assert rollbacks(loud) > 0.95


def test_rewards_come_from_the_true_world():
    # B0 bakes one window per stage and never rolls back: hold at 1%, progress four
    # times to 50%, then complete. On a regression every step pays the true world's
    # exposure, time cost and in-flight cost; the assumed world has neither changed cost.
    world = replace(P, time_cost=0.01, inflight_cost=0.02)
    ep = sim.run_episode(cm.canary_pomdp(P), P, FixedSchedule(windows=1), health=1, seed=0, episode=0,
                         world=world)
    windows = [0.01, 0.05, 0.10, 0.25, 0.50]  # stage served by each step before completion
    rewards = [-world.exposure(1, s, world.step_minutes) - 0.01 - 0.02 for s in windows]
    rewards.append(-world.regression_cost_ratio - 0.01)
    assert ep.outcome == "complete" and ep.steps == 6
    assert ep.ret == pytest.approx(sum(world.gamma**t * r for t, r in enumerate(rewards)))


def test_the_true_world_decides_which_releases_occur():
    world = replace(P, prior=(0.8, 0.1, 0.05, 0.05))  # the assumed world has no silent faults
    eps = sim.run(cm.canary_pomdp(P), P, FixedSchedule(windows=1), n=3, seed=0, world=world)
    assert sorted({e.health for e in eps}) == [0, 1, 2, 3]


def test_mismatched_stages_raise():
    world = replace(P, stages=(0.01, 0.1, 0.5))
    with pytest.raises(ValueError, match="stages"):
        sim.run_episode(cm.canary_pomdp(P), P, FixedSchedule(), 0, 0, 0, world=world)


def test_model_observations_need_the_assumed_world():
    world = replace(P, time_cost=0.01)
    with pytest.raises(ValueError, match="telemetry"):
        sim.run(cm.canary_pomdp(P), P, FixedSchedule(), n=1, seed=0, observations="model", world=world)
    sim.run(cm.canary_pomdp(P), P, FixedSchedule(), n=1, seed=0, observations="model", world=P)


# Experiment: prepared in the assumed world, evaluated in the true one ---------------------

import pickle  # noqa: E402

from canary import experiment as ex  # noqa: E402
from canary.solvers import sarsop  # noqa: E402
from canary.solvers.baws import baws  # noqa: E402

MILDER = replace(REAL, telemetry=replace(REAL.telemetry, error_rate=(0.001, 0.003, 0.02, 0.001)))


@pytest.fixture
def no_sarsop(monkeypatch):
    """Stand the blind BAWS policy in for SARSOP, so these tests run without the binary.

    (QMDP would be closer, but it holds forever on some releases.)
    """

    def fake_solve(model, precision=1e-4, timeout=60.0):
        q = baws(model)
        v = q.value(model.b0)
        return sarsop.SarsopResult(policy=q, lower=v, upper=v, converged=True, seconds=0.0, log="")

    monkeypatch.setattr(sarsop, "solve", fake_solve)


def test_priced_like_pins_the_assumed_unit_only_where_it_differs():
    world = ex.priced_like(MILDER, REAL)
    assert world.cost_unit == REAL.cost_unit and world.reward_unit == REAL.cost_unit
    assert ex.priced_like(world, REAL) is world
    noisier = replace(REAL, telemetry=replace(REAL.telemetry, latency_drift=0.18))
    assert ex.priced_like(noisier, REAL) is noisier  # same critical bug, same unit
    assert ex.priced_like(REAL, REAL) is REAL
    with pytest.raises(ValueError, match="prices harm"):
        ex.priced_like(replace(MILDER, reward_unit=1.0), REAL)


def test_a_solution_pickles(no_sarsop):
    sol = ex.solve_scenario(REAL, n_tune=2)
    back = pickle.loads(pickle.dumps(sol))
    assert back.params == sol.params and set(back.tuned) == set(ex.GRID)
    assert np.array_equal(back.sarsop.policy.alphas, sol.sarsop.policy.alphas)


def test_misspecified_in_an_identical_world_has_zero_regret(no_sarsop):
    sol, rows, _ = ex.solve_and_run(REAL, label={"x": 1}, n_tune=2, n_eval=15)
    reference = ex.solve_scenario(ex.priced_like(REAL, REAL), n_tune=2)
    mis, checks = ex.run_misspecified(sol, REAL, {"x": 1}, n_eval=15, reference=reference)
    own = {r["policy"]: r["return"] for r in rows}
    for r in mis:
        if r["prepared_in"] != "true world":
            assert r["return"] == own[r["policy"]]  # same numbers as the well-specified run
    assert checks["regret_sarsop"] == 0.0 and checks["regret_best_tuned"] == 0.0
    assert not checks["failed_checks"]


def test_misspecified_rows_label_preparation_and_regret(no_sarsop):
    sol = ex.solve_scenario(REAL, n_tune=2)
    world = ex.priced_like(MILDER, REAL)
    reference = ex.solve_scenario(world, n_tune=2)
    rows, checks = ex.run_misspecified(sol, MILDER, {"world": "milder"}, n_eval=15, reference=reference,
                                       bounds=True)
    by = {r["policy"]: r for r in rows}
    assert by["SARSOP"]["prepared_in"] == "assumed world" and by["QMDP"]["prepared_in"] == "assumed world"
    assert by[ex.MATCHED_SARSOP]["prepared_in"] == "true world"
    assert all(r["world"] == "milder" for r in rows)
    for fam, pol in sol.tuned.items():
        assert by[pol.name]["prepared_in"] == "assumed world"
        retuned = by[reference.tuned[fam].name + ex.MATCHED]
        assert by[pol.name]["regret"] == pytest.approx(retuned["return"] - by[pol.name]["return"])
    assert by["SARSOP"]["regret"] == pytest.approx(by[ex.MATCHED_SARSOP]["return"] - by["SARSOP"]["return"])
    defaults = [r for r in rows if r["prepared_in"] == "documented default"]
    assert len(defaults) == len(ex.defaults()) and all(np.isnan(r["regret"]) for r in defaults)
    assert checks["regret_sarsop"] == by["SARSOP"]["regret"]
    assert checks["best_tuned"] in {p.name for p in sol.tuned.values()}


def test_the_reference_must_be_solved_for_the_priced_world(no_sarsop):
    sol = ex.solve_scenario(REAL, n_tune=2)
    with pytest.raises(ValueError, match="reference"):
        ex.run_misspecified(sol, MILDER, {}, n_eval=5, reference=sol)
