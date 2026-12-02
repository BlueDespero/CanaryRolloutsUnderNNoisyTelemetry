"""Latency-only view of a canary POMDP (decision D71; post hoc correction to T6 and E2).

For data without error counts (Mozilla performance series, the Kayenta benchmark's latency
families), the error channel must be absent, not "healthy". This sums each observation
table over the error part of every ``err-X/lat-Y`` symbol, leaving the latency levels plus
the terminal symbol, with transitions and rewards unchanged.
"""

from __future__ import annotations

import numpy as np

from canary.pomdp import TabularPOMDP


def latency_map(observations: tuple[str, ...]) -> tuple[tuple[str, ...], np.ndarray]:
    """Latency-only symbol names, and for each full symbol its latency-only index."""
    names: list[str] = []
    index = np.zeros(len(observations), dtype=int)
    for i, name in enumerate(observations):
        lat = name.split("/", 1)[1] if "/" in name else name  # "terminal" stays itself
        if lat not in names:
            names.append(lat)
        index[i] = names.index(lat)
    return tuple(names), index


def latency_only(model: TabularPOMDP) -> tuple[TabularPOMDP, np.ndarray]:
    """The model with the error channel summed out, and the full-to-latency symbol map."""
    names, index = latency_map(tuple(model.observations))
    O = np.zeros((*model.O.shape[:2], len(names)))
    for i, j in enumerate(index):
        O[:, :, j] += model.O[:, :, i]
    lat = TabularPOMDP(T=model.T, O=O, R=model.R, gamma=model.gamma, b0=model.b0, states=model.states,
                       actions=model.actions, observations=names, terminal=model.terminal)
    lat.validate()
    return lat, index


def error_map(observations: tuple[str, ...]) -> tuple[tuple[str, ...], np.ndarray]:
    """Error-only symbol names, and for each full symbol its error-only index (D72, T7)."""
    names: list[str] = []
    index = np.zeros(len(observations), dtype=int)
    for i, name in enumerate(observations):
        err = name.split("/", 1)[0] if "/" in name else name
        if err not in names:
            names.append(err)
        index[i] = names.index(err)
    return tuple(names), index


def error_only(model: TabularPOMDP) -> tuple[TabularPOMDP, np.ndarray]:
    """The model with the latency channel summed out (data with error counts but no latency)."""
    names, index = error_map(tuple(model.observations))
    O = np.zeros((*model.O.shape[:2], len(names)))
    for i, j in enumerate(index):
        O[:, :, j] += model.O[:, :, i]
    err = TabularPOMDP(T=model.T, O=O, R=model.R, gamma=model.gamma, b0=model.b0, states=model.states,
                       actions=model.actions, observations=names, terminal=model.terminal)
    err.validate()
    return err, index
