import numpy as np

from canary.models.tiger import tiger


def test_tiger_is_valid():
    tiger().validate()


def test_listening_is_informative_and_opening_resets():
    m = tiger(accuracy=0.85)
    np.testing.assert_allclose(m.O[0, 0], [0.85, 0.15])
    np.testing.assert_allclose(m.T[1], 0.5)
    assert m.R[0, 1] == -100.0 and m.R[0, 2] == 10.0
