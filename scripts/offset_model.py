"""Decision D61 (post hoc): SARSOP with a hidden canary latency offset, in worlds with and without it.

The headline SARSOP (28 states) reads a healthy canary that is steadily 5.3% slower than its
baseline as a mild bug: in that post-hoc world it rolls back 6.5% of healthy releases and
loses to Flagger's documented default (results/iter5r_findings.md). This script solves the
offset-aware model (:mod:`canary.models.offset`: offset 0 or +5.3%, prior 50/50, fixed
within a rollout; 56 states) on each main scenario's tuned alphabet and evaluates, on the
evaluation seed with 1,500 releases per health and common random numbers:

* SARSOP-offset (56 states) and the headline SARSOP (28 states), both on the tuned alphabet;
* the tuned SPRT and the tuned CUSUM (the best rules) and Flagger's documented default,
  each prepared in the assumed main world, as in the wrong-model runs (D28);

in two true worlds: the main scenario (no offset) and the post-hoc world where every
canary is 5.3% slower (``run_iter3.slower_canary``). Both worlds are priced in the main
scenario's cost unit (D36). Each row gets the paired difference from SARSOP-offset.

Writes results/<cal>/offset_model.csv and results/<cal>/offset_model_log.txt (stdout).
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/offset_model.py
"""

from __future__ import annotations

import os
import time

import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params
from run_iter3 import CANARY_SLOWDOWN, slower_canary

from canary import experiment as ex
from canary import simulate as sim
from canary.models import canary as cm
from canary.models import offset as om
from canary.policies import AlphaVectorPolicy

N_EVAL = 1500
OUTAGE_MIN_PER_100 = 0.049 * 60 * 100  # one score unit in outage-min per 100 releases (D9)
OFFSETS, OFFSET_PRIOR = (0.0, CANARY_SLOWDOWN), (0.5, 0.5)


def paired(a: list, b: list, prior) -> tuple[float, float]:
    """Prior-weighted mean of the per-episode return difference a - b, and its standard error."""
    diff, var = 0.0, 0.0
    for h in range(len(cm.HEALTH)):
        ra = np.array([e.ret for e in a if e.health == h])
        rb = np.array([e.ret for e in b if e.health == h])
        if len(ra) == 0:
            continue
        d = ra - rb
        diff += prior[h] * d.mean()
        var += prior[h] ** 2 * d.var(ddof=1) / len(d)
    return float(diff), float(np.sqrt(var))


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r and CANARY_SOLUTION_CACHE")
    rows = []
    for drift in MAIN_DRIFTS:
        params = realistic_params(**dict(MAIN, drift=drift))
        sol = ex.solve_scenario(params, n_tune=200)  # cached headline solution
        sp = sol.sarsop_params
        model = om.offset_pomdp(sp, OFFSETS, OFFSET_PRIOR)
        t0 = time.perf_counter()
        res = ex.solve_sarsop(model, timeout=900.0)
        print(f"\ndrift {drift:g}: offset model {model.n_states} states solved in {time.perf_counter() - t0:.0f}s, "
              f"converged {res.converged}, relative gap {res.relative_gap:.2e}, "
              f"value at b0 [{res.lower:.5f}, {res.upper:.5f}]")
        rules = [sol.tuned[f] for f in sol.tuned if f.startswith(("B6", "B8"))] + \
                [p for p in ex.defaults() if p.name.startswith("B1 flagger default")]
        worlds = {"no offset (main)": params,
                  f"canary {100 * CANARY_SLOWDOWN:.1f}% slower for every release (post hoc)": slower_canary(params)}
        for wname, w in worlds.items():
            world = ex.priced_like(w, params)
            runs = {
                "SARSOP-offset (56 states, post hoc D61)":
                    sim.run(model, sp, AlphaVectorPolicy(res.policy, name="SARSOP-offset"), N_EVAL, ex.SEED_EVAL,
                            world=world),
                "SARSOP (28 states, headline)":
                    sim.run(sol.sarsop_model, sp, AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"), N_EVAL,
                            ex.SEED_EVAL, world=world),
            }
            for pol in rules:
                runs[pol.name] = sim.run(sol.model, params, pol, N_EVAL, ex.SEED_EVAL, world=world)
            ref = runs["SARSOP-offset (56 states, post hoc D61)"]
            for name, eps in runs.items():
                s = sim.summarise(eps, world.prior)
                d, se = paired(ref, eps, world.prior)
                rows.append({
                    "main_drift": drift, "world": wname, "policy": name,
                    "return": s["return"], "return_se": s["return_se"],
                    "healthy_rollback_rate": s.get("healthy_rollback_rate", np.nan),
                    "mild_shipped": s.get("regression_complete_rate", np.nan),
                    "critical_shipped": s.get("critical_complete_rate", np.nan),
                    "healthy_minutes": s.get("healthy_mean_steps", np.nan) * params.step_minutes,
                    "harm_minutes_per_100": s.get("harm_minutes_per_100", np.nan),
                    "offset_model_minus_policy_min_per_100": d * OUTAGE_MIN_PER_100,
                    "se_min_per_100": se * OUTAGE_MIN_PER_100,
                })
                r = rows[-1]
                print(f"  {wname[:34]:<34} {name[:44]:<44} return {r['return']:.5f}  "
                      f"healthy rolled back {r['healthy_rollback_rate']:6.2%}  mild shipped {r['mild_shipped']:6.2%}  "
                      f"offset model minus it {r['offset_model_minus_policy_min_per_100']:+6.2f} "
                      f"± {r['se_min_per_100']:.2f} outage-min/100")
    out = pd.DataFrame(rows)
    out.to_csv(CAL_RESULTS / "offset_model.csv", index=False, float_format="%.6g")
    print(f"\nwrote {CAL_RESULTS / 'offset_model.csv'}")


if __name__ == "__main__":
    main()
