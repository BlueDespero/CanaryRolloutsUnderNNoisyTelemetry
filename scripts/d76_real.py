"""Decision D76 items 1-3 on the real labelled tests (post hoc, docs/plans/d76-analyses.md).

Subcommands, in order:

- ``traces``: every filter over every case of T6, T6b, T7, T8 and T6h at both drifts. One
  pass per (case, filter) gives SARSOP's alarm and P(bad) after every window. Writes
  results/<cal>/d76_case_traces.csv (one row per case and filter). Checks that the symbol
  filters reproduce the registered SARSOP rows and the D75 AUC scores exactly.
- ``pooled``: items 1 and 2, the D74-style case-weighted pooling over T6-T8 and T6h alone,
  each filter against the tuned rules and against its symbol version -> d76_pooled_{rates,decisions}.csv.
- ``auc``: item 1, the D75 A1 audit with the new filters' P(bad) added -> d76_auc_{auc,contrasts}.csv.
- ``dial``: item 3a on Mozilla (T6 and T6b, fitted drift): thresholds on P(bad) against
  the SPRT, CUSUM and GLR grids -> d76_dial_mozilla_{points,decisions}.csv; item 3b, the
  wider price sweep -> d76_price_mozilla.csv; and T6h alone -> d76_dial_t6h_{points,decisions}.csv.

Filters (``FILTERS``): static, onset (q 0.002) and offset+onset SARSOP, each with the
symbol filter, the raw-number filter (Normal) and its Student-t check; and the fine
12-level alphabet (static and onset, symbols). T7's errors-only view cannot see the
latency offset, so its offset+onset rows are the onset rows (checked to 1e-9).

Usage: OMP_NUM_THREADS=1 CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/d76_real.py
       traces|pooled|auc|dial
"""

from __future__ import annotations

import argparse
import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import d75_curves
import d75_stats
import d76_solve as ds
import nightly_crash_test as t7
import numpy as np
import pandas as pd
from cusum import GRID as CUSUM_GRID
from cusum import label as cusum_label
from evidence_audit import segments
from fair_tests import REPS, STAGE, OffsetReplayer, _verdict, main_solution
from latency_only import LatencyReplayer, sarsop_latency
from offset_model import OFFSET_PRIOR, OFFSETS
from onset_real import Q_MAIN, OnsetViewReplayer, onset_view
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS

from canary import experiment as ex
from canary import replay
from canary.models import onset as on
from canary.models.latency_only import latency_map, latency_only
from canary.policies import AlphaVectorPolicy, CusumPolicy
from canary.rawfilter import RawAlphaPolicy

SEED_D76 = 77
TESTS = ("t6", "t6b", "t7", "t8", "t6h")
POOLED = ("t6", "t6b", "t7", "t8")
VIEW = {"t6": "latency", "t6b": "latency", "t6h": "latency", "t7": "error", "t8": "latency"}
REGISTERED = {"t6": "latency_only_t6", "t6b": "perfherder_t6b", "t7": "nightly_crash", "t8": "rust",
              "t6h": "heldout_t6h"}
ONSET_RUNS = {"t6": "onset_real_t6", "t6b": "onset_real_t6b", "t7": "onset_real_t7", "t8": "onset_real_t8",
              "t6h": "heldout_t6h"}
MODELS = ("static", "onset", "offset+onset")
MODES = {"symbols": None, "raw": "normal", "raw t3": "t3"}
FILTERS = tuple(f"{m} / {mode}" for m in MODELS for mode in MODES) + ("fine static / symbols", "fine onset / symbols")
THETAS = 1 / (1 + np.exp(-np.linspace(np.log(0.01 / 0.99), np.log(0.999 / 0.001), 40)))
H = 3600


class OffsetOnsetLatencyReplayer(OffsetReplayer):
    """D75 #3's offset+onset model in the latency-only view, with D61's 56-state start belief."""

    def __init__(self, params, stage):
        super().__init__(params, stage)
        from canary.models import canary as cm
        self.index = latency_map(tuple(cm.canary_pomdp(params).observations))[1]

    def build_model(self, params):
        return latency_only(on.onset_offset_pomdp(params, Q_MAIN, OFFSETS, OFFSET_PRIOR))[0]

    def symbol(self, params, errors, latency_shift):
        return int(self.index[super().symbol(params, errors, latency_shift)])


def setup(filt: str, view: str, drift: float):
    """(replayer, policy) for one filter in one evidence view."""
    model, mode = filt.split(" / ")
    sp = main_solution(drift).sarsop_params
    offsets = (0.0,)
    if model == "static":
        rep = LatencyReplayer(sp, STAGE) if view == "latency" else t7.ErrorReplayer(sp, STAGE)
        alphas = (sarsop_latency(drift) if view == "latency" else t7.sarsop_errors(drift))["policy"]
    elif model == "onset" or (model == "offset+onset" and view == "error"):
        rep = OnsetViewReplayer(sp, STAGE, Q_MAIN, view)
        alphas = onset_view(drift, Q_MAIN, view)["policy"]
    elif model == "offset+onset":
        rep = OffsetOnsetLatencyReplayer(sp, STAGE)
        alphas = ds.solved("offset+onset", drift, "latency")["policy"]
        offsets = OFFSETS
    elif model == "fine static":
        fp = ds.fine_params(drift)
        rep = LatencyReplayer(fp, STAGE) if view == "latency" else t7.ErrorReplayer(fp, STAGE)
        alphas = ds.solved("fine static", drift, view)["policy"]
    elif model == "fine onset":
        rep = OnsetViewReplayer(ds.fine_params(drift), STAGE, Q_MAIN, view)
        alphas = ds.solved("fine onset", drift, view)["policy"]
    else:
        raise ValueError(filt)
    if MODES[mode] is None:
        return rep, AlphaVectorPolicy(alphas, name=filt)
    return rep, RawAlphaPolicy(alphas, name=filt, view=view, offsets=offsets, tail=MODES[mode])


def solve_ready(test: str, drift: float, filt: str) -> bool:
    """Whether the filter's D76 solve is cached (traces never start a solve)."""
    model = filt.split(" / ")[0]
    view = VIEW[test]
    if model == "offset+onset" and view == "latency":
        return ds.cached("offset+onset", drift, "latency")
    if model.startswith("fine"):
        return ds.cached(model, drift, view)
    return True


def case_row(test, drift, filt, sid, label, t0, w, pb, rb) -> dict:
    idx = replay.first_true(rb)
    times = w.time.to_numpy(float)
    t_alarm = None if idx is None else (times[0] if idx < 0 else times[idx])
    after = t_alarm is not None and t_alarm >= t0
    pre = int((times < t0).sum())
    alarm_t = np.concatenate([[times[0]], times])  # alarm time of each trace position
    post = alarm_t >= t0
    return {"test": test, "main_drift": drift, "filter": filt, "case": sid,
            "summary_id": sid.split("-", 1)[1] if test in ("t6", "t6b", "t6h") else sid, "label": label,
            "windows": len(w), "flagged_after": after, "false_alarm": t_alarm is not None and not after,
            "pre_windows_observed": pre if t_alarm is None or after else int((times < t_alarm).sum()),
            "delay_h": (t_alarm - t0) / H if after else np.nan,
            "pbad_pre_max": float(pb[~post].max()) if (~post).any() else -np.inf,
            "pbad_post_max": float(pb[post].max()) if post.any() else -np.inf}


def _trace_job(job) -> list[dict]:
    test, drift, filt = job
    rep, pol = setup(filt, VIEW[test], drift)
    rows = []
    for sid, label, t0, w in segments(test, drift):
        pb, rb = rep.trace(pol, w)
        rows.append(case_row(test, drift, filt, sid, label, t0, w, pb, rb))
    return rows


def cmd_traces() -> None:
    out = CAL_RESULTS / "d76_case_traces.csv"
    ckpt = ds.CACHE / "case_traces_checkpoint.csv"  # kept out of results/ while the run is going
    src = ckpt if ckpt.exists() else out
    done = pd.read_csv(src) if src.exists() else pd.DataFrame()
    seen = set(zip(done.test, done.main_drift, done["filter"])) if len(done) else set()
    jobs = [j for j in itertools.product(TESTS, MAIN_DRIFTS, FILTERS) if j not in seen]
    waiting = [j for j in jobs if not solve_ready(*j)]
    jobs = [j for j in jobs if solve_ready(*j)]
    if waiting:
        print(f"{len(waiting)} jobs wait for d76_solve.py; rerun traces when it has finished", flush=True)
    with ProcessPoolExecutor(min(3, os.cpu_count() or 1)) as pool:
        for f in as_completed([pool.submit(_trace_job, j) for j in jobs]):
            rows = f.result()
            done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True)
            ckpt.parent.mkdir(parents=True, exist_ok=True)
            done.to_csv(ckpt, index=False, float_format="%.17g")  # full precision for the AUCs
            print(f"{rows[0]['test']} drift {rows[0]['main_drift']:g} {rows[0]['filter']}: {len(rows)} cases",
                  flush=True)
    if waiting:  # nonzero exit: run_all keeps the step open and restores the committed traces
        raise SystemExit(f"{len(waiting)} trace jobs still wait for d76_solve.py")
    done = done.sort_values(["test", "main_drift", "filter", "case"]).reset_index(drop=True)
    done.to_csv(out, index=False, float_format="%.17g")
    check(done)
    ckpt.unlink(missing_ok=True)  # finished: a later run (run_all --fresh) starts from scratch


def check(tr: pd.DataFrame) -> None:
    """The symbol filters must reproduce the registered SARSOP rows and D75's P(bad) scores."""
    bad = 0
    for test in TESTS:
        for filt, file, name in (("static / symbols", REGISTERED[test], "SARSOP"),
                                 ("onset / symbols", ONSET_RUNS[test],
                                  "SARSOP onset" if test == "t6h" else "SARSOP")):
            reg = pd.read_csv(CAL_RESULTS / f"{file}_runs.csv")
            reg = reg[(reg.policy == name) & (reg.get("hazard", Q_MAIN) == Q_MAIN)]
            got = tr[(tr.test == test) & (tr["filter"] == filt)]
            m = got.merge(reg.astype({"summary_id": str}), on=["main_drift", "summary_id"], suffixes=("", "_reg"))
            diff = (m.flagged_after != m.flagged_after_reg) | (m.false_alarm != m.false_alarm_reg)
            print(f"check {test} {filt}: {len(m)} of {len(got)} cases matched, {int(diff.sum())} differ")
            bad += int(diff.sum()) + (len(m) != len(got)) + (len(m) == 0)
    scores = pd.read_csv(CAL_RESULTS / "evidence_auc_scores.csv")
    for filt, col in (("static / symbols", "static P(bad)"), ("onset / symbols", "onset P(bad)")):
        m = tr[tr["filter"] == filt].merge(scores, on=["test", "main_drift", "case"])
        err = np.abs(m.pbad_post_max - m[col]).max()
        print(f"check AUC score {filt}: {len(m)} cases, max difference {err:.2e}")
        bad += len(m) == 0 or not err <= 1e-9  # an empty merge or a NaN fails too
    t7o = tr[(tr.test == "t7") & tr["filter"].isin(["onset / raw", "offset+onset / raw"])]
    spread = t7o.groupby(["main_drift", "case"]).pbad_post_max.agg(np.ptp).max()
    print(f"check T7 offset+onset = onset (raw): max difference {spread:.2e}")
    bad += not spread <= 1e-9
    if bad:
        raise SystemExit(f"CHECKS FAILED ({bad})")
    print("checks passed")


# ----------------------------------------------------------------------------- pooled (items 1 and 2)

def runs_for(tr: pd.DataFrame, filt: str, test: str) -> pd.DataFrame:
    """The filter's rows as "SARSOP", the registered tuned rules, and every other filter as a reference."""
    reg = pd.read_csv(CAL_RESULTS / f"{REGISTERED[test]}_runs.csv").astype({"summary_id": str})
    reg = reg[reg.kind == "tuned"]
    g = tr[tr.test == test]
    mine = g[g["filter"] == filt].assign(policy="SARSOP", kind="SARSOP")
    refs = g[g["filter"] != filt].assign(policy=lambda d: "ref: " + d["filter"], kind="reference")
    cols = ["main_drift", "policy", "kind", "summary_id", "label", "flagged_after"]
    return pd.concat([mine[cols], refs[cols], reg[cols]], ignore_index=True)


def pooled_tables(per: dict, drift: float, variant: str, tests, rng) -> tuple[list, list]:
    """D74 part B's arithmetic (case-weighted pooling; bootstrap within test-by-class strata)."""
    rules = sorted(set.intersection(*(set(f["bad"].columns) for f in per.values())) - {"SARSOP"})
    idx = {t: {c: rng.integers(0, len(per[t][c]), size=(REPS, len(per[t][c]))) for c in ("bad", "noise")}
           for t in tests}
    rates, decisions, point, boot = [], [], {}, {}
    name = "pooled (cases)" if len(tests) > 1 else tests[0]
    for p in ["SARSOP", *rules]:
        for c in ("bad", "noise"):
            vals = {t: per[t][c][p].to_numpy() for t in tests}
            total = sum(len(v) for v in vals.values())
            point[p, c] = sum(v.sum() for v in vals.values()) / total
            boot[p, c] = sum(vals[t][idx[t][c]].sum(axis=1) for t in tests) / total
        rates.append({"variant": variant, "main_drift": drift, "test": name, "policy": p,
                      "detected_share": point[p, "bad"], "wrong_flag_share": point[p, "noise"],
                      "n_bad": sum(len(per[t]["bad"]) for t in tests), "n_noise": sum(len(per[t]["noise"]) for t in tests)})
    for r in rules:
        dd, dw = point["SARSOP", "bad"] - point[r, "bad"], point["SARSOP", "noise"] - point[r, "noise"]
        d_lo, d_hi = np.quantile(boot["SARSOP", "bad"] - boot[r, "bad"], [0.025, 0.975])
        w_lo, w_hi = np.quantile(boot["SARSOP", "noise"] - boot[r, "noise"], [0.025, 0.975])
        decisions.append({"variant": variant, "main_drift": drift, "test": name, "rule": r, "detected_diff": dd,
                          "detected_diff_lo": d_lo, "detected_diff_hi": d_hi, "wrong_flag_diff": dw,
                          "wrong_flag_diff_lo": w_lo, "wrong_flag_diff_hi": w_hi,
                          "verdict": _verdict(d_lo, d_hi, w_lo, w_hi, dd, dw)})
    return rates, decisions


def flags(runs: pd.DataFrame, drift: float) -> dict:
    g = runs[np.isclose(runs.main_drift, drift)]
    piv = g.pivot_table(index="summary_id", columns="policy", values="flagged_after", aggfunc="first").astype(float)
    lab = g.drop_duplicates("summary_id").set_index("summary_id").label
    return {c: piv.loc[lab[lab == c].index] for c in ("bad", "noise")}


def cmd_pooled() -> None:
    tr = pd.read_csv(CAL_RESULTS / "d76_case_traces.csv", dtype={"summary_id": str})
    rates, decisions = [], []
    for filt in FILTERS:
        for drift in MAIN_DRIFTS:
            rng = np.random.default_rng(SEED_D76)
            per = {t: flags(runs_for(tr, filt, t), drift) for t in TESTS}
            for tests in (POOLED, ("t6h",)):
                r, d = pooled_tables({t: per[t] for t in tests}, drift, filt, tests, rng)
                rates += r
                decisions += d
    rates, dec = pd.DataFrame(rates), pd.DataFrame(decisions)
    rates.to_csv(CAL_RESULTS / "d76_pooled_rates.csv", index=False, float_format="%.4g")
    dec.to_csv(CAL_RESULTS / "d76_pooled_decisions.csv", index=False, float_format="%.4g")
    for (test, drift), g in dec.groupby(["test", "main_drift"], sort=False):
        print(f"\n=== {test}, drift {drift:g} ===")
        for filt in FILTERS:
            me = rates[(rates.variant == filt) & (rates.test == test) & np.isclose(rates.main_drift, drift)
                       & (rates.policy == "SARSOP")].iloc[0]
            gd = g[(g.variant == filt) & ~g.rule.str.startswith("ref: ")]
            c = gd.verdict.value_counts()
            sprt = gd[gd.rule.str.contains("SPRT")].iloc[0]
            print(f"  {filt:<26} {me.detected_share:6.1%} / {me.wrong_flag_share:6.1%}  better {c.get('SARSOP better', 0)}, "
                  f"rule better {c.get('rule better', 0)}, tie {c.get('no clear difference', 0)};  vs SPRT "
                  f"{sprt.detected_diff:+.3f} [{sprt.detected_diff_lo:+.3f}, {sprt.detected_diff_hi:+.3f}] / "
                  f"{sprt.wrong_flag_diff:+.3f} [{sprt.wrong_flag_diff_lo:+.3f}, {sprt.wrong_flag_diff_hi:+.3f}] "
                  f"{sprt.verdict}")
        for filt in FILTERS:
            model, mode = filt.split(" / ")
            if mode == "symbols":
                continue
            r = g[(g.variant == filt) & (g.rule == f"ref: {model} / symbols")].iloc[0]
            print(f"  {filt:<26} minus symbols: detection {r.detected_diff:+.3f} [{r.detected_diff_lo:+.3f}, "
                  f"{r.detected_diff_hi:+.3f}], wrong flags {r.wrong_flag_diff:+.3f} [{r.wrong_flag_diff_lo:+.3f}, "
                  f"{r.wrong_flag_diff_hi:+.3f}]  {r.verdict}")
        r = g[(g.variant == "offset+onset / symbols") & (g.rule == "ref: onset / symbols")].iloc[0]
        print(f"  offset+onset minus onset (symbols): detection {r.detected_diff:+.3f} [{r.detected_diff_lo:+.3f}, "
              f"{r.detected_diff_hi:+.3f}], wrong flags {r.wrong_flag_diff:+.3f} [{r.wrong_flag_diff_lo:+.3f}, "
              f"{r.wrong_flag_diff_hi:+.3f}]  {r.verdict}")


# ----------------------------------------------------------------------------- AUC (item 1)

def cmd_auc() -> None:
    tr = pd.read_csv(CAL_RESULTS / "d76_case_traces.csv")
    wide = tr.pivot_table(index=["test", "main_drift", "case", "label"], columns="filter",
                          values="pbad_post_max", aggfunc="first").reset_index()
    old = pd.read_csv(CAL_RESULTS / "evidence_auc_scores.csv")[["test", "main_drift", "case", "Wald sum", "CUSUM", "GLR"]]
    scores = wide.merge(old, on=["test", "main_drift", "case"])
    d75_stats.SCORES = (*FILTERS, "CUSUM", "Wald sum", "GLR")
    d75_stats.CONTRASTS = tuple((f"{m} / {mode}", f"{m} / symbols") for m in MODELS for mode in ("raw", "raw t3")) + \
        tuple((f"{m} / raw", "GLR") for m in MODELS) + tuple((f"{m} / raw", "CUSUM") for m in MODELS) + \
        (("fine static / symbols", "static / symbols"), ("fine onset / symbols", "onset / symbols"),
         ("offset+onset / symbols", "onset / symbols"))
    rng = np.random.default_rng(SEED_D76)
    a1, c1 = d75_stats.auc_tables(scores, POOLED, "pooled", rng, MAIN_DRIFTS, REPS)
    a2, c2 = d75_stats.auc_tables(scores, ("t6h",), "t6h (alone)", rng, MAIN_DRIFTS, REPS)
    auc = pd.DataFrame(a1 + [r for r in a2 if r["test"] == "t6h"])
    con = pd.DataFrame(c1 + [r for r in c2 if r["test"] == "t6h"])
    auc.to_csv(CAL_RESULTS / "d76_auc_auc.csv", index=False, float_format="%.4g")
    con.to_csv(CAL_RESULTS / "d76_auc_contrasts.csv", index=False, float_format="%.4g")
    for drift in MAIN_DRIFTS:
        print(f"\ndrift {drift:g}")
        for t in ("pooled", "t6h"):
            g = auc[np.isclose(auc.main_drift, drift) & (auc.test == t)]
            print(f"  {t}: " + ", ".join(f"{r.score} {r.auc:.3f} [{r.auc_lo:.3f}, {r.auc_hi:.3f}]" for r in g.itertuples()))
            for r in con[np.isclose(con.main_drift, drift) & (con.test == t)].itertuples():
                print(f"    {r.contrast:<46} {r.diff:+.3f} [{r.diff_lo:+.3f}, {r.diff_hi:+.3f}] {r.verdict}")


# ----------------------------------------------------------------------------- dial (item 3)

DIAL_FILTERS = tuple(f"{m} / {mode}" for m in MODELS for mode in ("symbols", "raw"))


def dial_rows(tr: pd.DataFrame, test_ids) -> pd.DataFrame:
    """One row per (threshold setting, case): roll back when P(bad) > theta (B7's rule on each filter's belief)."""
    rows = []
    for filt in DIAL_FILTERS:
        g = tr[(tr["filter"] == filt) & tr.test.isin(test_ids) & np.isclose(tr.main_drift, MAIN_DRIFTS[0])]
        for th in THETAS:
            fa = g.pbad_pre_max.to_numpy() > th
            rows.append(pd.DataFrame({"policy": f"{filt} P(bad) > {th:.4g}", "family": f"dial {filt}",
                                      "summary_id": g.case.to_numpy(), "label": g.label.to_numpy(),
                                      "flagged_after": ~fa & (g.pbad_post_max.to_numpy() > th), "false_alarm": fa}))
    return pd.concat(rows, ignore_index=True)


def price_rows() -> pd.DataFrame:
    """Item 3b: static latency-only SARSOP at each false-rollback cost on T6 and T6b (fitted drift)."""
    rows = []
    for cost in ds.COSTS:
        p, _ = ds.build("price static", MAIN_DRIFTS[0], "latency", cost)
        rep, pol = LatencyReplayer(p, STAGE), AlphaVectorPolicy(ds.solved("price static", MAIN_DRIFTS[0], "latency", cost)["policy"])
        for test in ("t6", "t6b"):
            for sid, label, t0, w in segments(test, MAIN_DRIFTS[0]):
                idx = rep.run(pol, w)
                t_alarm = None if idx is None else (w.time.iloc[0] if idx < 0 else w.time.iloc[idx])
                rows.append({"policy": f"SARSOP static (false rollback {cost:g})", "family": "price sweep",
                             "cost": cost, "summary_id": sid, "label": label,
                             "flagged_after": t_alarm is not None and t_alarm >= t0,
                             "false_alarm": t_alarm is not None and t_alarm < t0})
    return pd.DataFrame(rows)


def t6h_grid_rows() -> pd.DataFrame:
    """The SPRT and CUSUM grids (as D74 part C) and the GLR grid (as D75 #5) on T6h, fitted drift."""
    base = LatencyReplayer(main_solution(MAIN_DRIFTS[0]).params, STAGE)
    pols = [(p.name, "SPRT", p) for _, p in ex.configurations(ex.GRID["B6 SPRT"])]
    pols += [(cusum_label(h, b, c), "CUSUM", CusumPolicy(h=h, bake=b, clear=c, name=cusum_label(h, b, c)))
             for h, b, c in itertools.product(*CUSUM_GRID.values())]
    segs = segments("t6h", MAIN_DRIFTS[0])
    rows = []
    for name, fam, pol in pols:
        for sid, label, t0, w in segs:
            idx = base.run(pol, w)
            t_alarm = None if idx is None else (w.time.iloc[0] if idx < 0 else w.time.iloc[idx])
            rows.append({"policy": name, "family": fam, "summary_id": sid, "label": label,
                         "flagged_after": t_alarm is not None and t_alarm >= t0,
                         "false_alarm": t_alarm is not None and t_alarm < t0})
    sc = pd.read_csv(CAL_RESULTS / "evidence_auc_scores.csv")
    sc = sc[(sc.test == "t6h") & np.isclose(sc.main_drift, MAIN_DRIFTS[0])]
    for h in d75_curves.GLR_GRID:
        rows += [{"policy": f"GLR > {h:.4g}", "family": "GLR", "summary_id": r.case, "label": r.label,
                  "flagged_after": (r["GLR pre"] < h) and (r.GLR >= h), "false_alarm": r["GLR pre"] >= h}
                 for _, r in sc.iterrows()]
    return pd.DataFrame(rows)


def cmd_dial() -> None:
    tr = pd.read_csv(CAL_RESULTS / "d76_case_traces.csv")
    fams = tuple(f"dial {f}" for f in DIAL_FILTERS)
    # Mozilla T6 + T6b: the D74/D75 grids (SPRT, CUSUM, GLR) are in the D75 runs; their ids are "t6-<id>"
    grids = d75_curves.all_runs()
    grids = grids[grids.family.isin(["SPRT", "CUSUM", "GLR"])]
    dial = dial_rows(tr, ("t6", "t6b"))
    price = price_rows()
    price.to_csv(CAL_RESULTS / "d76_price_mozilla.csv", index=False)
    pts = price.groupby(["cost"]).apply(lambda g: pd.Series({
        "detected": g[g.label == "bad"].flagged_after.mean(), "wrong": g[g.label == "noise"].flagged_after.mean()}),
        include_groups=False)
    print("price sweep (static SARSOP, T6+T6b, fitted drift):")
    print(pts.to_string(float_format=lambda x: f"{x:.3f}"))
    runs = pd.concat([grids, dial, price.drop(columns="cost")], ignore_index=True)
    print("\n=== Mozilla T6 + T6b ===")
    d75_curves.analyse(runs, (*fams, "price sweep", "SPRT", "CUSUM", "GLR"), (*fams, "price sweep"),
                       ("SPRT", "CUSUM", "GLR"), "d76_dial_mozilla", SEED_D76)
    print("\n=== T6h alone ===")
    runs = pd.concat([t6h_grid_rows(), dial_rows(tr, ("t6h",))], ignore_index=True)
    d75_curves.analyse(runs, (*fams, "SPRT", "CUSUM", "GLR"), fams, ("SPRT", "CUSUM", "GLR"), "d76_dial_t6h",
                       SEED_D76)


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    commands = {"traces": cmd_traces, "pooled": cmd_pooled, "auc": cmd_auc, "dial": cmd_dial}
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
