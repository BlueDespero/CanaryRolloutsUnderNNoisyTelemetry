"""LaTeX tables for the paper from committed results (D59): numbers and short labels only.

Writes ``paper/tables/{model,ladder,realdata}.tex`` and copies the main-text figure PDFs into
``paper/figures/`` for ``CANARY_CALIBRATION`` (iter5r, the
headline per D58, or iter5). Captions are left to the student (``\\note`` placeholders in
``paper/main.tex``): the course requires the paper's prose to be the student's own (D7).

* ``model.tex``: the POMDP's elements and parameter values, read from the model code and
  ``results/<cal>/noise_fit.json``, with the decision behind each value.
* ``ladder.tex``: the ablation ladder (``results/<cal>/stats_ladder.csv``) at both mains.
* ``realdata.tex``: one row per real-data test (T1-T5) with its headline numbers.

Usage: CANARY_CALIBRATION=iter5r uv run python scripts/paper_tables.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params  # noqa: E402

from canary.models import canary as cm  # noqa: E402

OUT = ROOT / "paper" / "tables"


def half_up(x: float, digits: int = 2) -> str:
    """Round half up from the stored decimal (0.735 -> "0.74"), as the findings quote it."""
    from decimal import ROUND_HALF_UP, Decimal
    return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def pct(x: float, digits: int = 1) -> str:
    return f"{100 * x:.{digits}f}\\%"


def model_table() -> str:
    """Every model value, what it is based on and what else was tested (3 Dec: the student asked for named
    sources instead of "assumed, swept", the basis of each assumption, and rows that do not blend)."""
    p = realistic_params(**MAIN)
    t = p.telemetry
    fit = json.loads((CAL_RESULTS / "noise_fit.json").read_text())
    ibm = fit["sources"]["ibm"]
    s_lo, s_hi = min(x["s"] for x in ibm), max(x["s"] for x in ibm)
    t_lo, t_hi = min(x["tau"] for x in ibm), max(x["tau"] for x in ibm)
    n = [round(s * t.requests_per_window) for s in p.stages]
    rps = t.requests_per_window / 300

    def pct_(x: float) -> str:
        return f"{100 * x:g}\\%"

    groups = [
        ("Health of a release (hidden, fixed during a rollout)", [
            ("Healthy", "errors 0.1\\%; latency unchanged",
             "Assumed baseline, well inside the 99\\% success rate of Flagger's example gate~\\cite{flagger}",
             "0.15\\% while the model assumes 0.1\\%"),
            ("Mild bug", "errors 0.3\\%; latency $+$5\\%",
             "Set below Kayenta's example latency tolerance ($+$10\\%), so it is hard to catch~\\cite{kayenta}",
             "0.2\\% and $+$2.5\\%; 0.5\\% and $+$10\\%"),
            ("Critical bug", "errors 5\\%; latency doubled",
             "The mild end of public examples: the SRE Workbook's bad canary fails 20\\% of requests~\\cite{sre_workbook}",
             "2\\% errors"),
            ("Silent bug", "telemetry identical to healthy",
             "21 of 30 injected faults in the RCAEval benchmark do not show in front-end metrics~\\cite{pham2025rcaeval}",
             "--"),
        ]),
        ("Prior (before any window is seen)", [
            ("Bad releases", f"{pct_(MAIN['p_bad'])} of releases; {pct_(MAIN['silent_share'])} of them silent",
             "5\\%: change-failure rate of elite teams~\\cite{dora2024}. 30\\%: assumed, below RCAEval's 70\\%",
             "bad: 1.7, 10, 15\\%; silent: 0, 60, 70\\%"),
        ]),
        ("Rollout and decisions", [
            ("Stages", "1, 5, 10, 25, 50\\% of users; then shipped (100\\%) or rolled back",
             "Similar to published schedules: Apple 1--2--5--10--20--50--100\\%~\\cite{apple_phased}, "
             "Slack 2--10--25--50--75--100\\%~\\cite{slack_deploys}", "--"),
            ("Step", "one 5-minute window of telemetry",
             "The 5-minute analysis interval in Argo Rollouts' examples~\\cite{argorollouts}", "--"),
            ("Actions", "progress; hold for one more window; roll back",
             "The outcomes of a canary analysis step in Flagger and Argo Rollouts~\\cite{flagger,argorollouts}", "--"),
        ]),
        ("Telemetry (observation model)", [
            ("Traffic", f"{t.requests_per_window:,.0f} requests per window ({rps:.0f}/s); the new version serves "
             f"{n[0]:,} at 1\\% to {n[-1]:,} at 50\\%",
             "Assumed mid-size service; RCAEval's benchmark loads are 10--200 requests/s~\\cite{pham2025rcaeval}",
             "10,000 and 100,000 per window"),
            ("Latency spread $\\sigma$", f"{t.sigma_log:g} (per request, log scale)",
             "Assumed: a 99th percentile 10 times the median; long latency tails are common~\\cite{dean2013tail}",
             "--"),
            ("Error wobble $\\kappa$", f"{t.error_rate_cv:.2f}",
             "Fitted: Wikimedia's canary against its main servers, 3,767 five-minute windows~\\cite{data_wikimedia}",
             f"0 to {2 * t.error_rate_cv:.2f}; IBM data centres show {s_lo:.1f}--{s_hi:.1f}~\\cite{{data_ibm}}"),
            ("Latency drift $\\tau$", f"{t.latency_drift:.3f} ({100 * t.latency_drift:.1f}\\%)",
             "Fitted on the same Wikimedia windows~\\cite{data_wikimedia}",
             f"0 to 0.36; IBM data centres show {t_lo:.2f}--{t_hi:.1f}~\\cite{{data_ibm}}"),
            ("Symbols", "9: errors and latency each normal, elevated or severe (16 with a ``slight'' level)",
             "Elevated: one-sided $p < 2.3\\%$ under healthy (two standard deviations); severe: past the midpoint "
             "between mild and critical, like Kayenta's allowed/critical split~\\cite{kayenta}",
             "the rules on 16 symbols and on raw numbers"),
        ]),
        ("Rewards (Table~\\ref{tab:reward})", [
            ("Unit", f"$-1$ = a critical bug reaching all users = {p.critical_outage_minutes:.2f} outage-minutes",
             "4.9\\% extra failed requests for 60 minutes; elite teams recover within an hour~\\cite{dora2024}; "
             "outage-minute accounting as in the SRE Workbook~\\cite{sre_workbook}",
             "harm weighted 0.25 to 8 times"),
            ("Prices", f"ship healthy $+${p.healthy_completion:g}; wrong rollback $-${p.false_rollback:g}; "
             f"$-${p.time_cost:g} per window; $-${p.inflight_cost:g} per window a bad release stays out",
             "Assumed: a wrong rollback costs 2--4 engineer-hours; a window costs 5 minutes of attention; "
             "$+$0.25 keeps deploying worthwhile; the last term rewards ending bad releases quickly",
             "$+$0.05 to $+$1; $-$0.01 to $-$0.1; 0 to $-$0.005; 0 to $-$0.02"),
            ("Discount $\\gamma$", f"{p.gamma:g}",
             "Assumed: the delay cost it adds, $(1-\\gamma) \\times 0.25 \\approx 0.001$, equals the per-window cost",
             "--"),
        ]),
    ]
    lines = []
    for k, (title, rows) in enumerate(groups):
        if k:
            lines.append("\\addlinespace[4pt]")
        lines.append(f"\\multicolumn{{4}}{{@{{}}l}}{{\\textit{{{title}}}}} \\\\")
        lines.append("\\cmidrule(r){1-4}")
        for i, (a, b, c, d) in enumerate(rows):
            if i:
                lines.append("\\addlinespace[2pt]")
            lines.append(f"\\textbf{{{a}}} & {b} & {c} & {d} \\\\")
    head = ("% generated by scripts/paper_tables.py from " + CAL_RESULTS.name + "; set as a full-width table (table*); needs \\usepackage{array}\n"
            "\\begin{tabular}{@{}>{\\raggedright\\arraybackslash}p{0.11\\textwidth}>{\\raggedright\\arraybackslash}p{0.22\\textwidth}>{\\raggedright\\arraybackslash}p{0.40\\textwidth}>{\\raggedright\\arraybackslash}p{0.19\\textwidth}@{}}\n"
            "\\toprule\nElement & Value & Based on & Also tested \\\\\n\\midrule\n")
    return head + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n"


STAGE_RULES = {"per-stage threshold": "belief threshold per stage, no hold$^*$",
               "per-stage band": "belief rule per stage, with hold$^*$",
               "per-stage band, SARSOP's symbols": "the same on SARSOP's symbols$^*$"}


def stage_rule_lines() -> list[str]:
    """D77 item 12 (post hoc, marked *): the per-stage belief rules, from stage_thresholds.csv if it exists."""
    path = CAL_RESULTS / "stage_thresholds.csv"
    if not path.exists():
        return []
    st = pd.read_csv(path)
    d0, d1 = MAIN_DRIFTS
    out = []
    for v, label in STAGE_RULES.items():
        a = st[(st.variant == v) & np.isclose(st.main_drift, d0)]
        b = st[(st.variant == v) & np.isclose(st.main_drift, d1)]
        if not len(a) or not len(b):
            continue
        a, b = a.iloc[0], b.iloc[0]
        cells = [f"{100 * a.share_of_attainable_gain:.0f}\\%", f"{100 * b.share_of_attainable_gain:.0f}\\%",
                 f"{a.sarsop_minus_rule_min_per_100:+.2f}", f"{b.sarsop_minus_rule_min_per_100:+.2f}",
                 pct(a.mild_shipped), f"{a.minutes_to_ship:.0f}"]
        out.append(f"{label} & " + " & ".join(cells) + " \\\\")
    return out


def ladder_table() -> str:
    lad = pd.read_csv(CAL_RESULTS / "stats_ladder.csv")
    d0, d1 = MAIN_DRIFTS
    lines = []
    for step in lad.step.unique():
        a = lad[(lad.step == step) & np.isclose(lad.main_drift, d0)].iloc[0]
        b = lad[(lad.step == step) & np.isclose(lad.main_drift, d1)].iloc[0]
        label = step.split(" (")[0]
        if a.healthy_never_shipped > 0.5:
            cells = ["never ships"] * 2 + ["---"] * 4
        else:
            cells = [f"{100 * a.share_of_attainable_gain:.0f}\\%", f"{100 * b.share_of_attainable_gain:.0f}\\%",
                     f"{a.behind_sarsop_min_per_100:+.2f}", f"{b.behind_sarsop_min_per_100:+.2f}",
                     pct(a.mild_shipped), f"{a.minutes_to_ship:.0f}"]
        lines.append(f"{label.replace('belief threshold B7', 'belief threshold (one threshold)')} & "
                     + " & ".join(cells) + " \\\\")
        if step.startswith("SPRT"):
            lines += stage_rule_lines()
    return ("\\begin{tabular}{@{}lrrrrrr@{}}\n\\toprule\n"
            f" & \\multicolumn{{2}}{{c}}{{share of gain}} & \\multicolumn{{2}}{{c}}{{behind SARSOP}} & mild & min \\\\\n"
            f"Policy & {d0:g} & {d1:g} & {d0:g} & {d1:g} & shipped & to ship \\\\\n\\midrule\n"
            + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")


def _tabular(rows) -> str:
    body = "\n".join(f"{a} & {b} & {c} \\\\" for a, b, c in rows)
    return ("\\begin{tabular}{@{}p{0.27\\linewidth}p{0.3\\linewidth}p{0.35\\linewidth}@{}}\n\\toprule\n"
            "Test & Measure & Result \\\\\n\\midrule\n" + body + "\n\\bottomrule\n\\end{tabular}\n")


def realdata_main_table() -> str:
    """The main-text real-data table: the rows no figure shows (D75 P3; D77 drops the rows the forest shows).

    Every row is in realdata_appendix.tex.
    """
    d0 = MAIN_DRIFTS[0]
    every = realdata_rows()
    full = {r[0]: r for r in every}
    rows = []
    t1 = [r for r in every if r[0].startswith("T1 ")]  # errors, then latency (same row name)
    rows.append(("T1 Wikimedia, held-out weeks C, D (calibration)", "real/simulated flag rate",
                 "; ".join(f"{ch} {r[2]}" for ch, r in zip(("errors", "latency"), t1))))
    ibm = full["T2 IBM incidents (25 $\\times$ 7 runs)"]
    onset = full.get("T2 post hoc: onset-aware SARSOP")
    rows.append(("T2 IBM incidents (25 $\\times$ 7 runs)", ibm[1],
                 ibm[2] + (f"; onset model (post hoc): {onset[2].split(';')[0].replace('SARSOP ', '')}" if onset else "")))
    # D77: the pooled T6-T8 and held-out T6h rows are in the real-data forest figure, not repeated here
    auc = CAL_RESULTS / "evidence_auc_auc.csv"
    if auc.exists():
        a = pd.read_csv(auc)
        a = a[np.isclose(a.main_drift, d0) & (a.test == "pooled")].set_index("score")
        rows.append(("T6--T8 pooled, no threshold (post hoc)", "AUC: chance a regression outscores a noise case",
                     "; ".join(f"{k} {a.loc[k].auc:.2f}" for k in ("onset P(bad)", "static P(bad)", "CUSUM", "GLR",
                                                                   "Wald sum"))))
    noise = [r for k, r in full.items() if k.startswith(("T4 ", "T5 ", "Rust compiler perf triage", ".NET"))]
    if noise:
        rows.append(("Alert noise: GitLab (T4), MongoDB (T5), Rust, .NET", "share of alerts that were noise",
                     "; ".join(r[2].split(";")[0] for r in noise)))
    return _tabular(rows)


def realdata_verdicts_table() -> str:
    """D77 review round 2: the body's real-data table: SARSOP minus the tuned SPRT, three tests x two models.

    Replaces the real-data forest in the body (readers found the two-panel forest slow to read);
    the forest stays in the appendix. Detection and noise in percentage points; IBM has no noise
    alerts, so its second column is false alarms per 100 calm windows.
    """
    d0 = MAIN_DRIFTS[0]
    dec = pd.read_csv(CAL_RESULTS / "pooled_real_decisions.csv")
    dec = dec[np.isclose(dec.main_drift, d0) & (dec.test == "pooled (cases)") & dec.rule.str.startswith("B6 SPRT (")]
    ibm = {"static": pd.read_csv(CAL_RESULTS / "fair_tests_decisions.csv").query(
               "group == 'V0 drift 0.0344' and segments == 'preregistered' and sarsop == 'SARSOP'"),
           "onset": pd.read_csv(CAL_RESULTS / "onset_ibm_decisions.csv").query(
               "group == 'headline drift 0.0344, q 0.002' and segments == 'preregistered'")}
    ibm = {k: v[v.rule.str.startswith("B6 SPRT")].iloc[0] for k, v in ibm.items()}

    def iv(x, lo, hi, scale=100.0, digits=1):
        return f"{scale * x:+.{digits}f} [{scale * lo:+.{digits}f}, {scale * hi:+.{digits}f}]"

    rows = []
    for name, variant in (("static", "static"), ("onset", "onset q 0.002")):
        r = dec[dec.variant == variant].iloc[0]
        rows.append(("Mozilla, Rust, Firefox, pooled (post hoc)", name,
                     iv(r.detected_diff, r.detected_diff_lo, r.detected_diff_hi),
                     iv(r.wrong_flag_diff, r.wrong_flag_diff_lo, r.wrong_flag_diff_hi), r.verdict))
    for name in ("static", "onset"):
        h = pd.read_csv(CAL_RESULTS / f"heldout_t6h_{name}_decisions.csv")
        r = h[np.isclose(h.main_drift, d0) & h.rule.str.startswith("B6 SPRT (")].iloc[0]
        rows.append(("Mozilla 2023--24, held out", name, iv(r.detected_diff, r.detected_diff_lo, r.detected_diff_hi),
                     iv(r.wrong_flag_diff, r.wrong_flag_diff_lo, r.wrong_flag_diff_hi), r.verdict))
    for name in ("static", "onset"):
        r = ibm[name]
        rows.append(("IBM incidents", name, iv(r.detected_diff, r.detected_diff_lo, r.detected_diff_hi),
                     iv(r.fa_diff, r.fa_diff_lo, r.fa_diff_hi, scale=1.0, digits=2) + "$^\\dagger$", r.verdict))
    body, last = [], None
    for test, model, det, noise, verdict in rows:
        body.append(f"{test if test != last else ''} & {model} & {det} & {noise} & {verdict} \\\\")
        last = test
    return ("\\begin{tabular}{@{}p{0.22\\linewidth}lllp{0.14\\linewidth}@{}}\n\\toprule\n"
            "Test & SARSOP & Detected & Noise flagged & Verdict \\\\\n\\midrule\n" + "\n".join(body)
            + "\n\\bottomrule\n\\multicolumn{5}{@{}l}{\\footnotesize SARSOP minus the tuned SPRT, percentage points "
            "[95\\%]; $^\\dagger$false alarms per 100 calm windows.}\n\\end{tabular}\n")


def realdata_table() -> str:
    """Every real-data row (the appendix table since D75)."""
    return _tabular(realdata_rows())


def realdata_rows() -> list[tuple[str, str, str]]:
    d0, d1 = MAIN_DRIFTS
    rows = []
    rfa = pd.read_csv(CAL_RESULTS / "real_false_alarms.csv")
    h = rfa[(rfa.window_kind == "healthy") & (rfa.family == "SARSOP tuned alphabet")]
    for ch, name in (("error at loosest flag", "errors"), ("latency at loosest flag", "latency")):
        cells = []
        for week in ("wikimedia_week_c", "wikimedia_week_d"):
            r = h[(h.source == week) & np.isclose(h.main_drift, d0) & (h.test == ch)].iloc[0]
            cells.append(f"{r.ratio:.2f} ({r.ratio_lo:.2f}--{r.ratio_hi:.2f})")
        rows.append(("T1 Wikimedia (held-out weeks C, D)", f"real/simulated flag rate, {name}", "; ".join(cells)))
    ibm = pd.read_csv(CAL_RESULTS / "ibm_incidents_summary.csv")
    pre = ibm[(ibm.variant == "preregistered") & np.isclose(ibm.main_drift, d0)]
    s = pre[pre.policy == "SARSOP"].iloc[0]
    rules = pre[(pre.policy != "SARSOP") & (pre.false_alarms_per_100_pre_windows <= s.false_alarms_per_100_pre_windows)]
    best = rules.loc[rules.detected_share.idxmax()]
    rows.append(("T2 IBM incidents (25 $\\times$ 7 runs)", "detected; false alarms / 100 calm windows",
                 f"SARSOP {pct(s.detected_share)}, {half_up(s.false_alarms_per_100_pre_windows)}; best rule "
                 f"({best.policy.split(' (')[0]}) {pct(best.detected_share)}, "
                 f"{half_up(best.false_alarms_per_100_pre_windows)}"))
    fair = CAL_RESULTS / "fair_tests_summary.csv"  # D68, post hoc; same measures and best-rule rule as T2
    if fair.exists():
        fs = pd.read_csv(fair)
        fs = fs[fs.segments == "preregistered"]
        for group, label in ((f"V1 drift {d0:g}", "offset-aware SARSOP"),
                             ("V2 IBM calibration", "all calibrated to IBM quiet days")):
            g = fs[fs.group == group]
            s = g[g.kind == "SARSOP"].iloc[0]
            rules = g[(g.kind != "SARSOP") & (g.false_alarms_per_100_calm <= s.false_alarms_per_100_calm)]
            best = rules.loc[rules.detected_share.idxmax()]
            rows.append((f"T2 post hoc: {label}", "detected; false alarms / 100 calm windows",
                         f"SARSOP {pct(s.detected_share)}, {s.false_alarms_per_100_calm:.2f}; best rule "
                         f"{pct(best.detected_share)}, {best.false_alarms_per_100_calm:.2f}"))
    onset = CAL_RESULTS / "onset_ibm_summary.csv"  # D69 E1, post hoc; same best-rule rule as T2
    if onset.exists():
        g = pd.read_csv(onset)
        g = g[(g.segments == "preregistered") & (g.group == f"headline drift {d0:g}, q 0.002")]
        s = g[g.kind == "SARSOP"].iloc[0]
        rules = g[(g.kind != "SARSOP") & (g.false_alarms_per_100_calm <= s.false_alarms_per_100_calm)]
        best = rules.loc[rules.detected_share.idxmax()]
        rows.append(("T2 post hoc: onset-aware SARSOP", "detected; false alarms / 100 calm windows",
                     f"SARSOP {pct(s.detected_share)}, {s.false_alarms_per_100_calm:.2f}; best rule "
                     f"{pct(best.detected_share)}, {best.false_alarms_per_100_calm:.2f}"))
    for prefix, label in (("perfherder","T6 Mozilla perf regressions, registered mapping (post hoc)"),
                          ("latency_only_t6", "T6 corrected: latency-only evidence (deviation, D71)"),
                          ("perfherder_t6b", "T6b four more Mozilla perf suites (post hoc)"),
                          ("nightly_crash", "T7 Firefox Nightly crash regressions (post hoc)"),
                          ("rust", "T8 Rust compiler perf regressions (post hoc)")):  # T9 not completed (D73)
        f = CAL_RESULTS / f"{prefix}_summary.csv"  # D70-D72
        if not f.exists():
            continue
        g = pd.read_csv(f)
        g = g[np.isclose(g.main_drift, d0)]
        s, sp = g[g.policy == "SARSOP"].iloc[0], g[g.policy.str.startswith("B6 SPRT (")].iloc[0]
        n = pd.read_csv(CAL_RESULTS / f"{'perfherder' if prefix == 'latency_only_t6' else prefix}_runs.csv")
        n = n[np.isclose(n.main_drift, d0) & (n.policy == "SARSOP")].label.value_counts()
        rows.append((label, f"real regressions flagged; noise flagged ({n.get('bad', 0)} real, {n.get('noise', 0)} noise)",
                     f"SARSOP {pct(s.detected_share)}, {pct(s.wrong_flag_share)}; tuned SPRT "
                     f"{pct(sp.detected_share)}, {pct(sp.wrong_flag_share)}"))
    ff = pd.read_csv(CAL_RESULTS / "firefox_replay.csv")
    f0 = ff[np.isclose(ff.main_drift, d0)]
    n_good = f0[~f0.bad].version.nunique()

    def firefox(policy_match) -> str:
        g = f0[f0.policy.map(policy_match)]
        bad = g[g.bad & g.first_flag_hour.notna()]
        good = g[~g.bad & g.first_flag_hour.notna()].version.nunique()
        hour = f"hour {bad.first_flag_hour.min():.0f}" if len(bad) else "not flagged"
        return f"151.0 {hour}, {good} of {n_good} good flagged"

    sprt = lambda s: s.startswith("B6 SPRT (")  # noqa: E731  (the tuned SPRT)
    rows.append(("T3 Firefox 151.0 (exploratory)", "when the bad release is flagged; good releases flagged",
                 f"SARSOP: {firefox(lambda s: s == 'SARSOP')}; SPRT: {firefox(sprt)}"))
    gl = pd.read_csv(CAL_RESULTS / "gitlab_false_alarms.csv")
    a = gl[gl.policy.isna() & (gl.year.astype(str) == "all")].iloc[0]  # the all-years row
    tot, lo, hi = a.alerts, a.false_alarm_share_low, a.false_alarm_share_high
    rows.append(("T4 GitLab canary alerts", f"share not change-caused ({tot:.0f} alerts)", f"{pct(lo, 0)}--{pct(hi, 0)}"))
    t5 = ROOT / "results" / "t5_mongodb" / "alert_noise.csv"  # D60; calibration-independent
    if t5.exists():
        m = pd.read_csv(t5).set_index("measure")
        a, c = m.loc["primary (per alert)"], m.loc["secondary (per commit)"]
        a = a[a.slice == "all"].iloc[0] if isinstance(a, pd.DataFrame) else a
        rows.append(("T5 MongoDB CI change-point alerts",
                     f"share triaged noise ({a.false_positive + a.true_positive:,.0f} alerts with a verdict)",
                     f"{pct(a.share, 0)} ({pct(a.boot_lo, 0)}--{pct(a.boot_hi, 0)}); per commit {pct(c.share, 0)}"))
    rust = ROOT / "results" / "rustc_triage" / "noise_share.csv"  # D65, post hoc
    if rust.exists():
        r = pd.read_csv(rust).iloc[0]
        rows.append(("Rust compiler perf triage, 2025 (post hoc)", f"share of flagged regressions judged noise "
                     f"({r.flagged:.0f} flagged)", f"{pct(r.noise_share, 0)} ({pct(r.wilson_lo, 0)}--"
                     f"{pct(r.wilson_hi, 0)})"))
    dotnet = ROOT / "results" / "dotnet_noise" / "noise_share.csv"  # D65, post hoc
    if dotnet.exists():
        d = pd.read_csv(dotnet, dtype={"year": str})
        p = d[d.year == "2023-2025"].iloc[0]
        rows.append((".NET auto-filed perf issues, 2023--25 (post hoc)",
                     f"closed issues labelled Noise ({p.noise + p.real:,.0f} closed, Look Again excluded)",
                     f"{pct(p.noise_share, 0)}; by year {', '.join(pct(x, 0) for x in d[d.year != '2023-2025'].noise_share)}"))
    held = CAL_RESULTS / "heldout_t6h_onset_summary.csv"  # D75, pre-registered held-out test
    if held.exists():
        n = pd.read_csv(CAL_RESULTS / "heldout_t6h_runs.csv")
        n = n[np.isclose(n.main_drift, d0) & (n.policy == "SARSOP")].label.value_counts()
        for v in ("static", "onset"):
            g = pd.read_csv(CAL_RESULTS / f"heldout_t6h_{v}_summary.csv")
            g = g[np.isclose(g.main_drift, d0)]
            s, sp = g[g.policy == "SARSOP"].iloc[0], g[g.policy.str.startswith("B6 SPRT (")].iloc[0]
            rows.append((f"T6h Mozilla 2023--24, held out: {v} SARSOP (pre-registered)",
                         f"real regressions flagged; noise flagged ({n.get('bad', 0)} real, {n.get('noise', 0)} noise)",
                         (f"SARSOP {pct(s.detected_share)}, {pct(s.wrong_flag_share)}; tuned SPRT "
                          f"{pct(sp.detected_share)}, {pct(sp.wrong_flag_share)}")))
    rows += d76_rows()
    return rows


def d76_rows() -> list[tuple[str, str, str]]:
    """D76 (post hoc): raw numbers, the 12-level alphabet, the belief dial and injected slowdowns."""
    d0 = MAIN_DRIFTS[0]
    rows = []
    f = CAL_RESULTS / "d76_pooled_rates.csv"
    if f.exists():
        r = pd.read_csv(f)
        r = r[np.isclose(r.main_drift, d0) & (r.policy == "SARSOP")].set_index(["variant", "test"])
        for test, label in (("pooled (cases)", "T6--T8 pooled"), ("t6h", "T6h")):
            cell = "; ".join(f"{v} {pct(r.loc[(v, test)].detected_share)}, {pct(r.loc[(v, test)].wrong_flag_share)}"
                             for v in ("static / symbols", "static / raw", "offset+onset / symbols"))
            n = r.loc[("static / symbols", test)]
            rows.append((f"{label}: raw numbers, offset+onset (D76, post hoc)",
                         f"real regressions flagged; noise flagged ({n.n_bad} real, {n.n_noise} noise)", cell))
    f = CAL_RESULTS / "d76_ibm_summary.csv"
    if f.exists():
        g = pd.read_csv(f)
        g = g[np.isclose(g.main_drift, d0) & (g.segments == "preregistered")].set_index("policy")
        rows.append(("T2 IBM: raw numbers, 12-level alphabet (D76, post hoc)",
                     "detected; false alarms / 100 calm windows",
                     "; ".join(f"{v} {pct(g.loc[v].detected_share)}, {half_up(g.loc[v].false_alarms_per_100_calm)}"
                               for v in ("onset / symbols", "onset / raw", "fine onset / symbols"))))
    f = CAL_RESULTS / "d76_dial_mozilla_decisions.csv"
    if f.exists():
        d = pd.read_csv(f)
        d = d[(d.analysis == "matched budget") & np.isclose(d.budget, 0.10) & (d.sarsop_family == "dial static / symbols")
              & (d.rule_family == "GLR")].iloc[0]
        rows.append(("T6 + T6b: threshold on SARSOP's belief (D76, post hoc)",
                     "best setting within 10\\% noise flagged: regressions flagged",
                     f"belief {pct(d.sarsop_detected)} ({pct(d.sarsop_wrong)} noise); GLR {pct(d.rule_detected)} "
                     f"({pct(d.rule_wrong)}); difference {100 * d.detected_diff:+.1f} "
                     f"({100 * d.detected_diff_lo:+.1f} to {100 * d.detected_diff_hi:+.1f}) points"))
    f = CAL_RESULTS / "d76_inject_selected.csv"
    if f.exists():
        g = pd.read_csv(f)
        g = g[np.isclose(g.budget, 0.10)].set_index("family")
        rows.append(("Injected slowdowns, 537 calm Mozilla series (D76, post hoc)",
                     "5\\% slowdowns caught at about 10\\% false alarms",
                     "; ".join(f"{k} {pct(g.loc[f].loc['detected_0.05'])}" for k, f in
                               (("belief threshold", "dial offset+onset / symbols"), ("CUSUM", "CUSUM"),
                                ("GLR", "GLR")))))
    return rows


FIGURES = ("model_diagram", "scorecard", "pareto_simple", "margins_forest", "policy_map_row", "value_ceiling",
           "belief_traces_vs_sprt", "realdata_forest", "worked_example", "curves_mozilla", "overview",
           "injection", "key_results", "bounds", "policy_bands", "heldout_shift", "tradeoff", "tradeoff_2x")  # main-text candidates (D59); PDFs copied into paper/figures


def main() -> None:
    if not ITER5_FAMILY:
        raise SystemExit("set CANARY_CALIBRATION=iter5r (or iter5)")
    OUT.mkdir(parents=True, exist_ok=True)
    figs = ROOT / "figures" / "paper" / CAL_RESULTS.name
    (ROOT / "paper" / "figures").mkdir(exist_ok=True)
    for name in FIGURES:
        src = figs / f"{name}.pdf"
        if src.exists():
            (ROOT / "paper" / "figures" / f"{name}.pdf").write_bytes(src.read_bytes())
            print(f"copied {src.relative_to(ROOT)}")
    k8s = ROOT / "figures" / "paper" / "k8s_regression.pdf"  # D66, calibration-independent
    if k8s.exists():
        (ROOT / "paper" / "figures" / k8s.name).write_bytes(k8s.read_bytes())
        print(f"copied {k8s.relative_to(ROOT)}")
    for name, fn in (("model", model_table), ("ladder", ladder_table), ("realdata", realdata_main_table),
                     ("realdata_verdicts", realdata_verdicts_table),
                     ("realdata_appendix", realdata_table)):
        (OUT / f"{name}.tex").write_text(f"% generated by scripts/paper_tables.py from {CAL_RESULTS.name}\n" + fn())
        print(f"wrote paper/tables/{name}.tex")


if __name__ == "__main__":
    main()
