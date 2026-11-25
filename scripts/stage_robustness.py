"""Decision D69, E3 (post hoc, pre-registered in docs/plans/reviewer-batch-preregistration.md).

T2 exactly (the headline SARSOP, every tuned rule, the tuned CUSUM and the documented
defaults at the fitted drift; both segment types; fair_tests.py's alarm dating), but at a
fixed 5% stage and a fixed 25% stage instead of 10%.

Subcommands: ``run`` -> results/<cal>/stage_ibm_runs.csv (resumable);
``summary`` -> stage_ibm_summary.csv, stage_ibm_decisions.csv (the D68 rule).
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/stage_robustness.py run|summary
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd
from fair_tests import (
    DATA,
    REPS,
    SEED,
    _rates,
    _replay_policies,
    _verdict,
    main_solution,
)
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS

from canary import experiment as ex
from canary import replay
from canary.policies import AlphaVectorPolicy, CusumPolicy

DRIFT = MAIN_DRIFTS[0]
STAGES = (1, 3)  # indices of the 5% and 25% stages


def policies(stage: int):
    sol = main_solution(DRIFT)
    base = replay.Replayer(sol.params, stage)
    out = [("SARSOP", "SARSOP", AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"),
            replay.Replayer(sol.sarsop_params, stage))]
    out += [(p.name, "tuned", p, base) for p in sol.tuned.values()]
    c = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{DRIFT:g}"]
    out.append((c["name"], "tuned", CusumPolicy(h=c["h"], bake=c["bake"], clear=c["clear"], name=c["name"]), base))
    out += [(p.name, "default", p, base) for p in ex.defaults()]
    return out


def tag(stage: int) -> str:
    return f"E3 stage {main_solution(DRIFT).params.stages[stage]:.0%}"


def _job(args) -> list[dict]:
    stage, number = args
    return _replay_policies(policies(stage), number, tag(stage), DRIFT)


def cmd_run() -> None:
    numbers = pd.read_csv(DATA / "ibm" / "anomaly_windows.csv").number.tolist()
    out = CAL_RESULTS / "stage_ibm_runs.csv"
    done = pd.read_csv(out) if out.exists() else pd.DataFrame()
    seen = set(zip(done.fair_variant, done.incident)) if len(done) else set()
    jobs = [(st, n) for st in STAGES for n in numbers if (tag(st), n) not in seen]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        futs = {pool.submit(_job, j): j for j in jobs}
        for f in as_completed(futs):
            rows = f.result()
            done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True)
            done.to_csv(out, index=False, float_format="%.6g")  # checkpoint after each job
            print(f"{rows[0]['fair_variant']} incident {rows[0]['incident']}: {len(rows)} runs", flush=True)


def cmd_summary() -> None:
    runs = pd.read_csv(CAL_RESULTS / "stage_ibm_runs.csv")
    rng = np.random.default_rng(SEED)
    summary, decisions = [], []
    for (variant, seg), gs in runs.groupby(["fair_variant", "variant"]):
        incidents = gs.incident.unique()
        draws = [rng.choice(incidents, len(incidents)) for _ in range(REPS)]
        by_inc = {p: dict(tuple(gp.groupby("incident"))) for p, gp in gs.groupby("policy")}

        def boot(p, by_inc=by_inc, draws=draws):
            return np.array([_rates(pd.concat([by_inc[p][i] for i in d if i in by_inc[p]])) for d in draws])

        bs = boot("SARSOP")
        det_s, fa_s = _rates(gs[gs.policy == "SARSOP"])
        for p, gp in gs.groupby("policy"):
            det, fa = _rates(gp)
            kind = gp.kind.iloc[0]
            summary.append({"group": variant, "segments": seg, "policy": p, "kind": kind,
                            "detected_share": det, "false_alarms_per_100_calm": fa})
            if kind != "tuned":
                continue
            br = boot(p)
            d_lo, d_hi = np.nanquantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
            f_lo, f_hi = np.nanquantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
            ddet, dfa = det_s - det, fa_s - fa
            if np.isnan(dfa):  # from-start segments: detection only (as D68)
                verdict = "SARSOP better" if d_lo > 0 else "rule better" if d_hi < 0 else "no clear difference"
            else:
                verdict = _verdict(d_lo, d_hi, f_lo, f_hi, ddet, dfa)
            decisions.append({"group": variant, "segments": seg, "rule": p, "detected_diff": ddet,
                              "detected_diff_lo": d_lo, "detected_diff_hi": d_hi, "fa_diff": dfa,
                              "fa_diff_lo": f_lo, "fa_diff_hi": f_hi, "verdict": verdict})
    pd.DataFrame(summary).to_csv(CAL_RESULTS / "stage_ibm_summary.csv", index=False, float_format="%.4g")
    dec = pd.DataFrame(decisions)
    dec.to_csv(CAL_RESULTS / "stage_ibm_decisions.csv", index=False, float_format="%.4g")
    s = pd.DataFrame(summary)
    for (g, seg), d in dec.groupby(["group", "segments"]):
        c = d.verdict.value_counts()
        me = s[(s.group == g) & (s.segments == seg) & (s.policy == "SARSOP")].iloc[0]
        print(f"{g:<14} {seg:<22} SARSOP {me.detected_share:.1%}, {me.false_alarms_per_100_calm:.2f}: better than "
              f"{c.get('SARSOP better', 0)}, rule better {c.get('rule better', 0)}, "
              f"no clear difference {c.get('no clear difference', 0)} (of {len(d)} tuned rules)")


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    commands = {"run": cmd_run, "summary": cmd_summary}
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
