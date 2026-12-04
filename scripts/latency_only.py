"""Decision D71: latency-only correction to T6 (Mozilla Perfherder) and E2 (Kayenta benchmark).

A deviation, found after seeing the results and written down first in
docs/plans/latency-only-correction.md. Neither data set has error counts, and feeding the
healthy error count made "errors look fine" count as evidence against a mild bug.

Here the policies that weigh evidence through the model's symbol table read latency only:
- SARSOP is re-solved on the latency-only version of each headline model (900 s, cached
  in .cache/latency_only/).
- B7, the SPRT (tuned and default) and the tuned CUSUM keep their settings, with the
  latency-only default-alphabet model.
- Every other policy reads raw latency or counts flags. Its original rows are reused.

Writes results/<cal>/latency_only_{t6,e2}_runs.csv, _summary.csv, _decisions.csv.
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/latency_only.py
"""

from __future__ import annotations

import hashlib
import json
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import kayenta_benchmark as e2
import pandas as pd
import perfherder_test as t6
from fair_tests import STAGE, main_solution
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS

from canary import experiment as ex
from canary import replay
from canary.models import canary as cm
from canary.models.latency_only import latency_map, latency_only
from canary.policies import AlphaVectorPolicy, BeliefThreshold, CusumPolicy, SprtPolicy

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "latency_only"


class LatencyReplayer(replay.Replayer):
    """Replays with the error channel summed out of the model and of each window's symbol.

    Symbol names depend only on the alphabet (not on a window's request count or baseline),
    so the full-to-latency map is computed once.
    """

    def __init__(self, params, stage):
        super().__init__(params, stage)
        self.index = latency_map(tuple(cm.canary_pomdp(params).observations))[1]

    def build_model(self, params):
        return latency_only(cm.canary_pomdp(params))[0]

    def symbol(self, params, errors, latency_shift):
        return int(self.index[super().symbol(params, errors, latency_shift)])


def sarsop_latency(drift: float) -> dict:
    sol = main_solution(drift)
    model, _ = latency_only(sol.sarsop_model)
    key = hashlib.sha256(repr((sol.sarsop_params, "latency-only-v1")).encode()).hexdigest()[:24]
    path = CACHE / f"{key}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    res = ex.solve_sarsop(model, timeout=900.0)
    out = {"policy": res.policy, "lower": res.lower, "upper": res.upper, "converged": res.converged,
           "relative_gap": res.relative_gap}
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


AFFECTED = (BeliefThreshold, SprtPolicy)  # CusumPolicy is a SprtPolicy


def corrected_policies(drift: float):
    sol = main_solution(drift)
    base = LatencyReplayer(sol.params, STAGE)
    out = [("SARSOP", "SARSOP", AlphaVectorPolicy(sarsop_latency(drift)["policy"], name="SARSOP"),
            LatencyReplayer(sol.sarsop_params, STAGE))]
    out += [(p.name, "tuned", p, base) for p in sol.tuned.values() if isinstance(p, AFFECTED)]
    c = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{drift:g}"]
    out.append((c["name"], "tuned", CusumPolicy(h=c["h"], bake=c["bake"], clear=c["clear"], name=c["name"]), base))
    out += [(p.name, "default", p, base) for p in ex.defaults() if isinstance(p, AFFECTED)]
    return sol, out


def merge(original: pd.DataFrame, corrected: pd.DataFrame) -> pd.DataFrame:
    """The corrected rows, plus the original rows of every policy the correction does not touch."""
    keep = original[~original.policy.isin(set(corrected.policy))]
    return pd.concat([corrected, keep], ignore_index=True)


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    with ProcessPoolExecutor(2) as pool:
        for drift, r in zip(MAIN_DRIFTS, pool.map(sarsop_latency, MAIN_DRIFTS)):
            print(f"latency-only SARSOP, drift {drift:g}: [{r['lower']:.5f}, {r['upper']:.5f}], converged "
                  f"{r['converged']}, relative gap {r['relative_gap']:.2e}")
    print("\n=== T6 Mozilla Perfherder, latency-only (deviation D71) ===")
    runs, _ = t6.replay_all(corrected_policies)
    runs = merge(pd.read_csv(CAL_RESULTS / "perfherder_runs.csv"), runs)
    runs.to_csv(CAL_RESULTS / "latency_only_t6_runs.csv", index=False, float_format="%.6g")
    t6.summarise(runs, "latency_only_t6")
    if not (CAL_RESULTS / "kayenta_benchmark_runs.csv").exists():
        print(f"E2 skipped: no kayenta_benchmark_runs.csv in {CAL_RESULTS.name}")
        return
    print("\n=== E2 Kayenta benchmark (synthetic), latency-only (deviation D71) ===")
    used = e2.used_scenarios()
    runs = merge(pd.read_csv(CAL_RESULTS / "kayenta_benchmark_runs.csv"), e2.replay_all(used, corrected_policies))
    runs.to_csv(CAL_RESULTS / "latency_only_e2_runs.csv", index=False, float_format="%.6g")
    e2.summarise(runs, used, "latency_only_e2")


if __name__ == "__main__":
    main()
