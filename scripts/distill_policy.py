"""Decision D57: distil SARSOP's policy into a per-stage points table a release engineer can run.

The rule (``canary.policies.DistilledTable``): every window adds points to a running
score (log likelihood ratio of "visible bug" against "healthy" for the window's symbol at
that stage; never reset, as the health is fixed for the rollout); at each stage, roll back
at or above one threshold, progress at or below another, hold in between.

1. **Fit (imitation, tuning seed).** SARSOP runs ``N_FIT`` releases per health on the
   tuning seed; at every step we record the stage, the score and SARSOP's action. Per
   stage, the two thresholds are chosen to agree with SARSOP's action as often as
   possible (as VIPER fits a small policy to a solved one; Bastani et al. 2018).
2. **Evaluate (evaluation seed, common random numbers).** The table, its version with
   points rounded to 0.5 nats, and the additive version (error points + latency points,
   rounded) run on the same releases as SARSOP and the tuned SPRT. We report each one's
   margin, how often it takes SARSOP's action, and the share of SARSOP's lead over the
   tuned SPRT it keeps.

Writes results/iter5/distilled_tables.csv (points and thresholds per stage) and
results/iter5/distilled_eval.csv.
Usage: CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/distill_policy.py
"""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params

from canary import experiment as ex
from canary import simulate as sim
from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import AlphaVectorPolicy, DistilledTable, points_table, terminal_index

ROOT = Path(__file__).resolve().parent.parent
OUT = CAL_RESULTS  # results/iter5 or results/iter5r (D58)
N_FIT, N_EVAL = 1000, 1500
UNIT = 0.049 * 60 * 100  # score unit -> outage-equivalent minutes per 100 releases (D9)
VARIANTS = {  # name -> (rounding step in nats, additive)
    "exact points": (0.0, False),
    "points rounded to 0.5": (0.5, False),
    "additive, rounded to 0.5": (0.5, True),
}


@dataclass
class Recorder(AlphaVectorPolicy):
    """SARSOP, also keeping a table's running score and logging (stage, score, SARSOP's action)."""

    step: float = 0.0
    additive: bool = False
    log: list = field(default_factory=list)

    def reset(self, model) -> None:
        super().reset(model)
        self.points = points_table(model, self.step, self.additive)
        self.terminal = terminal_index(model)
        self.score, self.stage = 0.0, 0

    def act(self, stage: int) -> int:
        a = super().act(stage)
        self.stage = stage
        self.log.append((stage, self.score, a))
        return a

    def observe(self, action: int, observation: int) -> None:
        super().observe(action, observation)
        if action == cm.PROGRESS:
            self.stage += 1
        if observation != self.terminal:
            self.score += self.points[self.stage, observation]


def fit_thresholds(stage_log: np.ndarray) -> tuple[float, float, float]:
    """(progress_at, rollback_at, agreement) maximising agreement with SARSOP at one stage.

    Every distinct score is a candidate cut. Progress if score <= p = cuts[i], roll back if
    score >= r = cuts[j] (j > i), hold strictly in between; agreement(i, j) =
    progress(<= p) + hold(< r) - hold(<= p) + rollback(>= r). For each i the best j comes from
    a running maximum over j from the right, so the search is linear in the number of cuts.
    """
    score, act = stage_log[:, 1], stage_log[:, 2].astype(int)
    cuts = np.unique(np.concatenate([[-np.inf, np.inf], score]))
    le = {a: np.searchsorted(np.sort(score[act == a]), cuts, side="right") for a in range(3)}  # <= cut
    lt = {a: np.searchsorted(np.sort(score[act == a]), cuts, side="left") for a in range(3)}  # < cut
    total_roll = int((act == cm.ROLLBACK).sum())
    f = lt[cm.HOLD] + (total_roll - lt[cm.ROLLBACK])  # hold below r + rollback at or above r
    # best_j[i] = argmax of f over j > i (the first such j on ties)
    best_j = np.empty(len(cuts), int)
    run, arg = -np.inf, len(cuts) - 1
    for k in range(len(cuts) - 1, -1, -1):
        best_j[k] = arg
        if f[k] >= run:
            run, arg = f[k], k
    best = (-1, cuts[0], cuts[-1])
    for i in range(len(cuts) - 1):
        jj = best_j[i]
        agree = le[cm.PROGRESS][i] + f[jj] - le[cm.HOLD][i]
        if agree > best[0]:
            best = (int(agree), cuts[i], cuts[jj])
    return float(best[1]), float(best[2]), best[0] / len(score)


def one_main(drift: float) -> tuple[list[dict], list[dict], str]:
    sol = ex.solve_scenario(realistic_params(**dict(MAIN, drift=drift)), n_tune=200)
    model, params = sol.sarsop_model, sol.sarsop_params
    n_live = len(params.stages)
    names = list(obs.symbol_names(params.telemetry))
    tables, evals, text = [], [], [f"\ndrift {drift:g} ({len(names)} symbols, alphas {params.telemetry.alphas})"]
    sarsop_runs = sim.run(model, params, AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP"), N_EVAL, ex.SEED_EVAL)
    sprt = sol.tuned["B6 SPRT"]
    sprt_runs = sim.run(sol.model, sol.params, sprt, N_EVAL, ex.SEED_EVAL)
    lead, _ = sim.paired_difference(sarsop_runs, sprt_runs, params.prior)
    for variant, (step, additive) in VARIANTS.items():
        rec = Recorder(sol.sarsop.policy, name="SARSOP", step=step, additive=additive)
        sim.run(model, params, rec, N_FIT, ex.SEED_TUNE)
        log = np.array(rec.log, float)
        prog, roll, agree = [], [], []
        for c in range(n_live):
            p, r, a = fit_thresholds(log[log[:, 0] == c])
            prog.append(p), roll.append(r), agree.append(a)
        pts = points_table(model, step, additive)
        for c in range(n_live):
            tables.append({"main_drift": drift, "variant": variant, "stage": f"{params.stages[c]:.0%}",
                           "progress_at_or_below": prog[c], "rollback_at_or_above": roll[c],
                           "fit_agreement": agree[c], **{f"points[{s}]": pts[c, i] for i, s in enumerate(names)}})
        pol = DistilledTable(progress_at=tuple(prog) + (np.inf,) * 2, rollback_at=tuple(roll) + (np.inf,) * 2,
                             step=step, additive=additive, name=f"SARSOP distilled table ({variant})")
        runs = sim.run(model, params, pol, N_EVAL, ex.SEED_EVAL)
        s = sim.summarise(runs, params.prior)
        d, se = sim.paired_difference(sarsop_runs, runs, params.prior)
        d_sprt, se_sprt = sim.paired_difference(runs, sprt_runs, params.prior)
        rec_eval = Recorder(sol.sarsop.policy, name="SARSOP", step=step, additive=additive)
        sim.run(model, params, rec_eval, N_EVAL, ex.SEED_EVAL)
        le = np.array(rec_eval.log, float)
        st = le[:, 0].astype(int)
        mine = np.where(le[:, 1] >= np.array(roll)[st], cm.ROLLBACK,
                        np.where(le[:, 1] <= np.array(prog)[st], cm.PROGRESS, cm.HOLD))
        evals.append({"main_drift": drift, "policy": pol.name, "return": s["return"], "return_se": s["return_se"],
                      "sarsop_minus_policy": d, "se_paired": se, "policy_minus_tuned_sprt": d_sprt,
                      "se_paired_sprt": se_sprt, "share_of_sarsop_lead_over_sprt_kept": d_sprt / lead,
                      "agreement_with_sarsop_eval": float((mine == le[:, 2]).mean()),
                      "false_rollback_rate": s["false_rollback_rate"],
                      "escape_rate_regression": s["escape_rate_regression"],
                      "escape_rate_critical": s["escape_rate_critical"],
                      "healthy_mean_steps": s["healthy_mean_steps"],
                      "harm_minutes_per_100": s.get("harm_minutes_per_100", np.nan),
                      "harm_minutes_per_100_se": s.get("harm_minutes_per_100_se", np.nan)})
        e = evals[-1]
        text.append(f"  {variant:<26} SARSOP minus it {d * UNIT:+.2f} +/- {1.96 * se * UNIT:.2f} outage-min/100; "
                    f"it minus tuned SPRT {d_sprt * UNIT:+.2f} +/- {1.96 * se_sprt * UNIT:.2f}; keeps "
                    f"{e['share_of_sarsop_lead_over_sprt_kept']:.0%} of SARSOP's lead; agrees with SARSOP on "
                    f"{e['agreement_with_sarsop_eval']:.1%} of steps; healthy rolled back {e['false_rollback_rate']:.2%}, "
                    f"mild bugs shipped {e['escape_rate_regression']:.1%}, minutes to ship {5 * e['healthy_mean_steps']:.1f}")
        text.append("    thresholds (progress <= p, rollback >= r): " + ", ".join(
            f"{params.stages[c]:.0%}: p {prog[c]:.2f}, r {roll[c]:.2f}" for c in range(n_live)))
    text.append(f"  reference: SARSOP minus tuned SPRT {lead * UNIT:+.2f} outage-min/100")
    return tables, evals, "\n".join(text)


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r and CANARY_SOLUTION_CACHE (reuses the iteration 5 solutions)")
    sys.stdout.reconfigure(line_buffering=True)
    with ProcessPoolExecutor(len(MAIN_DRIFTS)) as pool:
        results = list(pool.map(one_main, MAIN_DRIFTS))
    tables = [r for t, _, _ in results for r in t]
    evals = [r for _, e, _ in results for r in e]
    for *_, text in results:
        print(text)
    pd.DataFrame(tables).to_csv(OUT / "distilled_tables.csv", index=False, float_format="%.4g")
    pd.DataFrame(evals).to_csv(OUT / "distilled_eval.csv", index=False, float_format="%.6g")


if __name__ == "__main__":
    main()
