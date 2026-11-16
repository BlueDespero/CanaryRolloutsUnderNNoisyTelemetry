"""Seeded Monte Carlo evaluation of rollout policies on the canary model.

* **Stratified by true health:** each health state gets the same number of
  episodes, and the overall figures are prior-weighted (AFDM eq. 14.4). Rare
  critical releases then get enough samples.
* **Observations** come from the raw-telemetry generator by default
  (``observations="telemetry"``): Binomial errors and Normal latency are sampled,
  then classified into symbols, so the evaluation does not use the planning
  model's floored observation table. ``observations="model"`` samples symbols
  from the model's own O instead; use it only to check a solver against its
  computed value.
* **Common random numbers:** an episode's randomness is keyed by
  (seed, health, episode, stage, visit). Two policies that watch the same stage
  for the n-th time see the same telemetry, even though their trajectories
  diverge, so differences between policies have small paired standard errors.
* **Assumed vs true world** (misspecification, decision D28): policies are
  prepared in the *assumed* world (``params`` and ``model``), but ``world`` can be
  a different *true* world. The true world produces the raw telemetry, the
  transitions and the rewards; the assumed world gives everything a policy sees:
  ``policy.reset(model)`` and the symbols, whose monitoring thresholds are
  calibrated to the assumed noise. Raw telemetry handed to ``see_telemetry`` is the
  true world's sample. ``world=None`` (or ``world == params``) is the usual
  well-specified evaluation. The noise streams do not depend on the world, so a
  policy sees the same random draws in every world (common random numbers across
  worlds as well as policies).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import Policy, terminal_index
from canary.pomdp import TabularPOMDP


@dataclass(frozen=True)
class Episode:
    health: int
    episode: int
    ret: float  # discounted return
    steps: int
    holds: int
    outcome: str  # "complete", "rollback" or "truncated"
    stage: int  # live stage index the release was at when the episode ended
    harm: float = 0.0  # harm to users in full-outage minutes, undiscounted (D48; cm.harm_table)


def _sample(p: np.ndarray, u: float) -> int:
    return min(int(np.searchsorted(np.cumsum(p), u, side="right")), len(p) - 1)


class _StageNoise:
    """One random stream per (episode, stage): the k-th draw is the k-th visit's noise."""

    def __init__(self, key: tuple[int, ...]):
        self.key, self.streams = key, {}

    def generator(self, stage: int) -> np.random.Generator:
        if stage not in self.streams:
            self.streams[stage] = np.random.default_rng((*self.key, stage))
        return self.streams[stage]


@lru_cache(maxsize=64)  # CanaryParams is frozen (hashable); the model is only read
def world_model(world: cm.CanaryParams) -> TabularPOMDP:
    """The true world's POMDP (its transitions and rewards), built once per process."""
    return cm.canary_pomdp(world)


@lru_cache(maxsize=64)
def world_harm(world: cm.CanaryParams) -> np.ndarray:
    """The true world's harm table (full-outage minutes per state and action), built once."""
    return cm.harm_table(world)


def _true_world(
    model: TabularPOMDP, params: cm.CanaryParams, world: cm.CanaryParams | None, observations: str
) -> tuple[cm.CanaryParams, TabularPOMDP]:
    """The world that generates telemetry and rewards, and its model."""
    if observations not in ("telemetry", "model"):
        raise ValueError(f"unknown observation mode {observations!r}")
    if world is None or world is params or world == params:
        return params, model
    if world.stages != params.stages:
        raise ValueError(f"the true world's stages {world.stages} differ from the assumed {params.stages}")
    if observations == "model":
        raise ValueError("observations='model' samples the assumed model's symbols; "
                         "a different true world needs observations='telemetry'")
    return world, world_model(world)


def run_episode(
    model: TabularPOMDP,
    params: cm.CanaryParams,
    policy: Policy,
    health: int,
    seed: int,
    episode: int,
    max_steps: int = 2000,
    observations: str = "telemetry",
    world: cm.CanaryParams | None = None,
) -> Episode:
    """One rollout of a release with true ``health``.

    ``model`` and ``params`` are the assumed world the policy was prepared in;
    ``world`` (default: ``params``) is the true world that produces the telemetry
    and the rewards (see the module docstring).
    """
    world, true_model = _true_world(model, params, world, observations)
    C = cm.n_stages(params)
    done, back = cm.done_stage(params), cm.rolled_back_stage(params)
    noise = _StageNoise((seed, health, episode))
    policy.reset(model)
    s = cm.state_index(params, health, 0)
    total, holds, harm = 0.0, 0, 0.0
    harm_of = world_harm(world)
    for t in range(max_steps):
        stage = s % C
        a = policy.act(stage)
        total += true_model.gamma**t * true_model.R[s, a]
        harm += harm_of[s, a]
        holds += a == cm.HOLD
        s_next = int(np.argmax(true_model.T[a, s]))
        if true_model.T[a, s, s_next] != 1.0:
            raise ValueError("the canary simulator expects deterministic transitions")
        next_stage = s_next % C
        if next_stage in (done, back):
            policy.observe(a, terminal_index(model))
            outcome = "complete" if next_stage == done else "rollback"
            return Episode(health, episode, total, t + 1, holds, outcome, stage, harm)
        rng = noise.generator(next_stage)
        if observations == "model":
            o = _sample(model.O[a, s_next], float(rng.random()))
        else:
            share = params.stages[next_stage]
            errors, shift = obs.sample_window(world.telemetry, share, health, rng)
            o = obs.classify(params.telemetry, share, errors, shift)
            policy.see_telemetry(obs.Telemetry(world.telemetry.n_requests(share), errors, shift))
        policy.observe(a, o)
        s = s_next
    return Episode(health, episode, total, max_steps, holds, "truncated", s % C, harm)


def run(
    model: TabularPOMDP,
    params: cm.CanaryParams,
    policy: Policy,
    n: int,
    seed: int,
    max_steps: int = 2000,
    observations: str = "telemetry",
    world: cm.CanaryParams | None = None,
) -> list[Episode]:
    """``n`` episodes for each true health state with non-zero prior probability.

    The true ``world`` (default: ``params``) decides which releases occur, so
    summarise the result with ``world.prior``.
    """
    world, _ = _true_world(model, params, world, observations)
    return [
        run_episode(model, params, policy, h, seed, i, max_steps, observations, world)
        for h in range(len(cm.HEALTH))
        if world.prior[h] > 0
        for i in range(n)
    ]


def summarise(episodes: list[Episode], prior) -> dict[str, float]:
    """Per-health metrics and prior-weighted overall return, with standard errors."""
    out: dict[str, float] = {}
    overall, overall_var = 0.0, 0.0
    harm_mean, harm_var = 0.0, 0.0
    for h, name in enumerate(cm.HEALTH):
        eps = [e for e in episodes if e.health == h]
        if not eps:
            continue
        ret = np.array([e.ret for e in eps])
        se = ret.std(ddof=1) / np.sqrt(len(ret))
        overall += prior[h] * ret.mean()
        overall_var += prior[h] ** 2 * se**2
        rolled = [e for e in eps if e.outcome == "rollback"]
        out[f"{name}_return"] = ret.mean()
        out[f"{name}_return_se"] = se
        out[f"{name}_rollback_rate"] = len(rolled) / len(eps)
        out[f"{name}_complete_rate"] = np.mean([e.outcome == "complete" for e in eps])
        out[f"{name}_truncated_rate"] = np.mean([e.outcome == "truncated" for e in eps])
        out[f"{name}_mean_steps"] = np.mean([e.steps for e in eps])
        out[f"{name}_mean_holds"] = np.mean([e.holds for e in eps])
        out[f"{name}_rollback_stage"] = np.mean([e.stage for e in rolled]) if rolled else np.nan
        harm = np.array([e.harm for e in eps])
        out[f"{name}_harm_minutes"] = harm.mean()  # full-outage minutes per release (D48)
        harm_mean += prior[h] * harm.mean()
        harm_var += prior[h] ** 2 * harm.var(ddof=1) / len(harm)
    out["return"] = overall
    out["return_se"] = float(np.sqrt(overall_var))
    # Prior-weighted harm per 100 releases, in full-outage minutes (D48).
    out["harm_minutes_per_100"] = 100 * harm_mean
    out["harm_minutes_per_100_se"] = 100 * float(np.sqrt(harm_var))
    # Headline rates; NaN for health states the scenario's prior excludes.
    out["false_rollback_rate"] = out.get("healthy_rollback_rate", np.nan)
    for name in cm.HEALTH[1:]:
        out[f"escape_rate_{name}"] = out.get(f"{name}_complete_rate", np.nan)
    return out


def paired_difference(a: list[Episode], b: list[Episode], prior) -> tuple[float, float]:
    """Prior-weighted mean of (a - b) returns over matched episodes, with its standard error."""
    if [(e.health, e.episode) for e in a] != [(e.health, e.episode) for e in b]:
        raise ValueError("paired_difference needs the same (health, episode) sequence in both runs")
    mean, var = 0.0, 0.0
    for h in sorted({e.health for e in a}):
        d = np.array([x.ret - y.ret for x, y in zip(a, b) if x.health == h])
        mean += prior[h] * d.mean()
        var += prior[h] ** 2 * d.var(ddof=1) / len(d)
    return float(mean), float(np.sqrt(var))
