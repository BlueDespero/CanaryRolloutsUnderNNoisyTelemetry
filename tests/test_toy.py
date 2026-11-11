import pytest

from canary import belief as bayes
from canary.models.toy import BAD, GOOD, HOLD, belief, toy_canary


def test_toy_is_valid():
    toy_canary().validate()


def test_holding_on_elevated_telemetry_raises_p_bad():
    m = toy_canary()
    b = bayes.update(m, belief(0.15), HOLD, o=1)
    assert b[BAD] > 0.15
    assert b[GOOD] + b[BAD] == pytest.approx(1.0)
