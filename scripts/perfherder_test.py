"""Decision D70, T6 (post hoc, pre-registered in docs/plans/t6-perfherder-preregistration.md).

Real labelled before/after test on Mozilla Perfherder alerts (data from
``scripts/perfherder_fetch.py``):
- Positives are summaries that were backed out or fixed (real regressions).
- Negatives are summaries judged invalid (alerts on noise).

Mapping (fixed in the plan):
- One window = one push (the mean of its replicates).
- The baseline is the median of all values from 72 h to 24 h before the alert push.
- latency_shift = ln(window / baseline), or ln(baseline / window) when higher is better.
- The replay runs from 24 h before to 48 h after the alert push, at the fixed 10% stage.
- Requests are neutral, with the expected healthy error count.
- Series with under 5 baseline values or under 5 pushes after the alert are dropped and
  counted.

Measures:
- detection: the share of positives rolled back at or after the alert push;
- wrong flags: the same share among negatives;
- false alarms: rollbacks before the alert push, per 100 calm windows.
The D68 rule is applied to detection and wrong flags, with a bootstrap over summaries
within each class.

Writes results/<cal>/perfherder_runs.csv, perfherder_summary.csv, perfherder_decisions.csv.
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/perfherder_test.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from fair_tests import REPS, SEED, STAGE, _verdict
from kayenta_benchmark import policies
from run_iter2 import CAL_RESULTS, FROM_CHANGE, MAIN_DRIFTS

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data")) / "perfherder" / os.environ.get("PERFHERDER_SET", "t6")
H = 3600


def segment(s: dict, points: list, n: int, rate: float) -> tuple[pd.DataFrame, int] | None:
    """The replay windows (one per push) and the number of pushes before the alert, or None if dropped."""
    p = pd.DataFrame(points, columns=["t", "push_id", "value"])
    p = p[p.value > 0]
    t0 = s["push_timestamp"]
    base = p[(p.t >= t0 - 72 * H) & (p.t < t0 - 24 * H)].value
    start = t0 if FROM_CHANGE else t0 - 24 * H  # D96: a canary starts at the change
    seg = p[(p.t >= start) & (p.t <= t0 + 48 * H)].groupby(["t", "push_id"], as_index=False).value.mean()
    seg = seg.sort_values("t").reset_index(drop=True)
    if len(base) < 5 or (seg.t >= t0).sum() < 5:
        return None
    ratio = seg.value / base.median()
    shift = np.log(ratio) if s["lower_is_better"] else -np.log(ratio)
    w = pd.DataFrame({"time": seg.t.astype(float), "requests": n, "errors": round(n * rate),
                      "latency_shift": shift, "baseline_rate": rate})
    return w, int((seg.t < t0).sum())


def replay_all(policy_fn=policies) -> tuple[pd.DataFrame, dict]:
    """Every policy of ``policy_fn(drift)`` over every usable summary, at both drifts."""
    index = json.loads((DATA / "summaries.json").read_text())
    rows, dropped = [], {}
    for drift in MAIN_DRIFTS:
        sol, pols = policy_fn(drift)
        n = int(sol.params.telemetry.n_requests(sol.params.stages[STAGE]))
        rate = sol.params.telemetry.error_rate[0]
        segs = []
        for s in index["kept"]:
            path = DATA / "series" / f"{s['summary_id']}.json"
            got = segment(s, json.loads(path.read_text()), n, rate) if path.exists() else None
            if got is None:
                dropped[s["label"]] = dropped.get(s["label"], 0) + (drift == MAIN_DRIFTS[0])
                continue
            segs.append((s, *got))
        for name, kind, pol, rep in pols:
            for s, w, pre in segs:
                idx = rep.run(pol, w)
                t_alarm = None if idx is None else (w.time.iloc[0] if idx < 0 else w.time.iloc[idx])
                after = t_alarm is not None and t_alarm >= s["push_timestamp"]
                observed_pre = pre if t_alarm is None or after else int((w.time < t_alarm).sum())
                rows.append({"main_drift": drift, "policy": name, "kind": kind, "summary_id": s["summary_id"],
                             "framework": s["framework"], "label": s["label"], "windows": len(w),
                             "pre_windows_observed": observed_pre, "false_alarm": t_alarm is not None and not after,
                             "flagged_after": after,
                             "delay_h": (t_alarm - s["push_timestamp"]) / H if after else np.nan})
    return pd.DataFrame(rows), dropped


def summarise(runs: pd.DataFrame, prefix: str) -> None:
    """Rates, bootstrap and the D68 rule; writes results/<cal>/<prefix>_summary.csv and _decisions.csv."""

    def rates(g):
        bad, noise = g[g.label == "bad"], g[g.label == "noise"]
        pre = g.pre_windows_observed.sum()
        return (bad.flagged_after.mean(), noise.flagged_after.mean(),
                100 * g.false_alarm.sum() / pre if pre else np.nan)

    rng = np.random.default_rng(SEED)
    summary, decisions = [], []
    for drift, g in runs.groupby("main_drift"):
        ids = {lab: g[g.label == lab].summary_id.unique() for lab in ("bad", "noise")}
        draws = [{lab: rng.choice(v, len(v)) for lab, v in ids.items()} for _ in range(REPS)]
        flag = g.pivot_table(index="summary_id", columns="policy", values="flagged_after", aggfunc="first").astype(float)

        def boot(p, flag=flag, draws=draws):
            return np.array([(flag.loc[d["bad"], p].mean(), flag.loc[d["noise"], p].mean()) for d in draws])

        for p, gp in g.groupby("policy"):
            det, wrong, fa = rates(gp)
            summary.append({"main_drift": drift, "policy": p, "kind": gp.kind.iloc[0], "detected_share": det,
                            "wrong_flag_share": wrong, "false_alarms_per_100_calm": fa,
                            "median_delay_h_bad": gp[gp.label == "bad"].delay_h.median()})
        bs = boot("SARSOP")
        det_s, wrong_s, _ = rates(g[g.policy == "SARSOP"])
        for p, gp in g.groupby("policy"):
            if gp.kind.iloc[0] != "tuned":
                continue
            br = boot(p)
            d_lo, d_hi = np.quantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
            f_lo, f_hi = np.quantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
            det, wrong, _ = rates(gp)
            decisions.append({"main_drift": drift, "rule": p, "detected_diff": det_s - det, "detected_diff_lo": d_lo,
                              "detected_diff_hi": d_hi, "wrong_flag_diff": wrong_s - wrong, "wrong_flag_diff_lo": f_lo,
                              "wrong_flag_diff_hi": f_hi,
                              "verdict": _verdict(d_lo, d_hi, f_lo, f_hi, det_s - det, wrong_s - wrong)})
    s = pd.DataFrame(summary)
    s.to_csv(CAL_RESULTS / f"{prefix}_summary.csv", index=False, float_format="%.4g")
    dec = pd.DataFrame(decisions)
    dec.to_csv(CAL_RESULTS / f"{prefix}_decisions.csv", index=False, float_format="%.4g")
    for drift in MAIN_DRIFTS:
        print(f"\ndrift {drift:g}")
        for _, r in s[s.main_drift == drift].sort_values("detected_share", ascending=False).iterrows():
            print(f"  {r.policy[:60]:<60} regressions flagged {r.detected_share:6.1%}  noise alerts flagged "
                  f"{r.wrong_flag_share:6.1%}  false alarms/100 calm {r.false_alarms_per_100_calm:5.2f}  "
                  f"median delay {r.median_delay_h_bad:5.1f} h")
        c = dec[dec.main_drift == drift].verdict.value_counts()
        print(f"  SARSOP better than {c.get('SARSOP better', 0)}, rule better {c.get('rule better', 0)}, "
              f"no clear difference {c.get('no clear difference', 0)} (of {len(dec[dec.main_drift == drift])} tuned rules)")


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    runs, dropped = replay_all()
    runs.to_csv(CAL_RESULTS / "perfherder_runs.csv", index=False, float_format="%.6g")
    print(f"summaries used: {runs.drop_duplicates('summary_id').label.value_counts().to_dict()}; "
          f"dropped (too few baseline values or pushes after): {dropped}")
    summarise(runs, "perfherder")


if __name__ == "__main__":
    main()
