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
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import Policy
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


def run_episode(
    model: TabularPOMDP,
    params: cm.CanaryParams,
    policy: Policy,
    health: int,
    seed: int,
    episode: int,
    max_steps: int = 2000,
    observations: str = "telemetry",
) -> Episode:
    if observations not in ("telemetry", "model"):
        raise ValueError(f"unknown observation mode {observations!r}")
    C = cm.n_stages(params)
    done, back = cm.done_stage(params), cm.rolled_back_stage(params)
    noise = _StageNoise((seed, health, episode))
    policy.reset(model)
    s = cm.state_index(params, health, 0)
    total, holds = 0.0, 0
    for t in range(max_steps):
        stage = s % C
        a = policy.act(stage)
        total += model.gamma**t * model.R[s, a]
        holds += a == cm.HOLD
        s_next = int(np.argmax(model.T[a, s]))
        if model.T[a, s, s_next] != 1.0:
            raise ValueError("the canary simulator expects deterministic transitions")
        next_stage = s_next % C
        if next_stage in (done, back):
            policy.observe(a, cm.TERMINAL_SYMBOL)
            outcome = "complete" if next_stage == done else "rollback"
            return Episode(health, episode, total, t + 1, holds, outcome, stage)
        rng = noise.generator(next_stage)
        if observations == "model":
            o = _sample(model.O[a, s_next], float(rng.random()))
        else:
            share = params.stages[next_stage]
            errors, shift = obs.sample_window(params.telemetry, share, health, rng)
            o = obs.classify(params.telemetry, share, errors, shift)
            policy.see_telemetry(obs.Telemetry(params.telemetry.n_requests(share), errors, shift))
        policy.observe(a, o)
        s = s_next
    return Episode(health, episode, total, max_steps, holds, "truncated", s % C)


def run(
    model: TabularPOMDP,
    params: cm.CanaryParams,
    policy: Policy,
    n: int,
    seed: int,
    max_steps: int = 2000,
    observations: str = "telemetry",
) -> list[Episode]:
    """``n`` episodes for each true health state with non-zero prior probability."""
    return [
        run_episode(model, params, policy, h, seed, i, max_steps, observations)
        for h in range(len(cm.HEALTH))
        if params.prior[h] > 0
        for i in range(n)
    ]


def summarise(episodes: list[Episode], prior) -> dict[str, float]:
    """Per-health metrics and prior-weighted overall return, with standard errors."""
    out: dict[str, float] = {}
    overall, overall_var = 0.0, 0.0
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
    out["return"] = overall
    out["return_se"] = float(np.sqrt(overall_var))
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
