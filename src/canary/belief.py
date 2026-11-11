"""Discrete Bayes filter (AFDM eq. 19.7)."""

from __future__ import annotations

import numpy as np

from canary.pomdp import TabularPOMDP


def update(model: TabularPOMDP, b: np.ndarray, a: int, o: int) -> np.ndarray:
    """Return b'(s') ∝ O(o | a, s') Σ_s T(s' | s, a) b(s).

    Raises ``ValueError`` if the observation has zero probability under ``b``.
    Models built in this package floor observation probabilities, so this only
    happens through a bug (e.g. a simulator sampling from the wrong state), which
    must surface rather than be silently ignored.
    """
    predicted = b @ model.T[a]
    posterior = model.O[a, :, o] * predicted
    total = posterior.sum()
    if total <= 0.0:
        raise ValueError(
            f"observation {model.observations[o]!r} has zero probability after "
            f"action {model.actions[a]!r} from belief {np.round(b, 4)}"
        )
    return posterior / total


def observation_probabilities(model: TabularPOMDP, b: np.ndarray, a: int) -> np.ndarray:
    """P(o | b, a) for every observation o."""
    return (b @ model.T[a]) @ model.O[a]
