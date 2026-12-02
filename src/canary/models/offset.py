"""Offset-aware canary POMDP (decision D61, post hoc).

Real healthy canaries can run steadily slower than their baseline: on Wikimedia data a
healthy canary sat 5-8% above main for weeks (results/iter3/real_false_alarms_notes.md,
T1). The 28-state model (:mod:`canary.models.canary`) has no such offset, so it reads a
steady +5.3% as evidence of the +5% mild bug. The post-hoc world "canary 5.3% slower for
every release" (D37) became a loss under the D58 calibration (results/iter5r_findings.md).

This model adds a second hidden factor, the canary's latency offset, which takes one of
``offsets`` (relative slowdowns, e.g. 0 and 0.053) with prior ``offset_prior`` and stays
fixed within a rollout, like the health. The state is (health, offset, stage):
4 x K x 7 states, indexed ``(h * K + k) * C + c``. The offset:

* multiplies every health's canary latency: delta_hk = ln(1 + latency_h) + ln(1 + offset_k),
  i.e. latency ratio (1 + latency_h)(1 + offset_k), as in ``run_iter3.slower_canary``;
* does not change errors, transitions or rewards: those depend on the health only.

The monitoring thresholds, and so the observation alphabet, are those of ``params``
(the offset is unknown to the monitor), so the symbols a policy sees are exactly those of
the 28-state model; only P(symbol | state) differs for the offset states. With a single
offset 0 the model equals :func:`canary.models.canary.canary_pomdp` up to state order
(tests/test_offset_model.py).
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from canary.models import canary as cm
from canary.models import observation as obs
from canary.pomdp import TabularPOMDP


def shifted_symbol_probabilities(tel: obs.TelemetryParams, share: float, log_shift: float,
                                 floor: float = 0.0) -> np.ndarray:
    """P(symbol | health) when every health's mean log-latency is ``log_shift`` higher.

    The thresholds stay those of ``tel`` (the monitor does not know the shift); with
    ``log_shift`` 0 this is :func:`canary.models.observation.symbol_probabilities`.
    """
    errors, _ = obs.channel_probabilities(tel, share)
    n = tel.n_requests(share)
    th = obs.thresholds(tel, share)
    se = tel.latency_se(n)
    delta = tel.delta + log_shift
    reach = np.stack([stats.norm.sf((t - delta) / se) for t in th.latency], axis=1)
    ones, zeros = np.ones((len(reach), 1)), np.zeros((len(reach), 1))
    latency = np.clip(-np.diff(np.hstack([ones, reach, zeros]), axis=1), 0, 1)
    P = (errors[:, :, None] * latency[:, None, :]).reshape(len(errors), -1)
    if floor > 0:
        P = np.maximum(P, floor)
    return P / P.sum(axis=1, keepdims=True)


def state_index(params: cm.CanaryParams, health: int, k: int, stage: int, n_offsets: int) -> int:
    return (health * n_offsets + k) * cm.n_stages(params) + stage


def offset_pomdp(params: cm.CanaryParams, offsets: tuple[float, ...] = (0.0, 0.053),
                 offset_prior: tuple[float, ...] = (0.5, 0.5)) -> TabularPOMDP:
    """The canary POMDP with a hidden, static canary latency offset (see the module docstring)."""
    if len(offsets) != len(offset_prior) or not np.isclose(sum(offset_prior), 1.0):
        raise ValueError("offset_prior must give one probability per offset and sum to 1")
    base = cm.canary_pomdp(params)
    C, live, H, K = cm.n_stages(params), len(params.stages), len(cm.HEALTH), len(offsets)
    A, Z = base.T.shape[0], base.O.shape[2]
    S = H * K * C
    T, O, R = np.zeros((A, S, S)), np.zeros((A, S, Z)), np.zeros((S, A))
    terminal = np.zeros(S, bool)
    b0 = np.zeros(S)
    term_obs = cm.terminal_symbol(params)
    # P(symbol | health) per live stage and offset, with the model's floor.
    sym = [[shifted_symbol_probabilities(params.telemetry, share, float(np.log1p(off)), params.obs_floor)
            for share in params.stages] for off in offsets]
    names = []
    labels = [f"{s:.0%}" for s in params.stages] + ["100%", "RolledBack"]
    for h in range(H):
        src = slice(h * C, (h + 1) * C)
        for k, off in enumerate(offsets):
            dst = slice((h * K + k) * C, (h * K + k + 1) * C)
            T[:, dst, dst] = base.T[:, src, src]  # stages move alike for every (health, offset)
            R[dst] = base.R[src]
            O[:, dst] = base.O[:, src]  # terminal rows, and the shape of the live rows
            for c in range(live):
                O[:, dst.start + c, :term_obs] = sym[k][c][h]
            terminal[dst] = base.terminal[src]
            b0[dst.start] = base.b0[h * C] * offset_prior[k]
            names += [f"{cm.HEALTH[h]}+{off:g}@{lab}" for lab in labels]
    return TabularPOMDP(T=T, O=O, R=R, gamma=base.gamma, b0=b0, states=tuple(names),
                        actions=base.actions, observations=base.observations, terminal=terminal)


def health_marginal(b: np.ndarray, n_offsets: int, n_stages: int) -> np.ndarray:
    """P(health) from an offset-model belief (summing over offsets and stages)."""
    return b.reshape(len(cm.HEALTH), n_offsets, n_stages).sum(axis=(1, 2))


def offset_marginal(b: np.ndarray, n_offsets: int, n_stages: int) -> np.ndarray:
    """P(offset) from an offset-model belief."""
    return b.reshape(len(cm.HEALTH), n_offsets, n_stages).sum(axis=(0, 2))
