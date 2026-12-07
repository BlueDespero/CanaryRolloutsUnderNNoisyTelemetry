"""D109 (post hoc): staged rollouts on real canary latency noise.

Every real-data test in the paper has one stage, so the staged decision is tested only in
simulation. Here a simulated rollout (the main model's stages, bugs and error model) reads
*real* latency noise: Wikimedia mw-web canary-minus-main log latency, one real 5-minute
window per step, in time order. Plan fixed in docs/decisions.md (D109) before the run:

* one rollout per start window with 24 hours (288 windows) of history in the same week;
  step t reads the week's window start + t; a rollout that outlives the week is truncated;
* latency shift = delta_h + (L[start + t] - b) + sigma / sqrt(n_k) * z, with b the median of L
  over the 24 hours before the start (``--no-baseline``: b = 0, the sensitivity run);
* errors from the simulator's error model (Binomial with the fitted wobble);
* the nine policies of Table tab:per1000 with their simulator-tuned settings, unchanged;
* common random numbers: z, the error draws and the window depend only on (start, health, step);
* 95% intervals from a cluster bootstrap over start days (overlapping rollouts share windows).

``--check`` replaces the real series by the model's own drift (tau * z, b = 0): the numbers
must then agree with Table tab:per1000 within simulation error (a test of this code).

    CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/staged_real_noise.py [--check] [--no-baseline]

Writes results/iter5r/staged_real_noise{,_check,_no_baseline}.csv (one row per weeks x policy).
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from first_look import FirstLook, Looked  # noqa: E402
from run_iter2 import CAL_RESULTS, MAIN, realistic_params  # noqa: E402

from canary import experiment as ex  # noqa: E402
from canary import real_windows as rw  # noqa: E402
from canary.models import canary as cm  # noqa: E402
from canary.models import observation as obs  # noqa: E402
from canary.policies import CusumPolicy, SprtPolicy, terminal_index  # noqa: E402
from canary.rawfilter import RawCusum, RawSprt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
DRIFT, HISTORY, SEED, REPS, SEED_BOOT = 0.0344, 288, 109, 2000, 1109
WEEKS = {"held-out weeks C+D": ("week_c", "week_d"), "fit weeks A+B": ("week_a", "week_b")}
BAD_PER_UNIT = 17640.0  # score unit -> bad requests per release
BAD_PER_MIN100 = 60.0  # outage-minutes per 100 releases -> bad requests per release


@cache
def solution() -> ex.Solution:
    return ex.solve_scenario(realistic_params(**dict(MAIN, drift=DRIFT)), n_tune=200)


def _setting(text: str) -> dict:
    """'B8 CUSUM (h=4, bake 1, clear 0.25)' or 'B6 SPRT (alpha=0.001, beta=0.95)' -> keyword arguments."""
    kv = dict(re.findall(r"(\w+)[= ]([\d.e-]+)", text.split("(", 1)[1]))
    return {k: (int(float(v)) if k == "bake" else float(v)) for k, v in kv.items()}


def policies() -> list[tuple[str, str, object]]:
    """(block, label, policy) for the nine rows of Table tab:per1000, with their committed settings."""
    sol = solution()
    fl = pd.read_csv(CAL_RESULTS / "first_look_main.csv")
    theta = float(re.search(r"theta=([\d.]+)", fl.policy[fl.policy.str.startswith("Belief")].iloc[0]).group(1))
    b7 = next(p for _, p in ex.configurations(ex.GRID["B7 belief-threshold"]) if p.theta == theta)
    import json
    cus9 = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{DRIFT:g}"]
    sym = pd.read_csv(CAL_RESULTS / "rules_tuned_symbols.csv")
    sym = sym[np.isclose(sym.main_drift, DRIFT) & sym.symbols.str.startswith("16")].set_index("family")
    raw = pd.read_csv(CAL_RESULTS / "frontier_headline.csv")
    raw = raw[np.isclose(raw.main_drift, DRIFT) & (raw.rules_read == "raw numbers")
              & (raw.sarsop == "SARSOP, tuned symbols")].set_index("rule")
    c16, s16 = _setting(sym.loc["CUSUM", "setting"]), _setting(sym.loc["SPRT", "setting"])
    craw, sraw = _setting(raw.loc["CUSUM (best return)", "rule_setting"]), _setting(raw.loc["SPRT (best return)", "rule_setting"])
    return [
        ("9", "Belief threshold", Looked(b7)),
        ("9", "CUSUM", CusumPolicy(h=cus9["h"], bake=int(cus9["bake"]), clear=cus9["clear"], name=cus9["name"])),
        ("9", "SPRT", sol.tuned["B6 SPRT"]),
        ("9", "SARSOP", FirstLook(sol.fixed.policy, name="SARSOP 9, first look")),
        ("16", "CUSUM", CusumPolicy(**c16, name=sym.loc["CUSUM", "setting"])),
        ("16", "SPRT", SprtPolicy(**s16, name=sym.loc["SPRT", "setting"])),
        ("16", "SARSOP", FirstLook(sol.sarsop.policy, name="SARSOP 16, first look")),
        ("raw", "CUSUM", RawCusum(**craw, name="raw CUSUM", params=sol.params)),
        ("raw", "SPRT", RawSprt(**sraw, name="raw SPRT", params=sol.params)),
        ("raw", "Argo gate", sol.tuned["Argo static"]),
    ]


def week_series(week: str) -> tuple[np.ndarray, np.ndarray]:
    """The week's real latency shifts L and window times, in time order."""
    w = rw.wikimedia_windows(pd.read_csv(DATA / "wikimedia" / f"{week}.csv", index_col=0))
    w = w.sort_values("time")
    return w.latency_shift.to_numpy(float), w.time.to_numpy(np.int64)


def episode(model, params, world, policy, health: int, start: int, L: np.ndarray, base: float,
            check: bool) -> tuple[float, str, int, float, int]:
    """One rollout reading real window start + t at step t. Mirrors ``simulate.run_episode``."""
    C = cm.n_stages(params)
    done, back = cm.done_stage(params), cm.rolled_back_stage(params)
    R, T, harm_of, gamma = model.R, model.T, cm.harm_table(world), model.gamma
    tel = world.telemetry
    policy.reset(model)
    s = cm.state_index(params, health, 0)
    total, harm = 0.0, 0.0
    for t in range(len(L) - start):
        stage = s % C
        a = policy.act(stage)
        total += gamma**t * R[s, a]
        harm += harm_of[s, a]
        s_next = int(np.argmax(T[a, s]))
        nxt = s_next % C
        if nxt in (done, back):
            policy.observe(a, terminal_index(model))
            return total, ("complete" if nxt == done else "rollback"), t + 1, harm, stage
        rng = np.random.default_rng((SEED, health, start, t))
        u_err = rng.random()
        z_rate, z_drift, z_lat = rng.standard_normal(3)
        share = params.stages[nxt]
        n = tel.n_requests(share)
        rate = min(tel.error_rate[health] * np.exp(-tel.error_rate_cv**2 / 2 + tel.error_rate_cv * z_rate), 1.0)
        errors = obs.binom_ppf(u_err, n, rate)
        noise = tel.latency_drift * z_drift if check else L[start + t] - base
        shift = float(tel.delta[health] + noise + tel.sigma_log / np.sqrt(n) * z_lat)
        policy.see_telemetry(obs.Telemetry(n, errors, shift))
        policy.observe(a, obs.classify(params.telemetry, share, errors, shift))
        s = s_next
    return total, "truncated", len(L) - start, harm, s % C


def job(args) -> pd.DataFrame:
    i, check, baseline = args
    sol = solution()
    block, label, pol = policies()[i]
    model, params = (sol.sarsop_model, sol.sarsop_params) if block == "16" else (sol.model, sol.params)
    rows = []
    for weeks, names in WEEKS.items():
        for week in names:
            L, times = week_series(week)
            for start in range(HISTORY, len(L)):
                base = float(np.median(L[start - HISTORY:start])) if baseline and not check else 0.0
                day = f"{week}:{int(times[start] // 86400)}"
                for h in range(len(cm.HEALTH)):
                    ret, outcome, steps, harm, stage = episode(model, params, sol.params, pol, h, start, L, base, check)
                    rows.append((weeks, block, label, h, week, start, day, ret, outcome, steps, harm, stage))
    print(f"done {block:>3} {label}", flush=True)
    return pd.DataFrame(rows, columns=["weeks", "block", "policy", "health", "week", "start", "day", "ret",
                                       "outcome", "steps", "harm", "stage"])


FIELDS = ("ret", "harm", "rollback", "complete", "truncated", "steps", "early", "steps_complete")


def day_sums(g: pd.DataFrame, days: np.ndarray) -> dict[str, np.ndarray]:
    """Per (health, day) episode counts and sums of each field, shape (health, day)."""
    x = g.assign(rollback=g.outcome == "rollback", complete=g.outcome == "complete",
                 truncated=g.outcome == "truncated",
                 early=(g.outcome == "rollback") & (g.stage <= 1),  # stopped at the 1% or 5% stage
                 steps_complete=g.steps * (g.outcome == "complete"))
    agg = x.groupby(["health", "day"])[list(FIELDS)].agg(["sum", "count"])
    idx = pd.MultiIndex.from_product([range(len(cm.HEALTH)), days])
    agg = agg.reindex(idx, fill_value=0)
    shape = (len(cm.HEALTH), len(days))
    out = {f: agg[(f, "sum")].to_numpy(float).reshape(shape) for f in FIELDS}
    out["n"] = agg[("ret", "count")].to_numpy(float).reshape(shape)
    return out


def metrics(d: dict[str, np.ndarray], prior, w: np.ndarray) -> dict:
    """Prior-weighted metrics from day sums; ``w`` is each day's bootstrap weight."""
    n = d["n"] @ w
    if (n == 0).any():
        return {}
    m = {f: (d[f] @ w) / n for f in FIELDS}
    out = {}
    for h, name in enumerate(cm.HEALTH):
        out[f"{name}_rolled_back"] = m["rollback"][h]
        out[f"{name}_shipped"] = m["complete"][h]
        out[f"{name}_truncated"] = m["truncated"][h]
    out["minutes_to_ship"] = 5 * m["steps"][0]
    reg = cm.HEALTH.index("regression")
    out["regression_stopped"] = m["rollback"][reg]
    out["regression_stopped_by_5pct"] = m["early"][reg]
    # as Table tab:realverdict: minutes over the healthy releases that ship (D110b alignment, 7 Dec)
    out["minutes_to_ship_shipped"] = 5 * m["steps_complete"][0] / m["complete"][0] if m["complete"][0] else np.nan
    out["score_bad_per_release"] = float(np.dot(prior, m["ret"])) * BAD_PER_UNIT
    out["bad_requests_per_release"] = 100 * float(np.dot(prior, m["harm"])) * BAD_PER_MIN100
    return out


def summarise(eps: pd.DataFrame, prior) -> pd.DataFrame:
    rng = np.random.default_rng(SEED_BOOT)
    prior = np.asarray(prior, float)
    rows = []
    for weeks, e in eps.groupby("weeks", sort=False):
        days = np.array(sorted(e.day.unique()))
        draws = rng.multinomial(len(days), np.full(len(days), 1 / len(days)), size=REPS).astype(float)
        sums = {k: day_sums(g, days) for k, g in e.groupby(["block", "policy"], sort=False)}
        one = np.ones(len(days))
        for (block, label), d in sums.items():
            ref = sums[("16" if block == "raw" else block, "SARSOP")]  # raw rules vs SARSOP on 16 (as in the table)
            point, ref_point = metrics(d, prior, one), metrics(ref, prior, one)
            boot = [(metrics(d, prior, w), metrics(ref, prior, w)) for w in draws]
            boot = [(b, r) for b, r in boot if b and r]
            row = {"weeks": weeks, "block": block, "policy": label, "days": len(days),
                   "rollouts_per_health": int(d["n"][0].sum()), **point}
            for k in ("healthy_rolled_back", "regression_shipped", "minutes_to_ship", "bad_requests_per_release",
                      "score_bad_per_release"):
                row[f"{k}_lo"], row[f"{k}_hi"] = np.percentile([b[k] for b, _ in boot], [2.5, 97.5])
            gap = [r["score_bad_per_release"] - b["score_bad_per_release"] for b, r in boot]
            row["sarsop_minus_policy"] = ref_point["score_bad_per_release"] - point["score_bad_per_release"]
            row["sarsop_minus_policy_lo"], row["sarsop_minus_policy_hi"] = np.percentile(gap, [2.5, 97.5])
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="model drift instead of real latency (code check)")
    ap.add_argument("--no-baseline", action="store_true", help="sensitivity: no pre-deployment offset removal")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--summarise-only", action="store_true", help="reuse the cached episodes")
    a = ap.parse_args()
    suffix = "_check" if a.check else "_no_baseline" if a.no_baseline else ""
    cached = ROOT / ".cache" / f"staged_real_noise{suffix}_episodes.csv.gz"
    if a.summarise_only:
        eps = pd.read_csv(cached, dtype={"block": str})
    else:
        solution()  # solve or load once before forking
        n = len(policies())
        with ProcessPoolExecutor(a.workers) as pool:
            eps = pd.concat(pool.map(job, [(i, a.check, not a.no_baseline) for i in range(n)]))
        cached.parent.mkdir(exist_ok=True)
        eps.to_csv(cached, index=False)
    t = summarise(eps, solution().params.prior)
    out = CAL_RESULTS / f"staged_real_noise{suffix}.csv"
    t.to_csv(out, index=False, float_format="%.6g")
    pd.set_option("display.width", 250)
    cols = ["weeks", "block", "policy", "healthy_rolled_back", "regression_shipped", "critical_shipped",
            "minutes_to_ship", "bad_requests_per_release", "score_bad_per_release", "sarsop_minus_policy",
            "sarsop_minus_policy_lo", "sarsop_minus_policy_hi", "healthy_truncated"]
    print(t[cols].round(4).to_string())
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
