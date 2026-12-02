"""D81 addendum (post hoc): every SPRT and CUSUM setting on SARSOP's tuned symbols, fitted drift.

Scores each grid setting on the evaluation seed (1,500 releases per health) so that the rules'
whole trade-off (minutes to ship, mild bugs shipped, wrong rollbacks) can be set against
SARSOP's Pareto points (pareto_points.csv, harm weights 1-8).

Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/rules_tuned_symbols_grid.py results/iter5r/rules_tuned_symbols_grid.csv
"""
import sys

import pandas as pd

sys.path.insert(0, 'scripts')
from concurrent.futures import ProcessPoolExecutor

from rules_tuned_symbols import N_EVAL, grid, solution

from canary import experiment as ex
from canary import simulate as sim

D = 0.0344
def one(args):
    fam, i = args
    sol = solution(D); m, p = sol.sarsop_model, sol.sarsop_params
    pol = grid(fam)[i]
    s = sim.summarise(sim.run(m, p, pol, N_EVAL, ex.SEED_EVAL), p.prior)
    return {"family": fam, "setting": pol.name, "minutes": 5 * s["healthy_mean_steps"], "mild": s["escape_rate_regression"],
            "fr": s["false_rollback_rate"], "harm": s["harm_minutes_per_100"], "return": s["return"]}
if __name__ == "__main__":
    jobs = [(f, i) for f in ("SPRT", "CUSUM") for i in range(len(grid(f)))]
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(one, jobs, chunksize=8))
    pd.DataFrame(rows).to_csv(sys.argv[1], index=False)
