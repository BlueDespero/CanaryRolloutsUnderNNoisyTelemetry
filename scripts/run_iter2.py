"""Iteration 2: re-run the policy comparison on the data-calibrated model.

Realism changes (``results/realism_findings.md``), each varied one at a time
around the main scenario:

| knob | main | sweep | source |
|---|---|---|---|
| latency drift tau | 0.10 | 0, 0.05, 0.18 | Zenodo healthy runs: 0.04-0.18, median ~0.12 |
| error-rate variation (log-sd) | 0.5 | 0, 1.0, 1.5 | 2-4x over-dispersion (NASA-HTTP, Zenodo); not reliably calibratable, assumption |
| silent share of bad releases | 0.3 | 0, 0.7 | incident studies 14-45% missed by monitors; RCAEval RE3 70% |
| in-flight cost per step | 0.005 | 0, 0.02 | user decision: reward ending bad releases quickly (assumption) |
| requests per window R | 3e4 | 1e4, 1e5 | iteration 1 difficulty knob |

P(bad) = 0.15 throughout; visible bad releases keep the critical:regression
ratio of about 1:3.

Writes results/iter2_table.csv, results/iter2_checks.json and figures/iter2_*.png.
Usage: uv run python scripts/run_iter2.py [--quick] [--workers N]
       uv run python scripts/run_iter2.py --retry-unconverged [--timeout 1800]
           re-solves only scenarios whose SARSOP run did not converge, with a longer
           time limit, and replaces their rows in the existing results.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd

from canary.experiment import run_scenarios
from canary.models import canary as cm

ROOT = Path(__file__).resolve().parent.parent
RESULTS, FIGURES = ROOT / "results", ROOT / "figures"
MAIN = {"drift": 0.10, "error_cv": 0.5, "silent_share": 0.3, "inflight": 0.005, "requests": 3e4}
SWEEPS = {
    "drift": (0.0, 0.05, 0.18),
    "error_cv": (0.0, 1.0, 1.5),
    "silent_share": (0.0, 0.7),
    "inflight": (0.0, 0.02),
    "requests": (1e4, 1e5),
}


def realistic_params(drift, error_cv, silent_share, inflight, requests, p_bad=0.15) -> cm.CanaryParams:
    base = cm.CanaryParams()
    prior = cm.split_prior(p_bad, silent_share)
    telemetry = replace(base.telemetry, requests_per_window=requests, latency_drift=drift,
                        error_rate_cv=error_cv)
    return replace(base, prior=prior, telemetry=telemetry, inflight_cost=inflight)


def scenarios(quick: bool) -> list[dict]:
    grid = [dict(MAIN, varied="main")]
    if not quick:
        for knob, values in SWEEPS.items():
            grid += [dict(MAIN, **{knob: v}, varied=knob) for v in values]
    return grid


def _key(d: dict) -> tuple:
    return tuple(d[k] for k in (*MAIN, "varied"))


def in_scenario_order(rows: list[dict], checks: list[dict]) -> tuple[list[dict], list[dict]]:
    """Sort rows and checks by the scenario grid's order (retries are appended at the end)."""
    order = {_key(sc): i for i, sc in enumerate(scenarios(quick=False))}

    def rank(d: dict) -> int:
        return order.get(_key(d), len(order))

    return sorted(rows, key=rank), sorted(checks, key=rank)


def main() -> None:
    global RESULTS, FIGURES
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true",
                        help="main scenario only, fewer episodes; writes to results/quick and figures/quick")
    parser.add_argument("--retry-unconverged", action="store_true")
    parser.add_argument("--timeout", type=float, default=300.0, help="SARSOP time limit in seconds")
    parser.add_argument("--oracle", choices=("none", "main", "all"), default="main",
                        help="also re-tune baselines on the evaluation episodes (in-sample check)")
    parser.add_argument("--workers", type=int, default=None,
                        help="scenarios run in parallel (default: one per CPU, at most one per scenario)")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)  # progress shows up even when redirected to a log
    n_tune, n_eval = (100, 300) if args.quick else (200, 1500)
    if args.quick:
        RESULTS, FIGURES = RESULTS / "quick", FIGURES / "quick"
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)

    all_rows, all_checks = [], []
    todo = scenarios(args.quick)
    if args.retry_unconverged:
        all_checks = json.loads((RESULTS / "iter2_checks.json").read_text())
        table_path = RESULTS / "iter2_table.csv"
        all_rows = pd.read_csv(table_path).to_dict("records") if table_path.stat().st_size > 2 else []
        retry = [c for c in all_checks
                 if any("not converged" in f for f in c["failed_checks"] + c.get("warnings", []))]
        todo = [{k: c[k] for k in (*MAIN, "varied")} for c in retry]
        all_checks = [c for c in all_checks if c not in retry]
    jobs = []
    for sc in todo:
        figures = None
        if sc["varied"] == "main":
            figures = {"policy_maps": FIGURES / "iter2_policy_maps.png",
                       "belief_traces": FIGURES / "iter2_belief_traces.png"}
        jobs.append(dict(params=realistic_params(**{k: sc[k] for k in MAIN}), label=sc, n_tune=n_tune,
                         n_eval=n_eval, figures=figures, sarsop_timeout=args.timeout,
                         oracle=args.oracle == "all" or (args.oracle == "main" and sc["varied"] == "main")))
    for job, rows, checks in run_scenarios(jobs, args.workers):
        sc, knobs = job["label"], {k: job["label"][k] for k in MAIN}
        all_rows += rows
        all_checks.append(checks)
        all_rows, all_checks = in_scenario_order(all_rows, all_checks)
        pd.DataFrame(all_rows).to_csv(RESULTS / "iter2_table.csv", index=False, float_format="%.5f")
        (RESULTS / "iter2_checks.json").write_text(json.dumps(all_checks, indent=2, default=str))
        print(f"\n{sc['varied']}: {knobs}  SARSOP [{checks['sarsop_lower']:.4f}, {checks['sarsop_upper']:.4f}] "
              f"FIB {checks['fib']:.4f} QMDP {checks['qmdp']:.4f}")
        for failure in checks["failed_checks"]:
            print(f"  CHECK FAILED: {failure}")
        for warning in checks.get("warnings", []):
            print(f"  warning: {warning}")
        if rows:
            print(f"  best baseline {checks['best_baseline']}: SARSOP - it = "
                  f"{checks['sarsop_minus_best_baseline']:+.4f} +/- "
                  f"{1.96 * checks['sarsop_minus_best_baseline_se']:.4f}")
        if "best_oracle_baseline" in checks:
            print(f"  best ORACLE-tuned baseline {checks['best_oracle_baseline']}: SARSOP - it = "
                  f"{checks['sarsop_minus_best_oracle']:+.4f} +/- {1.96 * checks['sarsop_minus_best_oracle_se']:.4f}")

    table = pd.DataFrame(all_rows)
    cols = ["policy", "return", "return_se", "false_rollback_rate", "escape_rate_regression",
            "escape_rate_critical", "escape_rate_silent", "healthy_mean_steps",
            "sarsop_minus_policy", "se_paired"]
    if len(table) and (table.varied == "main").any():
        print("\n" + table[table.varied == "main"][cols].to_string(index=False))
    failed = sum(bool(c["failed_checks"]) for c in all_checks)
    print(f"\n{failed} of {len(all_checks)} scenarios have failed checks (see iter2_checks.json)")


if __name__ == "__main__":
    main()
