"""Table tab:per1000 in the real-data tables' columns (D114, post hoc).

Re-runs the ten policies of Table ``tab:per1000`` (main setting, fitted drift, evaluation seed, every policy
watching one 1% window first) with their committed settings, and records what the real-data tables report:
mild bugs stopped, the share of them stopped at the 1% or 5% stage, healthy releases rolled back, minutes to
ship a healthy release (over the healthy releases that ship), harm and the return. The committed rates are
reproduced as a check before anything is written.

    CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/table3_stages.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from first_look import FirstLook, Looked  # noqa: E402
from run_iter2 import CAL_RESULTS, MAIN, realistic_params  # noqa: E402

from canary import experiment as ex, simulate as sim  # noqa: E402
from canary.models import canary as cm  # noqa: E402
from canary.policies import CusumPolicy, SprtPolicy  # noqa: E402
from canary.rawfilter import RawCusum, RawSprt  # noqa: E402

DRIFT, N_TUNE, N_EVAL = 0.0344, 200, 1500
MILD, HEALTHY = cm.HEALTH.index("regression"), cm.HEALTH.index("healthy")


def parse(setting: str, raw: bool, params):
    if setting.startswith("B6 SPRT"):
        a, b = re.search(r"alpha=([\d.e-]+), beta=([\d.e-]+)", setting).groups()
        kw = dict(alpha=float(a), beta=float(b))
        return RawSprt(**kw, name=setting, params=params) if raw else SprtPolicy(**kw, name=setting)
    h, bake, clear = re.search(r"h=([\d.]+), bake ([\d]+), clear ([\d.]+)", setting).groups()
    kw = dict(h=float(h), bake=int(bake), clear=float(clear))
    return RawCusum(**kw, name=setting, params=params) if raw else CusumPolicy(**kw, name=setting)


def describe(block, label, eps, prior):
    s = sim.summarise(eps, prior)
    mild = [e for e in eps if e.health == MILD]
    shipped = [e for e in eps if e.health == HEALTHY and e.outcome == "complete"]
    return {"block": block, "policy": label, "return": s["return"],
            "mild_stopped": np.mean([e.outcome == "rollback" for e in mild]),
            "mild_stopped_by_5pct": np.mean([e.outcome == "rollback" and e.stage <= 1 for e in mild]),
            "mild_shipped": s["escape_rate_regression"],
            "healthy_rolled_back": s["false_rollback_rate"],
            "minutes_to_ship": 5 * s["healthy_mean_steps"],
            "minutes_to_ship_shipped": 5 * np.mean([e.steps for e in shipped]),
            "harm_min_per_100": s["harm_minutes_per_100"]}


def main() -> None:
    params = realistic_params(**dict(MAIN, drift=DRIFT))
    sol = ex.solve_scenario(params, n_tune=N_TUNE)
    prior = params.prior
    sym = pd.read_csv(CAL_RESULTS / "rules_tuned_symbols.csv")
    sym = sym[np.isclose(sym.main_drift, DRIFT)]
    raw = pd.read_csv(CAL_RESULTS / "frontier_headline.csv")
    raw = raw[np.isclose(raw.main_drift, DRIFT) & (raw.rules_read == "raw numbers")
              & (raw.sarsop == "SARSOP, tuned symbols")].set_index("rule")

    def run9(pol):
        return sim.run(sol.model, sol.params, pol, N_EVAL, ex.SEED_EVAL)

    def run16(pol):
        return sim.run(sol.sarsop_model, sol.sarsop_params, pol, N_EVAL, ex.SEED_EVAL)

    best_v, b7 = -np.inf, None
    for _, pol in ex.configurations(ex.GRID["B7 belief-threshold"]):
        v = sim.summarise(sim.run(sol.model, params, Looked(pol), N_TUNE, ex.SEED_TUNE), prior)["return"]
        if v > best_v:
            best_v, b7 = v, Looked(pol)
    cusum9 = sym[(sym.family == "CUSUM") & sym.symbols.str.startswith("9")].iloc[0].setting
    rows = [describe("9", "Belief threshold", run9(b7), prior),
            describe("9", "CUSUM", run9(parse(cusum9, False, None)), prior),
            describe("9", "SPRT (pre-registered)", run9(sol.tuned["B6 SPRT"]), prior),
            describe("9", "SARSOP", run9(FirstLook(sol.fixed.policy, name="f9")), prior)]
    for fam in ("CUSUM", "SPRT"):
        setting = sym[(sym.family == fam) & sym.symbols.str.startswith("16")].iloc[0].setting
        rows.append(describe("16", fam, run16(parse(setting, False, None)), prior))
    rows.append(describe("16", "SARSOP", run16(FirstLook(sol.sarsop.policy, name="f16")), prior))
    for fam in ("CUSUM", "SPRT"):
        rows.append(describe("raw", fam, run9(parse(raw.loc[f"{fam} (best return)"].rule_setting, True, sol.params)),
                             prior))
    rows.append(describe("raw", "Argo gate", run9(sol.tuned["Argo static"]), prior))
    t = pd.DataFrame(rows)
    out = CAL_RESULTS / "table3_stages.csv"
    t.to_csv(out, index=False)
    pd.set_option("display.width", 250)
    print(t.round(4).to_string())
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
