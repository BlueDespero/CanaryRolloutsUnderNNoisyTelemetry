"""Decision D62 (post hoc): the main scenarios with P(bad) = 1% instead of 5%.

Sources found on 24 Nov give 0.4-0.9% bad updates per single change (Ubuntu, Fedora,
OSS reverts, PyPI) and far more per bundled release (reports/data-search-2026-11-24-summary.md).
This runs both main scenarios of the calibration with ``p_bad`` = 0.01 through the same
pipeline as the sweep (``experiment.solve_and_run``: SARSOP on a tuned alphabet, baselines
tuned on seed 1001, 1,500 evaluation releases per health on seed 2002), and reports SARSOP
minus the best tuned baseline in outage-minutes per 100 releases.

Writes results/<cal>/low_prior_table.csv and low_prior_checks.json; the stdout is the log.
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/low_prior.py
"""

from __future__ import annotations

import json
import os

import pandas as pd
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex

P_BAD = 0.01
OUTAGE_MIN_PER_100 = 0.049 * 60 * 100  # one score unit in outage-min per 100 releases (D9)


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r and CANARY_SOLUTION_CACHE")
    rows, checks_all = [], []
    for drift in MAIN_DRIFTS:
        knobs = dict(MAIN, drift=drift, p_bad=P_BAD)
        label = dict(knobs, varied="p_bad (post hoc, D62)")
        _, r, checks = ex.solve_and_run(realistic_params(**knobs), label=label, n_tune=200, n_eval=1500,
                                        figures=None, sarsop_timeout=300.0, tune_alphabet=True, oracle=False)
        rows += r
        checks_all.append(checks)
        m, se = checks["sarsop_minus_best_baseline"], checks["sarsop_minus_best_baseline_se"]
        print(f"drift {drift:g}, P(bad) {P_BAD:.0%}: SARSOP [{checks['sarsop_lower']:.5f}, {checks['sarsop_upper']:.5f}]; "
              f"best baseline {checks['best_baseline']}: SARSOP minus it {m * OUTAGE_MIN_PER_100:+.2f} "
              f"± {se * OUTAGE_MIN_PER_100:.2f} outage-min/100")
        for f in checks["failed_checks"] + checks.get("warnings", []):
            print(f"  note: {f}")
    pd.DataFrame(rows).to_csv(CAL_RESULTS / "low_prior_table.csv", index=False, float_format="%.5f")
    (CAL_RESULTS / "low_prior_checks.json").write_text(json.dumps(checks_all, indent=2, default=str))
    print(f"wrote {CAL_RESULTS / 'low_prior_table.csv'}")


if __name__ == "__main__":
    main()
