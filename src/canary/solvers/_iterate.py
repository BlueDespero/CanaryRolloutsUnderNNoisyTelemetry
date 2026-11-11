"""Shared fixed-point loop for the value-iteration style bounds."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np


def fixed_point(
    step: Callable[[np.ndarray], np.ndarray],
    x0: np.ndarray,
    tol: float,
    max_iter: int,
    name: str,
) -> np.ndarray:
    """Iterate ``x <- step(x)`` until the max-norm change is below ``tol``."""
    x = x0
    for _ in range(max_iter):
        x_next = step(x)
        if np.abs(x_next - x).max() < tol:
            return x_next
        x = x_next
    raise RuntimeError(f"{name} did not converge in {max_iter} iterations")
