"""Decision D74, parts A and C (post hoc, pre-registered in docs/plans/d74-onset-real-pooled-curves.md).

A: onset-aware SARSOP (E1's model, q 0.002 main and 0.0002 check) in each real test's
evidence view:
- latency-only for T6 (corrected), T6b and T8;
- errors-only for T7.

Each test's own segments are replayed, and the result is compared with the tuned rules of
that test's registered run (their rows are reused).

C: matched operating curves on the Mozilla data (T6 corrected and T6b together, fitted
drift), with the policies latency-only:
- SARSOP static and SARSOP onset (q 0.002), each at false-rollback costs 0.01, 0.03, 0.1
  and 0.3;
- every B6 SPRT and B8 CUSUM grid setting.

Subcommands, in order (each resumable; solves are cached in .cache/onset_real/):
- ``solve``: every SARSOP solve, using 4 workers.
- ``replay``: part A, writing results/<cal>/onset_real_{t6,t6b,t7,t8}_runs.csv with their
  _summary and _decisions files. The check hazard uses a ``_qcheck`` prefix.
- ``curves``: part C, writing curves_mozilla_{runs,points,decisions}.csv.

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/onset_real.py
       solve|replay|curves
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

import nightly_crash_test as t7
import numpy as np
import pandas as pd
import perfherder_test as t6
import series_tests as t8
from cusum import GRID as CUSUM_GRID
from cusum import label as cusum_label
from fair_tests import REPS, STAGE, _verdict, main_solution
from latency_only import LatencyReplayer, sarsop_latency
from run_iter2 import CAL_RESULTS, FROM_CHANGE, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary.models import canary as cm
from canary.models import onset as on
from canary.models.latency_only import error_map, error_only, latency_map, latency_only
from canary.policies import AlphaVectorPolicy, CusumPolicy

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "onset_real"
Q_MAIN, Q_CHECK = 0.002, 0.0002  # E1's values (docs/plans/reviewer-batch-preregistration.md)
D0 = MAIN_DRIFTS[0]
COSTS = (0.01, 0.03, 0.1, 0.3)  # false-rollback cost; 0.03 is the headline value
BUDGETS = (0.05, 0.10, 0.15)  # wrong-flag share among noise alerts
SEED_D74 = 74
VIEWS = {"latency": latency_only, "error": error_only}
REGISTERED = {"t6": "latency_only_t6", "t6b": "perfherder_t6b", "t7": "nightly_crash", "t8": "rust"}
VIEW_OF = {"t6": "latency", "t6b": "latency", "t7": "error", "t8": "latency"}


# ----------------------------------------------------------------------------- solutions

def solution(drift: float, cost: float) -> ex.Solution:
    """The headline main scenario at ``drift``; at a cost other than 0.03, a fresh SARSOP-only solve (as D68 step 3)."""
    if cost == 0.03:
        return main_solution(drift)
    return ex.solve_scenario(replace(realistic_params(**dict(MAIN, drift=drift)), false_rollback=cost), n_tune=200,
                             tune_baselines=False)


def _solve(model, key: str) -> dict:
    path = CACHE / f"{hashlib.sha256(key.encode()).hexdigest()[:24]}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    res = ex.solve_sarsop(model, timeout=900.0)
    out = {"policy": res.policy, "lower": res.lower, "upper": res.upper, "converged": res.converged,
           "relative_gap": res.relative_gap}
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


def onset_view(drift: float, q: float, view: str, cost: float = 0.03) -> dict:
    """SARSOP on the onset model seen through ``view`` (latency-only or errors-only)."""
    sp = solution(drift, cost).sarsop_params
    return _solve(VIEWS[view](on.onset_pomdp(sp, q))[0], repr((sp, q, view, "onset-view-v1")))


def static_latency(drift: float, cost: float) -> dict:
    """SARSOP on the latency-only static model (D71's re-solve, at another cost)."""
    sol = solution(drift, cost)
    if cost == 0.03:
        return sarsop_latency(drift)  # the registered T6 correction, already cached
    return _solve(latency_only(sol.sarsop_model)[0], repr((sol.sarsop_params, "latency-only-v1")))


def _job(job):
    kind, args = job
    if kind == "scenario":
        sol = solution(D0, args[0])
        return job, f"scenario cost {args[0]:g}: alphabet {sol.sarsop_params.telemetry.flag_alphas}"
    r = onset_view(*args) if kind == "onset" else static_latency(*args)
    return job, f"[{r['lower']:.5f}, {r['upper']:.5f}], converged {r['converged']}, gap {r['relative_gap']:.2e}"


def cmd_solve() -> None:
    other = [c for c in COSTS if c != 0.03]
    phase1 = [("scenario", (c,)) for c in other]
    phase1 += [("onset", (d, q, v)) for v in VIEWS for d in MAIN_DRIFTS for q in (Q_MAIN, Q_CHECK)]
    phase2 = [("static", (D0, c)) for c in other] + [("onset", (D0, Q_MAIN, "latency", c)) for c in other]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for phase in (phase1, phase2):
            for f in as_completed([pool.submit(_job, j) for j in phase]):
                job, msg = f.result()
                print(f"{job}: {msg}", flush=True)


# ----------------------------------------------------------------------------- replayers

class OnsetViewReplayer(LatencyReplayer):
    """Filters with the onset model in a reduced evidence view (latency-only or errors-only)."""

    def __init__(self, params, stage, q: float, view: str):
        self.q, self.view = q, view
        super().__init__(params, stage)
        mapper = latency_map if view == "latency" else error_map
        self.index = mapper(tuple(cm.canary_pomdp(params).observations))[1]

    def build_model(self, params):
        return VIEWS[self.view](on.onset_pomdp(params, self.q))[0]


def onset_policies(view: str, q: float):
    """Policy function for a test's replay: the onset SARSOP only, named "SARSOP" so the test's summary applies."""

    def fn(drift):
        sol = main_solution(drift)
        pol = AlphaVectorPolicy(onset_view(drift, q, view)["policy"], name="SARSOP")
        return sol, [("SARSOP", "SARSOP", pol, OnsetViewReplayer(sol.sarsop_params, STAGE, q, view))]

    return fn


# ----------------------------------------------------------------------------- part A

def _replay_test(job) -> pd.DataFrame:
    test, q = job
    fn = onset_policies(VIEW_OF[test], q)
    if test in ("t6", "t6b"):
        t6.DATA = t6.DATA.parent / test  # t6 = the registered T6 data, t6b = D72's suites
        runs, _ = t6.replay_all(fn)
    elif test == "t7":
        segs = t7.segments()
        runs = pd.DataFrame([r for d in MAIN_DRIFTS for r in t7.replay(segs, d, fn(d)[1])])
    else:
        runs, _ = t8.replay("t8", fn)
    return runs.assign(hazard=q)


def cmd_replay() -> None:
    jobs = [(t, q) for t in REGISTERED for q in (Q_MAIN, Q_CHECK)]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        futs = {pool.submit(_replay_test, j): j for j in jobs}
        for f in as_completed(futs):
            test, q = futs[f]
            onset = f.result()
            reg = pd.read_csv(CAL_RESULTS / f"{REGISTERED[test]}_runs.csv")
            runs = pd.concat([onset, reg[reg.policy != "SARSOP"]], ignore_index=True)
            prefix = f"onset_real_{test}" + ("" if q == Q_MAIN else "_qcheck")
            runs.to_csv(CAL_RESULTS / f"{prefix}_runs.csv", index=False, float_format="%.6g")
            print(f"\n=== {prefix} (onset SARSOP, q {q:g}, {VIEW_OF[test]} view) ===", flush=True)
            t6.summarise(runs, prefix)


# ----------------------------------------------------------------------------- part C

def mozilla_segments(drift: float) -> list:
    sol = main_solution(drift)
    n = int(sol.params.telemetry.n_requests(sol.params.stages[STAGE]))
    rate = sol.params.telemetry.error_rate[0]
    segs = []
    for test in ("t6", "t6b"):
        d = t6.DATA.parent / test
        for s in json.loads((d / "summaries.json").read_text())["kept"]:
            path = d / "series" / f"{s['summary_id']}.json"
            got = t6.segment(s, json.loads(path.read_text()), n, rate) if path.exists() else None
            if got is not None:
                segs.append((f"{test}-{s['summary_id']}", s["label"], s["push_timestamp"], *got))
    return segs


def curve_policies() -> list:
    out = []
    for c in () if FROM_CHANGE else COSTS:  # D96: only the rule grids feed the held-out figure
        sp = solution(D0, c).sarsop_params
        out.append((f"SARSOP static (false rollback {c:g})", "SARSOP static",
                    AlphaVectorPolicy(static_latency(D0, c)["policy"]), LatencyReplayer(sp, STAGE)))
        out.append((f"SARSOP onset q {Q_MAIN:g} (false rollback {c:g})", "SARSOP onset",
                    AlphaVectorPolicy(onset_view(D0, Q_MAIN, "latency", c)["policy"]),
                    OnsetViewReplayer(sp, STAGE, Q_MAIN, "latency")))
    base = LatencyReplayer(main_solution(D0).params, STAGE)
    out += [(p.name, "SPRT", p, base) for _, p in ex.configurations(ex.GRID["B6 SPRT"])]
    out += [(cusum_label(h, b, c), "CUSUM", CusumPolicy(h=h, bake=b, clear=c, name=cusum_label(h, b, c)), base)
            for h, b, c in itertools.product(*CUSUM_GRID.values())]
    return out


def _replay_curve(i: int) -> list[dict]:
    name, family, pol, rep = curve_policies()[i]
    rows = []
    for sid, label, t0, w, pre in mozilla_segments(D0):
        idx = rep.run(pol, w)
        t_alarm = None if idx is None else (w.time.iloc[0] if idx < 0 else w.time.iloc[idx])
        rows.append({"policy": name, "family": family, "summary_id": sid, "label": label,
                     "flagged_after": t_alarm is not None and t_alarm >= t0,
                     "false_alarm": t_alarm is not None and t_alarm < t0})
    return rows


def cmd_curves() -> None:
    out = CAL_RESULTS / "curves_mozilla_runs.csv"
    done = pd.read_csv(out) if out.exists() else pd.DataFrame()
    names = [p[0] for p in curve_policies()]
    todo = [i for i, n in enumerate(names) if not len(done) or n not in set(done.policy)]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for f in as_completed([pool.submit(_replay_curve, i) for i in todo]):
            rows = f.result()
            done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True)
            done.to_csv(out, index=False)  # checkpoint after each policy
            print(f"curves: {rows[0]['policy']} done", flush=True)
    curves_summary(done)


def curves_summary(runs: pd.DataFrame) -> None:
    flag = runs.pivot_table(index="summary_id", columns="policy", values="flagged_after", aggfunc="first").astype(float)
    labels = runs.drop_duplicates("summary_id").set_index("summary_id").label
    ids = {lab: labels[labels == lab].index.to_numpy() for lab in ("bad", "noise")}
    points = pd.DataFrame([{"policy": p, "family": g.family.iloc[0], "detected_share": flag.loc[ids["bad"], p].mean(),
                            "wrong_flag_share": flag.loc[ids["noise"], p].mean()}
                           for p, g in runs.groupby("policy")])
    points.to_csv(CAL_RESULTS / "curves_mozilla_points.csv", index=False, float_format="%.4g")
    rng = np.random.default_rng(SEED_D74)
    draws = [{lab: rng.choice(v, len(v)) for lab, v in ids.items()} for _ in range(REPS)]

    def boot(p):
        return np.array([(flag.loc[d["bad"], p].mean(), flag.loc[d["noise"], p].mean()) for d in draws])

    rows = []
    for budget in BUDGETS:
        ok = points[points.wrong_flag_share <= budget + 1e-12]
        best = {fam: (ok[ok.family == fam].sort_values(["detected_share", "wrong_flag_share"],
                                                        ascending=[False, True]).iloc[0]
                      if (ok.family == fam).any() else None)
                for fam in ("SARSOP static", "SARSOP onset", "SPRT", "CUSUM")}
        for sfam, rfam in itertools.product(("SARSOP static", "SARSOP onset"), ("SPRT", "CUSUM")):
            s, r = best[sfam], best[rfam]
            row = {"budget": budget, "sarsop_family": sfam, "rule_family": rfam,
                   "sarsop": None if s is None else s.policy, "rule": None if r is None else r.policy}
            for who, x in (("sarsop", s), ("rule", r)):
                row[f"{who}_detected"] = np.nan if x is None else x.detected_share
                row[f"{who}_wrong"] = np.nan if x is None else x.wrong_flag_share
            if s is None or r is None:
                row["verdict"] = "no setting within the budget"
            else:
                bs, br = boot(s.policy), boot(r.policy)
                d_lo, d_hi = np.quantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
                f_lo, f_hi = np.quantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
                row.update(detected_diff_lo=d_lo, detected_diff_hi=d_hi, wrong_diff_lo=f_lo, wrong_diff_hi=f_hi,
                           verdict=_verdict(d_lo, d_hi, f_lo, f_hi, s.detected_share - r.detected_share,
                                            s.wrong_flag_share - r.wrong_flag_share))
            rows.append(row)
            print(f"wrong flags <= {budget:.0%}: {row['sarsop']} {row['sarsop_detected']:.3f}/{row['sarsop_wrong']:.3f}"
                  f" vs {row['rule']} {row['rule_detected']:.3f}/{row['rule_wrong']:.3f}: {row['verdict']}", flush=True)
    pd.DataFrame(rows).to_csv(CAL_RESULTS / "curves_mozilla_decisions.csv", index=False, float_format="%.4g")


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    commands = {"solve": cmd_solve, "replay": cmd_replay, "curves": cmd_curves}
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
