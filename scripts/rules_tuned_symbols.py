"""Decision D81 (post hoc): the best rules on SARSOP's tuned symbols.

In the headline, SARSOP reads its tuned alphabet (16 symbols plus terminal) while the
statistical rules (B6 SPRT, B8 CUSUM) read the default 9. The like-for-like row (SARSOP on
the 9 symbols) answers "is planning better on equal inputs?", but not "how much of the
headline is the alphabet?". Here the two best rule families are tuned and scored on
SARSOP's own alphabet, with the headline protocol unchanged:

* the same grids as the headline (``experiment.GRID["B6 SPRT"]``, ``cusum.GRID``);
* tuned on the tuning seed with 200 releases per health (the headline's n_tune);
* scored on the evaluation seed with 1,500 releases per health, paired with SARSOP on
  common random numbers (the same seeds, so the same health draws).

Writes results/<cal>/rules_tuned_symbols.csv.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/rules_tuned_symbols.py
"""

from __future__ import annotations

import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd
from cusum import GRID as CUSUM_GRID
from cusum import label as cusum_label
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params
from value_ceiling import OUTAGE_MIN_PER_100, references

from canary import experiment as ex
from canary import simulate as sim
from canary.policies import AlphaVectorPolicy, CusumPolicy

N_TUNE, N_EVAL = 200, 1500


def solution(drift: float) -> ex.Solution:
    return ex.solve_scenario(realistic_params(**dict(MAIN, drift=drift)), n_tune=200)


def grid(family: str) -> list:
    if family == "SPRT":
        return [pol for _, pol in ex.configurations(ex.GRID["B6 SPRT"])]
    return [CusumPolicy(h=h, bake=b, clear=c, name=cusum_label(h, b, c))
            for h, b, c in itertools.product(*CUSUM_GRID.values())]


def summary(sol, eps, prior, sar) -> dict:
    ref = references(sol)
    span = ref["visible_oracle"] - ref["blind"]
    s = sim.summarise(eps, prior)
    d, se = sim.paired_difference(sar, eps, prior)  # SARSOP minus this policy
    return {"return": s["return"], "share_of_attainable_gain": (s["return"] - ref["blind"]) / span,
            "healthy_rolled_back": s["false_rollback_rate"], "mild_shipped": s["escape_rate_regression"],
            "minutes_to_ship": 5 * s["healthy_mean_steps"], "harm_min_per_100": s["harm_minutes_per_100"],
            "sarsop_minus_policy_min_per_100": d * OUTAGE_MIN_PER_100,
            "sarsop_minus_policy_se_min_per_100": se * OUTAGE_MIN_PER_100}


def job(args) -> list[dict]:
    drift, family = args
    sol = solution(drift)
    model, params = sol.sarsop_model, sol.sarsop_params  # SARSOP's tuned alphabet
    best, best_value = None, -np.inf
    for pol in grid(family):
        v = sim.summarise(sim.run(model, params, pol, N_TUNE, ex.SEED_TUNE), params.prior)["return"]
        if v > best_value:
            best, best_value = pol, v
    sar = sim.run(model, params, AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"), N_EVAL, ex.SEED_EVAL)
    on16 = sim.run(model, params, best, N_EVAL, ex.SEED_EVAL)
    key = "B6 SPRT" if family == "SPRT" else None
    nine = sol.tuned[key] if key else next(p for p in grid("CUSUM") if p.name == _headline_cusum(drift))
    on9 = sim.run(sol.model, sol.params, nine, N_EVAL, ex.SEED_EVAL)
    alphabet = len(params.telemetry.flag_alphas or (None,)) + 2
    rows = []
    for symbols, pol, eps in (("9 (default)", nine, on9), (f"{alphabet ** 2} (SARSOP's tuned)", best, on16)):
        rows.append({"main_drift": drift, "family": family, "symbols": symbols, "setting": pol.name,
                     **summary(sol, eps, params.prior, sar)})
    rows.append({"main_drift": drift, "family": "SARSOP", "symbols": f"{alphabet ** 2} (SARSOP's tuned)",
                 "setting": "SARSOP", **summary(sol, sar, params.prior, sar)})
    return rows


def _headline_cusum(drift: float) -> str:
    """The CUSUM setting tuned on the default symbols for the ladder (stats_ladder.csv, D57)."""
    lad = pd.read_csv(CAL_RESULTS / "stats_ladder.csv")
    lad = lad[np.isclose(lad.main_drift, drift) & lad.policy.str.startswith("B8 CUSUM")]
    return lad.policy.iloc[0]


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE (reuses the cached solutions)")
    sys.stdout.reconfigure(line_buffering=True)
    jobs = [(d, f) for d in MAIN_DRIFTS for f in ("SPRT", "CUSUM")]
    rows = []
    with ProcessPoolExecutor(min(len(jobs), 2)) as pool:
        for fut in as_completed([pool.submit(job, j) for j in jobs]):
            r = fut.result()
            rows += r
            for x in r:
                print(f"drift {x['main_drift']:g} {x['family']:<6} {x['symbols']:<22} share {x['share_of_attainable_gain']:.1%}"
                      f"  mild shipped {x['mild_shipped']:.1%}  minutes {x['minutes_to_ship']:.1f}"
                      f"  healthy rolled back {x['healthy_rolled_back']:.2%}  SARSOP minus it "
                      f"{x['sarsop_minus_policy_min_per_100']:+.2f} ± {x['sarsop_minus_policy_se_min_per_100']:.2f}"
                      f" outage-min/100  ({x['setting']})")
    out = pd.DataFrame(rows).drop_duplicates(["main_drift", "family", "symbols"]).sort_values(
        ["main_drift", "family", "symbols"])
    out.to_csv(CAL_RESULTS / "rules_tuned_symbols.csv", index=False, float_format="%.6g")
    print(f"wrote {CAL_RESULTS / 'rules_tuned_symbols.csv'}")


if __name__ == "__main__":
    main()
