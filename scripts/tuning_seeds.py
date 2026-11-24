"""Decision D57: does SARSOP's win depend on one lucky tuning draw?

Everything tuned in the main scenarios is tuned on the tuning seed (``experiment.SEED_TUNE``):
SARSOP's observation alphabet (D35) and every rule family's settings. Here both are
repeated on three more tuning seeds, and each result is scored on the same evaluation
seed (``SEED_EVAL``, 1,500 releases per health, common random numbers). Seed 1001 is the
original tuning seed: it should reproduce ``results/iter5/sweep_table.csv`` up to SARSOP
re-solves (SARSOP's wall-clock limit makes re-solves vary slightly).

Writes results/iter5/tuning_seeds.csv (per main x tuning seed x policy) and prints the
margin of SARSOP over the best tuned rule for every seed.
Usage: CANARY_CALIBRATION=iter5 uv run python scripts/tuning_seeds.py [--workers N]
"""

from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary import simulate as sim
from canary.models import canary as cm
from canary.policies import AlphaVectorPolicy

ROOT = Path(__file__).resolve().parent.parent
OUT = CAL_RESULTS  # results/iter5 or results/iter5r (D58)
SEEDS = (ex.SEED_TUNE, 3101, 4201, 5301)
N_TUNE, N_EVAL = 200, 1500
UNIT = 0.049 * 60 * 100  # score unit -> outage-equivalent minutes per 100 releases (D9)


def one(drift: float, seed: int) -> list[dict]:
    params = realistic_params(**dict(MAIN, drift=drift))
    model = cm.canary_pomdp(params)
    best, chosen = -np.inf, None
    for cand in ex.alphabet_candidates(params):
        p = ex.with_alphabet(params, cand["flag_alphas"])
        m = cm.canary_pomdp(p)
        r = ex.solve_sarsop(m, 300.0)
        ret = sim.summarise(sim.run(m, p, AlphaVectorPolicy(r.policy, name="SARSOP"), N_TUNE, seed),
                            params.prior)["return"]
        if ret > best:
            best, chosen = ret, (cand["flag_alphas"], p, m, r)
    alphas, p, m, r = chosen
    tuned, _ = ex.tune(model, params, N_TUNE, seed=seed)
    runs = {"SARSOP": sim.run(m, p, AlphaVectorPolicy(r.policy, name="SARSOP"), N_EVAL, ex.SEED_EVAL)}
    runs.update({pol.name: sim.run(model, params, pol, N_EVAL, ex.SEED_EVAL) for pol in tuned.values()})
    rows = ex.summary_rows(runs, params.prior, {"main_drift": drift, "tuning_seed": seed})
    for row in rows:
        row["family"] = "SARSOP" if row["policy"] == "SARSOP" else ex.family(row["policy"])
        row["sarsop_alphabet"] = str(alphas)
        row["sarsop_converged"] = r.converged
    print(f"drift {drift:g}, seed {seed} done", flush=True)
    return rows


def main() -> None:
    if not ITER5_FAMILY:
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r")
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)
    tasks = [(d, s) for d in MAIN_DRIFTS for s in SEEDS]
    with ProcessPoolExecutor(args.workers) as pool:
        parts = list(pool.map(one, *zip(*tasks)))
    table = pd.DataFrame([r for part in parts for r in part])
    table.to_csv(OUT / "tuning_seeds.csv", index=False, float_format="%.6g")
    print()
    for (drift, seed), g in table.groupby(["main_drift", "tuning_seed"]):
        rules = g[g.policy != "SARSOP"]
        b = rules.loc[rules["return"].idxmax()]
        s = g[g.policy == "SARSOP"].iloc[0]
        print(f"drift {drift:g}, tuning seed {seed}: SARSOP {s['return']:.5f} (alphabet {s.sarsop_alphabet}); "
              f"best rule {b.policy}: SARSOP minus it {b.sarsop_minus_policy * UNIT:+.2f} "
              f"+/- {1.96 * b.se_paired * UNIT:.2f} outage-min/100")


if __name__ == "__main__":
    main()
