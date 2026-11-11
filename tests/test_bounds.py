import numpy as np
import pytest

from canary.models.tiger import tiger
from canary.solvers.baws import baws
from canary.solvers.fib import fib
from canary.solvers.qmdp import qmdp

TIGER_075 = 1.933439  # optimal U(b0) at gamma 0.75 (R `pomdp` package vignette)


def test_qmdp_tiger_matches_hand_derivation():
    # Fully observed: always open the safe door, V = 10 / (1 - 0.75) = 40.
    # Listening at b0 is then worth -1 + 0.75 * 40 = 29, opening 0.5*10 + 0.5*-100 + 30 = -15.
    m = tiger(gamma=0.75)
    q = qmdp(m)
    assert q.value(m.b0) == pytest.approx(29.0, abs=1e-6)
    assert m.actions[q.action(m.b0)] == "listen"


def test_baws_tiger_is_listening_forever():
    m = tiger(gamma=0.75)
    assert baws(m).value(m.b0) == pytest.approx(-1.0 / 0.25)


def test_bounds_bracket_the_optimum_at_b0():
    m = tiger(gamma=0.75)
    lower, fib_value, qmdp_value = baws(m).value(m.b0), fib(m).value(m.b0), qmdp(m).value(m.b0)
    assert lower <= TIGER_075 <= fib_value <= qmdp_value


def test_fib_is_below_qmdp_at_every_belief():
    m = tiger(gamma=0.9)
    f, q = fib(m), qmdp(m)
    for p in np.linspace(0, 1, 21):
        b = np.array([p, 1 - p])
        assert f.value(b) <= q.value(b) + 1e-9
