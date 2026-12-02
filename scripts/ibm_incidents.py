"""Iteration 5 test T2: do the policies notice IBM Cloud's real incidents? (pre-registered, D54; D55)

Stand-in canary: each of IBM Cloud Console's 7 data centres in turn, against the other six
pooled (kind SERVER, 5-minute windows, ``data/ibm/windows.csv``). For each of the 25 labelled
incidents (``data/ibm/anomaly_windows.csv``, times converted to UTC) and each data centre,
every policy runs with ``canary.replay`` at a fixed 10% stage:

* **preregistered**: from 90 min before the incident's start to 30 min after its end;
  an alarm whose triggering window ended by the start is a false alarm, a later one a
  detection (code review, 18 Nov: alarms are dated by their triggering window);
* **post hoc (D55)**: from the incident's start (a failure present from the first window,
  as in the model).

Policies, from the main scenario's cached solution under the iter5 calibration (tuned in
simulation, never on IBM data): SARSOP, each family's tuned rule, and the documented defaults.
CUSUM (B8, decision D57) is added when ``results/iter5/cusum_tuned.json`` exists (written by
``scripts/cusum.py``); its kind is "tuned (post hoc)", as it was added after T2 was seen.
The quiet days used for the noise fit are never part of these windows.

Writes results/iter5/ibm_incidents_runs.csv (one row per incident x data centre x policy x
variant) and results/iter5/ibm_incidents_summary.csv.
Usage: CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/ibm_incidents.py
"""

from __future__ import annotations

import functools
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS, CALIBRATION, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary import real_windows as rw
from canary import replay
from canary.policies import AlphaVectorPolicy, CusumPolicy

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
OUT = CAL_RESULTS if ITER5_FAMILY else ROOT / "results" / "quick" / "iter5"
STAGE = 2  # 10%: each data centre carries about 1/7 of the traffic
WARMUP, AFTER = 90 * 60, 30 * 60
STEP = 300
# Per-incident checkpoints (gitignored); "v2" = alarm dating after the 18 Nov code review.
CHECKPOINTS = ROOT / ".cache" / "ibm_incidents_v2" / CALIBRATION


def utc(s: str) -> int:
    return int(pd.Timestamp(s).tz_convert("UTC").timestamp())


def frames() -> dict[str, pd.DataFrame]:
    """Per data centre: canary-vs-rest windows in the real_windows layout (all fetched times)."""
    w = pd.read_csv(DATA / "ibm" / "windows.csv")
    w = w[w.kind == "SERVER"]
    tot = w.groupby(["interval_start", "location"])[["count", "lat_sum"]].sum()
    tot["err"] = w[w.status == "5xx"].groupby(["interval_start", "location"])["count"].sum().reindex(tot.index).fillna(0)
    tot = tot.reset_index()
    out = {}
    for dc in sorted(tot.location.unique()):
        c = tot[tot.location == dc].set_index("interval_start")
        o = tot[tot.location != dc].groupby("interval_start")[["count", "lat_sum", "err"]].sum()
        j = c.join(o.add_suffix("_ctl"), how="inner")
        j = j[(j["count"] > 0) & (j.count_ctl > 0) & (j.lat_sum > 0) & (j.lat_sum_ctl > 0)].sort_index()
        out[dc] = pd.DataFrame({
            "time": j.index.astype(np.int64), "requests": j["count"].round().astype(np.int64).to_numpy(),
            "errors": j.err.round().astype(np.int64).to_numpy(),
            "latency_shift": (np.log(j.lat_sum / j["count"]) - np.log(j.lat_sum_ctl / j.count_ctl)).to_numpy(),
            "baseline_rate": np.maximum((j.err_ctl / j.count_ctl).to_numpy(), rw.RATE_FLOOR),
            "incident": False})
    return out


def policies(drift: float):
    """(name, kind, policy, replayer params) for the main scenario with latency drift ``drift``."""
    params = realistic_params(**dict(MAIN, drift=drift))
    sol = ex.solve_scenario(params, n_tune=200)
    out = [("SARSOP", "SARSOP", AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"), sol.sarsop_params)]
    out += [(pol.name, "tuned", pol, sol.params) for pol in sol.tuned.values()]
    out += [(pol.name, "default", pol, sol.params) for pol in ex.defaults()]
    cusum = OUT / "cusum_tuned.json"
    if cusum.exists():
        c = json.loads(cusum.read_text())[f"{drift:g}"]
        pol = CusumPolicy(h=c["h"], bake=c["bake"], clear=c["clear"], name=c["name"])
        out.append((pol.name, "tuned (post hoc)", pol, sol.params))
    return out


@functools.lru_cache(maxsize=None)
def _setup(drift: float):
    """Per worker process: data-centre frames, incidents, policies and their replayers."""
    pols = policies(drift)
    return frames(), pd.read_csv(DATA / "ibm" / "anomaly_windows.csv"), pols, {
        id(p): replay.Replayer(p, STAGE) for *_, p in pols}


def replay_incident(drift: float, number: int) -> list[dict]:
    """One incident x every data centre x variant x policy at one main drift.

    An alarm is dated at the end of the window whose evidence triggered it
    (``replay.first_alarm_times``). It is a false alarm if that window ended by the
    incident's start (no incident data seen), and a detection otherwise; every window in a
    segment starts before end + 30 min, so a detection is always within the segment.
    Each incident's rows are checkpointed in ``CHECKPOINTS`` so a restarted run resumes;
    a policy added later (CUSUM) is run alone and appended to the checkpoint.
    """
    ckpt = CHECKPOINTS / f"drift{drift:g}_incident{number}.csv"
    done = pd.read_csv(ckpt).to_dict("records") if ckpt.exists() else []
    dcs, anom, pols, replayers = _setup(drift)
    pols = [p for p in pols if p[0] not in {r["policy"] for r in done}]
    if not pols:
        return done
    a = anom[anom.number == number].iloc[0]
    start, end = utc(a.anomaly_start), utc(a.anomaly_end)
    rows = []
    for dc, f in dcs.items():
        for variant, t0 in (("preregistered", start - WARMUP), ("post hoc: from start", start)):
            seg = f[(f.time >= t0) & (f.time < end + AFTER)].reset_index(drop=True)
            if len(seg) < 2:
                continue
            for name, kind, pol, p in pols:
                idx = replayers[id(p)].run(pol, seg)
                t_alarm = replay.first_alarm_times(seg.time.to_numpy(), idx)
                after = t_alarm is not None and t_alarm > start
                pre = int((seg.time < start).sum())
                observed_pre = pre if t_alarm is None or after else int((seg.time < t_alarm).sum())
                rows.append({
                    "main_drift": drift, "variant": variant, "incident": a.number, "source": a.anomaly_source,
                    "data_centre": dc, "policy": name, "kind": kind, "windows": len(seg),
                    "pre_windows_observed": observed_pre,
                    "alarm_time": t_alarm,
                    "false_alarm": t_alarm is not None and not after,
                    "detected": after,
                    "delay_min": (t_alarm - start) / 60 if after else np.nan})
    rows = done + rows
    CHECKPOINTS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(ckpt.with_suffix(".tmp"), index=False)
    ckpt.with_suffix(".tmp").replace(ckpt)
    print(f"drift {drift:g}, incident {number}: {len(rows)} runs", flush=True)
    return rows


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    numbers = pd.read_csv(DATA / "ibm" / "anomaly_windows.csv").number.tolist()
    tasks = [(d, n) for d in MAIN_DRIFTS for n in numbers]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        parts = list(pool.map(replay_incident, *zip(*tasks)))
    rows = [r for part in parts for r in part]
    runs = pd.DataFrame(rows)
    runs.to_csv(OUT / "ibm_incidents_runs.csv", index=False, float_format="%.6g")
    summary = []
    for (drift, variant, name, kind), g in runs.groupby(["main_drift", "variant", "policy", "kind"]):
        inc = g.groupby("incident").detected.any()
        summary.append({
            "main_drift": drift, "variant": variant, "policy": name, "kind": kind, "runs": len(g),
            "detected_share": g.detected.mean(), "incidents_detected_any_dc": f"{int(inc.sum())}/{len(inc)}",
            "median_delay_min": g.delay_min.median(),
            "false_alarms_per_100_pre_windows": (100 * g.false_alarm.sum() / g.pre_windows_observed.sum()
                                                 if g.pre_windows_observed.sum() else np.nan),
            "false_alarm_runs_share": g.false_alarm.mean()})
    pd.DataFrame(summary).to_csv(OUT / "ibm_incidents_summary.csv", index=False, float_format="%.4g")
    print(pd.DataFrame(summary).to_string())


if __name__ == "__main__":
    main()
