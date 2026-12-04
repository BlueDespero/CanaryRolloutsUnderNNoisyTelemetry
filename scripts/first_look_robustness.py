"""D104 (post hoc): the 72 robustness comparisons re-scored with SARSOP watching one 1% window first.

For every comparison in ``paper_stats.margins(like_for_like=True)`` (sweep, wrong-model worlds,
prices, CUSUM), rebuild the setting from the cached solutions, run SARSOP on the 9-symbol set as
solved ("skips") and with its first action forced to hold (``first_look.FirstLook``). Every rule
except the belief threshold already watches a 1% window first; the belief threshold is made to
watch one too (``first_look.Looked``) and re-tuned that way on the tuning seed. The best rule is
picked again from the other rules' committed evaluation returns and the looked belief threshold's,
and SARSOP is compared with it on the evaluation seed. The "skips" margin against the old best rule
must reproduce the committed one (a check that the setting was rebuilt right).

    CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/first_look_robustness.py
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from run_iter2 import CAL_RESULTS, MAIN, realistic_params  # noqa: E402
from first_look import FirstLook, Looked  # noqa: E402
import numpy as np  # noqa: E402

from canary import experiment as ex, simulate as sim  # noqa: E402
from canary.policies import AlphaVectorPolicy, CusumPolicy  # noqa: E402

N_TUNE, N_EVAL = 200, 1500
RES = CAL_RESULTS
B7 = "B7 belief-threshold"


def honest_returns(job: dict) -> dict[str, float]:
    """Evaluation returns of every rule the committed run could pick as the best (``honest``)."""
    if job["kind"] == "sweep":
        t = pd.read_csv(RES / "sweep_table.csv")
        t = t[t.varied == job["varied"]]
        for k, v in job["knobs"].items():
            t = t[np.isclose(t[k].astype(float), float(v))]
        t = t[~t.policy.isin(ex.SOLVERS) & ~t.policy.str.endswith("[oracle-tuned]")]
    elif job["kind"] == "world":
        t = pd.read_csv(RES / "misspec_table.csv")
        t = t[np.isclose(t.main_drift, job["main_drift"]) & (t.world == job["case"])
              & (t.prepared_in != "true world") & ~t.policy.isin(ex.SOLVERS)]
    else:
        t = pd.read_csv(RES / "costs_table.csv")
        t = t[np.isclose(t.main_drift, job["main_drift"]) & (t.price == job["price"])]
        t = t[t.value.isna()] if job["value"] is None else t[np.isclose(t.value.astype(float), float(job["value"]))]
        t = t[~t.policy.isin(ex.SOLVERS) & ~t.policy.str.endswith("[oracle-tuned]")]
    return dict(zip(t.policy, t["return"]))


def jobs() -> list[dict]:
    out = []
    for c in json.loads((RES / "sweep_checks.json").read_text()):
        knob = c["varied"]
        label = "main" if knob == "main" else f"{knob} = {c[knob]}"
        out.append({"family": "sweep", "main_drift": c["drift"],
                    "case": label if knob != "drift" else f"drift {c['drift']:g} (drift sweep point)",
                    "kind": "sweep", "varied": knob, "knobs": {k: c.get(k, MAIN[k]) for k in MAIN},
                    "versus": c["best_baseline_9"], "old_margin": c["fixed_minus_best_baseline"]})
    for c in json.loads((RES / "misspec_checks.json").read_text())["misspecified"]:
        out.append({"family": "wrong-model world", "main_drift": c["main_drift"], "case": c["world"],
                    "kind": "world", "versus": c["best_baseline_9"], "old_margin": c["fixed_minus_best_baseline"],
                    "post_hoc": bool(c.get("post_hoc"))})
    for c in json.loads((RES / "costs_checks.json").read_text()):
        out.append({"family": "price", "main_drift": c["main_drift"], "case": f"{c['price']} = {c['value']}",
                    "kind": "price", "price": c["price"], "value": c["value"],
                    "versus": c["best_baseline_9"], "old_margin": c["fixed_minus_best_baseline"]})
    cusum = pd.read_csv(RES / "cusum_table.csv")
    tuned = json.loads((RES / "cusum_tuned.json").read_text())
    for r in cusum[cusum.policy.str.startswith("B8")].itertuples():
        t = tuned[f"{r.main_drift:g}"]
        out.append({"family": "CUSUM (D57)", "main_drift": r.main_drift, "case": "main", "kind": "cusum",
                    "versus": r.policy, "old_margin": r.fixed_minus_policy,
                    "cusum": {"h": t["h"], "bake": t["bake"], "clear": t["clear"], "name": t["name"]}})
    return out


def one(job: dict) -> dict:
    from run_iter3 import test_worlds
    from run_iter4 import main_params
    drift = job["main_drift"]
    world = None
    if job["kind"] == "sweep":
        params = realistic_params(**job["knobs"])
    elif job["kind"] == "price":
        base = main_params(drift)
        params = base if job["price"] == "main" else replace(base, **{job["price"]: job["value"]})
    elif job["kind"] == "cusum":
        params = realistic_params(**dict(MAIN, drift=drift))
    else:
        w = next(w for w in test_worlds(drift) if w.name == job["case"])
        params, world = w.assumed, ex.priced_like(w.world, w.assumed)
    sol = ex.solve_scenario(params, n_tune=N_TUNE)
    prior = (world or params).prior
    run = lambda pol: sim.run(sol.model, params, pol, N_EVAL, ex.SEED_EVAL, world=world)  # noqa: E731
    fl_eps = run(FirstLook(sol.fixed.policy, name="f"))
    extra = {}
    if job["kind"] == "cusum":
        old_rule = best_rule = CusumPolicy(**job["cusum"])
    else:
        rules = {p.name: p for p in [*sol.tuned.values(), *ex.defaults()]}
        old_rule = rules[job["versus"]]
        returns = honest_returns(job)
        extra["recorded_best"] = max(returns, key=returns.get)
        # the belief threshold, made to watch the 1% stage, re-tuned on the tuning seed
        best_v, b7 = -np.inf, None
        for _, pol in ex.configurations(ex.GRID[B7]):
            v = sim.summarise(sim.run(sol.model, params, Looked(pol), N_TUNE, ex.SEED_TUNE), params.prior)["return"]
            if v > best_v:
                best_v, b7 = v, Looked(pol)
        b7_eps = run(b7)
        returns = {k: v for k, v in returns.items() if not k.startswith(B7)}
        returns[b7.name] = sim.summarise(b7_eps, prior)["return"]
        name = max(returns, key=returns.get)
        best_rule = b7 if name == b7.name else rules[name]
        extra["b7_first_look"] = b7.name
    b = run(old_rule)
    skip, se_skip = sim.paired_difference(run(AlphaVectorPolicy(sol.fixed.policy, name="s")), b, prior)
    b_new = b7_eps if job["kind"] != "cusum" and best_rule is b7 else (b if best_rule is old_rule else run(best_rule))
    look, se_look = sim.paired_difference(fl_eps, b_new, prior)
    s = sim.summarise(fl_eps, prior)
    return {k: job[k] for k in ("family", "main_drift", "case")} | extra | {
        "old_versus": job["versus"], "versus": best_rule.name,
        "post_hoc": job.get("post_hoc", False), "old_margin": job["old_margin"], "skip_margin": skip,
        "skip_se": se_skip, "margin": look, "se": se_look,
        "first_look_minutes_healthy": 5 * s["healthy_mean_steps"],
        "first_look_false_rollback": s["false_rollback_rate"]}


def main() -> None:
    js = jobs()
    print(f"{len(js)} comparisons", flush=True)
    rows = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(one, js):
            rows.append(r)
            print(f"{r['family']:18s} {r['main_drift']:.4f} {r['case'][:40]:40s} old {r['old_margin']:+.5f} "
                  f"skip {r['skip_margin']:+.5f} first look {r['margin']:+.5f} ± {1.96 * r['se']:.5f} vs {r['versus'][:30]}", flush=True)
    out = RES / "first_look_margins.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
