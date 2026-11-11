"""QMDP upper bound (AFDM §21.1, Alg. 21.2)."""

from __future__ import annotations

import numpy as np

from canary.pomdp import TabularPOMDP
from canary.solvers._iterate import fixed_point
from canary.solvers.alpha import AlphaVectors


def qmdp(model: TabularPOMDP, tol: float = 1e-10, max_iter: int = 100_000) -> AlphaVectors:
    """One alpha vector per action from value iteration on the fully observed MDP.

    QMDP assumes the state becomes known after one step, so it cannot tell
    actions that reveal information from actions that do not. In the canary
    models this makes waiting ("hold") look almost free: the toy run shows QMDP
    holding for P(bad) in [0.01, 0.97], far longer than the optimal policy.
    """
    Q = fixed_point(
        lambda Q: model.R.T + model.gamma * model.T @ Q.max(axis=0),
        np.zeros((model.n_actions, model.n_states)), tol, max_iter, "QMDP",
    )
    return AlphaVectors(alphas=Q, actions=np.arange(model.n_actions))
