"""Tests for the offset-aware canary POMDP (decision D61)."""

import numpy as np
import pytest

from canary import belief as bayes
from canary.models import canary as cm
from canary.models import observation as obs
from canary.models import offset as om


def _params(**kw):
    tel = obs.TelemetryParams(latency_drift=0.0344, error_rate_cv=0.46)
    return cm.CanaryParams(telemetry=tel, prior=cm.split_prior(0.05, 0.2), **kw)


def test_zero_shift_matches_the_base_observation_model():
    tel = _params().telemetry
    for share in (0.01, 0.25):
        assert np.allclose(om.shifted_symbol_probabilities(tel, share, 0.0, 1e-3),
                           obs.symbol_probabilities(tel, share, floor=1e-3))


def test_single_zero_offset_reproduces_the_base_model():
    p = _params()
    base, m = cm.canary_pomdp(p), om.offset_pomdp(p, offsets=(0.0,), offset_prior=(1.0,))
    for arr in ("T", "O", "R", "b0", "terminal"):
        assert np.allclose(getattr(base, arr), getattr(m, arr)), arr
    m.validate()


def test_offset_model_is_valid_and_has_the_expected_size():
    p = _params()
    m = om.offset_pomdp(p)
    m.validate()
    assert m.n_states == len(cm.HEALTH) * 2 * cm.n_stages(p) == 56
    assert np.isclose(m.b0.sum(), 1.0)
    # rewards and transitions do not depend on the offset
    C = cm.n_stages(p)
    for h in range(len(cm.HEALTH)):
        a, b = slice((2 * h) * C, (2 * h + 1) * C), slice((2 * h + 1) * C, (2 * h + 2) * C)
        assert np.allclose(m.R[a], m.R[b])
        assert np.allclose(m.T[:, a, a], m.T[:, b, b])


def test_offset_shifts_latency_symbols_upwards_only():
    p = _params()
    tel = p.telemetry
    P0 = om.shifted_symbol_probabilities(tel, 0.25, 0.0)
    P1 = om.shifted_symbol_probabilities(tel, 0.25, float(np.log1p(0.053)))
    L = tel.n_levels
    err0, err1 = P0.reshape(-1, L, L).sum(axis=2), P1.reshape(-1, L, L).sum(axis=2)
    assert np.allclose(err0, err1)  # error channel untouched
    lat_level = np.arange(L)
    mean0 = (P0.reshape(-1, L, L).sum(axis=1) * lat_level).sum(axis=1)
    mean1 = (P1.reshape(-1, L, L).sum(axis=1) * lat_level).sum(axis=1)
    assert (mean1 >= mean0 - 1e-12).all() and mean1[0] > mean0[0]


def test_repeated_latency_flags_without_errors_raise_the_offset_belief():
    p = _params()
    m = om.offset_pomdp(p)
    C, L = cm.n_stages(p), p.telemetry.n_levels
    o = 0 * L + 1  # errors normal, latency elevated
    b = m.b0.copy()
    for _ in range(10):
        b = bayes.update(m, b, cm.HOLD, o)
    assert om.offset_marginal(b, 2, C)[1] > 0.9
    assert om.health_marginal(b, 2, C).sum() == pytest.approx(1.0)
