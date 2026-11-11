"""Rollout policies: the POMDP's alpha-vector policy and the baselines.

All policies share one interface, driven by the simulator:

* ``reset(model)`` at the start of an episode;
* ``act(stage)`` returns an action index, given the observed stage;
* ``observe(action, observation)`` after every step;
* ``see_telemetry(telemetry)`` with the raw window (requests, errors, latency
  shift) just before ``observe``, for rules that threshold raw metrics.

Each baseline only uses information its real counterpart has. Threshold rules
see the telemetry symbols; only belief-based policies run the Bayes filter.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from canary import belief as bayes
from canary.models.canary import HEALTH, HOLD, PROGRESS, ROLLBACK, TERMINAL_SYMBOL
from canary.pomdp import TabularPOMDP
from canary.solvers.alpha import AlphaVectors

ALL_NORMAL = 0  # symbol index of err-normal/lat-normal


def p_bad(b: np.ndarray) -> float:
    """P(release is not healthy) under a canary-model belief (health-major state layout)."""
    return float(1.0 - b[: len(b) // len(HEALTH)].sum())


class Policy:
    name: str = "policy"

    def reset(self, model: TabularPOMDP) -> None:  # pragma: no cover - interface
        raise NotImplementedError

    def act(self, stage: int) -> int:  # pragma: no cover - interface
        raise NotImplementedError

    def observe(self, action: int, observation: int) -> None:  # pragma: no cover - interface
        raise NotImplementedError

    def see_telemetry(self, telemetry) -> None:
        """Raw window telemetry, delivered before ``observe``; ignored unless a policy needs it."""


class _BeliefTracking(Policy):
    """Keeps the exact belief over the full state (AFDM eq. 19.7)."""

    def reset(self, model: TabularPOMDP) -> None:
        self.model, self.b = model, model.b0.copy()

    def observe(self, action: int, observation: int) -> None:
        self.b = bayes.update(self.model, self.b, action, observation)


@dataclass
class AlphaVectorPolicy(_BeliefTracking):
    """Greedy policy of an alpha-vector value function (SARSOP, QMDP, FIB)."""

    alphas: AlphaVectors
    name: str = "alpha"

    def act(self, stage: int) -> int:
        return self.alphas.action(self.b)


@dataclass
class BeliefThreshold(_BeliefTracking):
    """B7, a myopic belief threshold: roll back when P(bad) > theta, otherwise progress.

    It tracks the belief exactly but never looks ahead or holds. Comparing it
    with the POMDP separates the value of lookahead from the value of belief tracking.
    """

    theta: float = 0.5
    name: str = "B7 belief-threshold"

    def act(self, stage: int) -> int:
        return ROLLBACK if p_bad(self.b) > self.theta else PROGRESS


@dataclass
class FixedSchedule(Policy):
    """B0: bake ``windows`` analysis windows per stage, then progress; never roll back.

    The shape of AWS CodeDeploy canary/linear configs and Argo pause steps.
    """

    windows: int = 1
    name: str = "B0 fixed-schedule"

    def reset(self, model: TabularPOMDP) -> None:
        self.seen = 0  # windows observed at the current stage

    def act(self, stage: int) -> int:
        return PROGRESS if self.seen >= self.windows else HOLD

    def observe(self, action: int, observation: int) -> None:
        self.seen = 1 if action == PROGRESS else self.seen + 1


@dataclass
class FlaggerThreshold(Policy):
    """B1, Flagger-style analysis (docs.flagger.app, "how it works").

    Every analysis window passes if both signals are normal. After ``passes``
    passing windows at a stage the canary advances. Each failing window adds to a
    failure counter that never resets during the rollout, and the canary rolls
    back once it reaches ``failures``. Until the current stage has been observed,
    the policy waits (hold).
    """

    passes: int = 1
    failures: int = 10
    name: str = field(default="B1 flagger")

    def reset(self, model: TabularPOMDP) -> None:
        self.passed = 0
        self.failed = 0
        self.observed_here = False

    def act(self, stage: int) -> int:
        if self.failed >= self.failures:
            return ROLLBACK
        if self.observed_here and self.passed >= self.passes:
            return PROGRESS
        return HOLD

    def observe(self, action: int, observation: int) -> None:
        if action == PROGRESS:
            self.passed, self.observed_here = 0, False
        if observation == TERMINAL_SYMBOL:
            return
        self.observed_here = True
        if observation == ALL_NORMAL:
            self.passed += 1
        else:
            self.failed += 1


