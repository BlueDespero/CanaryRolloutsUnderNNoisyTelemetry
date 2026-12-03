"""Decision D57: a tuned CUSUM baseline (B8) on the iteration 5 main scenarios.

CUSUM (Page 1954) is the change-detection rule: an SPRT whose sum never drops below 0,
so calm windows cannot bank evidence of health (``canary.policies.CusumPolicy``). It
is tuned on the tuning seed exactly like every other rule (best prior-weighted return
over its grid, ``n_tune`` releases per health) and reported on the evaluation seed,
paired with SARSOP, the tuned SPRT and the tuned belief threshold (B7). The cached
iteration 5 solutions are reused, so SARSOP and the other rules are the very policies
of ``results/iter5/sweep_table.csv``.

CUSUM is not added to ``experiment.GRID``: that would change every cached solution's
key and force a full re-solve. The tuned settings are written to
``results/iter5/cusum_tuned.json`` for the IBM replay (``ibm_incidents.py``), where
CUSUM's numbers are post hoc (the incidents were seen before it was added).

Usage: CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/cusum.py
"""

from __future__ import annotations

import itertools
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary import simulate as sim
from canary.policies import AlphaVectorPolicy, CusumPolicy

ROOT = Path(__file__).resolve().parent.parent
OUT = CAL_RESULTS  # results/iter5 or results/iter5r (D58)
N_TUNE, N_EVAL = 200, 1500  # as run_iter2.py
GRID = {
    "h": (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 13.0, 16.0),
    "bake": (1, 2, 3, 5, 8),
    "clear": (0.0, 0.25, 0.5, 1.0),
}
OPEN_EDGES = {"h": (True, True), "bake": (False, True), "clear": (False, False)}  # (low, high)


def label(h: float, bake: int, clear: float) -> str:
    return f"B8 CUSUM (h={h:g}, bake {bake}, clear {clear:g})"


def main_solution(drift: float) -> ex.Solution:
    return ex.solve_scenario(realistic_params(**dict(MAIN, drift=drift)), n_tune=N_TUNE)


def tune(drift: float) -> tuple[dict, list[dict], list[str]]:
    sol = main_solution(drift)
    trials = []
    for h, bake, clear in itertools.product(*GRID.values()):
        pol = CusumPolicy(h=h, bake=bake, clear=clear, name=label(h, bake, clear))
        s = sim.summarise(sim.run(sol.model, sol.params, pol, N_TUNE, ex.SEED_TUNE), sol.params.prior)
        trials.append({"main_drift": drift, "h": h, "bake": bake, "clear": clear,
                       "tuning_return": s["return"], "tuning_return_se": s["return_se"]})
    best = max(trials, key=lambda t: t["tuning_return"])
    edges = []
    for k, (lo, hi) in OPEN_EDGES.items():
        if lo and best[k] == GRID[k][0]:
            edges.append(f"{k}={best[k]} (lowest offered)")
        if hi and best[k] == GRID[k][-1]:
            edges.append(f"{k}={best[k]} (highest offered)")
    return best, trials, edges


def evaluate(drift: float, best: dict) -> list[dict]:
    sol = main_solution(drift)
    cusum = CusumPolicy(h=best["h"], bake=best["bake"], clear=best["clear"],
                        name=label(best["h"], best["bake"], best["clear"]))
    runs = {"SARSOP": sim.run(sol.sarsop_model, sol.sarsop_params,
                              AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"), N_EVAL, ex.SEED_EVAL)}
    fixed = AlphaVectorPolicy(sol.fixed.policy, name=ex.FIXED_SARSOP)
    for pol in (cusum, sol.tuned["B6 SPRT"], sol.tuned["B7 belief-threshold"], fixed):
        runs[pol.name] = sim.run(sol.model, sol.params, pol, N_EVAL, ex.SEED_EVAL)
    rows = ex.summary_rows(runs, sol.params.prior, {"main_drift": drift})
    for r in rows:  # like for like (D88): SARSOP on the 9 default symbols minus this rule
        r["fixed_minus_policy"], r["se_fixed_paired"] = sim.paired_difference(
            runs[ex.FIXED_SARSOP], runs[r["policy"]], sol.params.prior)
    return rows


def one_main(drift: float) -> tuple[dict, list[dict], list[str], list[dict]]:
    best, trials, edges = tune(drift)
    return best, trials, edges, evaluate(drift, best)


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r and CANARY_SOLUTION_CACHE (reuses the iteration 5 solutions)")
    sys.stdout.reconfigure(line_buffering=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(MAIN_DRIFTS)) as pool:
        results = list(pool.map(one_main, MAIN_DRIFTS))
    tuned, all_trials, rows = {}, [], []
    for drift, (best, trials, edges, evals) in zip(MAIN_DRIFTS, results):
        tuned[f"{drift:g}"] = {**best, "name": label(best["h"], best["bake"], best["clear"]), "grid_edges": edges}
        all_trials += trials
        rows += evals
        print(f"\ndrift {drift:g}: tuned {tuned[f'{drift:g}']['name']}"
              + (f"  (at grid edge: {', '.join(edges)})" if edges else ""))
        for r in evals:
            print(f"  {r['policy']:<45} return {r['return']:.5f}  SARSOP minus it {r['sarsop_minus_policy']:+.5f}"
                  f" +/- {1.96 * r['se_paired']:.5f}  wrong rollbacks {r['false_rollback_rate']:.4f}"
                  f"  healthy steps {r['healthy_mean_steps']:.2f}")
    pd.DataFrame(all_trials).to_csv(OUT / "cusum_tuning.csv", index=False, float_format="%.6g")
    pd.DataFrame(rows).to_csv(OUT / "cusum_table.csv", index=False, float_format="%.6g")
    (OUT / "cusum_tuned.json").write_text(json.dumps(tuned, indent=2) + "\n")


if __name__ == "__main__":
    main()
