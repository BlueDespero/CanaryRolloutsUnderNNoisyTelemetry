"""Decision D72, T6b (post hoc; docs/plans/t6b-perfherder-more-frameworks.md).

T6's replay on four more Perfherder suites (build_metrics, awsy, devtools, mozperftest),
with the D71 latency-only evidence from the start:
- SARSOP is the latency-only re-solve.
- B7, SPRT and CUSUM read latency-only evidence with their settings unchanged.
- Every other policy reads raw latency, as in T6.

Data: `PERFHERDER_SET=t6b uv run python scripts/perfherder_fetch.py`.
Writes results/<cal>/perfherder_t6b_runs.csv, _summary.csv, _decisions.csv and a
per-framework table, perfherder_t6b_by_framework.csv.
Usage: PERFHERDER_SET=t6b CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions \
       uv run python scripts/perfherder_t6b.py
"""

from __future__ import annotations

import os
import sys

import perfherder_test as t6
from kayenta_benchmark import policies
from latency_only import corrected_policies
from run_iter2 import CAL_RESULTS


def all_policies(drift: float):
    """The corrected (latency-only) model-based policies, plus every other policy as in T6."""
    sol, corrected = corrected_policies(drift)
    names = {name for name, *_ in corrected}
    _, original = policies(drift)
    return sol, corrected + [p for p in original if p[0] not in names]


def main() -> None:
    if os.environ.get("PERFHERDER_SET") != "t6b" or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set PERFHERDER_SET=t6b, CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    runs, dropped = t6.replay_all(all_policies)
    runs.to_csv(CAL_RESULTS / "perfherder_t6b_runs.csv", index=False, float_format="%.6g")
    print(f"summaries used: {runs.drop_duplicates('summary_id').groupby(['framework', 'label']).size().to_dict()}; "
          f"dropped: {dropped}")
    t6.summarise(runs, "perfherder_t6b")
    by_fw = (runs[runs.kind.isin(["SARSOP", "tuned"])]
             .groupby(["main_drift", "framework", "policy", "label"]).flagged_after.mean().unstack("label"))
    by_fw.to_csv(CAL_RESULTS / "perfherder_t6b_by_framework.csv", float_format="%.4g")
    print(by_fw.xs("SARSOP", level="policy").round(3).to_string())


if __name__ == "__main__":
    main()
