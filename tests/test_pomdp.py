import numpy as np
import pytest

from canary.pomdp import TabularPOMDP


def make(**overrides):
    """Two live states plus one absorbing terminal, two actions, two observations."""
    T = np.array(
        [
            [[0.9, 0.1, 0.0], [0.2, 0.8, 0.0], [0.0, 0.0, 1.0]],  # stay
            [[0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0]],  # stop
        ]
    )
    O = np.array([[[0.7, 0.3], [0.4, 0.6], [0.5, 0.5]]] * 2)
    R = np.array([[1.0, 0.0], [-1.0, 2.0], [0.0, 0.0]])
    kwargs = dict(
        T=T, O=O, R=R, gamma=0.9, b0=[0.5, 0.5, 0.0],
        states=("a", "b", "done"), actions=("stay", "stop"), observations=("x", "y"),
        terminal=[False, False, True],
    )
    kwargs.update(overrides)
    return TabularPOMDP(**kwargs)


def test_valid_model_passes():
    m = make()
    m.validate()
    assert (m.n_states, m.n_actions, m.n_observations) == (3, 2, 2)


def test_terminal_defaults_to_none():
    m = make(terminal=None)
    assert not m.terminal.any()


@pytest.mark.parametrize(
    "overrides, message",
    [
        (dict(gamma=1.0), "gamma"),
        (dict(b0=[0.6, 0.6, 0.0]), "b0 rows must sum to 1"),
        (dict(b0=[1.2, -0.2, 0.0]), "negative"),
        (dict(R=np.zeros((2, 2))), "R has shape"),
    ],
)
def test_invalid_models_raise(overrides, message):
    with pytest.raises(ValueError, match=message):
        make(**overrides).validate()


def test_row_that_does_not_sum_to_one_raises():
    m = make()
    m.T[0, 0, 0] = 0.5
    with pytest.raises(ValueError, match="T rows must sum to 1"):
        m.validate()


def test_non_absorbing_terminal_raises():
    m = make()
    m.T[0, 2] = [0.5, 0.0, 0.5]
    with pytest.raises(ValueError, match="not absorbing"):
        m.validate()


def test_rewarded_terminal_raises():
    m = make()
    m.R[2, 0] = 1.0
    with pytest.raises(ValueError, match="non-zero reward"):
        m.validate()
