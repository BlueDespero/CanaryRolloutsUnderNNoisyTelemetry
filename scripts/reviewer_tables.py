"""Decision D69: three reviewer tables from committed results (no new experiments).

* **Per 1,000 releases** (review question 4): the ablation ladder's rates
  (``results/<cal>/stats_ladder.csv``) turned into counts per 1,000 releases at the main
  scenario's prior (5% bad).
* **Compute and reproducibility** (question 20):
  - SARSOP's solve time, policy size and time per decision, against the tuned SPRT's;
  - the size of the distilled points table;
  - the commands that regenerate everything.
* **IBM diagnostic** (questions 1-2):
  - detection with and without the calm warm-up before each incident ("kept");
  - median minutes from the incident start to a detection, under the headline
    calibration and the IBM calibration (D68's V0 and V2).

Writes results/<cal>/reviewer_tables.md and paper/tables/per1000.tex, compute.tex.
Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/reviewer_tables.py
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import numpy as np
import pandas as pd
from fair_tests import ibm_solution, main_solution
from run_iter2 import CAL_RESULTS, MAIN, MAIN_DRIFTS, realistic_params
from value_ceiling import OUTAGE_MIN_PER_100

BAD_PER_UNIT = realistic_params(**MAIN).bad_requests_per_unit  # D89: bad requests per score unit (17,640)
BAD_PER_MIN100 = BAD_PER_UNIT / OUTAGE_MIN_PER_100  # outage-min per 100 releases -> bad requests per release (60)

from canary.models import canary as cm
from canary.policies import AlphaVectorPolicy

ROOT = Path(__file__).resolve().parent.parent
TABLES = ROOT / "paper" / "tables"
LADDER_ROWS = ("B7", "CUSUM", "SPRT", "SARSOP on the default", "SARSOP on its tuned", "points table")


PLAIN = {"belief threshold B7": "Belief threshold (one threshold)", "CUSUM, tuned": "CUSUM, tuned",
         "SPRT, tuned": "SPRT, tuned (pre-registered)", "SARSOP on the default 9 symbols": "SARSOP, 9-symbol set",
         "SARSOP on its tuned symbols": "SARSOP, 16-symbol set", "SARSOP as a points table": "SARSOP as a points table",
         "Argo static": "Argo static gate, tuned"}


def per_1000() -> pd.DataFrame:
    """Counts per 1,000 releases at the main prior (5% bad), from the ladder plus the tuned Argo gate (D77).

    ``cost_vs_sarsop`` is the whole score gap (harm, waiting and wrong rollbacks valued at the
    model's prices) in outage-equivalent minutes per 1,000 releases: ten times the headline
    margin. ``outage_minutes_per_1000`` is harm to users only, which is why it differs less.
    """
    lad = pd.read_csv(CAL_RESULTS / "stats_ladder.csv")
    prior = realistic_params(**MAIN).prior
    rows = []
    for _, r in lad.iterrows():
        if not any(k in r.step for k in LADDER_ROWS):
            continue
        rows.append({"main_drift": r.main_drift, "policy": r.step.split(" (")[0],
                     "healthy_rolled_back_share": r.healthy_rolled_back, "mild_bugs_shipped_share": r.mild_shipped,
                     "healthy_rolled_back_per_1000": 1000 * prior[0] * r.healthy_rolled_back,
                     "mild_bugs_shipped_per_1000": 1000 * prior[1] * r.mild_shipped,
                     "minutes_to_ship": r.minutes_to_ship,
                     "outage_minutes_per_1000": 10 * r.harm_min_per_100,
                     "behind_sarsop_outage_min_per_1000": 10 * r.behind_sarsop_min_per_100})
    sweep = pd.read_csv(CAL_RESULTS / "sweep_table.csv")
    for d in MAIN_DRIFTS:
        m = sweep[(sweep.varied == "main") & np.isclose(sweep.drift, d)]
        sar = m[m.policy == "SARSOP"].iloc[0]
        a = m[m.policy.str.startswith("Argo static (")].iloc[0]
        rows.append({"main_drift": d, "policy": "Argo static",
                     "healthy_rolled_back_share": a.false_rollback_rate, "mild_bugs_shipped_share": a.escape_rate_regression,
                     "healthy_rolled_back_per_1000": 1000 * prior[0] * a.false_rollback_rate,
                     "mild_bugs_shipped_per_1000": 1000 * prior[1] * a.escape_rate_regression,
                     "minutes_to_ship": 5 * a.healthy_mean_steps,
                     "outage_minutes_per_1000": 10 * a.harm_minutes_per_100,
                     "behind_sarsop_outage_min_per_1000": 10 * OUTAGE_MIN_PER_100 * (sar["return"] - a["return"])})
    df = pd.DataFrame(rows)
    # D79: time saved by SARSOP (tuned symbols), as a share of each policy's own time to ship a healthy release
    sar_t = df[df.policy == "SARSOP on its tuned symbols"].set_index("main_drift").minutes_to_ship
    df["sarsop_time_saving"] = 1 - df.main_drift.map(sar_t) / df.minutes_to_ship
    return df


def _time_per_decision(pol, model, stage, n=2000) -> float:
    pol.reset(model)
    t0 = time.perf_counter()
    for i in range(n):
        pol.act(stage)
        pol.observe(cm.HOLD, i % (model.n_observations - 1))
    return (time.perf_counter() - t0) / n * 1e6


def compute() -> pd.DataFrame:
    rows = []
    for name, sol in [(f"headline, drift {d:g}", main_solution(d)) for d in MAIN_DRIFTS] + \
                     [("IBM calibration", ibm_solution())]:
        sar = AlphaVectorPolicy(sol.sarsop.policy, name="SARSOP")
        rows.append({
            "scenario": name, "states": sol.sarsop_model.n_states,
            "observation_symbols": sol.sarsop_model.n_observations,
            "sarsop_seconds_final_alphabet": sol.sarsop.seconds,
            "solve_and_tune_seconds_total": sol.seconds,
            "alpha_vectors": len(sol.sarsop.policy.alphas),
            "relative_gap": sol.sarsop.relative_gap,
            "sarsop_us_per_decision": _time_per_decision(sar, sol.sarsop_model, 2),
            "sprt_us_per_decision": _time_per_decision(sol.tuned["B6 SPRT"], sol.model, 2),
        })
    return pd.DataFrame(rows)


def ibm_diagnostic() -> pd.DataFrame:
    s = pd.read_csv(CAL_RESULTS / "fair_tests_summary.csv")
    v0 = pd.read_csv(CAL_RESULTS / "ibm_incidents_runs.csv")
    fair = pd.read_csv(CAL_RESULTS / "fair_tests_ibm_runs.csv")
    delays = {
        f"V0 drift {MAIN_DRIFTS[0]:g}": v0[np.isclose(v0.main_drift, MAIN_DRIFTS[0]) & (v0.variant == "preregistered")],
        "V2 IBM calibration": fair[(fair.fair_variant == "V2") & (fair.variant == "preregistered")],
    }
    rows = []
    for group, d in delays.items():
        x = s[s.group == group].pivot_table(index=["policy", "kind"], columns="segments",
                                            values="detected_share").reset_index()
        x = x[x.kind != "default"]
        med = d[d.detected].groupby("policy").delay_min.median()
        for _, r in x.iterrows():
            fs, pr = r["post hoc: from start"], r["preregistered"]
            rows.append({"calibration": group, "policy": r.policy, "detected_from_start": fs,
                         "detected_with_warmup": pr, "kept": pr / fs if fs > 0 else np.nan,
                         "median_delay_min": med.get(r.policy, np.nan)})
    return pd.DataFrame(rows)


def md_table(df: pd.DataFrame) -> str:
    """A Markdown table without the optional tabulate dependency."""
    head = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns)
    rows = ["| " + " | ".join(f"{v:.4g}" if isinstance(v, float) else str(v) for v in r) + " |"
            for r in df.itertuples(index=False)]
    return "\n".join([head, *rows])


def like_for_like(df: pd.DataFrame) -> pd.DataFrame:
    """D88: the body table in three blocks by input, each measured against the SARSOP with the same input.

    9 symbols: the ladder's rules against SARSOP on the default 9 symbols. 16 symbols: the SPRT and CUSUM
    tuned on SARSOP's symbols (``rules_tuned_symbols.csv``) against SARSOP on them. Raw numbers: the SPRT and
    CUSUM reading raw numbers (``frontier_headline.csv``, best return on the tuning releases) and the tuned
    Argo gate, against SARSOP on its 16 symbols (the rules see more than SARSOP here). Gaps are point
    estimates from the same evaluation releases (common random numbers)."""
    d0 = MAIN_DRIFTS[0]
    d = df[np.isclose(df.main_drift, d0)].set_index("policy")
    lad = pd.read_csv(CAL_RESULTS / "stats_ladder.csv")
    lad = lad[np.isclose(lad.main_drift, d0)]
    ret = {r.step.split(" (")[0]: r["return"] for _, r in lad.iterrows()}
    sym = pd.read_csv(CAL_RESULTS / "rules_tuned_symbols.csv")
    sym = sym[np.isclose(sym.main_drift, d0) & sym.symbols.str.startswith("16")].set_index("family")
    raw = pd.read_csv(CAL_RESULTS / "frontier_headline.csv")
    raw = raw[np.isclose(raw.main_drift, d0) & (raw.rules_read == "raw numbers")
              & (raw.sarsop == "SARSOP, tuned symbols")].set_index("rule")
    sweep = pd.read_csv(CAL_RESULTS / "sweep_table.csv")
    m = sweep[(sweep.varied == "main") & np.isclose(sweep.drift, d0)]
    argo_ret = m[m.policy.str.startswith("Argo static (")].iloc[0]["return"]

    def row(block, label, fr, mild, minutes, harm, r, ref):
        return {"block": block, "policy": label, "healthy_rolled_back_share": fr, "mild_bugs_shipped_share": mild,
                "minutes_to_ship": minutes, "harm_bad_requests_per_release": BAD_PER_MIN100 * harm, "ret": r,
                "ref": ref}

    def from_df(block, name, label, r, ref):
        x = d.loc[name]
        return row(block, label, x.healthy_rolled_back_share, x.mild_bugs_shipped_share, x.minutes_to_ship,
                   x.outage_minutes_per_1000 / 10, r, ref)  # outage-min per 100 releases

    # D104: SARSOP and the belief threshold watch one 1% window first, as every other rule does by itself;
    # SARSOP as solved stays as "skips the 1% window" (first_look_main.py)
    fl = pd.read_csv(CAL_RESULTS / "first_look_main.csv")
    fl = fl[np.isclose(fl.main_drift, d0)].set_index("policy")

    def from_fl(block, name, label, ref):
        x = fl.loc[next(p for p in fl.index if p.startswith(name))]
        return row(block, label, x.healthy_rolled_back, x.mild_shipped, x.minutes_to_ship, x.harm_min_per_100,
                   x["return"], ref)

    s9 = fl.loc["SARSOP, 9-symbol set, first look", "return"]
    s16 = fl.loc["SARSOP, 16-symbol set, first look", "return"]
    t9 = fl.loc["SARSOP, 9-symbol set, first look", "minutes_to_ship"]
    t16 = fl.loc["SARSOP, 16-symbol set, first look", "minutes_to_ship"]
    rows = [
        from_fl("9", "Belief threshold, first look", "Belief threshold", False),
        from_df("9", "CUSUM, tuned", "CUSUM", ret["CUSUM, tuned"], False),
        from_df("9", "SPRT, tuned", "SPRT (pre-registered)", ret["SPRT, tuned"], False),
        from_fl("9", "SARSOP, 9-symbol set, first look", "SARSOP", True),
        from_df("9", "SARSOP on the default 9 symbols", "SARSOP, skips the 1\\% window",
                ret["SARSOP on the default 9 symbols"], False),
    ]
    for fam in ("CUSUM", "SPRT"):
        x = sym.loc[fam]
        rows.append(row("16", fam, x.healthy_rolled_back, x.mild_shipped, x.minutes_to_ship, x.harm_min_per_100,
                        x["return"], False))
    rows.append(from_fl("16", "SARSOP, 16-symbol set, first look", "SARSOP", True))
    rows.append(from_df("16", "SARSOP on its tuned symbols", "SARSOP, skips the 1\\% window",
                        ret["SARSOP on its tuned symbols"], False))
    for fam in ("CUSUM", "SPRT"):
        x = raw.loc[f"{fam} (best return)"]
        rows.append(row("raw", fam, x.rule_fr, x.rule_mild, x.rule_minutes, x.rule_harm, x.rule_return, False))
    rows.append(from_df("raw", "Argo static", "Argo gate", argo_ret, False))
    out = pd.DataFrame(rows)
    ref = {"9": (s9, t9), "16": (s16, t16), "raw": (s16, t16)}
    out["behind_sarsop_bad_requests_per_release"] = [BAD_PER_UNIT * (ref[b][0] - r)
                                                     for b, r in zip(out.block, out.ret)]
    out["sarsop_time_saving"] = [1 - ref[b][1] / t for b, t in zip(out.block, out.minutes_to_ship)]
    return out


def latex_per_1000(df: pd.DataFrame) -> str:
    """The body's outcome table at the fitted drift (D79, regrouped by input in D88): rates per kind of release,
    time to ship and SARSOP's time saving, harm in bad requests and the total cost (the objective) in
    bad-request equivalents per release (D89, D91); each block is measured
    against the SARSOP with the same input; the best value per outcome column within a block in bold."""
    t = like_for_like(df)
    pc = lambda v: f"{100 * v:.1f}\\%"  # noqa: E731
    cols = [("healthy_rolled_back_share", pc), ("mild_bugs_shipped_share", pc),
            ("minutes_to_ship", "{:.0f}".format), ("sarsop_time_saving", lambda v: f"{100 * v:+.0f}\\%".replace("-", "$-$")),
            ("harm_bad_requests_per_release", "{:.0f}".format),
            ("behind_sarsop_bad_requests_per_release", lambda v: f"{v:+.0f}".replace("-", "$-$"))]
    gaps = ("sarsop_time_saving", "behind_sarsop_bad_requests_per_release")
    titles = {"9": "Each reads the 9-symbol set", "16": "Each reads the 16-symbol set",
              "raw": "Rules read the raw numbers (compared with SARSOP on the 16-symbol set, above)"}
    lines = []
    for k, (b, g) in enumerate(t.groupby("block", sort=False)):
        # the raw block's reference is the 16-symbol SARSOP above: it counts toward "best" there too
        pool = pd.concat([g, t[(t.block == "16") & t.ref]]) if b == "raw" else g
        pool = pool[~pool.policy.str.startswith("SARSOP, skips")]  # D104: the as-solved row is for contrast only
        best = {c: f(pool[c].min()) for c, f in cols if c not in gaps}
        if k:
            lines.append("\\addlinespace[3pt]")
        lines.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\textit{{{titles[b]}}}}} \\\\")
        for r in g.itertuples():
            cells = []
            for c, f in cols:
                v = getattr(r, c)
                if c in gaps and r.ref:
                    cells.append("---")
                    continue
                s_ = f(v)
                skip = r.policy.startswith("SARSOP, skips")
                cells.append(f"\\textbf{{{s_}}}" if c in best and s_ == best[c] and not skip else s_)
            lines.append(f"\\quad {r.policy} & " + " & ".join(cells) + " \\\\")
    return ("% generated by scripts/reviewer_tables.py (D88: like-for-like inputs)\n"
            "\\begin{tabular}{@{}lrrrrrr@{}}\n\\toprule\n"
            " & Healthy & Mild-bug & Minutes & Time & Harm & Total cost \\\\\n"
            "Policy & releases & releases & to ship & saved & (bad & above \\\\\n"
            " & rolled & shipped$^b$ & a healthy & by & requests & SARSOP \\\\\n"
            " & back$^a$ & & release$^c$ & SARSOP$^d$ & per release) & $^f$ \\\\\n\\midrule\n"
            + "\n".join(lines) + "\n\\bottomrule\n"
            # D93: one note line per metric, marked on its column; D91: the last column is the objective
            + "".join(f"\\multicolumn{{7}}{{@{{}}p{{13cm}}@{{}}}}{{\\footnotesize {note}}} \\\\\n" for note in (
                "Simulated releases, weighted by the initial belief. Each rule is compared with SARSOP in its block.",
                "SARSOP and the belief threshold watch one 1\\% window before their first decision, as the other "
                "rules do by themselves; ``skips the 1\\% window'' is SARSOP as solved.",
                "$^a$Share of healthy releases.",
                "$^b$Reaching every user; share of mild-bug releases.",
                "$^c$From the 1\\% stage to 100\\%, 5 minutes per check, so at least 25 (30 with the first look).",
                "$^d$Share of the rule's minutes to ship.",
                "$^f$The objective of Eq.~(\\ref{eq:objective}) times $C$ (harm plus rewards in Table~\\ref{tab:reward}).",
            ))
            + "\\end{tabular}\n")


def latex_compute(df: pd.DataFrame) -> str:
    body = "\n".join(
        f"{r.scenario} & {r.states} & {r.observation_symbols} & {r.sarsop_seconds_final_alphabet:.0f} & "
        f"{r.alpha_vectors} & {r.sarsop_us_per_decision:.0f} & {r.sprt_us_per_decision:.0f} \\\\"
        for r in df.itertuples())
    return ("\\begin{tabular}{@{}lrrrrrr@{}}\n\\toprule\n"
            "Scenario & States & Symbols & Solve (s) & $\\alpha$-vectors & SARSOP ($\\mu$s) & SPRT ($\\mu$s) \\\\\n"
            "\\midrule\n" + body + "\n\\bottomrule\n\\end{tabular}\n")


def main() -> None:
    if not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5r and CANARY_SOLUTION_CACHE")
    p, c, g = per_1000(), compute(), ibm_diagnostic()
    TABLES.mkdir(parents=True, exist_ok=True)
    (TABLES / "per1000.tex").write_text(latex_per_1000(p))
    (TABLES / "compute.tex").write_text(latex_compute(c))
    md = ["# Reviewer tables (D69, from committed results)", "",
          "## Per 1,000 releases (main scenario, 5% bad releases)", "", md_table(p), "",
          "## Compute (this machine: a cloud container, 4 cores)", "", md_table(c), "",
          ("Reproduce: `CANARY_CALIBRATION=iter5r uv run python scripts/run_all.py` (every step, resumable; "
           "`--analysis-only` regenerates tables and figures from committed results)."), "",
          "## IBM diagnostic: detection without and with the calm warm-up, and delay", "",
          md_table(g), ""]
    (CAL_RESULTS / "reviewer_tables.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
