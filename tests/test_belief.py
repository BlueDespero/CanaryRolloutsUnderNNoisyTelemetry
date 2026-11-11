import numpy as np
import pytest

from canary import belief
from canary.pomdp import TabularPOMDP


def sensor_model(accuracy=0.8):
    """Static two-state world with one 'look' action and a noisy sensor."""
    return TabularPOMDP(
        T=[np.eye(2)],
        O=[[[accuracy, 1 - accuracy], [1 - accuracy, accuracy]]],
        R=np.zeros((2, 1)),
        gamma=0.9,
        b0=[0.5, 0.5],
        states=("good", "bad"),
        actions=("look",),
        observations=("ok", "alarm"),
    )


def test_matches_hand_computed_posterior():
    m = sensor_model()
    b = belief.update(m, np.array([0.5, 0.5]), a=0, o=1)
    # P(bad | alarm) = 0.8*0.5 / (0.8*0.5 + 0.2*0.5)
    np.testing.assert_allclose(b, [0.2, 0.8])


def test_posterior_moves_toward_state_that_explains_observation():
    m = sensor_model()
    b = np.array([0.9, 0.1])
    for _ in range(3):
        b_next = belief.update(m, b, a=0, o=1)
        assert b_next[1] > b[1]
        b = b_next
    assert b.sum() == pytest.approx(1.0)


def test_impossible_observation_falls_back_to_prediction():
    m = sensor_model(accuracy=1.0)
    b = belief.update(m, np.array([1.0, 0.0]), a=0, o=1)  # 'alarm' is impossible in 'good'
    np.testing.assert_allclose(b, [1.0, 0.0])


def test_observation_probabilities_sum_to_one():
    m = sensor_model()
    p = belief.observation_probabilities(m, np.array([0.3, 0.7]), a=0)
    np.testing.assert_allclose(p, [0.3 * 0.8 + 0.7 * 0.2, 0.3 * 0.2 + 0.7 * 0.8])
