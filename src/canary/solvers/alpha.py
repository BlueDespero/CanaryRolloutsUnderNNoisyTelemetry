"""Alpha-vector value functions (AFDM §20.3)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class AlphaVectors:
    """A piecewise-linear value function U(b) = max_k alphas[k] · b.

    ``actions[k]`` is the action associated with ``alphas[k]``, so the greedy
    policy is ``actions[argmax_k alphas[k] · b]``.
    """

    alphas: np.ndarray  # (K, S)
    actions: np.ndarray  # (K,) int

    def value(self, b: np.ndarray) -> float:
        return float((self.alphas @ b).max())

    def action(self, b: np.ndarray) -> int:
        return int(self.actions[(self.alphas @ b).argmax()])
