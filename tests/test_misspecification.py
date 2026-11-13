"""Misspecification: policies prepared in an assumed world, evaluated in a true world."""

from dataclasses import replace

import numpy as np
import pytest

from canary.models import canary as cm

P = cm.CanaryParams()


def test_reward_unit_none_keeps_the_derived_cost_unit():
    assert P.reward_unit is None
    assert P.cost_unit == pytest.approx((0.05 - 0.001) * 60.0)


def test_reward_unit_pins_the_cost_unit_and_the_harm_prices():
    milder = replace(P.telemetry, error_rate=(0.001, 0.003, 0.02, 0.001))
    own = replace(P, telemetry=milder)
    pinned = replace(own, reward_unit=P.cost_unit)
    assert own.cost_unit == pytest.approx(0.019 * 60.0)
    assert pinned.cost_unit == P.cost_unit
    # A regression window costs the same in the pinned world as in the assumed one ...
    assert pinned.exposure(1, 0.5, 5.0) == pytest.approx(P.exposure(1, 0.5, 5.0))
    # ... and completion values are unchanged: critical at 100% is still -1.
    s = cm.state_index(pinned, 2, cm.done_stage(pinned) - 1)
    assert cm.canary_pomdp(pinned).R[s, cm.PROGRESS] == pytest.approx(-1.0 - P.time_cost)
    assert np.isfinite(cm.canary_pomdp(pinned).R).all()
