"""Industry-standard static-threshold canary gates, applied to raw window telemetry.

These mirror how production tools decide: fixed thresholds on the canary's raw
metrics (success rate, latency) checked every analysis window, with a counter or
an immediate rollback. Unlike the POMDP, they keep no belief and plan no
lookahead. Defaults are the documented values; latency limits are relative to
the healthy baseline because the model has no absolute latency scale (an
assumption, noted per class). Sources are in the plan report's baseline table.
"""

from __future__ import annotations

from dataclasses import dataclass

from canary.models.canary import HOLD, PROGRESS, ROLLBACK, TERMINAL_SYMBOL
from canary.models.observation import Telemetry
from canary.policies import Policy, _require_default_alphabet, terminal_index


class _WindowGate(Policy):
    """Shared bookkeeping for gates that judge each window with ``passes_check``.

    The simulator delivers a window's telemetry before ``observe``. A "progress"
    lands on the next stage and its window is that stage's first, so the pass
    counter resets on progress and then counts the landing window.
    """

    def reset(self, model) -> None:
        self.terminal = terminal_index(model)
        self.window: Telemetry | None = None  # the window being judged (delivered before observe)
        self.passed = 0  # passing windows at this stage
        self.failed = 0  # failing windows during the whole rollout

    def see_telemetry(self, telemetry: Telemetry) -> None:
        self.window = telemetry

    def observe(self, action: int, observation: int) -> None:
        if action == PROGRESS:
            self.passed = 0
        if observation == self.terminal:
            return
        if self.window is None:
            raise ValueError(f"{self.name} needs raw telemetry; simulate with observations='telemetry'")
        if self.passes_check(self.window):
            self.passed += 1
        else:
            self.failed += 1

    def passes_check(self, w: Telemetry) -> bool:  # pragma: no cover - interface
        raise NotImplementedError


@dataclass
class FlaggerStatic(_WindowGate):
    """Flagger analysis: request-success-rate >= min_success and request duration under a limit.

    Every passing interval advances one step weight; failed checks accumulate and
    the canary rolls back at ``threshold`` (Flagger's `analysis.threshold`). Flagger's
    duration check is an absolute p99 (default 500 ms); here it is a ratio to the
    healthy baseline (assumption).
    """

    min_success: float = 0.99
    max_latency_ratio: float = 1.5
    threshold: int = 10
    name: str = "Flagger static"

    def passes_check(self, w: Telemetry) -> bool:
        return 1 - w.error_rate >= self.min_success and w.latency_ratio <= self.max_latency_ratio

    def act(self, stage: int) -> int:
        if self.failed >= self.threshold:
            return ROLLBACK
        return PROGRESS if self.passed >= 1 else HOLD


@dataclass
class ArgoStatic(_WindowGate):
    """Argo Rollouts AnalysisTemplate: successCondition `result >= min_success`, `failureLimit`.

    The analysis fails, and the rollout aborts, once failures exceed failure_limit
    (Argo's semantics: failures > failureLimit). Otherwise each successful
    measurement lets the canary advance.
    """

    min_success: float = 0.95
    failure_limit: int = 3
    name: str = "Argo static"

    def passes_check(self, w: Telemetry) -> bool:
        return 1 - w.error_rate >= self.min_success

    def act(self, stage: int) -> int:
        if self.failed > self.failure_limit:
            return ROLLBACK
        return PROGRESS if self.passed >= 1 else HOLD


@dataclass
class CodeDeployAlarm(_WindowGate):
    """AWS CodeDeploy canary config with a CloudWatch alarm.

    Each stage bakes ``bake_windows`` windows (Canary10Percent5Minutes is one
    5-minute window). Any window that breaches the alarm triggers an automatic
    rollback. The thresholds (error rate > 1%, latency +50%) are typical alarm
    settings, not AWS defaults (assumption).
    """

    bake_windows: int = 1
    max_error_rate: float = 0.01
    max_latency_ratio: float = 1.5
    name: str = "CodeDeploy alarm"

    def passes_check(self, w: Telemetry) -> bool:
        return w.error_rate <= self.max_error_rate and w.latency_ratio <= self.max_latency_ratio

    def act(self, stage: int) -> int:
        if self.failed:
            return ROLLBACK
        return PROGRESS if self.passed >= self.bake_windows else HOLD


@dataclass
class SloBurnRate(_WindowGate):
    """Error-budget burn-rate gate from the SRE Workbook ("Alerting on SLOs").

    burn = window error rate / (1 - SLO). Roll back at the fast-burn page threshold
    (14.4), hold while burning at the slow-burn threshold (6) or above, and
    progress otherwise.
    """

    slo: float = 0.999
    rollback_burn: float = 14.4
    hold_burn: float = 6.0
    name: str = "SLO burn rate"

    def burn(self, w: Telemetry) -> float:
        return w.error_rate / (1 - self.slo)

    def passes_check(self, w: Telemetry) -> bool:
        return self.burn(w) < self.hold_burn

    def act(self, stage: int) -> int:
        if self.window is None:
            return HOLD
        b = self.burn(self.window)
        if b >= self.rollback_burn:
            return ROLLBACK
        return HOLD if b >= self.hold_burn else PROGRESS


@dataclass
class KayentaScore(Policy):
    """Kayenta-style judge: each metric is compared statistically with the baseline.

    A metric is "High" when its window is flagged (the model's one-sided test at
    alpha 0.0228, close to Kayenta's 98% interval). Score = 100 x share of metrics
    not High; below ``fail_below`` the canary rolls back, at or above
    ``pass_at`` it advances, and anything in between holds (marginal). With two
    metrics the score is 0, 50 or 100.
    """

    fail_below: float = 75.0
    pass_at: float = 95.0
    name: str = "Kayenta score"

    def reset(self, model) -> None:
        _require_default_alphabet(model, self.name)
        self.score: float | None = None

    def act(self, stage: int) -> int:
        if self.score is None:
            return HOLD
        if self.score < self.fail_below:
            return ROLLBACK
        return PROGRESS if self.score >= self.pass_at else HOLD

    def observe(self, action: int, observation: int) -> None:
        if observation == TERMINAL_SYMBOL:
            return
        err_level, lat_level = divmod(observation, 3)
        self.score = 100.0 * ((err_level == 0) + (lat_level == 0)) / 2
