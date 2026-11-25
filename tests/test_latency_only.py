"""The latency-only view (D71): error channel summed out, latency marginals and the terminal symbol kept."""

import numpy as np

from canary.models import canary as cm
from canary.models.latency_only import latency_map, latency_only


def test_latency_map_keeps_latency_levels_and_terminal_last():
    names, index = latency_map(("err-normal/lat-normal", "err-normal/lat-severe", "err-severe/lat-normal",
                                "err-severe/lat-severe", "terminal"))
    assert names == ("lat-normal", "lat-severe", "terminal")
    assert list(index) == [0, 1, 0, 1, 2]


def test_latency_only_sums_the_error_channel_out():
    model = cm.canary_pomdp(cm.CanaryParams())
    lat, index = latency_only(model)
    np.testing.assert_allclose(lat.O.sum(axis=2), 1.0)
    for j in range(len(lat.observations)):
        np.testing.assert_allclose(lat.O[:, :, j], model.O[:, :, index == j].sum(axis=2))
    assert np.array_equal(lat.T, model.T) and np.array_equal(lat.R, model.R)
    assert lat.observations[-1] == "terminal"
