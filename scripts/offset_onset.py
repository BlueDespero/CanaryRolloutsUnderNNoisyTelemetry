"""Decision D75 #3 (post hoc, docs/plans/d75-analyses.md): offset and onset in one model.

The model is D61's hidden canary latency offset {0, +5.3%} (prior 50/50, static) plus E1's
onset transition (q 0.002 per window, offset kept). It has 56 states: the plan said 112,
but the onset adds transitions, not states. It is solved on each headline main scenario's
tuned alphabet.

**Gate:** the trial solve at the fitted drift has a 3,600 s limit. It must reach a relative
gap of 1% or less, or #3 stops and is reported as not completed.

Subcommands:
- ``trial``: the gated solve at drift 0.0344.
- ``solve``: drift 0.0688, only after a passed trial.
- ``ibm``: T2's replay (as E1) at both drifts.
- ``summary``: the D68 rule against the same tuned rules (V0 rows), and the offset+onset
  minus onset-only differences.

Outputs:
- results/<cal>/offset_onset_{ibm_runs,summary,decisions}.csv;
- results/<cal>/offset_onset_log.txt (stdout).

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/offset_onset.py
       trial|solve|ibm|summary
"""

from __future__ import annotations

import argparse
import hashlib
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from cache_io import atomic_write, tag
from fair_tests import (
    DATA,
    REPS,
    SEED,
    STAGE,
    OffsetReplayer,
    _rates,
    _replay_policies,
    _verdict,
    main_solution,
)
from offset_model import OFFSET_PRIOR, OFFSETS
from run_iter2 import CAL_RESULTS, CALIBRATION, MAIN_DRIFTS

from canary import experiment as ex
from canary.models import onset as on
from canary.policies import AlphaVectorPolicy

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "offset_onset"
Q = 0.002
TRIAL_TIMEOUT, GATE = 3600.0, 0.01
NAME = "SARSOP-offset-onset"


def solved(drift: float) -> dict:
    sp = main_solution(drift).sarsop_params
    key = hashlib.sha256(repr((sp, Q, OFFSETS, OFFSET_PRIOR, "offset-onset-v1")).encode()).hexdigest()[:24]
    path = CACHE / f"{key}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    res = ex.solve_sarsop(on.onset_offset_pomdp(sp, Q, OFFSETS, OFFSET_PRIOR), timeout=TRIAL_TIMEOUT)
    out = {"policy": res.policy, "lower": res.lower, "upper": res.upper, "converged": res.converged,
           "relative_gap": res.relative_gap}
    atomic_write(path, out)
    return out


def gate_passed() -> bool:
    r = solved(MAIN_DRIFTS[0])
    return bool(r["converged"] or r["relative_gap"] <= GATE)


def cmd_trial() -> None:
    r = solved(MAIN_DRIFTS[0])
    print(f"trial, drift {MAIN_DRIFTS[0]:g}: [{r['lower']:.5f}, {r['upper']:.5f}], converged {r['converged']}, "
          f"relative gap {r['relative_gap']:.2e}; gate (gap <= {GATE:.0%}) "
          f"{'passed' if gate_passed() else 'FAILED: #3 stops'}")


def cmd_solve() -> None:
    if not gate_passed():
        raise SystemExit("the trial did not pass the gate; #3 is reported as not completed")
    r = solved(MAIN_DRIFTS[1])
    print(f"drift {MAIN_DRIFTS[1]:g}: [{r['lower']:.5f}, {r['upper']:.5f}], converged {r['converged']}, "
          f"relative gap {r['relative_gap']:.2e}")


class OffsetOnsetReplayer(OffsetReplayer):
    """D61's replayer (same 56 states and start belief) with the onset transition added."""

    def build_model(self, params):
        return on.onset_offset_pomdp(params, Q, OFFSETS, OFFSET_PRIOR)


def _replay(job) -> list[dict]:
    """One incident at one drift, checkpointed (each takes 3-5 minutes with ~36,000 alpha vectors)."""
    drift, number = job
    alphas = solved(drift)["policy"]
    done = CACHE / "ibm_runs" / f"{CALIBRATION}_{drift:g}_{number}_{tag(alphas, 'v1')}.pkl"
    if done.exists():
        return pickle.loads(done.read_bytes())
    sp = main_solution(drift).sarsop_params
    pol = AlphaVectorPolicy(alphas, name=NAME)
    rows = _replay_policies([(NAME, "SARSOP", pol, OffsetOnsetReplayer(sp, STAGE))], number, "D75 offset+onset", drift)
    atomic_write(done, rows)
    return rows


def cmd_ibm() -> None:
    if not gate_passed():
        raise SystemExit("the trial did not pass the gate; #3 is reported as not completed")
    numbers = pd.read_csv(DATA / "ibm" / "anomaly_windows.csv").number.tolist()
    jobs = [(d, n) for d in MAIN_DRIFTS for n in numbers]
    rows = []
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for f in as_completed([pool.submit(_replay, j) for j in jobs]):
            rows += f.result()
            print(f"{len(rows)} rows so far", flush=True)
    rows = pd.DataFrame(rows).sort_values(["main_drift", "incident", "data_centre", "variant"], kind="stable")
    rows.to_csv(CAL_RESULTS / "offset_onset_ibm_runs.csv", index=False, float_format="%.6g")  # sorted: stable files
    print(f"{len(rows)} runs written", flush=True)


def cmd_summary() -> None:
    runs = pd.read_csv(CAL_RESULTS / "offset_onset_ibm_runs.csv")
    v0 = pd.read_csv(CAL_RESULTS / "ibm_incidents_runs.csv")
    onset = pd.read_csv(CAL_RESULTS / "onset_ibm_runs.csv")
    onset = onset[onset.fair_variant == f"E1 headline q {Q:g}"]
    rng = np.random.default_rng(SEED)
    summary, decisions = [], []
    for drift in MAIN_DRIFTS:
        g = pd.concat([runs[np.isclose(runs.main_drift, drift)],
                       v0[np.isclose(v0.main_drift, drift) & (v0.policy != "SARSOP")],
                       onset[np.isclose(onset.main_drift, drift)].assign(kind="onset only")])
        for seg, gs in g.groupby("variant"):
            incidents = gs.incident.unique()
            draws = [rng.choice(incidents, len(incidents)) for _ in range(REPS)]
            by_inc = {p: dict(tuple(gp.groupby("incident"))) for p, gp in gs.groupby("policy")}

            def boot(p, by_inc=by_inc, draws=draws):
                return np.array([_rates(pd.concat([by_inc[p][i] for i in d if i in by_inc[p]])) for d in draws])

            bs = boot(NAME)
            det_s, fa_s = _rates(gs[gs.policy == NAME])
            for p, gp in gs.groupby("policy"):
                det, fa = _rates(gp)
                kind = str(gp.kind.iloc[0])
                summary.append({"main_drift": drift, "segments": seg, "policy": p, "kind": kind,
                                "detected_share": det, "false_alarms_per_100_calm": fa})
                if not (kind.startswith("tuned") or kind == "onset only"):
                    continue
                br = boot(p)
                d_lo, d_hi = np.nanquantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
                f_lo, f_hi = np.nanquantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
                ddet, dfa = det_s - det, fa_s - fa
                if np.isnan(dfa):
                    verdict = "SARSOP better" if d_lo > 0 else "rule better" if d_hi < 0 else "no clear difference"
                else:
                    verdict = _verdict(d_lo, d_hi, f_lo, f_hi, ddet, dfa)
                decisions.append({"main_drift": drift, "segments": seg, "rule": p, "detected_diff": ddet,
                                  "detected_diff_lo": d_lo, "detected_diff_hi": d_hi, "fa_diff": dfa,
                                  "fa_diff_lo": f_lo, "fa_diff_hi": f_hi, "verdict": verdict})
    s, dec = pd.DataFrame(summary), pd.DataFrame(decisions)
    s.to_csv(CAL_RESULTS / "offset_onset_summary.csv", index=False, float_format="%.4g")
    dec.to_csv(CAL_RESULTS / "offset_onset_decisions.csv", index=False, float_format="%.4g")
    for (drift, seg), g in dec.groupby(["main_drift", "segments"]):
        me = s[(s.main_drift == drift) & (s.segments == seg) & (s.policy == NAME)].iloc[0]
        c = g[g.rule.str.startswith("SARSOP") == False].verdict.value_counts()
        print(f"drift {drift:g} {seg:<22} {NAME} {me.detected_share:.1%}, {me.false_alarms_per_100_calm:.2f}/100 calm: "
              f"better than {c.get('SARSOP better', 0)}, rule better {c.get('rule better', 0)}, "
              f"no clear difference {c.get('no clear difference', 0)}")
        for r in g.itertuples():
            print(f"    vs {r.rule[:50]:<50} detection {r.detected_diff:+.3f} [{r.detected_diff_lo:+.3f}, "
                  f"{r.detected_diff_hi:+.3f}]  false alarms {r.fa_diff:+.2f} [{r.fa_diff_lo:+.2f}, {r.fa_diff_hi:+.2f}]"
                  f"  {r.verdict}")


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    commands = {"trial": cmd_trial, "solve": cmd_solve, "ibm": cmd_ibm, "summary": cmd_summary}
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
