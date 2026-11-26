"""Decision D75 #4 (post hoc, docs/plans/d75-analyses.md): data for the worked-example figure.

**Data:** T6 (registered data, latency-only, fitted drift).

**Cases, by the plan's rule:**
- **Regression:** among T6 regressions that onset SARSOP flags at or after the change and
  static SARSOP does not, the one with the median number of pre-change windows. Ties go to
  the smallest summary id.
- **Noise case:** the same rule among noise cases that onset flags and static does not. If
  there is none, the rule applies among the noise cases that onset flags.

**What is recorded per window**, each stepped as in ``Replayer.run`` until its own alarm:
- the latency shift z;
- static and onset P(bad);
- the tuned SPRT sum and the tuned CUSUM statistic.

Writes results/<cal>/worked_example_{cases.json,traces.csv}; make_figures.py draws them.

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/worked_example.py
"""

from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd
from evidence_audit import segments
from fair_tests import STAGE, main_solution
from latency_only import LatencyReplayer, sarsop_latency
from onset_real import Q_MAIN, OnsetViewReplayer, onset_view
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS

from canary import real_windows as rw
from canary.models import canary as cm
from canary.policies import AlphaVectorPolicy, CusumPolicy, SprtPolicy, _BeliefTracking, p_bad

D0 = MAIN_DRIFTS[0]


def pick(flags: pd.DataFrame, label: str, pre: dict) -> str:
    g = flags[flags.label == label]
    pool = g[g.onset & ~g.static]
    if not len(pool) and label == "noise":
        pool = g[g.onset]
    pool = pool.assign(pre=[pre[c] for c in pool.case]).sort_values(["pre", "sid"])
    med = np.median(pool.pre)
    pool = pool.assign(dist=(pool.pre - med).abs()).sort_values(["dist", "sid"])
    return pool.case.iloc[0]


def step(policy, rep, w: pd.DataFrame) -> tuple[list[float], int | None]:
    """The policy's statistic after each window (P(bad) or its sum) and its alarm index, as ``Replayer.run``."""
    n_bin, r_bin = rw.bins(w)
    params0, model0 = rep.calibrated(int(n_bin[0]), float(r_bin[0]))
    policy.reset(model0)
    if isinstance(policy, _BeliefTracking):
        policy.b = rep.start_belief(params0)
    out = []
    for i, row in enumerate(w.itertuples(index=False)):
        if policy.act(rep.stage) == cm.ROLLBACK:
            return out, i - 1
        params, model = rep.calibrated(int(n_bin[i]), float(r_bin[i]))
        policy.model = model
        o = rep.symbol(params, int(row.errors), float(row.latency_shift))
        a = policy.act(rep.stage)
        if isinstance(policy, _BeliefTracking):
            a = cm.HOLD
        elif isinstance(policy, CusumPolicy):
            if a == cm.PROGRESS:
                policy.seen = 0
            a = cm.HOLD
        elif isinstance(policy, SprtPolicy):
            if a == cm.PROGRESS:
                policy.llr = 0.0
            a = cm.HOLD
        policy.observe(a, o)
        out.append(p_bad(policy.b) if isinstance(policy, _BeliefTracking) else policy.llr)
    return out, (len(w) - 1 if policy.act(rep.stage) == cm.ROLLBACK else None)


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    onset = pd.read_csv(CAL_RESULTS / "onset_real_t6_runs.csv")
    static = pd.read_csv(CAL_RESULTS / "latency_only_t6_runs.csv")
    sel = lambda r: r[np.isclose(r.main_drift, D0) & (r.policy == "SARSOP")].set_index("summary_id")  # noqa: E731
    o, s = sel(onset), sel(static)
    flags = pd.DataFrame({"sid": o.index, "case": [f"t6-{i}" for i in o.index], "label": o.label.to_numpy(),
                          "onset": o.flagged_after.to_numpy(bool), "static": s.flagged_after.reindex(o.index).to_numpy(bool)})
    segs = {sid: (label, t0, w) for sid, label, t0, w in segments("t6", D0)}
    pre = {c: int((segs[c][2].time < segs[c][1]).sum()) for c in flags.case}
    chosen = {"bad": pick(flags, "bad", pre), "noise": pick(flags, "noise", pre)}
    sol = main_solution(D0)
    base = LatencyReplayer(sol.params, STAGE)
    c = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{D0:g}"]
    sprt = sol.tuned["B6 SPRT"]
    pols = {"static P(bad)": (AlphaVectorPolicy(sarsop_latency(D0)["policy"]), LatencyReplayer(sol.sarsop_params, STAGE)),
            "onset P(bad)": (AlphaVectorPolicy(onset_view(D0, Q_MAIN, "latency")["policy"]),
                             OnsetViewReplayer(sol.sarsop_params, STAGE, Q_MAIN, "latency")),
            "SPRT sum": (sprt, base),
            "CUSUM statistic": (CusumPolicy(h=c["h"], bake=c["bake"], clear=c["clear"]), base)}
    rows, meta = [], {}
    for label, case in chosen.items():
        _, t0, w = segs[case]
        n_bin, r_bin = rw.bins(w)
        se = [base.calibrated(int(n), float(r))[0].telemetry for n, r in zip(n_bin, r_bin)]
        z = w.latency_shift.to_numpy() / np.array([t.latency_se(t.n_requests(base.share)) for t in se])
        rel = np.arange(len(w)) - int((w.time < t0).sum())
        alarms = {}
        for name, (pol, rep) in pols.items():
            vals, idx = step(pol, rep, w)
            alarms[name] = None if idx is None else int(rel[max(idx, 0)])
            for i, v in enumerate(vals):
                rows.append({"label": label, "case": case, "series": name, "window": int(rel[i]), "value": v})
        rows += [{"label": label, "case": case, "series": "z", "window": int(rel[i]), "value": float(z[i])}
                 for i in range(len(w))]
        meta[label] = {"case": case, "pre_windows": pre[case], "windows": len(w), "alarm_window": alarms,
                       "sprt_upper": sprt.upper, "cusum_h": c["h"]}
    (CAL_RESULTS / "worked_example_cases.json").write_text(json.dumps(meta, indent=1))
    pd.DataFrame(rows).to_csv(CAL_RESULTS / "worked_example_traces.csv", index=False, float_format="%.6g")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
