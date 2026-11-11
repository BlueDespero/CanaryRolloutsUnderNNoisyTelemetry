"""The classic Tiger problem (Kaelbling, Littman & Cassandra 1998; AFDM App. F).

Used only as a reference model to validate solvers against published values.
"""

from __future__ import annotations

import numpy as np

from canary.pomdp import TabularPOMDP


def tiger(gamma: float = 0.95, accuracy: float = 0.85) -> TabularPOMDP:
    """Tiger behind the left or right door; listen (-1) or open a door.

    Opening the tiger's door costs -100, the other door gives +10, and either
    opening resets the problem with the tiger placed uniformly at random.
    """
    listen = np.eye(2)
    reset = np.full((2, 2), 0.5)
    T = np.stack([listen, reset, reset])
    hear = np.array([[accuracy, 1 - accuracy], [1 - accuracy, accuracy]])
    uninformative = np.full((2, 2), 0.5)
    O = np.stack([hear, uninformative, uninformative])
    # rows: tiger-left, tiger-right; columns: listen, open-left, open-right
    R = np.array([[-1.0, -100.0, 10.0], [-1.0, 10.0, -100.0]])
    return TabularPOMDP(
        T=T, O=O, R=R, gamma=gamma, b0=[0.5, 0.5],
        states=("tiger-left", "tiger-right"),
        actions=("listen", "open-left", "open-right"),
        observations=("hear-left", "hear-right"),
    )
