"""Decision D57: the statistics package for the paper (iteration 5 results).

1. **Multiple comparisons.** Every margin "SARSOP minus the best tuned rule" the paper
   reports (24 sweep scenarios, 28 wrong-model worlds, 18 price settings, the 2 CUSUM
   comparisons) is one test of "SARSOP is better". Each gets a one-sided p-value from its
   paired z = margin / SE, and the family is corrected with Holm's step-down method
   (Holm 1979), which keeps the chance of even one false "win" at 5%.
2. **Ties as equivalence.** A margin whose 95% interval contains 0 is a "tie", which may
   only mean too few releases. Two one-sided tests (TOST, Schuirmann 1987) check whether
   the margin lies within +/-0.5 outage-min per 100 releases (the most any monitor could
   add over SARSOP, ``value_ceiling.py``): "equivalent" if the 90% interval is inside that
   band, "inconclusive" otherwise.
3. **Wilson intervals** (Wilson 1927) for the main scenarios' small percentages (healthy
   releases rolled back, bugs shipped), which a normal interval handles badly near 0%.
4. **IBM incidents (T2) by incident.** The 175 runs per policy are 25 incidents x 7 data
   centres, so runs of one incident are not independent. A cluster bootstrap resamples
   incidents (2,000 resamples) for the detected share, the false-alarm rate, and paired
   differences from SARSOP.
5. **Ablation ladder.** The main scenarios' policies from the simplest belief use to SARSOP,
   each with its share of the attainable gain and the practitioner measures.

T1's block bootstrap is in ``real_windows.block_bootstrap_means`` (columns of
``real_false_alarms.csv``). Writes results/iter5/stats_margins.csv, stats_rates.csv,
stats_ibm.csv and stats.md.
Usage: uv run python scripts/paper_stats.py
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results" / os.environ.get("CANARY_CALIBRATION", "iter5")  # iter5 or iter5r (D58)
UNIT = 0.049 * 60 * 100  # one score unit in outage-equivalent minutes per 100 releases (D9)
EQUIV = 0.5 / UNIT  # +/-0.5 outage-min per 100 releases, in score units
N_EVAL = 1500  # evaluation releases per health state (run_iter2.py)
BOOT = 2000


def margins(like_for_like: bool = False) -> pd.DataFrame:
    """SARSOP minus the best rule in every reported comparison.

    Default: the pre-registered pairing (SARSOP on its tuned symbols against rules on the 9
    default ones). ``like_for_like`` (D88): SARSOP on the same 9 default symbols as the rules.
    """
    m, se, vs = (("fixed_minus_best_baseline", "fixed_minus_best_baseline_se", "best_baseline_9") if like_for_like
                 else ("sarsop_minus_best_baseline", "sarsop_minus_best_baseline_se", "best_baseline"))
    rows = []
    for c in json.loads((RES / "sweep_checks.json").read_text()):
        knob = c["varied"]
        label = "main" if knob == "main" else f"{knob} = {c[knob]}"
        rows.append({"family": "sweep", "main_drift": c["drift"],
                     "case": label if knob != "drift" else f"drift {c['drift']:g} (drift sweep point)",
                     "versus": c[vs], "margin": c[m], "se": c[se], "post_hoc": False})
    for c in json.loads((RES / "misspec_checks.json").read_text())["misspecified"]:
        rows.append({"family": "wrong-model world", "main_drift": c["main_drift"], "case": c["world"],
                     "versus": c[vs], "margin": c[m], "se": c[se], "post_hoc": bool(c.get("post_hoc"))})
    for c in json.loads((RES / "costs_checks.json").read_text()):
        rows.append({"family": "price", "main_drift": c["main_drift"], "case": f"{c['price']} = {c['value']}",
                     "versus": c[vs], "margin": c[m], "se": c[se], "post_hoc": False})
    cusum = pd.read_csv(RES / "cusum_table.csv")
    cm_, cs_ = ("fixed_minus_policy", "se_fixed_paired") if like_for_like else ("sarsop_minus_policy", "se_paired")
    for r in cusum[cusum.policy.str.startswith("B8")].itertuples():
        rows.append({"family": "CUSUM (D57)", "main_drift": r.main_drift, "case": "main", "versus": r.policy,
                     "margin": getattr(r, cm_), "se": getattr(r, cs_), "post_hoc": False})
    return verdicts(pd.DataFrame(rows))


def verdicts(t: pd.DataFrame) -> pd.DataFrame:
    """Add z, one-sided p, Holm, the 95% verdict and TOST to a table of margins with their SEs."""
    t = t.copy()
    t["z"] = t.margin / t.se
    t["p_one_sided"] = stats.norm.sf(t.z)
    t["p_holm"] = holm(t.p_one_sided.to_numpy())
    t["win_after_holm"] = t.p_holm < 0.05
    lo, hi = t.margin - 1.96 * t.se, t.margin + 1.96 * t.se
    t["verdict_95"] = np.where(lo > 0, "win", np.where(hi < 0, "loss", "tie"))
    lo90, hi90 = t.margin - 1.645 * t.se, t.margin + 1.645 * t.se
    t["tost"] = np.where(t.verdict_95 != "tie", "",
                         np.where((lo90 > -EQUIV) & (hi90 < EQUIV), "equivalent (+/-0.5)", "inconclusive"))
    for c in ("margin", "se"):
        t[f"{c}_min_per_100"] = t[c] * UNIT
    return t


def margins_first_look() -> pd.DataFrame:
    """D104: every policy watches one 1% window first (results/<cal>/first_look_margins.csv)."""
    f = pd.read_csv(RES / "first_look_margins.csv")
    return verdicts(f[["family", "main_drift", "case", "versus", "margin", "se", "post_hoc"]])


def holm(p: np.ndarray) -> np.ndarray:
    """Holm-adjusted p-values: the k-th smallest is multiplied by (m - k + 1), kept monotone, capped at 1."""
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for k, i in enumerate(order):
        running = max(running, min(1.0, (m - k) * p[i]))
        adj[i] = running
    return adj


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return np.nan, np.nan
    p = k / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return centre - half, centre + half


def rates() -> pd.DataFrame:
    sweep = pd.read_csv(RES / "sweep_table.csv")
    main = sweep[sweep.varied == "main"]
    cusum = pd.read_csv(RES / "cusum_table.csv")
    rows = []
    for drift, g in main.groupby("drift"):
        keep = g[~g.policy.str.endswith("[oracle-tuned]") & ~g.policy.isin(["QMDP", "FIB"])]
        c = cusum[np.isclose(cusum.main_drift, drift) & cusum.policy.str.startswith("B8")]
        for r in pd.concat([keep, c.assign(drift=drift)], ignore_index=True).itertuples():
            for col, what in (("false_rollback_rate", "healthy releases rolled back"),
                              ("escape_rate_regression", "mild bugs shipped"),
                              ("escape_rate_critical", "critical bugs shipped")):
                rate = getattr(r, col)
                k = int(round(rate * N_EVAL))
                lo, hi = wilson(k, N_EVAL)
                rows.append({"main_drift": drift, "policy": r.policy, "measure": what, "rate": rate,
                             "count": k, "n": N_EVAL, "wilson_lo": lo, "wilson_hi": hi})
    return pd.DataFrame(rows)


def ibm() -> pd.DataFrame:
    runs = pd.read_csv(RES / "ibm_incidents_runs.csv")
    rng = np.random.default_rng(57)
    rows = []
    for (drift, variant), g in runs.groupby(["main_drift", "variant"]):
        incidents = np.sort(g.incident.unique())
        draws = rng.integers(0, len(incidents), size=(BOOT, len(incidents)))
        # per incident x policy: detections, runs, false alarms, calm windows observed
        agg = g.groupby(["policy", "incident"]).agg(det=("detected", "sum"), n=("detected", "size"),
                                                    fa=("false_alarm", "sum"), pre=("pre_windows_observed", "sum"))
        per = {p: agg.loc[p].reindex(incidents).fillna(0).to_numpy() for p in agg.index.get_level_values(0).unique()}
        boot = {}
        for p, a in per.items():
            s = a[draws].sum(axis=1)  # [BOOT, 4]
            det = s[:, 0] / s[:, 1]
            fa = np.where(s[:, 3] > 0, 100 * s[:, 2] / np.maximum(s[:, 3], 1), np.nan)
            boot[p] = (det, fa)
            tot = a.sum(axis=0)
            rows.append({"main_drift": drift, "variant": variant, "policy": p, "measure": "detected share",
                         "value": tot[0] / tot[1], "lo": np.nanpercentile(det, 2.5), "hi": np.nanpercentile(det, 97.5)})
            if tot[3] > 0:
                rows.append({"main_drift": drift, "variant": variant, "policy": p,
                             "measure": "false alarms per 100 calm windows", "value": 100 * tot[2] / tot[3],
                             "lo": np.nanpercentile(fa, 2.5), "hi": np.nanpercentile(fa, 97.5)})
        ref = boot.get("SARSOP")
        for p, (det, fa) in boot.items():
            if p == "SARSOP" or ref is None:
                continue
            d = det - ref[0]
            tot, tot_s = per[p].sum(axis=0), per["SARSOP"].sum(axis=0)
            rows.append({"main_drift": drift, "variant": variant, "policy": p,
                         "measure": "detected share minus SARSOP's", "value": tot[0] / tot[1] - tot_s[0] / tot_s[1],
                         "lo": np.percentile(d, 2.5), "hi": np.percentile(d, 97.5)})
    return pd.DataFrame(rows)


LADDER = [  # (label, how to find the row) from the plain belief-free rule to SARSOP (D57 ablation ladder)
    ("QMDP (assumes the health is revealed after one step)", "QMDP"),
    ("FIB (looks one observation ahead)", "FIB"),
    ("belief threshold B7 (exact belief, no lookahead)", "B7 belief-threshold ("),
    ("CUSUM, tuned (evidence sum that forgets)", "B8"),
    ("SPRT, tuned (evidence sum, best rule)", "B6 SPRT ("),
    ("SARSOP on the default 9 symbols", "SARSOP [fixed 9 symbols]"),
    ("SARSOP on its tuned symbols", "SARSOP"),
    ("SARSOP as a points table (additive, rounded)", "additive"),
]


def ladder() -> pd.DataFrame:
    sweep = pd.read_csv(RES / "sweep_table.csv")
    vc = pd.read_csv(RES / "value_ceiling.csv")
    cusum = pd.read_csv(RES / "cusum_table.csv")
    dist = pd.read_csv(RES / "distilled_eval.csv")
    rows = []
    for drift in sorted(sweep[sweep.varied == "main"].drift.unique()):
        m = sweep[(sweep.varied == "main") & np.isclose(sweep.drift, drift)]
        m = m[~m.policy.str.contains("default|oracle")]
        ref = vc[np.isclose(vc.main_drift, drift) & (vc.kind == "reference")].set_index("row")["return"]
        span = ref["visible_oracle"] - ref["blind"]
        sarsop = m[m.policy == "SARSOP"].iloc[0]
        for label, key in LADDER:
            if key == "B8":
                r = cusum[np.isclose(cusum.main_drift, drift) & cusum.policy.str.startswith("B8")].iloc[0]
            elif key == "additive":
                r = dist[np.isclose(dist.main_drift, drift) & dist.policy.str.contains("additive")].iloc[0]
            elif key.endswith("("):
                r = m[m.policy.str.startswith(key)].iloc[0]
            else:
                r = m[m.policy == key].iloc[0]
            truncated = r.get("healthy_truncated_rate", 0.0)
            rows.append({"main_drift": drift, "step": label, "policy": r.policy, "return": r["return"],
                         "share_of_attainable_gain": (r["return"] - ref["blind"]) / span,
                         "behind_sarsop_min_per_100": (sarsop["return"] - r["return"]) * UNIT,
                         "healthy_rolled_back": r.false_rollback_rate, "mild_shipped": r.escape_rate_regression,
                         "healthy_never_shipped": truncated if pd.notna(truncated) else 0.0,
                         "minutes_to_ship": 5 * r.healthy_mean_steps, "harm_min_per_100": r.harm_minutes_per_100})
    return pd.DataFrame(rows)


def fmt_margin(m: float, se: float) -> str:
    return f"{m * UNIT:+.2f} ± {1.96 * se * UNIT:.2f}"


def report(m: pd.DataFrame, r: pd.DataFrame, b: pd.DataFrame, lad: pd.DataFrame) -> str:
    n = len(m)
    wins95 = int((m.verdict_95 == "win").sum())
    lines = ["# Statistics package (decision D57)", "",
             "Generated by `scripts/paper_stats.py` from the committed iteration 5 results. Margins are SARSOP "
             "minus the best tuned rule, in outage-equivalent minutes per 100 releases, ± a 95% paired interval.", "",
             "## 0. Ablation ladder (main scenarios)", "",
             "Each step adds one ingredient. Share of the attainable gain: 0% = the best plan that ignores "
             "telemetry, 100% = an oracle told about every visible bug (`value_ceiling.py`).", "",
             "| main drift | step | share of attainable gain | behind SARSOP (outage-min / 100) | healthy rolled back "
             "| healthy never shipped | mild bugs shipped | minutes to ship | harm (outage-min / 100) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for x in lad.itertuples():
        share = "— (never ships)" if x.healthy_never_shipped > 0.5 else f"{100 * x.share_of_attainable_gain:.0f}%"
        lines.append(f"| {x.main_drift:g} | {x.step} | {share} | "
                     f"{x.behind_sarsop_min_per_100:+.2f} | {100 * x.healthy_rolled_back:.1f}% | "
                     f"{100 * x.healthy_never_shipped:.1f}% | {100 * x.mild_shipped:.1f}% | {x.minutes_to_ship:.0f} | "
                     f"{x.harm_min_per_100:.1f} |")
    lines += ["", "QMDP and FIB hold almost every healthy release until the 2,000-step cap: they assume the "
              "health will be revealed for free, so waiting looks costless (the iteration 0 finding).", "",
              "## 1. Multiple comparisons (Holm)", "",
             f"- {n} margins: {', '.join(f'{k} {v}' for k, v in m.family.value_counts().items())}.",
             f"- 95% intervals: {wins95} wins, {int((m.verdict_95 == 'tie').sum())} ties, "
             f"{int((m.verdict_95 == 'loss').sum())} losses.",
             f"- After Holm's correction over all {n}: {int(m.win_after_holm.sum())} wins remain "
             f"(one-sided, family-wise error 5%).",
             f"- Smallest z among the main scenarios: {m[(m.case == 'main') & (m.family == 'sweep')].z.min():.1f}.",
             "", "## 2. Ties: equivalent or just underpowered? (TOST, ±0.5 outage-min / 100)", "",
             "| family | main drift | case | margin | verdict |", "|---|---|---|---|---|"]
    for t in m[m.verdict_95 != "win"].itertuples():
        drift = f"{t.main_drift:g}"
        lines.append(f"| {t.family} | {drift} | {t.case}{' (post hoc)' if t.post_hoc else ''} | "
                     f"{fmt_margin(t.margin, t.se)} | {t.verdict_95}{'; ' + t.tost if t.tost else ''} |")
    lines += ["", "## 3. Main-scenario percentages with Wilson 95% intervals", "",
              "| main drift | policy | healthy rolled back | mild bugs shipped | critical bugs shipped |",
              "|---|---|---|---|---|"]
    for (drift, pol), g in r.groupby(["main_drift", "policy"], sort=False):
        cell = {x.measure: f"{100 * x.rate:.1f}% ({100 * x.wilson_lo:.1f}–{100 * x.wilson_hi:.1f})" for x in g.itertuples()}
        lines.append(f"| {drift:g} | {pol} | {cell['healthy releases rolled back']} | {cell['mild bugs shipped']} | "
                     f"{cell['critical bugs shipped']} |")
    lines += ["", "## 4. IBM incidents (T2), 95% intervals from resampling incidents", "",
              "| main drift | variant | policy | detected | false alarms / 100 calm windows | detected minus SARSOP |",
              "|---|---|---|---|---|---|"]
    for (drift, variant, pol), g in b.groupby(["main_drift", "variant", "policy"]):
        cell = {x.measure: x for x in g.itertuples()}
        det = cell["detected share"]
        fa = cell.get("false alarms per 100 calm windows")
        dd = cell.get("detected share minus SARSOP's")
        lines.append(f"| {drift:g} | {variant} | {pol} | {100 * det.value:.1f}% ({100 * det.lo:.1f}–{100 * det.hi:.1f}) | "
                     + (f"{fa.value:.2f} ({fa.lo:.2f}–{fa.hi:.2f})" if fa else "—") + " | "
                     + (f"{100 * dd.value:+.1f} ({100 * dd.lo:+.1f} to {100 * dd.hi:+.1f})" if dd else "—") + " |")
    return "\n".join(lines) + "\n"


def report_like_for_like(m: pd.DataFrame) -> str:
    """Section 5 of stats.md: the same margins with SARSOP on the rules' 9 symbols (D88)."""
    lines = ["", "## 5. Like for like: SARSOP on the same 9 symbols as the rules (D88)", "",
             f"- {len(m)} margins; 95% intervals: {int((m.verdict_95 == 'win').sum())} wins, "
             f"{int((m.verdict_95 == 'tie').sum())} ties, {int((m.verdict_95 == 'loss').sum())} losses; "
             f"after Holm over all {len(m)}: {int(m.win_after_holm.sum())} wins remain.",
             f"- Median margin {m.margin_min_per_100.median():+.2f} outage-min / 100 releases "
             f"({60 * m.margin_min_per_100.median():+.0f} bad requests per release).", "",
             "| family | main drift | case | versus | margin (outage-min / 100) | verdict |", "|---|---|---|---|---|---|"]
    for t in m[m.verdict_95 != "win"].itertuples():
        lines.append(f"| {t.family} | {t.main_drift:g} | {t.case}{' (post hoc)' if t.post_hoc else ''} | {t.versus} | "
                     f"{fmt_margin(t.margin, t.se)} | {t.verdict_95}{'; ' + t.tost if t.tost else ''} |")
    return "\n".join(lines) + "\n"


def report_first_look(m: pd.DataFrame) -> str:
    """Section 6 of stats.md: the same 72 margins with every policy watching 1% first (D104)."""
    return report_like_for_like(m).replace(
        "## 5. Like for like: SARSOP on the same 9 symbols as the rules (D88)",
        "## 6. First look: every policy watches one 1% window first (D104, the paper's comparison)")


def main() -> None:
    m, r, b, lad = margins(), rates(), ibm(), ladder()
    m9 = margins(like_for_like=True)  # D88: SARSOP on the rules' 9 symbols
    m9.to_csv(RES / "stats_margins_9.csv", index=False, float_format="%.6g")
    lad.to_csv(RES / "stats_ladder.csv", index=False, float_format="%.6g")
    m.to_csv(RES / "stats_margins.csv", index=False, float_format="%.6g")
    r.to_csv(RES / "stats_rates.csv", index=False, float_format="%.6g")
    b.to_csv(RES / "stats_ibm.csv", index=False, float_format="%.6g")
    fl = margins_first_look()  # D104
    fl.to_csv(RES / "stats_margins_first_look.csv", index=False, float_format="%.6g")
    text = report(m, r, b, lad) + report_like_for_like(m9) + report_first_look(fl)
    (RES / "stats.md").write_text(text)
    print(text[:4000])


if __name__ == "__main__":
    main()
