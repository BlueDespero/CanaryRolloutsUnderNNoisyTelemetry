"""Decision D76 item 1 in simulation (post hoc, docs/plans/d76-analyses.md).

Static SARSOP with the raw-number filter (and its Student-t check) against the same
SARSOP with the symbol filter, in both headline main scenarios. Here the raw likelihood
is exactly the simulator's, so this isolates what the plan loses by having been solved
for symbols. 1,500 releases per health on the evaluation seed, common random numbers;
paired differences in outage-minutes per 100 releases (D9's unit, as D61).

Writes results/<cal>/d76_sim.csv.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/d76_sim.py
"""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import pandas as pd
from fair_tests import main_solution
from offset_model import N_EVAL, OUTAGE_MIN_PER_100, paired
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS

from canary import experiment as ex
from canary import simulate as sim
from canary.policies import AlphaVectorPolicy
from canary.rawfilter import RawAlphaPolicy

VARIANTS = {"symbols": None, "raw": "normal", "raw t3": "t3"}


def _run(job):
    drift, variant = job
    sol = main_solution(drift)
    sp, alphas = sol.sarsop_params, sol.sarsop.policy
    tail = VARIANTS[variant]
    pol = (AlphaVectorPolicy(alphas, name=variant) if tail is None
           else RawAlphaPolicy(alphas, name=variant, params=sp, view="full", tail=tail))
    return job, sim.run(sol.sarsop_model, sp, pol, N_EVAL, ex.SEED_EVAL)


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    jobs = [(d, v) for d in MAIN_DRIFTS for v in VARIANTS]
    with ProcessPoolExecutor(min(3, os.cpu_count() or 1)) as pool:
        runs = dict(pool.map(_run, jobs))
    rows = []
    for drift in MAIN_DRIFTS:
        params = main_solution(drift).params
        ref = runs[drift, "symbols"]
        for v in VARIANTS:
            eps = runs[drift, v]
            s = sim.summarise(eps, params.prior)
            d, se = paired(eps, ref, params.prior)
            rows.append({"main_drift": drift, "filter": v, "return": s["return"], "return_se": s["return_se"],
                         "healthy_rollback_rate": s["healthy_rollback_rate"],
                         "mild_shipped": s["regression_complete_rate"], "critical_shipped": s["critical_complete_rate"],
                         "silent_shipped": s["silent_complete_rate"],
                         "healthy_minutes": s["healthy_mean_steps"] * params.step_minutes,
                         "harm_minutes_per_100": s["harm_minutes_per_100"],
                         "minus_symbols_min_per_100": -d * OUTAGE_MIN_PER_100,  # cost of v minus cost of symbols
                         "se_min_per_100": se * OUTAGE_MIN_PER_100})
            r = rows[-1]
            print(f"drift {drift:g} {v:<8} healthy rolled back {r['healthy_rollback_rate']:6.2%}  mild shipped "
                  f"{r['mild_shipped']:6.2%}  critical shipped {r['critical_shipped']:6.2%}  healthy minutes "
                  f"{r['healthy_minutes']:6.1f}  cost minus symbols {r['minus_symbols_min_per_100']:+6.2f} ± "
                  f"{r['se_min_per_100']:.2f} outage-min/100")
    pd.DataFrame(rows).to_csv(CAL_RESULTS / "d76_sim.csv", index=False, float_format="%.6g")


if __name__ == "__main__":
    main()
