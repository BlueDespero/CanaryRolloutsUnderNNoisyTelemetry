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

import math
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


def terminal_index(model: TabularPOMDP | None) -> int:
    """The model's terminal observation (last; its index depends on the alphabet, D35)."""
    return TERMINAL_SYMBOL if model is None else len(model.observations) - 1


def _require_default_alphabet(model: TabularPOMDP, name: str) -> None:
    """Rules that read the symbol layout itself (B1, Kayenta) are defined on the 9 default symbols."""
    if model is not None and len(model.observations) != TERMINAL_SYMBOL + 1:
        raise ValueError(f"{name} reads the default 9-symbol alphabet; this model has "
                         f"{len(model.observations) - 1} symbols (tuned alphabets are SARSOP's, D35)")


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
class StageBeliefThreshold(_BeliefTracking):
    """B7 with one threshold per stage (decision D77): roll back when P(bad) > ``thetas[stage]``.

    Like B7 it tracks the exact belief, never holds and never looks ahead; only the
    threshold may differ by stage. It tests whether stage-dependent thresholds, rather
    than lookahead, explain SARSOP's lead over B7 in the ladder.
    """

    thetas: tuple[float, ...] = ()
    name: str = "B7 per-stage threshold"

    def act(self, stage: int) -> int:
        return ROLLBACK if p_bad(self.b) > self.thetas[stage] else PROGRESS


@dataclass
class StageBeliefBand(_BeliefTracking):
    """Two thresholds per stage on the exact belief, with hold (decision D77).

    Roll back when P(bad) > ``rollback_above[stage]``, progress when P(bad) is at most
    ``progress_below[stage]``, hold otherwise. This is the shape SARSOP's policy takes on
    the belief (its distilled table, D57), but with thresholds tuned directly by search
    instead of found by planning: the strongest no-lookahead rule on the belief.
    """

    progress_below: tuple[float, ...] = ()
    rollback_above: tuple[float, ...] = ()
    name: str = "belief band per stage"

    def act(self, stage: int) -> int:
        pb = p_bad(self.b)
        if pb > self.rollback_above[stage]:
            return ROLLBACK
        if pb <= self.progress_below[stage]:
            return PROGRESS
        return HOLD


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
        _require_default_alphabet(model, self.name)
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


@dataclass
class SprtPolicy(Policy):
    """B6, a per-stage Wald sequential probability ratio test (Wald 1945).

    Window by window it adds up how much more likely the evidence is under
    "bad" than under "healthy", and decides when that sum crosses a limit: at
    or above ``log((1 - beta) / alpha)`` roll back, at or below
    ``log(beta / (1 - alpha))`` progress, in between hold.

    "Bad" (H1) is the prior-weighted mix of the *visible* bad states, regression and
    critical: a test against regression alone would ignore the severe-error symbols
    a critical bug produces (their floored probabilities are equal under healthy and
    regression). Silent faults look healthy, so no telemetry test can include them.
    The likelihoods come from the planning model's (floored) observation table, as
    for the belief-based policies.

    The sum restarts at 0 after each progress; the landing window's observation is
    the first evidence at the new stage. With no observation yet the sum is 0, which
    lies between the limits, so the first step holds, like ``FlaggerThreshold``.
    Sequential tests of this kind are what the plan's baseline table cites for
    production canary analysis (Uber, arXiv:1905.10493).
    """

    alpha: float = 0.05
    beta: float = 0.2
    name: str = "B6 SPRT"

    def __post_init__(self):
        if not (0 < self.alpha < 1 and 0 < self.beta < 1 and self.alpha + self.beta < 1):
            raise ValueError(f"SPRT needs 0 < alpha, beta and alpha + beta < 1, got {self.alpha}, {self.beta}")

    @property
    def upper(self) -> float:
        return math.log((1 - self.beta) / self.alpha)

    @property
    def lower(self) -> float:
        return math.log(self.beta / (1 - self.alpha))

    def reset(self, model: TabularPOMDP) -> None:
        self.model = model
        self.terminal = terminal_index(model)
        self.n_stages = model.n_states // len(HEALTH)
        self.llr = 0.0
        self.stage = 0
        # H1 weights: the prior of regression and critical (stage-0 slice of b0).
        C = self.n_stages
        w = np.array([model.b0[HEALTH.index(h) * C] for h in ("regression", "critical")])
        self.bad_weights = w / w.sum() if w.sum() > 0 else np.array([1.0, 0.0])

    def act(self, stage: int) -> int:
        self.stage = stage
        if self.llr >= self.upper:
            return ROLLBACK
        if self.llr <= self.lower:
            return PROGRESS
        return HOLD

    def observe(self, action: int, observation: int) -> None:
        if action == PROGRESS:
            self.llr = 0.0
            self.stage += 1
        if observation == self.terminal:
            return
        self.llr += self.log_ratio(action, observation)

    def log_ratio(self, action: int, observation: int) -> float:
        """log P(o | bad) - log P(o | healthy) at the current stage."""
        C, O = self.n_stages, self.model.O
        s_ok = HEALTH.index("healthy") * C + self.stage
        s_bad = [HEALTH.index(h) * C + self.stage for h in ("regression", "critical")]
        p_bad = float(self.bad_weights @ O[action, s_bad, observation])
        # Guard against log(0) for models built without an observation floor.
        return math.log(max(p_bad, 1e-12)) - math.log(max(float(O[action, s_ok, observation]), 1e-12))


@dataclass
class CusumPolicy(SprtPolicy):
    """B8, Page's CUSUM (Page 1954): an SPRT whose sum forgets old calm evidence.

    Each window adds the same log likelihood ratio as :class:`SprtPolicy` (bad = the
    prior mix of regression and critical), but the sum never drops below 0:
    ``S = max(0, S + llr)``. A long calm stretch therefore cannot bank evidence of
    health, so a fault that starts mid-rollout is caught as fast as one present from
    the start. That is the textbook change-detection rule, the minimax-optimal test for
    a change at an unknown time (Lorden 1971), unlike the POMDP, which assumes the
    health is fixed for the whole rollout (decisions D16, D55, D57). The sum carries
    over stage changes.

    Roll back once ``S >= h``. Otherwise progress once ``bake`` windows have been seen
    at the current stage and ``S <= clear * h`` (``clear`` = 1: progress whenever no
    alarm; 0: only with no outstanding suspicion). Otherwise hold.
    """

    h: float = 4.0
    bake: int = 1
    clear: float = 1.0
    name: str = "B8 CUSUM"

    def __post_init__(self):
        if self.h <= 0 or self.bake < 1 or not 0 <= self.clear <= 1:
            raise ValueError(f"CUSUM needs h > 0, bake >= 1 and 0 <= clear <= 1, got {self.h}, {self.bake}, {self.clear}")

    def reset(self, model: TabularPOMDP) -> None:
        super().reset(model)
        self.seen = 0  # windows observed at the current stage

    def act(self, stage: int) -> int:
        self.stage = stage
        if self.llr >= self.h:
            return ROLLBACK
        if self.seen >= self.bake and self.llr <= self.clear * self.h:
            return PROGRESS
        return HOLD

    def observe(self, action: int, observation: int) -> None:
        if action == PROGRESS:
            self.stage += 1
            self.seen = 0
        if observation == self.terminal:
            return
        self.seen += 1
        self.llr = max(0.0, self.llr + self.log_ratio(action, observation))


def points_table(model: TabularPOMDP, step: float = 0.0, additive: bool = False) -> np.ndarray:
    """Per landing stage and symbol: log P(symbol | visible bug) - log P(symbol | healthy).

    "Visible bug" is the prior mix of regression and critical, as in :class:`SprtPolicy`.
    Rows are stages (a symbol is scored at the stage the window was seen), columns the
    model's symbols (the terminal symbol scores 0). ``step`` > 0 rounds the points to
    multiples of ``step`` nats, so the table can be printed and added up by hand.
    ``additive``: score each channel on its own (the error level's points plus the
    latency level's points, from each channel's marginal probabilities), so a stage needs
    2 x levels numbers instead of levels^2.
    """
    C = model.n_states // len(HEALTH)
    w = np.array([model.b0[HEALTH.index(h) * C] for h in ("regression", "critical")])
    w = w / w.sum() if w.sum() > 0 else np.array([1.0, 0.0])
    a = HOLD  # the observation table does not depend on the action that led to the state
    pts = np.zeros((C, model.O.shape[2]))
    for c in range(C):
        p_ok = model.O[a, HEALTH.index("healthy") * C + c]
        p_bad = sum(wi * model.O[a, HEALTH.index(h) * C + c] for wi, h in zip(w, ("regression", "critical")))
        pts[c] = np.log(np.maximum(p_bad, 1e-12)) - np.log(np.maximum(p_ok, 1e-12))
        if additive:
            L = int(round(np.sqrt(model.O.shape[2] - 1)))  # symbol = error level * L + latency level
            q_ok, q_bad = p_ok[:-1].reshape(L, L), p_bad[:-1].reshape(L, L)
            err = np.log(np.maximum(q_bad.sum(1), 1e-12)) - np.log(np.maximum(q_ok.sum(1), 1e-12))
            lat = np.log(np.maximum(q_bad.sum(0), 1e-12)) - np.log(np.maximum(q_ok.sum(0), 1e-12))
            if step > 0:
                err, lat = np.round(err / step) * step, np.round(lat / step) * step
            pts[c, :-1] = (err[:, None] + lat[None, :]).ravel()
    pts[:, terminal_index(model)] = 0.0
    if step > 0 and not additive:
        pts = np.round(pts / step) * step
    return pts


@dataclass
class DistilledTable(Policy):
    """SARSOP's policy distilled into a points table and two thresholds per stage (decision D57).

    A running score adds each window's points (:func:`points_table`, from the model's
    observation table) and is never reset: the health is fixed for the rollout, as in
    the POMDP, so evidence from earlier stages still counts. At stage c the rule rolls
    back if the score is at least ``rollback_at[c]``, progresses if it is at most
    ``progress_at[c]``, and holds otherwise. The thresholds are fitted to imitate
    SARSOP's actions (``scripts/distill_policy.py``), in the spirit of VIPER (Bastani et
    al. 2018): a small rule a release engineer can read, check and run without a solver.
    """

    progress_at: tuple[float, ...] = ()
    rollback_at: tuple[float, ...] = ()
    step: float = 0.0
    additive: bool = False
    name: str = "SARSOP distilled table"

    def reset(self, model: TabularPOMDP) -> None:
        self.points = points_table(model, self.step, self.additive)
        self.terminal = terminal_index(model)
        self.score = 0.0
        self.stage = 0

    def act(self, stage: int) -> int:
        self.stage = stage
        if self.score >= self.rollback_at[stage]:
            return ROLLBACK
        if self.score <= self.progress_at[stage]:
            return PROGRESS
        return HOLD

    def observe(self, action: int, observation: int) -> None:
        if action == PROGRESS:
            self.stage += 1
        if observation == self.terminal:
            return
        self.score += self.points[self.stage, observation]
