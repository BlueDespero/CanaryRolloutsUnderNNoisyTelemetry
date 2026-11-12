"""Iteration 1: solve the 21-state canary POMDP, compare with baselines, run early-warning checks.

Scenarios: P(bad) in {0.02, 0.15, 0.25} x requests per window R in {1e4, 3e4, 1e5};
the main scenario is the justified default (P(bad) 0.15, R 3e4). Baselines are tuned
on seed set A and reported on seed set B.

Writes
  results/iter1_table.csv        one row per (scenario, policy)
  results/iter1_checks.json      early-warning check values per scenario
  figures/iter1_policy_maps.png  SARSOP action over the health simplex, per stage
  figures/iter1_belief_traces.png  P(bad) over time for sample regression episodes

Usage: uv run python scripts/run_iter1.py [--quick] [--workers N]
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd

from canary.experiment import run_scenarios
from canary.models import canary as cm

ROOT = Path(__file__).resolve().parent.parent
RESULTS, FIGURES = ROOT / "results", ROOT / "figures"


def scenario_params(p_bad_total: float, requests: float) -> cm.CanaryParams:
    base = cm.CanaryParams()
    crit_share = base.prior[2] / (base.prior[1] + base.prior[2])  # keep critical:regression ~ 1:3
    prior = (1 - p_bad_total, p_bad_total * (1 - crit_share), p_bad_total * crit_share, 0.0)
    return replace(base, prior=prior, telemetry=replace(base.telemetry, requests_per_window=requests))


def main() -> None:
    global RESULTS, FIGURES
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true",
                        help="main scenario only, fewer episodes; writes to results/quick and figures/quick")
    parser.add_argument("--workers", type=int, default=None,
                        help="scenarios run in parallel (default: one per CPU, at most one per scenario)")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)  # progress shows up even when redirected to a log
    n_tune, n_eval = (100, 300) if args.quick else (300, 2000)
    grid = [(0.15, 3e4)] if args.quick else list(itertools.product((0.02, 0.15, 0.25), (1e4, 3e4, 1e5)))
    if args.quick:
        RESULTS, FIGURES = RESULTS / "quick", FIGURES / "quick"
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)

    jobs = []
    for p, r in grid:
        main_scenario = (p, r) == (0.15, 3e4)
        figures = {"policy_maps": FIGURES / "iter1_policy_maps.png",
                   "belief_traces": FIGURES / "iter1_belief_traces.png"} if main_scenario else None
        jobs.append(dict(params=scenario_params(p, r), label={"p_bad": p, "requests": r},
                         n_tune=n_tune, n_eval=n_eval, figures=figures))
    order = {(p, r): i for i, (p, r) in enumerate(grid)}

    def rank(d: dict) -> int:
        return order[(d["p_bad"], d["requests"])]

    all_rows, all_checks = [], []
    for job, rows, checks in run_scenarios(jobs, args.workers):
        p, r = job["label"]["p_bad"], job["label"]["requests"]
        all_rows = sorted(all_rows + rows, key=rank)
        all_checks = sorted(all_checks + [checks], key=rank)
        # Write after every scenario so a late failure does not lose earlier results.
        pd.DataFrame(all_rows).to_csv(RESULTS / "iter1_table.csv", index=False, float_format="%.5f")
        (RESULTS / "iter1_checks.json").write_text(json.dumps(all_checks, indent=2, default=str))
        print(f"\nP(bad)={p} R={r:.0e}: SARSOP [{checks['sarsop_lower']:.4f}, {checks['sarsop_upper']:.4f}] "
              f"FIB {checks['fib']:.4f} QMDP {checks['qmdp']:.4f}")
        for failure in checks["failed_checks"]:
            print(f"  CHECK FAILED: {failure}")
        if not rows:
            continue
        print(f"  model-sampled MC {checks['sarsop_mc_return_model']:.4f} "
              f"+/- {1.96 * checks['sarsop_mc_se_model']:.4f}; telemetry return "
              f"{checks['sarsop_telemetry_return']:.4f} ({checks['seconds']:.0f}s)")
        print(f"  best baseline {checks['best_baseline']}: SARSOP - it = "
              f"{checks['sarsop_minus_best_baseline']:+.4f} +/- {1.96 * checks['sarsop_minus_best_baseline_se']:.4f}")
        print(f"  SARSOP holds {checks['sarsop_holds']}")

    table = pd.DataFrame(all_rows)
    cols = ["p_bad", "requests", "policy", "return", "return_se", "false_rollback_rate",
            "escape_rate_regression", "escape_rate_critical", "healthy_mean_steps",
            "sarsop_minus_policy", "se_paired"]
    main_rows = table[(table.p_bad == 0.15) & (table.requests == 3e4)] if len(table) else table
    print("\n" + main_rows[cols].to_string(index=False))
    failed = sum(bool(c["failed_checks"]) for c in all_checks)
    print(f"\n{failed} of {len(all_checks)} scenarios have failed checks (see iter1_checks.json)")


if __name__ == "__main__":
    main()
