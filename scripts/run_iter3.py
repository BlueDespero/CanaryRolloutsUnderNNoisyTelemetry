"""Iteration 3, step 4: test SARSOP in worlds that differ from its assumptions.

SARSOP and every tuned baseline are prepared in an *assumed* world (a main
scenario), then evaluated in a different *true* world, so both sides are equally
wrong (decision D28). For reference, the same true world is also solved and tuned
in itself ("if you had known the truth"); the difference is each method's regret
from the wrong assumptions. Every true world prices harm in the assumed world's
outage unit (D36).

**Pre-registered.** The list below is committed before the first real run, so the
git history shows the worlds were not chosen after seeing results.

The two co-equal main scenarios are D34's: run_iter2's MAIN with latency drift
0.05 and 0.10. Each test world changes exactly one thing relative to its main:

| world | main | test values |
|---|---|---|
| share of bad releases P(bad) | 0.15 | 0.05, 0.30 |
| silent share of bad releases | 0.3 | 0.0, 0.6 |
| regression strength (error rate, latency) | 0.3%, +5% | weaker 0.2%, +2.5%; stronger 0.5%, +10% |
| critical bug error rate | 5% | 2% (milder) |
| latency drift | 0.05 or 0.10 | 0.0, 0.18 |
| error-rate wobble (log-sd) | 0.5 | 0.0, 1.0 |
| healthy (and silent) error rate | 0.1% | 0.15% while monitoring assumes 0.1% |
| reverse case | - | assumed world ignores wobble (drift 0, wobble 0); true world = main |

No delayed-onset faults (decision D16). A world identical to its main is skipped.

**Post-hoc world (decision D37), not pre-registered.** Added on 14 Nov after the
real-data check showed a healthy Wikimedia canary running a steady 5.3% slower than
main for a week (results/iter3/real_false_alarms_notes.md): every release's latency
is 5.3% higher on the canary. It is chosen after seeing data, so it is flagged
``post_hoc`` in every output and kept out of summaries of the pre-registered worlds.

SARSOP's alphabet is tuned in the assumed world and re-tuned in the true world for
the reference (decision D35); "SARSOP [fixed 9 symbols]" is reported beside it.

Writes results/iter3/misspec_table.csv and results/iter3/misspec_checks.json.
Usage: uv run python scripts/run_iter3.py [--quick] [--workers N] [--timeout S]
       uv run python scripts/run_iter3.py --smoke   (tiny end-to-end check; writes to a temp dir)
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, WORLDS, realistic_params

from canary.experiment import default_workers, priced_like, run_misspecified, solve_and_run
from canary.models import canary as cm

ROOT = Path(__file__).resolve().parent.parent
RESULTS = CAL_RESULTS if ITER5_FAMILY else ROOT / "results" / "iter3"
# MAIN_DRIFTS: the two co-equal main scenarios (D34; D54 for the iter5 calibration), from run_iter2.
HEALTHY, REGRESSION, CRITICAL, SILENT = range(4)


def with_telemetry(p: cm.CanaryParams, error: dict | None = None, latency: dict | None = None) -> cm.CanaryParams:
    """``p`` with some health states' error rates and latency increases replaced."""
    err, lat = list(p.telemetry.error_rate), list(p.telemetry.latency_increase)
    for h, v in (error or {}).items():
        err[h] = v
    for h, v in (latency or {}).items():
        lat[h] = v
    return replace(p, telemetry=replace(p.telemetry, error_rate=tuple(err), latency_increase=tuple(lat)))


def main_params(main_drift: float, **changes) -> cm.CanaryParams:
    """The main scenario with latency drift ``main_drift``, with ``changes`` to run_iter2's knobs."""
    return realistic_params(**{**MAIN, "drift": main_drift, **changes})


@dataclass(frozen=True)
class TestWorld:
    name: str
    changed: str  # what differs from the main scenario
    assumed: cm.CanaryParams
    world: cm.CanaryParams
    assumed_name: str = "main"
    post_hoc: bool = False  # chosen after seeing data (D37), not pre-registered


CANARY_SLOWDOWN = 0.053  # Wikimedia week b: healthy canary vs main, mean log-latency difference 0.052


def slower_canary(p: cm.CanaryParams, slowdown: float = CANARY_SLOWDOWN) -> cm.CanaryParams:
    """Every release's canary latency ``slowdown`` higher, on top of its own effect (D37)."""
    lat = {h: (1 + x) * (1 + slowdown) - 1 for h, x in enumerate(p.telemetry.latency_increase)}
    return with_telemetry(p, latency=lat)


def _fmt_p(v: float) -> str:
    """0.05 -> "0.05", 0.3 -> "0.30" (the iteration 3 names), 0.0167 -> "0.0167"."""
    two = f"{v:.2f}"
    return two if abs(float(two) - v) < 1e-9 else f"{v:.4g}"


def test_worlds(drift: float) -> list[TestWorld]:
    """The pre-registered test worlds for the main scenario with latency drift ``drift``."""
    main = main_params(drift)
    clean = main_params(drift, drift=0.0, error_cv=0.0)
    worlds = [
        *(TestWorld(f"P(bad) {_fmt_p(v)}", "share of bad releases", main, main_params(drift, p_bad=v))
          for v in WORLDS["p_bad"]),
        TestWorld("silent share 0.0", "silent share of bad releases", main, main_params(drift, silent_share=0.0)),
        TestWorld("silent share 0.6", "silent share of bad releases", main, main_params(drift, silent_share=0.6)),
        TestWorld("weaker regression (0.2% errors, +2.5% latency)", "regression strength", main,
                  with_telemetry(main, error={REGRESSION: 0.002}, latency={REGRESSION: 0.025})),
        TestWorld("stronger regression (0.5% errors, +10% latency)", "regression strength", main,
                  with_telemetry(main, error={REGRESSION: 0.005}, latency={REGRESSION: 0.10})),
        TestWorld("milder critical bug (2% errors)", "critical bug error rate", main,
                  with_telemetry(main, error={CRITICAL: 0.02})),
        *(TestWorld(f"latency drift {v}", "latency drift", main, main_params(drift, drift=v))
          for v in WORLDS["drift"]),
        *(TestWorld(f"error wobble {v}", "error-rate wobble", main, main_params(drift, error_cv=v))
          for v in WORLDS["error_cv"]),
        # Silent faults emit healthy telemetry, so they move with the healthy baseline.
        TestWorld("healthy errors 0.15% (monitoring assumes 0.1%)", "healthy baseline", main,
                  with_telemetry(main, error={HEALTHY: 0.0015, SILENT: 0.0015})),
        TestWorld("reverse: assumed world ignores wobble", "assumed drift 0 and wobble 0", clean, main,
                  assumed_name="clean (drift 0, wobble 0)"),
        # Post-hoc (D37): added after seeing the Wikimedia data; not part of the pre-registered list.
        TestWorld("post-hoc: canary 5.3% slower for every release", "steady canary slowdown", main,
                  slower_canary(main), post_hoc=True),
    ]
    return [w for w in worlds if w.world != w.assumed]


# Key columns first; every other summary column follows.
COLUMNS = ["main_drift", "assumed", "world", "changed", "post_hoc", "policy", "prepared_in", "return", "return_se",
           "false_rollback_rate", "escape_rate_regression", "escape_rate_critical", "escape_rate_silent",
           "healthy_mean_steps", "mean_steps", "sarsop_minus_policy", "se_paired", "regret", "regret_se"]
OWN_WORLD = "(none: evaluated in its own world)"


class _InProcess:
    """Executor stand-in for --workers 1: runs each job at once, in this process."""

    def submit(self, fn, *args, **kwargs) -> Future:
        future = Future()
        future.set_result(fn(*args, **kwargs))
        return future

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def mean_steps(row: dict, prior) -> float:
    """Prior-weighted mean number of 5-minute windows per release."""
    return float(sum(p * row[f"{h}_mean_steps"] for h, p in zip(cm.HEALTH, prior) if p > 0))


def run(worlds: list[TestWorld], n_tune: int, n_eval: int, timeout: float, workers: int | None, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    # Every distinct model is solved and tuned once: the assumed worlds, and each true
    # world priced in its assumed world's unit (shared between mains where identical).
    assumed = {w.assumed: w.assumed_name for w in worlds}
    solve = dict.fromkeys([*assumed, *(priced_like(w.world, w.assumed) for w in worlds)])
    for p, name in assumed.items():
        solve[p] = {"main_drift": p.telemetry.latency_drift if name == "main" else np.nan,
                    "assumed": name, "world": OWN_WORLD, "changed": "", "post_hoc": False}
    for p in solve:
        if solve[p] is None:
            mine = [w for w in worlds if priced_like(w.world, w.assumed) == p]
            solve[p] = {"main_drift": np.nan, "assumed": "true world solved in itself",
                        "world": " / ".join(sorted({w.name for w in mine})), "changed": "",
                        "post_hoc": all(w.post_hoc for w in mine)}
    order = {(main_drift(w), w.name): i for i, w in enumerate(worlds)}  # the pre-registered order

    solutions, rows, checks_solved, checks_mis = {}, [], [], []
    waiting = list(worlds)
    t0 = time.perf_counter()
    workers = min(len(solve), workers or default_workers())
    pool = _InProcess() if workers <= 1 else ProcessPoolExecutor(max_workers=workers)
    with pool:
        pending = {}
        for p, label in solve.items():  # assumed worlds first: every misspecified run needs one
            future = pool.submit(solve_and_run, p, label=label, n_tune=n_tune, n_eval=n_eval,
                                 sarsop_timeout=timeout)
            pending[future] = ("solve", p)
        while pending:
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            for future in done:
                kind, key = pending.pop(future)
                if kind == "solve":
                    solution, own_rows, checks = future.result()
                    solutions[key] = solution
                    checks_solved.append(checks)
                    if key in assumed:
                        rows += [dict(r, mean_steps=mean_steps(r, key.prior)) for r in own_rows]
                    report_solved(checks, time.perf_counter() - t0)
                    ready = [w for w in waiting
                             if w.assumed in solutions and priced_like(w.world, w.assumed) in solutions]
                    for w in ready:
                        waiting.remove(w)
                        label = {"main_drift": main_drift(w), "assumed": w.assumed_name, "world": w.name,
                                 "changed": w.changed, "post_hoc": w.post_hoc}
                        future = pool.submit(run_misspecified, solutions[w.assumed], w.world, label, n_eval,
                                             reference=solutions[priced_like(w.world, w.assumed)])
                        pending[future] = ("misspecified", w)
                else:
                    mis_rows, checks = future.result()
                    rows += [dict(r, mean_steps=mean_steps(r, key.world.prior)) for r in mis_rows]
                    checks_mis.append(checks)
                    report_misspecified(checks, time.perf_counter() - t0)
                save(rows, checks_solved, checks_mis, worlds, order, out)
    print(f"\nwrote {out / 'misspec_table.csv'} and {out / 'misspec_checks.json'} "
          f"({time.perf_counter() - t0:.0f} s)")


def main_drift(w: TestWorld) -> float:
    """The main scenario a test world belongs to (the reverse case's true world is the main)."""
    main = w.world if w.assumed_name != "main" else w.assumed
    return main.telemetry.latency_drift


def save(rows, checks_solved, checks_mis, worlds, order, out: Path) -> None:
    def rank(d: dict) -> tuple:
        own = d["world"] == OWN_WORLD
        return (0 if own else 1, order.get((d["main_drift"], d["world"]), len(order)))

    table = pd.DataFrame(sorted(rows, key=rank))
    table = table[[c for c in COLUMNS if c in table] + [c for c in table if c not in COLUMNS]]
    table.to_csv(out / "misspec_table.csv", index=False, float_format="%.5f")
    def entry(w):
        return {"main_drift": main_drift(w), "assumed": w.assumed_name, "world": w.name, "changed": w.changed}

    registered = [entry(w) for w in worlds if not w.post_hoc]
    post_hoc = [entry(w) for w in worlds if w.post_hoc]
    (out / "misspec_checks.json").write_text(json.dumps(
        {"pre_registered_worlds": registered, "post_hoc_worlds": post_hoc, "solved": checks_solved,
         "misspecified": sorted(checks_mis, key=rank)}, indent=2, default=str))


def report_solved(checks: dict, elapsed: float) -> None:
    print(f"\n[{elapsed:6.0f} s] solved {checks['assumed']} / {checks['world']}: "
          f"SARSOP [{checks['sarsop_lower']:.4f}, {checks['sarsop_upper']:.4f}]"
          f"{'' if checks['sarsop_converged'] else ' (NOT converged)'}")
    for failure in checks["failed_checks"]:
        print(f"  CHECK FAILED: {failure}")


def report_misspecified(c: dict, elapsed: float) -> None:
    print(f"\n[{elapsed:6.0f} s] main drift {c['main_drift']}, {c['world']}:")
    print(f"  SARSOP - best baseline ({c['best_baseline']}) = "
          f"{c['sarsop_minus_best_baseline']:+.4f} +/- {1.96 * c['sarsop_minus_best_baseline_se']:.4f}")
    print(f"  regret from wrong assumptions: SARSOP {c['regret_sarsop']:+.4f} +/- {1.96 * c['regret_sarsop_se']:.4f}, "
          f"best tuned {c['regret_best_tuned']:+.4f} +/- {1.96 * c['regret_best_tuned_se']:.4f}")
    if "regret_fixed_sarsop" in c:
        print(f"  SARSOP alphabet assumed {c['assumed_sarsop_alphabet']}, re-tuned {c['matched_sarsop_alphabet']}; "
              f"fixed-9-symbol SARSOP regret {c['regret_fixed_sarsop']:+.4f} +/- {1.96 * c['regret_fixed_sarsop_se']:.4f}")
    for line in c["failed_checks"]:
        print(f"  CHECK FAILED: {line}")
    for line in c["warnings"]:
        print(f"  warning: {line}")


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--quick", action="store_true",
                      help="every world with fewer episodes; writes to results/quick/iter3")
    mode.add_argument("--smoke", action="store_true",
                      help="one world, a handful of episodes, short SARSOP limit; writes to a temp dir")
    parser.add_argument("--timeout", type=float, default=None, help="SARSOP time limit in seconds (default 300)")
    parser.add_argument("--out", default=None,
                        help="output folder (default results/iter3), e.g. results/iter4 for reruns (D43)")
    parser.add_argument("--workers", type=int, default=None,
                        help="jobs run in parallel (default: one per physical core)")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)  # progress shows up even when redirected to a log
    worlds = [w for d in MAIN_DRIFTS for w in test_worlds(d)]
    timeout = args.timeout or 300.0
    n_tune, n_eval, out = 200, 1500, Path(args.out) if args.out else RESULTS
    if args.quick:
        n_tune, n_eval, out = 100, 300, ROOT / "results" / "quick" / "iter3"
    if args.smoke:
        worlds = [w for w in worlds if w.name == "milder critical bug (2% errors)"][:1]
        n_tune, n_eval, timeout = 3, 10, args.timeout or 20.0
        out = Path(tempfile.mkdtemp(prefix="iter3_smoke_"))
    print(f"{len(worlds)} test worlds; n_tune {n_tune}, n_eval {n_eval}, SARSOP limit {timeout:.0f} s")
    run(worlds, n_tune, n_eval, timeout, args.workers, out)


if __name__ == "__main__":
    main()
