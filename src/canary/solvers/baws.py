"""Best-action worst-state lower bound (AFDM §21.3, eq. 21.11)."""

from __future__ import annotations

import numpy as np

from canary.pomdp import TabularPOMDP
from canary.solvers.alpha import AlphaVectors


def baws(model: TabularPOMDP) -> AlphaVectors:
    """Value of repeating the single best action while always receiving its worst reward."""
    worst = model.R.min(axis=0)  # per action
    a = int(worst.argmax())
    alpha = np.full(model.n_states, worst[a] / (1.0 - model.gamma))
    return AlphaVectors(alphas=alpha[None, :], actions=np.array([a]))
