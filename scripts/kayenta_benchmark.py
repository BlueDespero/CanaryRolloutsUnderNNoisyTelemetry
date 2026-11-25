"""Decision D69, E2 (post hoc, pre-registered in docs/plans/reviewer-batch-preregistration.md).

An independent synthetic simulator: the labelled scenarios of the published Kayenta
canary-judge benchmark (180 scenarios, 9 families x 20; results in Zenodo 24021904,
CC BY 4.0; generator in the kayenta-ai-canary-judge testbed, Zenodo 22553878,
Apache-2.0). It tests whether SARSOP's lead survives a simulator we did not write, with
labels we did not set. It is not real data.

The series are regenerated here by a port of the testbed's ``tools/eval_dataset.py``
(``build_scenarios`` with master seed 20260621 and 20 per family, ``series_for_scenario``
and ``_gen_kind`` for the families used; Apache-2.0, copyright its authors). The port
keeps every random draw in the original order, and ``check_against_manifest`` verifies
each scenario's seed and drawn parameters against the deposit's
``reference-results/n20/eval_manifest.json`` before anything is run.

Mapping (fixed in the plan):
- Each 1-minute sample is one window (31 windows).
- latency_shift = ln(canary / control).
- Requests and the healthy error rate are the main scenario's at the 10% stage.
- Errors are the neutral expected healthy count, or for cross_metric_marginal that count
  times the canary/control ratio of its error sample.
- gradual_drift (memory only) is excluded, and so is cross_metric_marginal's memory
  metric.

Policies: the headline SARSOP, every tuned rule, the tuned CUSUM and the documented
defaults, at both drifts, replayed at the fixed 10% stage (canary.replay). Kayenta's own
statistical judge from the deposit is a reference row.

Writes results/<cal>/kayenta_benchmark_runs.csv, kayenta_benchmark_summary.csv,
kayenta_benchmark_decisions.csv.
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/kayenta_benchmark.py
"""

from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from fair_tests import REPS, SEED, STAGE, _verdict, main_solution
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS

from canary import experiment as ex
from canary import replay
from canary.policies import AlphaVectorPolicy, CusumPolicy

ROOT = Path(__file__).resolve().parent.parent
DEPOSIT = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data")) / "zenodo_24021904" / "x" / "data-archive"
MASTER_SEED, N_PER_FAMILY, N_SAMPLES = 20260621, 20, 31

# --- port of tools/eval_dataset.py (kayenta-ai-canary-judge, Apache-2.0) -----------------
MIB = 1024 * 1024
METRIC_KINDS = {
    "latency": {"base": 0.200, "noise": 0.008},
    "memory": {"base": 600.0 * MIB, "noise": 6.0 * MIB},
    "errors": {"base": 0.50, "noise": 0.02},
}
FAMILY_SPEC = {  # the original order: gid, and so every seed, depends on it
    "no_change": ("PASS", ["latency"]),
    "noise_equivalent": ("PASS", ["latency"]),
    "healed_transient": ("PASS", ["latency"]),
    "clean_mean_shift": ("FAIL", ["latency"]),
    "variance_increase": ("FAIL", ["latency"]),
    "tail_regression": ("FAIL", ["latency"]),
    "gradual_drift": ("FAIL", ["memory"]),
    "cross_metric_marginal": ("FAIL", ["latency", "memory", "errors"]),
    "subtle_regression": ("FAIL", ["latency"]),
}
EXCLUDED = {"gradual_drift"}  # memory only: no channel in our model


def _noisy(rng, level, noise, n):
    return [level + rng.gauss(0.0, noise) for _ in range(n)]


def _gen_kind(family, kind, rng, n):
    base, noise = METRIC_KINDS[kind]["base"], METRIC_KINDS[kind]["noise"]
    p = {}
    if family == "no_change":
        u = rng.uniform(-0.015, 0.015)
        p["mean_ratio_target"] = round(1 + u, 4)
        return _noisy(rng, base, noise, n), _noisy(rng, base * (1 + u), noise, n), p
    if family == "noise_equivalent":
        hi = noise * rng.uniform(5.0, 8.0)
        p["high_noise_factor"] = round(hi / noise, 2)
        return _noisy(rng, base, hi, n), _noisy(rng, base, hi, n), p
    if family == "healed_transient":
        deg, dur = rng.uniform(1.5, 1.9), rng.uniform(0.40, 0.50)
        k, rec = max(2, int(n * dur)), max(3, int(n * 0.20))
        p["degradation_factor"], p["degraded_fraction"] = round(deg, 3), round(dur, 3)
        control = _noisy(rng, base, noise, n)
        exp = []
        for i in range(n):
            if i < k:
                level = base * deg
            elif i < k + rec:
                level = base * deg - (base * deg - base) * ((i - k) / rec)
            else:
                level = base
            exp.append(level + rng.gauss(0.0, noise))
        return control, exp, p
    if family == "clean_mean_shift":
        shift = rng.uniform(1.25, 1.45)
        p["shift_factor"] = round(shift, 3)
        return _noisy(rng, base, noise, n), _noisy(rng, base * shift, noise, n), p
    if family == "variance_increase":
        hi = noise * rng.uniform(6.0, 10.0)
        p["variance_factor"] = round(hi / noise, 2)
        return _noisy(rng, base, noise, n), _noisy(rng, base, hi, n), p
    if family == "tail_regression":
        control, exp = _noisy(rng, base, noise, n), _noisy(rng, base, noise, n)
        num_spikes = rng.randint(3, 5)
        for pos in rng.sample(range(n), num_spikes):
            exp[pos] = base * rng.uniform(2.5, 4.0)
        p["num_spikes"] = num_spikes
        return control, exp, p
    if family == "cross_metric_marginal":
        r = rng.uniform(1.018, 1.032)
        p["per_metric_ratio"] = round(r, 4)
        return _noisy(rng, base, noise, n), _noisy(rng, base * r, noise, n), p
    if family == "subtle_regression":
        r = rng.uniform(1.060, 1.085)
        p["shift_ratio"] = round(r, 4)
        return _noisy(rng, base, noise, n), _noisy(rng, base * r, noise, n), p
    raise ValueError(family)


def scenarios() -> list[dict]:
    out, gid = [], 0
    for family, (truth, kinds) in FAMILY_SPEC.items():
        for idx in range(N_PER_FAMILY):
            seed = (MASTER_SEED * 1_000_003 + gid * 97 + idx) & 0x7FFFFFFF
            sc = {"id": f"{family}_{idx:03d}", "family": family, "gid": gid, "seed": seed, "truth": truth,
                  "series": {}, "params": {}}
            if family not in EXCLUDED:
                for mi, kind in enumerate(kinds):
                    rng = random.Random(seed + 1000 * mi)
                    c, e, p = _gen_kind(family, kind, rng, N_SAMPLES)
                    sc["series"][kind], sc["params"][kind] = (c, e), p
            out.append(sc)
            gid += 1
    return out
# --- end of port ---------------------------------------------------------------------------


def check_against_manifest(scs: list[dict]) -> None:
    man = {m["id"]: m for m in json.loads((DEPOSIT / "reference-results" / "n20" / "eval_manifest.json")
                                          .read_text())["scenarios"]}
    assert set(man) == {s["id"] for s in scs}, "scenario ids differ from the deposit"
    kind_of = {"http_request_duration_seconds": "latency", "process_resident_memory_bytes": "memory",
               "http_server_errors_per_second": "errors"}
    for s in scs:
        m = man[s["id"]]
        assert m["seed"] == s["seed"] and m["gid"] == s["gid"], s["id"]
        for name, p in m["params"].items():
            kind = kind_of[name.rsplit("_g", 1)[0]]
            if kind in s["params"]:
                assert s["params"][kind] == p, (s["id"], kind, s["params"][kind], p)
    print(f"port verified: {len(scs)} seeds and every drawn parameter match the deposit's manifest", flush=True)


def windows(sc: dict, n: int, rate: float) -> pd.DataFrame:
    c, e = (np.array(x) for x in sc["series"]["latency"])
    if "errors" in sc["series"]:
        ce, ee = (np.array(x) for x in sc["series"]["errors"])
        errors = np.round(n * rate * ee / ce).astype(int)
    else:
        errors = np.full(len(c), round(n * rate))
    return pd.DataFrame({"time": np.arange(len(c)) * 60.0, "requests": n, "errors": errors,
                         "latency_shift": np.log(e / c), "baseline_rate": rate})


def policies(drift: float):
    sol = main_solution(drift)
    base = replay.Replayer(sol.params, STAGE)
    out = [("SARSOP", "SARSOP", AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"),
            replay.Replayer(sol.sarsop_params, STAGE))]
    out += [(p.name, "tuned", p, base) for p in sol.tuned.values()]
    c = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{drift:g}"]
    out.append((c["name"], "tuned", CusumPolicy(h=c["h"], bake=c["bake"], clear=c["clear"], name=c["name"]), base))
    out += [(p.name, "default", p, base) for p in ex.defaults()]
    return sol, out


def rates(g: pd.DataFrame) -> tuple[float, float]:
    """Detection (FAIL scenarios rolled back) and wrong-rollback share (PASS scenarios rolled back)."""
    f, p = g[g.truth == "FAIL"], g[g.truth == "PASS"]
    return f.rolled_back.mean(), p.rolled_back.mean()


def used_scenarios() -> list[dict]:
    scs = scenarios()
    check_against_manifest(scs)
    return [s for s in scs if s["family"] not in EXCLUDED]


def replay_all(used: list[dict], policy_fn=policies) -> pd.DataFrame:
    """Every policy of ``policy_fn(drift)`` over the used scenarios at both drifts (no reference rows)."""
    rows = []
    for drift in MAIN_DRIFTS:
        sol, pols = policy_fn(drift)
        n = sol.params.telemetry.n_requests(sol.params.stages[STAGE])
        rate = sol.params.telemetry.error_rate[0]
        for name, kind, pol, rep in pols:
            for s in used:
                idx = rep.run(pol, windows(s, int(n), rate))
                rows.append({"main_drift": drift, "policy": name, "kind": kind, "scenario": s["id"],
                             "family": s["family"], "truth": s["truth"], "rolled_back": idx is not None,
                             "alarm_window": np.nan if idx is None else idx})
    return pd.DataFrame(rows)


def reference_rows() -> pd.DataFrame:
    """Kayenta's own statistical judge (deposit), repeated for each drift."""
    rows = []
    raw = pd.read_csv(DEPOSIT / "results" / "corrected" / "results_raw.csv")
    stat = raw[raw.judge == "statistical"]
    for drift in MAIN_DRIFTS:
        for _, r in stat[~stat.family.isin(EXCLUDED)].iterrows():
            rows.append({"main_drift": drift, "policy": "Kayenta statistical judge (deposit)", "kind": "reference",
                         "scenario": r.scenario, "family": r.family, "truth": r.truth,
                         "rolled_back": r.verdict == "FAIL", "alarm_window": np.nan})
    return pd.DataFrame(rows)


def summarise(runs: pd.DataFrame, used: list[dict], prefix: str) -> None:
    """Rates, stratified bootstrap and the D68 rule; writes results/<cal>/<prefix>_summary.csv and _decisions.csv."""
    summary, decisions = [], []
    rng = np.random.default_rng(SEED)
    fam_ids = {f: [s["id"] for s in used if s["family"] == f] for f in dict.fromkeys(s["family"] for s in used)}
    draws = [np.concatenate([rng.choice(ids, len(ids)) for ids in fam_ids.values()]) for _ in range(REPS)]
    for drift, g in runs.groupby("main_drift"):
        piv = g.pivot_table(index="scenario", columns="policy", values="rolled_back", aggfunc="first").astype(float)
        truth = g.drop_duplicates("scenario").set_index("scenario").truth
        fail = (truth == "FAIL").reindex(piv.index).to_numpy()

        def boot(p, piv=piv, fail=fail):
            col = piv[p]
            out = []
            for d in draws:
                v, f = col.loc[d].to_numpy(), fail[piv.index.get_indexer(d)]
                out.append((v[f].mean(), v[~f].mean()))
            return np.array(out)

        for p, gp in g.groupby("policy"):
            det, wrong = rates(gp)
            fam = gp.groupby("family").rolled_back.mean()
            summary.append({"main_drift": drift, "policy": p, "kind": gp.kind.iloc[0], "detected_share": det,
                            "wrong_rollback_share": wrong, **{f"rolled_back_{f}": v for f, v in fam.items()}})
        bs = boot("SARSOP")
        det_s, wrong_s = rates(g[g.policy == "SARSOP"])
        for p, gp in g.groupby("policy"):
            if gp.kind.iloc[0] not in ("tuned", "reference"):
                continue
            br = boot(p)
            d_lo, d_hi = np.quantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
            f_lo, f_hi = np.quantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
            det, wrong = rates(gp)
            decisions.append({"main_drift": drift, "rule": p, "detected_diff": det_s - det, "detected_diff_lo": d_lo,
                              "detected_diff_hi": d_hi, "wrong_rollback_diff": wrong_s - wrong,
                              "wrong_rollback_diff_lo": f_lo, "wrong_rollback_diff_hi": f_hi,
                              "verdict": _verdict(d_lo, d_hi, f_lo, f_hi, det_s - det, wrong_s - wrong)})
    pd.DataFrame(summary).to_csv(CAL_RESULTS / f"{prefix}_summary.csv", index=False, float_format="%.4g")
    dec = pd.DataFrame(decisions)
    dec.to_csv(CAL_RESULTS / f"{prefix}_decisions.csv", index=False, float_format="%.4g")
    s = pd.DataFrame(summary)
    for drift in MAIN_DRIFTS:
        print(f"\ndrift {drift:g}")
        for _, r in s[s.main_drift == drift].sort_values("detected_share", ascending=False).iterrows():
            print(f"  {r.policy[:60]:<60} detected {r.detected_share:6.1%}  wrongly rolled back "
                  f"{r.wrong_rollback_share:6.1%}")
        c = dec[(dec.main_drift == drift) & (dec.rule != "Kayenta statistical judge (deposit)")].verdict.value_counts()
        k = dec[(dec.main_drift == drift) & (dec.rule == "Kayenta statistical judge (deposit)")].verdict.iloc[0]
        print(f"  SARSOP better than {c.get('SARSOP better', 0)}, rule better {c.get('rule better', 0)}, "
              f"no clear difference {c.get('no clear difference', 0)}; against Kayenta's judge: {k}")


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    used = used_scenarios()
    runs = pd.concat([replay_all(used), reference_rows()], ignore_index=True)
    runs.to_csv(CAL_RESULTS / "kayenta_benchmark_runs.csv", index=False, float_format="%.6g")
    summarise(runs, used, "kayenta_benchmark")


if __name__ == "__main__":
    main()
