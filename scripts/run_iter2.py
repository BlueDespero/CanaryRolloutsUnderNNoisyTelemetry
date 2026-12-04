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
       uv run python scripts/run_iter2.py --main-drifts 0.05,0.10 --name iter3/sweep
           both D34 main scenarios and the sweep around each (22 distinct scenarios),
           written to results/iter3/sweep_* and figures/iter3/sweep_*
       uv run python scripts/run_iter2.py --retry-unconverged [--timeout 1800]
           re-solves only scenarios whose SARSOP run did not converge, with a longer
           time limit, and replaces their rows in the existing results.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd

from canary.experiment import run_scenarios
from canary.models import canary as cm

ROOT = Path(__file__).resolve().parent.parent
RESULTS, FIGURES = ROOT / "results", ROOT / "figures"

# Calibration (D54): "iter3" (default) = the values behind iterations 2-4; "iter5" = the
# pre-registered refit in results/iter5/noise_fit.json (docs/plans/iteration-5-preregistration.md);
# "iter5r" = the same refit with tau from adjacent windows only (D58), results/iter5r.
CALIBRATION = os.environ.get("CANARY_CALIBRATION", "iter3")
ITER5_FAMILY = CALIBRATION in ("iter5", "iter5r")  # both use the iteration 5 protocol and scripts
CAL_RESULTS = ROOT / "results" / CALIBRATION  # where iteration 5-style scripts write (iter5 or iter5r)
if os.environ.get("CANARY_SYMBOLS") == "9":  # D90: SARSOP on the 9-symbol set, results kept apart
    CAL_RESULTS = ROOT / "results" / f"{CALIBRATION}_s9"
# D96: real-data replays start at the code change (baselines unchanged), results kept apart
FROM_CHANGE = os.environ.get("CANARY_REPLAY_FROM_CHANGE") == "1"
if FROM_CHANGE:
    CAL_RESULTS = CAL_RESULTS.parent / f"{CAL_RESULTS.name}_change"
if ITER5_FAMILY:
    _FIT = json.loads((CAL_RESULTS / "noise_fit.json").read_text())
    MAIN = {"drift": _FIT["tau_main"], "error_cv": _FIT["s_main"], "silent_share": 0.3, "inflight": 0.005,
            "requests": 3e4, "p_bad": _FIT["p_bad"]}
    SWEEPS = {k: tuple(v) for k, v in _FIT["sweep"].items()}
    MAIN_DRIFTS = (_FIT["tau_main"], _FIT["tau_noisy"])
    WORLDS = {k: tuple(v) for k, v in _FIT["worlds"].items()}
elif CALIBRATION == "iter3":
    MAIN = {"drift": 0.10, "error_cv": 0.5, "silent_share": 0.3, "inflight": 0.005, "requests": 3e4, "p_bad": 0.15}
    SWEEPS = {
        "drift": (0.0, 0.05, 0.18),
        "error_cv": (0.0, 1.0, 1.5),
        "silent_share": (0.0, 0.7),
        "inflight": (0.0, 0.02),
        "requests": (1e4, 1e5),
    }
    MAIN_DRIFTS = (0.05, 0.10)  # D34
    WORLDS = {"p_bad": (0.05, 0.30), "drift": (0.0, 0.18), "error_cv": (0.0, 1.0)}  # run_iter3's test worlds
else:
    raise SystemExit(f"unknown CANARY_CALIBRATION {CALIBRATION!r} (iter3, iter5 or iter5r)")
KNOB_DEFAULTS = {"p_bad": 0.15}  # knobs missing from older results files


def realistic_params(drift, error_cv, silent_share, inflight, requests, p_bad=0.15) -> cm.CanaryParams:
    base = cm.CanaryParams()
    prior = cm.split_prior(p_bad, silent_share)
    telemetry = replace(base.telemetry, requests_per_window=requests, latency_drift=drift,
                        error_rate_cv=error_cv)
    return replace(base, prior=prior, telemetry=telemetry, inflight_cost=inflight)


def scenarios(quick: bool, main_drifts: tuple[float, ...] = (MAIN["drift"],)) -> list[dict]:
    """The main scenario(s) and the one-knob-at-a-time sweep around each.

    With several main drifts (decision D34: 0.05 and 0.10), a drift value that is
    itself a main is not repeated as a sweep point, and a drift sweep point is the
    same scenario whichever main it varies, so it is listed once.
    """
    grid = [dict(MAIN, drift=d, varied="main") for d in main_drifts]
    if not quick:
        for d in main_drifts:
            main = dict(MAIN, drift=d)
            for knob, values in SWEEPS.items():
                for v in values:
                    if knob == "drift" and v in main_drifts:
                        continue
                    sc = dict(main, **{knob: v}, varied=knob)
                    if _key(sc) not in {_key(g) for g in grid}:
                        grid.append(sc)
    return grid


def _key(d: dict) -> tuple:
    return tuple(d.get(k, KNOB_DEFAULTS.get(k)) for k in (*MAIN, "varied"))


def in_scenario_order(rows: list[dict], checks: list[dict],
                      main_drifts: tuple[float, ...] = (MAIN["drift"],)) -> tuple[list[dict], list[dict]]:
    """Sort rows and checks by the scenario grid's order (retries are appended at the end)."""
    order = {_key(sc): i for i, sc in enumerate(scenarios(quick=False, main_drifts=main_drifts))}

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
    parser.add_argument("--main-drifts",
                        default=",".join(map(str, MAIN_DRIFTS)) if ITER5_FAMILY else str(MAIN["drift"]),
                        help="comma-separated latency drifts of the main scenarios (D34: 0.05,0.10)")
    parser.add_argument("--fixed-alphabet", action="store_true",
                        help="SARSOP on the default 9 symbols only (iteration 2 behaviour; no D35 tuning)")
    parser.add_argument("--name", default="iter2",
                        help="output prefix under results/ and figures/, e.g. iter3/sweep")
    args = parser.parse_args()
    mains = tuple(float(x) for x in args.main_drifts.split(","))
    name = args.name
    sys.stdout.reconfigure(line_buffering=True)  # progress shows up even when redirected to a log
    n_tune, n_eval = (100, 300) if args.quick else (200, 1500)
    if args.quick:
        RESULTS, FIGURES = RESULTS / "quick", FIGURES / "quick"
    table_path, checks_path = RESULTS / f"{name}_table.csv", RESULTS / f"{name}_checks.json"
    table_path.parent.mkdir(parents=True, exist_ok=True)
    (FIGURES / name).parent.mkdir(parents=True, exist_ok=True)

    all_rows, all_checks = [], []
    todo = scenarios(args.quick, mains)
    if args.retry_unconverged:
        all_checks = json.loads(checks_path.read_text())
        all_rows = pd.read_csv(table_path).to_dict("records") if table_path.stat().st_size > 2 else []
        # The main drifts come from the results being retried, so the figure names and the
        # scenario order match the original run whatever --main-drifts says.
        mains = tuple(sorted({c["drift"] for c in all_checks if c["varied"] == "main"})) or mains
        retry = [c for c in all_checks
                 if any("not converged" in f for f in c["failed_checks"] + c.get("warnings", []))]
        todo = [{k: c.get(k, KNOB_DEFAULTS.get(k)) for k in (*MAIN, "varied")} for c in retry]
        retried = {_key(sc) for sc in todo}
        all_checks = [c for c in all_checks if c not in retry]
        all_rows = [r for r in all_rows if _key(r) not in retried]  # their re-run rows replace them
    jobs = []
    for sc in todo:
        figures = None
        if sc["varied"] == "main":
            tag = "" if len(mains) == 1 else f"_drift_{sc['drift']}"
            figures = {"policy_maps": FIGURES / f"{name}_policy_maps{tag}.png",
                       "belief_traces": FIGURES / f"{name}_belief_traces{tag}.png"}
        jobs.append(dict(params=realistic_params(**{k: sc[k] for k in MAIN}), label=sc, n_tune=n_tune,
                         n_eval=n_eval, figures=figures, sarsop_timeout=args.timeout,
                         tune_alphabet=not args.fixed_alphabet,
                         oracle=args.oracle == "all" or (args.oracle == "main" and sc["varied"] == "main")))
    for job, rows, checks in run_scenarios(jobs, args.workers):
        sc, knobs = job["label"], {k: job["label"][k] for k in MAIN}
        all_rows += rows
        all_checks.append(checks)
        all_rows, all_checks = in_scenario_order(all_rows, all_checks, mains)
        pd.DataFrame(all_rows).to_csv(table_path, index=False, float_format="%.5f")
        checks_path.write_text(json.dumps(all_checks, indent=2, default=str))
        print(f"\n{sc['varied']}: {knobs}  SARSOP [{checks['sarsop_lower']:.4f}, {checks['sarsop_upper']:.4f}] "
              f"FIB {checks['fib']:.4f} QMDP {checks['qmdp']:.4f}")
        if checks.get("alphabet_candidates"):
            print(f"  SARSOP alphabet {checks['sarsop_alphabet']} ({checks['sarsop_n_symbols']} symbols); "
                  f"tuned minus fixed 9 symbols = {checks['tuned_minus_fixed_sarsop']:+.4f} "
                  f"+/- {1.96 * checks['tuned_minus_fixed_sarsop_se']:.4f}")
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
        print("\n" + table[table.varied == "main"][["drift", *cols]].to_string(index=False))
    failed = sum(bool(c["failed_checks"]) for c in all_checks)
    print(f"\n{failed} of {len(all_checks)} scenarios have failed checks (see {checks_path.name})")


if __name__ == "__main__":
    main()
