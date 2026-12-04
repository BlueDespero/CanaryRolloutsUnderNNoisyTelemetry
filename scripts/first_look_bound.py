"""D107 (post hoc): SARSOP's upper bound for policies that must watch one 1% window first.

The ladder's 100% line (D101) is SARSOP's upper bound for any policy, including ones that progress
before seeing any data. Since D104 every reported policy watches one 1% window first, so the fair
ceiling is the bound for that class. The model gets one extra state per health, "1%, not yet
watched", where every action acts as hold: the release stays at 1% (moves to the ordinary 1% state),
the hold's reward is paid, and the next observation is a 1% window. The start belief is the prior on
these states. Nothing else changes, so the solve's upper bound at the start belief bounds every
policy that holds once at 1% before its first real decision (``first_look.FirstLook``).

Writes results/<cal>/first_look_bound.csv (both symbol sets, both drifts, with the as-solved bounds).
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/first_look_bound.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from run_iter2 import CAL_RESULTS, MAIN, MAIN_DRIFTS, realistic_params  # noqa: E402

from canary import experiment as ex  # noqa: E402
from canary.models import canary as cm  # noqa: E402
from canary.pomdp import TabularPOMDP  # noqa: E402
from canary.solvers import sarsop  # noqa: E402


def with_first_look(model: TabularPOMDP, params) -> TabularPOMDP:
    """``model`` plus one "1%, not yet watched" state per health, where every action is a hold."""
    S, A, Z = model.n_states, model.n_actions, model.n_observations
    H = len(cm.HEALTH)
    T = np.zeros((A, S + H, S + H))
    O = np.zeros((A, S + H, Z))
    R = np.zeros((S + H, A))
    T[:, :S, :S], O[:, :S, :], R[:S] = model.T, model.O, model.R
    for h in range(H):
        u, s0 = S + h, cm.state_index(params, h, 0)
        T[:, u, s0] = 1.0  # every action holds: the release stays at 1% and a 1% window is observed
        R[u, :] = model.R[s0, cm.HOLD]
        O[:, u, :] = model.O[cm.HOLD, s0, :]  # never entered; any valid row
    b0 = np.zeros(S + H)
    b0[S:] = np.asarray(params.prior, float)
    m = TabularPOMDP(T=T, O=O, R=R, gamma=model.gamma, b0=b0,
                     states=model.states + tuple(f"{h}@1%-unwatched" for h in cm.HEALTH),
                     actions=model.actions, observations=model.observations,
                     terminal=np.concatenate([model.terminal, np.zeros(H, bool)]))
    m.validate()
    return m


def main() -> None:
    rows = []
    for d in MAIN_DRIFTS:
        params = realistic_params(**dict(MAIN, drift=d))
        sol = ex.solve_scenario(params, n_tune=200)
        for name, model, p, base in (("16-symbol set", sol.sarsop_model, sol.sarsop_params, sol.sarsop),
                                     ("9-symbol set", sol.model, sol.params, sol.fixed)):
            r = sarsop.solve(with_first_look(model, p), precision=1e-5, timeout=300.0)
            rows.append({"main_drift": d, "symbols": name, "first_look_lower": r.lower, "first_look_upper": r.upper,
                         "first_look_gap": (r.upper - r.lower) / abs(r.upper), "converged": r.converged,
                         "seconds": r.seconds, "as_solved_lower": base.lower, "as_solved_upper": base.upper})
            print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(CAL_RESULTS / "first_look_bound.csv", index=False, float_format="%.8g")


if __name__ == "__main__":
    main()
