"""Decision D69, E1 (post hoc, pre-registered in docs/plans/reviewer-batch-preregistration.md).

SARSOP on the onset model (:mod:`canary.models.onset`): a healthy release may turn bad
mid-rollout with hazard q per window (0.002 main, 0.0002 check; neither fitted on IBM).

Subcommands, in order (each resumable; solutions and replays are cached):

* ``solve``: SARSOP on the onset model for each (calibration, q) in ``SOLVES``, on the
  base solution's tuned alphabet, 900 s each (alpha vectors cached in .cache/onset/).
* ``ibm``: T2's replay (fair_tests.py's segments and alarm dating, 10% stage) of each
  onset policy -> results/<cal>/onset_ibm_runs.csv.
* ``sim``: the onset policy (q 0.002), the headline SARSOP, the tuned SPRT, the tuned
  CUSUM and Flagger's default, at both drifts, in the main world (no onset) and in a
  post-hoc world with onset at q 0.002 -> results/<cal>/onset_sim.csv.
* ``summary``: IBM rates, bootstrap and the D68 rule (headline groups against the V0
  rules, IBM groups against the V2 rules) -> onset_ibm_summary.csv, onset_ibm_decisions.csv.

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/onset_model.py
       solve|ibm|sim|summary
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from fair_tests import (
    DATA,
    REPS,
    SEED,
    STAGE,
    _rates,
    _replay_policies,
    _verdict,
    ibm_solution,
    main_solution,
)
from offset_model import N_EVAL, OUTAGE_MIN_PER_100, paired
from run_iter2 import CAL_RESULTS, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary import replay
from canary import simulate as sim
from canary.models import canary as cm
from canary.models import observation as obs
from canary.models import onset as on
from canary.policies import AlphaVectorPolicy, CusumPolicy, terminal_index

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "onset"
Q_MAIN, Q_CHECK = 0.002, 0.0002
D0, D1 = MAIN_DRIFTS
SOLVES = [("headline", D0, Q_MAIN), ("headline", D1, Q_MAIN), ("ibm", None, Q_MAIN),
          ("headline", D0, Q_CHECK), ("ibm", None, Q_CHECK)]


def base_solution(cal: str, drift: float | None) -> ex.Solution:
    return main_solution(drift) if cal == "headline" else ibm_solution()


def onset_policy(cal: str, drift: float | None, q: float) -> dict:
    sp = base_solution(cal, drift).sarsop_params
    key = hashlib.sha256(repr((sp, q, "onset-v1")).encode()).hexdigest()[:24]
    path = CACHE / f"{key}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    res = ex.solve_sarsop(on.onset_pomdp(sp, q), timeout=900.0)
    out = {"policy": res.policy, "lower": res.lower, "upper": res.upper, "converged": res.converged,
           "relative_gap": res.relative_gap}
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


def label(cal: str, drift: float | None, q: float) -> str:
    where = f"headline drift {drift:g}" if cal == "headline" else "IBM calibration"
    return f"{where}, q {q:g}"


def cmd_solve() -> None:
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        futs = {pool.submit(onset_policy, *job): job for job in SOLVES}
        for f in as_completed(futs):
            r = f.result()
            print(f"onset model, {label(*futs[f])}: [{r['lower']:.5f}, {r['upper']:.5f}], converged {r['converged']}, "
                  f"relative gap {r['relative_gap']:.2e}", flush=True)


# ----------------------------------------------------------------------------- IBM

class OnsetReplayer(replay.Replayer):
    def __init__(self, params, stage, q):
        super().__init__(params, stage)
        self.q = q

    def build_model(self, params):
        return on.onset_pomdp(params, self.q)


def _replay(job) -> list[dict]:
    cal, drift, q, number = job
    sp = base_solution(cal, drift).sarsop_params
    pol = AlphaVectorPolicy(onset_policy(cal, drift, q)["policy"], name="SARSOP-onset")
    rows = _replay_policies([("SARSOP-onset", "SARSOP", pol, OnsetReplayer(sp, STAGE, q))], number,
                            f"E1 {cal} q {q:g}", drift)
    for r in rows:
        r["hazard"] = q
    return rows


def cmd_ibm() -> None:
    numbers = pd.read_csv(DATA / "ibm" / "anomaly_windows.csv").number.tolist()
    out = CAL_RESULTS / "onset_ibm_runs.csv"
    done = pd.read_csv(out) if out.exists() else pd.DataFrame()
    seen = set(zip(done.fair_variant, done.main_drift.fillna(-1), done.incident)) if len(done) else set()
    jobs = [(cal, d, q, n) for cal, d, q in SOLVES for n in numbers
            if (f"E1 {cal} q {q:g}", -1 if d is None else d, n) not in seen]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        futs = {pool.submit(_replay, j): j for j in jobs}
        for f in as_completed(futs):
            rows = f.result()
            done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True)
            done.to_csv(out, index=False, float_format="%.6g")  # checkpoint after each job
            print(f"{rows[0]['fair_variant']} drift {rows[0]['main_drift']} incident {rows[0]['incident']}: "
                  f"{len(rows)} runs", flush=True)


def cmd_summary() -> None:
    runs = pd.read_csv(CAL_RESULTS / "onset_ibm_runs.csv")
    v0 = pd.read_csv(CAL_RESULTS / "ibm_incidents_runs.csv")
    fair = pd.read_csv(CAL_RESULTS / "fair_tests_ibm_runs.csv")
    v2_rules = fair[(fair.fair_variant == "V2") & (fair.policy != "SARSOP")]
    groups = {}
    for cal, d, q in SOLVES:
        sar = runs[runs.fair_variant == f"E1 {cal} q {q:g}"]
        if cal == "headline":
            sar = sar[np.isclose(sar.main_drift, d)]
            rules = v0[np.isclose(v0.main_drift, d) & (v0.policy != "SARSOP")]
        else:
            rules = v2_rules
        groups[label(cal, d, q)] = pd.concat([sar, rules])
    rng = np.random.default_rng(SEED)
    summary, decisions = [], []
    for gname, g in groups.items():
        for seg, gs in g.groupby("variant"):
            incidents = gs.incident.unique()
            draws = [rng.choice(incidents, len(incidents)) for _ in range(REPS)]
            by_inc = {p: dict(tuple(gp.groupby("incident"))) for p, gp in gs.groupby("policy")}

            def boot(p, by_inc=by_inc, draws=draws):
                return np.array([_rates(pd.concat([by_inc[p][i] for i in d if i in by_inc[p]])) for d in draws])

            bs = boot("SARSOP-onset")
            det_s, fa_s = _rates(gs[gs.policy == "SARSOP-onset"])
            for p, gp in gs.groupby("policy"):
                det, fa = _rates(gp)
                kind = gp.kind.iloc[0]
                summary.append({"group": gname, "segments": seg, "policy": p, "kind": kind,
                                "detected_share": det, "false_alarms_per_100_calm": fa})
                if not str(kind).startswith("tuned"):
                    continue
                br = boot(p)
                d_lo, d_hi = np.nanquantile(bs[:, 0] - br[:, 0], [0.025, 0.975])
                f_lo, f_hi = np.nanquantile(bs[:, 1] - br[:, 1], [0.025, 0.975])
                ddet, dfa = det_s - det, fa_s - fa
                if np.isnan(dfa):  # from-start segments: no calm windows, detection only (as D68)
                    verdict = "SARSOP better" if d_lo > 0 else "rule better" if d_hi < 0 else "no clear difference"
                else:
                    verdict = _verdict(d_lo, d_hi, f_lo, f_hi, ddet, dfa)
                decisions.append({"group": gname, "segments": seg, "rule": p, "detected_diff": ddet,
                                  "detected_diff_lo": d_lo, "detected_diff_hi": d_hi, "fa_diff": dfa,
                                  "fa_diff_lo": f_lo, "fa_diff_hi": f_hi, "verdict": verdict})
    pd.DataFrame(summary).to_csv(CAL_RESULTS / "onset_ibm_summary.csv", index=False, float_format="%.4g")
    dec = pd.DataFrame(decisions)
    dec.to_csv(CAL_RESULTS / "onset_ibm_decisions.csv", index=False, float_format="%.4g")
    s = pd.DataFrame(summary)
    for (gname, seg), g in dec.groupby(["group", "segments"]):
        c = g.verdict.value_counts()
        me = s[(s.group == gname) & (s.segments == seg) & (s.policy == "SARSOP-onset")].iloc[0]
        print(f"{gname:<28} {seg:<22} SARSOP-onset {me.detected_share:.1%}, {me.false_alarms_per_100_calm:.2f}: "
              f"better than {c.get('SARSOP better', 0)}, rule better {c.get('rule better', 0)}, "
              f"no clear difference {c.get('no clear difference', 0)} (of {len(g)} tuned rules)")


# ----------------------------------------------------------------------------- simulation

def run_onset_episode(model, params, policy, health, seed, episode, world, q, max_steps=2000):
    """sim.run_episode with onset: a healthy release turns bad with hazard q per step to a live stage.

    Telemetry, rewards and harm follow the current health. Flips use their own random stream
    (keyed by seed, initial health and episode), the same for every policy.
    """
    true_model = sim.world_model(world)
    C = cm.n_stages(params)
    done, back = cm.done_stage(params), cm.rolled_back_stage(params)
    noise = sim._StageNoise((seed, health, episode))
    flips = np.random.default_rng((seed, health, episode, 69))
    w = on.onset_weights(world)
    policy.reset(model)
    h, s = health, cm.state_index(params, health, 0)
    total, holds, harm = 0.0, 0, 0.0
    harm_of = sim.world_harm(world)
    for t in range(max_steps):
        stage = s % C
        a = policy.act(stage)
        total += true_model.gamma**t * true_model.R[s, a]
        harm += harm_of[s, a]
        holds += a == cm.HOLD
        next_stage = int(np.argmax(true_model.T[a, s])) % C
        u = flips.random()  # drawn every step so the stream lines up across policies
        if next_stage in (done, back):
            policy.observe(a, terminal_index(model))
            outcome = "complete" if next_stage == done else "rollback"
            return sim.Episode(health, episode, total, t + 1, holds, outcome, stage, harm), h
        if h == 0 and u < q:
            h = int(np.searchsorted(np.cumsum(w), flips.random()))
        rng = noise.generator(next_stage)
        share = params.stages[next_stage]
        errors, shift = obs.sample_window(world.telemetry, share, h, rng)
        policy.see_telemetry(obs.Telemetry(world.telemetry.n_requests(share), errors, shift))
        policy.observe(a, obs.classify(params.telemetry, share, errors, shift))
        s = cm.state_index(params, h, next_stage)
    return sim.Episode(health, episode, total, max_steps, holds, "truncated", s % C, harm), h


def run_onset(model, params, policy, n, seed, world, q):
    return [run_onset_episode(model, params, policy, h, seed, i, world, q)
            for h in range(len(cm.HEALTH)) if world.prior[h] > 0 for i in range(n)]


def _sim_job(drift) -> list[dict]:
    params = realistic_params(**dict(MAIN, drift=drift))
    sol = main_solution(drift)
    sp = sol.sarsop_params
    om_model = on.onset_pomdp(sp, Q_MAIN)
    c = json.loads((CAL_RESULTS / "cusum_tuned.json").read_text())[f"{drift:g}"]
    pols = {
        "SARSOP-onset (q 0.002, post hoc D69)": (om_model, sp, AlphaVectorPolicy(
            onset_policy("headline", drift, Q_MAIN)["policy"], name="SARSOP-onset")),
        "SARSOP (headline)": (sol.sarsop_model, sp, AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP")),
        sol.tuned["B6 SPRT"].name: (sol.model, params, sol.tuned["B6 SPRT"]),
        c["name"]: (sol.model, params, CusumPolicy(h=c["h"], bake=c["bake"], clear=c["clear"], name=c["name"])),
    }
    for p in ex.defaults():
        if p.name.startswith("B1 flagger default"):
            pols[p.name] = (sol.model, params, p)
    world = ex.priced_like(params, params)
    rows = []
    for wname, q in (("no onset (main)", 0.0), ("onset q 0.002 (post hoc)", Q_MAIN)):
        runs = {}
        for name, (m, pp, pol) in pols.items():
            if q == 0.0:
                eps = sim.run(m, pp, pol, N_EVAL, ex.SEED_EVAL, world=world)
                runs[name] = [(e, e.health) for e in eps]
            else:
                runs[name] = run_onset(m, pp, pol, N_EVAL, ex.SEED_EVAL, world, q)
        ref = [e for e, _ in runs["SARSOP-onset (q 0.002, post hoc D69)"]]
        for name, pairs in runs.items():
            eps = [e for e, _ in pairs]
            healthy = [(e, h) for e, h in pairs if e.health == 0]
            stayed = [e for e, h in healthy if h == 0]
            turned = [e for e, h in healthy if h != 0]
            mild = [e for e in eps if e.health == 1]
            d, se = paired(ref, eps, world.prior)
            rows.append({
                "main_drift": drift, "world": wname, "policy": name,
                "return": sim.summarise(eps, world.prior)["return"],
                "healthy_rollback_rate": np.mean([e.outcome == "rollback" for e in stayed]),
                "turned_bad": len(turned),
                "turned_bad_shipped": np.mean([e.outcome == "complete" for e in turned]) if turned else np.nan,
                "mild_shipped": np.mean([e.outcome == "complete" for e in mild]),
                "healthy_minutes": np.mean([e.steps for e in stayed if e.outcome == "complete"]) * params.step_minutes,
                "onset_model_minus_policy_min_per_100": d * OUTAGE_MIN_PER_100,
                "se_min_per_100": se * OUTAGE_MIN_PER_100,
            })
    return rows


def cmd_sim() -> None:
    with ProcessPoolExecutor(2) as pool:
        rows = [r for rs in pool.map(_sim_job, MAIN_DRIFTS) for r in rs]
    out = pd.DataFrame(rows)
    out.to_csv(CAL_RESULTS / "onset_sim.csv", index=False, float_format="%.6g")
    for r in rows:
        print(f"drift {r['main_drift']:g}  {r['world'][:24]:<24} {r['policy'][:40]:<40} healthy rolled back "
              f"{r['healthy_rollback_rate']:6.2%}  turned bad shipped {r['turned_bad_shipped']:6.1%} "
              f"(n {r['turned_bad']})  mild shipped {r['mild_shipped']:6.1%}  onset model minus it "
              f"{r['onset_model_minus_policy_min_per_100']:+6.2f} ± {r['se_min_per_100']:.2f}", flush=True)


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    commands = {"solve": cmd_solve, "ibm": cmd_ibm, "sim": cmd_sim, "summary": cmd_summary}
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
