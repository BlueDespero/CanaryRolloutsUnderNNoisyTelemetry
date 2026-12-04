"""Decision D73: replay T8 (Rust compiler) and T9 (Chromium), pre-registered in
docs/plans/t8-t9-rust-chromium-preregistration.md.

Both are before/after series around a labelled change (real regression or noise),
replayed exactly like T6b. One window is one commit or revision point, the evidence is
latency-only (D71), the stage is a fixed 10%, and the D68 rule is applied to detection and
wrong flags.

T8 (data from scripts/rust_perf_fetch.py):
- shift = ln(wall-time / baseline);
- baseline = the median over commits -40 to -11;
- replay = commits -10 to +25;
- dropped: under 15 baseline commits or under 10 after.

T9 (data from scripts/chromium_fetch.py):
- shift = ln(value / baseline), with its sign set by the alert's direction;
- baseline = the median of the points more than 10 before the alert;
- replay = from 10 points before to 30 after;
- dropped: failed series, under 15 baseline points or under 10 after.

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/series_tests.py t8|t9
Writes results/<cal>/{rust,chromium}_runs.csv, _summary.csv, _decisions.csv.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import perfherder_test as t6
from fair_tests import STAGE
from perfherder_t6b import all_policies
from run_iter2 import CAL_RESULTS, FROM_CHANGE, MAIN_DRIFTS

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))


def windows(values: list[float], change: int, base_from: int, base_to: int, before: int, after: int, sign: float,
            n: int, rate: float):
    """(windows, calm windows before the change) or None if too short; ``change`` indexes the first changed point."""
    v = np.asarray(values, dtype=float)
    base = v[max(0, change + base_from):max(0, change + base_to + 1)]
    base = base[np.isfinite(base) & (base > 0)]
    if FROM_CHANGE:  # D96: a canary starts at the change
        before = 0
    lo, hi = max(0, change - before), min(len(v), change + after + 1)
    seg = v[lo:hi]
    if len(base) < 15 or hi - change < 10 or not np.all(np.isfinite(seg) & (seg > 0)):
        return None
    shift = sign * np.log(seg / np.median(base))
    w = pd.DataFrame({"time": np.arange(lo, hi, dtype=float), "requests": n, "errors": round(n * rate),
                      "latency_shift": shift, "baseline_rate": rate})
    return w, change - lo


def cases_t8():
    d = DATA / "rust_t8"
    for key, c in json.loads((d / "cases.json").read_text()).items():
        p = d / "series" / f"{key}.json"
        s = json.loads(p.read_text()) if p.exists() else {"error": "no series"}
        if "error" in s:
            yield key, c["label"], "rust", None, None
            continue
        yield key, c["label"], "rust", s["points"], (s["end_index"], -40, -11, 10, 25, 1.0)


def cases_t9():
    d = DATA / "chromium_t9"
    for a in json.loads((d / "index.json").read_text()):
        p = d / "series" / f"{a['id']}.json"
        if not a.get("series_ok") or not p.exists():
            yield a["id"], "bad" if a["class"] == "bug" else "noise", "chromium", None, None
            continue
        pts = json.loads(p.read_text())
        revs = [r for r, _ in pts]
        change = next((i for i, r in enumerate(revs) if r >= a["start_revision"]), len(revs))
        mb, ma = a.get("median_before"), a.get("median_after")
        sign = 1.0 if (mb is None or ma is None or ma >= mb) else -1.0  # the regression's direction
        yield a["id"], "bad" if a["class"] == "bug" else "noise", "chromium", [v for _, v in pts], \
            (change, -10**6, -11, 10, 30, sign)


def replay(which: str, policy_fn=all_policies) -> tuple[pd.DataFrame, dict]:
    """Every policy of ``policy_fn(drift)`` over every usable T8 or T9 case, at both drifts."""
    cases = list(cases_t8() if which == "t8" else cases_t9())
    rows, dropped = [], {}
    for drift in MAIN_DRIFTS:
        sol, pols = policy_fn(drift)
        n = int(sol.params.telemetry.n_requests(sol.params.stages[STAGE]))
        rate = sol.params.telemetry.error_rate[0]
        segs = []
        for key, label, source, values, spec in cases:
            got = None if values is None else windows(values, spec[0], spec[1], spec[2], spec[3], spec[4], spec[5],
                                                      n, rate)
            if got is None:
                if drift == MAIN_DRIFTS[0]:
                    dropped[label] = dropped.get(label, 0) + 1
                continue
            segs.append((key, label, source, *got))
        for name, kind, pol, rep in pols:
            for key, label, source, w, pre in segs:
                idx = rep.run(pol, w)
                t_alarm = None if idx is None else (w.time.iloc[0] if idx < 0 else w.time.iloc[idx])
                t0 = w.time.iloc[pre]
                after = t_alarm is not None and t_alarm >= t0
                rows.append({"main_drift": drift, "policy": name, "kind": kind, "summary_id": key, "framework": source,
                             "label": label, "windows": len(w),
                             "pre_windows_observed": pre if t_alarm is None or after else int((w.time < t_alarm).sum()),
                             "false_alarm": t_alarm is not None and not after, "flagged_after": after,
                             "delay_h": (t_alarm - t0) if after else np.nan})  # in windows (commits/points), not hours
    return pd.DataFrame(rows), dropped


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else ""
    if which not in ("t8", "t9") or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=... series_tests.py t8|t9")
    sys.stdout.reconfigure(line_buffering=True)
    prefix = {"t8": "rust", "t9": "chromium"}[which]
    runs, dropped = replay(which)
    runs.to_csv(CAL_RESULTS / f"{prefix}_runs.csv", index=False, float_format="%.6g")
    used = runs[runs.main_drift == MAIN_DRIFTS[0]].drop_duplicates("summary_id").label.value_counts().to_dict()
    print(f"{prefix}: used {used}; dropped {dropped} (delays below are in windows, not hours)")
    t6.summarise(runs, prefix)


if __name__ == "__main__":
    main()
