"""Two-state toy canary used for the status update (Iteration 0).

One canary stage with hidden health {good, bad} and two absorbing outcomes.
"progress" ships the release, "rollback" reverts it, and "hold" observes one
more telemetry window, which is "elevated" with probability 0.1 if the release
is good and 0.6 if it is bad. The rewards are illustrative, not calibrated;
the calibrated 21-state model is built in Iteration 1.
"""

from __future__ import annotations

import numpy as np

from canary.pomdp import TabularPOMDP

GOOD, BAD, DONE, ROLLED_BACK = range(4)
PROGRESS, HOLD, ROLLBACK = range(3)


def toy_canary(
    p_bad: float = 0.15,
    p_elevated_good: float = 0.1,
    p_elevated_bad: float = 0.6,
    ship_good: float = 1.0,
    ship_bad: float = -10.0,
    rollback_good: float = -1.0,
    rollback_bad: float = 0.0,
    hold_cost: float = -0.05,
    gamma: float = 0.95,
) -> TabularPOMDP:
    S = 4
    T = np.zeros((3, S, S))
    for s in (DONE, ROLLED_BACK):  # absorbing outcomes
        T[:, s, s] = 1.0
    for s in (GOOD, BAD):
        T[PROGRESS, s, DONE] = 1.0
        T[ROLLBACK, s, ROLLED_BACK] = 1.0
        T[HOLD, s, s] = 1.0

    O = np.full((3, S, 2), 0.5)  # outcomes carry no information
    O[:, GOOD] = [1 - p_elevated_good, p_elevated_good]
    O[:, BAD] = [1 - p_elevated_bad, p_elevated_bad]

    R = np.zeros((S, 3))
    R[GOOD] = [ship_good, hold_cost, rollback_good]
    R[BAD] = [ship_bad, hold_cost, rollback_bad]

    return TabularPOMDP(
        T=T, O=O, R=R, gamma=gamma, b0=[1 - p_bad, p_bad, 0.0, 0.0],
        states=("good", "bad", "done", "rolled-back"),
        actions=("progress", "hold", "rollback"),
        observations=("normal", "elevated"),
        terminal=[False, False, True, True],
    )


def belief(p_bad: float) -> np.ndarray:
    """Belief over the toy's states with all mass on the undecided canary."""
    return np.array([1 - p_bad, p_bad, 0.0, 0.0])
