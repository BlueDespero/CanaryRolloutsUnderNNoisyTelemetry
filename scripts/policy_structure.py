"""Decision D57: the structure of SARSOP's policy on the belief simplex, per stage.

Three checks on each iteration 5 main scenario, on the same belief grid as the policy maps
(``experiment.simplex_grid(40)``, silent kept at its prior ratio to healthy):

1. **Convexity of the action regions.** For stopping problems like this one (rollback ends
   the episode), the set of beliefs where stopping is optimal is convex (Lovejoy 1987;
   Krishnamurthy 2016, ch. 12). For random pairs of grid beliefs with the same action we
   test whether the midpoint has it too; a share near 100% is consistent with convexity.
2. **The ship-at-50% threshold.** Progressing from 50% ships to everyone and cannot be
   undone. We find the smallest P(mild bug) at which SARSOP holds instead of shipping,
   along the healthy-to-mild edge.
3. **Where the action changes on near-ties.** The share of grid beliefs whose best and
   second-best actions differ by less than 1e-3 (0.3 outage-min per 100 releases): there
   the drawn action is a coin toss between two near-equal choices (decision D21).

Writes results/iter5/policy_structure.csv and prints a summary.
Usage: CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/policy_structure.py
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary.models import canary as cm

ROOT = Path(__file__).resolve().parent.parent
OUT = CAL_RESULTS  # results/iter5 or results/iter5r (D58)
PAIRS = 20_000
NEAR_TIE = 1e-3


def action_values(alphas, b: np.ndarray) -> np.ndarray:
    vals = alphas.alphas @ b
    return np.array([vals[alphas.actions == a].max() if (alphas.actions == a).any() else -np.inf
                     for a in range(len(cm.ACTIONS))])


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r and CANARY_SOLUTION_CACHE (reuses the iteration 5 solutions)")
    grid = ex.simplex_grid(40)
    rng = np.random.default_rng(57)
    rows = []
    for drift in MAIN_DRIFTS:
        sol = ex.solve_scenario(realistic_params(**dict(MAIN, drift=drift)), n_tune=200)
        params, alphas = sol.sarsop_params, sol.sarsop.policy
        for c, share in enumerate(params.stages):
            q = np.array([action_values(alphas, ex.reachable_belief(params, c, v)) for v in grid])
            act = q.argmax(axis=1)
            top2 = np.sort(q, axis=1)[:, -2:]
            row = {"main_drift": drift, "stage": f"{share:.0%}",
                   "near_tie_share": float(((top2[:, 1] - top2[:, 0]) < NEAR_TIE).mean())}
            for a, name in enumerate(cm.ACTIONS):
                idx = np.flatnonzero(act == a)
                row[f"{name}_share_of_grid"] = len(idx) / len(grid)
                if len(idx) < 2:
                    row[f"{name}_midpoint_same_action"] = np.nan
                    continue
                i, j = rng.choice(idx, PAIRS), rng.choice(idx, PAIRS)
                mids = (grid[i] + grid[j]) / 2
                same = [action_values(alphas, ex.reachable_belief(params, c, v)).argmax() == a for v in mids]
                row[f"{name}_midpoint_same_action"] = float(np.mean(same))
            if c == len(params.stages) - 1:
                for p in np.linspace(0, 0.2, 2001):
                    v = np.array([1 - p, p, 0.0])
                    if action_values(alphas, ex.reachable_belief(params, c, v)).argmax() != cm.PROGRESS:
                        row["last_stage_holds_from_p_mild"] = float(p)
                        break
            rows.append(row)
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "policy_structure.csv", index=False, float_format="%.4g")
    print(t.to_string(index=False, float_format=lambda x: f"{x:.3f}"))


if __name__ == "__main__":
    main()
