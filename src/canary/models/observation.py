"""Telemetry observation model for one canary analysis window.

Values and their justification: ``reports/Canary POMDP parameters and risks.md``.

Generative model (planning version), for hidden health h and canary share s:

* the canary serves n = round(s * R) requests in the window;
* 5xx errors k ~ Binomial(n, p_h * exp(e)), where e ~ Normal(-s^2/2, s^2) is a
  per-window error-rate variation (s = ``error_rate_cv``, 0 = plain Binomial);
* mean log-latency shift x ~ Normal(delta_h + eta, sigma_log^2 / n), relative to
  the healthy baseline, with delta_h = ln(1 + latency shift) and eta ~ Normal(0,
  tau^2) a per-window drift (tau = ``latency_drift``, 0 = sampling noise only).

The drift and error-rate variation come from public data
(``results/realism_findings.md``). Real windows vary far more than per-request
sampling alone, which would make small regressions unrealistically easy to see.
The flags below are calibrated to the full noise, so a healthy window is still
flagged with probability about alpha.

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

**Tuned alphabets (decision D35).** ``TelemetryParams.flag_alphas`` replaces the
single flag level by one or more, loosest first, e.g. (0.2, 0.0228) adds a
"slight" level below "elevated" (4 levels, 16 symbols; the default alphabet is a
coarsening of it), and (0.1,) moves the elevated line down (still 9 symbols). A
channel's level is the number of its cut-offs a window reaches: the flag cut-off of
each alpha, then the severe cut-off max(strictest flag, effect midpoint). The
default ``flag_alphas=None`` is the alphabet above, (alpha,).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy import stats

HEALTH = ("healthy", "regression", "critical", "silent")  # silent: bad, but telemetry looks healthy
LEVELS = ("normal", "elevated", "severe")  # the default alphabet's levels
SYMBOLS = tuple(f"err-{e}/lat-{l}" for e in LEVELS for l in LEVELS)  # index = 3*err + lat


@dataclass(frozen=True)
class TelemetryParams:
    requests_per_window: float = 3e4  # 100 req/s over a 5-minute window (assumption; main difficulty knob)
    # healthy / regression / critical / silent. Silent faults leave the monitored
    # metrics unchanged (70% of RCAEval RE3 code-level faults).
    error_rate: tuple[float, ...] = (0.001, 0.003, 0.05, 0.001)
    latency_increase: tuple[float, ...] = (0.0, 0.05, 1.0, 0.0)  # +5% regression, +100% critical
    sigma_log: float = 1.0  # per-request log-latency sd; ln(p99/p50)/2.326 with tail ratio ~10
    alpha: float = 0.0228  # one-sided flag level, z = 2
    latency_drift: float = 0.0  # tau: per-window log-latency drift (Zenodo healthy runs: 0.04-0.18)
    error_rate_cv: float = 0.0  # s: log-sd of the per-window error rate (over-dispersion; assumption)
    # Flag levels, loosest (largest alpha) first; None = (alpha,), the 9-symbol alphabet (D35).
    flag_alphas: tuple[float, ...] | None = None

    def __post_init__(self):
        if self.flag_alphas is not None:  # e.g. a JSON list: keep the dataclass hashable
            object.__setattr__(self, "flag_alphas", tuple(float(x) for x in self.flag_alphas))
        a = self.alphas
        if not a or any(not 0 < x < 1 for x in a) or any(x <= y for x, y in zip(a, a[1:])):
            raise ValueError(f"flag_alphas must be strictly decreasing values in (0, 1), got {a}")

    @property
    def alphas(self) -> tuple[float, ...]:
        return tuple(self.flag_alphas) if self.flag_alphas is not None else (self.alpha,)

    @property
    def n_levels(self) -> int:
        """Levels per channel: normal, one per flag alpha, severe."""
        return len(self.alphas) + 2

    @property
    def n_symbols(self) -> int:
        return self.n_levels**2

    def latency_se(self, n: int) -> float:
        """Standard deviation of a window's mean log-latency shift around delta_h."""
        return float(np.sqrt(self.sigma_log**2 / n + self.latency_drift**2))

    @property
    def delta(self) -> np.ndarray:
        return np.log1p(np.asarray(self.latency_increase))

    def n_requests(self, share: float) -> int:
        return int(round(share * self.requests_per_window))


@dataclass(frozen=True)
class Thresholds:
    """Per-stage cut-offs in raw units, ascending: one flag per alpha (loosest first), then severe.

    A channel's level is the number of its cut-offs a window reaches (0 = normal).
    """

    errors: tuple[int, ...]  # error counts: smallest k with P(K >= k | healthy) <= alpha, ..., severe
    latency: tuple[float, ...]  # mean log-latency shifts, same layout

    @property
    def errors_flag(self) -> int:  # the strictest flag (the default alphabet's only one)
        return self.errors[-2]

    @property
    def errors_severe(self) -> int:
        return self.errors[-1]

    @property
    def latency_flag(self) -> float:
        return self.latency[-2]

    @property
    def latency_severe(self) -> float:
        return self.latency[-1]


# Integration grid for the per-window rate variation, z ~ N(0, 1). As a function of z,
# P(K >= k | rate(z)) is nearly a step at large n, which Gauss-Hermite quadrature
# integrates badly: with 40 nodes it was 5 percentage points off at log-sd 1.5. A dense
# midpoint grid keeps the error below about 1e-3 for any step position.
_Z = np.linspace(-8.0, 8.0, 3201)
_Z_W = stats.norm.pdf(_Z)
_Z_W = _Z_W / _Z_W.sum()


def _error_tail(params: TelemetryParams, n: int, p: np.ndarray, k: np.ndarray) -> np.ndarray:
    """P(K >= k) for error rates ``p`` (any shape) under the over-dispersed model."""
    p, k = np.asarray(p, float), np.asarray(k)
    s = params.error_rate_cv
    if s == 0:
        return stats.binom.sf(k - 1, n, p)
    rates = np.clip(p[..., None] * np.exp(-s**2 / 2 + s * _Z), 0, 1)  # (..., grid)
    return (stats.binom.sf(np.expand_dims(k, -1) - 1, n, rates) * _Z_W).sum(axis=-1)


@lru_cache(maxsize=1024)  # params is a frozen (hashable) dataclass; thresholds are pure
def thresholds(params: TelemetryParams, share: float) -> Thresholds:
    n = params.n_requests(share)
    if n < 1:
        raise ValueError(f"stage share {share} gives no canary requests")
    p0, p_reg, p_crit = params.error_rate[:3]
    alphas = params.alphas
    # Only counts up to well past the healthy mean can be a flag threshold; searching
    # all of 0..n would cost millions of Binomial evaluations at large n.
    spread = np.exp(4 * params.error_rate_cv)  # covers the rate variation's upper tail
    k_max = min(n + 1, int(np.ceil(n * p0 * spread + 12 * np.sqrt(n * p0 * spread) + 20)))
    ks = np.arange(k_max + 1)
    tail = _error_tail(params, n, p0, ks)  # P(K >= k | healthy)
    if not (tail <= min(alphas)).any() and k_max < n + 1:
        # The heuristic range was too short (e.g. extreme rate variation): search all counts.
        ks = np.arange(n + 2)
        tail = _error_tail(params, n, p0, ks)
    # n + 1 only if even n errors are not rare enough to flag, i.e. the channel cannot alarm.
    k_flags = tuple(int(ks[np.argmax(tail <= a)]) if (tail <= a).any() else n + 1 for a in alphas)
    k_severe = max(k_flags[-1], int(np.ceil(n * np.sqrt(p_reg * p_crit))))
    se = params.latency_se(n)
    lat_flags = tuple(float(stats.norm.ppf(1 - a) * se) for a in alphas)
    d = params.delta
    lat_severe = max(lat_flags[-1], (d[1] + d[2]) / 2)
    return Thresholds((*k_flags, k_severe), (*lat_flags, float(lat_severe)))


def channel_probabilities(params: TelemetryParams, share: float) -> tuple[np.ndarray, np.ndarray]:
    """P(level | health) for errors and for latency, each of shape (health, levels)."""
    n = params.n_requests(share)
    th = thresholds(params, share)
    p = np.asarray(params.error_rate)
    # P(reaching each cut-off), with "reach nothing" = 1 in front and 0 behind.
    reach_err = np.stack([_error_tail(params, n, p, k) for k in th.errors], axis=1)
    se = params.latency_se(n)
    reach_lat = np.stack([stats.norm.sf((t - params.delta) / se) for t in th.latency], axis=1)

    def levels(reach):
        ones, zeros = np.ones((len(reach), 1)), np.zeros((len(reach), 1))
        return np.clip(-np.diff(np.hstack([ones, reach, zeros]), axis=1), 0, 1)

    return levels(reach_err), levels(reach_lat)


def level_names(params: TelemetryParams) -> tuple[str, ...]:
    """Level names: normal, the flag levels (the strictest is "elevated"), severe."""
    extra = len(params.alphas) - 1
    slight = ("slight",) if extra == 1 else tuple(f"slight{i + 1}" for i in range(extra))
    return ("normal", *slight, "elevated", "severe")


def symbol_names(params: TelemetryParams) -> tuple[str, ...]:
    """Symbol names, index = n_levels * error level + latency level (:data:`SYMBOLS` by default)."""
    names = level_names(params)
    return tuple(f"err-{e}/lat-{l}" for e in names for l in names)


def symbol_probabilities(params: TelemetryParams, share: float, floor: float = 0.0) -> np.ndarray:
    """P(symbol | health), shape (health, levels**2). Errors and latency are independent given health.

    ``floor`` lifts every probability to at least that value and renormalises, so
    no single window can carry an unbounded likelihood ratio.
    """
    errors, latency = channel_probabilities(params, share)
    P = (errors[:, :, None] * latency[:, None, :]).reshape(len(errors), -1)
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


try:  # scipy's private kernel; fall back to the public (slow) API if a release moves it
    from scipy.special._ufuncs import _binom_ppf as _BINOM_PPF
except ImportError:  # pragma: no cover
    _BINOM_PPF = stats.binom.ppf


def binom_ppf(u: float, n: int, p: float) -> int:
    """Smallest k with Binomial(n, p) CDF(k) >= u, for 0 <= u < 1.

    The kernel behind ``stats.binom.ppf`` (scipy's private ufunc), called directly:
    the public wrapper's argument checks took ~65 us per call and dominated the
    simulator. ``tests/test_observation.py`` checks that both agree exactly.
    """
    return int(_BINOM_PPF(u, n, p)) if u > 0 else 0


def sample_window(
    params: TelemetryParams, share: float, health: int, rng: np.random.Generator
) -> tuple[int, float]:
    """Draw raw telemetry (error count, mean log-latency shift) for one window.

    Every window consumes exactly one uniform and three standard normals, whatever
    the parameters. The error count uses the inverse CDF rather than numpy's
    variable-draw Binomial sampler, so the random stream stays aligned across policies
    and parameter settings (common random numbers).
    """
    n = params.n_requests(share)
    s = params.error_rate_cv
    u_err = rng.random()
    z_rate, z_drift, z_lat = rng.standard_normal(3)
    rate = min(params.error_rate[health] * np.exp(-s**2 / 2 + s * z_rate), 1.0)
    errors = binom_ppf(u_err, n, rate)
    shift = float(params.delta[health] + params.latency_drift * z_drift
                  + params.sigma_log / np.sqrt(n) * z_lat)
    return errors, shift


def classify(params: TelemetryParams, share: float, errors: int, shift: float) -> int:
    """Map raw telemetry to a symbol index (:data:`SYMBOLS` for the default alphabet)."""
    th = thresholds(params, share)
    err = sum(errors >= k for k in th.errors)
    lat = sum(shift >= t for t in th.latency)
    return params.n_levels * err + lat


def mutual_information(prior: np.ndarray, P: np.ndarray) -> float:
    """I(H; O) in bits for a health prior and P[h, o] = P(o | h)."""
    joint = prior[:, None] * P
    p_o = joint.sum(axis=0)
    mask = joint > 0
    return float((joint[mask] * np.log2(joint[mask] / (prior[:, None] * p_o[None, :])[mask])).sum())
