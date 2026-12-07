"""D103 (post hoc): SARSOP made to watch one window at the 1% stage before its first decision.

The first action is forced to hold; after it SARSOP follows its own policy from the updated
belief, which is its best continuation, so this is the best policy (within SARSOP's gap)
among those that watch the first stage once. Run without and with D102's exposure price.

    CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/first_look.py
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from run_iter2 import MAIN, realistic_params, CAL_RESULTS  # noqa: E402
from exposure_price import BAD_REQUESTS_PER_OUTAGE_MIN_100, DRIFT, N_EVAL, describe, priced_model  # noqa: E402

from canary import experiment as ex, simulate as sim  # noqa: E402
from canary.models import canary as cm  # noqa: E402
from canary.policies import AlphaVectorPolicy, Policy  # noqa: E402

PRICE = 0.1


@dataclass
class FirstLook(AlphaVectorPolicy):
    """SARSOP's policy, but the first decision (at 1%) is always to hold and watch one window."""

    def reset(self, model) -> None:
        super().reset(model)
        self.looked = False

    def act(self, stage: int) -> int:
        if stage == 0 and not self.looked:
            self.looked = True
            return cm.HOLD
        return super().act(stage)


class Looked(Policy):
    """Any policy made to watch one 1% window before its first decision (D104: the belief threshold skips it)."""

    def __init__(self, inner: Policy):
        self.inner, self.name = inner, f"{inner.name} [first look]"

    def reset(self, model) -> None:
        self.inner.reset(model)
        self.looked = False

    def act(self, stage: int) -> int:
        if stage == 0 and not self.looked:
            self.looked = True
            return cm.HOLD
        return self.inner.act(stage)

    def observe(self, action: int, observation: int) -> None:
        self.inner.observe(action, observation)

    def see_telemetry(self, telemetry) -> None:
        self.inner.see_telemetry(telemetry)


def main() -> None:
    params = realistic_params(**dict(MAIN, drift=DRIFT))
    sol = ex.solve_scenario(params, n_tune=200)
    unit = params.cost_unit * 100 * BAD_REQUESTS_PER_OUTAGE_MIN_100
    rows = []
    priced = priced_model(params, PRICE)
    res = ex.solve_sarsop(priced, 300.0)
    cases = [(0.0, sol.model, sol.fixed, sol.tuned["B6 SPRT"]),
             (PRICE, priced, res, sol.tuned["B6 SPRT"])]  # D102: the re-tuned SPRT keeps this setting
    for price, model, solved, sprt in cases:
        b = sim.run(model, params, sprt, N_EVAL, ex.SEED_EVAL)
        rows.append(describe(sprt.name, b, params, price))
        for name, pol in (("SARSOP (9-symbol set)", AlphaVectorPolicy(solved.policy, name="s")),
                          ("SARSOP, first look at 1%", FirstLook(solved.policy, name="f"))):
            a = sim.run(model, params, pol, N_EVAL, ex.SEED_EVAL)
            lead, se = sim.paired_difference(a, b, params.prior)
            rows.append({**describe(name, a, params, price), "sarsop_relative_gap": solved.relative_gap,
                         "lead_over_sprt_bad_requests": lead * unit,
                         "lead_ci_lo": (lead - 1.96 * se) * unit, "lead_ci_hi": (lead + 1.96 * se) * unit})
    t = pd.DataFrame(rows)
    out = CAL_RESULTS / "first_look.csv"
    t.to_csv(out, index=False)
    pd.set_option("display.width", 250)
    print(t.round(2).T.to_string())
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
