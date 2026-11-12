from dataclasses import replace

import numpy as np
import pytest

from canary.models import observation as obs

PARAMS = obs.TelemetryParams()
STAGES = (0.01, 0.05, 0.10, 0.25, 0.50, 1.00)


def detection(P: np.ndarray) -> np.ndarray:
    """P(at least one signal flagged | health) = 1 - P(normal/normal)."""
    return 1 - P[:, 0]


@pytest.mark.parametrize(
    "share, regression, false_alarm",
    # Telemetry research table (recommended values): det regression / FA per window.
    [(0.01, 0.179, 0.026), (0.05, 0.711, 0.041), (0.10, 0.919, 0.034), (0.25, 1.000, 0.044)],
)
def test_detection_rates_match_research(share, regression, false_alarm):
    det = detection(obs.symbol_probabilities(PARAMS, share))
    assert det[1] == pytest.approx(regression, abs=0.01)
    assert det[0] == pytest.approx(false_alarm, abs=0.01)
    assert det[2] == pytest.approx(1.0, abs=1e-3)


@pytest.mark.parametrize("share", STAGES)
def test_rows_are_distributions(share):
    for floor in (0.0, 1e-3):
        P = obs.symbol_probabilities(PARAMS, share, floor=floor)
        assert P.shape == (4, 9)
        assert (P >= 0).all()
        np.testing.assert_allclose(P.sum(axis=1), 1.0, atol=1e-12)


def test_floor_bounds_the_likelihood_ratio():
    P = obs.symbol_probabilities(PARAMS, 0.5, floor=1e-3)
    assert P.min() >= 1e-3 * 0.99
    assert np.log(P.max(axis=0) / P.min(axis=0)).max() < np.log(1 / 1e-3) + 0.01


def test_severe_errors_separate_critical_from_regression_at_high_stages():
    errors, _ = obs.channel_probabilities(PARAMS, 0.5)
    assert errors[1, 2] < 0.02  # regression rarely looks critical
    assert errors[2, 2] > 0.99  # critical almost always does


@pytest.mark.parametrize("share", (0.01, 0.10, 0.50))
def test_analytic_probabilities_match_monte_carlo(share):
    rng = np.random.default_rng(1)
    P = obs.symbol_probabilities(PARAMS, share)
    n = 20_000
    for h in range(4):
        counts = np.bincount(
            [obs.classify(PARAMS, share, *obs.sample_window(PARAMS, share, h, rng)) for _ in range(n)],
            minlength=9,
        )
        se = np.sqrt(P[h] * (1 - P[h]) / n)
        assert np.all(np.abs(counts / n - P[h]) <= 5 * se + 1e-4)


def test_information_grows_with_stage():
    prior = np.array([0.85, 0.11, 0.04, 0.0])
    info = [obs.mutual_information(prior, obs.symbol_probabilities(PARAMS, s)) for s in STAGES[:4]]
    assert all(a < b for a, b in zip(info, info[1:]))
    entropy = -(prior[prior > 0] * np.log2(prior[prior > 0])).sum()
    assert info[-1] <= entropy + 1e-9


NOISY = obs.TelemetryParams(latency_drift=0.1, error_rate_cv=0.5)


def test_silent_faults_look_exactly_healthy():
    P = obs.symbol_probabilities(PARAMS, 0.1)
    np.testing.assert_allclose(P[3], P[0])


@pytest.mark.parametrize("share", (0.01, 0.10, 0.50))
def test_flags_stay_calibrated_under_drift_and_overdispersion(share):
    errors, latency = obs.channel_probabilities(NOISY, share)
    assert 1 - latency[0, 0] == pytest.approx(NOISY.alpha, abs=1e-6)  # latency flag exact
    assert 1 - errors[0, 0] <= NOISY.alpha + 1e-9                      # discrete errors: at most alpha


def test_drift_makes_small_regressions_harder_to_see():
    clean = 1 - obs.symbol_probabilities(PARAMS, 0.25)[1, 0]
    noisy = 1 - obs.symbol_probabilities(NOISY, 0.25)[1, 0]
    assert noisy < clean - 0.2


@pytest.mark.parametrize("share, cv", [(0.01, None), (0.25, None), (0.5, 1.5)])
def test_noisy_analytic_probabilities_match_monte_carlo(share, cv):
    # cv 1.5 at 50%: Gauss-Hermite quadrature was 5 points off for critical severe alarms.
    params = NOISY if cv is None else replace(NOISY, error_rate_cv=cv)
    rng = np.random.default_rng(2)
    P = obs.symbol_probabilities(params, share)
    n = 20_000
    for h in range(3):
        counts = np.bincount(
            [obs.classify(params, share, *obs.sample_window(params, share, h, rng)) for _ in range(n)],
            minlength=9,
        )
        se = np.sqrt(P[h] * (1 - P[h]) / n)
        assert np.all(np.abs(counts / n - P[h]) <= 5 * se + 2e-3)


def test_sampling_consumes_the_same_randomness_for_any_parameters():
    """Common random numbers across sweeps: the stream position after a window is fixed."""
    after = []
    for params, share, h in ((PARAMS, 0.01, 0), (NOISY, 0.5, 2), (obs.TelemetryParams(requests_per_window=1e5), 0.25, 1)):
        rng = np.random.default_rng(9)
        obs.sample_window(params, share, h, rng)
        after.append(rng.random())
    assert after[0] == after[1] == after[2]


def test_fast_binomial_quantile_matches_scipy():
    from scipy import stats

    rng = np.random.default_rng(0)
    u = rng.random(20_000)
    n = rng.integers(1, 200_000, 20_000)
    p = np.minimum(10 ** rng.uniform(-6, 0, 20_000), 1.0)
    p[:50] = 1.0
    fast = [obs.binom_ppf(*args) for args in zip(u, n, p)]
    assert fast == stats.binom.ppf(u, n, p).astype(int).tolist()
