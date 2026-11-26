"""Decision D76 (post hoc, docs/plans/d76-analyses.md): the new SARSOP solves.

- **Fine alphabet (item 1b):** 12 levels per channel (``FINE_ALPHAS``), static and onset
  (q 0.002), at both drifts, in the latency-only, errors-only and full views.
- **Offset+onset, latency-only view (item 2):** D75 #3's 56-state model, both drifts.
- **Price sweep (item 3b):** static SARSOP, latency-only view, false-rollback cost at 10
  values log-spaced from 0.003 to 1, fitted drift. Each cost's main scenario is solved as
  D74 part C did (alphabet tuned per scenario, no baseline tuning).

Every new solve stops at an absolute gap of 0.002 (about 1% of the value) with a 3,600 s
backstop (item 6: gap-based stopping repeats on any machine; a timeout does not).
Results are cached in .cache/d76/ and listed in results/<cal>/d76_solves.csv.

Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/d76_solve.py
"""

from __future__ import annotations

import hashlib
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from fair_tests import main_solution
from offset_model import OFFSET_PRIOR, OFFSETS
from run_iter2 import CAL_RESULTS, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary.models import canary as cm
from canary.models import onset as on
from canary.models.latency_only import error_only, latency_only
from canary.solvers import sarsop

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "d76"
Q = 0.002
FINE_ALPHAS = (0.8, 0.6, 0.4, 0.2, 0.1, 0.05, 0.0228, 0.01, 0.003, 0.001)
GAP, BACKSTOP = 0.002, 3600.0
COSTS = tuple(float(f"{c:.3g}") for c in np.geomspace(0.003, 1.0, 10))
VIEWS = {"latency": lambda m: latency_only(m)[0], "error": lambda m: error_only(m)[0], "full": lambda m: m}


def fine_params(drift: float) -> cm.CanaryParams:
    sp = main_solution(drift).sarsop_params
    return replace(sp, telemetry=replace(sp.telemetry, flag_alphas=FINE_ALPHAS))


def cost_params(cost: float) -> cm.CanaryParams:
    """The fitted-drift main scenario at false-rollback ``cost``, with its own tuned alphabet (as D74 part C)."""
    params = replace(realistic_params(**dict(MAIN, drift=MAIN_DRIFTS[0])), false_rollback=cost)
    return ex.solve_scenario(params, n_tune=200, tune_baselines=False).sarsop_params


def build(kind: str, drift: float, view: str, cost: float | None = None):
    """(params the replayer uses, model to solve) for one solve."""
    if kind == "fine static":
        p = fine_params(drift)
        return p, VIEWS[view](cm.canary_pomdp(p))
    if kind == "fine onset":
        p = fine_params(drift)
        return p, VIEWS[view](on.onset_pomdp(p, Q))
    if kind == "offset+onset":
        p = main_solution(drift).sarsop_params
        return p, VIEWS[view](on.onset_offset_pomdp(p, Q, OFFSETS, OFFSET_PRIOR))
    if kind == "price static":
        p = cost_params(cost)
        return p, VIEWS[view](cm.canary_pomdp(p))
    raise ValueError(kind)


def key(kind: str, drift: float, view: str, cost: float | None = None) -> str:
    p, _ = build(kind, drift, view, cost)
    return hashlib.sha256(repr((kind, p, view, Q, OFFSETS, OFFSET_PRIOR, GAP, "d76-v1")).encode()).hexdigest()[:24]


def cached(kind: str, drift: float, view: str, cost: float | None = None) -> bool:
    return (CACHE / f"{key(kind, drift, view, cost)}.pkl").exists()


def solved(kind: str, drift: float, view: str, cost: float | None = None) -> dict:
    path = CACHE / f"{key(kind, drift, view, cost)}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    _, model = build(kind, drift, view, cost)
    res = sarsop.solve(model, precision=GAP, timeout=BACKSTOP)
    out = {"policy": res.policy, "lower": res.lower, "upper": res.upper, "converged": res.converged,
           "relative_gap": res.relative_gap, "seconds": res.seconds}
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


def jobs() -> list[tuple]:
    out = [(k, d, v, None) for k in ("fine static", "fine onset") for d in MAIN_DRIFTS for v in VIEWS]
    out += [("offset+onset", d, "latency", None) for d in MAIN_DRIFTS]
    out += [("price static", MAIN_DRIFTS[0], "latency", c) for c in COSTS]
    return out


def _job(job):
    r = solved(*job)
    return job, r


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    rows = []
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for f in as_completed([pool.submit(_job, j) for j in jobs()]):
            (kind, drift, view, cost), r = f.result()
            rows.append({"kind": kind, "main_drift": drift, "view": view, "cost": cost, "lower": r["lower"],
                         "upper": r["upper"], "relative_gap": r["relative_gap"], "converged": r["converged"],
                         "seconds": r.get("seconds"), "alpha_vectors": len(r["policy"].alphas)})
            print(f"{kind:<13} drift {drift:g} {view:<7} cost {cost}: [{r['lower']:.5f}, {r['upper']:.5f}], "
                  f"converged {r['converged']}, gap {r['relative_gap']:.2e}, {len(r['policy'].alphas)} alphas",
                  flush=True)
    pd.DataFrame(rows).sort_values(["kind", "main_drift", "view", "cost"]).to_csv(
        CAL_RESULTS / "d76_solves.csv", index=False, float_format="%.6g")


if __name__ == "__main__":
    main()
