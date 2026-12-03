"""The 21-state canary rollout POMDP (Iteration 1).

States are (health, stage) pairs: health in {healthy, regression, critical,
silent} is hidden and static within a rollout (a silent fault is bad but leaves
the monitored telemetry unchanged); stage in {1, 5, 10, 25, 50, 100%,
RolledBack} is observed. 100% and RolledBack are absorbing with zero reward.

Actions: progress (next stage; from 50% the release completes at 100%), hold
(stay and watch one more analysis window), rollback.

Timing: the reward and the observation of a step belong to the stage the canary
runs at *after* the action, i.e. the window just served. The first decision is
taken on the prior alone, so a blind "progress" from 1% is allowed.

Harm is counted in bad requests: requests that fail because of the new version,
above the healthy failure rate (decision D89). Rewards divide it by the harm of a
critical bug reaching 100%, C = excess errors x mitigation minutes x requests per
minute (4.9% x 60 x 6,000 = 17,640 bad requests), so that outcome is -1 (DMU15
§3.1.6); the prices are shares of C. Internally the code still measures harm in
"full-outage minutes" (bad requests / requests per minute); multiplying every
reward by one constant leaves every policy unchanged. Every value and its source
is in ``reports/Canary POMDP parameters and risks.md``. Latency is a warning
signal only and is not charged as harm: a request too slow for its deadline fails,
so it is already among the errors.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from canary.models import observation as obs
from canary.pomdp import TabularPOMDP

HEALTH = obs.HEALTH
PROGRESS, HOLD, ROLLBACK = range(3)
ACTIONS = ("progress", "hold", "rollback")
TERMINAL_SYMBOL = len(obs.SYMBOLS)  # observation emitted on entering 100% or RolledBack (default alphabet)
OBSERVATIONS = obs.SYMBOLS + ("terminal",)


def terminal_symbol(params: "CanaryParams") -> int:
    """Index of the terminal observation: last, after the telemetry alphabet's symbols (D35)."""
    return params.telemetry.n_symbols


@dataclass(frozen=True)
class CanaryParams:
    telemetry: obs.TelemetryParams = field(default_factory=obs.TelemetryParams)
    stages: tuple[float, ...] = (0.01, 0.05, 0.10, 0.25, 0.50)  # live stages; 100% completes
    prior: tuple[float, ...] = (0.85, 0.11, 0.04, 0.0)  # healthy/regression/critical/silent
    step_minutes: float = 5.0  # one analysis window per decision
    critical_mitigation_minutes: float = 60.0  # outage length if a critical reaches 100%
    regression_cost_ratio: float = 1.0  # regression at 100% relative to critical (swept 0.1-3)
    healthy_completion: float = 0.25  # value of shipping a healthy release (free, bounded)
    silent_cost_ratio: float = 1.0  # silent fault reaching 100%, relative to critical (assumption)
    # Per-window harm of a deployed silent fault, relative to a regression's (decision D30):
    # it hurts users through paths the monitored metrics do not cover.
    silent_harm_ratio: float = 1.0
    inflight_cost: float = 0.0  # per step a bad release stays deployed (hold or progress)
    false_rollback: float = 0.03  # extra cost of rolling back a healthy release
    time_cost: float = 0.001  # per step on hold and progress
    residual_rollback_minutes: float = 5.0  # exposure while traffic shifts back
    gamma: float = 0.995
    obs_floor: float = 1e-3
    # Pareto sweeps (D48): multiplies every harm term of the reward (bad releases' per-window
    # exposure and their cost on reaching 100%); 1 = the main model. Harm itself is unchanged.
    harm_weight: float = 1.0
    # Pins the cost unit (full-outage minutes per reward unit) instead of deriving it from
    # this world's critical bug; see ``cost_unit``. None keeps the derived unit (decision D36).
    reward_unit: float | None = None

    @property
    def excess_error(self) -> np.ndarray:
        """Error rate above healthy, per health state (the fraction of requests harmed)."""
        p = np.asarray(self.telemetry.error_rate)
        return p - p[0]

    @property
    def cost_unit(self) -> float:
        """Full-outage minutes per reward unit: by default, a critical bug reaching 100%.

        Per-window harm is divided by this unit. Normally it is this world's own
        critical bug (excess error rate x mitigation minutes), which anchors that
        outcome at -1. A misspecification test evaluates policies in a "true" world
        that may have a milder critical bug (say 2% errors instead of 5%); with its
        own unit, one outage minute there would cost more reward than in the assumed
        world, and harm would not be comparable across worlds. Setting
        ``reward_unit`` (to the assumed world's ``cost_unit``) prices harm in the same
        currency everywhere (decision D36). The completion values (critical at 100% =
        -1, healthy +0.25, ...) are a business valuation and do not change with it.
        """
        if self.reward_unit is not None:
            return self.reward_unit
        return self.critical_outage_minutes

    @property
    def critical_outage_minutes(self) -> float:
        """Full-outage minutes of this world's critical bug reaching 100%: excess errors x mitigation time.

        Physical harm, unlike ``cost_unit``, which a misspecification test may pin to the
        assumed world's value (D36); ``harm_table`` uses this one.
        """
        return self.excess_error[2] * self.critical_mitigation_minutes

    @property
    def requests_per_minute(self) -> float:
        """Requests per minute at full traffic (100 per second in the main model)."""
        return self.telemetry.requests_per_window / self.step_minutes

    @property
    def bad_requests_per_unit(self) -> float:
        """Bad requests per reward unit (D89): C = 17,640 in the main model (2.94 outage-minutes x 6,000/min)."""
        return self.cost_unit * self.requests_per_minute

    @property
    def harm_rate(self) -> np.ndarray:
        """Fraction of requests harmed per health state.

        The visible states harm users through their excess errors. A silent fault shows
        no excess errors on the monitored metrics, but still harms users: at
        ``silent_harm_ratio`` times a regression's rate (decision D30).
        """
        harm = self.excess_error.copy()
        harm[3] = self.silent_harm_ratio * harm[1]
        return harm

    def exposure(self, health: int, share: float, minutes: float) -> float:
        """Normalised cost of serving ``share`` of traffic for ``minutes`` at this health."""
        return self.harm_rate[health] * share * minutes / self.cost_unit


def n_stages(params: CanaryParams) -> int:
    return len(params.stages) + 2  # live stages + 100% + RolledBack


def state_index(params: CanaryParams, health: int, stage: int) -> int:
    return health * n_stages(params) + stage


def state_names(params: CanaryParams) -> tuple[str, ...]:
    labels = [f"{s:.0%}" for s in params.stages] + ["100%", "RolledBack"]
    return tuple(f"{h}@{c}" for h in HEALTH for c in labels)


def done_stage(params: CanaryParams) -> int:
    return len(params.stages)


def rolled_back_stage(params: CanaryParams) -> int:
    return len(params.stages) + 1


def split_prior(p_bad: float, silent_share: float = 0.0) -> tuple[float, float, float, float]:
    """Prior over (healthy, regression, critical, silent) for a total P(bad).

    ``silent_share`` of bad releases are silent; the visible ones keep the default
    prior's critical:regression ratio (about 1:3, from the Teams severity split).
    """
    reg, crit = CanaryParams().prior[1:3]
    crit_share = crit / (reg + crit)
    visible = p_bad * (1 - silent_share)
    return (1 - p_bad, visible * (1 - crit_share), visible * crit_share, p_bad * silent_share)


def belief(params: CanaryParams, stage: int, health_probs) -> np.ndarray:
    """Full belief vector with health distribution ``health_probs`` at a known stage."""
    b = np.zeros(len(HEALTH) * n_stages(params))
    for h, p in enumerate(health_probs):
        b[state_index(params, h, stage)] = p
    return b


def harm_table(params: CanaryParams) -> np.ndarray:
    """Harm to users of taking each action in each state, in full-outage minutes, shape (S, A).

    Decision D48: harm is counted from the start of the rollout, with the same terms as
    the reward's harm (so it is the reward's harm in physical units, unweighted):
    * each window a bad release serves: excess error rate x traffic share x 5 minutes
      (``harm_rate``: a silent bug harms like a regression, D30);
    * reaching 100%: the outage until the bug is mitigated, priced like the reward's
      completion cost (a critical bug = this world's ``critical_outage_minutes``, which
      equals ``cost_unit`` unless a misspecification test pins the unit (D36); regression
      and silent by their cost ratios);
    * rolling back: the residual minutes while traffic shifts back.
    Healthy releases cause none; time, in-flight and false-rollback costs are not harm.
    """
    C, live, done = n_stages(params), len(params.stages), done_stage(params)
    H = np.zeros((len(HEALTH) * C, len(ACTIONS)))
    at_100 = (0.0, params.regression_cost_ratio, 1.0, params.silent_cost_ratio)
    rate = params.harm_rate
    for h in range(1, len(HEALTH)):
        for c in range(live):
            s, share = state_index(params, h, c), params.stages[c]
            nxt = c + 1
            H[s, PROGRESS] = (at_100[h] * params.critical_outage_minutes if nxt == done
                              else rate[h] * params.stages[nxt] * params.step_minutes)
            H[s, HOLD] = rate[h] * share * params.step_minutes
            H[s, ROLLBACK] = rate[h] * share * params.residual_rollback_minutes
    return H


def canary_pomdp(params: CanaryParams | None = None) -> TabularPOMDP:
    params = params or CanaryParams()
    C, live = n_stages(params), len(params.stages)
    done, back = done_stage(params), rolled_back_stage(params)
    names = obs.symbol_names(params.telemetry) + ("terminal",)
    term_obs = terminal_symbol(params)
    S, A, Z = len(HEALTH) * C, len(ACTIONS), len(names)
    T, O, R = np.zeros((A, S, S)), np.zeros((A, S, Z)), np.zeros((S, A))
    w = params.harm_weight
    completion = (params.healthy_completion, -w * params.regression_cost_ratio, -w * 1.0,
                  -w * params.silent_cost_ratio)

    # P(symbol | health) per live stage, computed once (the same table for every health row).
    symbols = [obs.symbol_probabilities(params.telemetry, share, floor=params.obs_floor)
               for share in params.stages]
    for h in range(len(HEALTH)):
        inflight = params.inflight_cost if h != 0 else 0.0
        for c in range(C):
            s = state_index(params, h, c)
            if c >= live:  # absorbing outcome: self-loop, zero reward
                T[:, s, s] = 1.0
                O[:, s, term_obs] = 1.0
                continue
            share = params.stages[c]
            O[:, s, :term_obs] = symbols[c][h]

            nxt = c + 1
            T[PROGRESS, s, state_index(params, h, nxt)] = 1.0
            if nxt == done:
                R[s, PROGRESS] = completion[h] - params.time_cost
            else:
                R[s, PROGRESS] = (
                    -w * params.exposure(h, params.stages[nxt], params.step_minutes)
                    - params.time_cost - inflight
                )
            T[HOLD, s, s] = 1.0
            R[s, HOLD] = -w * params.exposure(h, share, params.step_minutes) - params.time_cost - inflight
            T[ROLLBACK, s, state_index(params, h, back)] = 1.0
            R[s, ROLLBACK] = -w * params.exposure(h, share, params.residual_rollback_minutes) - (
                params.false_rollback if h == 0 else 0.0
            )

    terminal = np.zeros(S, bool)
    for h in range(len(HEALTH)):
        terminal[[state_index(params, h, done), state_index(params, h, back)]] = True
    return TabularPOMDP(
        T=T, O=O, R=R, gamma=params.gamma, b0=belief(params, 0, params.prior),
        states=state_names(params), actions=ACTIONS, observations=names,
        terminal=terminal,
    )
