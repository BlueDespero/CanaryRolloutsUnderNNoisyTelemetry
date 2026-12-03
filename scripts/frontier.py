"""Decision D81 extension (post hoc): is SARSOP "worse, just faster"? The trade-off frontier, fairly.

Plan fixed in docs/decisions.md (D81 extension) before the run:

1. Matched budgets: for each mild-bug budget (share of mild-bug releases shipped) with wrong
   rollbacks at most 0.2%, the fastest rule setting (SPRT or CUSUM grid) and the fastest
   SARSOP harm weight that meet the budget on the tuning seed (500 releases per health) are
   scored on the evaluation seed (1,500 per health), paired, with 95% bootstrap intervals.
2. Intervals on the headline's components (SARSOP against the headline SPRT and CUSUM).
3. The same on equal inputs: SARSOP solved on the rules' 9 symbols against the rules on 9
   symbols; SARSOP's tuned alphabet against the rules on that alphabet.
4. Rules on raw numbers (``canary.rawfilter.RawSprt``/``RawCusum``) against SARSOP.

SARSOP's points are the cached harm-weight solves of ``run_iter4.py pareto`` (alphabet tuned
under each weight; ``fixed`` is the same solve on the default 9 symbols), run in the main
world as there. The rules on "16 symbols" read the headline SARSOP's alphabet.

Writes results/<cal>/frontier_{grid,budget,headline}.csv.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/frontier.py
"""

from __future__ import annotations

import hashlib
import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd
from cusum import GRID as CUSUM_GRID
from cusum import label as cusum_label
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN_DRIFTS
from run_iter4 import HARM_WEIGHTS, main_params
from value_ceiling import OUTAGE_MIN_PER_100

from canary import experiment as ex
from canary import simulate as sim
from canary.models import canary as cm
from canary.policies import AlphaVectorPolicy, CusumPolicy, SprtPolicy
from canary.rawfilter import RawCusum, RawSprt

N_TUNE, N_EVAL, REPS, SEED_BOOT = 500, 1500, 2000, 81
BUDGETS = (0.02, 0.015, 0.01, 0.0075, 0.005)
FR_BUDGET = 0.002
INPUTS = ("9 symbols", "16 symbols", "raw numbers")
SARSOPS = ("SARSOP, tuned symbols", "SARSOP, 9 symbols")
H, MILD = cm.HEALTH.index("healthy"), cm.HEALTH.index("regression")


@cache
def headline(drift: float) -> ex.Solution:
    return ex.solve_scenario(main_params(drift), n_tune=200)


@cache
def weighted(drift: float, weight: float) -> ex.Solution:
    return ex.solve_scenario(replace(main_params(drift), harm_weight=weight), 200, 300.0, tune_alphabet=True,
                             tune_baselines=False)


def settings(family: str) -> list[dict]:
    if family == "SPRT":
        return [s for s, _ in ex.configurations(ex.GRID["B6 SPRT"])]
    return [dict(zip(CUSUM_GRID, c)) for c in itertools.product(*CUSUM_GRID.values())]


def rule(inp: str, family: str, s: dict, params):
    if family == "SPRT":
        name = f"B6 SPRT (alpha={s['alpha']}, beta={s['beta']})"
        return RawSprt(**s, name=name, params=params) if inp == "raw numbers" else SprtPolicy(**s, name=name)
    name = cusum_label(s["h"], s["bake"], s["clear"])
    return RawCusum(**s, name=name, params=params) if inp == "raw numbers" else CusumPolicy(**s, name=name)


def episodes(drift: float, who: str, key, n: int, seed: int) -> list[sim.Episode]:
    """who: a rule input (key = (family, setting)) or a SARSOP variant (key = harm weight)."""
    base = main_params(drift)
    if who in INPUTS:
        sol = headline(drift)
        model, params = (sol.sarsop_model, sol.sarsop_params) if who == "16 symbols" else (sol.model, sol.params)
        return sim.run(model, params, rule(who, key[0], key[1], sol.params), n, seed)
    sol = weighted(drift, key)
    if who == "SARSOP, tuned symbols":
        return sim.run(sol.sarsop_model, sol.sarsop_params, AlphaVectorPolicy(sol.sarsop.policy, name=who), n, seed,
                       world=base)
    return sim.run(sol.model, sol.params, AlphaVectorPolicy(sol.fixed.policy, name=who), n, seed, world=base)


def point(eps, prior) -> dict:
    s = sim.summarise(eps, prior)
    return {"minutes": 5 * s["healthy_mean_steps"], "mild": s["escape_rate_regression"],
            "fr": s["false_rollback_rate"], "harm": s["harm_minutes_per_100"], "return": s["return"],
            "truncated": max(s.get(f"{h}_truncated_rate", 0.0) for h in cm.HEALTH)}


def grid_job(args) -> dict:
    drift, who, key, seed_name = args
    n, seed = (N_TUNE, ex.SEED_TUNE) if seed_name == "tune" else (N_EVAL, ex.SEED_EVAL)
    eps = episodes(drift, who, key, n, seed)
    label = rule(who, key[0], key[1], None).name if who in INPUTS else f"harm weight {key:g}"
    return {"main_drift": drift, "who": who, "family": key[0] if who in INPUTS else "SARSOP",
            "setting": label, "key": repr(key), "seed": seed_name, **point(eps, main_params(drift).prior)}


def arrays(eps) -> dict:
    by = {h: [e for e in eps if e.health == h] for h in range(len(cm.HEALTH))}
    return {"steps": np.array([e.steps for e in by[H]], float),
            "fr": np.array([e.outcome == "rollback" for e in by[H]], float),
            "mild": np.array([e.outcome == "complete" for e in by[MILD]], float),
            "harm": {h: np.array([e.harm for e in by[h]]) for h in by if by[h]},
            "ret": {h: np.array([e.ret for e in by[h]]) for h in by if by[h]}}


def paired(a_eps, b_eps, prior, rng) -> dict:
    """b minus a on the evaluation releases, with 95% bootstrap intervals (indices resampled within health)."""
    a, b = arrays(a_eps), arrays(b_eps)
    n = len(a["steps"])
    idx = rng.integers(0, n, size=(REPS, n))

    def both(f):
        point_ = f(b, slice(None)) - f(a, slice(None))
        boot = f(b, idx) - f(a, idx)
        lo, hi = np.quantile(boot, [0.025, 0.975])
        return point_, lo, hi

    def mean_of(k, scale=1.0):
        return lambda x, i: scale * (x[k][i].mean(axis=-1))

    def weighted_sum(k, scale):
        return lambda x, i: scale * sum(prior[h] * x[k][h][i].mean(axis=-1) for h in x[k])

    out = {}
    for name, f in (("minutes", mean_of("steps", 5.0)), ("mild", mean_of("mild")), ("fr", mean_of("fr")),
                    ("harm", weighted_sum("harm", 100.0)),
                    ("score_min_per_100", weighted_sum("ret", -OUTAGE_MIN_PER_100))):
        p, lo, hi = both(f)
        out.update({f"{name}_diff": p, f"{name}_lo": lo, f"{name}_hi": hi})
    return out


def fastest(g: pd.DataFrame, budget: float) -> pd.Series | None:
    ok = g[(g.mild <= budget + 1e-12) & (g.fr <= FR_BUDGET + 1e-12) & (g.truncated == 0)]
    return None if ok.empty else ok.sort_values(["minutes", "setting"]).iloc[0]


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE (reuses the cached solutions)")
    sys.stdout.reconfigure(line_buffering=True)
    jobs = [(d, who, (fam, s), seed) for d in MAIN_DRIFTS for who in INPUTS for fam in ("SPRT", "CUSUM")
            for s in settings(fam) for seed in ("tune", "eval")]
    jobs += [(d, who, w, seed) for d in MAIN_DRIFTS for who in SARSOPS for w in HARM_WEIGHTS for seed in ("tune", "eval")]
    root = Path(__file__).resolve().parent.parent
    # the checkpoint is keyed on this script's and the raw rules' code, so a code change starts afresh
    version = hashlib.sha256(Path(__file__).read_bytes() + (root / "src/canary/rawfilter.py").read_bytes()
                              + repr((N_TUNE, N_EVAL)).encode()).hexdigest()[:12]
    part = root / ".cache" / "frontier" / f"{os.environ['CANARY_CALIBRATION']}_grid_{version}.csv"
    part.parent.mkdir(parents=True, exist_ok=True)
    rows = pd.read_csv(part, dtype={"key": str}).to_dict("records") if part.exists() else []  # checkpoint: a restart resumes here
    done = {(round(r["main_drift"], 6), r["who"], r["key"], r["seed"]) for r in rows}
    todo = [j for j in jobs if (round(j[0], 6), j[1], repr(j[2]), j[3]) not in done]
    print(f"{len(jobs)} grid runs, {len(todo)} to do", flush=True)
    with ProcessPoolExecutor(3) as pool:
        for i, r in enumerate(pool.map(grid_job, todo, chunksize=6)):
            rows.append(r)
            if i % 60 == 59 or i == len(todo) - 1:
                pd.DataFrame(rows).to_csv(part, index=False)
                print(f"  {len(rows)} / {len(jobs)}", flush=True)
    grid = pd.DataFrame(rows)
    grid.to_csv(CAL_RESULTS / "frontier_grid.csv", index=False, float_format="%.6g")
    rng = np.random.default_rng(SEED_BOOT)

    def eval_eps(d, who, key):
        return episodes(d, who, key, N_EVAL, ex.SEED_EVAL)

    def key_of(row):
        return eval(row.key)

    budget_rows, head_rows = [], []
    pairs = (("9 symbols", "SARSOP, 9 symbols"), ("16 symbols", "SARSOP, tuned symbols"),
             ("raw numbers", "SARSOP, tuned symbols"))
    for d in MAIN_DRIFTS:
        prior = main_params(d).prior
        tune = grid[np.isclose(grid.main_drift, d) & (grid.seed == "tune")]
        for (inp, sar), b in itertools.product(pairs, BUDGETS):
            r, s = fastest(tune[tune.who == inp], b), fastest(tune[tune.who == sar], b)
            row = {"main_drift": d, "rules_read": inp, "sarsop": sar, "mild_budget": b,
                   "rule_setting": None if r is None else r.setting, "sarsop_setting": None if s is None else s.setting}
            if r is None or s is None:
                budget_rows.append({**row, "note": "no setting within the budget on the tuning seed"})
                continue
            re, se = eval_eps(d, inp, key_of(r)), eval_eps(d, sar, key_of(s))
            budget_rows.append({**row, **{f"rule_{k}": v for k, v in point(re, prior).items()},
                                **{f"sarsop_{k}": v for k, v in point(se, prior).items()},
                                **paired(se, re, prior, rng)})  # rule minus SARSOP
            x = budget_rows[-1]
            print(f"drift {d:g} {inp:<11} vs {sar:<21} mild<={b:.2%}: rule {x['rule_minutes']:.1f} min "
                  f"{x['rule_mild']:.2%} | SARSOP {x['sarsop_minutes']:.1f} min {x['sarsop_mild']:.2%} | rule slower by "
                  f"{x['minutes_diff']:+.1f} [{x['minutes_lo']:+.1f}, {x['minutes_hi']:+.1f}] min", flush=True)
        # items 2 and 4: SARSOP (weight 1) against each input's rule tuned by return (headline protocol, tuning seed)
        sol = headline(d)
        heads = {("9 symbols", "SPRT (headline)"): ("9 symbols", ("SPRT", {"alpha": sol.tuned["B6 SPRT"].alpha,
                                                                          "beta": sol.tuned["B6 SPRT"].beta}))}
        for inp, fam in itertools.product(INPUTS, ("SPRT", "CUSUM")):
            g = tune[(tune.who == inp) & (tune.family == fam)]
            heads[(inp, f"{fam} (best return)")] = (inp, key_of(g.loc[g["return"].idxmax()]))
        for sar in SARSOPS:
            se = eval_eps(d, sar, 1.0)
            for (inp, label), (who, key) in heads.items():
                if sar == "SARSOP, 9 symbols" and inp != "9 symbols":
                    continue
                re = eval_eps(d, who, key)
                head_rows.append({"main_drift": d, "sarsop": sar, "rules_read": inp, "rule": label,
                                  "rule_setting": rule(who, key[0], key[1], None).name,
                                  **{f"rule_{k}": v for k, v in point(re, prior).items()},
                                  **{f"sarsop_{k}": v for k, v in point(se, prior).items()},
                                  **paired(se, re, prior, rng)})
                x = head_rows[-1]
                print(f"drift {d:g} {sar:<21} vs {inp:<11} {label:<20}: minutes {x['minutes_diff']:+.1f} "
                      f"[{x['minutes_lo']:+.1f}, {x['minutes_hi']:+.1f}], mild {100 * x['mild_diff']:+.2f} "
                      f"[{100 * x['mild_lo']:+.2f}, {100 * x['mild_hi']:+.2f}] pts, wrong rollbacks "
                      f"{100 * x['fr_diff']:+.2f} [{100 * x['fr_lo']:+.2f}, {100 * x['fr_hi']:+.2f}] pts, score "
                      f"{x['score_min_per_100_diff']:+.2f} [{x['score_min_per_100_lo']:+.2f}, "
                      f"{x['score_min_per_100_hi']:+.2f}] outage-min/100 (rule minus SARSOP)", flush=True)
    pd.DataFrame(budget_rows).to_csv(CAL_RESULTS / "frontier_budget.csv", index=False, float_format="%.6g")
    pd.DataFrame(head_rows).to_csv(CAL_RESULTS / "frontier_headline.csv", index=False, float_format="%.6g")
    print("wrote frontier_{grid,budget,headline}.csv", flush=True)


if __name__ == "__main__":
    main()
