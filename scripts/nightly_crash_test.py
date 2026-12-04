"""Decision D72, T7 (post hoc, pre-registered in docs/plans/t7-nightly-crash-preregistration.md).

Real labelled test on Firefox Nightly crash regressions (data from
``scripts/nightly_crash_fetch.py``).
- **Windows:** each Nightly build is one window. The requests are all crash reports from
  the build's first two UTC days; the errors are the reports with the watched signature.
- **Cases:** the regressing bug's signature, flagged at or after the first bad build
  counts as detected.
- **Controls:** the most frequent other signature, flagged at or after the same time
  counts as a wrong flag.
- **Baseline:** the signature's share over builds from day -7 to day -3.
- **Replay:** from day -3 to day +7, at a fixed 10% stage.
- **Evidence:**
  - SARSOP (re-solved), B7, SPRT and CUSUM read errors only, with the latency channel
    summed out.
  - The other rules get the error counts with latency_shift 0.
- **Inclusion:** cases need at least 20 reports of their signature in the window.

Writes results/<cal>/nightly_crash_runs.csv, _summary.csv, _decisions.csv.
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/nightly_crash_test.py
"""

from __future__ import annotations

import hashlib
import json
import os
import pickle
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import perfherder_test as t6
from fair_tests import STAGE, main_solution
from kayenta_benchmark import policies
from run_iter2 import CAL_RESULTS, FROM_CHANGE, MAIN_DRIFTS

from canary import experiment as ex
from canary import real_windows as rw
from canary import replay
from canary.models import canary as cm
from canary.models.latency_only import error_map, error_only
from canary.policies import AlphaVectorPolicy, BeliefThreshold, CusumPolicy, SprtPolicy

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data")) / "nightly_crash"
CACHE = ROOT / ".cache" / "error_only"
DAY = 86400
# Addendum to the plan (technical, written before the corrected run): the model rebuilds every stage at the
# window's report count, so a build needs at least 10 reports for the 1% stage to see one; smaller builds are
# skipped and counted.
MIN_REPORTS = 10
SKIPPED_BUILDS = [0]


class ErrorReplayer(replay.Replayer):
    """Replays with the latency channel summed out of the model and of each window's symbol."""

    def __init__(self, params, stage):
        super().__init__(params, stage)
        self.index = error_map(tuple(cm.canary_pomdp(params).observations))[1]

    def build_model(self, params):
        return error_only(cm.canary_pomdp(params))[0]

    def symbol(self, params, errors, latency_shift):
        return int(self.index[super().symbol(params, errors, latency_shift)])


def sarsop_errors(drift: float) -> dict:
    sol = main_solution(drift)
    key = hashlib.sha256(repr((sol.sarsop_params, "error-only-v1")).encode()).hexdigest()[:24]
    path = CACHE / f"{key}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    res = ex.solve_sarsop(error_only(sol.sarsop_model)[0], timeout=900.0)
    out = {"policy": res.policy, "lower": res.lower, "upper": res.upper, "converged": res.converged,
           "relative_gap": res.relative_gap}
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


def all_policies(drift: float):
    sol = main_solution(drift)
    base = ErrorReplayer(sol.params, STAGE)
    corrected = [("SARSOP", "SARSOP", AlphaVectorPolicy(sarsop_errors(drift)["policy"], name="SARSOP"),
                  ErrorReplayer(sol.sarsop_params, STAGE))]
    affected = (BeliefThreshold, SprtPolicy)
    corrected += [(p.name, "tuned", p, base) for p in sol.tuned.values() if isinstance(p, affected)]
    c = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{drift:g}"]
    corrected.append((c["name"], "tuned", CusumPolicy(h=c["h"], bake=c["bake"], clear=c["clear"], name=c["name"]),
                      base))
    corrected += [(p.name, "default", p, base) for p in ex.defaults() if isinstance(p, affected)]
    names = {n for n, *_ in corrected}
    _, original = policies(drift)
    return sol, corrected + [p for p in original if p[0] not in names]


def build_time(b: str) -> float:
    return datetime.strptime(b, "%Y%m%d%H%M%S").replace(tzinfo=UTC).timestamp()


def windows(rec: dict, which: str) -> tuple[pd.DataFrame, int, int] | None:
    """(windows, pushes before the first bad build, signature reports in the window) or None if too few builds."""
    tb = build_time(rec["first_bad_build"])
    rows = []
    for b, days in rec["total"].items():
        t = build_time(b)
        if not tb - 7 * DAY <= t <= tb + 7 * DAY:
            continue
        d0 = datetime.fromtimestamp(t, UTC)
        first2 = {f"{d0:%Y-%m-%d}", f"{d0 + timedelta(days=1):%Y-%m-%d}"}
        n = sum(v for d, v in days.items() if d in first2)
        e = sum(v for d, v in rec[which].get(b, {}).items() if d in first2)
        if n >= MIN_REPORTS:
            rows.append((t, n, e))
        else:
            SKIPPED_BUILDS[0] += 1
    df = pd.DataFrame(rows, columns=["time", "requests", "errors"]).sort_values("time").reset_index(drop=True)
    base = df[(df.time >= tb - 7 * DAY) & (df.time < tb - 3 * DAY)]
    seg = df[df.time >= (tb if FROM_CHANGE else tb - 3 * DAY)].reset_index(drop=True)  # D96: start at the change
    if len(base) == 0 or (seg.time >= tb).sum() == 0:
        return None
    rate = max(base.errors.sum() / base.requests.sum(), rw.RATE_FLOOR)
    w = seg.assign(latency_shift=0.0, baseline_rate=rate)
    return w, int((w.time < tb).sum()), int(df.errors.sum())


def segments() -> list:
    """The usable (id, label, first bad build time, windows, calm windows) segments, with the case accounting printed."""
    cases = json.loads((DATA / "cases.json").read_text())
    segs, counts = [], {"cases": len(cases), "no data (retention)": 0, "no first bad build": 0, "under 20 reports": 0,
                        "too few builds": 0}
    for c in cases:
        rec = json.loads((DATA / "series" / f"{c['bug']}.json").read_text())
        if "skipped" in rec:
            counts["no data (retention)"] += 1
            continue
        if not rec["first_bad_build"]:
            counts["no first bad build"] += 1
            continue
        got = windows(rec, "case")
        if got is None:
            counts["too few builds"] += 1
            continue
        if got[2] < 20:
            counts["under 20 reports"] += 1
            continue
        tb = build_time(rec["first_bad_build"])
        segs.append((f"{c['bug']}-case", "bad", tb, got[0], got[1]))
        ctl = windows(rec, "control") if rec["control_signature"] else None
        if ctl is not None:
            segs.append((f"{c['bug']}-control", "noise", tb, ctl[0], ctl[1]))
    print(f"builds skipped (under {MIN_REPORTS} reports in their first two days): {SKIPPED_BUILDS[0]}")
    print(f"case accounting: {counts}; used {sum(1 for s in segs if s[1] == 'bad')} cases and "
          f"{sum(1 for s in segs if s[1] == 'noise')} controls")
    return segs


def replay(segs: list, drift: float, pols) -> list[dict]:
    """Every policy of ``pols`` over every segment at ``drift``."""
    rows = []
    for name, kind, pol, rep in pols:
        for sid, label, tb, w, pre in segs:
            idx = rep.run(pol, w)
            t_alarm = None if idx is None else (w.time.iloc[0] if idx < 0 else w.time.iloc[idx])
            after = t_alarm is not None and t_alarm >= tb
            rows.append({"main_drift": drift, "policy": name, "kind": kind, "summary_id": sid,
                         "framework": "nightly", "label": label, "windows": len(w),
                         "pre_windows_observed": pre if t_alarm is None or after else int((w.time < t_alarm).sum()),
                         "false_alarm": t_alarm is not None and not after, "flagged_after": after,
                         "delay_h": (t_alarm - tb) / 3600 if after else np.nan})
    return rows


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    segs = segments()
    rows = []
    for drift in MAIN_DRIFTS:
        r = sarsop_errors(drift)
        print(f"errors-only SARSOP, drift {drift:g}: [{r['lower']:.5f}, {r['upper']:.5f}], "
              f"relative gap {r['relative_gap']:.2e}")
        _, pols = all_policies(drift)
        rows += replay(segs, drift, pols)
    runs = pd.DataFrame(rows)
    runs.to_csv(CAL_RESULTS / "nightly_crash_runs.csv", index=False, float_format="%.6g")
    t6.summarise(runs, "nightly_crash")


if __name__ == "__main__":
    main()
