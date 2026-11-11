"""Explicit (tabular) POMDP container.

Array conventions, used throughout the package:

* ``T[a, s, s']`` = P(s' | s, a)
* ``O[a, s', o]`` = P(o | a, s'), the observation after taking ``a`` and landing in ``s'``
* ``R[s, a]``     = expected immediate reward
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


def _frozen(values, dtype) -> np.ndarray:
    """A private read-only copy, so a validated model cannot change behind its back."""
    arr = np.array(values, dtype=dtype, copy=True)
    arr.setflags(write=False)
    return arr


@dataclass(frozen=True)
class TabularPOMDP:
    T: np.ndarray
    O: np.ndarray
    R: np.ndarray
    gamma: float
    b0: np.ndarray
    states: tuple[str, ...]
    actions: tuple[str, ...]
    observations: tuple[str, ...]
    terminal: np.ndarray = field(default=None)  # bool mask over states; None = no terminals

    def __post_init__(self) -> None:
        set_ = object.__setattr__
        for name in ("T", "O", "R", "b0"):
            set_(self, name, _frozen(getattr(self, name), float))
        set_(self, "states", tuple(self.states))
        set_(self, "actions", tuple(self.actions))
        set_(self, "observations", tuple(self.observations))
        mask = np.zeros(len(self.states), bool) if self.terminal is None else self.terminal
        set_(self, "terminal", _frozen(mask, bool))

    @property
    def n_states(self) -> int:
        return len(self.states)

    @property
    def n_actions(self) -> int:
        return len(self.actions)

    @property
    def n_observations(self) -> int:
        return len(self.observations)

    def validate(self, atol: float = 1e-9) -> None:
        """Raise ``ValueError`` if the model is not a well-formed POMDP."""
        S, A, Z = self.n_states, self.n_actions, self.n_observations
        expected = {"T": (A, S, S), "O": (A, S, Z), "R": (S, A), "b0": (S,), "terminal": (S,)}
        for name, shape in expected.items():
            actual = getattr(self, name).shape
            if actual != shape:
                raise ValueError(f"{name} has shape {actual}, expected {shape}")
        if not 0.0 <= self.gamma < 1.0:
            raise ValueError(f"gamma must be in [0, 1), got {self.gamma}")
        for name in ("T", "O", "b0"):
            arr = getattr(self, name)
            if (arr < -atol).any():
                raise ValueError(f"{name} has negative probabilities")
            sums = arr.sum(axis=-1)
            if not np.allclose(sums, 1.0, rtol=0.0, atol=atol):
                worst = np.unravel_index(np.abs(sums - 1).argmax(), sums.shape)
                raise ValueError(f"{name} rows must sum to 1; row {worst} sums to {sums[worst]}")
        for s in np.flatnonzero(self.terminal):
            if not np.allclose(self.T[:, s, s], 1.0, rtol=0.0, atol=atol):
                raise ValueError(f"terminal state {self.states[s]!r} is not absorbing")
            if not np.allclose(self.R[s], 0.0, rtol=0.0, atol=atol):
                raise ValueError(f"terminal state {self.states[s]!r} has non-zero reward")
