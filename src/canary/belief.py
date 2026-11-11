"""Discrete Bayes filter (AFDM eq. 19.7)."""

from __future__ import annotations

import numpy as np

from canary.pomdp import TabularPOMDP


def update(model: TabularPOMDP, b: np.ndarray, a: int, o: int) -> np.ndarray:
    """Return b'(s') ∝ O(o | a, s') Σ_s T(s' | s, a) b(s).

    If the observation has zero probability under ``b`` (only possible when the
    model assigns exact zeros), the observation is ignored and the predicted
    belief is returned instead of dividing by zero. Models built in this package
    floor observation probabilities, so this is a safeguard, not a code path
    that experiments should rely on.
    """
    predicted = b @ model.T[a]
    posterior = model.O[a, :, o] * predicted
    total = posterior.sum()
    if total <= 0.0:
        return predicted / predicted.sum()
    return posterior / total


def observation_probabilities(model: TabularPOMDP, b: np.ndarray, a: int) -> np.ndarray:
    """P(o | b, a) for every observation o."""
    return (b @ model.T[a]) @ model.O[a]
