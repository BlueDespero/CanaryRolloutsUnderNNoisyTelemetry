"""D105 (post hoc): the D81 matched-budget frontier with SARSOP watching one 1% window first (D104).

The rules' points are unchanged (they already watch 1% first): their tuning-seed rows come from the
committed ``frontier_grid.csv``. Only SARSOP's points are recomputed, with ``first_look.FirstLook``
around each cached harm-weight solve, on the tuning seed (selection) and the evaluation seed (scoring).
Selection, budgets, the wrong-rollback cap and the paired bootstrap are those of ``frontier.py``.

Writes results/<cal>/frontier_first_look_{grid,budget}.csv.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions \
    uv run python scripts/frontier_first_look.py
"""
from __future__ import annotations

import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import frontier as fr  # noqa: E402
from first_look import FirstLook  # noqa: E402
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS  # noqa: E402
from run_iter4 import HARM_WEIGHTS, main_params  # noqa: E402

from canary import experiment as ex, simulate as sim  # noqa: E402


def sarsop_eps(drift: float, who: str, weight: float, n: int, seed: int) -> list[sim.Episode]:
    sol, base = fr.weighted(drift, weight), main_params(drift)
    if who == "SARSOP, tuned symbols":
        return sim.run(sol.sarsop_model, sol.sarsop_params, FirstLook(sol.sarsop.policy, name=who), n, seed,
                       world=base)
    return sim.run(sol.model, sol.params, FirstLook(sol.fixed.policy, name=who), n, seed, world=base)


def job(args) -> dict:
    drift, who, w, seed_name = args
    n, seed = (fr.N_TUNE, ex.SEED_TUNE) if seed_name == "tune" else (fr.N_EVAL, ex.SEED_EVAL)
    return {"main_drift": drift, "who": who, "family": "SARSOP", "setting": f"harm weight {w:g}", "key": repr(w),
            "seed": seed_name, **fr.point(sarsop_eps(drift, who, w, n, seed), main_params(drift).prior)}


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    jobs = [(d, who, w, s) for d in MAIN_DRIFTS for who in fr.SARSOPS for w in HARM_WEIGHTS for s in ("tune", "eval")]
    with ProcessPoolExecutor(4) as pool:
        sar = pd.DataFrame(list(pool.map(job, jobs)))
    sar.to_csv(CAL_RESULTS / "frontier_first_look_grid.csv", index=False, float_format="%.6g")
    rules = pd.read_csv(CAL_RESULTS / "frontier_grid.csv", dtype={"key": str})
    rules = rules[rules.who.isin(fr.INPUTS)]
    grid = pd.concat([rules, sar], ignore_index=True)
    rng = np.random.default_rng(fr.SEED_BOOT)
    pairs = (("9 symbols", "SARSOP, 9 symbols"), ("16 symbols", "SARSOP, tuned symbols"),
             ("raw numbers", "SARSOP, tuned symbols"))
    out = []
    for d in MAIN_DRIFTS:
        prior = main_params(d).prior
        tune = grid[np.isclose(grid.main_drift, d) & (grid.seed == "tune")]
        for (inp, s_who), b in itertools.product(pairs, fr.BUDGETS):
            r, s = fr.fastest(tune[tune.who == inp], b), fr.fastest(tune[tune.who == s_who], b)
            row = {"main_drift": d, "rules_read": inp, "sarsop": f"{s_who}, first look", "mild_budget": b,
                   "rule_setting": None if r is None else r.setting, "sarsop_setting": None if s is None else s.setting}
            if r is None or s is None:
                out.append({**row, "note": "no setting within the budget on the tuning seed"})
                print(f"drift {d:g} {inp:<11} mild<={b:.2%}: none within budget "
                      f"(rule {'ok' if r is not None else 'none'}, SARSOP {'ok' if s is not None else 'none'})")
                continue
            re = fr.episodes(d, inp, eval(r.key), fr.N_EVAL, ex.SEED_EVAL)
            se = sarsop_eps(d, s_who, eval(s.key), fr.N_EVAL, ex.SEED_EVAL)
            out.append({**row, **{f"rule_{k}": v for k, v in fr.point(re, prior).items()},
                        **{f"sarsop_{k}": v for k, v in fr.point(se, prior).items()},
                        **fr.paired(se, re, prior, rng)})  # rule minus SARSOP
            x = out[-1]
            print(f"drift {d:g} {inp:<11} mild<={b:.2%}: rule {x['rule_minutes']:.1f} min {x['rule_mild']:.2%} | "
                  f"SARSOP {x['sarsop_minutes']:.1f} min {x['sarsop_mild']:.2%} | rule slower by "
                  f"{x['minutes_diff']:+.1f} [{x['minutes_lo']:+.1f}, {x['minutes_hi']:+.1f}] min")
    pd.DataFrame(out).to_csv(CAL_RESULTS / "frontier_first_look_budget.csv", index=False, float_format="%.6g")
    print("wrote frontier_first_look_{grid,budget}.csv")


if __name__ == "__main__":
    main()
