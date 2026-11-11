"""QMDP upper bound (AFDM §21.1, Alg. 21.2)."""

from __future__ import annotations

import numpy as np

from canary.pomdp import TabularPOMDP
from canary.solvers.alpha import AlphaVectors


def qmdp(model: TabularPOMDP, tol: float = 1e-10, max_iter: int = 100_000) -> AlphaVectors:
    """One alpha vector per action from value iteration on the fully observed MDP.

    Assumes full observability after one step, so it never values information
    gathering: in the canary model this is the "no value of information" baseline.
    """
    Q = np.zeros((model.n_actions, model.n_states))
    for _ in range(max_iter):
        Q_next = model.R.T + model.gamma * model.T @ Q.max(axis=0)
        if np.abs(Q_next - Q).max() < tol:
            Q = Q_next
            break
        Q = Q_next
    else:
        raise RuntimeError("QMDP did not converge")
    return AlphaVectors(alphas=Q, actions=np.arange(model.n_actions))
