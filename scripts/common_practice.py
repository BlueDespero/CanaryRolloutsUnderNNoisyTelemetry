"""Decision D64 (post hoc): Flagger's documented defaults with the failure threshold practitioners use.

The documented-default rows use Flagger's docs example, a failure threshold of 10. In 23
public Flagger configs the median threshold is 5 (reports/data-search-2026-11-24-canary-configs.md).
This evaluates both Flagger defaults at threshold 5 beside the threshold-10 versions, in both
main scenarios, on the evaluation seed (1,500 releases per health, common random numbers),
with SARSOP minus each in outage-minutes per 100 releases (paired):

* B1 Flagger (pass 1 window, roll back after N failed windows on the model's symbols);
* Flagger static (success rate >= 99%, latency <= 1.5x, threshold N on raw telemetry).

Writes results/<cal>/common_practice.csv; the stdout is the log.
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/common_practice.py
"""

from __future__ import annotations

import os

import pandas as pd
from offset_model import OUTAGE_MIN_PER_100, paired
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary import simulate as sim
from canary.policies import AlphaVectorPolicy, FlaggerThreshold
from canary.static_policies import FlaggerStatic

N_EVAL = 1500


def rules():
    return [
        FlaggerThreshold(passes=1, failures=10, name="B1 flagger default (k=1, N=10)"),
        FlaggerThreshold(passes=1, failures=5, name="B1 flagger common practice (k=1, N=5) [post hoc D64]"),
        FlaggerStatic(name="Flagger static default (success>=0.99, latency<=1.5x, threshold 10)"),
        FlaggerStatic(threshold=5, name="Flagger static common practice (threshold 5) [post hoc D64]"),
    ]


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r and CANARY_SOLUTION_CACHE")
    rows = []
    for drift in MAIN_DRIFTS:
        params = realistic_params(**dict(MAIN, drift=drift))
        sol = ex.solve_scenario(params, n_tune=200)  # cached headline solution
        ref = sim.run(sol.sarsop_model, sol.sarsop_params, AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"),
                      N_EVAL, ex.SEED_EVAL)
        for pol in rules():
            eps = sim.run(sol.model, params, pol, N_EVAL, ex.SEED_EVAL)
            s = sim.summarise(eps, params.prior)
            d, se = paired(ref, eps, params.prior)
            rows.append({"main_drift": drift, "policy": pol.name, "return": s["return"], "return_se": s["return_se"],
                         "healthy_rollback_rate": s["healthy_rollback_rate"],
                         "mild_shipped": s["regression_complete_rate"], "critical_shipped": s["critical_complete_rate"],
                         "healthy_minutes": s["healthy_mean_steps"] * params.step_minutes,
                         "harm_minutes_per_100": s["harm_minutes_per_100"],
                         "sarsop_minus_policy_min_per_100": d * OUTAGE_MIN_PER_100,
                         "se_min_per_100": se * OUTAGE_MIN_PER_100})
            r = rows[-1]
            print(f"drift {drift:g}  {pol.name:<62} healthy rolled back {r['healthy_rollback_rate']:6.2%}  "
                  f"mild shipped {r['mild_shipped']:6.2%}  minutes {r['healthy_minutes']:5.1f}  "
                  f"harm {r['harm_minutes_per_100']:5.2f}  SARSOP minus it {r['sarsop_minus_policy_min_per_100']:+6.2f} "
                  f"± {r['se_min_per_100']:.2f}")
    pd.DataFrame(rows).to_csv(CAL_RESULTS / "common_practice.csv", index=False, float_format="%.6g")
    print(f"wrote {CAL_RESULTS / 'common_practice.csv'}")


if __name__ == "__main__":
    main()
