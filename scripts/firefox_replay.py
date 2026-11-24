"""Iteration 5 test T3 (exploratory, no pass/fail): Firefox 151.0 staged-rollout replay (D54).

Data: hourly crash counts per version for 10 days after release (``data/mozilla/``,
crash-stats SuperSearch, all crash types). 151.0 was held at 0% of users (a real bad
release, verified on wiki.mozilla.org); the comparison versions are the major releases
152.0-159.0 (dot releases excluded: different rollout pattern).

There is no public usage count, so crash RATES cannot be computed. As pre-registered, each
hour since release is one window of evidence: the version's crash count against the median
crash count of the comparison versions at the same hour (excluding the version itself). In
the replay's terms the window's healthy expectation is that median: requests = median /
0.001 at a 0.001 baseline rate, errors = the version's crashes, no latency signal. Policies
run with ``canary.replay`` at a fixed 25% stage (Firefox's first rollout step).
Caveat that may decide the outcome: a held-back release reaches fewer users, so its crash
COUNT can be lower even when its crash RATE is higher.

Writes results/iter5/firefox_replay.csv: per version and policy, the first hour flagged.
Usage: CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/firefox_replay.py

``--relabel`` (decision D63, post hoc): Mozilla's channel-meeting notes show that 153.0,
154.0, 155.0 and 158.0 were also held at 25% for crashes or incidents
(reports/data-search-2026-11-24-firefox-labels.md). This variant counts them as bad, and
compares every version with the median of the remaining clean releases (152.0, 156.0,
157.0, 159.0) instead of all eight. It writes firefox_replay_relabel.csv; the
pre-registered output is left as it is.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd
from ibm_incidents import OUT, policies
from run_iter2 import MAIN_DRIFTS

from canary import replay

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
BAD = "151.0"
COMPARISON = tuple(f"{v}.0" for v in range(152, 160))
HELD = ("153.0", "154.0", "155.0", "158.0")  # held at 25% per Mozilla's notes (D63, post hoc)
STAGE = 3  # 25%
RATE = 0.001
HOURS = 240


def counts(version: str) -> np.ndarray:
    c = pd.read_csv(DATA / "mozilla" / f"crashes_{version}.csv").crashes_all.to_numpy(float)[:HOURS]
    return np.pad(c, (0, max(0, HOURS - len(c))), constant_values=np.nan)


def windows(version: str, table: dict[str, np.ndarray], comparison: tuple[str, ...] = COMPARISON) -> pd.DataFrame:
    others = np.vstack([table[v] for v in comparison if v != version])
    m = np.nanmedian(others, axis=0)
    c = table[version]
    ok = np.isfinite(m) & np.isfinite(c) & (m > 0)
    h = np.arange(HOURS)[ok]
    return pd.DataFrame({"time": h * 3600, "hour": h, "requests": np.round(m[ok] / RATE).astype(np.int64),
                         "errors": c[ok].astype(np.int64), "latency_shift": 0.0, "baseline_rate": RATE,
                         "incident": False, "ratio_to_median": c[ok] / m[ok]})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--relabel", action="store_true", help="post-hoc variant: 4 held releases count as bad (D63)")
    args = parser.parse_args()
    bad = {BAD, *HELD} if args.relabel else {BAD}
    comparison = tuple(v for v in COMPARISON if v not in bad)
    OUT.mkdir(parents=True, exist_ok=True)
    table = {v: counts(v) for v in (BAD, *COMPARISON)}
    rows = []
    for drift in MAIN_DRIFTS:
        pols = policies(drift)
        replayers = {id(p): replay.Replayer(p, STAGE) for *_, p in pols}  # one model cache per params
        for version in (BAD, *COMPARISON):
            w = windows(version, table, comparison)
            for name, kind, pol, p in pols:
                idx = replayers[id(p)].run(pol, w.drop(columns=["hour", "ratio_to_median"]))
                # hour flagged = end of the triggering hour; 0 = rolled back before any evidence
                flag = None if idx is None else 0 if idx < 0 else int(w.hour.iloc[idx]) + 1
                rows.append({"main_drift": drift, "version": version, "bad": version in bad, "policy": name,
                             "kind": kind, "hours": len(w),
                             "first_flag_hour": flag,
                             "median_ratio_first_24h": float(np.median(w.ratio_to_median[:24]))})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / ("firefox_replay_relabel.csv" if args.relabel else "firefox_replay.csv"), index=False,
               float_format="%.4g")
    print(out.pivot_table(index=["main_drift", "policy"], columns="version", values="first_flag_hour",
                          aggfunc="first").to_string())


if __name__ == "__main__":
    main()
