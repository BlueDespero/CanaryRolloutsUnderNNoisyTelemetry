"""D102 (post hoc): a price on users newly exposed to a visible bug, on the 9-symbol set.

Each time a release with a mild or critical bug moves to a larger stage, the reward loses
``price`` x the share of users newly exposed (reaching 100% included). SARSOP is re-solved and
the SPRT re-tuned for each price; both are scored on the evaluation seed. The price is added to
the model's reward table only (``CanaryParams`` is unchanged, so cached solutions stay valid).

    CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/exposure_price.py
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from run_iter2 import MAIN, realistic_params, CAL_RESULTS  # noqa: E402

from canary import experiment as ex, simulate as sim  # noqa: E402
from canary.models import canary as cm  # noqa: E402
from canary.policies import AlphaVectorPolicy  # noqa: E402

DRIFT = 0.0344
PRICES = (0.0, 0.03, 0.1, 0.3)
N_TUNE, N_EVAL = 200, 1500
STAGES = ("1%", "5%", "10%", "25%", "50%")
VISIBLE = (cm.HEALTH.index("regression"), cm.HEALTH.index("critical"))
BAD_REQUESTS_PER_OUTAGE_MIN_100 = 60  # 1 outage-minute per 100 releases = 60 bad requests per release


def priced_model(params: cm.CanaryParams, price: float):
    model = cm.canary_pomdp(params)
    if price == 0:
        return model
    R = model.R.copy()
    shares = (*params.stages, 1.0)
    for h in VISIBLE:
        for c in range(len(params.stages)):
            R[cm.state_index(params, h, c), cm.PROGRESS] -= price * (shares[c + 1] - shares[c])
    return replace(model, R=R)


def describe(name, eps, params, price):
    s = sim.summarise(eps, params.prior)
    reg, crit = VISIBLE
    mild = [e for e in eps if e.health == reg]
    crit_eps = [e for e in eps if e.health == crit]
    row = {"price": price, "policy": name,
           "minutes_to_ship_healthy": 5 * s["healthy_mean_steps"],
           "healthy_rolled_back_pct": 100 * s["healthy_rollback_rate"],
           "mild_shipped_pct": 100 * s["escape_rate_regression"],
           "mild_reach_50_pct": 100 * np.mean([e.stage == 4 or e.outcome == "complete" for e in mild]),
           "harm_bad_requests": s["harm_minutes_per_100"] * BAD_REQUESTS_PER_OUTAGE_MIN_100,
           "return": s["return"], "return_se": s["return_se"]}
    for i, st in enumerate(STAGES):
        row[f"mild_stopped_at_{st}"] = 100 * np.mean([e.outcome == "rollback" and e.stage == i for e in mild])
    row["critical_stopped_at_1%"] = 100 * np.mean([e.outcome == "rollback" and e.stage == 0 for e in crit_eps])
    return row


def one(price: float) -> list[dict]:
    params = realistic_params(**dict(MAIN, drift=DRIFT))
    if price == 0:
        sol = ex.solve_scenario(params, n_tune=N_TUNE)
        model, sarsop_policy, sprt = sol.model, sol.fixed.policy, sol.tuned["B6 SPRT"]
        gap = sol.fixed.relative_gap
    else:
        model = priced_model(params, price)
        res = ex.solve_sarsop(model, 300.0)
        sarsop_policy, gap = res.policy, res.relative_gap
        best, sprt = -np.inf, None
        for _, pol in ex.configurations(ex.GRID["B6 SPRT"]):
            v = sim.summarise(sim.run(model, params, pol, N_TUNE, ex.SEED_TUNE), params.prior)["return"]
            if v > best:
                best, sprt = v, pol
    a = sim.run(model, params, AlphaVectorPolicy(sarsop_policy, name="SARSOP"), N_EVAL, ex.SEED_EVAL)
    b = sim.run(model, params, sprt, N_EVAL, ex.SEED_EVAL)
    lead, se = sim.paired_difference(a, b, params.prior)
    rows = [describe("SARSOP (9-symbol set)", a, params, price), describe(sprt.name, b, params, price)]
    unit = params.cost_unit * 100 * BAD_REQUESTS_PER_OUTAGE_MIN_100  # reward unit -> bad requests per release
    rows[0].update({"sarsop_relative_gap": gap, "lead_over_sprt_bad_requests": lead * unit,
                    "lead_ci_lo": (lead - 1.96 * se) * unit, "lead_ci_hi": (lead + 1.96 * se) * unit})
    return rows


def main() -> None:
    with ProcessPoolExecutor(max_workers=len(PRICES)) as pool:
        rows = [r for rs in pool.map(one, PRICES) for r in rs]
    t = pd.DataFrame(rows)
    out = CAL_RESULTS / "exposure_price.csv"
    t.to_csv(out, index=False)
    pd.set_option("display.width", 250)
    print(t.round(2).T.to_string())
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
