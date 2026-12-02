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

from canary.models import canary as cm
from canary.policies import AlphaVectorPolicy

ROOT = Path(__file__).resolve().parent.parent
TABLES = ROOT / "paper" / "tables"
LADDER_ROWS = ("B7", "CUSUM", "SPRT", "SARSOP on the default", "SARSOP on its tuned", "points table")


PLAIN = {"belief threshold B7": "Belief threshold (one threshold)", "CUSUM, tuned": "CUSUM, tuned",
         "SPRT, tuned": "SPRT, tuned (pre-registered)", "SARSOP on the default 9 symbols": "SARSOP, 9 fixed symbols",
         "SARSOP on its tuned symbols": "SARSOP, tuned symbols", "SARSOP as a points table": "SARSOP as a points table",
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


def latex_per_1000(df: pd.DataFrame) -> str:
    """The body's outcome table at the fitted drift (D79): rates per kind of release, time to ship and SARSOP's
    time saving, harm and the overall score per 1,000 releases; each header states its denominator; the best
    value per outcome column in bold (the two gap-to-SARSOP columns have no "best")."""
    d = df[np.isclose(df.main_drift, MAIN_DRIFTS[0])].copy()
    d = d[~d.policy.str.contains("points table")]  # D77 round 3: readers took it for a separate method
    pc = lambda v: f"{100 * v:.1f}\\%"
    cols = [("healthy_rolled_back_share", pc), ("mild_bugs_shipped_share", pc),
            ("minutes_to_ship", "{:.0f}".format), ("sarsop_time_saving", lambda v: f"{100 * v:+.0f}\\%".replace("-", "$-$")),
            ("outage_minutes_per_1000", "{:.0f}".format), ("behind_sarsop_outage_min_per_1000", "{:+.1f}".format)]
    gaps = ("sarsop_time_saving", "behind_sarsop_outage_min_per_1000")
    best = {c: f(d[c].min()) for c, f in cols if c not in gaps}

    def cell(c, f, v, sarsop):
        if c in gaps and sarsop:
            return "---"
        t = f(v)
        return f"\\textbf{{{t}}}" if c in best and t == best[c] else t

    short = {**PLAIN, "belief threshold B7": "Belief threshold", "SPRT, tuned": "SPRT, tuned (pre-registered)",
             "Argo static": "Argo gate, tuned"}  # short labels: the table is scaled to the column width
    body = "\n".join(f"{short.get(r.policy, r.policy)} & "
                      + " & ".join(cell(c, f, getattr(r, c), r.policy == "SARSOP on its tuned symbols") for c, f in cols)
                      + " \\\\" for r in d.itertuples())
    return ("\\begin{tabular}{@{}lrrrrrr@{}}\n\\toprule\n"
            " & Healthy & Mild-bug & Minutes & Time & Harm & Overall \\\\\n"
            "Policy & releases & releases & to ship & saved & (outage- & score \\\\\n"
            " & rolled & shipped & a healthy & by & min per & vs SARSOP \\\\\n"
            " & back & & release & SARSOP & 1,000) & (per 1,000) \\\\\n\\midrule\n"
            + body + "\n\\bottomrule\n\\end{tabular}\n")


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
