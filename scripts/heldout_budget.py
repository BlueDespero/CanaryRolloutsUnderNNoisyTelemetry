"""Decision D77 item 13 (post hoc): matched budgets with settings chosen on data the score never sees.

D75 and D76 matched each family's best setting to a wrong-flag budget on the same Mozilla
cases they were scored on, which favours families with large grids (D75 #7 measured the
effect: 2.6 to 5.2 points of detection). Here each family's setting is chosen on Mozilla
T6 + T6b (fitted drift: the best detection with wrong flags at most the budget) and scored
on T6h, the held-out Mozilla alerts from May 2023 to May 2024 (T6 and T6b are Nov 2025 to Nov 2026, so
the two periods are disjoint).

Families (fixed in D77): the tuned-rule grids SPRT (31 settings), CUSUM (240) and the GLR
on raw values (40 thresholds); the dial, a threshold on SARSOP's P(bad) (40 thresholds),
for the static and onset beliefs from symbols and from raw numbers; and static and onset
SARSOP as solved (one setting each). The bootstrap resamples both the selection cases
(within test and class) and the T6h cases (alert summaries, the incident unit), and redoes
the selection in every resample, so the interval includes the selection's own noise.
Verdicts use the D68 rule. D82 adds 90% intervals and equivalence within 10 and 5 points of detection
(two one-sided tests at 5%: the 90% interval inside the margin; margins chosen after seeing the interval widths).

Writes results/<cal>/heldout_budget_{points,decisions}.csv.
Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/heldout_budget.py
"""

from __future__ import annotations

import itertools
import sys

import d75_curves
import numpy as np
import pandas as pd
from d76_real import dial_rows, t6h_grid_rows
from fair_tests import _verdict
from run_iter2 import CAL_RESULTS, FROM_CHANGE, MAIN_DRIFTS

BUDGETS = (0.10, 0.15)
EQUIV_MARGINS = (10, 5)  # D82: equivalence margins in points of detection (primary 10)
REPS, SEED = 2000, 79
D0 = MAIN_DRIFTS[0]
DIALS = ("static / symbols", "static / raw", "onset / symbols", "onset / raw")
AS_SOLVED = {"static / symbols": "SARSOP static", "onset / symbols": "SARSOP onset"}
if FROM_CHANGE:  # D96: the fixed-health model only
    DIALS = ("static / symbols", "static / raw")
    AS_SOLVED = {"static / symbols": "SARSOP static"}
MODEL_FAMILIES = tuple(f"dial {f}" for f in DIALS) + tuple(AS_SOLVED.values())
RULE_FAMILIES = ("SPRT", "CUSUM", "GLR")


def glr(test_ids) -> pd.DataFrame:
    sc = pd.read_csv(CAL_RESULTS / "evidence_auc_scores.csv")
    sc = sc[np.isclose(sc.main_drift, D0) & sc.test.isin(test_ids)]
    return pd.concat([pd.DataFrame({"policy": f"GLR (h={h:.4g})", "family": "GLR", "summary_id": sc.case.to_numpy(),
                                    "label": sc.label.to_numpy(),
                                    "flagged_after": (sc["GLR pre"].to_numpy() < h) & (sc.GLR.to_numpy() >= h)})
                      for h in d75_curves.GLR_GRID], ignore_index=True)


def as_solved(tr: pd.DataFrame, test_ids) -> pd.DataFrame:
    g = tr[tr.test.isin(test_ids) & np.isclose(tr.main_drift, D0) & tr["filter"].isin(list(AS_SOLVED))]
    return pd.DataFrame({"policy": g["filter"].map(AS_SOLVED).to_numpy(), "family": g["filter"].map(AS_SOLVED).to_numpy(),
                         "summary_id": g.case.to_numpy(), "label": g.label.to_numpy(),
                         "flagged_after": g.flagged_after.to_numpy()})


def matrix(runs: pd.DataFrame, policies) -> tuple[np.ndarray, np.ndarray, pd.Series]:
    """(bad cases x policies, noise cases x policies) flag matrices, and each case's test."""
    piv = runs.pivot_table(index="summary_id", columns="policy", values="flagged_after", aggfunc="first")
    piv = piv[list(policies)].astype(float)
    if piv.isna().any().any():
        raise SystemExit("a policy is missing cases")
    lab = runs.drop_duplicates("summary_id").set_index("summary_id").label.reindex(piv.index)
    test = pd.Series([i.split("-")[0] for i in piv.index], index=piv.index)
    return piv[lab == "bad"].to_numpy(), piv[lab == "noise"].to_numpy(), test


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    tr = pd.read_csv(CAL_RESULTS / "d76_case_traces.csv")
    grids = d75_curves.all_runs()
    sel = pd.concat([grids[grids.family.isin(["SPRT", "CUSUM"])], glr(("t6", "t6b")),
                     dial_rows(tr, ("t6", "t6b")), as_solved(tr, ("t6", "t6b"))], ignore_index=True)
    t6h = t6h_grid_rows()
    test = pd.concat([t6h[t6h.family != "GLR"], glr(("t6h",)), dial_rows(tr, ("t6h",)), as_solved(tr, ("t6h",))],
                     ignore_index=True)
    sel = sel[sel.family.isin(MODEL_FAMILIES + RULE_FAMILIES)]
    test = test[test.family.isin(MODEL_FAMILIES + RULE_FAMILIES)]
    policies = sorted(set(sel.policy) & set(test.policy))
    missing = (set(sel.policy) | set(test.policy)) - set(policies)
    if missing:
        raise SystemExit(f"policies on one side only: {sorted(missing)[:5]} ...")
    fam = sel.drop_duplicates("policy").set_index("policy").family.reindex(policies).to_numpy()
    cols = {f: np.flatnonzero(fam == f) for f in MODEL_FAMILIES + RULE_FAMILIES}
    Sb, Sn, s_test = matrix(sel, policies)
    Tb, Tn, _ = matrix(test, policies)
    print(f"selection: {len(Sb)} regressions, {len(Sn)} noise (T6 + T6b); held out: {len(Tb)}, {len(Tn)} (T6h); "
          f"{len(policies)} settings")
    lab_sel = sel.drop_duplicates("summary_id").set_index("summary_id")
    sb_test = s_test[lab_sel.label.reindex(s_test.index) == "bad"].to_numpy()
    sn_test = s_test[lab_sel.label.reindex(s_test.index) == "noise"].to_numpy()

    def choose(det, wrong, f, budget):
        c = cols[f]
        ok = np.flatnonzero(wrong[c] <= budget + 1e-12)
        if not len(ok):
            return None
        names = np.asarray(policies)[c[ok]]
        order = np.lexsort((names, wrong[c[ok]], -det[c[ok]]))
        return c[ok[order[0]]]

    def strat(idx_groups, rng):
        return np.concatenate([rng.choice(g, len(g)) for g in idx_groups])

    groups_b = [np.flatnonzero(sb_test == t) for t in sorted(set(sb_test))]
    groups_n = [np.flatnonzero(sn_test == t) for t in sorted(set(sn_test))]
    rng = np.random.default_rng(SEED)
    draws = [(strat(groups_b, rng), strat(groups_n, rng), rng.choice(len(Tb), len(Tb)), rng.choice(len(Tn), len(Tn)))
             for _ in range(REPS)]
    points, rows = [], []
    for budget in BUDGETS:
        det_s, wrong_s = Sb.mean(0), Sn.mean(0)
        pick = {f: choose(det_s, wrong_s, f, budget) for f in cols}
        held = {f: None if c is None else (Tb[:, c].mean(), Tn[:, c].mean()) for f, c in pick.items()}
        det_t, wrong_t = Tb.mean(0), Tn.mean(0)
        oracle = {f: choose(det_t, wrong_t, f, budget) for f in cols}  # chosen on T6h itself, for reference
        for f, c in pick.items():
            o = oracle[f]
            points.append({"budget": budget, "family": f, "chosen_on_t6_t6b": None if c is None else policies[c],
                           "selection_detected": None if c is None else det_s[c],
                           "selection_wrong": None if c is None else wrong_s[c],
                           "heldout_detected": None if c is None else held[f][0],
                           "heldout_wrong": None if c is None else held[f][1],
                           "best_on_t6h_itself": None if o is None else policies[o],
                           "t6h_itself_detected": None if o is None else det_t[o],
                           "t6h_itself_wrong": None if o is None else wrong_t[o]})
        boots = []
        for ib, inn, jb, jn in draws:
            d, w = Sb[ib].mean(0), Sn[inn].mean(0)
            tb, tn = Tb[jb], Tn[jn]
            boots.append({f: None if (c := choose(d, w, f, budget)) is None else (tb[:, c].mean(), tn[:, c].mean())
                          for f in cols})
        for sf, rf in itertools.product(MODEL_FAMILIES, RULE_FAMILIES):
            row = {"budget": budget, "model_family": sf, "rule_family": rf,
                   "model_setting": None if pick[sf] is None else policies[pick[sf]],
                   "rule_setting": None if pick[rf] is None else policies[pick[rf]]}
            if held[sf] is None or held[rf] is None:
                rows.append({**row, "verdict": "no setting within the budget on T6 + T6b"})
                continue
            dd, dw = held[sf][0] - held[rf][0], held[sf][1] - held[rf][1]
            ok = [b for b in boots if b[sf] is not None and b[rf] is not None]
            bd = np.array([b[sf][0] - b[rf][0] for b in ok])
            bw = np.array([b[sf][1] - b[rf][1] for b in ok])
            d_lo, d_hi = np.quantile(bd, [0.025, 0.975])
            w_lo, w_hi = np.quantile(bw, [0.025, 0.975])
            d90, w90 = np.quantile(bd, [0.05, 0.95]), np.quantile(bw, [0.05, 0.95])  # D82: TOST at 5% per side
            rows.append({**row, "model_detected": held[sf][0], "model_wrong": held[sf][1],
                         "rule_detected": held[rf][0], "rule_wrong": held[rf][1],
                         "detected_diff": dd, "detected_diff_lo": d_lo, "detected_diff_hi": d_hi,
                         "wrong_diff": dw, "wrong_diff_lo": w_lo, "wrong_diff_hi": w_hi,
                         "verdict": _verdict(d_lo, d_hi, w_lo, w_hi, dd, dw), "resamples_used": len(ok),
                         "detected_diff_lo90": d90[0], "detected_diff_hi90": d90[1],
                         "wrong_diff_lo90": w90[0], "wrong_diff_hi90": w90[1],
                         **{f"detection_equivalent_within_{m}pts": bool(-m / 100 < d90[0] and d90[1] < m / 100)
                            for m in EQUIV_MARGINS}})
    pts, dec = pd.DataFrame(points), pd.DataFrame(rows)
    pts.to_csv(CAL_RESULTS / "heldout_budget_points.csv", index=False, float_format="%.4g")
    dec.to_csv(CAL_RESULTS / "heldout_budget_decisions.csv", index=False, float_format="%.4g")
    for budget in BUDGETS:
        print(f"\n=== budget {budget:.0%}: chosen on T6 + T6b, scored on T6h ===")
        for r in pts[pts.budget == budget].itertuples():
            if pd.isna(r.chosen_on_t6_t6b):
                print(f"  {r.family:<24} no setting within the budget on T6 + T6b")
                continue
            print(f"  {r.family:<24} {r.selection_detected:6.1%} / {r.selection_wrong:5.1%} -> held out "
                  f"{r.heldout_detected:6.1%} / {r.heldout_wrong:5.1%}   ({r.chosen_on_t6_t6b})")
        if "detected_diff" not in dec:  # D96: no model or rule met any budget, so nothing to compare
            continue
        for r in dec[(dec.budget == budget) & dec.detected_diff.notna()].itertuples():
            print(f"  {r.model_family:<24} - {r.rule_family:<5} detection {r.detected_diff:+.3f} "
                  f"[{r.detected_diff_lo:+.3f}, {r.detected_diff_hi:+.3f}], wrong flags {r.wrong_diff:+.3f} "
                  f"[{r.wrong_diff_lo:+.3f}, {r.wrong_diff_hi:+.3f}]  {r.verdict}")


if __name__ == "__main__":
    main()
