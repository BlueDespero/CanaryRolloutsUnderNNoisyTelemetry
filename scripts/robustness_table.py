"""Robustness table for the paper (D113): the 68 comparisons of SARSOP with the best tuned rule in a changed world, counted.

Reads ``results/<cal>/stats_margins_first_look.csv`` (the data behind the old forest figure: SARSOP on the
9-symbol set against the best tuned rule, every policy watching one 1% window first, each setting at the fitted
and the doubled drift) and writes a LaTeX table with one row per kind of change: how many comparisons, how many
SARSOP wins, ties and loses (95% interval of its saving above zero, containing zero, below zero), and the median
and range of its saving over the wins, in bad requests per release (margin x C, C = 17,640).

    CANARY_CALIBRATION=iter5r uv run python scripts/robustness_table.py --out ../pomdp-canary-paper/tables/robustness.tex
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_iter2 import CAL_RESULTS  # noqa: E402

C = 17_640  # bad requests: one hour of a critical bug serving every user (Table tab:reward)
ROWS = [("sweep", "Model and world changed"), ("wrong-model world", "Only the world changed"), ("price", "Prices changed")]


def changed(d: pd.DataFrame) -> pd.DataFrame:
    """The 66 comparisons in a changed world: drops the main setting, which also sits in the price sweep as
    ``main = None`` (same numbers; found 7 Dec), and the CUSUM comparisons (Table tab:per1000's headline)."""
    return d[(d["case"] != "main") & (d["family"] != "CUSUM (D57)") & ~d["case"].str.startswith("main =")]


# plain-word rows of the full table: case -> (group, setting, main value, changed to)
GROUPS = {"sweep": "Model and world changed together (SARSOP re-solved, rules re-tuned)",
          "wrong-model world": "Only the world changed: the policies keep the main setting",
          "price": "Prices changed (SARSOP re-solved, rules re-tuned)"}
CASES = {
    "drift 0 (drift sweep point)": ("Latency drift between windows", "0.034", "0"),
    "drift 0.3359 (drift sweep point)": ("Latency drift between windows", "0.034", "0.336"),
    "error_cv = 0.0": ("Error-rate wobble between windows", "0.46", "0"),
    "error_cv = 0.6372": ("Error-rate wobble between windows", "0.46", "0.64"),
    "error_cv = 0.9255": ("Error-rate wobble between windows", "0.46", "0.93"),
    "silent_share = 0.0": ("Unhealthy releases that are silent", "30\\%", "0\\%"),
    "silent_share = 0.7": ("Unhealthy releases that are silent", "30\\%", "70\\%"),
    "inflight = 0.0": ("Cost per check of an unhealthy release ($\\times C$)", "0.005", "0"),
    "inflight = 0.02": ("Cost per check of an unhealthy release ($\\times C$)", "0.005", "0.02"),
    "requests = 10000.0": ("Requests per check", "30,000", "10,000"),
    "requests = 100000.0": ("Requests per check", "30,000", "100,000"),
    "p_bad = 0.15": ("Releases that are unhealthy", "5\\%", "15\\%"),
    "P(bad) 0.0167": ("Releases that are unhealthy", "5\\%", "1.7\\%"),
    "P(bad) 0.10": ("Releases that are unhealthy", "5\\%", "10\\%"),
    "silent share 0.0": ("Unhealthy releases that are silent", "30\\%", "0\\%"),
    "silent share 0.6": ("Unhealthy releases that are silent", "30\\%", "60\\%"),
    "weaker regression (0.2% errors, +2.5% latency)": ("Mild bug: errors, latency", "0.3\\%, +5\\%", "0.2\\%, +2.5\\%"),
    "stronger regression (0.5% errors, +10% latency)": ("Mild bug: errors, latency", "0.3\\%, +5\\%", "0.5\\%, +10\\%"),
    "milder critical bug (2% errors)": ("Critical bug: errors", "5\\%", "2\\%"),
    "latency drift 0.0": ("Latency drift between windows", "0.034", "0"),
    "latency drift 0.3626": ("Latency drift between windows", "0.034", "0.363"),
    "error wobble 0.0": ("Error-rate wobble between windows", "0.46", "0"),
    "error wobble 0.9255": ("Error-rate wobble between windows", "0.46", "0.93"),
    "healthy errors 0.15% (monitoring assumes 0.1%)": ("Errors of a healthy release", "0.1\\%", "0.15\\%"),
    "reverse: assumed world ignores wobble": ("Error-rate wobble the policies assume", "0.46", "0"),
    "post-hoc: canary 5.3% slower for every release": ("Canary latency, every release$^b$", "as baseline", "+5.3\\%"),
    "false_rollback = 0.01": ("Rolling back a healthy release ($\\times C$)", "0.03", "0.01"),
    "false_rollback = 0.1": ("Rolling back a healthy release ($\\times C$)", "0.03", "0.1"),
    "healthy_completion = 0.05": ("Shipping a healthy release ($\\times C$)", "0.25", "0.05"),
    "healthy_completion = 1.0": ("Shipping a healthy release ($\\times C$)", "0.25", "1"),
    "regression_cost_ratio = 0.1": ("Shipping a mild bug ($\\times C$)", "1", "0.1"),
    "regression_cost_ratio = 3.0": ("Shipping a mild bug ($\\times C$)", "1", "3"),
    "time_cost = 0.0": ("Time, per check ($\\times C$)", "0.001", "0"),
    "time_cost = 0.005": ("Time, per check ($\\times C$)", "0.001", "0.005"),
}


def cell(r: pd.Series) -> str:
    v = r["margin"] * C
    return {"win": f"{v:.0f}", "tie": "tie", "loss": f"$-${-v:.0f}"}[r["verdict_95"]]


def latex_full(d: pd.DataFrame) -> str:
    """One row per changed setting: SARSOP's saving over the best tuned rule at the fitted and the doubled drift."""
    d = changed(d)
    lines = ["% Generated by scripts/robustness_table.py --full from results/iter5r/stats_margins_first_look.csv (D116).",
             r"\begin{tabular}{@{}lllrr@{}}", r"\toprule",
             r" & Main & Changed & \multicolumn{2}{c}{SARSOP's saving$^a$} \\",
             r"Setting & value & to & fitted & doubled drift \\", r"\midrule"]
    for fam, title in GROUPS.items():
        lines.append(r"\multicolumn{5}{@{}l}{\textit{" + title + r"}} \\")
        x = d[d["family"] == fam]
        for case in [c for c in CASES if c in set(x["case"])]:
            setting, main, to = CASES[case]
            rows = x[x["case"] == case]
            fit = rows[rows["main_drift"].round(4) == 0.0344]
            dbl = rows[rows["main_drift"].round(4) == 0.0688]
            if "drift sweep point" in case:  # the drift itself is the change: one comparison, no doubled run
                fit, dbl = rows, rows.iloc[0:0]
            lines.append(f"\\quad {setting} & {main} & {to} & {cell(fit.iloc[0]) if len(fit) else '---'}"
                         f" & {cell(dbl.iloc[0]) if len(dbl) else '---'} \\\\")
    note = r"\multicolumn{5}{@{}p{10cm}@{}}{\footnotesize "
    lines += [r"\bottomrule",
              note + r"Simulated; 1,500 releases per health. Every policy reads the 9-symbol set and watches one 1\% window first. ``Fitted'' and ``doubled drift'': the main setting's latency drift (0.034) or twice it, with the change on top; the drift rows change the drift itself, so they have one run.} \\",
              note + r"$^a$Total cost SARSOP saves over the best tuned rule in that world (picked after the run), in bad requests per release. Tie: the 95\% interval contains zero.} \\",
              note + r"$^b$Post hoc; every other world was fixed before the runs (pre-registered).} \\",
              r"\end{tabular}", ""]
    return "\n".join(lines)


def holm(p: pd.Series, alpha: float = 0.05) -> pd.Series:
    """Holm's step-down procedure over all the comparisons given: True where the null is rejected."""
    order = p.sort_values().index
    keep = pd.Series(False, index=p.index)
    m = len(p)
    for i, idx in enumerate(order):
        if p[idx] > alpha / (m - i):
            break
        keep[idx] = True
    return keep


def summary(d: pd.DataFrame) -> list[tuple]:
    d = d.assign(saving=d["margin"] * C)
    # the main setting (against the SPRT and against CUSUM) is the headline of Table tab:per1000, not a changed
    # world, so it is left out: 33 changed settings, 66 comparisons (D113, D116)
    d = changed(d)
    d = d.assign(holm=holm(d["p_one_sided"]) & (d["verdict_95"] == "win"))
    out = []
    for name, x in [(label, d[d["family"] == fam]) for fam, label in ROWS] + [("All", d)]:
        wins = x[x["verdict_95"] == "win"]["saving"]
        typical = f"{wins.median():.0f} ({wins.min():.0f} to {wins.max():.0f})" if len(wins) else "---"
        out.append((name, len(x), len(wins), int(x["holm"].sum()), int((x["verdict_95"] == "tie").sum()),
                    int((x["verdict_95"] == "loss").sum()), typical))
    return out


# a short descriptor under each row name (the student, 7 Dec: notes too long; per-setting list too fine grained)
WHAT = {
    "Model and world changed": "noise, traffic, share of unhealthy releases",
    "Only the world changed": "bug strength, noise, slower canary",
    "Prices changed": "each price, lower and higher",
}


def latex(rows: list[tuple]) -> str:
    lines = ["% Generated by scripts/robustness_table.py from results/iter5r/stats_margins_first_look.csv (D113, D116).",
             r"\begin{tabular}{@{}lrrrrrr@{}}", r"\toprule",
             r" & & SARSOP & After & & SARSOP & Typical \\",
             r"Kind of change & Comparisons & better$^a$ & Holm$^b$ & Tie$^a$ & worse$^a$ & saving$^c$ \\",
             r"\midrule"]
    for name, n, w, h, t, l, typ in rows:
        if name == "All":
            lines.append(r"\midrule")
        label = (r"\begin{tabular}[t]{@{}l@{}}" + name + r"\\{\scriptsize (" + WHAT[name] + r")}\end{tabular}"
                 if name in WHAT else name)
        lines.append(f"{label} & {n} & {w} & {h} & {t} & {l} & {typ} \\\\")
    note = r"\multicolumn{7}{@{}p{10cm}@{}}{\footnotesize "
    lines += [r"\bottomrule",
              note + r"Simulated; 9-symbol set; every setting at the fitted and the doubled drift. Every setting and its result: \cite{canary_code}, \texttt{docs/robustness\_settings.md}.} \\",
              note + r"$^a$The 95\% interval of SARSOP's saving over the best tuned rule is above zero, contains it, or is below it.} \\",
              note + r"$^b$Still better after Holm's correction over all 66 comparisons.} \\",
              note + r"$^c$Median (range) over the wins; bad requests per release.} \\",
              r"\end{tabular}", ""]
    return "\n".join(lines)


def markdown_full(d: pd.DataFrame) -> str:
    """The per-setting list for the repository (cited from the table note)."""
    d = changed(d)
    out = ["# Robustness settings (Table tab:robustness)", "",
           "Generated by `scripts/robustness_table.py --md` from `results/iter5r/stats_margins_first_look.csv` (D113, D116).",
           "SARSOP on the 9-symbol set against the best tuned rule in each world, every policy watching one 1% window "
           "first, 1,500 simulated releases per health. Saving: total cost SARSOP saves, in bad requests per release "
           "(C = 17,640); \"tie\" when the 95% interval contains zero. Every world was fixed before the runs except "
           "the 5.3%-slower canary (post hoc).", ""]
    for fam, title in GROUPS.items():
        out += [f"## {title}", "", "| Setting | Main value | Changed to | Saving, fitted drift | Saving, doubled drift |",
                "|---|---|---|---|---|"]
        x = d[d["family"] == fam]
        for case in [c for c in CASES if c in set(x["case"])]:
            setting, main, to = (t.replace("\\\\%", "%").replace("\\%", "%").replace("$\\\\times C$", "x C")
                                 .replace("$\\times C$", "x C").replace("$^b$", "") for t in CASES[case])
            rows = x[x["case"] == case]
            fit = rows[rows["main_drift"].round(4) == 0.0344]
            dbl = rows[rows["main_drift"].round(4) == 0.0688]
            if "drift sweep point" in case:
                fit, dbl = rows, rows.iloc[0:0]
            md = lambda r: cell(r.iloc[0]).replace("$-$", "-") if len(r) else "-"
            out.append(f"| {setting} | {main} | {to} | {md(fit)} | {md(dbl)} |")
        out.append("")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=CAL_RESULTS / "robustness.tex")
    ap.add_argument("--full", type=Path, help="also write the one-row-per-setting table here")
    ap.add_argument("--md", type=Path, help="also write the per-setting list as Markdown here")
    args = ap.parse_args()
    if args.md:
        args.md.write_text(markdown_full(pd.read_csv(CAL_RESULTS / "stats_margins_first_look.csv")))
        print("wrote", args.md)
    if args.full:
        args.full.write_text(latex_full(pd.read_csv(CAL_RESULTS / "stats_margins_first_look.csv")))
        print("wrote", args.full)
    rows = summary(pd.read_csv(CAL_RESULTS / "stats_margins_first_look.csv"))
    for r in rows:
        print(r)
    args.out.write_text(latex(rows))
    print("wrote", args.out)


if __name__ == "__main__":
    main()
