"""D110 (post hoc): staged canary rollouts on the labeled real changes.

The D96 replays of labeled real changes (Mozilla T6, T6b, held-out T6h; Rust T8) hold one
stage, so they test detection, not a canary rollout. Here each case drives a simulated
rollout through the main model's stages: step t reads the case's t-th real point after the
code change (shift = sign x ln(value / baseline median), D96 baselines) plus the stage's
per-request noise sigma / sqrt(n_k) * z. Plan fixed in docs/decisions.md (D110) before the run.

Policies (9-symbol set, latency only as in D71/D90, settings from simulation): SARSOP with
the first look (D104), the tuned SPRT and CUSUM, the belief threshold with the first look.

    CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions CANARY_SYMBOLS=9 \
        CANARY_REPLAY_FROM_CHANGE=1 uv run python scripts/staged_labeled.py

Writes <CAL_RESULTS>/staged_labeled_{runs,summary,decisions}.csv (results/iter5r_s9_change).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import latency_only as lo  # noqa: E402
import series_tests as st  # noqa: E402
from fair_tests import _verdict, main_solution  # noqa: E402
from first_look import FirstLook, Looked  # noqa: E402
from run_iter2 import CAL_RESULTS, FROM_CHANGE  # noqa: E402

from canary import experiment as ex  # noqa: E402
from canary.models import canary as cm  # noqa: E402
from canary.models import observation as obs  # noqa: E402
from canary.models.latency_only import latency_map, latency_only  # noqa: E402
from canary.policies import AlphaVectorPolicy, CusumPolicy, terminal_index  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
DRIFT, SEED, REPS, H = 0.0344, 110, 2000, 3600
CHECK = "--check" in sys.argv
MOZ_AFTER_H = 7 * 24  # D110: series extended to 7 days after the push (D96: 48 h)
TESTS = {"T6": "t6", "T6b": "t6b", "T6h": "t6h"}


def mozilla_cases(folder: str):
    """(case id, label, shifts after the change) for one Perfherder set, D96 baseline and filters."""
    d = DATA / "perfherder" / folder
    for s in json.loads((d / "summaries.json").read_text())["kept"]:
        path = d / "series" / f"{s['summary_id']}.json"
        if not path.exists():
            continue
        p = pd.DataFrame(json.loads(path.read_text()), columns=["t", "push_id", "value"])
        p = p[p.value > 0]
        t0 = s["push_timestamp"]
        base = p[(p.t >= t0 - 72 * H) & (p.t < t0 - 24 * H)].value
        seg = p[(p.t >= t0) & (p.t <= t0 + MOZ_AFTER_H * H)].groupby(["t", "push_id"], as_index=False).value.mean()
        seg = seg.sort_values("t")
        if len(base) < 5 or len(seg) < 5:  # D96 filters (5 baseline values, 5 pushes after)
            continue
        r = np.log(seg.value.to_numpy() / base.median())
        yield str(s["summary_id"]), s["label"], (r if s["lower_is_better"] else -r)


def rust_cases():
    """T8 cases: D96 baseline (40 to 11 points before) and filters, every point after the change."""
    for key, label, _, values, spec in st.cases_t8():
        if values is None:
            continue
        change, b_from, b_to, _, _, sign = spec
        v = np.asarray(values, dtype=float)
        base = v[max(0, change + b_from):max(0, change + b_to + 1)]
        base = base[np.isfinite(base) & (base > 0)]
        seg = v[change:]
        if len(base) < 15 or len(seg) < 10 or not np.all(np.isfinite(seg) & (seg > 0)):
            continue
        yield key, label, sign * np.log(seg / np.median(base))


def policies(sol):
    lat = latency_only(sol.model)[0]
    sar = lo.sarsop_latency(DRIFT)["policy"]
    fl = pd.read_csv(ROOT / "results" / "iter5r" / "first_look_main.csv")
    theta = float(fl.policy[fl.policy.str.startswith("Belief")].iloc[0].split("theta=")[1].split(")")[0])
    b7 = next(p for _, p in ex.configurations(ex.GRID["B7 belief-threshold"]) if p.theta == theta)
    c = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{DRIFT:g}"]
    return lat, [("SARSOP", FirstLook(sar, name="SARSOP, first look")),
                 ("SPRT", sol.tuned["B6 SPRT"]),
                 ("CUSUM", CusumPolicy(h=c["h"], bake=int(c["bake"]), clear=c["clear"], name=c["name"])),
                 ("Belief threshold", Looked(b7))]


def episode(model, params, index, policy, shifts: np.ndarray, key: int):
    """One staged rollout reading real point t at step t; returns (outcome, steps, stage)."""
    C = cm.n_stages(params)
    done, back = cm.done_stage(params), cm.rolled_back_stage(params)
    tel = params.telemetry
    policy.reset(model)
    s = cm.state_index(params, 0, 0)  # health is irrelevant to the decisions; outcomes use the label
    for t in range(len(shifts)):
        stage = s % C
        a = policy.act(stage)
        s_next = int(np.argmax(model.T[a, s]))
        nxt = s_next % C
        if nxt in (done, back):
            policy.observe(a, terminal_index(model))
            return ("shipped" if nxt == done else "rolled back"), t + 1, stage
        share = params.stages[nxt]
        n = tel.n_requests(share)
        z = np.random.default_rng((SEED, key, t)).standard_normal()
        shift = float(shifts[t] + tel.sigma_log / np.sqrt(n) * z)
        sym = int(index[obs.classify(tel, share, 0, shift)])
        policy.observe(a, sym)
        s = s_next
    return "truncated", len(shifts), s % C


def run() -> pd.DataFrame:
    sol = main_solution(DRIFT)
    lat, pols = policies(sol)
    index = latency_map(tuple(sol.model.observations))[1]
    cases = [(t, *c) for t, f in TESTS.items() for c in mozilla_cases(f)] + [("T8", *c) for c in rust_cases()]
    rows = []
    if CHECK:  # code check: the model's own latency (tau * z, plus a mild bug's shift for regressions)
        tel = sol.params.telemetry
        cases = [(t, c, lab, tel.delta[1] * (lab == "bad")
                  + tel.latency_drift * np.random.default_rng((SEED + 1, k)).standard_normal(len(x)))
                 for k, (t, c, lab, x) in enumerate(cases)]
    for k, (test, cid, label, shifts) in enumerate(cases):
        for name, pol in pols:
            out, steps, stage = episode(lat, sol.params, index, pol, shifts, k)
            rows.append({"test": test, "case": cid, "label": label, "policy": name, "outcome": out,
                         "steps": steps, "stage": stage, "points": len(shifts)})
    return pd.DataFrame(rows)


def rates(g: pd.DataFrame) -> dict:
    bad, noise = g[g.label == "bad"], g[g.label == "noise"]
    return {"regressions_stopped": (bad.outcome == "rolled back").mean(),
            "noise_rolled_back": (noise.outcome == "rolled back").mean(),
            "regressions_stopped_by_5pct": ((bad.outcome == "rolled back") & (bad.stage <= 1)).mean(),
            "regressions_shipped": (bad.outcome == "shipped").mean(),
            "truncated": (g.outcome == "truncated").mean(),
            "minutes_to_ship_noise": 5 * noise[noise.outcome == "shipped"].steps.mean(),
            "median_stop_stage_regressions": float(np.median(bad[bad.outcome == "rolled back"].stage))
            if (bad.outcome == "rolled back").any() else np.nan,
            "n_regressions": bad.case.nunique(), "n_noise": noise.case.nunique()}


def summarise(runs: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(SEED)
    pools = {"pooled (T6, T6b, T8)": runs[runs.test != "T6h"], "held out (T6h)": runs[runs.test == "T6h"]}
    summary, decisions = [], []
    for pool, g in pools.items():
        stop = g.assign(v=(g.outcome == "rolled back").astype(float)).pivot_table(
            index=["test", "case", "label"], columns="policy", values="v", aggfunc="first")
        early = g.assign(v=((g.outcome == "rolled back") & (g.stage <= 1)).astype(float)).pivot_table(
            index=["test", "case", "label"], columns="policy", values="v", aggfunc="first").loc[stop.index]
        strata = {k: v.index for k, v in stop.groupby(level=["test", "label"])}
        pos = [stop.index.get_indexer(ix) for ix in strata.values()]
        draws = [np.concatenate([rng.choice(q, len(q)) for q in pos]) for _ in range(REPS)]
        is_bad = (stop.index.get_level_values("label") == "bad")
        for p, gp in g.groupby("policy"):
            summary.append({"pool": pool, "policy": p, **rates(gp)})

        def boot(p):
            x = stop[p].to_numpy()
            return np.array([(x[d][is_bad[d]].mean(), x[d][~is_bad[d]].mean()) for d in draws])
        def boot_early(p):  # descriptive, not in the verdict: regressions stopped at 1% or 5%
            x = early[p].to_numpy()
            return np.array([x[d][is_bad[d]].mean() for d in draws])
        bs, be = boot("SARSOP"), boot_early("SARSOP")
        s_rates = rates(g[g.policy == "SARSOP"])
        for p in ("SPRT", "CUSUM", "Belief threshold"):
            br, r = boot(p), rates(g[g.policy == p])
            d_lo, d_hi = np.quantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
            f_lo, f_hi = np.quantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
            dd = s_rates["regressions_stopped"] - r["regressions_stopped"]
            df = s_rates["noise_rolled_back"] - r["noise_rolled_back"]
            e_lo, e_hi = np.quantile(be - boot_early(p), [0.025, 0.975])
            de = s_rates["regressions_stopped_by_5pct"] - r["regressions_stopped_by_5pct"]
            decisions.append({"pool": pool, "rule": p, "stopped_diff": dd, "stopped_diff_lo": d_lo,
                              "stopped_diff_hi": d_hi, "noise_rolled_back_diff": df, "noise_diff_lo": f_lo,
                              "noise_diff_hi": f_hi, "verdict": _verdict(d_lo, d_hi, f_lo, f_hi, dd, df),
                              "stopped_by_5pct_diff": de, "by_5pct_lo": e_lo, "by_5pct_hi": e_hi})
    return pd.DataFrame(summary), pd.DataFrame(decisions)


def main() -> None:
    if not (FROM_CHANGE and os.environ.get("CANARY_SYMBOLS") == "9"):
        raise SystemExit("set CANARY_SYMBOLS=9 and CANARY_REPLAY_FROM_CHANGE=1 (D90, D96 setting)")
    pre = "staged_labeled_check" if CHECK else "staged_labeled"
    runs = pd.read_csv(CAL_RESULTS / f"{pre}_runs.csv") if "--summarise-only" in sys.argv else run()
    runs.to_csv(CAL_RESULTS / f"{pre}_runs.csv", index=False)
    s, d = summarise(runs)
    s.to_csv(CAL_RESULTS / f"{pre}_summary.csv", index=False, float_format="%.4g")
    d.to_csv(CAL_RESULTS / f"{pre}_decisions.csv", index=False, float_format="%.4g")
    pd.set_option("display.width", 250)
    print(runs.groupby(["test", "label"]).case.nunique().unstack())
    print(s.round(3).to_string())
    print(d.round(3).to_string())


if __name__ == "__main__":
    main()
