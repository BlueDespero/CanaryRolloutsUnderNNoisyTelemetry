import numpy as np
import pytest

from canary.models.tiger import tiger
from canary.pomdp import TabularPOMDP
from canary.solvers import sarsop
from canary.solvers.baws import baws
from canary.solvers.fib import fib
from canary.solvers.qmdp import qmdp

needs_binary = pytest.mark.skipif(
    not sarsop.is_available(), reason="SARSOP not installed; run scripts/fetch_sarsop.py"
)


def test_pomdpx_round_trip(tmp_path):
    """Writing then reading the file must give back the same arrays (no transposition)."""
    rng = np.random.default_rng(0)
    S, A, Z = 3, 2, 4
    m = TabularPOMDP(
        T=rng.dirichlet(np.ones(S), size=(A, S)),
        O=rng.dirichlet(np.ones(Z), size=(A, S)),
        R=rng.normal(size=(S, A)),
        gamma=0.9,
        b0=rng.dirichlet(np.ones(S)),
        states=tuple("xyz"), actions=("p", "q"), observations=tuple("abcd"),
    )
    path = tmp_path / "m.pomdpx"
    sarsop.write_pomdpx(m, path)
    back = sarsop.read_pomdpx(path)
    for name in ("T", "O", "R", "b0"):
        np.testing.assert_array_equal(back[name], getattr(m, name))
    assert back["gamma"] == m.gamma


@needs_binary
@pytest.mark.sarsop
@pytest.mark.parametrize("gamma, expected", [(0.75, 1.933439), (0.95, 19.3711)])
def test_tiger_matches_published_values(gamma, expected):
    m = tiger(gamma=gamma)
    result = sarsop.solve(m, precision=1e-4)
    assert result.converged
    assert result.lower == pytest.approx(expected, abs=2e-3)
    assert result.policy.value(m.b0) == pytest.approx(result.lower, abs=1e-3)
    assert m.actions[result.policy.action(m.b0)] == "listen"


@needs_binary
@pytest.mark.sarsop
def test_bounds_are_ordered_on_tiger():
    m = tiger(gamma=0.75)
    result = sarsop.solve(m, precision=1e-4)
    assert baws(m).value(m.b0) <= result.lower <= result.upper
    assert result.upper <= fib(m).value(m.b0) + 1e-6 <= qmdp(m).value(m.b0) + 1e-6


@needs_binary
@pytest.mark.sarsop
def test_value_invariant_to_state_and_observation_order():
    """Relabelling states and observations must not change the solution (catches index bugs)."""
    m = tiger(gamma=0.9)
    s, o = [1, 0], [1, 0]
    permuted = TabularPOMDP(
        T=m.T[:, s][:, :, s], O=m.O[:, s][:, :, o], R=m.R[s], gamma=m.gamma, b0=m.b0[s],
        states=tuple(m.states[i] for i in s), actions=m.actions,
        observations=tuple(m.observations[i] for i in o),
    )
    assert sarsop.solve(permuted).lower == pytest.approx(sarsop.solve(m).lower, abs=1e-3)
