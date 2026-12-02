"""Iteration 5 refit of the healthy noise (pre-registered: docs/plans/iteration-5-preregistration.md).

Fits latency drift tau and error wobble s (``canary.noise_fit``) on the FIT data only:

* Wikimedia weeks A+B (canary vs main): the main values;
* IBM Cloud Console quiet days 2024-01-24 and 2024-01-28 (each data centre vs the other
  six, kind SERVER): one estimate per data centre, the source value is their median;
* IPFS gateway logs (no control): tau from cache HITs is an upper bound; s against each
  hour's pooled 5xx rate.

Then builds the scenario values of section 4 (mains, sweep, wrong-model worlds) and writes
results/iter5/noise_fit.json. Test data (Wikimedia weeks C+D, IBM incidents, Firefox,
GitLab) is never read here.

``--adjacent-only`` (decision D58, after the D56 code review; not pre-registered): tau
counts only differences between windows 5 minutes apart, so a difference across a removed
incident window no longer inflates it. Everything else is unchanged; writes
results/iter5r/noise_fit.json (calibration "iter5r").

Usage: uv run python scripts/fit_noise.py [--adjacent-only]   (needs data/wikimedia, data/ibm, data/ipfs)
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from canary import noise_fit as nf
from canary import real_windows as rw

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
OUT = ROOT / "results" / "iter5"
ADJACENT = False  # set by --adjacent-only (D58)
FIT_WEEKS = ("week_a", "week_b")
IBM_QUIET_DAYS = ("2024-01-24", "2024-01-28")
STEP = 300  # seconds per window


def _adjacent(index) -> dict:
    """Keyword arguments for ``latency_drift``: adjacent windows only under --adjacent-only."""
    return {"times": np.asarray(index, float), "step": STEP} if ADJACENT else {}


def wikimedia(week: str) -> dict:
    """tau and s for one Wikimedia week, healthy windows only (main 5xx below its 95th percentile)."""
    f = pd.read_csv(DATA / "wikimedia" / f"{week}.csv", index_col=0).dropna()
    f = f[(f.req_canary > 0) & (f.req_main > 0) & (f.lat_cnt_canary > 0) & (f.lat_cnt_main > 0)]
    main_rate = f.err5_main / f.req_main
    f = f[~rw.mark_incidents(main_rate)]
    diff = np.log(f.lat_sum_canary / f.lat_cnt_canary) - np.log(f.lat_sum_main / f.lat_cnt_main)
    k = f.err5_canary.round()
    return {"source": f"wikimedia_{week}", "windows": int(len(f)),
            "tau": nf.latency_drift(diff, f.lat_cnt_canary, f.lat_cnt_main, **_adjacent(f.index)),
            "s": nf.error_wobble(k, f.req_canary.round(), f.err5_main / f.req_main, floor=rw.RATE_FLOOR),
            "mean_expected_errors": float((f.req_canary * np.maximum(main_rate.loc[f.index], rw.RATE_FLOOR)).mean())}


def ibm() -> list[dict]:
    """One estimate per data centre: that data centre vs the other six pooled, kind SERVER, quiet days."""
    w = pd.read_csv(DATA / "ibm" / "windows.csv")
    w = w[w.kind == "SERVER"]
    day = pd.to_datetime(w.interval_start, unit="s").dt.strftime("%Y-%m-%d")
    w = w[day.isin(IBM_QUIET_DAYS)]
    tot = w.groupby(["interval_start", "location"])[["count", "lat_sum"]].sum()
    err = w[w.status == "5xx"].groupby(["interval_start", "location"])["count"].sum()
    tot["err"] = err.reindex(tot.index).fillna(0)
    tot = tot.reset_index()
    out = []
    for dc in sorted(tot.location.unique()):
        c = tot[tot.location == dc].set_index("interval_start")
        o = tot[tot.location != dc].groupby("interval_start")[["count", "lat_sum", "err"]].sum()
        j = c.join(o.add_suffix("_ctl"), how="inner")
        j = j[(j["count"] > 0) & (j.count_ctl > 0)].sort_index()
        j = j[np.diff(np.r_[j.index[0] - STEP, j.index]) > 0]  # one row per window
        diff = np.log(j.lat_sum / j["count"]) - np.log(j.lat_sum_ctl / j.count_ctl)
        out.append({"source": f"ibm_{dc}", "windows": int(len(j)),
                    "tau": nf.latency_drift(diff, j["count"], j.count_ctl, **_adjacent(j.index)),
                    "s": nf.error_wobble(j.err, j["count"], j.err_ctl / j.count_ctl, floor=rw.RATE_FLOOR),
                    "mean_expected_errors": float((j["count"] * np.maximum(j.err_ctl / j.count_ctl, rw.RATE_FLOOR)).mean())})
    return out


def ipfs() -> dict | None:
    """5-minute windows from the per-minute file; no control (tau is an upper bound)."""
    path = DATA / "ipfs" / "minutes.csv"
    if not path.exists():
        return None
    m = pd.read_csv(path)
    t = pd.to_datetime(m.minute, format="%Y-%m-%dT%H:%M", utc=True)
    secs = (t - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds().astype("int64")  # unit-proof
    m["win"] = secs // STEP * STEP
    w = m.groupby("win")[["n", "n5xx", "hit_n", "hit_logsum"]].sum()
    w = w[(w.n > 0) & (w.hit_n > 0)]
    hour = w.index // 3600
    hour_rate = w.groupby(hour).n5xx.transform("sum") / w.groupby(hour).n.transform("sum")
    # hit_logsum sums log seconds over HITs with a positive time; its mean is the window's mean log latency
    mean_log = w.hit_logsum / w.hit_n
    return {"source": "ipfs", "windows": int(len(w)),
            "tau_upper_bound": nf.latency_drift(mean_log, w.hit_n, **_adjacent(w.index)),
            "s": nf.error_wobble(w.n5xx, w.n, hour_rate, floor=rw.RATE_FLOOR),
            "mean_expected_errors": float((w.n * hour_rate).mean())}


def sweep_values(main: float, candidates: list[float]) -> list[float]:
    """{0, low, high} per section 4: a value within 20% of the main or another value is replaced."""
    c = [v for v in candidates if np.isfinite(v)]
    low, high = (min(c), max(c)) if c else (main / 2, 2 * main)
    near = lambda a, b: abs(a - b) <= 0.2 * max(abs(b), 1e-12)
    if near(low, main):
        low = main / 2
    if near(high, main) or near(high, low):
        high = 2 * main
    return sorted({0.0, round(low, 4), round(high, 4)})


def main() -> None:
    global ADJACENT, OUT
    parser = argparse.ArgumentParser()
    parser.add_argument("--adjacent-only", action="store_true",
                        help="tau from adjacent windows only (D58); writes results/iter5r")
    ADJACENT = parser.parse_args().adjacent_only
    if ADJACENT:
        OUT = ROOT / "results" / "iter5r"
    OUT.mkdir(parents=True, exist_ok=True)
    wiki = [wikimedia(w) for w in FIT_WEEKS]
    ibm_rows = ibm()
    ipfs_row = ipfs()
    tau_main = nf.pooled_rms([r["tau"] for r in wiki], [r["windows"] for r in wiki])
    s_main = nf.pooled_rms([r["s"] for r in wiki], [r["windows"] for r in wiki])
    ibm_tau = float(np.median([r["tau"] for r in ibm_rows]))
    ibm_s = float(np.median([r["s"] for r in ibm_rows]))
    tau_sources = [ibm_tau] + ([ipfs_row["tau_upper_bound"]] if ipfs_row else [])
    s_sources = [ibm_s] + ([ipfs_row["s"]] if ipfs_row else [])
    result = {
        "preregistration": "docs/plans/iteration-5-preregistration.md",
        "tau_estimator": ("adjacent 5-minute windows only (D58, after the D56 code review; not pre-registered)"
                          if ADJACENT else "all consecutive remaining windows (pre-registered)"),
        "p_bad": 0.05,
        "tau_main": round(tau_main, 4), "tau_noisy": round(2 * tau_main, 4), "s_main": round(s_main, 4),
        "sweep": {"drift": sweep_values(tau_main, tau_sources), "error_cv": sweep_values(s_main, s_sources),
                  "silent_share": [0.0, 0.7], "inflight": [0.0, 0.02], "requests": [1e4, 1e5], "p_bad": [0.15]},
        "worlds": {"p_bad": [round(0.05 / 3, 4), 0.10],
                   "drift": [0.0, round(max(0.18, max(tau_sources)), 4)],
                   "error_cv": [0.0, round(2 * s_main, 4)]},
        "sources": {"wikimedia": wiki, "ibm": ibm_rows, "ibm_median": {"tau": ibm_tau, "s": ibm_s},
                    "ipfs": ipfs_row},
    }
    (OUT / "noise_fit.json").write_text(json.dumps(result, indent=2))
    print(json.dumps({k: result[k] for k in ("tau_main", "tau_noisy", "s_main", "sweep", "worlds")}, indent=2))
    print(f"wrote {OUT / 'noise_fit.json'}")


if __name__ == "__main__":
    main()
