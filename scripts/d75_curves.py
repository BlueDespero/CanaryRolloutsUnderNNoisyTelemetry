"""Decision D75 items #2, #5 (as a rule family) and #7 (post hoc, docs/plans/d75-analyses.md).

#2: SARSOP's operating curve on the Mozilla data (T6 corrected and T6b, latency-only, fitted
drift). The knob is the planning prior P(bad) in {0.01, 0.02, 0.05, 0.1, 0.2, 0.4}. It is
split across the bad healths in the headline proportions. The headline tuned alphabet and
false-rollback cost 0.03 are kept, and the alphabet is not re-tuned. The SARSOP families
are static and onset (q 0.002). Each also keeps D74 part C's four cost settings.

#5: GLR-CUSUM (`glr.py`) joins SPRT and CUSUM as a third rule family. Its threshold grid
has 40 log-spaced values from 1 to 1,000.

#7: cross-fitted matched budgets. The best setting per family and budget is chosen on one
half and scored on the other (halves stratified by test and class, seed 75), then the
halves are swapped. The bootstrap redoes the selection inside every resample.

Subcommands:
- ``solve``: the 10 new SARSOP solves, 900 s each, cached in .cache/onset_real/.
- ``replay``: SARSOP prior settings and GLR on the Mozilla segments.
- ``analyse``: the budgets (#2) and cross-fitting (#7).

The SPRT, CUSUM and D74 SARSOP-cost rows are reused from
results/<cal>/curves_mozilla_runs.csv.

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/d75_curves.py
       solve|replay|analyse
"""

from __future__ import annotations

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace

import numpy as np
import pandas as pd
from fair_tests import STAGE, main_solution
from latency_only import LatencyReplayer
from onset_real import D0, Q_MAIN, VIEWS, OnsetViewReplayer, _solve, mozilla_segments, onset_view, static_latency
from run_iter2 import CAL_RESULTS, MAIN

from canary.models import canary as cm
from canary.models import onset as on
from canary.policies import AlphaVectorPolicy

PRIORS = (0.01, 0.02, 0.05, 0.1, 0.2, 0.4)
HEADLINE_PRIOR = 0.05
SEED_D75 = 75


def prior_params(p_bad: float) -> cm.CanaryParams:
    """The headline SARSOP params (tuned alphabet, cost 0.03) with planning prior ``p_bad``."""
    sp = main_solution(D0).sarsop_params
    return replace(sp, prior=cm.split_prior(p_bad, MAIN["silent_share"]))


def solved(family: str, p_bad: float) -> dict:
    """SARSOP solution for ``family`` ('static' or 'onset') at planning prior ``p_bad``."""
    if p_bad == HEADLINE_PRIOR:
        return static_latency(D0, 0.03) if family == "static" else onset_view(D0, Q_MAIN, "latency")
    sp = prior_params(p_bad)
    if family == "static":
        return _solve(VIEWS["latency"](cm.canary_pomdp(sp))[0], repr((sp, "latency-only-prior-v1")))
    return _solve(VIEWS["latency"](on.onset_pomdp(sp, Q_MAIN))[0], repr((sp, Q_MAIN, "latency", "onset-prior-v1")))


def _solve_job(job):
    family, p = job
    r = solved(family, p)
    return job, f"[{r['lower']:.5f}, {r['upper']:.5f}], converged {r['converged']}, gap {r['relative_gap']:.2e}"


def cmd_solve() -> None:
    jobs = [(f, p) for f in ("static", "onset") for p in PRIORS if p != HEADLINE_PRIOR]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for f in as_completed([pool.submit(_solve_job, j) for j in jobs]):
            job, msg = f.result()
            print(f"{job}: {msg}", flush=True)


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    commands = {"solve": cmd_solve}
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
