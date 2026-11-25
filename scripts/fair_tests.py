"""Decision D68 (post hoc, pre-registered in docs/plans/real-data-fair-tests.md before any run).

Subcommands, run in this order (each resumable; solutions and replays are cached):

* ``solve``: the IBM calibration (tau and s from IBM's quiet days, ``noise_fit.json`` ->
  ``sources.ibm_median``; the other knobs as the iter5r main). SARSOP on a tuned alphabet
  and every rule family tuned in simulation (``experiment.solve_scenario``); CUSUM tuned
  with ``scripts/cusum.py``'s grid and rule; the D61 offset model solved for the headline
  mains and for the IBM calibration (alpha vectors cached in .cache/offset/).
* ``ibm``: replays T2 (``scripts/ibm_incidents.py``'s data, segments and alarm dating)
  for V1 (offset model, headline mains), V2 (IBM calibration: SARSOP and re-tuned rules)
  and V3 (offset model, IBM calibration) -> results/iter5r/fair_tests_ibm_runs.csv.
* ``wiki``: the Wikimedia consistency check (healthy 2-hour segments of weeks C and D)
  -> results/iter5r/fair_tests_wiki.csv.
* ``summary``: detection share and false alarms per 100 calm windows per variant and policy,
  cluster-bootstrap intervals over incidents (2,000 resamples, seed 68), and the decision
  rule of the plan -> results/iter5r/fair_tests_summary.csv, fair_tests_decisions.csv.
* Optional step 3 of the plan, operating curves under the IBM calibration:
  ``curves-solve`` (SARSOP at false-rollback costs 0.01, 0.1 and 0.3; 0.03 is V2's),
  ``curves`` (replays those and every SPRT and CUSUM grid setting ->
  fair_tests_curves_runs.csv) and ``curves-summary`` (each family's best setting at
  0.5, 1 and 2 false alarms per 100 calm windows, same bootstrap and rule ->
  fair_tests_curves_points.csv, fair_tests_curves.csv).

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/fair_tests.py
       solve|ibm|wiki|summary|curves-solve|curves|curves-summary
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

import numpy as np
import pandas as pd
from cusum import GRID as CUSUM_GRID
from cusum import label as cusum_label
from ibm_incidents import AFTER, STAGE, WARMUP, frames, utc
from offset_model import OFFSET_PRIOR, OFFSETS
from run_iter2 import CAL_RESULTS, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary import real_windows as rw
from canary import replay
from canary import simulate as sim
from canary.models import canary as cm
from canary.models import offset as om
from canary.policies import AlphaVectorPolicy, CusumPolicy

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
OFFSET_CACHE = ROOT / ".cache" / "offset"
FIT = json.loads((CAL_RESULTS / "noise_fit.json").read_text())
IBM_KNOBS = dict(MAIN, drift=FIT["sources"]["ibm_median"]["tau"], error_cv=FIT["sources"]["ibm_median"]["s"])
REPS, SEED = 2000, 68
WIKI_SEGMENT = 24  # 2 hours of consecutive healthy 5-minute windows


# ----------------------------------------------------------------------------- solutions

def ibm_solution() -> ex.Solution:
    return ex.solve_scenario(realistic_params(**IBM_KNOBS), n_tune=200)


def main_solution(drift: float) -> ex.Solution:
    return ex.solve_scenario(realistic_params(**dict(MAIN, drift=drift)), n_tune=200)


def offset_policy(sp: cm.CanaryParams):
    """SARSOP alpha vectors of the D61 offset model on ``sp`` (the tuned-alphabet params), cached."""
    key = hashlib.sha256(repr((sp, OFFSETS, OFFSET_PRIOR)).encode()).hexdigest()[:24]
    path = OFFSET_CACHE / f"{key}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    res = ex.solve_sarsop(om.offset_pomdp(sp, OFFSETS, OFFSET_PRIOR), timeout=900.0)
    out = {"policy": res.policy, "lower": res.lower, "upper": res.upper, "converged": res.converged,
           "relative_gap": res.relative_gap}
    OFFSET_CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


def ibm_cusum() -> dict:
    """CUSUM tuned for the IBM calibration with cusum.py's grid and rule (best tuning return)."""
    path = CAL_RESULTS / "fair_tests_cusum_ibm.json"
    if path.exists():
        return json.loads(path.read_text())
    sol = ibm_solution()
    trials = []
    for h, bake, clear in itertools.product(*CUSUM_GRID.values()):
        pol = CusumPolicy(h=h, bake=bake, clear=clear, name=cusum_label(h, bake, clear))
        s = sim.summarise(sim.run(sol.model, sol.params, pol, 200, ex.SEED_TUNE), sol.params.prior)
        trials.append({"h": h, "bake": bake, "clear": clear, "tuning_return": s["return"]})
    best = max(trials, key=lambda t: t["tuning_return"])
    best["name"] = cusum_label(best["h"], best["bake"], best["clear"])
    path.write_text(json.dumps(best, indent=2) + "\n")
    return best


def cmd_solve() -> None:
    sol = ibm_solution()
    print(f"IBM calibration {IBM_KNOBS}: SARSOP [{sol.sarsop.lower:.5f}, {sol.sarsop.upper:.5f}], "
          f"alphabet {sol.sarsop_params.telemetry.alphas}; tuned: {[p.name for p in sol.tuned.values()]}", flush=True)
    print(f"IBM CUSUM: {ibm_cusum()['name']}", flush=True)
    for label, sp in [*((f"headline drift {d:g}", main_solution(d).sarsop_params) for d in MAIN_DRIFTS),
                      ("IBM calibration", sol.sarsop_params)]:
        r = offset_policy(sp)
        print(f"offset model, {label}: [{r['lower']:.5f}, {r['upper']:.5f}], converged {r['converged']}, "
              f"relative gap {r['relative_gap']:.2e}", flush=True)


# ----------------------------------------------------------------------------- IBM replay

class OffsetReplayer(replay.Replayer):
    """The replayer with the D61 offset model as the belief policy's filter."""

    def build_model(self, params):
        return om.offset_pomdp(params, OFFSETS, OFFSET_PRIOR)

    def start_belief(self, params):
        K, b = len(OFFSETS), np.zeros(len(cm.HEALTH) * len(OFFSETS) * cm.n_stages(params))
        for h, k in itertools.product(range(len(cm.HEALTH)), range(K)):
            b[om.state_index(params, h, k, self.stage, K)] = params.prior[h] * OFFSET_PRIOR[k]
        return b


def variant_policies(variant: str, drift: float | None):
    """(policy name, kind, policy, replayer) for one variant (V1: per headline drift; V2, V3: IBM calibration)."""
    if variant == "V1":
        sp = main_solution(drift).sarsop_params
        pol = AlphaVectorPolicy(offset_policy(sp)["policy"], name="SARSOP-offset")
        return [("SARSOP-offset", "SARSOP", pol, OffsetReplayer(sp, STAGE))]
    sol = ibm_solution()
    if variant == "V3":
        pol = AlphaVectorPolicy(offset_policy(sol.sarsop_params)["policy"], name="SARSOP-offset")
        return [("SARSOP-offset", "SARSOP", pol, OffsetReplayer(sol.sarsop_params, STAGE))]
    base = replay.Replayer(sol.params, STAGE)
    out = [("SARSOP", "SARSOP", AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"),
            replay.Replayer(sol.sarsop_params, STAGE))]
    out += [(p.name, "tuned", p, base) for p in sol.tuned.values()]
    c = ibm_cusum()
    out.append((c["name"], "tuned", CusumPolicy(h=c["h"], bake=c["bake"], clear=c["clear"], name=c["name"]), base))
    out += [(p.name, "default", p, base) for p in ex.defaults()]
    return out


def _replay_incident(args) -> list[dict]:
    variant, drift, number = args
    return _replay_policies(variant_policies(variant, drift), number, variant, drift)


def _replay_policies(policies, number, variant, drift) -> list[dict]:
    """Replay (name, kind, policy, replayer) over one incident's segments in every data centre."""
    dcs = frames()
    anom = pd.read_csv(DATA / "ibm" / "anomaly_windows.csv")
    a = anom[anom.number == number].iloc[0]
    start, end = utc(a.anomaly_start), utc(a.anomaly_end)
    rows = []
    for name, kind, pol, rep in policies:
        for dc, f in dcs.items():
            for seg_name, t0 in (("preregistered", start - WARMUP), ("post hoc: from start", start)):
                seg = f[(f.time >= t0) & (f.time < end + AFTER)].reset_index(drop=True)
                if len(seg) < 2:
                    continue
                idx = rep.run(pol, seg)
                t_alarm = replay.first_alarm_times(seg.time.to_numpy(), idx)
                after = t_alarm is not None and t_alarm > start
                pre = int((seg.time < start).sum())
                observed_pre = pre if t_alarm is None or after else int((seg.time < t_alarm).sum())
                rows.append({"fair_variant": variant, "main_drift": drift, "variant": seg_name, "incident": a.number,
                             "data_centre": dc, "policy": name, "kind": kind, "windows": len(seg),
                             "pre_windows_observed": observed_pre, "alarm_time": t_alarm,
                             "false_alarm": t_alarm is not None and not after, "detected": after,
                             "delay_min": (t_alarm - start) / 60 if after else np.nan})
    return rows


def cmd_ibm() -> None:
    numbers = pd.read_csv(DATA / "ibm" / "anomaly_windows.csv").number.tolist()
    jobs = [("V1", d, n) for d in MAIN_DRIFTS for n in numbers] + \
           [(v, None, n) for v in ("V2", "V3") for n in numbers]
    out = CAL_RESULTS / "fair_tests_ibm_runs.csv"
    done = pd.read_csv(out) if out.exists() else pd.DataFrame()
    if len(done):
        seen = set(zip(done.fair_variant, done.main_drift.fillna(-1), done.incident))
        jobs = [j for j in jobs if (j[0], -1 if j[1] is None else j[1], j[2]) not in seen]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for rows in pool.map(_replay_incident, jobs):
            done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True)
            done.to_csv(out, index=False, float_format="%.6g")  # checkpoint after each incident
            print(f"{rows[0]['fair_variant']} drift {rows[0]['main_drift']} incident {rows[0]['incident']}: "
                  f"{len(rows)} runs", flush=True)


# ----------------------------------------------------------------------------- Wikimedia check

def wiki_segments() -> list[pd.DataFrame]:
    segs = []
    for week in ("week_c", "week_d"):
        w = rw.wikimedia_windows(pd.read_csv(DATA / "wikimedia" / f"{week}.csv", index_col=0)).reset_index(drop=True)
        healthy = ~w.incident.to_numpy()
        gap = np.r_[True, np.diff(w.time.to_numpy()) != 300]
        run_id = np.cumsum(gap | ~healthy)  # a new run at every time gap or incident window
        for _, g in w[healthy].groupby(run_id[healthy]):
            for i in range(0, len(g) - WIKI_SEGMENT + 1, WIKI_SEGMENT):
                segs.append(g.iloc[i:i + WIKI_SEGMENT].assign(week=week).reset_index(drop=True))
    return segs


def cmd_wiki() -> None:
    segs = wiki_segments()
    rows = []
    for drift in MAIN_DRIFTS:
        sol = main_solution(drift)
        pols = [("SARSOP (28 states)", AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"),
                 replay.Replayer(sol.sarsop_params, STAGE)),
                ("SARSOP-offset (56 states)", AlphaVectorPolicy(offset_policy(sol.sarsop_params)["policy"]),
                 OffsetReplayer(sol.sarsop_params, STAGE)),
                (sol.tuned["B6 SPRT"].name, sol.tuned["B6 SPRT"], replay.Replayer(sol.params, STAGE))]
        c = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{drift:g}"]
        pols.append((c["name"], CusumPolicy(h=c["h"], bake=c["bake"], clear=c["clear"], name=c["name"]),
                     replay.Replayer(sol.params, STAGE)))
        for name, pol, rep in pols:
            fired = [rep.run(pol, s.drop(columns=["week"])) is not None for s in segs]
            rows.append({"main_drift": drift, "policy": name, "segments": len(segs),
                         "rolled_back": int(np.sum(fired)), "share": float(np.mean(fired))})
            print(f"drift {drift:g}  {name:<45} rolled back in {np.sum(fired)} of {len(segs)} healthy 2-h segments",
                  flush=True)
    pd.DataFrame(rows).to_csv(CAL_RESULTS / "fair_tests_wiki.csv", index=False, float_format="%.4g")


# ----------------------------------------------------------------------------- summary

def _rates(g: pd.DataFrame) -> tuple[float, float]:
    pre = g.pre_windows_observed.sum()
    return g.detected.mean(), (100 * g.false_alarm.sum() / pre if pre else np.nan)


def cmd_summary() -> None:
    fair = pd.read_csv(CAL_RESULTS / "fair_tests_ibm_runs.csv")
    v0 = pd.read_csv(CAL_RESULTS / "ibm_incidents_runs.csv").assign(fair_variant="V0")
    # V1 is compared with V0's rules at the same drift; V2 and V3 with V2's re-tuned rules.
    groups = {f"V0 drift {d:g}": v0[np.isclose(v0.main_drift, d)] for d in MAIN_DRIFTS}
    for d in MAIN_DRIFTS:
        rules = v0[np.isclose(v0.main_drift, d) & (v0.policy != "SARSOP")]
        sar = fair[(fair.fair_variant == "V1") & np.isclose(fair.main_drift, d)]
        groups[f"V1 drift {d:g}"] = pd.concat([sar, rules])
    v2 = fair[fair.fair_variant == "V2"]
    groups["V2 IBM calibration"] = v2
    groups["V3 IBM calibration"] = pd.concat([fair[fair.fair_variant == "V3"], v2[v2.policy != "SARSOP"]])
    rng = np.random.default_rng(SEED)
    summary, decisions = [], []
    for gname, g in groups.items():
        for seg, gs in g.groupby("variant"):
            incidents = gs.incident.unique()
            draws = [rng.choice(incidents, len(incidents)) for _ in range(REPS)]
            by_inc = {p: {i: x for i, x in gp.groupby("incident")} for p, gp in gs.groupby("policy")}

            def boot(p):
                out = []
                for d in draws:
                    parts = [by_inc[p][i] for i in d if i in by_inc[p]]
                    out.append(_rates(pd.concat(parts)))
                return np.array(out)

            sar_name = [p for p in by_inc if p.startswith("SARSOP")][0]
            bs = boot(sar_name)
            det_s, fa_s = _rates(gs[gs.policy == sar_name])
            for p, gp in gs.groupby("policy"):
                det, fa = _rates(gp)
                kind = gp.kind.iloc[0]
                summary.append({"group": gname, "segments": seg, "policy": p, "kind": kind,
                                "detected_share": det, "false_alarms_per_100_calm": fa})
                if kind != "tuned":
                    continue
                br = boot(p)
                dd, dfa = bs[:, 0] - br[:, 0], bs[:, 1] - br[:, 1]
                d_lo, d_hi = np.nanquantile(dd, [0.025, 0.975])
                f_lo, f_hi = np.nanquantile(dfa, [0.025, 0.975])
                ddet, dfap = det_s - det, fa_s - fa
                if np.isnan(dfap):  # segments from the incident start have no calm windows: detection only
                    verdict = ("SARSOP better" if d_lo > 0 else "rule better" if d_hi < 0
                               else "no clear difference")
                elif (d_lo > 0 and dfap <= 0) or (f_hi < 0 and ddet >= 0):
                    verdict = "SARSOP better"
                elif (d_hi < 0 and dfap >= 0) or (f_lo > 0 and ddet <= 0):
                    verdict = "rule better"
                else:
                    verdict = "no clear difference"
                decisions.append({"group": gname, "segments": seg, "sarsop": sar_name, "rule": p,
                                  "detected_diff": ddet, "detected_diff_lo": d_lo, "detected_diff_hi": d_hi,
                                  "fa_diff": dfap, "fa_diff_lo": f_lo, "fa_diff_hi": f_hi, "verdict": verdict})
    pd.DataFrame(summary).to_csv(CAL_RESULTS / "fair_tests_summary.csv", index=False, float_format="%.4g")
    dec = pd.DataFrame(decisions)
    dec.to_csv(CAL_RESULTS / "fair_tests_decisions.csv", index=False, float_format="%.4g")
    for (gname, seg), g in dec.groupby(["group", "segments"]):
        c = g.verdict.value_counts()
        print(f"{gname:<22} {seg:<22} SARSOP better than {c.get('SARSOP better', 0)}, rule better {c.get('rule better', 0)}, "
              f"no clear difference {c.get('no clear difference', 0)} (of {len(g)} tuned rules)")


# ----------------------------------------------------------------------------- step 3: operating curves

CURVE_COSTS = (0.01, 0.03, 0.1, 0.3)  # SARSOP's false-rollback cost; 0.03 is the main value (V2's SARSOP)
BUDGETS = (0.5, 1.0, 2.0)  # false alarms per 100 calm windows


def curve_solution(cost: float) -> ex.Solution:
    """SARSOP (tuned alphabet, no baselines) for the IBM calibration at false-rollback cost ``cost``."""
    if cost == 0.03:
        return ibm_solution()
    return ex.solve_scenario(replace(realistic_params(**IBM_KNOBS), false_rollback=cost), n_tune=200,
                             tune_baselines=False)


def curve_policies():
    """SARSOP at the costs other than 0.03 (V2 already replayed it) and every SPRT and CUSUM setting."""
    out = []
    for cost in CURVE_COSTS:
        if cost != 0.03:
            sol = curve_solution(cost)
            out.append((f"SARSOP (false rollback {cost:g})", "SARSOP", AlphaVectorPolicy(sol.sarsop.policy),
                        replay.Replayer(sol.sarsop_params, STAGE)))
    base = replay.Replayer(ibm_solution().params, STAGE)
    out += [(p.name, "SPRT", p, base) for _, p in ex.configurations(ex.GRID["B6 SPRT"])]
    out += [(cusum_label(h, b, c), "CUSUM", CusumPolicy(h=h, bake=b, clear=c, name=cusum_label(h, b, c)), base)
            for h, b, c in itertools.product(*CUSUM_GRID.values())]
    return out


def cmd_curves_solve() -> None:
    with ProcessPoolExecutor(3) as pool:
        for cost, sol in zip(CURVE_COSTS, pool.map(curve_solution, CURVE_COSTS)):
            print(f"false rollback {cost:g}: SARSOP [{sol.sarsop.lower:.5f}, {sol.sarsop.upper:.5f}], "
                  f"alphabet {sol.sarsop_params.telemetry.flag_alphas}", flush=True)


def _replay_curves(number) -> list[dict]:
    return _replay_policies(curve_policies(), number, "curves", None)


def cmd_curves() -> None:
    numbers = pd.read_csv(DATA / "ibm" / "anomaly_windows.csv").number.tolist()
    out = CAL_RESULTS / "fair_tests_curves_runs.csv"
    done = pd.read_csv(out) if out.exists() else pd.DataFrame()
    if len(done):
        numbers = [n for n in numbers if n not in set(done.incident)]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        futures = {pool.submit(_replay_curves, n): n for n in numbers}
        for fut in as_completed(futures):  # save each incident as soon as it is done (long ones do not block)
            n, rows = futures[fut], fut.result()
            done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True)
            done.to_csv(out, index=False, float_format="%.6g")  # checkpoint after each incident
            print(f"curves incident {n}: {len(rows)} runs", flush=True)


def _verdict(d_lo, d_hi, f_lo, f_hi, ddet, dfa) -> str:
    """The D68 decision rule (SARSOP minus the rule; detection up and false alarms down are good)."""
    if (d_lo > 0 and dfa <= 0) or (f_hi < 0 and ddet >= 0):
        return "SARSOP better"
    if (d_hi < 0 and dfa >= 0) or (f_lo > 0 and ddet <= 0):
        return "rule better"
    return "no clear difference"


def cmd_curves_summary() -> None:
    """Each family's best setting (highest detection) at each false-alarm budget; SARSOP against SPRT and CUSUM."""
    curves = pd.read_csv(CAL_RESULTS / "fair_tests_curves_runs.csv")
    fair = pd.read_csv(CAL_RESULTS / "fair_tests_ibm_runs.csv")
    sar03 = fair[(fair.fair_variant == "V2") & (fair.policy == "SARSOP")].assign(
        policy="SARSOP (false rollback 0.03)", kind="SARSOP")
    g = pd.concat([curves, sar03])
    g = g[g.variant == "preregistered"]
    points = pd.DataFrame([{"family": p_kind, "policy": p, **dict(zip(("detected_share", "false_alarms_per_100_calm"),
                                                                       _rates(gp)))}
                           for (p_kind, p), gp in g.groupby(["kind", "policy"])])
    points.to_csv(CAL_RESULTS / "fair_tests_curves_points.csv", index=False, float_format="%.4g")
    rng = np.random.default_rng(SEED)
    incidents = g.incident.unique()
    draws = [rng.choice(incidents, len(incidents)) for _ in range(REPS)]
    by_inc = {p: dict(tuple(gp.groupby("incident"))) for p, gp in g.groupby("policy")}

    def boot(p):
        return np.array([_rates(pd.concat([by_inc[p][i] for i in d if i in by_inc[p]])) for d in draws])

    rows = []
    for budget in BUDGETS:
        ok = points[points.false_alarms_per_100_calm <= budget]
        best = {fam: (ok[ok.family == fam].sort_values(["detected_share", "false_alarms_per_100_calm"],
                                                        ascending=[False, True]).iloc[0]
                      if (ok.family == fam).any() else None) for fam in ("SARSOP", "SPRT", "CUSUM")}
        for fam in ("SPRT", "CUSUM"):
            s, r = best["SARSOP"], best[fam]
            row = {"budget": budget, "rule_family": fam,
                   "sarsop": None if s is None else s.policy, "rule": None if r is None else r.policy}
            for who, x in (("sarsop", s), ("rule", r)):
                row[f"{who}_detected"] = np.nan if x is None else x.detected_share
                row[f"{who}_fa"] = np.nan if x is None else x.false_alarms_per_100_calm
            if s is None or r is None:
                row["verdict"] = "no setting within the budget"
            else:
                bs, br = boot(s.policy), boot(r.policy)
                d_lo, d_hi = np.nanquantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
                f_lo, f_hi = np.nanquantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
                row.update(detected_diff_lo=d_lo, detected_diff_hi=d_hi, fa_diff_lo=f_lo, fa_diff_hi=f_hi,
                           verdict=_verdict(d_lo, d_hi, f_lo, f_hi, s.detected_share - r.detected_share,
                                            s.false_alarms_per_100_calm - r.false_alarms_per_100_calm))
            rows.append(row)
            print(f"budget {budget:g}: {row['sarsop']} {row['sarsop_detected']:.3f}/{row['sarsop_fa']:.2f} vs "
                  f"{row['rule']} {row['rule_detected']:.3f}/{row['rule_fa']:.2f}: {row['verdict']}", flush=True)
    pd.DataFrame(rows).to_csv(CAL_RESULTS / "fair_tests_curves.csv", index=False, float_format="%.4g")


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    commands = {"solve": cmd_solve, "ibm": cmd_ibm, "wiki": cmd_wiki, "summary": cmd_summary,
                "curves-solve": cmd_curves_solve, "curves": cmd_curves, "curves-summary": cmd_curves_summary}
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
