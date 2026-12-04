"""Decision D75 items #2, #5 (as a rule family) and #7 (post hoc, docs/plans/d75-analyses.md).

#2: SARSOP's operating curve on the Mozilla data (T6 corrected and T6b, latency-only, fitted
drift). The knob is the planning prior P(bad) in {0.01, 0.02, 0.05, 0.1, 0.2, 0.4}. It is
split across the bad healths in the headline proportions. The headline tuned alphabet and
false-rollback cost 0.03 are kept, and the alphabet is not re-tuned. The SARSOP families
are static and onset (q 0.002). Each also keeps D74 part C's four cost settings.

#5: GLR-CUSUM (`glr.py`) joins SPRT and CUSUM as a third rule family. Its threshold grid
has 40 log-spaced values from 1 to 1,000.

#7: cross-fitted matched budgets. The best setting per family and budget is chosen on one
half and scored on the other (halves stratified by test and class, seed 75), then the
halves are swapped. The bootstrap redoes the selection inside every resample.

Subcommands:
- ``solve``: the 10 new SARSOP solves, 900 s each, cached in .cache/onset_real/.
- ``replay``: SARSOP prior settings and GLR on the Mozilla segments.
- ``analyse``: the budgets (#2) and cross-fitting (#7).

The SPRT, CUSUM and D74 SARSOP-cost rows are reused from
results/<cal>/curves_mozilla_runs.csv.

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/d75_curves.py
       solve|replay|analyse
"""

from __future__ import annotations

import argparse
import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace

import numpy as np
import pandas as pd
from fair_tests import REPS, STAGE, _verdict, main_solution
from latency_only import LatencyReplayer
from onset_real import (
    BUDGETS,
    D0,
    Q_MAIN,
    VIEWS,
    OnsetViewReplayer,
    _solve,
    mozilla_segments,
    onset_view,
    static_latency,
)
from run_iter2 import CAL_RESULTS, MAIN

from canary.models import canary as cm
from canary.models import onset as on
from canary.policies import AlphaVectorPolicy

PRIORS = (0.01, 0.02, 0.05, 0.1, 0.2, 0.4)
HEADLINE_PRIOR = 0.05
SEED_D75 = 75
GLR_GRID = np.logspace(0, 3, 40)  # thresholds 1 to 1,000 (plan #5)
FAMILIES = ("SARSOP static", "SARSOP onset", "SPRT", "CUSUM", "GLR")
SARSOP_FAMILIES, RULE_FAMILIES = FAMILIES[:2], FAMILIES[2:]


def prior_params(p_bad: float) -> cm.CanaryParams:
    """The headline SARSOP params (tuned alphabet, cost 0.03) with planning prior ``p_bad``."""
    sp = main_solution(D0).sarsop_params
    return replace(sp, prior=cm.split_prior(p_bad, MAIN["silent_share"]))


def solved(family: str, p_bad: float) -> dict:
    """SARSOP solution for ``family`` ('static' or 'onset') at planning prior ``p_bad``."""
    if p_bad == HEADLINE_PRIOR:
        return static_latency(D0, 0.03) if family == "static" else onset_view(D0, Q_MAIN, "latency")
    sp = prior_params(p_bad)
    if family == "static":
        return _solve(VIEWS["latency"](cm.canary_pomdp(sp))[0], repr((sp, "latency-only-prior-v1")))
    return _solve(VIEWS["latency"](on.onset_pomdp(sp, Q_MAIN))[0], repr((sp, Q_MAIN, "latency", "onset-prior-v1")))


def _solve_job(job):
    family, p = job
    r = solved(family, p)
    return job, f"[{r['lower']:.5f}, {r['upper']:.5f}], converged {r['converged']}, gap {r['relative_gap']:.2e}"


def cmd_solve() -> None:
    jobs = [(f, p) for f in ("static", "onset") for p in PRIORS if p != HEADLINE_PRIOR]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for f in as_completed([pool.submit(_solve_job, j) for j in jobs]):
            job, msg = f.result()
            print(f"{job}: {msg}", flush=True)


def prior_policies() -> list:
    out = []
    for p in PRIORS:
        if p == HEADLINE_PRIOR:
            continue  # the headline prior is D74's cost-0.03 row, already in curves_mozilla_runs.csv
        sp = prior_params(p)
        out.append((f"SARSOP static (prior {p:g})", "SARSOP static", AlphaVectorPolicy(solved("static", p)["policy"]),
                    LatencyReplayer(sp, STAGE)))
        out.append((f"SARSOP onset q {Q_MAIN:g} (prior {p:g})", "SARSOP onset",
                    AlphaVectorPolicy(solved("onset", p)["policy"]), OnsetViewReplayer(sp, STAGE, Q_MAIN, "latency")))
    return out


def _replay_prior(i: int) -> list[dict]:
    name, family, pol, rep = prior_policies()[i]
    rows = []
    for sid, label, t0, w, _ in mozilla_segments(D0):
        idx = rep.run(pol, w)
        t_alarm = None if idx is None else (w.time.iloc[0] if idx < 0 else w.time.iloc[idx])
        rows.append({"policy": name, "family": family, "summary_id": sid, "label": label,
                     "flagged_after": t_alarm is not None and t_alarm >= t0,
                     "false_alarm": t_alarm is not None and t_alarm < t0})
    return rows


def glr_rows() -> list[dict]:
    """GLR at every grid threshold, from the evidence audit's per-case maxima before and after the change."""
    sc = pd.read_csv(CAL_RESULTS / "evidence_auc_scores.csv")
    sc = sc[np.isclose(sc.main_drift, D0) & sc.test.isin(["t6", "t6b"])]
    rows = []
    for h in GLR_GRID:
        for case, label, pre, post in zip(sc.case, sc.label, sc["GLR pre"], sc["GLR"]):
            rows.append({"policy": f"GLR (h={h:.3g})", "family": "GLR", "summary_id": case, "label": label,
                         "flagged_after": bool(pre < h <= post), "false_alarm": bool(pre >= h)})
    return rows


def cmd_replay() -> None:
    out = CAL_RESULTS / "curves2_mozilla_runs.csv"
    done = pd.read_csv(out) if out.exists() else pd.DataFrame()
    names = [p[0] for p in prior_policies()]
    todo = [i for i, n in enumerate(names) if not len(done) or n not in set(done.policy)]
    with ProcessPoolExecutor(min(3, os.cpu_count() or 1)) as pool:
        for f in as_completed([pool.submit(_replay_prior, i) for i in todo]):
            rows = f.result()
            done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True)
            done.to_csv(out, index=False)  # checkpoint after each policy
            print(f"curves2: {rows[0]['policy']} done", flush=True)
    done = pd.concat([done[done.family != "GLR"], pd.DataFrame(glr_rows())], ignore_index=True)
    done.to_csv(out, index=False)
    print(f"curves2: GLR at {len(GLR_GRID)} thresholds added", flush=True)


def all_runs() -> pd.DataFrame:
    d74 = pd.read_csv(CAL_RESULTS / "curves_mozilla_runs.csv")
    if not (CAL_RESULTS / "curves2_mozilla_runs.csv").exists():  # D96 runs the rule grids only
        return d74
    return pd.concat([d74, pd.read_csv(CAL_RESULTS / "curves2_mozilla_runs.csv")], ignore_index=True)


def _best(points: pd.DataFrame, family: str, budget: float):
    ok = points[(points.family == family) & (points.wrong <= budget + 1e-12)]
    if not len(ok):
        return None
    return ok.sort_values(["detected", "wrong", "policy"], ascending=[False, True, True]).iloc[0].policy


def _rates(flag_bad: np.ndarray, flag_noise: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    return flag_bad.mean(axis=0), flag_noise.mean(axis=0)


def cmd_analyse() -> None:
    analyse(all_runs(), FAMILIES, SARSOP_FAMILIES, RULE_FAMILIES, "curves2_mozilla", SEED_D75)


def analyse(runs: pd.DataFrame, families, sarsop_families, rule_families, prefix: str, boot_seed: int,
            budgets=BUDGETS) -> pd.DataFrame:
    """Matched budgets on all cases and cross-fitting; writes <prefix>_points.csv and _decisions.csv (D76 reuses it)."""
    FAMILIES, SARSOP_FAMILIES, RULE_FAMILIES, BUDGETS, SEED_D75 = (  # the D75 names, kept
        families, sarsop_families, rule_families, budgets, boot_seed)
    flag = runs.pivot_table(index="summary_id", columns="policy", values="flagged_after", aggfunc="first").astype(float)
    labels = runs.drop_duplicates("summary_id").set_index("summary_id").label.reindex(flag.index)
    family = runs.drop_duplicates("policy").set_index("policy").family.reindex(flag.columns)
    test = pd.Series([i.split("-")[0] for i in flag.index], index=flag.index)
    pols = flag.columns.to_numpy()
    fb, fn = flag[labels == "bad"].to_numpy(), flag[labels == "noise"].to_numpy()
    points = pd.DataFrame({"policy": pols, "family": family.to_numpy(), "detected": fb.mean(axis=0),
                           "wrong": fn.mean(axis=0)})
    points.to_csv(CAL_RESULTS / f"{prefix}_points.csv", index=False, float_format="%.4g")
    col = {p: i for i, p in enumerate(pols)}
    rng = np.random.default_rng(SEED_D75)
    ib, inn = np.flatnonzero(labels.to_numpy() == "bad"), np.flatnonzero(labels.to_numpy() == "noise")
    F = flag.to_numpy()
    draws = [(rng.choice(ib, len(ib)), rng.choice(inn, len(inn))) for _ in range(REPS)]
    rows = []
    # #2: matched budgets on all cases (as D74 part C, five families)
    for budget in BUDGETS:
        best = {f: _best(points, f, budget) for f in FAMILIES}
        for sf, rf in itertools.product(SARSOP_FAMILIES, RULE_FAMILIES):
            s, r = best[sf], best[rf]
            row = {"analysis": "matched budget", "budget": budget, "sarsop_family": sf, "rule_family": rf,
                   "sarsop": s, "rule": r}
            if s is None or r is None:
                row["verdict"] = "no setting within the budget"
                rows.append(row)
                continue
            ps, pr = points.set_index("policy").loc[s], points.set_index("policy").loc[r]
            bd = np.array([F[b, col[s]].mean() - F[b, col[r]].mean() for b, _ in draws])
            bw = np.array([F[n, col[s]].mean() - F[n, col[r]].mean() for _, n in draws])
            d_lo, d_hi = np.quantile(bd, [0.025, 0.975])
            w_lo, w_hi = np.quantile(bw, [0.025, 0.975])
            row.update(sarsop_detected=ps.detected, sarsop_wrong=ps.wrong, rule_detected=pr.detected,
                       rule_wrong=pr.wrong, detected_diff=ps.detected - pr.detected, detected_diff_lo=d_lo,
                       detected_diff_hi=d_hi, wrong_diff=ps.wrong - pr.wrong, wrong_diff_lo=w_lo, wrong_diff_hi=w_hi,
                       verdict=_verdict(d_lo, d_hi, w_lo, w_hi, ps.detected - pr.detected, ps.wrong - pr.wrong))
            rows.append(row)
    # #7: cross-fitting (halves stratified by test and class; selection redone in every resample)
    fam_cols = {f: np.flatnonzero(family.to_numpy() == f) for f in FAMILIES}

    def crossfit(idx_b, idx_n, half_b, half_n, budget):
        """Cross-fitted (detected, wrong) per family: choose on one half, score on the other, both ways."""
        out = {}
        for f, cols in fam_cols.items():
            det_sum = wrong_sum = 0.0
            for a in (0, 1):
                sel_b, sel_n = idx_b[half_b == a], idx_n[half_n == a]
                ev_b, ev_n = idx_b[half_b != a], idx_n[half_n != a]
                d_sel, w_sel = F[np.ix_(sel_b, cols)].mean(axis=0), F[np.ix_(sel_n, cols)].mean(axis=0)
                ok = np.flatnonzero(w_sel <= budget + 1e-12)
                if not len(ok):
                    out[f] = None
                    break
                order = np.lexsort((w_sel[ok], -d_sel[ok]))
                c = cols[ok[order[0]]]
                det_sum += F[ev_b, c].sum()
                wrong_sum += F[ev_n, c].sum()
            else:
                out[f] = (det_sum / len(idx_b), wrong_sum / len(idx_n))
        return out

    def halves(idx, seed):
        r = np.random.default_rng(seed)
        h = np.zeros(len(idx), int)
        for t in sorted(set(test)):
            m = np.flatnonzero(test.to_numpy()[idx] == t)
            h[r.permutation(m)[: len(m) // 2]] = 1
        return h

    for budget in BUDGETS:
        base = {}
        for seed in range(SEED_D75, SEED_D75 + 10):
            base[seed] = crossfit(ib, inn, halves(ib, seed), halves(inn, seed + 1000), budget)
        main = base[SEED_D75]
        hb, hn = halves(ib, SEED_D75), halves(inn, SEED_D75 + 1000)
        boots = []
        for b, n in draws:
            # resample cases within each half (keeps the split), then redo selection and scoring
            pb = np.concatenate([rng.choice(b_h := ib[hb == a], len(b_h)) for a in (0, 1)])
            pn = np.concatenate([rng.choice(n_h := inn[hn == a], len(n_h)) for a in (0, 1)])
            boots.append(crossfit(pb, pn, np.repeat([0, 1], [(hb == 0).sum(), (hb == 1).sum()]),
                                  np.repeat([0, 1], [(hn == 0).sum(), (hn == 1).sum()]), budget))
        for sf, rf in itertools.product(SARSOP_FAMILIES, RULE_FAMILIES):
            row = {"analysis": "cross-fitted", "budget": budget, "sarsop_family": sf, "rule_family": rf}
            if main[sf] is None or main[rf] is None:
                row["verdict"] = "no setting within the budget"
                rows.append(row)
                continue
            dd, dw = main[sf][0] - main[rf][0], main[sf][1] - main[rf][1]
            bd = np.array([x[sf][0] - x[rf][0] for x in boots if x[sf] is not None and x[rf] is not None])
            bw = np.array([x[sf][1] - x[rf][1] for x in boots if x[sf] is not None and x[rf] is not None])
            d_lo, d_hi = np.quantile(bd, [0.025, 0.975])
            w_lo, w_hi = np.quantile(bw, [0.025, 0.975])
            spread = [v[sf][0] - v[rf][0] for v in base.values() if v[sf] is not None and v[rf] is not None]
            row.update(sarsop_detected=main[sf][0], sarsop_wrong=main[sf][1], rule_detected=main[rf][0],
                       rule_wrong=main[rf][1], detected_diff=dd, detected_diff_lo=d_lo, detected_diff_hi=d_hi,
                       wrong_diff=dw, wrong_diff_lo=w_lo, wrong_diff_hi=w_hi,
                       verdict=_verdict(d_lo, d_hi, w_lo, w_hi, dd, dw), resamples_used=len(bd),
                       split_seeds_detected_diff_min=min(spread), split_seeds_detected_diff_max=max(spread))
            rows.append(row)
    dec = pd.DataFrame(rows)
    dec.to_csv(CAL_RESULTS / f"{prefix}_decisions.csv", index=False, float_format="%.4g")
    for r in dec.itertuples():
        if r.verdict == "no setting within the budget":
            print(f"{r.analysis:<14} <= {r.budget:.0%}: {r.sarsop_family} vs {r.rule_family}: {r.verdict}")
            continue
        print(f"{r.analysis:<14} <= {r.budget:.0%}: {r.sarsop_family:<13} {r.sarsop_detected:.3f}/{r.sarsop_wrong:.3f} vs "
              f"{r.rule_family:<6} {r.rule_detected:.3f}/{r.rule_wrong:.3f}: detection {r.detected_diff:+.3f} "
              f"[{r.detected_diff_lo:+.3f}, {r.detected_diff_hi:+.3f}], wrong {r.wrong_diff:+.3f} "
              f"[{r.wrong_diff_lo:+.3f}, {r.wrong_diff_hi:+.3f}]: {r.verdict}")
    return dec


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    commands = {"solve": cmd_solve, "replay": cmd_replay, "analyse": cmd_analyse}
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
