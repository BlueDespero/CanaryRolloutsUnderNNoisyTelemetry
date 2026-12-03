"""Decision D87 (post hoc): the speed-at-equal-safety headline (D81/D84) in wrong-model worlds.

Plan fixed in docs/decisions.md (D87) before any run. Three pre-registered test worlds from
``run_iter3.test_worlds`` at the fitted drift. Policies keep their assumed-world models and
settings: SARSOP at the harm weights of ``run_iter4.HARM_WEIGHTS`` (16 symbols) and every SPRT
and CUSUM setting reading raw numbers. The true world makes the telemetry, priced like the
assumed one (D36). The D81 matched-budget protocol (``frontier.fastest``, ``frontier.paired``).

Writes results/<cal>/frontier_worlds_{grid,budget}.csv. ``describe`` (D87 addendum, chosen after the run,
descriptive): for each SARSOP harm weight within the wrong-rollback cap, the fastest rule setting with at most
SARSOP's mild-bug rate (both on the tuning releases), paired on the evaluation releases ->
frontier_worlds_describe.csv.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/frontier_worlds.py [describe]
"""

from __future__ import annotations

import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

import frontier as F
import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS
from run_iter3 import test_worlds
from run_iter4 import HARM_WEIGHTS, main_params

from canary import experiment as ex
from canary import simulate as sim
from canary.policies import AlphaVectorPolicy

D0 = F.MAIN_DRIFTS[0]
WORLD_NAMES = ("latency drift 0.3626", "error wobble 0.9255", "silent share 0.6")


@cache
def world(name: str):
    w = next(t for t in test_worlds(D0) if t.name == name)
    return ex.priced_like(w.world, main_params(D0))


def episodes(name: str, who: str, key, n: int, seed: int):
    W = world(name)
    if who == "raw numbers":
        sol = F.headline(D0)
        return sim.run(sol.model, sol.params, F.rule(who, key[0], key[1], sol.params), n, seed, world=W)
    sol = F.weighted(D0, key)
    return sim.run(sol.sarsop_model, sol.sarsop_params, AlphaVectorPolicy(sol.sarsop.policy, name=who), n, seed,
                   world=W)


def job(args) -> dict:
    name, who, key, seed_name = args
    n, seed = (F.N_TUNE, ex.SEED_TUNE) if seed_name == "tune" else (F.N_EVAL, ex.SEED_EVAL)
    eps = episodes(name, who, key, n, seed)
    label = F.rule(who, key[0], key[1], None).name if who == "raw numbers" else f"harm weight {key:g}"
    return {"world": name, "who": who, "setting": label, "key": repr(key), "seed": seed_name,
            **F.point(eps, world(name).prior)}


def describe() -> None:
    grid = pd.read_csv(CAL_RESULTS / "frontier_worlds_grid.csv")
    rng = np.random.default_rng(F.SEED_BOOT)
    out = []
    for name in WORLD_NAMES:
        prior = world(name).prior
        tune = grid[(grid.world == name) & (grid.seed == "tune")]
        rules, sars = tune[tune.who == "raw numbers"], tune[tune.who == "SARSOP, tuned symbols"]
        ok = rules[(rules.fr <= F.FR_BUDGET + 1e-12) & (rules.truncated == 0)]
        base = {"world": name, "rules_min_fr_tune": rules.fr.min(), "sarsop_min_mild_tune": sars.mild.min()}
        for _, s in sars[(sars.fr <= F.FR_BUDGET + 1e-12) & (sars.truncated == 0)].iterrows():
            r = F.fastest(ok, s.mild)
            row = {**base, "sarsop_setting": s.setting, "budget_mild": s.mild,
                   "rule_setting": None if r is None else r.setting}
            if r is None:
                out.append({**row, "note": "no rule setting within SARSOP's mild-bug rate and the wrong-rollback cap"})
                print(f"{name:22s} {s.setting}: no rule within mild<={s.mild:.2%}", flush=True)
                continue
            re = episodes(name, "raw numbers", eval(r.key), F.N_EVAL, ex.SEED_EVAL)
            se = episodes(name, "SARSOP, tuned symbols", eval(s.key), F.N_EVAL, ex.SEED_EVAL)
            out.append({**row, **{f"rule_{k}": v for k, v in F.point(re, prior).items()},
                        **{f"sarsop_{k}": v for k, v in F.point(se, prior).items()}, **F.paired(se, re, prior, rng)})
            x = out[-1]
            print(f"{name:22s} {s.setting} (mild<={s.mild:.2%}): rule {x['rule_minutes']:.1f} min "
                  f"{x['rule_mild']:.2%} | SARSOP {x['sarsop_minutes']:.1f} min {x['sarsop_mild']:.2%} | rule slower by "
                  f"{x['minutes_diff']:+.1f} [{x['minutes_lo']:+.1f}, {x['minutes_hi']:+.1f}]; mild diff "
                  f"{x['mild_diff']:+.2%} [{x['mild_lo']:+.2%}, {x['mild_hi']:+.2%}]", flush=True)
        if not len(out) or out[-1]["world"] != name:
            out.append({**base, "note": "no SARSOP weight within the wrong-rollback cap"})
            print(f"{name:22s} no SARSOP weight within the wrong-rollback cap; rules' lowest wrong-rollback rate "
                  f"{rules.fr.min():.1%}", flush=True)
    pd.DataFrame(out).to_csv(CAL_RESULTS / "frontier_worlds_describe.csv", index=False, float_format="%.6g")
    print("wrote frontier_worlds_describe.csv", flush=True)


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    if sys.argv[1:] == ["describe"]:
        describe()
        return
    jobs = [(w, "raw numbers", (fam, s), seed) for w in WORLD_NAMES for fam in ("SPRT", "CUSUM")
            for s in F.settings(fam) for seed in ("tune", "eval")]
    jobs += [(w, "SARSOP, tuned symbols", wt, seed) for w in WORLD_NAMES for wt in HARM_WEIGHTS for seed in ("tune", "eval")]
    root = Path(__file__).resolve().parent.parent
    version = hashlib.sha256(Path(__file__).read_bytes() + (root / "scripts/frontier.py").read_bytes()
                             + (root / "src/canary/rawfilter.py").read_bytes()).hexdigest()[:12]
    part = root / ".cache" / "frontier" / f"{os.environ['CANARY_CALIBRATION']}_worlds_{version}.csv"
    part.parent.mkdir(parents=True, exist_ok=True)
    rows = pd.read_csv(part, dtype={"key": str}).to_dict("records") if part.exists() else []
    done = {(r["world"], r["who"], r["key"], r["seed"]) for r in rows}
    todo = [j for j in jobs if (j[0], j[1], repr(j[2]), j[3]) not in done]
    print(f"{len(jobs)} runs, {len(todo)} to do", flush=True)
    with ProcessPoolExecutor(3) as pool:
        for i, r in enumerate(pool.map(job, todo, chunksize=4)):
            rows.append(r)
            if i % 60 == 59 or i == len(todo) - 1:
                pd.DataFrame(rows).to_csv(part, index=False)
                print(f"  {len(rows)} / {len(jobs)}", flush=True)
    grid = pd.DataFrame(rows)
    grid.to_csv(CAL_RESULTS / "frontier_worlds_grid.csv", index=False, float_format="%.6g")
    rng = np.random.default_rng(F.SEED_BOOT)
    out = []
    for name in WORLD_NAMES:
        prior = world(name).prior
        tune = grid[(grid.world == name) & (grid.seed == "tune")]
        for b in F.BUDGETS:
            r, s = F.fastest(tune[tune.who == "raw numbers"], b), F.fastest(tune[tune.who == "SARSOP, tuned symbols"], b)
            row = {"world": name, "mild_budget": b, "rule_setting": None if r is None else r.setting,
                   "sarsop_setting": None if s is None else s.setting}
            if r is None or s is None:
                out.append({**row, "note": "no setting within the budget on the tuning releases"})
                print(f"{name:22s} mild<={b:.2%}: no setting within the budget", flush=True)
                continue
            re = episodes(name, "raw numbers", eval(r.key), F.N_EVAL, ex.SEED_EVAL)
            se = episodes(name, "SARSOP, tuned symbols", eval(s.key), F.N_EVAL, ex.SEED_EVAL)
            out.append({**row, **{f"rule_{k}": v for k, v in F.point(re, prior).items()},
                        **{f"sarsop_{k}": v for k, v in F.point(se, prior).items()}, **F.paired(se, re, prior, rng)})
            x = out[-1]
            print(f"{name:22s} mild<={b:.2%}: rule {x['rule_minutes']:.1f} min {x['rule_mild']:.2%} | SARSOP "
                  f"{x['sarsop_minutes']:.1f} min {x['sarsop_mild']:.2%} | rule slower by {x['minutes_diff']:+.1f} "
                  f"[{x['minutes_lo']:+.1f}, {x['minutes_hi']:+.1f}] min; wrong rollbacks rule {x['rule_fr']:.2%} "
                  f"SARSOP {x['sarsop_fr']:.2%}", flush=True)
    pd.DataFrame(out).to_csv(CAL_RESULTS / "frontier_worlds_budget.csv", index=False, float_format="%.6g")
    print("wrote frontier_worlds_{grid,budget}.csv", flush=True)


if __name__ == "__main__":
    main()
