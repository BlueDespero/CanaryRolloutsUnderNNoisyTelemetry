"""Telemetry observation model for one canary analysis window.

Values and their justification: ``reports/Canary POMDP parameters and risks.md``.

Generative model (planning version), for hidden health h and canary share s:

* the canary serves n = round(s * R) requests in the window;
* 5xx errors k ~ Binomial(n, p_h);
* mean log-latency shift x ~ Normal(delta_h, sigma_log^2 / n), relative to the
  known healthy baseline, with delta_h = ln(1 + latency shift).

Each signal is reduced to one of three levels, giving 9 symbols:

* **normal**: not flagged. Errors use the exact one-sided Binomial p-value
  P(K >= k | p_healthy) > alpha (the Normal z is badly miscalibrated at small
  n). Latency uses z = x / (sigma / sqrt n) < Phi^-1(1 - alpha).
* **elevated**: flagged, but the estimated effect is below the midpoint between
  a regression and a critical bug.
* **severe**: flagged, and the estimated effect is at or above that midpoint:
  k / n >= sqrt(p_reg * p_crit) for errors, x >= (delta_reg + delta_crit) / 2
  for latency.

Splitting by effect size rather than by a second z cut keeps regressions and
critical bugs distinguishable at high stages, where z grows with sqrt(n). This
mirrors Kayenta's separate tolerance and critical thresholds.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy import stats

HEALTH = ("healthy", "regression", "critical")
LEVELS = ("normal", "elevated", "severe")
SYMBOLS = tuple(f"err-{e}/lat-{l}" for e in LEVELS for l in LEVELS)  # index = 3*err + lat


@dataclass(frozen=True)
class TelemetryParams:
    requests_per_window: float = 3e4  # 100 req/s over a 5-minute window (assumption; main difficulty knob)
    error_rate: tuple[float, float, float] = (0.001, 0.003, 0.05)  # healthy / regression / critical
    latency_increase: tuple[float, float, float] = (0.0, 0.05, 1.0)  # +5% regression, +100% critical
    sigma_log: float = 1.0  # per-request log-latency sd; ln(p99/p50)/2.326 with tail ratio ~10
    alpha: float = 0.0228  # one-sided flag level, z = 2

    @property
    def delta(self) -> np.ndarray:
        return np.log1p(np.asarray(self.latency_increase))

    def n_requests(self, share: float) -> int:
        return int(round(share * self.requests_per_window))


@dataclass(frozen=True)
class Thresholds:
    """Per-stage decision boundaries in raw units (error count, mean log-latency shift)."""

    errors_flag: int  # smallest k with P(K >= k | healthy) <= alpha
    errors_severe: int  # smallest flagged k with k/n >= sqrt(p_reg * p_crit)
    latency_flag: float
    latency_severe: float


@lru_cache(maxsize=1024)  # params is a frozen (hashable) dataclass; thresholds are pure
def thresholds(params: TelemetryParams, share: float) -> Thresholds:
    n = params.n_requests(share)
    if n < 1:
        raise ValueError(f"stage share {share} gives no canary requests")
    p0, p_reg, p_crit = params.error_rate
    ks = np.arange(n + 2)
    tail = stats.binom.sf(ks - 1, n, p0)  # P(K >= k)
    k_flag = int(ks[np.argmax(tail <= params.alpha)]) if (tail <= params.alpha).any() else n + 1
    k_severe = max(k_flag, int(np.ceil(n * np.sqrt(p_reg * p_crit))))
    se = params.sigma_log / np.sqrt(n)
    lat_flag = stats.norm.ppf(1 - params.alpha) * se
    d = params.delta
    lat_severe = max(lat_flag, (d[1] + d[2]) / 2)
    return Thresholds(k_flag, k_severe, float(lat_flag), float(lat_severe))


def channel_probabilities(params: TelemetryParams, share: float) -> tuple[np.ndarray, np.ndarray]:
    """P(level | health) for errors and for latency, each of shape (3 health, 3 levels)."""
    n = params.n_requests(share)
    th = thresholds(params, share)
    p = np.asarray(params.error_rate)
    err_normal = stats.binom.cdf(th.errors_flag - 1, n, p)
    err_severe = stats.binom.sf(th.errors_severe - 1, n, p)
    errors = np.stack([err_normal, 1 - err_normal - err_severe, err_severe], axis=1)

    se = params.sigma_log / np.sqrt(n)
    lat_normal = stats.norm.cdf((th.latency_flag - params.delta) / se)
    lat_severe = stats.norm.sf((th.latency_severe - params.delta) / se)
    latency = np.stack([lat_normal, 1 - lat_normal - lat_severe, lat_severe], axis=1)
    return np.clip(errors, 0, 1), np.clip(latency, 0, 1)


def symbol_probabilities(params: TelemetryParams, share: float, floor: float = 0.0) -> np.ndarray:
    """P(symbol | health), shape (3, 9). Errors and latency are independent given health.

    ``floor`` lifts every probability to at least that value and renormalises, so
    no single window can carry an unbounded likelihood ratio.
    """
    errors, latency = channel_probabilities(params, share)
    P = (errors[:, :, None] * latency[:, None, :]).reshape(3, 9)
    if floor > 0:
        P = np.maximum(P, floor)
    return P / P.sum(axis=1, keepdims=True)


@dataclass(frozen=True)
class Telemetry:
    """Raw canary telemetry for one analysis window, as a monitoring system reports it."""

    requests: int
    errors: int
    latency_shift: float  # mean log-latency relative to the known healthy baseline

    @property
    def error_rate(self) -> float:
        return self.errors / self.requests if self.requests else 0.0

    @property
    def latency_ratio(self) -> float:
        return float(np.exp(self.latency_shift))


def sample_window(
    params: TelemetryParams, share: float, health: int, rng: np.random.Generator
) -> tuple[int, float]:
    """Draw raw telemetry (error count, mean log-latency shift) for one window."""
    n = params.n_requests(share)
    errors = int(rng.binomial(n, params.error_rate[health]))
    shift = float(rng.normal(params.delta[health], params.sigma_log / np.sqrt(n)))
    return errors, shift


def classify(params: TelemetryParams, share: float, errors: int, shift: float) -> int:
    """Map raw telemetry to a symbol index in :data:`SYMBOLS`."""
    th = thresholds(params, share)
    err = 0 if errors < th.errors_flag else (2 if errors >= th.errors_severe else 1)
    lat = 0 if shift < th.latency_flag else (2 if shift >= th.latency_severe else 1)
    return 3 * err + lat


def mutual_information(prior: np.ndarray, P: np.ndarray) -> float:
    """I(H; O) in bits for a health prior and P[h, o] = P(o | h)."""
    joint = prior[:, None] * P
    p_o = joint.sum(axis=0)
    mask = joint > 0
    return float((joint[mask] * np.log2(joint[mask] / (prior[:, None] * p_o[None, :])[mask])).sum())
