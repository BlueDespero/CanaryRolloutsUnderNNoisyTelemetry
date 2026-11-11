"""Explicit (tabular) POMDP container.

Array conventions, used throughout the package:

* ``T[a, s, s']`` = P(s' | s, a)
* ``O[a, s', o]`` = P(o | a, s'), the observation after taking ``a`` and landing in ``s'``
* ``R[s, a]``     = expected immediate reward
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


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
        set_(self, "T", np.asarray(self.T, dtype=float))
        set_(self, "O", np.asarray(self.O, dtype=float))
        set_(self, "R", np.asarray(self.R, dtype=float))
        set_(self, "b0", np.asarray(self.b0, dtype=float))
        set_(self, "states", tuple(self.states))
        set_(self, "actions", tuple(self.actions))
        set_(self, "observations", tuple(self.observations))
        mask = np.zeros(len(self.states), bool) if self.terminal is None else self.terminal
        set_(self, "terminal", np.asarray(mask, dtype=bool))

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
            if not np.allclose(sums, 1.0, atol=atol):
                worst = np.unravel_index(np.abs(sums - 1).argmax(), sums.shape)
                raise ValueError(f"{name} rows must sum to 1; row {worst} sums to {sums[worst]}")
        for s in np.flatnonzero(self.terminal):
            if not np.allclose(self.T[:, s, s], 1.0, atol=atol):
                raise ValueError(f"terminal state {self.states[s]!r} is not absorbing")
            if not np.allclose(self.R[s], 0.0, atol=atol):
                raise ValueError(f"terminal state {self.states[s]!r} has non-zero reward")
