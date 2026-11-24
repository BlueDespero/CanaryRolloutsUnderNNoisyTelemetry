"""Iteration 3 results as tables in measurable units (numbers only, no interpretation).

Reads the outputs of the iteration 3 runs and writes results/iter3/tables.md:

1. each main scenario (decision D34: latency drift 0.05 and 0.10): every policy's
   score and SARSOP's margin over it, converted to outage-equivalent minutes per 100
   releases, plus % of healthy releases rolled back, % of each kind of bad release
   shipped to 100%, and minutes per healthy release;
2. the one-knob sweep around each main: SARSOP (tuned alphabet, D35) vs the best
   tuned baseline, and tuned vs fixed-alphabet SARSOP;
3. the misspecification worlds (D28): margins and each side's regret, with post-hoc
   worlds (D37) flagged;
4. real-data per-window false alarms (healthy windows) for the documented defaults
   and the symbol tests.

Score unit: 1 = a critical bug reaching every user = 4.9% excess errors x 60 min =
2.94 full-outage minutes (decision D9), so a score difference d is d x 2.94 x 100
outage-equivalent minutes per 100 releases. "+/-" is a 95% interval (1.96 x paired SE).

Usage: uv run python scripts/iter3_tables.py [--dir results/iter3]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUTAGE_MINUTES = 0.049 * 60  # minutes per score unit (D9)
STEP_MINUTES = 5.0


def per100(d: float) -> float:
    return d * OUTAGE_MINUTES * 100


def margin(d: float, se: float) -> str:
    """SARSOP minus a policy, in outage-equivalent minutes per 100 releases, with a 95% interval."""
    if not np.isfinite(d) or (d == 0 and se == 0):
        return "—"
    return f"{per100(d):+.2f} ± {per100(1.96 * se):.2f}"


def pct(x: float) -> str:
    return "—" if not np.isfinite(x) else f"{100 * x:.1f}%"


def md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def kind(policy: str) -> str:
    if policy.startswith("SARSOP"):
        return "SARSOP"
    if policy in ("QMDP", "FIB"):
        return "bound"
    if policy.endswith("[oracle-tuned]"):
        return "oracle-tuned"
    return "default" if " default " in policy else "tuned"


def main_tables(sweep: pd.DataFrame, checks: list[dict]) -> str:
    out = []
    for c in (c for c in checks if c["varied"] == "main"):
        t = sweep[(sweep.varied == "main") & (sweep.drift == c["drift"])].copy()
        t = t[t.policy.map(kind) != "bound"]
        t["kind"] = t.policy.map(kind)
        order = {"SARSOP": 0, "tuned": 1, "default": 2, "oracle-tuned": 3}
        t = t.sort_values(["kind", "return"], key=lambda s: s.map(order) if s.name == "kind" else -s)
        rows = pd.DataFrame({
            "policy": t.policy, "kind": t.kind,
            "score": [f"{r:.4f} ± {1.96 * s:.4f}" for r, s in zip(t["return"], t.return_se)],
            "SARSOP minus it (outage-min / 100 releases)": [margin(d, s) for d, s in zip(t.sarsop_minus_policy, t.se_paired)],
            "healthy rolled back": t.false_rollback_rate.map(pct),
            "regressions shipped": t.escape_rate_regression.map(pct),
            "critical shipped": t.escape_rate_critical.map(pct),
            "silent shipped": t.escape_rate_silent.map(pct),
            "min per healthy release": (t.healthy_mean_steps * STEP_MINUTES).map(lambda x: f"{x:.0f}"),
        })
        if "harm_minutes_per_100" in t:  # iteration 4 onwards (D48)
            rows["harm (outage-min / 100 releases)"] = [f"{h:.1f} ± {1.96 * e:.1f}" for h, e in
                                                       zip(t.harm_minutes_per_100, t.harm_minutes_per_100_se)]
        out.append(f"### Main scenario, latency drift {c['drift']}\n\n"
                   f"SARSOP alphabet {tuple(c.get('sarsop_alphabet', ()))} ({c.get('sarsop_n_symbols', 9)} symbols); "
                   f"bounds [{c['sarsop_lower']:.4f}, {c['sarsop_upper']:.4f}], converged {c['sarsop_converged']}; "
                   f"failed checks: {c['failed_checks'] or 'none'}.\n\n" + md(rows))
    return "\n\n".join(out)


def sweep_table(checks: list[dict]) -> str:
    rows = []
    for c in checks:
        varied = c["varied"]
        rows.append({
            "scenario": "main" if varied == "main" else f"{varied} = {c[varied]}",
            "main drift": c["drift"] if varied != "drift" else "—",
            "SARSOP alphabet": str(tuple(c.get("sarsop_alphabet", ()))),
            "converged": c["sarsop_converged"],
            "best tuned baseline": c["best_baseline"],
            "SARSOP minus best (outage-min / 100)": margin(c["sarsop_minus_best_baseline"], c["sarsop_minus_best_baseline_se"]),
            "tuned minus fixed SARSOP": margin(c.get("tuned_minus_fixed_sarsop", np.nan), c.get("tuned_minus_fixed_sarsop_se", np.nan)),
            "oracle: SARSOP minus best": (margin(c["sarsop_minus_best_oracle"], c["sarsop_minus_best_oracle_se"])
                                          if "sarsop_minus_best_oracle" in c else "—"),
            "failed checks": "; ".join(c["failed_checks"]) or "none",
        })
    return md(pd.DataFrame(rows))


def misspec_table(mis: dict) -> str:
    rows = []
    for c in mis["misspecified"]:
        rows.append({
            "main drift": c["main_drift"], "world": c["world"], "post-hoc": "yes" if c.get("post_hoc") else "",
            "best baseline (prepared in assumed world)": c["best_baseline"],
            "SARSOP minus best": margin(c["sarsop_minus_best_baseline"], c["sarsop_minus_best_baseline_se"]),
            "SARSOP regret": margin(c.get("regret_sarsop", np.nan), c.get("regret_sarsop_se", np.nan)),
            "best tuned rule's regret": margin(c.get("regret_best_tuned", np.nan), c.get("regret_best_tuned_se", np.nan)),
            "re-solved SARSOP minus re-tuned best": margin(c.get("matched_sarsop_minus_best_retuned", np.nan),
                                                           c.get("matched_sarsop_minus_best_retuned_se", np.nan)),
        })
    return md(pd.DataFrame(rows))


def real_table(real: pd.DataFrame) -> str:
    h = real[(real.window_kind == "healthy")
             & (real.is_default | real.test.isin(["any flag", "SPRT LLR>0"]) | (real.family == "SARSOP tuned alphabet"))]
    h = h.assign(rule=h.family + ": " + h.test + h.setting.where(h.family == "SARSOP tuned alphabet", "").map(
        lambda s: f" ({s})" if s else ""))
    h = h.assign(cell=[f"{100 * r:.2f}% vs {100 * s:.2f}%" for r, s in zip(h.real_rate, h.sim_rate)])
    p = h.pivot_table(index="rule", columns=["source", "main_drift"], values="cell", aggfunc="first")
    p.columns = [f"{s} (drift {d})" for s, d in p.columns]
    return md(p.reset_index())


PRICE_LABEL = {"false_rollback": "false rollback cost", "healthy_completion": "value of shipping a healthy release",
               "regression_cost_ratio": "mild bug at 100% (x critical)", "time_cost": "time cost per window"}


def costs_table(table: pd.DataFrame, checks: list[dict]) -> str:
    """Iteration 4 price sweep: SARSOP vs the best tuned rule at each price, with harm and rates."""
    rows = []
    for c in checks:
        key = (table.main_drift == c["main_drift"]) & (table.price == c["price"])
        key &= table.value.isna() if c["value"] is None else np.isclose(table.value, c["value"])
        t = table[key].set_index("policy")
        s = t.loc["SARSOP"] if "SARSOP" in t.index else t.loc[[i for i in t.index if i.startswith("SARSOP")][0]]
        b = t.loc[c["best_baseline"]]
        rows.append({
            "main drift": c["main_drift"],
            "price": "main prices" if c["price"] == "main" else f"{PRICE_LABEL[c['price']]} = {c['value']:g}",
            "SARSOP alphabet": str(tuple(c["sarsop_alphabet"])), "converged": c["sarsop_converged"],
            "best tuned rule": c["best_baseline"],
            "SARSOP minus best (outage-min / 100)": margin(c["sarsop_minus_best_baseline"], c["sarsop_minus_best_baseline_se"]),
            "harm, SARSOP vs best (outage-min / 100)": f"{s.harm_minutes_per_100:.1f} vs {b.harm_minutes_per_100:.1f}",
            "healthy rolled back": f"{pct(s.false_rollback_rate)} vs {pct(b.false_rollback_rate)}",
            "regressions shipped": f"{pct(s.escape_rate_regression)} vs {pct(b.escape_rate_regression)}",
            "min per healthy release": f"{s.healthy_mean_steps * STEP_MINUTES:.0f} vs {b.healthy_mean_steps * STEP_MINUTES:.0f}",
            "failed checks": "; ".join(c["failed_checks"]) or "none",
        })
    return md(pd.DataFrame(rows))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=str(ROOT / "results" / "iter3"))
    d = Path(parser.parse_args().dir)
    parts = ["# Iteration 3 tables\n\nGenerated by `scripts/iter3_tables.py` from the files in this folder; "
             "numbers only. Margins are SARSOP minus the other policy in outage-equivalent minutes per 100 "
             "releases (1 score unit = 2.94 full-outage minutes), ± a 95% paired interval. "
             "\"Shipped\" = reached 100% of users."]
    if (d / "sweep_table.csv").exists():
        sweep, checks = pd.read_csv(d / "sweep_table.csv"), json.loads((d / "sweep_checks.json").read_text())
        if (d / "cusum_table.csv").exists():  # D57: the tuned CUSUM (B8), evaluated on the same releases
            cu = pd.read_csv(d / "cusum_table.csv")
            cu = cu[cu.policy.str.startswith("B8")].rename(columns={"main_drift": "drift"}).assign(varied="main")
            sweep = pd.concat([sweep, cu], ignore_index=True)
        parts += ["## 1. Main scenarios", main_tables(sweep, checks), "## 2. Sweep around each main", sweep_table(checks)]
    if (d / "misspec_checks.json").exists():
        parts += ["## 3. Misspecification (prepared in the assumed world, scored in the true one)",
                  misspec_table(json.loads((d / "misspec_checks.json").read_text()))]
    if (d / "real_false_alarms.csv").exists():
        parts += ["## 4. Real data: per-window firing rate on healthy windows, real vs simulated",
                  real_table(pd.read_csv(d / "real_false_alarms.csv"))]
    if (d / "costs_checks.json").exists():
        parts += ["## 5. Price sweep (iteration 4): each price varied around both mains, SARSOP re-solved and rules "
                  "re-tuned at that price; columns with \"vs\" are SARSOP vs the best tuned rule",
                  costs_table(pd.read_csv(d / "costs_table.csv"), json.loads((d / "costs_checks.json").read_text()))]
    (d / "tables.md").write_text("\n\n".join(parts) + "\n")
    print(f"wrote {d / 'tables.md'}")


if __name__ == "__main__":
    main()
