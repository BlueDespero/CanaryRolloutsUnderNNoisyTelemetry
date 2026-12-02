"""The onset model (D69, E1): zero hazard is the headline model; onset only leaves healthy states."""

import numpy as np
import pytest

from canary.models import canary as cm
from canary.models import onset


def test_zero_hazard_equals_headline():
    p = cm.CanaryParams()
    a, b = onset.onset_pomdp(p, 0.0), cm.canary_pomdp(p)
    assert np.array_equal(a.T, b.T) and np.array_equal(a.O, b.O) and np.array_equal(a.R, b.R)


def test_onset_moves_mass_only_from_healthy_live_states():
    p = cm.CanaryParams()
    q = 0.01
    m, base = onset.onset_pomdp(p, q), cm.canary_pomdp(p)
    np.testing.assert_allclose(m.T.sum(axis=2), 1.0)
    C, live = cm.n_stages(p), len(p.stages)
    w = onset.onset_weights(p)
    for c in range(live - 1):  # progress from the last live stage completes: no onset
        s = cm.state_index(p, 0, c)
        assert m.T[cm.PROGRESS, s, cm.state_index(p, 0, c + 1)] == pytest.approx(1 - q)
        for h in range(1, len(cm.HEALTH)):
            assert m.T[cm.PROGRESS, s, cm.state_index(p, h, c + 1)] == pytest.approx(q * w[h])
            assert m.T[cm.HOLD, s, cm.state_index(p, h, c)] == pytest.approx(q * w[h])
    # bad releases, rollback and completion are unchanged
    for h in range(1, len(cm.HEALTH)):
        rows = [cm.state_index(p, h, c) for c in range(C)]
        assert np.array_equal(m.T[:, rows], base.T[:, rows])
    assert np.array_equal(m.T[cm.ROLLBACK], base.T[cm.ROLLBACK])
    last = cm.state_index(p, 0, live - 1)
    assert np.array_equal(m.T[cm.PROGRESS, last], base.T[cm.PROGRESS, last])


def test_onset_weights_follow_bad_prior():
    p = cm.CanaryParams(prior=cm.split_prior(0.05, 0.3))
    w = onset.onset_weights(p)
    assert w[0] == 0 and w.sum() == pytest.approx(1.0)
    assert w[3] == pytest.approx(0.3)


def test_onset_offset_reduces_to_offset_model():
    """D75 #3: hazard 0 gives D61's offset model; a positive hazard keeps the offset and only moves healthy mass."""
    from canary.models import offset as om
    from canary.models.onset import onset_offset_pomdp

    params = cm.CanaryParams()
    base = om.offset_pomdp(params)
    assert np.allclose(onset_offset_pomdp(params, 0.0).T, base.T)
    m = onset_offset_pomdp(params, 0.01)
    K, C = 2, cm.n_stages(params)
    s = om.state_index(params, 0, 1, 0, K)  # healthy, offset +5.3%, first stage
    nxt = m.T[cm.HOLD, s]
    assert np.isclose(nxt.sum(), 1.0)
    assert np.isclose(nxt[om.state_index(params, 0, 1, 0, K)], 0.99)
    # all of the onset mass keeps offset index 1
    assert np.isclose(sum(nxt[om.state_index(params, h, 1, 0, K)] for h in range(1, 4)), 0.01)
    bad = om.state_index(params, 1, 0, 0, K)
    assert np.allclose(m.T[:, bad], base.T[:, bad])
