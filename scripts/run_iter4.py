"""Iteration 4: cost sensitivity and the speed-vs-harm Pareto points (docs/plans/iteration-4.md, D48).

**costs** (plan step 2). Our score prices harm, waiting and false rollbacks with values
we chose; SARSOP is optimised for them and the rules are tuned to them. Each price is
varied one at a time around both main scenarios (D34: drift 0.05 and 0.10), with SARSOP
re-solved (alphabet tuned, D35/D47) and every rule re-tuned at that price:

| price | main | values |
|---|---|---|
| false rollback (extra cost of rolling back a healthy release) | 0.03 | 0.01, 0.1 |
| value of shipping a healthy release | 0.25 | 0.05, 1.0 |
| mild bug (regression) reaching 100%, relative to a critical bug | 1 | 0.1, 3 |
| time cost per 5-minute window | 0.001 | 0, 0.005 |

**pareto** (plan step 3). For each main scenario, every rule family over its whole
tuning grid plus the documented defaults, evaluated on the evaluation episodes; and
SARSOP re-solved with a weight on all harm (``CanaryParams.harm_weight``). Each point is
(minutes to ship a healthy release, counting a false rollback as a retry (D49), outage-minutes
of harm per 100 releases, D48).

Outputs (results/iter4/): costs_table.csv, costs_checks.json, pareto_points.csv.
Usage: CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/run_iter4.py costs|pareto [--workers N] [--quick]
       [--weights 5.25,5.5]  (pareto: add SARSOP harm weights to the existing points)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import pandas as pd
from run_iter2 import CAL_RESULTS, CALIBRATION, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params

from canary import simulate as sim
from canary.experiment import (GRID, SEED_EVAL, configurations, default_workers, defaults, family,
                               run_scenarios, solve_scenario)
from canary.models import canary as cm
from canary.policies import AlphaVectorPolicy

ROOT = Path(__file__).resolve().parent.parent
OUT = CAL_RESULTS if ITER5_FAMILY else ROOT / "results" / "iter4"  # D54, D58
PRICES = {  # CanaryParams field -> values tried (main value in the docstring table)
    "false_rollback": (0.01, 0.1),
    "healthy_completion": (0.05, 1.0),
    "regression_cost_ratio": (0.1, 3.0),
    "time_cost": (0.0, 0.005),
}
# SARSOP's Pareto curve; the steps between 4 and 8 trace where it turns to rolling back everything.
HARM_WEIGHTS = (0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0)
STEP_MINUTES = 5.0


def main_params(drift: float) -> cm.CanaryParams:
    return realistic_params(**dict(MAIN, drift=drift))


def cost_jobs(n_tune: int, n_eval: int, timeout: float) -> list[dict]:
    jobs = []
    for drift in MAIN_DRIFTS:
        base = main_params(drift)
        jobs.append(dict(params=base, label={"main_drift": drift, "price": "main", "value": None},
                         n_tune=n_tune, n_eval=n_eval, sarsop_timeout=timeout))
        for field, values in PRICES.items():
            for v in values:
                jobs.append(dict(params=replace(base, **{field: v}),
                                 label={"main_drift": drift, "price": field, "value": v},
                                 n_tune=n_tune, n_eval=n_eval, sarsop_timeout=timeout))
    return jobs


def run_costs(args, n_tune: int, n_eval: int, out: Path) -> None:
    rows, checks = [], []
    for job, r, c in run_scenarios(cost_jobs(n_tune, n_eval, args.timeout), args.workers):
        rows += r
        checks.append(c)
        lab = job["label"]
        print(f"[{lab['main_drift']}] {lab['price']} = {lab['value']}: SARSOP alphabet {c['sarsop_alphabet']}, "
              f"best tuned {c['best_baseline']}: SARSOP - it = {c['sarsop_minus_best_baseline'] * 294:+.2f} "
              f"+/- {1.96 * c['sarsop_minus_best_baseline_se'] * 294:.2f} outage-min/100 "
              f"{'' if c['sarsop_converged'] else '(not converged)'}", flush=True)
        pd.DataFrame(rows).to_csv(out / "costs_table.csv", index=False, float_format="%.6g")
        (out / "costs_checks.json").write_text(json.dumps(checks, indent=2, default=str))


def minutes_to_ship(summary: dict) -> float:
    """Expected minutes until a healthy release reaches 100%, retrying after a false rollback.

    Minutes per attempt / share of attempts that complete (a geometric number of tries). A
    policy that rolls back every healthy release never ships one: infinite. Without the
    retry, rolling back at once would look fastest (D49).
    """
    done = summary["healthy_complete_rate"]
    return summary["healthy_mean_steps"] * STEP_MINUTES / done if done > 0 else float("inf")


def point(drift: float, kind: str, fam: str, setting: str, summary: dict, extra: dict | None = None) -> dict:
    return {"main_drift": drift, "kind": kind, "family": fam, "setting": setting,
            "minutes_to_ship_healthy": minutes_to_ship(summary),
            "minutes_per_healthy_release": summary["healthy_mean_steps"] * STEP_MINUTES,
            "harm_minutes_per_100": summary["harm_minutes_per_100"],
            "harm_minutes_per_100_se": summary["harm_minutes_per_100_se"],
            "return": summary["return"], "return_se": summary["return_se"],
            "false_rollback_rate": summary["false_rollback_rate"],
            "escape_rate_regression": summary["escape_rate_regression"],
            "escape_rate_critical": summary["escape_rate_critical"], **(extra or {})}


def rule_points(drift: float, fam_name: str, n_eval: int) -> list[dict]:
    """Every configuration of one rule family on the main scenario's evaluation episodes."""
    params = main_params(drift)
    model = cm.canary_pomdp(params)
    out = []
    for _, pol in configurations(GRID[fam_name]):
        out.append(point(drift, "rule", fam_name, pol.name, sim.summarise(sim.run(model, params, pol, n_eval, SEED_EVAL),
                                                                         params.prior)))
    return out


def default_points(drift: float, n_eval: int) -> list[dict]:
    params = main_params(drift)
    model = cm.canary_pomdp(params)
    return [point(drift, "default", family(pol.name).replace(" default", ""), pol.name,
                  sim.summarise(sim.run(model, params, pol, n_eval, SEED_EVAL), params.prior))
            for pol in defaults()]


def sarsop_point(drift: float, weight: float, n_tune: int, n_eval: int, timeout: float) -> dict:
    """SARSOP solved with harm weighted by ``weight`` (alphabet tuned under that weight)."""
    params = replace(main_params(drift), harm_weight=weight)
    sol = solve_scenario(params, n_tune, timeout, tune_alphabet=True, tune_baselines=False)
    pol = AlphaVectorPolicy(sol.sarsop.policy, name=f"SARSOP (harm weight {weight})")
    summary = sim.summarise(sim.run(sol.sarsop_model, sol.sarsop_params, pol, n_eval, SEED_EVAL), params.prior)
    # The score at weight w is not comparable across w; report the main-model score instead.
    base = main_params(drift)
    main_summary = sim.summarise(sim.run(sol.sarsop_model, sol.sarsop_params, pol, n_eval, SEED_EVAL, world=base),
                                 base.prior)
    return point(drift, "sarsop", "SARSOP", pol.name, main_summary,
                 {"harm_weight": weight, "sarsop_alphabet": sol.sarsop_params.telemetry.alphas,
                  "sarsop_converged": sol.sarsop.converged, "weighted_return": summary["return"]})


def run_extra_weights(args, n_tune: int, n_eval: int, out: Path) -> None:
    """More SARSOP points (``--weights``), merged into an existing pareto_points.csv.

    The first run's weights left a gap where SARSOP turns from catching bad releases to
    rolling back everything (between 4 and 6); extra weights trace that stretch.
    """
    weights = [float(w) for w in args.weights.split(",")]
    path = out / "pareto_points.csv"
    old = pd.read_csv(path)
    with ProcessPoolExecutor(max_workers=args.workers or default_workers()) as pool:
        futures = [pool.submit(sarsop_point, d, w, n_tune, n_eval, args.timeout) for d in MAIN_DRIFTS for w in weights]
        new = pd.DataFrame([f.result() for f in futures])
    keep = ~((old.kind == "sarsop") & old.harm_weight.isin(weights))
    merged = pd.concat([old[keep], new], ignore_index=True)
    merged.to_csv(path, index=False, float_format="%.6g")
    print(f"  added {len(new)} SARSOP points for weights {weights}")


def run_pareto(args, n_tune: int, n_eval: int, out: Path) -> None:
    if args.weights:
        return run_extra_weights(args, n_tune, n_eval, out)
    workers = args.workers or default_workers()
    points = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(sarsop_point, d, w, n_tune, n_eval, args.timeout)
                   for d in MAIN_DRIFTS for w in HARM_WEIGHTS]
        futures += [pool.submit(rule_points, d, f, n_eval) for d in MAIN_DRIFTS for f in GRID]
        futures += [pool.submit(default_points, d, n_eval) for d in MAIN_DRIFTS]
        for i, fut in enumerate(futures):
            res = fut.result()
            points += res if isinstance(res, list) else [res]
            pd.DataFrame(points).to_csv(out / "pareto_points.csv", index=False, float_format="%.6g")
            print(f"  {i + 1}/{len(futures)} done ({len(points)} points)", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("costs", "pareto"))
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--timeout", type=float, default=300.0, help="SARSOP time limit in seconds")
    parser.add_argument("--quick", action="store_true", help="small n, writes to results/quick/iter4")
    parser.add_argument("--weights", default=None,
                        help="pareto only: comma-separated extra SARSOP harm weights, merged into the existing csv")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)
    n_tune, n_eval, out = (200, 1500, OUT) if not args.quick else (50, 100, ROOT / "results" / "quick" / "iter4")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    (run_costs if args.mode == "costs" else run_pareto)(args, n_tune, n_eval, out)
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
