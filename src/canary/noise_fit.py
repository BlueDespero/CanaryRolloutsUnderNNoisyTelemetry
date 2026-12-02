"""Estimators for the healthy-noise settings of the telemetry model (iteration 5, D54).

Pre-registered in ``docs/plans/iteration-5-preregistration.md`` section 3. Both work on
5-minute windows of a canary against a control (or, with no control, on one series):

* :func:`latency_drift` estimates tau, the per-window standard deviation of the canary's
  mean log-latency shift beyond sampling noise (``TelemetryParams.latency_drift``);
* :func:`error_wobble` estimates s, the log-standard deviation of the canary's per-window
  error rate (``TelemetryParams.error_rate_cv``).

The simulator draws, for a healthy window with n requests (``observation.sample_window``):
shift = tau * z + sigma_log / sqrt(n) * z', errors ~ Binomial(n, p * exp(e)),
e ~ Normal(-s^2/2, s^2). The tests in ``tests/test_noise_fit.py`` check that both
estimators recover tau and s from series drawn that way.
"""

from __future__ import annotations

import math

import numpy as np


def detrended_sd(x, times=None, step: float | None = None) -> float:
    """SD of first differences / sqrt(2): window-to-window wobble with slow trends removed.

    For independent windows with SD sigma, differences have SD sigma * sqrt(2), so this
    recovers sigma; a slow trend (e.g. daily load) barely changes adjacent windows.

    With ``times`` and ``step`` (decision D58), only differences between windows exactly
    ``step`` apart count: after incident windows are removed, a difference across the gap
    compares windows far apart in time and inflates the estimate (the D56 code review).
    Without them, every consecutive pair counts (the pre-registered estimator, D54).
    """
    x = np.asarray(x, float)
    ok = np.isfinite(x)
    if times is None:
        x = x[ok]
        if len(x) < 3:
            return float("nan")
        return float(np.std(np.diff(x), ddof=1) / math.sqrt(2))
    t = np.asarray(times, float)[ok]
    x = x[ok]
    d = np.diff(x)[np.isclose(np.diff(t), step)]
    if len(d) < 2:
        return float("nan")
    return float(np.std(d, ddof=1) / math.sqrt(2))


def latency_drift(diff, n_canary, n_control=None, sigma_log: float = 1.0, times=None,
                  step: float | None = None) -> float:
    """tau from per-window log-latency differences (canary minus control), sampling noise removed.

    tau^2 = max(0, detrended SD^2 - median(sigma_log^2 / n_canary + sigma_log^2 / n_control)).
    ``n_control=None`` means no control series (only the canary's own sampling noise).
    ``times`` and ``step``: count only adjacent windows (:func:`detrended_sd`, D58).
    """
    n_c = np.asarray(n_canary, float)
    sampling = sigma_log**2 / n_c
    if n_control is not None:
        sampling = sampling + sigma_log**2 / np.asarray(n_control, float)
    sd = detrended_sd(diff, times, step)
    if not math.isfinite(sd):  # fewer than 3 windows: no estimate (max(0, nan) would give 0)
        return float("nan")
    return float(math.sqrt(max(0.0, sd**2 - float(np.median(sampling)))))


def pearson_dispersion(k, mu) -> float:
    """mean over windows of (k - mu)^2 / mu, for counts k with expected values mu > 0."""
    k, mu = np.asarray(k, float), np.asarray(mu, float)
    ok = mu > 0
    return float(np.mean((k[ok] - mu[ok]) ** 2 / mu[ok]))


def error_wobble(k, n, rate, floor: float = 0.0) -> float:
    """s by the method of moments for a Poisson-lognormal mixture of error counts.

    Var(k) = mu + mu^2 (exp(s^2) - 1) with mu = n * rate, so the Pearson dispersion
    D = 1 + mean(mu) (exp(s^2) - 1) for small rates, and
    s^2 = max(0, ln(1 + (D - 1) / mean(mu))). ``rate`` is each window's expected error rate
    (the control's rate in the same window, or a constant), floored at ``floor``.
    """
    mu = np.asarray(n, float) * np.maximum(np.asarray(rate, float), floor)
    ok = mu > 0
    d = pearson_dispersion(np.asarray(k, float)[ok], mu[ok])
    m = float(np.mean(mu[ok]))
    if not m > 0:
        return float("nan")
    arg = 1 + (d - 1) / m  # <= 1 when counts vary no more than chance: no over-dispersion
    return float(math.sqrt(math.log(arg))) if arg > 1 else 0.0


def pooled_rms(values, weights) -> float:
    """Root-mean-square of per-group estimates, weighted (e.g. by number of windows)."""
    v, w = np.asarray(values, float), np.asarray(weights, float)
    ok = np.isfinite(v) & (w > 0)
    return float(math.sqrt(np.sum(w[ok] * v[ok] ** 2) / np.sum(w[ok])))
