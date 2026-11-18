"""Every paper figure from committed results (iteration 4 plan, step 4; D48).

Run on the ``paper-freeze`` tag so the figures, tables and method text describe the
same code. Reads only committed results files (no simulation), except the policy maps
and belief traces, which re-solve the two main scenarios through the solution cache
(set CANARY_SOLUTION_CACHE to reuse the solves) and warn if the re-solved policy's
alphabet or value bounds differ from the headline sweep's.

Sources (decision D47: the headline uses iteration 3's alphabet protocol):
- results/iter3/sweep_checks.json: SARSOP vs best tuned rule per scenario;
- results/iter3/misspec_checks.json: regret in misspecified worlds;
- results/iter4/costs_checks.json, results/iter4/pareto_points.csv: prices and Pareto;
- results/iter4/real_false_alarms.csv: per-window false alarms on real windows.

Writes figures/paper/<name>.pdf and .png. Colours: the reference categorical palette's
first three slots (blue, orange, aqua; valid for overlapping marks in both colour-vision
checks), greys for context, and marker shapes as a second cue so print in black and
white stays readable. One y-scale per panel; every margin in outage-minutes per 100
releases (1 score unit = 2.94 full-outage minutes, D9), ± a 95% interval.

Usage: uv run python scripts/make_figures.py [--only NAME ...]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
# CANARY_CALIBRATION=iter5 (D54): every figure from results/iter5 (headline after the refit);
# the default draws the iteration 3-4 figures from results/iter3 and results/iter4.
# The calibration and its main drifts come from run_iter2, the single source of truth.
from run_iter2 import CALIBRATION, MAIN_DRIFTS  # noqa: E402

if CALIBRATION == "iter5":
    R3 = R4 = ROOT / "results" / "iter5"
else:
    R3, R4 = ROOT / "results" / "iter3", ROOT / "results" / "iter4"
MEASURED, NOISY = MAINS = tuple(MAIN_DRIFTS)
OUT = ROOT / "figures" / "paper" / ("iter5" if CALIBRATION == "iter5" else "")  # D54: kept apart until the headline is chosen
MIN100 = 294.0  # outage-minutes per 100 releases per score unit (D9)
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"  # categorical slots 1-3
INK, MUTED, GRID, CONTEXT = "#0b0b0b", "#52514e", "#e4e3df", "#b8b7b1"
def _drift(x: float) -> str:
    """0.05 -> "0.05", 0.1 -> "0.10" (the iteration 3-4 labels), 0.0373 -> "0.0373"."""
    two = f"{x:.2f}"
    return two if abs(float(two) - x) < 1e-12 else f"{x:g}"


DRIFT_STYLE = {MEASURED: (BLUE, "o", f"drift {_drift(MEASURED)} (measured)"),
               NOISY: (ORANGE, "s", f"drift {_drift(NOISY)} (noisy)")}

plt.rcParams.update({
    "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "legend.fontsize": 7,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42,
})


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    # No creation date in the PDF, so an unchanged figure gives an unchanged file.
    fig.savefig(OUT / f"{name}.pdf", dpi=300, metadata={"CreationDate": None})
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)
    print(f"  wrote {(OUT / name).relative_to(ROOT)}.pdf/.png")


def zero_line(ax, vertical: bool = True) -> None:
    (ax.axvline if vertical else ax.axhline)(0, color=MUTED, lw=0.8, zorder=1)


# ----------------------------------------------------------------------------- sweep

SCENARIO_LABEL = {"drift": "latency drift", "error_cv": "error-rate wobble", "silent_share": "silent share",
                  "inflight": "in-flight cost", "requests": "requests / window", "p_bad": "share of bad releases"}


def sweep_margins() -> None:
    """SARSOP minus the best tuned rule, per scenario, both main drifts (dot + 95% CI)."""
    checks = json.loads((R3 / "sweep_checks.json").read_text())
    rows = []
    for c in checks:
        v = c["varied"]
        name = "main scenario" if v == "main" else f"{SCENARIO_LABEL[v]} = {c[v]:g}"
        drift = c["drift"] if v != "drift" else None  # drift points are shared by both mains
        rows.append((name, drift, c["sarsop_minus_best_baseline"] * MIN100,
                     1.96 * c["sarsop_minus_best_baseline_se"] * MIN100))
    names = list(dict.fromkeys(r[0] for r in rows))
    fig, ax = plt.subplots(figsize=(3.4, 0.22 * len(names) + 0.8))
    offsets = {MEASURED: -0.15, NOISY: 0.15, None: 0.0}
    for name, drift, m, ci in rows:
        y = names.index(name) + offsets[drift]
        color, marker, _ = DRIFT_STYLE.get(drift, (MUTED, "D", "shared"))
        ax.errorbar(m, y, xerr=ci, fmt=marker, color=color, ms=4, lw=1, capsize=0)
    zero_line(ax)
    ax.set_yticks(range(len(names)), names)
    ax.invert_yaxis()
    ax.set_xlabel("SARSOP minus best tuned rule (outage-min / 100 releases)")
    handles = [plt.Line2D([], [], marker=m, color=c, ls="", ms=4) for c, m, _ in DRIFT_STYLE.values()]
    handles.append(plt.Line2D([], [], marker="D", color=MUTED, ls="", ms=4))
    ax.legend(handles, [l for *_, l in DRIFT_STYLE.values()] + ["drift varied (both mains)"],
              loc="upper center", bbox_to_anchor=(0.35, -0.12), ncol=2)
    save(fig, "sweep_margins")


# ----------------------------------------------------------------------- misspecified


def misspec_regret() -> None:
    """Each side's regret per test world (loss from wrong assumptions), one panel per drift."""
    mis = json.loads((R3 / "misspec_checks.json").read_text())["misspecified"]
    drifts = sorted({c["main_drift"] for c in mis})
    worlds = list(dict.fromkeys(c["world"] for c in mis))
    fig, axes = plt.subplots(1, len(drifts), figsize=(7.0, 0.2 * len(worlds) + 0.9), sharey=True, sharex=True)
    for ax, d in zip(np.atleast_1d(axes), drifts):
        for c in (c for c in mis if c["main_drift"] == d):
            y = worlds.index(c["world"])
            for key, color, marker, dy in (("regret_sarsop", BLUE, "o", -0.15),
                                           ("regret_best_tuned", ORANGE, "s", 0.15)):
                ax.errorbar(c[key] * MIN100, y + dy, xerr=1.96 * c[f"{key}_se"] * MIN100,
                            fmt=marker, color=color, ms=3.5, lw=0.9)
        zero_line(ax)
        ax.set_title(f"main scenario, drift {d:g}", loc="left")
        ax.set_xlabel("regret (outage-min / 100 releases)")
    ax0 = np.atleast_1d(axes)[0]
    ax0.set_yticks(range(len(worlds)), [w.replace("post-hoc: ", "post-hoc*: ") for w in worlds])
    ax0.invert_yaxis()
    handles = [plt.Line2D([], [], marker="o", color=BLUE, ls="", ms=4),
               plt.Line2D([], [], marker="s", color=ORANGE, ls="", ms=4)]
    fig.legend(handles, ["SARSOP", "best tuned rule"], loc="upper right", ncol=2, bbox_to_anchor=(1.0, 1.06))
    fig.text(0.0, -0.04, "* added after seeing real data (not pre-registered)", color=MUTED, fontsize=6.5)
    save(fig, "misspec_regret")


# --------------------------------------------------------------------------- prices

PRICE_LABEL = {"false_rollback": "false rollback cost", "healthy_completion": "value of shipping",
               "regression_cost_ratio": "mild bug at 100% (× critical)", "time_cost": "time cost / window"}


def cost_margins() -> None:
    path = R4 / "costs_checks.json"
    if not path.exists():
        print("  skip cost_margins: results/iter4/costs_checks.json missing")
        return
    checks = json.loads(path.read_text())
    labels = []
    for c in checks:
        labels.append("main prices" if c["price"] == "main" else f"{PRICE_LABEL[c['price']]} = {c['value']:g}")
    # Rows in a fixed order: main prices first, then each price low -> high.
    order = sorted(range(len(checks)), key=lambda i: (checks[i]["price"] != "main",
                   list(PRICE_LABEL).index(checks[i]["price"]) if checks[i]["price"] in PRICE_LABEL else -1,
                   checks[i]["value"] or 0))
    names = list(dict.fromkeys(labels[i] for i in order))
    fig, ax = plt.subplots(figsize=(3.4, 0.22 * len(names) + 1.0))
    for lab, c in zip(labels, checks):
        color, marker, _ = DRIFT_STYLE[c["main_drift"]]
        y = names.index(lab) + (-0.15 if c["main_drift"] == MEASURED else 0.15)
        ax.errorbar(c["sarsop_minus_best_baseline"] * MIN100, y,
                    xerr=1.96 * c["sarsop_minus_best_baseline_se"] * MIN100, fmt=marker, color=color, ms=4, lw=1)
    zero_line(ax)
    ax.set_yticks(range(len(names)), names)
    ax.invert_yaxis()
    ax.set_xlabel("SARSOP minus best tuned rule (outage-min / 100 releases)")
    handles = [plt.Line2D([], [], marker=m, color=c, ls="", ms=4) for c, m, _ in DRIFT_STYLE.values()]
    lows = [(c["sarsop_minus_best_baseline"] - 1.96 * c["sarsop_minus_best_baseline_se"]) * MIN100 for c in checks]
    ax.set_xlim(left=min(-0.5, min(lows) - 0.3))  # never hide a loss
    ax.legend(handles, [l for *_, l in DRIFT_STYLE.values()], loc="lower center", bbox_to_anchor=(0.5, 1.0),
              ncol=2, frameon=False)
    save(fig, "cost_margins")


# --------------------------------------------------------------------------- pareto


def frontier(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Indices of the lower-left frontier (no point both faster and less harmful), by x."""
    order = np.argsort(x)
    best, keep = math.inf, []
    for i in order:
        if y[i] < best:
            best, keep = y[i], keep + [i]
    return np.array(keep, int)


LABEL_BOX = dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.85)
PARETO_MAX_MINUTES = 100  # x-axis limit; slower settings roll back most healthy releases


def coin_flip_mix(sarsop: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Frontier of SARSOP combined with a blind rollback: with probability q, roll back at once.

    Exact from the simulated numbers (D50): the coin is independent of the telemetry, so
    per attempt a healthy release takes q x 5 + (1 - q) x m minutes (m = SARSOP's minutes
    per attempt; 5 = one window, as the roll-back-everything policy shows) and ships with
    probability (1 - q) x c; harm is (1 - q) x H + q x (harm of rolling back at once).
    """
    finite = sarsop[np.isfinite(sarsop.minutes_to_ship_healthy)]
    at_once = sarsop[~np.isfinite(sarsop.minutes_to_ship_healthy)]
    if at_once.empty or finite.empty:
        return np.array([]), np.array([])
    z = at_once.iloc[0]
    xs, ys = [], []
    for _, r in finite.iterrows():
        done = r.minutes_per_healthy_release / r.minutes_to_ship_healthy
        for q in np.linspace(0, 0.95, 191):
            per_try = q * z.minutes_per_healthy_release + (1 - q) * r.minutes_per_healthy_release
            xs.append(per_try / ((1 - q) * done))
            ys.append((1 - q) * r.harm_minutes_per_100 + q * z.harm_minutes_per_100)
    xs, ys = np.array(xs), np.array(ys)
    f = frontier(xs, ys)
    return xs[f], ys[f]


def pareto() -> None:
    """Speed (minutes until a healthy release ships, D49) vs harm (D48), one panel per drift.

    Lower-left is better. The x-axis stops at ``PARETO_MAX_MINUTES``: slower rule settings
    are counted in the panel, not drawn. The dashed line is the harm from silent bugs alone
    (bad releases with healthy telemetry): no policy can see them, so harm below it is only
    reached by rolling back healthy releases too (which also stops some silent bugs by luck).
    """
    path = R4 / "pareto_points.csv"
    if not path.exists():
        print("  skip pareto: results/iter4/pareto_points.csv missing")
        return
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from run_iter2 import MAIN, realistic_params

    p = pd.read_csv(path)
    best = {c["main_drift"]: c["best_baseline"] for c in json.loads((R4 / "costs_checks.json").read_text())
            if c["price"] == "main"}
    drifts = sorted(p.main_drift.unique())
    fig, axes = plt.subplots(1, len(drifts), figsize=(7.0, 3.0), sharey=True)
    for ax, d in zip(np.atleast_1d(axes), drifts):
        q = p[p.main_drift == d]
        rules, sarsop, dflt = q[q.kind == "rule"], q[q.kind == "sarsop"], q[q.kind == "default"]
        fin = rules[np.isfinite(rules.minutes_to_ship_healthy)]
        shown = fin[fin.minutes_to_ship_healthy <= PARETO_MAX_MINUTES]
        ax.scatter(shown.minutes_to_ship_healthy, shown.harm_minutes_per_100, s=6, color=CONTEXT,
                   edgecolors="none", zorder=2)
        f = frontier(fin.minutes_to_ship_healthy.to_numpy(), fin.harm_minutes_per_100.to_numpy())
        ax.step(fin.minutes_to_ship_healthy.to_numpy()[f], fin.harm_minutes_per_100.to_numpy()[f],
                where="post", color=MUTED, lw=1.2, zorder=3)
        params = realistic_params(**dict(MAIN, drift=d))
        floor = 100 * params.prior[3] * params.silent_cost_ratio * params.critical_outage_minutes
        ax.axhline(floor, color=MUTED, lw=0.7, ls="--", zorder=1)
        mx, my = coin_flip_mix(sarsop)
        ax.plot(mx, my, color=BLUE, lw=1.2, ls=":", zorder=4)
        s = sarsop[np.isfinite(sarsop.minutes_to_ship_healthy)].sort_values("harm_weight")
        # SARSOP's own frontier as a line; a weight whose solve is beaten by another weight's
        # (a timed-out solve that tuned to a different alphabet) as a hollow dot.
        sf = frontier(s.minutes_to_ship_healthy.to_numpy(), s.harm_minutes_per_100.to_numpy())
        on = np.zeros(len(s), bool)
        on[sf] = True
        ax.plot(s.minutes_to_ship_healthy.to_numpy()[sf], s.harm_minutes_per_100.to_numpy()[sf], "-o", color=BLUE,
                ms=3.5, lw=1.8, zorder=5)
        ax.scatter(s.minutes_to_ship_healthy[~on], s.harm_minutes_per_100[~on], s=14, facecolors="white",
                   edgecolors=BLUE, linewidths=1.0, zorder=5)
        # Axis height and label places follow the harm scale: iteration 4 (P(bad) 0.15) reaches
        # about 45 outage-min; iteration 5 (P(bad) 0.05) stays under about 15.
        top = max(shown.harm_minutes_per_100.max(), dflt.harm_minutes_per_100.max(), s.harm_minutes_per_100.max())
        small = top < 30
        ymax = 2 * np.ceil(0.6 * top) if small else 48
        cut = 2.3 * floor if small else 30  # defaults above this ship almost every mild bug
        main = s[s.harm_weight == 1.0].iloc[0]
        ax.annotate("SARSOP,\nmain prices", (main.minutes_to_ship_healthy, main.harm_minutes_per_100),
                    xytext=(21, 2 * ymax / 48), textcoords="data", ha="left", va="bottom", fontsize=6.5, color=BLUE,
                    bbox=LABEL_BOX, arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.6))
        b = rules[rules.setting == best[d]].iloc[0]
        ax.scatter(b.minutes_to_ship_healthy, b.harm_minutes_per_100, marker="D", s=26, color=INK,
                   edgecolors="white", linewidths=0.6, zorder=6)
        ax.annotate(f"best tuned rule,\nmain prices ({b.family})", (b.minutes_to_ship_healthy, b.harm_minutes_per_100),
                    xytext=(45, 6) if small else (10, 16), textcoords="offset points", fontsize=6.5, color=INK,
                    bbox=LABEL_BOX, arrowprops=dict(arrowstyle="-", color=INK, lw=0.6))
        ax.scatter(dflt.minutes_to_ship_healthy, dflt.harm_minutes_per_100, marker="^", s=28, color=ORANGE,
                   edgecolors="white", linewidths=0.6, zorder=6)
        cluster = dflt[dflt.harm_minutes_per_100 > cut]
        if len(cluster):
            ax.annotate("Flagger, Argo, CodeDeploy,\nSLO burn rate, B1 defaults:\nship almost every mild bug",
                        (cluster.minutes_to_ship_healthy.max(), cluster.harm_minutes_per_100.median()),
                        xytext=(12, 0), textcoords="offset points", va="center", fontsize=6.5, color=MUTED,
                        bbox=LABEL_BOX)
        for _, r in dflt[dflt.harm_minutes_per_100 <= cut].iterrows():
            below = r.minutes_to_ship_healthy < 50  # the Kayenta default sits next to SARSOP's curve
            ax.annotate(f"{r.family.replace('B6 ', '')} default", (r.minutes_to_ship_healthy, r.harm_minutes_per_100),
                        xytext=(8, -12) if below else (-4, -13) if small else (0, 9), textcoords="offset points",
                        ha="left" if below or small else "center", fontsize=6.5, color=MUTED, bbox=LABEL_BOX,
                        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6) if below else None)
        hidden = len(rules) - len(shown)
        ax.text(0.98, 0.98, f"{len(rules)} rule settings; {hidden} slower ones\n"
                f"(they roll back most healthy releases) are off the plot",
                transform=ax.transAxes, ha="right", va="top", fontsize=6, color=MUTED, bbox=LABEL_BOX)
        ax.set_xlim(20, PARETO_MAX_MINUTES)
        ax.set_ylim(0, ymax)
        ax.set_title(f"latency drift {d:g} ({'as measured' if d == MEASURED else 'noisier'})", loc="left")
        ax.set_xlabel("minutes until a healthy release ships\n(a wrong rollback counts as a retry)")
    np.atleast_1d(axes)[0].set_ylabel("harm to users\n(outage-minutes per 100 releases)")
    handles = [plt.Line2D([], [], marker="o", color=CONTEXT, ls="", ms=3),
               plt.Line2D([], [], color=MUTED, lw=1.2),
               plt.Line2D([], [], marker="o", color=BLUE, lw=1.8, ms=3.5),
               plt.Line2D([], [], marker="D", color=INK, ls="", ms=4.5),
               plt.Line2D([], [], marker="^", color=ORANGE, ls="", ms=5),
               plt.Line2D([], [], color=MUTED, lw=0.7, ls="--"),
               plt.Line2D([], [], color=BLUE, lw=1.2, ls=":")]
    fig.legend(handles, ["one rule setting (8 families, whole tuning grid)", "best rules: nothing faster with less harm",
                         "SARSOP, re-solved with more or less weight on harm", "best tuned rule at the main prices",
                         "documented tool defaults",
                         "harm from silent bugs alone; below it, harm falls only\nthrough blind rollbacks",
                         "SARSOP plus a blind coin-flip rollback at the start"],
               loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=3, fontsize=6.5)
    fig.subplots_adjust(bottom=0.36, wspace=0.08)
    save(fig, "pareto")


# ------------------------------------------------------------------------ real data

REAL_SOURCES = {"wikimedia_week_d": "Wikimedia Mar", "wikimedia_week_c": "Wikimedia Sep",
                "wikimedia_week_a": "Wikimedia late Oct", "wikimedia_week_b": "Wikimedia Nov",
                "zenodo": "Zenodo", "nasa": "NASA (errors only)"}


def real_false_alarms() -> None:
    """How often the 9-symbol flag fires on real vs simulated healthy windows, per source."""
    path = R4 / "real_false_alarms.csv"
    t = pd.read_csv(path)
    t = t[(t.window_kind == "healthy") & (t.test == "any flag") & t.family.str.startswith("symbols")]
    drifts = sorted(t.main_drift.unique())
    srcs = [s for s in REAL_SOURCES if s in set(t.source)]
    fig, axes = plt.subplots(1, len(drifts), figsize=(7.0, 0.3 * len(srcs) + 0.9), sharey=True, sharex=True)
    for ax, d in zip(np.atleast_1d(axes), drifts):
        q = t[t.main_drift == d].set_index("source")
        for i, s in enumerate(srcs):
            r = q.loc[s]
            ax.plot([100 * r.sim_rate, 100 * r.real_rate], [i, i], color=CONTEXT, lw=1.5, zorder=1)
            ax.plot(100 * r.sim_rate, i, "o", color=BLUE, ms=4.5, zorder=2)
            ax.plot(100 * r.real_rate, i, "s", color=ORANGE, ms=4.5, zorder=3)
        ax.set_title(f"monitoring calibrated for drift {d:g}", loc="left")
        ax.set_xlabel("healthy windows flagged (%)")
    ax0 = np.atleast_1d(axes)[0]
    ax0.set_yticks(range(len(srcs)), [REAL_SOURCES[s] for s in srcs])
    ax0.invert_yaxis()
    handles = [plt.Line2D([], [], marker="o", color=BLUE, ls="", ms=4.5),
               plt.Line2D([], [], marker="s", color=ORANGE, ls="", ms=4.5)]
    if len(srcs) > 3:
        fig.legend(handles, ["simulated", "real"], loc="upper right", ncol=2, bbox_to_anchor=(1.0, 1.08))
    else:  # a short figure: the legend would cover a panel title
        fig.legend(handles, ["simulated", "real"], loc="lower center", ncol=2, bbox_to_anchor=(0.5, 0.0))
        fig.subplots_adjust(bottom=0.42)
    save(fig, "real_false_alarms")


# ------------------------------------------------------------------ information/stage


def information_by_stage() -> None:
    """Bits one window carries about the release's health, by stage: fixed vs tuned labels."""
    checks = {c["drift"]: c for c in json.loads((R3 / "sweep_checks.json").read_text()) if c["varied"] == "main"}
    fig, ax = plt.subplots(figsize=(3.4, 2.3))
    for d, c in sorted(checks.items()):
        color, marker, label = DRIFT_STYLE[d]
        stages = list(c["observation_information_bits"])
        x = range(len(stages))
        ax.plot(x, list(c["observation_information_bits"].values()), "-" + marker, color=color, ms=4, lw=2,
                label=f"{label}, tuned labels")
        ax.plot(x, list(c["fixed_observation_information_bits"].values()), "--" + marker, color=color, ms=4,
                lw=1.2, mfc="white", label=f"{label}, fixed 9 labels")
    ax.set_xticks(range(len(stages)), stages)
    ax.set_xlabel("canary stage (share of traffic)")
    ax.set_ylabel("information per window (bits)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.22), ncol=1)
    save(fig, "information_by_stage")


# ------------------------------------------------------------------- policy pictures


ACTION_STYLE = {"progress": (BLUE, "^"), "hold": (CONTEXT, "o"), "rollback": (ORANGE, "s")}


def main_solutions() -> dict:
    """The two main scenarios' solutions (D34), via the solution cache when it is set."""
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from run_iter2 import MAIN, realistic_params

    from canary import experiment as ex

    # The headline policies (results/iter3, D47) are not stored, so the two mains are re-solved
    # (cached under the current code). Check the re-solve against the headline: same alphabet
    # and the same SARSOP value bounds within the solver's gap.
    headline = {c["drift"]: c for c in json.loads((R3 / "sweep_checks.json").read_text()) if c["varied"] == "main"}
    sols = {}
    for d in MAINS:
        sol = ex.solve_scenario(realistic_params(**dict(MAIN, drift=d)), n_tune=200)
        h = headline[d]
        same_alphabet = tuple(sol.sarsop_params.telemetry.alphas) == tuple(h["sarsop_alphabet"])
        gap = max(abs(h["sarsop_upper"]), 1e-9) * max(h["sarsop_relative_gap"], sol.sarsop.relative_gap)
        same_value = abs(sol.sarsop.lower - h["sarsop_lower"]) <= gap + 1e-6
        if not (same_alphabet and same_value):
            print(f"  WARNING drift {d}: re-solved SARSOP differs from the headline (alphabet "
                  f"{sol.sarsop_params.telemetry.alphas} vs {tuple(h['sarsop_alphabet'])}, lower bound "
                  f"{sol.sarsop.lower:.5f} vs {h['sarsop_lower']:.5f})")
        sols[d] = sol
    return sols


def policy_maps(sols: dict) -> None:
    """SARSOP's action at each belief, one ternary plot per stage, one row per drift.

    Corners: healthy, mild bug (regression), critical bug. Silent faults look healthy, so
    P(silent)/P(healthy) stays at its prior ratio; the maps show the beliefs reachable
    with it (``reachable_belief``).
    """
    import mpltern  # noqa: F401  (registers the "ternary" projection)

    from canary import experiment as ex
    from canary.models import canary as cm

    grid = ex.simplex_grid(40)
    stages = sols[MEASURED].sarsop_params.stages
    fig = plt.figure(figsize=(7.0, 3.3))
    for row, (d, sol) in enumerate(sols.items()):
        params, alphas = sol.sarsop_params, sol.sarsop.policy
        for c, share in enumerate(stages):
            ax = fig.add_subplot(2, len(stages), row * len(stages) + c + 1, projection="ternary")
            actions = np.array([alphas.action(ex.reachable_belief(params, c, v)) for v in grid])
            for a, name in enumerate(cm.ACTIONS):
                m = actions == a
                color, marker = ACTION_STYLE[name]
                ax.scatter(grid[m, 0], grid[m, 1], grid[m, 2], s=2.2, marker=marker, color=color,
                           edgecolors="none", rasterized=True)
            ax.grid(False)
            for axis in (ax.taxis, ax.laxis, ax.raxis):
                axis.set_ticks([])
            ax.set_tlabel("healthy", fontsize=6, labelpad=1)
            ax.set_llabel("mild", fontsize=6, labelpad=1)
            ax.set_rlabel("critical", fontsize=6, labelpad=1)
            if row == 0:
                ax.set_title(f"stage {share:.0%}", pad=12)
            if c == 0:
                ax.text(-0.45, 0.5, DRIFT_STYLE[d][2], transform=ax.transAxes, rotation=90,
                        va="center", ha="center", fontsize=7.5, color=INK)
    handles = [plt.Line2D([], [], marker=mk, ls="", color=col, ms=5) for col, mk in ACTION_STYLE.values()]
    fig.legend(handles, list(ACTION_STYLE), loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.02))
    fig.subplots_adjust(left=0.06, right=0.99, top=0.88, bottom=0.1, wspace=0.45, hspace=0.55)
    save(fig, "policy_maps")


def belief_traces(sols: dict, n: int = 20) -> None:
    """How SARSOP's estimate P(bad release) moves window by window, healthy vs mild-bug releases.

    One figure per main scenario (belief_traces_drift_<d>). Each line is one simulated
    release; each point is SARSOP's estimate after one 5-minute window. Left: healthy
    releases; right: releases with a mild bug (regression). The estimate starts at the
    prior share of bad releases (15%). It cannot fall below P(silent | looks healthy),
    about 5%, because silent bugs produce healthy telemetry. One release per panel is
    drawn darker to make a single path easy to follow.
    """
    from canary import experiment as ex
    from canary import simulate as sim

    for d, sol in sols.items():
        params, model = sol.sarsop_params, sol.sarsop_model
        prior_bad = 1 - params.prior[0]
        floor = params.prior[3] / (params.prior[0] + params.prior[3])
        fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.7), sharey=True)
        for ax, (health, title) in zip(axes, ((0, f"{n} healthy releases"), (1, f"{n} releases with a mild bug"))):
            ends = {"rollback": [], "complete": []}
            for i in range(n):
                pol = ex.RecordingAlphaPolicy(sol.sarsop.policy, name="SARSOP")
                ep = sim.run_episode(model, params, pol, health=health, seed=ex.SEED_EVAL, episode=i)
                y = [prior_bad] + pol.trace
                minutes = np.arange(len(y)) * params.step_minutes
                example = i == 0
                ax.plot(minutes, y, color=BLUE, lw=1.8 if example else 0.8, alpha=1.0 if example else 0.35,
                        zorder=3 if example else 2, marker="o" if example else None, ms=2.5)
                ends["rollback" if ep.outcome == "rollback" else "complete"].append((minutes[-1], y[-1]))
            for kind, (color, marker, label) in {"complete": (AQUA, "^", "shipped to 100% of users"),
                                                 "rollback": (ORANGE, "s", "rolled back")}.items():
                if ends[kind]:
                    x, y = zip(*ends[kind])
                    ax.scatter(x, y, s=18, marker=marker, color=color, zorder=4, edgecolors="white",
                               linewidths=0.5, label=label)
            ax.axhline(prior_bad, color=MUTED, lw=0.7, ls=":", zorder=1)
            ax.axhline(floor, color=MUTED, lw=0.7, ls="--", zorder=1)
            ax.set_title(f"{title}: {len(ends['complete'])} shipped, {len(ends['rollback'])} rolled back",
                         loc="left")
            ax.set_xlabel("minutes since the rollout started")
        ax0 = axes[0]
        x_right = ax0.get_xlim()[1]
        ax0.text(x_right, prior_bad + 0.015, f"start: {100 * prior_bad:.0f}% of releases are bad", ha="right", va="bottom",
                 fontsize=6.5, color=MUTED)
        ax1 = axes[1]  # its bottom strip is empty: the floor's label goes there
        ax1.text(ax1.get_xlim()[1], floor - 0.008, "lowest possible: silent bugs look healthy", ha="right",
                 va="top", fontsize=6.5, color=MUTED)
        ax0.set_ylabel("SARSOP's estimate:\nP(release is bad)")
        ax0.set_ylim(-0.08, 1.03)  # room under the floor line for its label
        ax0.set_yticks(np.linspace(0, 1, 6))
        handles = [plt.Line2D([], [], color=BLUE, lw=0.8, alpha=0.5),
                   plt.Line2D([], [], color=BLUE, lw=1.8, marker="o", ms=2.5),
                   plt.Line2D([], [], marker="^", color=AQUA, ls="", ms=5),
                   plt.Line2D([], [], marker="s", color=ORANGE, ls="", ms=5)]
        fig.legend(handles, ["one simulated release", "one release highlighted (dot = one 5-min window)",
                             "shipped to 100% of users", "rolled back"],
                   loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=4, fontsize=6.5)
        fig.suptitle(f"How SARSOP's estimate changes after each 5-minute window "
                     f"(latency drift {d:g}, {'as measured on Wikimedia' if d == MEASURED else 'noisier than measured'})",
                     x=0.01, ha="left", fontsize=8.5)
        fig.subplots_adjust(bottom=0.27, top=0.83, wspace=0.08)
        save(fig, f"belief_traces_drift_{d:g}")


def policy_pictures() -> None:
    """SARSOP's policy maps and belief traces for both main scenarios (via the solution cache)."""
    sols = main_solutions()
    policy_maps(sols)
    belief_traces(sols)


FIGURES = {"sweep_margins": sweep_margins, "misspec_regret": misspec_regret, "cost_margins": cost_margins,
           "pareto": pareto, "real_false_alarms": real_false_alarms, "information_by_stage": information_by_stage,
           "policy_pictures": policy_pictures}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", choices=list(FIGURES), help="make only these figures")
    names = parser.parse_args().only or list(FIGURES)
    for name in names:
        print(name)
        FIGURES[name]()


if __name__ == "__main__":
    main()
