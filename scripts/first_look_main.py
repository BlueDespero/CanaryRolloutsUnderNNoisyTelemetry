"""D104 (post hoc): the main setting's numbers with every policy watching one 1% window first.

For Table ``tab:per1000`` and the ladder figure (fitted drift): SARSOP on the 9- and 16-symbol sets
with the first look (``first_look.FirstLook``), the belief threshold made to look and re-tuned that
way (the only rule that skips the 1% window), and the per-stage belief rule made to look (its
thresholds from ``stage_thresholds.csv``, not searched again). Other rules already look first;
their committed numbers stand.

    CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/first_look_main.py
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from run_iter2 import CAL_RESULTS, MAIN, realistic_params  # noqa: E402
from first_look import FirstLook, Looked  # noqa: E402

from canary import experiment as ex, simulate as sim  # noqa: E402
from canary.policies import StageBeliefBand  # noqa: E402

DRIFT, N_TUNE, N_EVAL = 0.0344, 200, 1500


def row(label, eps, prior):
    s = sim.summarise(eps, prior)
    return {"main_drift": DRIFT, "policy": label, "return": s["return"], "return_se": s["return_se"],
            "healthy_rolled_back": s["false_rollback_rate"], "mild_shipped": s["escape_rate_regression"],
            "minutes_to_ship": 5 * s["healthy_mean_steps"], "harm_min_per_100": s["harm_minutes_per_100"],
            "critical_stopped_at_1pct": np.mean([e.outcome == "rollback" and e.stage == 0
                                                 for e in eps if e.health == 2])}


def main() -> None:
    params = realistic_params(**dict(MAIN, drift=DRIFT))
    sol = ex.solve_scenario(params, n_tune=N_TUNE)
    prior = params.prior
    rows = [row("SARSOP, 9-symbol set, first look",
                sim.run(sol.model, params, FirstLook(sol.fixed.policy, name="f9"), N_EVAL, ex.SEED_EVAL), prior),
            row("SARSOP, 16-symbol set, first look",
                sim.run(sol.sarsop_model, sol.sarsop_params, FirstLook(sol.sarsop.policy, name="f16"), N_EVAL,
                        ex.SEED_EVAL), prior)]
    best_v, b7 = -np.inf, None
    for _, pol in ex.configurations(ex.GRID["B7 belief-threshold"]):
        v = sim.summarise(sim.run(sol.model, params, Looked(pol), N_TUNE, ex.SEED_TUNE), prior)["return"]
        if v > best_v:
            best_v, b7 = v, Looked(pol)
    rows.append(row(f"Belief threshold, first look ({b7.name})",
                    sim.run(sol.model, params, b7, N_EVAL, ex.SEED_EVAL), prior))
    st = pd.read_csv(CAL_RESULTS / "stage_thresholds.csv")
    band = st[np.isclose(st.main_drift, DRIFT) & (st.variant == "per-stage band")].iloc[0]
    lo, hi = ast.literal_eval(band.setting)
    pol = Looked(StageBeliefBand(progress_below=lo, rollback_above=hi, name="per-stage band"))
    rows.append(row("Per-stage belief rule, first look", sim.run(sol.model, params, pol, N_EVAL, ex.SEED_EVAL),
                    prior))
    t = pd.DataFrame(rows)
    out = CAL_RESULTS / "first_look_main.csv"
    t.to_csv(out, index=False)
    pd.set_option("display.width", 250)
    print(t.round(4).to_string())
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
