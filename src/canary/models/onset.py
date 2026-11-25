"""Canary POMDP in which a healthy release may turn bad mid-rollout (decision D69, E1; post hoc).

The headline model (:mod:`canary.models.canary`) fixes the health for the whole rollout
(decision D16). On the IBM incidents SARSOP grows confident of "healthy" during calm
windows and then reacts slowly when an incident starts (D68 diagnostic). This model keeps
the same 28 states and adds one transition: on every step to a live stage (progress or
hold), a healthy release turns bad with hazard ``hazard`` per window. The new health is
regression, critical or silent in proportion to the prior's bad mass. Bad releases stay
bad; rollback and completion are unchanged. Observations and rewards follow the
health after the step, as in the headline model, so with ``hazard`` 0 this is exactly
:func:`canary.models.canary.canary_pomdp` (tests/test_onset_model.py).

The hazard is fixed in ``docs/plans/reviewer-batch-preregistration.md`` (0.002 per
window main, 0.0002 check) and is not fitted to any test data.
"""

from __future__ import annotations

import numpy as np

from canary.models import canary as cm
from canary.pomdp import TabularPOMDP


def onset_weights(params: cm.CanaryParams) -> np.ndarray:
    """Share of each health a healthy release turns into (0 for healthy itself)."""
    w = np.array(params.prior, dtype=float)
    w[0] = 0.0
    return w / w.sum() if w.sum() > 0 else w


def onset_pomdp(params: cm.CanaryParams, hazard: float) -> TabularPOMDP:
    """The headline POMDP with a per-window onset hazard for healthy releases."""
    if not 0.0 <= hazard < 1.0:
        raise ValueError(f"hazard must be in [0, 1), got {hazard}")
    base = cm.canary_pomdp(params)
    T = base.T.copy()
    C, live = cm.n_stages(params), len(params.stages)
    w = onset_weights(params)
    for c in range(live):
        s = cm.state_index(params, 0, c)
        for a in (cm.PROGRESS, cm.HOLD):
            nxt = int(np.argmax(base.T[a, s]))
            if nxt % C >= live:  # completion: no onset after the release has shipped
                continue
            T[a, s, :] = 0.0
            T[a, s, nxt] = 1.0 - hazard
            for h in range(1, len(cm.HEALTH)):
                T[a, s, cm.state_index(params, h, nxt % C)] += hazard * w[h]
    model = TabularPOMDP(T=T, O=base.O, R=base.R, gamma=base.gamma, b0=base.b0, states=base.states,
                         actions=base.actions, observations=base.observations, terminal=base.terminal)
    model.validate()
    return model
