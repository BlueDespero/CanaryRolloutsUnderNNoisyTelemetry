"""D110 (post hoc): staged canary rollouts on the labeled real changes.

The D96 replays of labeled real changes (Mozilla T6, T6b, held-out T6h; Rust T8) hold one
stage, so they test detection, not a canary rollout. Here each case drives a simulated
rollout through the main model's stages: step t reads the case's t-th real point after the
code change (shift = sign x ln(value / baseline median), D96 baselines) plus the stage's
per-request noise sigma / sqrt(n_k) * z. Plan fixed in docs/decisions.md (D110) before the run.

Policies (latency only as in D71, settings from simulation), in the blocks of Table tab:per1000
(D110b, 7 Dec, the student's choice to match Table tab:realnoise): the 9-symbol set (SARSOP with
the first look, D104; the tuned SPRT and CUSUM; the belief threshold with the first look), the
16-symbol set (SARSOP, CUSUM, SPRT) and the rules on the raw numbers (CUSUM, SPRT; the Argo gate
reads only errors, which these data lack). The 9-symbol block is unchanged from D110.

    CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions CANARY_SYMBOLS=9 \
        CANARY_REPLAY_FROM_CHANGE=1 uv run python scripts/staged_labeled.py

Writes <CAL_RESULTS>/staged_labeled_{runs,summary,decisions}.csv (results/iter5r_s9_change).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import latency_only as lo  # noqa: E402
import series_tests as st  # noqa: E402
from fair_tests import _verdict, main_solution  # noqa: E402
from first_look import FirstLook, Looked  # noqa: E402
from run_iter2 import CAL_RESULTS, FROM_CHANGE, MAIN, realistic_params  # noqa: E402
from staged_real_noise import _setting  # noqa: E402

from canary import experiment as ex  # noqa: E402
from canary.models import canary as cm  # noqa: E402
from canary.models import observation as obs  # noqa: E402
from canary.models.latency_only import latency_map, latency_only  # noqa: E402
from canary.policies import CusumPolicy, SprtPolicy, terminal_index  # noqa: E402
from scipy import stats  # noqa: E402
from scipy.special import logsumexp  # noqa: E402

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


class _LatencyRatio:
    """SPRT/CUSUM evidence from the raw latency shift alone (these data have no error counts)."""

    def reset(self, model) -> None:
        super().reset(model)
        self.tel = None

    def see_telemetry(self, telemetry) -> None:
        self.tel = telemetry

    def log_ratio(self, action: int, observation: int) -> float:
        if self.tel is None:
            return super().log_ratio(action, observation)
        tel, t = self.params.telemetry, self.tel
        self.tel = None
        se = tel.latency_se(tel.n_requests(self.params.stages[self.stage]))
        ll = stats.norm.logpdf(t.latency_shift, tel.delta, se)
        bad = [cm.HEALTH.index("regression"), cm.HEALTH.index("critical")]
        with np.errstate(divide="ignore"):
            lw = np.log(self.bad_weights)
        return float(logsumexp(ll[bad] + lw) - ll[cm.HEALTH.index("healthy")])


@dataclass
class LatencySprt(_LatencyRatio, SprtPolicy):
    params: cm.CanaryParams | None = None


@dataclass
class LatencyCusum(_LatencyRatio, CusumPolicy):
    params: cm.CanaryParams | None = None


def full_solution() -> ex.Solution:
    """The main solution as solved (SARSOP on the 16-symbol set in ``sarsop``), whatever CANARY_SYMBOLS says."""
    return ex._solve_scenario_cached(realistic_params(**dict(MAIN, drift=DRIFT)), n_tune=200)


def policies(sol):
    """(block, name, policy, (model, params, symbol index, raw)) for each row; sol is the 9-symbol view."""
    lat9, idx9 = latency_only(sol.model)[0], latency_map(tuple(sol.model.observations))[1]
    full = full_solution()
    p16 = full.sarsop_params
    lat16, idx16 = latency_only(full.sarsop_model)[0], latency_map(tuple(full.sarsop_model.observations))[1]
    sar9 = lo.sarsop_latency(DRIFT)["policy"]
    os.environ.pop("CANARY_SYMBOLS")  # lo.sarsop_latency reads main_solution, which follows the switch
    try:
        sar16 = lo.sarsop_latency(DRIFT)["policy"]
    finally:
        os.environ["CANARY_SYMBOLS"] = "9"
    fl = pd.read_csv(ROOT / "results" / "iter5r" / "first_look_main.csv")
    theta = float(fl.policy[fl.policy.str.startswith("Belief")].iloc[0].split("theta=")[1].split(")")[0])
    b7 = next(p for _, p in ex.configurations(ex.GRID["B7 belief-threshold"]) if p.theta == theta)
    c = json.loads((ROOT / "results" / "iter5r" / "cusum_tuned.json").read_text())[f"{DRIFT:g}"]
    sym = pd.read_csv(ROOT / "results" / "iter5r" / "rules_tuned_symbols.csv")
    sym = sym[np.isclose(sym.main_drift, DRIFT) & sym.symbols.str.startswith("16")].set_index("family")
    raw = pd.read_csv(ROOT / "results" / "iter5r" / "frontier_headline.csv")
    raw = raw[np.isclose(raw.main_drift, DRIFT) & (raw.rules_read == "raw numbers")
              & (raw.sarsop == "SARSOP, tuned symbols")].set_index("rule")
    c16, s16 = _setting(sym.loc["CUSUM", "setting"]), _setting(sym.loc["SPRT", "setting"])
    craw, sraw = (_setting(raw.loc[f"{f} (best return)", "rule_setting"]) for f in ("CUSUM", "SPRT"))
    k9, k16, kraw = (lat9, sol.params, idx9, False), (lat16, p16, idx16, False), (lat9, sol.params, idx9, True)
    return [("9", "SARSOP", FirstLook(sar9, name="SARSOP, first look"), k9),
            ("9", "SPRT", sol.tuned["B6 SPRT"], k9),
            ("9", "CUSUM", CusumPolicy(h=c["h"], bake=int(c["bake"]), clear=c["clear"], name=c["name"]), k9),
            ("9", "Belief threshold", Looked(b7), k9),
            ("16", "SARSOP", FirstLook(sar16, name="SARSOP 16, first look"), k16),
            ("16", "SPRT", SprtPolicy(**s16, name=sym.loc["SPRT", "setting"]), k16),
            ("16", "CUSUM", CusumPolicy(**c16, name=sym.loc["CUSUM", "setting"]), k16),
            ("raw", "SPRT", LatencySprt(**sraw, name="raw SPRT, latency", params=sol.params), kraw),
            ("raw", "CUSUM", LatencyCusum(**craw, name="raw CUSUM, latency", params=sol.params), kraw)]


def episode(model, params, index, policy, shifts: np.ndarray, key: int, raw: bool = False):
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
        if raw:
            policy.see_telemetry(obs.Telemetry(n, 0, shift))
        policy.observe(a, sym)
        s = s_next
    return "truncated", len(shifts), s % C


def run() -> pd.DataFrame:
    sol = main_solution(DRIFT)
    pols = policies(sol)
    cases = [(t, *c) for t, f in TESTS.items() for c in mozilla_cases(f)] + [("T8", *c) for c in rust_cases()]
    rows = []
    if CHECK:  # code check: the model's own latency (tau * z, plus a mild bug's shift for regressions)
        tel = sol.params.telemetry
        cases = [(t, c, lab, tel.delta[1] * (lab == "bad")
                  + tel.latency_drift * np.random.default_rng((SEED + 1, k)).standard_normal(len(x)))
                 for k, (t, c, lab, x) in enumerate(cases)]
    for k, (test, cid, label, shifts) in enumerate(cases):
        for block, name, pol, (model, params, index, raw) in pols:
            out, steps, stage = episode(model, params, index, pol, shifts, k, raw)
            rows.append({"test": test, "case": cid, "label": label, "block": block, "policy": name,
                         "outcome": out, "steps": steps, "stage": stage, "points": len(shifts)})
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
        g = g.assign(bp=g.block.astype(str) + "|" + g.policy)
        stop = g.assign(v=(g.outcome == "rolled back").astype(float)).pivot_table(
            index=["test", "case", "label"], columns="bp", values="v", aggfunc="first")
        early = g.assign(v=((g.outcome == "rolled back") & (g.stage <= 1)).astype(float)).pivot_table(
            index=["test", "case", "label"], columns="bp", values="v", aggfunc="first").loc[stop.index]
        strata = {k: v.index for k, v in stop.groupby(level=["test", "label"])}
        pos = [stop.index.get_indexer(ix) for ix in strata.values()]
        draws = [np.concatenate([rng.choice(q, len(q)) for q in pos]) for _ in range(REPS)]
        is_bad = (stop.index.get_level_values("label") == "bad")
        for (b, p), gp in g.groupby(["block", "policy"]):
            summary.append({"pool": pool, "block": b, "policy": p, **rates(gp)})

        def boot(p):
            x = stop[p].to_numpy()
            return np.array([(x[d][is_bad[d]].mean(), x[d][~is_bad[d]].mean()) for d in draws])
        def boot_early(p):  # descriptive, not in the verdict: regressions stopped at 1% or 5%
            x = early[p].to_numpy()
            return np.array([x[d][is_bad[d]].mean() for d in draws])
        for block, ref, rules in (("9", "9|SARSOP", ("SPRT", "CUSUM", "Belief threshold")),
                                  ("16", "16|SARSOP", ("SPRT", "CUSUM")), ("raw", "16|SARSOP", ("SPRT", "CUSUM"))):
          bs, be = boot(ref), boot_early(ref)
          s_rates = rates(g[g.bp == ref])
          for p in rules:
            bp = f"{block}|{p}"
            if bp not in stop.columns:
                continue
            br, r = boot(bp), rates(g[g.bp == bp])
            d_lo, d_hi = np.quantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
            f_lo, f_hi = np.quantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
            dd = s_rates["regressions_stopped"] - r["regressions_stopped"]
            df = s_rates["noise_rolled_back"] - r["noise_rolled_back"]
            e_lo, e_hi = np.quantile(be - boot_early(bp), [0.025, 0.975])
            de = s_rates["regressions_stopped_by_5pct"] - r["regressions_stopped_by_5pct"]
            decisions.append({"pool": pool, "block": block, "rule": p, "stopped_diff": dd, "stopped_diff_lo": d_lo,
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
