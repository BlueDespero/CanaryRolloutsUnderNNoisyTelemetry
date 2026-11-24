"""The noise estimators recover known values from series drawn like the simulator's (D54)."""

import math

import numpy as np
import pytest

from canary import noise_fit as nf
from canary.models import observation as obs


def simulated_windows(tau, s, n=50_000, windows=4000, seed=0, trend=0.0):
    """Healthy windows drawn with the simulator's own sampler; an optional slow trend."""
    tel = obs.TelemetryParams(latency_drift=tau, error_rate_cv=s, requests_per_window=1e6)
    rng = np.random.default_rng(seed)
    share = n / 1e6
    k, x = zip(*(obs.sample_window(tel, share, 0, rng) for _ in range(windows)))
    nn = np.full(windows, tel.n_requests(share))
    x = np.asarray(x) + trend * np.sin(np.linspace(0, 6 * math.pi, windows))
    return np.asarray(k), x, nn, tel.error_rate[0]


@pytest.mark.parametrize("tau", [0.02, 0.05, 0.1])
def test_latency_drift_recovers_tau(tau):
    _, x, n, _ = simulated_windows(tau, 0.0)
    assert nf.latency_drift(x, n) == pytest.approx(tau, rel=0.08)


def test_detrending_ignores_a_slow_trend():
    _, x, n, _ = simulated_windows(0.05, 0.0, trend=0.2)
    assert nf.latency_drift(x, n) == pytest.approx(0.05, rel=0.1)
    assert np.std(x) > 0.1  # the raw SD is dominated by the trend


def test_latency_drift_is_zero_without_drift():
    _, x, n, _ = simulated_windows(0.0, 0.0)
    assert nf.latency_drift(x, n) < 0.003


@pytest.mark.parametrize("s", [0.5, 1.0])
def test_error_wobble_recovers_s(s):
    k, _, n, p = simulated_windows(0.0, s, windows=20_000)
    assert nf.error_wobble(k, n, np.full(len(k), p)) == pytest.approx(s, rel=0.15)


def test_error_wobble_is_near_zero_for_binomial_counts():
    k, _, n, p = simulated_windows(0.0, 0.0, windows=20_000)
    assert nf.error_wobble(k, n, np.full(len(k), p)) < 0.15


def test_pooled_rms_weights_by_windows():
    assert nf.pooled_rms([0.03, 0.04], [1, 1]) == pytest.approx(math.sqrt((0.03**2 + 0.04**2) / 2))
    assert nf.pooled_rms([0.03, float("nan")], [1, 5]) == pytest.approx(0.03)


def test_error_wobble_is_zero_when_counts_vary_less_than_chance():
    # mean expected 0.3 errors, none seen: dispersion 0.3, so ln(1 + (D - 1)/m) has a
    # negative argument; that means no over-dispersion, not an error
    assert nf.error_wobble([0, 0, 0], [1000] * 3, [0.0003] * 3) == 0.0


def test_latency_drift_is_nan_with_too_few_windows():
    assert math.isnan(nf.latency_drift([0.1, 0.2], [100, 100]))


def test_detrended_sd_adjacent_only_skips_gaps():
    from canary.noise_fit import detrended_sd
    rng = np.random.default_rng(3)
    x = rng.normal(0, 0.05, 400)
    x[200:] += 1.0  # a level jump that sits across a removed stretch
    t = np.r_[np.arange(200), np.arange(300, 500)] * 300.0
    all_pairs = detrended_sd(x)
    adjacent = detrended_sd(x, t, 300.0)
    assert all_pairs > 0.06  # the jump across the gap inflates the plain estimator
    assert abs(adjacent - 0.05) < 0.01  # adjacent windows only recover the wobble


def test_latency_drift_without_times_is_unchanged():
    from canary.noise_fit import latency_drift
    rng = np.random.default_rng(4)
    d = rng.normal(0, 0.05, 300)
    n = np.full(300, 1e6)
    t = np.arange(300) * 300.0
    assert latency_drift(d, n) == latency_drift(d, n, times=t, step=300.0)
