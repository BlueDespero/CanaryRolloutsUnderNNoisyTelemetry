"""Decision D77 item 12 (post hoc): is SARSOP's lead over B7 lookahead, or stage-dependent thresholds?

In the ladder, B7 (roll back when P(bad) > theta, else progress; one theta for every
stage) captures 71% of the attainable gain and SARSOP 95%. SARSOP's policy looks like a
two-threshold rule on P(bad) whose thresholds change by stage (its distilled table, D57),
so the gap mixes three things: holding, stage-dependent thresholds, and lookahead. Three
belief rules with no lookahead separate them:

* ``per-stage threshold``: B7 with one theta per stage (no hold), default 9 symbols;
* ``per-stage band``: progress below a lower threshold, roll back above an upper one,
  hold between, both per stage; default 9 symbols, compared with SARSOP on the same symbols;
* ``per-stage band, SARSOP's symbols``: the same rule on SARSOP's tuned alphabet,
  compared with SARSOP.

Tuning (fixed in D77 before the run): coordinate descent from the best single threshold,
3 sweeps over the stages, thresholds on 25 values evenly spaced in log-odds from 0.001 to
0.999 (plus the start value), on the tuning seed with 1,000 releases per health (5 times
the rules' usual 200, so generous to the rules). Reported on the evaluation seed (1,500
per health), paired with SARSOP on common random numbers.

Writes results/<cal>/stage_thresholds.csv (evaluation) and stage_thresholds_tuning.csv.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/stage_thresholds.py
"""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache

import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params
from value_ceiling import OUTAGE_MIN_PER_100, references

from canary import experiment as ex
from canary import simulate as sim
from canary.policies import AlphaVectorPolicy, BeliefThreshold, StageBeliefBand, StageBeliefThreshold

N_TUNE, N_EVAL, SWEEPS = 1000, 1500, 3
GRID = tuple(float(x) for x in 1 / (1 + np.exp(-np.linspace(np.log(0.001 / 0.999), np.log(0.999 / 0.001), 25))))
VARIANTS = {
    "per-stage threshold": ("default", "threshold"),
    "per-stage band": ("default", "band"),
    "per-stage band, SARSOP's symbols": ("tuned", "band"),
}


def solution(drift: float) -> ex.Solution:
    return ex.solve_scenario(realistic_params(**dict(MAIN, drift=drift)), n_tune=200)


def model_for(sol, alphabet: str):
    return (sol.model, sol.params) if alphabet == "default" else (sol.sarsop_model, sol.sarsop_params)


def make(kind: str, x: tuple, name: str):
    if kind == "threshold":
        return StageBeliefThreshold(thetas=x, name=name)
    lo, hi = x
    return StageBeliefBand(progress_below=lo, rollback_above=hi, name=name)


def tune(drift: float, variant: str) -> tuple[object, list[dict]]:
    alphabet, kind = VARIANTS[variant]
    sol = solution(drift)
    model, params = model_for(sol, alphabet)
    n = len(params.stages)

    @lru_cache(maxsize=None)
    def value(x) -> float:
        return sim.summarise(sim.run(model, params, make(kind, x, variant), N_TUNE, ex.SEED_TUNE), params.prior)["return"]

    # start: the best single threshold (B7) on this alphabet, on the same tuning episodes
    start = max(GRID, key=lambda t: value(((t,) * n) if kind == "threshold" else ((t,) * n, (t,) * n)))
    grid = tuple(sorted(set(GRID) | {start}))
    x = (start,) * n if kind == "threshold" else ((start,) * n, (start,) * n)
    log = [{"main_drift": drift, "variant": variant, "sweep": 0, "stage": -1, "which": "start", "x": repr(x),
            "tuning_return": value(x)}]
    print(f"{variant}, drift {drift:g}: start theta {start:.4g}, return {value(x):.6f}", flush=True)
    for sweep in range(1, SWEEPS + 1):
        before = x
        for c in range(n):
            for which in (("theta",) if kind == "threshold" else ("lower", "upper")):
                def at(t, x=x, c=c, which=which):
                    if kind == "threshold":
                        return x[:c] + (t,) + x[c + 1:]
                    lo, hi = list(x[0]), list(x[1])
                    (lo if which == "lower" else hi)[c] = t
                    return tuple(lo), tuple(hi)
                cands = [t for t in grid if kind == "threshold"
                         or (which == "lower" and t <= x[1][c]) or (which == "upper" and t >= x[0][c])]
                # ties keep the current value (no drift on flat stretches)
                cur = x[c] if kind == "threshold" else x[0 if which == "lower" else 1][c]
                best = max(cands, key=lambda t: (value(at(t)), t == cur))
                x = at(best)
                log.append({"main_drift": drift, "variant": variant, "sweep": sweep, "stage": c, "which": which,
                            "x": repr(x), "tuning_return": value(x)})
        print(f"{variant}, drift {drift:g}: sweep {sweep}, return {value(x):.6f}, x {x}", flush=True)
        if x == before:
            break
    return x, log


def evaluate(drift: float, variant: str, x) -> dict:
    alphabet, kind = VARIANTS[variant]
    sol = solution(drift)
    model, params = model_for(sol, alphabet)
    pol = make(kind, x, variant)
    eps = sim.run(model, params, pol, N_EVAL, ex.SEED_EVAL)
    sar = sim.run(sol.sarsop_model, sol.sarsop_params, AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"),
                  N_EVAL, ex.SEED_EVAL)
    fixed = sim.run(sol.model, sol.params, AlphaVectorPolicy(sol.fixed.policy, name="SARSOP [fixed 9 symbols]"),
                    N_EVAL, ex.SEED_EVAL)
    b7 = sim.run(sol.model, sol.params, sol.tuned["B7 belief-threshold"], N_EVAL, ex.SEED_EVAL)
    ref = references(sol)
    span = ref["visible_oracle"] - ref["blind"]
    s = sim.summarise(eps, params.prior)
    row = {"main_drift": drift, "variant": variant, "alphabet": alphabet, "rule": kind, "setting": repr(x),
           "return": s["return"], "return_se": s["return_se"],
           "share_of_attainable_gain": (s["return"] - ref["blind"]) / span, "share_se": s["return_se"] / span,
           "healthy_rolled_back": s["false_rollback_rate"], "mild_shipped": s["escape_rate_regression"],
           "minutes_to_ship": 5 * s["healthy_mean_steps"], "harm_min_per_100": s["harm_minutes_per_100"],
           "truncated": max(s.get(f"{h}_truncated_rate", 0.0) for h in ("healthy", "regression", "critical", "silent"))}
    for name, other in (("sarsop", sar), ("sarsop_fixed9", fixed), ("b7", b7)):
        d, se = sim.paired_difference(other, eps, params.prior)  # other minus this rule
        row[f"{name}_minus_rule_min_per_100"] = d * OUTAGE_MIN_PER_100
        row[f"{name}_minus_rule_se_min_per_100"] = se * OUTAGE_MIN_PER_100
    return row


def _job(job):
    drift, variant = job
    x, log = tune(drift, variant)
    return job, evaluate(drift, variant, x), log


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE (reuses the cached solutions)")
    sys.stdout.reconfigure(line_buffering=True)
    jobs = [(d, v) for d in MAIN_DRIFTS for v in VARIANTS]
    rows, logs = [], []
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for f in as_completed([pool.submit(_job, j) for j in jobs]):
            (drift, variant), row, log = f.result()
            rows.append(row)
            logs += log
            print(f"DONE {variant}, drift {drift:g}: share {row['share_of_attainable_gain']:.1%}, SARSOP minus rule "
                  f"{row['sarsop_minus_rule_min_per_100']:+.2f} ± {row['sarsop_minus_rule_se_min_per_100']:.2f}, "
                  f"SARSOP 9 symbols minus rule {row['sarsop_fixed9_minus_rule_min_per_100']:+.2f} ± "
                  f"{row['sarsop_fixed9_minus_rule_se_min_per_100']:.2f} outage-min/100", flush=True)
    out = pd.DataFrame(rows).sort_values(["main_drift", "variant"])
    out.to_csv(CAL_RESULTS / "stage_thresholds.csv", index=False, float_format="%.6g")
    pd.DataFrame(logs).sort_values(["main_drift", "variant", "sweep", "stage", "which"]).to_csv(
        CAL_RESULTS / "stage_thresholds_tuning.csv", index=False, float_format="%.6g")
    print(out[["main_drift", "variant", "share_of_attainable_gain", "sarsop_minus_rule_min_per_100",
               "sarsop_minus_rule_se_min_per_100", "sarsop_fixed9_minus_rule_min_per_100",
               "healthy_rolled_back", "mild_shipped", "minutes_to_ship", "truncated"]].to_string(index=False))


if __name__ == "__main__":
    main()
