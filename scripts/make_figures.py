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

Under CANARY_CALIBRATION=iter5, the D57 figures are added (results/iter5 only): scorecard
(four practitioner measures), value_ceiling (share of the attainable gain), margins_forest
(all 72 margins), model_diagram, pareto_simple (one zoomed panel), and d57_policy_pictures
(one row of policy maps; belief traces with the tuned SPRT's decision times).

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
from run_iter2 import CAL_RESULTS, CALIBRATION, FROM_CHANGE, ITER5_FAMILY, MAIN_DRIFTS  # noqa: E402

if ITER5_FAMILY:  # iter5 or iter5r (D58): every figure from that calibration's results
    R3 = R4 = CAL_RESULTS
else:
    R3, R4 = ROOT / "results" / "iter3", ROOT / "results" / "iter4"
MEASURED, NOISY = MAINS = tuple(MAIN_DRIFTS)
OUT = ROOT / "figures" / "paper" / (CALIBRATION if ITER5_FAMILY else "")  # D54: kept apart until the headline is chosen
MIN100 = 294.0  # outage-minutes per 100 releases per score unit (D9)
BAD = 60.0  # outage-min per 100 releases -> bad requests per release at 6,000 requests/min (D89)
BAD_AXIS = "bad requests per release"
COST_AXIS = "bad requests per release"  # D91: the objective, not harm; "equivalents" dropped at the user's request (D100)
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
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    # D77 review round: a Times-like serif to match the IEEE text (STIX ships with matplotlib, so the
    # figures look the same on any machine)
    "font.family": "STIXGeneral", "mathtext.fontset": "stix", "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42,
})


# D77 item 6: the status of every main-text candidate figure that does not set its own tag.
STATUS = {"scorecard": "simulation; pre-registered", "margins_forest": "simulation; worlds pre-registered except one; 9-vs-9 pairing and first look post hoc", "pareto_simple": "simulation; planned (iteration 4)",
          "policy_map_row": "simulation; illustration", "belief_traces_vs_sprt": "simulation; illustration",
          "worked_example": "real data; post hoc (cases chosen by the D75 plan's rule)",
          "overview": "simulation; 16-symbol rule rows, first look and its bound post hoc", "heldout_shift": "real data; post hoc", "tradeoff": "simulation; post hoc (D81)", "tradeoff_2x": "simulation, 2x drift; post hoc (D81)",
          "policy_bands": "simulation; SARSOP on the 16-symbol set, fitted drift"}


def save(fig, name: str) -> None:
    # STIX has tall line metrics: wrapped tick labels drift apart and collide (3 Dec), so tighten them
    for ax in fig.axes:
        for t in ax.get_yticklabels() + ax.get_xticklabels():
            if "\n" in t.get_text():
                t.set_linespacing(0.95)
        for t in [ax.title, ax._left_title, ax._right_title, ax.xaxis.label, ax.yaxis.label, *ax.texts]:
            if "\n" in t.get_text():
                t.set_linespacing(1.0)
    if ITER5_FAMILY and name in STATUS:
        fig.text(0.995, 0.998, STATUS[name], ha="right", va="top", fontsize=5.8, color=MUTED)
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
    coin_drawn = False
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
        coin_drawn = coin_drawn or len(mx) > 0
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
                transform=ax.transAxes, ha="right", va="top", fontsize=6.5, color=MUTED, bbox=LABEL_BOX)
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
    labels = ["one rule setting (8 families, whole tuning grid)", "best rules: nothing faster with less harm",
              "SARSOP, re-solved with more or less weight on harm", "best tuned rule at the main prices",
              "documented tool defaults",
              "harm from silent bugs alone; below it, harm falls only\nthrough blind rollbacks",
              "SARSOP plus a blind coin-flip rollback at the start"]
    if not coin_drawn:  # no "roll back at once" point in this run: the line is not drawn
        handles, labels = handles[:-1], labels[:-1]
    fig.legend(handles, labels,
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
            ax.set_tlabel("healthy", fontsize=6.5, labelpad=1)
            ax.set_llabel("mild", fontsize=6.5, labelpad=1)
            ax.set_rlabel("critical", fontsize=6.5, labelpad=1)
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
    prior share of bad releases. It cannot fall below P(silent | looks healthy),
    because silent bugs produce healthy telemetry. One release per panel is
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


# ------------------------------------------------------------- D57 paper figures (iteration 5)
#
# Added for the paper-improvement plan (decision D57). They read results/iter5 only.

D57 = CAL_RESULTS


def _wilson(rate: float, n: int = 1500, z: float = 1.96) -> tuple[float, float]:
    k = round(rate * n)
    p = k / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return max(centre - half, 0.0), centre + half


def _is_tuned(name: str, prefix: str) -> bool:
    return name.startswith(prefix) and "default" not in name and "oracle" not in name


def scorecard_rows(drift: float, default_name: str | None = None) -> list[tuple[str, dict]]:
    """(label, measures) for the practitioner scorecard at one main drift.

    The tool default shown is ``default_name`` (the measured drift's best default, so both
    drifts show the same tool), or this drift's best default if None.
    """
    sweep = pd.read_csv(R3 / "sweep_table.csv")
    m = sweep[(sweep.varied == "main") & np.isclose(sweep.drift, drift)]
    cusum = pd.read_csv(D57 / "cusum_table.csv")
    c = cusum[np.isclose(cusum.main_drift, drift) & cusum.policy.str.startswith("B8")].iloc[0]
    dist = pd.read_csv(D57 / "distilled_eval.csv")
    t = dist[np.isclose(dist.main_drift, drift) & dist.policy.str.contains("additive")].iloc[0]
    defaults = m[m.policy.str.contains("default")]
    best_default = (defaults[defaults.policy == default_name].iloc[0] if default_name
                    else defaults.loc[defaults["return"].idxmax()])

    def pick(prefix: str):
        return m[m.policy.map(lambda s: _is_tuned(s, prefix))].iloc[0]

    rows = [("SARSOP (POMDP)", m[m.policy == "SARSOP"].iloc[0]),
            ("SARSOP as a points table", t),
            ("SPRT, tuned (pre-registered)", pick("B6 SPRT")),
            ("CUSUM, tuned", c),
            ("belief threshold\n(one threshold), tuned", pick("B7 belief")),
            (f"best tool default:\n{best_default.policy.split(' (')[0].replace(' default', '').replace('B1 flagger', 'Flagger counter')}",
             best_default)]
    out = []
    for label, r in rows:
        out.append((label, {
            "healthy": (r.false_rollback_rate, *_wilson(r.false_rollback_rate)),
            "mild": (r.escape_rate_regression, *_wilson(r.escape_rate_regression)),
            "minutes": (5 * r.healthy_mean_steps, np.nan, np.nan),
            "harm": (r.harm_minutes_per_100, r.harm_minutes_per_100 - 1.96 * r.get("harm_minutes_per_100_se", np.nan),
                     r.harm_minutes_per_100 + 1.96 * r.get("harm_minutes_per_100_se", np.nan))}))
    return out


def scorecard() -> None:
    """Four practitioner measures, one panel each; both main drifts; 95% intervals.

    Percentages carry Wilson intervals (1,500 releases per health); harm a normal interval;
    minutes are means over 1,500 healthy releases (their interval is narrower than the dot).
    """
    panels = [("healthy", "healthy releases\nwrongly rolled back (%)", 100),
              ("mild", "mild bugs shipped\nto everyone (%)", 100),
              ("minutes", "minutes a healthy\nrelease takes to ship", 1),
              ("harm", "harm to users (outage-\nminutes per 100 releases)", 1)]
    sweep = pd.read_csv(R3 / "sweep_table.csv")
    m = sweep[(sweep.varied == "main") & np.isclose(sweep.drift, MEASURED) & sweep.policy.str.contains("default")]
    best_default = m.loc[m["return"].idxmax()].policy
    data = {d: scorecard_rows(d, best_default) for d in MAINS}
    labels = [lab for lab, _ in data[MEASURED]]
    fig, axes = plt.subplots(1, 4, figsize=(7.0, 2.4), sharey=True)
    y = np.arange(len(labels))[::-1]
    for ax, (key, title, scale) in zip(axes, panels):
        for k, d in enumerate(MAINS):
            color, marker, _ = DRIFT_STYLE[d]
            off = 0.14 if k == 0 else -0.14
            vals = np.array([meas[key] for _, meas in data[d]], float) * scale
            err = np.clip(np.nan_to_num([vals[:, 0] - vals[:, 1], vals[:, 2] - vals[:, 0]]), 0, None)
            ax.errorbar(vals[:, 0], y + off, xerr=None if key == "minutes" else err,
                        fmt=marker, color=color, ms=3.5, lw=0.9, capsize=0, zorder=3)
        ax.axhspan(len(labels) - 1.5, len(labels) - 0.5, color=GRID, alpha=0.5, zorder=0, lw=0)
        ax.set_title(title, loc="left", fontsize=7.2)
        ax.grid(axis="y", visible=False)
        ax.set_xlim(0, ax.get_xlim()[1] * 1.08)
        if key == "mild":  # D77: the default's 85-93% would squeeze the tuned policies into a corner
            for k, d in enumerate(MAINS):
                v = 100 * data[d][-1][1]["mild"][0]
                if v > 40:
                    ax.annotate(f"{v:.0f}% \u2192", (40, y[-1] + (0.14 if k == 0 else -0.14)), fontsize=5.8,
                                ha="right", va="center", color=DRIFT_STYLE[d][0])
            ax.set_xlim(0, 40)
    axes[0].set_yticks(y, labels, fontsize=6.8)
    axes[0].set_ylim(-0.6, len(labels) - 0.4)
    handles = [plt.Line2D([], [], marker=DRIFT_STYLE[d][1], color=DRIFT_STYLE[d][0], ls="", ms=4) for d in MAINS]
    fig.legend(handles, [DRIFT_STYLE[d][2] for d in MAINS], loc="lower center", ncol=2, bbox_to_anchor=(0.55, -0.03))
    fig.subplots_adjust(left=0.22, right=0.99, top=0.82, bottom=0.2, wspace=0.12)
    save(fig, "scorecard")


def ladder_rows(drift: float, full: bool, ceiling: str = "visible_oracle",
                first_look: bool = False) -> tuple[list[dict], float]:
    """The ablation ladder at ``drift`` in absolute units (D77 item 7): gain over ignoring telemetry.

    Returns rows (label, gain and 95% half-width in outage-min per 100 releases, share of the
    attainable gain, colour, status) and the visible-bug oracle's gain. ``full`` adds the
    points table, the best tool default and every D77 per-stage rule. ``first_look`` (D104, fitted drift
    only): SARSOP and the belief rules watch one 1% window first (``first_look_main.csv``), as the other
    rules do by themselves (SARSOP as solved is a sentence in the text, D106).
    """
    vc = pd.read_csv(D57 / "value_ceiling.csv")
    v = vc[np.isclose(vc.main_drift, drift)]
    ref = v[v.kind == "reference"].set_index("row")["return"]
    if ceiling == "first_look_upper_bound":  # D107: the bound for policies that watch 1% first (16-symbol set)
        fb = pd.read_csv(D57 / "first_look_bound.csv")
        ref["first_look_upper_bound"] = fb[np.isclose(fb.main_drift, drift)
                                           & (fb.symbols == "16-symbol set")].iloc[0].first_look_upper
    blind, span = ref["blind"], ref[ceiling] - ref["blind"]  # D101: the overview passes "sarsop_upper_bound"
    pol = v[v.kind == "policy"]
    rows = []

    def add(label, ret, se, color, status):
        rows.append({"label": label, "gain": (ret - blind) * MIN100, "half": 1.96 * se * MIN100,
                     "share": (ret - blind) / span, "color": color, "status": status})

    def of(match):
        r = pol[pol.row.map(match)].iloc[0]
        return r["return"], r["return_se"]

    fl = pd.read_csv(D57 / "first_look_main.csv") if first_look else None
    if fl is not None:
        fl = fl[np.isclose(fl.main_drift, drift)]
        assert len(fl), f"first_look_main.csv has no rows at drift {drift}"

    def look(prefix):
        r = fl[fl.policy.str.startswith(prefix)].iloc[0]
        return r["return"], r["return_se"]

    st_path = D57 / "stage_thresholds.csv"
    st = pd.read_csv(st_path) if st_path.exists() else pd.DataFrame(columns=["main_drift", "variant"])
    st = st[np.isclose(st.main_drift.astype(float), drift)].set_index("variant") if len(st) else st
    if fl is not None:
        add("Belief threshold, 9-symbol set:\none threshold, no hold", *look("Belief threshold, first look"),
            RULE_GREY, "post hoc (D104)")
    else:
        add("Belief threshold, 9-symbol set:\none threshold, no hold", *of(lambda s: _is_tuned(s, "B7 belief")),
            RULE_GREY, "planned (D57)")
    if full and "per-stage threshold" in st.index:
        r = st.loc["per-stage threshold"]
        add("Belief threshold per stage,\nno hold (post hoc)", r["return"], r.return_se, RULE_GREY, "post hoc (D77)")
    add("CUSUM, 9-symbol set", *of(lambda s: s.startswith("B8")), RULE_GREY, "planned (D57)")
    add("SPRT, 9-symbol set (pre-registered)", *of(lambda s: _is_tuned(s, "B6 SPRT")), RULE_GREY, "pre-registered")
    if fl is not None:
        add("Belief rule per stage, two\nthresholds and hold (post hoc)", *look("Per-stage belief rule, first look"),
            "#5f5e5a", "post hoc (D104)")
    elif "per-stage band" in st.index:
        r = st.loc["per-stage band"]
        add("Belief rule per stage, two\nthresholds and hold (post hoc)", r["return"], r.return_se, "#5f5e5a",
            "post hoc (D77)")
    add("SARSOP, 9-symbol set", *(look("SARSOP, 9-symbol set, first look") if fl is not None
                                  else of(lambda s: s == "SARSOP [fixed 9 symbols]")), "#8fb6e8", "pre-registered")
    if full and "per-stage band, SARSOP's symbols" in st.index:
        r = st.loc["per-stage band, SARSOP's symbols"]
        add("Belief rule per stage with hold,\non the 16-symbol set (post hoc)", r["return"], r.return_se, "#5f5e5a",
            "post hoc (D77)")
    # D88: the rules on SARSOP's 16 symbols, so each SARSOP bar has rules with the same input above it
    sym_path = D57 / "rules_tuned_symbols.csv"
    sym = pd.read_csv(sym_path) if sym_path.exists() else pd.DataFrame(columns=["main_drift", "return_se"])
    if "return_se" in sym:
        sym = sym[np.isclose(sym.main_drift, drift) & sym.symbols.str.startswith("16")].set_index("family")
        for fam in ("CUSUM", "SPRT"):
            if fam in sym.index:
                add(f"{fam}, 16-symbol set", sym.loc[fam, "return"], sym.loc[fam, "return_se"], RULE_GREY,
                    "post hoc (D88)")
    add("SARSOP, 16-symbol set", *(look("SARSOP, 16-symbol set, first look") if fl is not None
                                   else of(lambda s: s == "SARSOP")), BLUE, "pre-registered")
    if full:
        dist = pd.read_csv(D57 / "distilled_eval.csv")
        r = dist[np.isclose(dist.main_drift, drift) & dist.policy.str.contains("additive")].iloc[0]
        add("SARSOP as a points table", r["return"], r["return_se"], "#8fb6e8", "planned (D57)")
    return rows, span * MIN100


def value_ceiling() -> None:
    """The full ablation ladder in absolute units, both drifts (D57; D77 item 7 merges overview (a) into it).

    Bars: gain over ignoring telemetry in outage-equivalent minutes per 100 releases, with
    the share of the attainable gain as a label; the dashed line is the visible-bug oracle.
    """
    fig, axes = plt.subplots(1, 2, figsize=(7.16, 3.9), sharey=True)
    for ax, d in zip(axes, MAINS):
        rows, oracle = ladder_rows(d, full=True)
        oracle *= BAD  # bad requests per release, as every body figure (D89)
        for i, r in enumerate(rows):
            ax.barh(i, BAD * r["gain"], color=r["color"], height=0.62, zorder=3)
            ax.errorbar(BAD * r["gain"], i, xerr=BAD * r["half"], fmt="none", ecolor=INK, lw=0.7, zorder=4)
            ax.text(oracle * 1.02, i, f"{BAD * r['gain']:.0f} ({100 * r['share']:.0f}%)", va="center", fontsize=7,
                    color=INK)
        ax.axvline(oracle, color=MUTED, lw=0.8, ls="--")
        ax.text(oracle, len(rows) - 0.35, f"visible-bug oracle {oracle:.0f}", ha="right", va="bottom", fontsize=6,
                color=MUTED)
        ax.set_xlim(0, oracle * 1.35)
        ax.set_title(f"{DRIFT_STYLE[d][2]}", loc="left", fontsize=7)
        ax.set_xlabel(f"Total cost saved over ignoring telemetry\n({COST_AXIS})")
        ax.grid(axis="y", visible=False)
        axes[0].set_yticks(range(len(rows)), [r["label"] for r in rows], fontsize=6.2)
    axes[0].set_ylim(-0.6, len(rows) + 0.3)
    fig.text(0.01, 0.005, "QMDP and FIB (upper-bound planners) never ship a healthy release: they assume the health "
             "is revealed after one step, so waiting looks free. 95% intervals.", fontsize=5.8, color=MUTED)
    status_tag(fig, "simulation; ladder planned (D57), per-stage rules post hoc (D77)")
    fig.tight_layout(rect=(0, 0.03, 1, 0.97), w_pad=1.0)
    save(fig, "value_ceiling")


FOREST_FAMILY = {"sweep": "one setting changed\n(12 settings x 2 drifts)",
                 "wrong-model world": "wrong model\n(14 worlds x 2 drifts)",
                 "price": "different prices\n(9 settings x 2 drifts)", "CUSUM (D57)": "against CUSUM\n(2 drifts)"}
FOREST_NOTE = {"post-hoc: canary 5.3% slower for every release": "canary steadily 5.3% slower (post hoc)",
               "healthy errors 0.15% (monitoring assumes 0.1%)": "healthy errors 0.15%,\nmodel assumes 0.1%",
               "error_cv = 0.0": "no error-rate wobble",
               "latency drift 0.3626": "latency drift 10 times the fitted value"}


def status_tag(fig, text: str) -> None:
    """The result's status in the figure's top-right corner (D77: every figure carries one)."""
    fig.text(0.995, 0.998, text, ha="right", va="top", fontsize=5.8, color=MUTED)


def margins_forest() -> None:
    """Every SARSOP-minus-best-rule margin like for like, every policy watching one 1% window first
    (results/<cal>/stats_margins_first_look.csv, D88, D104), bad requests per release.

    D77 review rounds: one row per kind of change, one dot per comparison, colour only for the
    verdict. Like for like with a first look (D88, D104) there are 13 ties and 3 losses, so only the losses carry a
    letter and an in-figure key; ties are hollow dots with their interval (round 3 found inline
    notes cluttered). The unit is bad requests per release, like Table per1000 (D89).
    """
    m = pd.read_csv(D57 / "stats_margins_first_look.csv")  # D104: 9 symbols each, every policy watches 1% first
    fams = [("sweep", "one setting\nchanged (12)"), ("wrong-model world", "wrong model\n(14 worlds)"),
            ("price", "different\nprices (9)"), ("CUSUM (D57)", "against\nCUSUM (1)")]
    color = {"win": BLUE, "tie": "white", "loss": INK}
    fig, ax = plt.subplots(figsize=(3.4, 3.5))
    rng = np.random.default_rng(0)
    keys = []
    for i, (fam, _) in enumerate(fams):
        g = m[m.family == fam]
        y = i + rng.uniform(-0.22, 0.22, len(g))
        for (r, yy) in zip(g.itertuples(), y):
            v = r.verdict_95
            x, half = BAD * r.margin_min_per_100, BAD * 1.96 * r.se_min_per_100
            if v != "win":
                ax.plot([x - half, x + half], [yy, yy], color=INK, lw=0.8, zorder=2)
            if v == "loss":
                letter = "ABCDEFGH"[len(keys)]
                note = FOREST_NOTE.get(r.case, r.case).replace(chr(10), ' ')
                if (m.case == r.case).sum() > 1:  # the same world at both drifts (D104: latency drift 0.3626)
                    note += "; model at the fitted drift" if r.main_drift < 0.05 else "; model at the doubled drift"
                keys.append(f"{letter}  {v}: {note}")
                ax.annotate(letter, (x, yy), xytext=(0, 5), textcoords="offset points", ha="center", va="bottom",
                            fontsize=7.5, weight="bold", color=INK)
            ax.scatter(x, yy, s=14, facecolors=color[v], edgecolors=INK if v != "win" else BLUE, linewidths=0.7,
                       zorder=3 if v == "win" else 4)
    zero_line(ax)
    ax.set_yticks(range(len(fams)), [lab for _, lab in fams], fontsize=7.5)
    ax.set_ylim(len(fams) - 0.5, -0.8)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Total cost SARSOP saves over the best rule\n(bad requests per release, incl. waiting and rollbacks)")  # D100
    lo_x, hi_x = ax.get_xlim()
    ax.text(lo_x, -0.75, "\u2190 SARSOP worse", ha="left", va="center", fontsize=7, color=MUTED)
    ax.text(hi_x, -0.75, "SARSOP better \u2192", ha="right", va="center", fontsize=7, color=MUTED)
    fig.text(0.02, 0.01, "\n".join(keys + ["hollow = tie (95% interval crosses 0)", "one dot = one comparison"]),
             ha="left", va="bottom", fontsize=7,
             color=INK, linespacing=1.3)
    wins, ties, losses = (int((m.verdict_95 == v).sum()) for v in ("win", "tie", "loss"))
    ax.set_title(f"SARSOP wins {wins} of {len(m)} comparisons: {ties} ties, {losses} loss{'es' if losses != 1 else ''}", loc="left",
                 fontsize=8, pad=12)
    fig.subplots_adjust(left=0.2, right=0.97, top=0.87, bottom=0.36)
    save(fig, "margins_forest")


def _box(ax, x, y, w, h, text, fc="white", ec=None, fs=6.5, color=None, weight="normal"):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.02", fc=fc,
                                ec=ec or MUTED, lw=0.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color or INK, weight=weight)


def _arrow(ax, a, b, color=None, text=None, fs=6.5, rad=0.0, ls="-"):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=color or MUTED, lw=0.8,
                                                    shrinkA=1, shrinkB=1, ls=ls,
                                                    connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.025, text, ha="center", va="bottom", fontsize=fs,
                color=color or MUTED)


def model_diagram() -> None:
    """The rollout POMDP at a glance: stages and actions (top), the monitoring loop (bottom),
    and where each family of baselines reads the evidence."""
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    ax.set_xlim(-0.01, 1)
    ax.set_ylim(-0.1, 1)
    ax.axis("off")
    ax.text(0.0, 1.075, "State: stage (observed) × release health (hidden, fixed for the rollout):\nhealthy, mild bug, "
            "critical bug, or silent bug (a bug with healthy-looking telemetry)", fontsize=7.8, color=INK, ha="left",
            va="top")
    # Top row: stages, with hold loops, progress arrows and a rollback rail under them
    stages = ["1%", "5%", "10%", "25%", "50%"]
    w, h, top = 0.075, 0.12, 0.66
    xs = np.linspace(0.02, 0.6, len(stages))
    for i, (x, s) in enumerate(zip(xs, stages)):
        _box(ax, x, top, w, h, f"{s}\nof users", fc="#eef4fc", ec=BLUE, fs=6.3)
        ax.annotate("", xy=(x + 0.058, top + h), xytext=(x + 0.027, top + h),
                    arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=0.7, connectionstyle="arc3,rad=-1.3",
                                    shrinkA=0, shrinkB=0))
        if i:
            _arrow(ax, (xs[i - 1] + w, top + h / 2), (x, top + h / 2), color=BLUE)
        ax.plot([x + w / 2, x + w / 2], [top, top - 0.06], color=ORANGE, lw=0.8)
    rail = top - 0.06
    ax.plot([xs[0] + w / 2, 0.75], [rail, rail], color=ORANGE, lw=0.8)
    _box(ax, 0.75, top + 0.02, 0.13, 0.08, "100%: shipped", fc="#e8f7f1", ec=AQUA, fs=6.3)
    _box(ax, 0.75, rail - 0.04, 0.13, 0.08, "rolled back", fc="#fdeee7", ec=ORANGE, fs=6.3)
    _arrow(ax, (xs[-1] + w, top + h / 2), (0.75, top + 0.06), color=BLUE)
    ax.text(0.89, top + 0.06, "+ value of shipping", fontsize=7.5, color=MUTED, va="center")
    ax.text(0.89, rail, "− cost if it was healthy", fontsize=7.5, color=MUTED, va="center")
    ax.text(0.0, 0.965, "Every 5 minutes: progress (blue arrow), hold one more window (grey loop) or "
            "roll back from any stage (orange).\nEvery policy watches one window at 1% first. "
            "Harm to users grows with the share exposed to a bug; waiting costs time.", fontsize=7.5, color=MUTED, ha="left", va="top")
    # Middle row: the evidence, one 5-minute window summarised step by step (data only, no decisions).
    # Bottom row: the policies, each a separate alternative that reads one step and picks the action on its
    # own (7 Dec: arrows from one "decides here" to the next read as one policy feeding the next).
    yb, hb, wb = 0.25, 0.14, 0.2
    boxes = [(0.02, "5-minute window:\nerrors and latency of\nthe canary vs baseline"),
             (0.3, "symbols: each channel\nnormal / elevated / severe\n(+ slight: 16-symbol set)"),
             (0.58, "belief: P(healthy, mild,\ncritical, silent) from\nan exact Bayes filter")]
    for x, text in boxes:
        _box(ax, x, yb, wb, hb, text, fs=6.2)
    for (x1, _), (x2, _) in zip(boxes, boxes[1:]):
        _arrow(ax, (x1 + wb, yb + hb / 2), (x2, yb + hb / 2))
    ax.text(0.81, yb + hb / 2, "the evidence,\nsummarised\nstep by step", fontsize=7.5, color=MUTED, ha="left",
            va="center")
    # The action applies at whatever stage the release is in: a brace under the whole stage row stands for
    # "the current stage" (7 Dec: an arrow ending after the 50% box read as "decides only after 50%").
    x0, x1, yr = xs[0] + 0.005, xs[-1] + w - 0.005, rail - 0.035
    xc = (x0 + x1) / 2
    ax.plot([x0, x0, x1, x1], [yr + 0.015, yr, yr, yr + 0.015], color=INK, lw=0.8)
    ax.plot([xc, xc], [yr, yr - 0.02], color=INK, lw=0.8)
    ax.text(xc - 0.01, yr - 0.022, "current stage (any of 1%–50%)", fontsize=7.0, color=INK, ha="right",
            va="center")
    _arrow(ax, (0.1, yr), (0.1, yb + hb), color=MUTED, rad=0.0, ls="--")
    ax.text(0.115, (yr + yb + hb) / 2, "sets the requests\nper window", fontsize=7.5, color=MUTED, ha="left",
            va="center")
    ax.annotate("the policy in use picks the action\nat the current stage", xy=(xc, yr - 0.02),
                xytext=(0.62, (yr + yb + hb) / 2 - 0.005), fontsize=7.5, color=INK, ha="left", va="center",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.8, shrinkA=2, shrinkB=1))
    # The policies: separate boxes, each fed by a dotted "reads" line from the step it uses
    yp, hp, wp = -0.09, 0.16, 0.225
    policies = [(0.008, 0, "static gates\n(Flagger, Argo, CodeDeploy,\nSLO burn rate)"),
                (0.255, 1, "Flagger's failure counter,\nKayenta-style score"),
                (0.51, 2, "SPRT, CUSUM,\nbelief threshold"),
                (0.765, 2, "SARSOP policy:\nbest action for this\nbelief and stage")]
    for x, src, text in policies:
        bold = text.startswith("SARSOP")
        _box(ax, x, yp, wp, hp, text + "\n→ progress, hold or roll back", fc="#eef4fc" if bold else "#f6f6f6",
             ec=BLUE if bold else MUTED, fs=6.2)
        bx = boxes[src][0] + wb / 2 + (0.03 if (src == 2 and bold) else (-0.03 if src == 2 else 0))
        ax.plot([bx, bx, x + wp / 2, x + wp / 2], [yb, yb - 0.04, yb - 0.04, yp + hp], color=MUTED, lw=0.7,
                ls=":")
    ax.text(0.5, yb - 0.09, "each policy reads one step and decides alone; one policy runs per rollout",
            fontsize=7.0, color=MUTED, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=0.5))
    save(fig, "model_diagram")


def pareto_simple() -> None:
    """Speed vs harm at the measured drift only, zoomed on where the good policies are, labelled directly."""
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from run_iter2 import MAIN, realistic_params

    p = pd.read_csv(R4 / "pareto_points.csv")
    d = MEASURED
    q = p[np.isclose(p.main_drift, d)]
    rules, sarsop, dflt = q[q.kind == "rule"], q[q.kind == "sarsop"], q[q.kind == "default"]
    fin = rules[np.isfinite(rules.minutes_to_ship_healthy)]
    xmax = 60
    shown = fin[fin.minutes_to_ship_healthy <= xmax]
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    ax.scatter(shown.minutes_to_ship_healthy, shown.harm_minutes_per_100, s=5, color=CONTEXT, edgecolors="none",
               zorder=2)
    f = frontier(fin.minutes_to_ship_healthy.to_numpy(), fin.harm_minutes_per_100.to_numpy())
    ax.step(fin.minutes_to_ship_healthy.to_numpy()[f], fin.harm_minutes_per_100.to_numpy()[f], where="post",
            color=MUTED, lw=1.1, zorder=3)
    params = realistic_params(**dict(MAIN, drift=d))
    floor = 100 * params.prior[3] * params.silent_cost_ratio * params.critical_outage_minutes
    ax.axhline(floor, color=MUTED, lw=0.7, ls="--", zorder=1)
    s = sarsop[np.isfinite(sarsop.minutes_to_ship_healthy)]
    sf = frontier(s.minutes_to_ship_healthy.to_numpy(), s.harm_minutes_per_100.to_numpy())
    ax.plot(s.minutes_to_ship_healthy.to_numpy()[sf], s.harm_minutes_per_100.to_numpy()[sf], "-o", color=BLUE,
            ms=3, lw=1.6, zorder=5)
    top = 9.0
    in_view = dflt[(dflt.minutes_to_ship_healthy <= xmax) & (dflt.harm_minutes_per_100 <= top)]
    above = dflt[dflt.harm_minutes_per_100 > top]
    ax.scatter(in_view.minutes_to_ship_healthy, in_view.harm_minutes_per_100, marker="^", s=22, color=ORANGE,
               edgecolors="white", linewidths=0.5, zorder=6)
    if len(above):
        ax.text(0.98, 0.98, f"{len(above)} other tool defaults: {above.harm_minutes_per_100.min():.0f}–"
                f"{above.harm_minutes_per_100.max():.0f} outage-min,\nabove the plot (they ship almost every mild bug)",
                transform=ax.transAxes, ha="right", va="top", fontsize=6.5, color=ORANGE, bbox=LABEL_BOX)
    ax.set_xlim(20, xmax)
    ax.set_ylim(floor - 1.2, top)
    xs = s.minutes_to_ship_healthy.to_numpy()[sf]
    ys = s.harm_minutes_per_100.to_numpy()[sf]
    ax.annotate("SARSOP", (xs[-1], ys[-1]), xytext=(6, -12), textcoords="offset points", color=BLUE, fontsize=6.5,
                weight="bold", bbox=LABEL_BOX)
    fx, fy = fin.minutes_to_ship_healthy.to_numpy()[f], fin.harm_minutes_per_100.to_numpy()[f]
    k = np.argmin(np.abs(fx - 33))
    ax.annotate(f"best of {len(rules)} rule settings\n(nothing faster with less harm)", (fx[k], fy[k]), xytext=(8, 14),
                textcoords="offset points", fontsize=6.5, color=MUTED, bbox=LABEL_BOX,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
    for _, r in in_view.iterrows():
        ax.annotate(f"{r.family.replace('B6 ', '')} default: rolls back\n{100 * r.false_rollback_rate:.0f}% of healthy "
                    f"releases", (r.minutes_to_ship_healthy, r.harm_minutes_per_100),
                    xytext=(9, -18), textcoords="offset points", fontsize=6.5, color=ORANGE, bbox=LABEL_BOX,
                    arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.5))
    mx, my = coin_flip_mix(sarsop)
    keep = mx <= xmax
    ax.plot(mx[keep], my[keep], color=BLUE, lw=1.0, ls=":", zorder=4)
    if keep.any():
        j = np.flatnonzero(keep)[-1]
        ax.annotate("SARSOP + a blind coin-flip\nrollback at the start", (mx[j], my[j]), xytext=(-4, -16),
                    textcoords="offset points", ha="right", fontsize=6.5, color=BLUE, bbox=LABEL_BOX)
    ax.text(xmax - 0.5, floor + 0.08, "silent bugs alone (no monitor sees them)", ha="right", va="bottom",
            fontsize=6.5, color=MUTED, bbox=LABEL_BOX)
    ax.annotate("better:\nfaster, less harm", xy=(20.6, 6.2), xytext=(22.2, 7.7), fontsize=6.5, color=INK,
                ha="left", arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.8))
    hidden = len(rules) - len(shown)
    ax.set_title(f"latency drift {d:g}: {len(rules)} rule settings, {hidden} off the plot", loc="left", fontsize=7.2)
    ax.set_xlabel("minutes until a healthy release ships\n(a wrong rollback counts as a retry)")
    ax.set_ylabel("harm (outage-minutes\nper 100 releases)")
    save(fig, "pareto_simple")


def policy_map_row(sols: dict) -> None:
    """One row of SARSOP's policy maps (measured drift), for the paper body."""
    import mpltern  # noqa: F401

    from canary import experiment as ex
    from canary.models import canary as cm

    grid = ex.simplex_grid(40)
    sol = sols[MEASURED]
    params, alphas = sol.sarsop_params, sol.sarsop.policy
    stages = params.stages
    fig = plt.figure(figsize=(7.0, 1.9))
    for c, share in enumerate(stages):
        ax = fig.add_subplot(1, len(stages), c + 1, projection="ternary")
        actions = np.array([alphas.action(ex.reachable_belief(params, c, v)) for v in grid])
        for a, name in enumerate(cm.ACTIONS):
            mk = actions == a
            color, marker = ACTION_STYLE[name]
            ax.scatter(grid[mk, 0], grid[mk, 1], grid[mk, 2], s=2.2, marker=marker, color=color,
                       edgecolors="none", rasterized=True)
        ax.grid(False)
        for axis in (ax.taxis, ax.laxis, ax.raxis):
            axis.set_ticks([])
        ax.set_tlabel("healthy", fontsize=6.5, labelpad=1)
        ax.set_llabel("mild", fontsize=6.5, labelpad=1)
        ax.set_rlabel("critical", fontsize=6.5, labelpad=1)
        ax.set_title(f"stage {share:.0%}", pad=12)
    handles = [plt.Line2D([], [], marker=mk, ls="", color=col, ms=5) for col, mk in ACTION_STYLE.values()]
    fig.legend(handles, list(ACTION_STYLE), loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.08))
    fig.text(0.01, 0.99, f"latency drift {MEASURED:g} (measured). Corners: certain the release is healthy, has a mild "
             "bug, or a critical bug;\nsilent bugs look healthy, so they are kept at their prior share of the "
             "healthy-looking mass.", fontsize=6.5, color=MUTED, ha="left", va="top")
    fig.subplots_adjust(left=0.03, right=0.99, top=0.8, bottom=0.12, wspace=0.45)
    save(fig, "policy_map_row")


def belief_traces_vs_sprt(sols: dict, n: int = 20) -> None:
    """SARSOP's estimate per window (measured drift) with the tuned SPRT's decision on the same releases.

    Same simulated releases for both (common random numbers): each orange tick on the
    bottom strip marks when SPRT decided the same release (shipped it, left; rolled it
    back, right), so the gap to SARSOP's end points is the speed difference.
    """
    from canary import experiment as ex
    from canary import simulate as sim

    sol = sols[MEASURED]
    params, model = sol.sarsop_params, sol.sarsop_model
    sprt = sol.tuned["B6 SPRT"]
    prior_bad = 1 - params.prior[0]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), sharey=True)
    for ax, (health, title) in zip(axes, ((0, "healthy releases"), (1, "releases with a mild bug"))):
        s_end, p_end = [], []
        for i in range(n):
            pol = ex.RecordingAlphaPolicy(sol.sarsop.policy, name="SARSOP")
            ep = sim.run_episode(model, params, pol, health=health, seed=ex.SEED_EVAL, episode=i)
            y = [prior_bad] + pol.trace
            minutes = np.arange(len(y)) * params.step_minutes
            ax.plot(minutes, y, color=BLUE, lw=0.8, alpha=0.4, zorder=2)
            s_end.append(minutes[-1])
            ep2 = sim.run_episode(sol.model, sol.params, sprt, health=health, seed=ex.SEED_EVAL, episode=i)
            p_end.append(ep2.steps * params.step_minutes)
        ax.scatter(s_end, np.full(n, -0.04), marker="|", s=40, color=BLUE, zorder=4)
        ax.scatter(p_end, np.full(n, -0.1), marker="|", s=40, color=ORANGE, zorder=4)
        ax.set_title(f"{n} {title} (drift {MEASURED:g})\nmedian decision after {np.median(s_end):.0f} min "
                     f"(SARSOP), {np.median(p_end):.0f} min (tuned SPRT)", loc="left", fontsize=6.8)
        ax.set_xlabel("minutes since the rollout started")
    axes[0].set_ylabel("SARSOP's estimate:\nP(release is bad)")
    axes[0].set_ylim(-0.14, 1.03)
    axes[0].set_yticks(np.linspace(0, 1, 6))
    handles = [plt.Line2D([], [], color=BLUE, lw=0.8, alpha=0.6),
               plt.Line2D([], [], marker="|", color=BLUE, ls="", ms=7),
               plt.Line2D([], [], marker="|", color=ORANGE, ls="", ms=7)]
    fig.legend(handles, ["SARSOP's estimate for one release", "SARSOP decides (ships or rolls back)",
                         "tuned SPRT decides the same release"], loc="lower center", ncol=3,
               bbox_to_anchor=(0.5, -0.02), fontsize=6.5)
    fig.subplots_adjust(bottom=0.3, top=0.88, wspace=0.08)
    save(fig, "belief_traces_vs_sprt")


def d57_policy_pictures() -> None:
    sols = main_solutions()
    policy_map_row(sols)
    belief_traces_vs_sprt(sols)


REALDATA_ROWS = {"pooled (cases)": "Mozilla, Rust and Firefox\nalerts, pooled (post hoc)"}  # D77: per-test rows in the appendix table


def realdata_forest() -> None:
    """D74 part B and D75: SARSOP minus the tuned SPRT on the real labelled tests (fitted drift).

    D77 relabelling: both panels read "SARSOP better" to the right (the noise panel shows
    noise flags avoided), T7 (13+13 cases, interval ending at 0) and the equal-weights pooled
    row are dropped from the figure (kept in the tables), the held-out row has a legend
    entry, and each row says its status.
    """
    dec = pd.read_csv(CAL_RESULTS / "pooled_real_decisions.csv")
    rates = pd.read_csv(CAL_RESULTS / "pooled_real_rates.csv")
    dec = dec[np.isclose(dec.main_drift, MEASURED) & dec.rule.str.startswith("B6 SPRT")]
    rates = rates[np.isclose(rates.main_drift, MEASURED) & (rates.policy == "SARSOP")]
    ibm = {"static": pd.read_csv(CAL_RESULTS / "fair_tests_decisions.csv").query(
               "group == 'V0 drift 0.0344' and segments == 'preregistered' and sarsop == 'SARSOP'"),
           "onset q 0.002": pd.read_csv(CAL_RESULTS / "onset_ibm_decisions.csv").query(
               "group == 'headline drift 0.0344, q 0.002' and segments == 'preregistered'")}
    ibm = {k: v[v.rule.str.startswith("B6 SPRT")].iloc[0] for k, v in ibm.items()}
    held = {}
    for variant, f in (("static", "static"), ("onset q 0.002", "onset")):
        h = pd.read_csv(CAL_RESULTS / f"heldout_t6h_{f}_decisions.csv")
        held[variant] = h[np.isclose(h.main_drift, MEASURED) & h.rule.str.startswith("B6 SPRT (")].iloc[0]
    style = {"static": (BLUE, "o", "SARSOP, static model (health fixed for the rollout)"),
             "onset q 0.002": (ORANGE, "s", "SARSOP, onset model (a release may turn bad mid-rollout)")}
    tests = list(REALDATA_ROWS)
    ylabels = []
    for t in tests:
        n = rates[(rates.test == t) & (rates.variant == "static")].iloc[0]
        ylabels.append(f"{REALDATA_ROWS[t]}\n{int(n.n_bad)} real, {int(n.n_noise)} noise alerts")
    rows = {t: i for i, t in enumerate(tests)}
    n = pd.read_csv(CAL_RESULTS / "heldout_t6h_runs.csv")
    n = n[np.isclose(n.main_drift, MEASURED) & (n.policy == "SARSOP")].label.value_counts()
    rows["T6h"] = len(ylabels)
    ylabels.append(f"Mozilla 2023-24, held out\n(pre-registered)\n{n.get('bad', 0)} real, {n.get('noise', 0)} noise alerts")
    rows["IBM"] = len(ylabels)
    ylabels.append("IBM incidents\n(pre-registered)\n25 incidents x 7 centres")
    names = {"static": "static", "onset q 0.002": "onset"}
    other = [f"{lab} {names[v]}: {r.verdict}" for lab, rs in (("IBM", ibm), ("held-out", held)) for v, r in rs.items()
             if r.verdict != "no clear difference"]
    other += [f"{t} {names[r.variant]}: {r.verdict}" for r in dec[dec.test.isin(tests)].itertuples()
              if r.verdict != "no clear difference" for t in [r.test]]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.3), sharey=True)
    panels = (("detected", 1, "Extra real regressions flagged"), ("wrong_flag", -1, "Noise flags avoided"))
    for ax, (col, sign, xlabel) in zip(axes, panels):
        for variant, (color, marker, _) in style.items():
            off = -0.15 if variant == "static" else 0.15
            series = [(rows[t], dec[(dec.test == t) & (dec.variant == variant)].iloc[0], 11, None) for t in tests]
            series.append((rows["T6h"], held[variant], 16, INK))
            if col == "detected":
                series.append((rows["IBM"], ibm[variant], 11, None))
            for yy, r, size, edge in series:
                pt, lo, hi = (sign * 100 * r[f"{col}_diff{s}"] for s in ("", "_lo", "_hi"))
                ax.plot([lo, hi], [yy + off] * 2, color=color, lw=0.9, zorder=2)
                ax.scatter(pt, yy + off, s=size, marker=marker, color=color, zorder=3,
                           edgecolors=edge or color, linewidths=0.6 if edge else 0)
        if col == "wrong_flag":
            f0, f1 = (ibm[v] for v in style)
            ax.text(ax.get_xlim()[0] + 0.5, rows["IBM"], "no noise alerts here; SARSOP raises\n"
                    f"{-f0.fa_diff:.2f} (static) and {-f1.fa_diff:.2f} (onset) fewer false\nalarms per 100 calm windows",
                    ha="left", va="center", fontsize=6.2, color=MUTED)
        for y in (0.5, 1.5):
            ax.axhline(y, color=GRID, lw=0.8)
        zero_line(ax)
        ax.grid(axis="y", visible=False)
        ax.set_xlabel(f"{xlabel}, SARSOP vs tuned SPRT\n(percentage points, 95% interval)", fontsize=7.5)
        lo_x, hi_x = ax.get_xlim()
        ax.text(lo_x, -0.75, "\u2190 SARSOP worse", ha="left", va="bottom", fontsize=6.2, color=MUTED)
        ax.text(hi_x, -0.75, "SARSOP better \u2192", ha="right", va="bottom", fontsize=6.2, color=MUTED)
    axes[0].set_yticks(range(len(ylabels)), ylabels, fontsize=7)
    axes[0].set_ylim(len(ylabels) - 0.5, -0.9)
    verdict = ("Strict-rule verdict: no clear difference in every row" + (f" except {'; '.join(other)}" if other else "")
               + "\n(better = one measure's interval past 0 and the other measure no worse)")
    fig.suptitle(verdict, x=0.01, ha="left", fontsize=6.8, y=1.03)
    handles = [plt.Line2D([], [], marker=m, color=c, ls="-", lw=0.9, ms=3.5) for c, m, _ in style.values()]
    handles.append(plt.Line2D([], [], marker="o", markerfacecolor="white", markeredgecolor=INK, ls="", ms=4))
    fig.legend(handles, [lab for *_, lab in style.values()] + ["black outline: held-out test"], loc="upper center",
               ncol=3, fontsize=6.2, bbox_to_anchor=(0.55, 0.0))
    status_tag(fig, "real data; status per row")
    fig.subplots_adjust(bottom=0.24, top=0.9, wspace=0.08)
    save(fig, "realdata_forest")


def worked_example() -> None:
    """D75 #4: one T6 regression and one T6 noise case, chosen by the plan's rule (post hoc)."""
    import json
    tr = pd.read_csv(CAL_RESULTS / "worked_example_traces.csv")
    meta = json.loads((CAL_RESULTS / "worked_example_cases.json").read_text())
    fig, axes = plt.subplots(3, 2, figsize=(3.5, 3.6), sharex="col", gridspec_kw={"height_ratios": [1, 1.1, 1.1]})
    titles = {"bad": "Real regression (backed out or fixed)", "noise": "Noise alert (triaged invalid)"}
    style = {"static P(bad)": (BLUE, "-", "SARSOP, static health"), "onset P(bad)": (ORANGE, "-", "SARSOP, onset model"),
             "SPRT sum": (AQUA, "-", "tuned SPRT sum"), "CUSUM statistic": (MUTED, "--", "tuned CUSUM")}
    for j, label in enumerate(("bad", "noise")):
        m, g = meta[label], tr[tr.label == label]
        z = g[g.series == "z"]
        ax = axes[0, j]
        ax.bar(z.window, z.value, width=0.8, color=CONTEXT, zorder=2)
        ax.set_title(f"{titles[label]}\nMozilla alert {m['case'].split('-')[1]}", fontsize=6.5, loc="left")
        for row, names in ((1, ("static P(bad)", "onset P(bad)")), (2, ("SPRT sum", "CUSUM statistic"))):
            ax = axes[row, j]
            for name in names:
                color, ls, _ = style[name]
                d = g[g.series == name]
                ax.plot(d.window, d.value, color=color, ls=ls, lw=1.0, zorder=3)
                a = m["alarm_window"][name]
                if a is not None:
                    y = d[d.window <= a].value.iloc[-1] if (d.window <= a).any() else d.value.iloc[0]
                    ax.scatter([a], [y], marker="x", s=18, color=color, zorder=4)
            if row == 2:
                ax.axhline(m["sprt_upper"], color=AQUA, lw=0.6, ls=":")
                ax.axhline(m["cusum_h"], color=MUTED, lw=0.6, ls=":")
        for ax in axes[:, j]:
            ax.axvline(-0.5, color=INK, lw=0.7, zorder=1)
            ax.tick_params(labelsize=6.5)
            ax.grid(axis="x", visible=False)
        axes[2, j].set_xlabel("Pushes relative to the alert", fontsize=6.5)
    axes[0, 0].set_ylabel("latency\nshift (z)", fontsize=6.5)
    axes[1, 0].set_ylabel("P(bad)", fontsize=6.5)
    axes[2, 0].set_ylabel("evidence\nsum", fontsize=6.5)
    handles = [plt.Line2D([], [], color=c, ls=ls, lw=1.0) for c, ls, _ in style.values()]
    handles.append(plt.Line2D([], [], color=INK, marker="x", ls="none", ms=4))
    fig.legend(handles, [lab for *_, lab in style.values()] + ["rollback"], loc="lower center", ncol=3, fontsize=6.5,
               bbox_to_anchor=(0.5, -0.01), frameon=False)
    fig.subplots_adjust(left=0.15, right=0.98, top=0.9, bottom=0.2, hspace=0.25, wspace=0.25)
    save(fig, "worked_example")


def curves_mozilla() -> None:
    """D74 part C, D75 #2/#5 and D76 #3: every setting on the Mozilla cases (T6 corrected + T6b), fitted drift.

    D77 relabelling: plain names with a one-clause definition, the threshold on SARSOP's
    belief (the dial) added, one 10% budget line, and the in-sample caveat in the title.
    """
    pts = pd.read_csv(CAL_RESULTS / "curves2_mozilla_points.csv")
    dial = pd.read_csv(CAL_RESULTS / "d76_dial_mozilla_points.csv")
    pts = pd.concat([pts, dial[dial.family == "dial static / symbols"]], ignore_index=True)
    n = {f: int((pts.family == f).sum()) for f in pts.family.unique()}
    style = {"SPRT": (AQUA, "^", f"SPRT: adds up evidence until a limit ({n['SPRT']} settings)"),
             "CUSUM": (CONTEXT, "v", f"CUSUM: SPRT whose sum never drops below 0 ({n['CUSUM']})"),
             "GLR": (MUTED, "D", f"GLR: fits a step change to raw values ({n['GLR']})"),
             "SARSOP static": (BLUE, "o", f"SARSOP, static model, by cost and prior ({n['SARSOP static']})"),
             "SARSOP onset": (ORANGE, "s", f"SARSOP, onset model, by cost and prior ({n['SARSOP onset']})"),
             "dial static / symbols": (BLUE, None, f"threshold on SARSOP's P(bad), static model "
                                                   f"({n['dial static / symbols']})")}
    fig, ax = plt.subplots(figsize=(3.5, 3.7))
    for fam, (color, marker, label) in style.items():
        g = pts[(pts.family == fam) & ((pts.detected > 0) | (pts.wrong > 0))].sort_values("wrong")
        best = np.maximum.accumulate(g.detected.to_numpy())  # best detection within each wrong-flag level
        if marker is None:  # the dial: a curve, no markers
            ax.step(100 * g.wrong, 100 * best, where="post", color=color, lw=1.1, ls="--", zorder=4, label=label)
            continue
        size = 14 if fam.startswith("SARSOP") else 7
        ax.scatter(100 * g.wrong, 100 * g.detected, s=size, marker=marker, color=color, label=label,
                   zorder=5 if fam.startswith("SARSOP") else 3, edgecolors="white", linewidths=0.3)
        if not fam.startswith("SARSOP"):
            ax.step(100 * g.wrong, 100 * best, where="post", color=color, lw=0.8, alpha=0.9, zorder=2)
    ax.axvline(10, color=GRID, lw=0.9, ls="--", zorder=1)
    ax.text(10.3, 78, "10% of noise flagged", fontsize=6, color=MUTED, va="top")
    ax.scatter([0], [0], marker="x", color=INK, s=14, zorder=5)
    ax.annotate("never flag", (0, 0), xytext=(1.0, 2.5), fontsize=6, color=MUTED)
    ax.set_xlim(-1, 40)
    ax.set_ylim(0, 80)
    ax.set_xlabel("Noise alerts flagged (%)  (lower is better)")
    ax.set_ylabel("Real regressions flagged (%)")
    fig.legend(*ax.get_legend_handles_labels(), fontsize=5.8, loc="lower left", bbox_to_anchor=(0.02, 0.0),
               frameon=False, ncol=1)
    ax.set_title("Mozilla perf alerts (T6 + T6b; 115 real, 450 noise). Every setting;\nlines: best setting so far, "
                 "chosen on these same cases (in-sample)", fontsize=6.3, loc="left")
    status_tag(fig, "real data; post hoc")
    fig.subplots_adjust(left=0.14, right=0.97, top=0.88, bottom=0.37)
    save(fig, "curves_mozilla")


# ----------------------------------------------------------------------------- D76 glance figures

RULE_GREY = "#8c8b86"  # every tuned rule: one neutral family, so SARSOP (blue) stands out


def overview() -> None:
    """Figure 1: where the simulated gain comes from (the ladder), per 1,000 releases (D77 review rounds).

    The third trial review asked for one message per figure and one scale for the whole paper,
    so the real-data panel became its own figure (:func:`heldout_shift`) and every body figure
    uses outage-equivalent minutes per 1,000 releases, the unit of the per-1,000 table.
    """
    rows, _ = ladder_rows(MEASURED, full=False, ceiling="first_look_upper_bound", first_look=True)  # D104, D107
    # D100: shares only (the user: absolute values can't be judged from the figure alone), framed
    # as the gain from reading telemetry: 0% = a plan that ignores it. D101: 100% = SARSOP's upper
    # bound, the most any policy on the 16-symbol set can gain with the health hidden (the user:
    # being told about bugs contradicts the hidden health).
    fig, a = plt.subplots(figsize=(3.5, 2.9))
    for i, r in enumerate(rows):
        g, h = 100 * r["share"], 100 * r["half"] / (r["gain"] / r["share"])
        a.barh(i, g, color=r["color"], height=0.62, zorder=3)
        a.errorbar(g, i, xerr=h, fmt="none", ecolor=INK, lw=0.7, zorder=4)
        a.text(103, i, f"{g:.0f}%", va="center", fontsize=7.5, color=INK)
    a.set_yticks(range(len(rows)), [r["label"] for r in rows], fontsize=7.3)
    a.axvline(100, color=MUTED, lw=0.8, ls="--")
    a.text(99, len(rows) - 0.4, "upper bound", ha="right", va="bottom", fontsize=7, color=MUTED)
    a.set_xlim(0, 115)
    a.set_xticks([0, 25, 50, 75, 100])
    a.set_ylim(-0.6, len(rows) + 0.6)
    a.set_xlabel("Gain from telemetry (% of the best possible)")  # the user: simpler (D101)
    a.grid(axis="y", visible=False)
    fig.tight_layout()
    save(fig, "overview")


def heldout_shift() -> None:
    """Real data: each method's setting chosen on Nov 2025-26 Mozilla alerts, scored on held-out 2023-24 ones.

    Split out of Figure 1 after the third trial review (``heldout_budget.py``; post hoc).
    """
    fig, b = plt.subplots(figsize=(3.5, 2.9))
    pts = pd.read_csv(CAL_RESULTS / "heldout_budget_points.csv")
    pts = pts[np.isclose(pts.budget, 0.15)].set_index("family")
    # D77 review round: arrows from the operating point on the selection data (hollow) to the held-out
    # one (filled), so the shift right (twice the noise) is visible, not only stated.
    fams = [("SARSOP onset", "SARSOP, onset model", ORANGE, (4, 5)),
            ("SARSOP static", "SARSOP" if FROM_CHANGE else "SARSOP, static model", BLUE, (-1, 9)),
            ("SPRT", "SPRT (= CUSUM)", RULE_GREY, (-6, -9)),
            ("GLR", "GLR on raw values", MUTED, (3, -9))]
    b.axvline(15, color=MUTED, lw=0.8, ls="--", zorder=1)
    b.text(15.4, 2, "noise budget\nused to choose", fontsize=7, color=MUTED, va="bottom")
    for f, label, color, (dx, dy) in fams:
        if f not in pts.index:  # D96 drops the onset model
            continue
        r = pts.loc[f]
        x0, y0, x1, y1 = (100 * r.selection_wrong, 100 * r.selection_detected, 100 * r.heldout_wrong,
                          100 * r.heldout_detected)
        b.annotate("", xy=(x1, y1), xytext=(x0, y0),
                   arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, shrinkA=3, shrinkB=3), zorder=3)
        b.scatter([x0], [y0], s=18, facecolors="white", edgecolors=color, linewidths=1.0, zorder=4)
        b.scatter([x1], [y1], s=20, color=color, zorder=5)
        b.annotate(label, (x1, y1), xytext=(dx, dy), textcoords="offset points", fontsize=7, color=INK,
                   ha="left" if dx >= 0 else "right", va="center")
    b.set_xlim(0, 48)
    b.set_ylim(0, 118)
    b.set_yticks([0, 20, 40, 60, 80])
    b.set_xlabel("Noise alerts flagged (%)  (lower is better)")
    b.set_ylabel("Real regressions flagged (%)")
    b.scatter([], [], s=18, facecolors="white", edgecolors=INK, label="setting chosen on Nov 2025-26 alerts")
    b.scatter([], [], s=20, color=INK, label="the same setting on held-out 2023-24 alerts")
    b.legend(fontsize=7, loc="upper left")
    b.set_title("Real Mozilla alerts: each method's setting chosen on\none period, scored on another", loc="left",
                fontsize=8)
    fig.tight_layout()
    save(fig, "heldout_shift")


def injection() -> None:
    """D76 #4: share of injected slowdowns caught at a matched 10% false-alarm rate, 537 calm Mozilla series.

    D77 relabelling: the title says the test favours the model by construction, the legend
    gives each method's false-alarm share, the bands are defined, and the strict-rule
    verdict is stated.
    """
    sel = pd.read_csv(CAL_RESULTS / "d76_inject_selected.csv")
    sel = sel[np.isclose(sel.budget, 0.10)]
    con = pd.read_csv(CAL_RESULTS / "d76_inject_contrasts.csv")
    con = con[np.isclose(con.budget, 0.10) & (con.a == "dial offset+onset / symbols")]
    n = 537
    sizes = (0.02, 0.05, 0.10, 0.20)
    fig, ax = plt.subplots(figsize=(3.4, 3.4))
    for fam, color, marker, label in (("dial offset+onset / symbols", BLUE, "o", "threshold on SARSOP's belief"),
                                      ("CUSUM", RULE_GREY, "v", "CUSUM, best setting"),
                                      ("GLR", MUTED, "D", "GLR on raw values, best setting")):
        r = sel[sel.family == fam].iloc[0]
        y = np.array([r[f"detected_{s:g}"] for s in sizes])
        lo, hi = np.array([_wilson(v, n) for v in y]).T
        x = 100 * np.array(sizes)
        ax.fill_between(x, 100 * lo, 100 * hi, color=color, alpha=0.15, lw=0)
        ax.plot(x, 100 * y, marker=marker, ms=3.5, color=color, lw=1.4 if color == BLUE else 1.0,
                label=f"{label} ({100 * r.false_alarm_share:.1f}% false alarms)")
    ax.set_xscale("log")
    ax.set_xticks([2, 5, 10, 20], ["+2%", "+5%", "+10%", "+20%"])
    ax.minorticks_off()
    ax.set_ylim(0, 100)
    ax.set_xlabel("Injected slowdown (a step in latency)")
    ax.set_ylabel("Slowdowns caught (%)\n(band: 95% interval)")
    fa = " and ".join(f"{100 * r.fa_diff:.1f}" for r in con.drop_duplicates("b").itertuples())
    verdicts = set(con.verdict)
    ax.set_title("Favourable to the model by construction: the injected step\nis exactly the change the "
                 "model assumes. 537 calm real series,\neach method held to about 10% false alarms",
                 loc="left", fontsize=6.3)
    fig.legend(*ax.get_legend_handles_labels(), fontsize=5.8, loc="lower left", bbox_to_anchor=(0.02, 0.06),
               frameon=False)
    fig.text(0.04, 0.01, f"Strict-rule verdict: {', '.join(sorted(verdicts))} (the belief raises {fa} points\n"
             "more false alarms than CUSUM and GLR, so 'better' is not met)", fontsize=5.8, color=MUTED)
    status_tag(fig, "real calm series, injected; post hoc")
    fig.subplots_adjust(left=0.17, right=0.97, top=0.82, bottom=0.36)
    save(fig, "injection")


def key_results() -> None:
    """A results-at-a-glance table as an image (D76 presentation work, D77 relabelling).

    Numbers come from the results files (paper/NUMBERS.md lists them). D77: rows grouped into
    "same world as the model", "real data" and "favourable by construction"; every cell names
    the SARSOP variant, the comparator and what counts as a false alarm, with n and a 95%
    interval; the IBM row says the rule is equal on detection with fewer false alarms.
    """
    st = pd.read_csv(CAL_RESULTS / "heldout_t6h_onset_summary.csv")
    st = st[np.isclose(st.main_drift, MEASURED)].set_index("policy")
    sprt = [p for p in st.index if p.startswith("B6 SPRT (alpha=0.001")][0]
    sel = pd.read_csv(CAL_RESULTS / "d76_inject_selected.csv")
    sel = sel[np.isclose(sel.budget, 0.10)].set_index("family")
    nb, nn = 88, 203

    def pct(rate, n):
        lo, hi = _wilson(rate, n)
        return f"{100 * rate:.0f}% ({100 * lo:.0f}-{100 * hi:.0f})"

    s_det, s_wr = st.loc["SARSOP", "detected_share"], st.loc["SARSOP", "wrong_flag_share"]
    r_det, r_wr = st.loc[sprt, "detected_share"], st.loc[sprt, "wrong_flag_share"]
    bands = [
        ("Same world as the model (simulation)", [
            ("Calibrated simulator\n(1,500 releases per health)", "ships 1.9% (1.3-2.8)\nof mild bugs; 0.0% healthy\n"
             "rolled back", "tuned SPRT: 5.2%\n(4.2-6.4); 0.2% rolled back", "SARSOP better: +1.42\n(1.23-1.61) outage-\nmin per 100 releases", "pre-registered"),
            ("Wrong-model worlds\n(14 worlds x 2 drifts)", "better in 26 of 28", "1 loss (canary steadily\n5.3% "
             "slower), 1 tie", "SARSOP better\nin 26 of 28", "pre-registered\n(26 of 28)")]),
        ("Real data", [
            (f"Held-out Mozilla alerts\n({nb} real, {nn} noise)", f"onset SARSOP flags\n{pct(s_det, nb)} of real,\n"
             f"{pct(s_wr, nn)} of noise", f"tuned SPRT:\n{pct(r_det, nb)},\n{pct(r_wr, nn)}",
             "no clear difference:\nmore caught, more noise", "pre-registered"),
            ("IBM incidents\n(25 incidents x 7 centres)", "static SARSOP: 8.0%\n(4.6-11.4) detected; 1.36\n"
             "false alarms per 100\ncalm windows", "Flagger static default:\n7.4% (2.9-12.6); 0.46", "worse: equal detection,\n3x the false alarms\n(read off; no paired test)", "pre-registered")]),
        ("Favourable to the model by construction", [
            ("Injected 5% slowdowns\n(537 calm real series)",
             f"belief threshold catches\n{100 * sel.loc['dial offset+onset / symbols', 'detected_0.05']:.0f}% at "
             f"{100 * sel.loc['dial offset+onset / symbols', 'false_alarm_share']:.1f}% false alarms",
             f"CUSUM {100 * sel.loc['CUSUM', 'detected_0.05']:.0f}%, GLR "
             f"{100 * sel.loc['GLR', 'detected_0.05']:.0f}%\n(about 9.5% false alarms)",
             "no clear difference:\nthe test matches\nthe model", "post hoc")]),
    ]
    head = ("Test (cases)", "SARSOP", "Comparator", "Verdict (strict rule)", "Status")
    fig, ax = plt.subplots(figsize=(7.16, 3.9))
    ax.axis("off")
    widths = (0.21, 0.24, 0.22, 0.21, 0.12)
    xs = np.concatenate([[0], np.cumsum(widths)[:-1]])
    verdict_color = {"SARSOP better": BLUE, "worse": INK, "no clear": MUTED}
    for x, h in zip(xs, head):
        ax.text(x, 1.0, h, fontsize=7.2, weight="bold", va="top", color=INK)
    y = 0.94
    ax.axhline(y, color=INK, lw=0.6)
    for band, rows in bands:
        y -= 0.015
        ax.text(0, y, band, fontsize=6.6, style="italic", va="top", color=MUTED)
        y -= 0.05
        for row in rows:
            lines = max(cell.count("\n") + 1 for cell in row)
            for j, (x, cell) in enumerate(zip(xs, row)):
                color = next((c for k, c in verdict_color.items() if cell.startswith(k)), INK) if j == 3 else INK
                ax.text(x, y, cell, fontsize=6.4, va="top", color=color, weight="bold" if j == 3 else "normal",
                        linespacing=1.15)
            y -= 0.05 * lines + 0.03
            ax.axhline(y + 0.012, color=GRID, lw=0.5)
    ax.text(0, y - 0.005, "Detection and false-alarm shares with 95% intervals. Strict rule: 'better' needs one "
            "measure's interval past 0 and the other measure no worse.", fontsize=5.8, color=MUTED, va="top")
    ax.set_xlim(0, 1)
    ax.set_ylim(y - 0.06, 1.02)
    save(fig, "key_results")


# ----------------------------------------------------------------------------- D77 additions

def policy_bands() -> None:
    """D77 review round: SARSOP's action against P(bad) at each stage, beside the belief threshold's one line.

    The belief puts 1 - p on "healthy" and p on the bad healths in the prior's proportions
    (a one-dimensional slice of the 3-simplex at each stage). SARSOP's action comes from its
    alpha vectors at the measured drift; the tuned belief threshold rolls back above its
    single theta at every stage and never holds.
    """
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from run_iter2 import MAIN, realistic_params

    from canary import experiment as ex
    from canary.models import canary as cm

    sol = ex.solve_scenario(realistic_params(**dict(MAIN, drift=MEASURED)), n_tune=200)
    model, params = sol.sarsop_model, sol.sarsop_params
    C = cm.n_stages(params)
    prior = np.asarray(params.prior, float)
    bad = prior.copy()
    bad[0] = 0.0
    bad /= bad.sum()
    ps = np.geomspace(1e-3, 0.999, 600)
    live = len(params.stages)
    # D104: the belief threshold that watches 1% first, re-tuned that way (first_look_main.csv)
    fl = pd.read_csv(D57 / "first_look_main.csv")
    b7 = fl[np.isclose(fl.main_drift, MEASURED) & fl.policy.str.startswith("Belief threshold")].iloc[0].policy
    theta = float(b7.split("theta=")[1].split(")")[0])
    colors = {cm.PROGRESS: "#eda100", cm.HOLD: "#e87ba4", cm.ROLLBACK: "#008300"}
    names = {cm.PROGRESS: "progress", cm.HOLD: "hold (wait one more window)", cm.ROLLBACK: "roll back"}
    fig, ax = plt.subplots(figsize=(3.5, 2.3))
    for c in range(live):
        acts = []
        for p in ps:
            w = (1 - p) * np.eye(len(cm.HEALTH))[0] + p * bad
            b = np.zeros(model.n_states)
            for h in range(len(cm.HEALTH)):
                b[h * C + c] = w[h]
            acts.append(sol.sarsop.policy.action(b))
        acts = np.array(acts)
        start = 0
        for i in range(1, len(ps) + 1):
            if i == len(ps) or acts[i] != acts[start]:
                lo = ps[start] if start else ps[0]
                hi = ps[i] if i < len(ps) else 1.0
                ax.barh(c, hi - lo, left=lo, height=0.62, color=colors[acts[start]], lw=0, zorder=2)
                start = i
    ax.axvline(theta, color=INK, lw=1.0, ls="--", zorder=3)
    ax.text(theta * 0.93, live - 0.45, f"belief threshold\n(rolls back above {theta:g})", ha="right",
            va="bottom", fontsize=7.2, color=INK)
    ax.set_xscale("log")
    ax.set_xlim(1e-3, 1)
    ax.set_xticks([0.001, 0.01, 0.05, 0.2, 1], ["0.1%", "1%", "5%", "20%", "100%"])
    ax.minorticks_off()
    ax.axvline(prior[1:].sum(), color=MUTED, lw=0.6, ls=":", zorder=3)
    ax.set_yticks(range(live), [f"{100 * s:g}%" + ("*" if i == 0 else "") for i, s in enumerate(params.stages)],
                  fontsize=7.8)
    ax.set_ylim(-0.5, live + 0.35)
    ax.set_ylabel("Share of traffic on\nthe new version")
    ax.set_xlabel("Belief that the release is bad, P(bad)  (dotted: before any data, 5%)")
    ax.grid(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=colors[a]) for a in (cm.PROGRESS, cm.HOLD, cm.ROLLBACK)]
    fig.legend(handles, [names[a] for a in (cm.PROGRESS, cm.HOLD, cm.ROLLBACK)], loc="lower center", ncol=3,
               fontsize=7.2, bbox_to_anchor=(0.55, 0.04))
    fig.text(0.02, 0.005, "*Every policy first watches one window at 1% (holds), then follows this map.",
             fontsize=6.5, color=MUTED, ha="left", va="bottom")
    fig.subplots_adjust(left=0.2, right=0.97, top=0.9, bottom=0.36)
    save(fig, "policy_bands")



def bounds() -> None:
    """D77 item 11: solver bounds, exact references and simulated returns on one value axis (post hoc figure).

    Every value is relative to the visible-bug oracle, in outage-equivalent minutes per 100
    releases. Bounds and references are exact (``sweep_checks.json``, ``value_ceiling.csv``);
    returns are Monte Carlo on raw telemetry (1,500 releases per health) with 95% intervals.
    """
    checks = {r["drift"]: r for r in json.loads((R3 / "sweep_checks.json").read_text()) if r["varied"] == "main"}
    vc = pd.read_csv(D57 / "value_ceiling.csv")
    rows = [("Full information\n(health known at the start)", "full"),
            ("QMDP = FIB upper bound", "qmdp"),
            ("Visible-bug oracle", "oracle"),
            ("SARSOP, 16-symbol set", "sarsop"),
            ("SARSOP, 9-symbol set", "fixed"),
            ("Tuned SPRT (pre-registered)", "sprt"),
            ("Belief threshold\n(one threshold, no lookahead)", "b7"),
            ("Ignore telemetry", "blind")]
    fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.7), gridspec_kw={"width_ratios": [1.15, 1]}, sharey=True)
    y = {key: i for i, (_, key) in enumerate(rows)}
    for k, d in enumerate(MAINS):
        color, marker, _ = DRIFT_STYLE[d]
        off = -0.13 if k == 0 else 0.13
        c = checks[min(checks, key=lambda x: abs(x - d))]
        v = vc[np.isclose(vc.main_drift, d)]
        ref = v[v.kind == "reference"].set_index("row")["return"]
        pol = v[v.kind == "policy"].set_index("row")
        o = ref["visible_oracle"]

        def m(x):
            return (x - o) * MIN100

        def ret(name):
            r = pol.loc[name] if name in pol.index else pol[pol.index.map(lambda s: _is_tuned(s, name))].iloc[0]
            return m(r["return"]), 1.96 * r["return_se"] * MIN100

        exact = {"full": m(ref["full_information"]), "qmdp": m(c["qmdp"]), "oracle": 0.0, "blind": m(ref["blind"])}
        sims = {"sarsop": ret("SARSOP"), "fixed": ret("SARSOP [fixed 9 symbols]"), "sprt": ret("B6 SPRT"),
                "b7": ret("B7 belief")}
        bnds = {"sarsop": (m(c["sarsop_lower"]), m(c["sarsop_upper"])),
                "fixed": (m(c["fixed_sarsop_lower"]), m(c["fixed_sarsop_upper"]))}
        for ax in axes:
            for key, x in exact.items():
                ax.scatter(x, y[key] + off, marker="D", s=12, facecolors="white", edgecolors=color, lw=0.9, zorder=3)
            for key, (lo, hi) in bnds.items():
                ax.fill_betweenx([y[key] + off - 0.12, y[key] + off + 0.12], lo, hi, color=color, alpha=0.35,
                                 lw=0.6, edgecolor=color, zorder=2)
            for key, (x, e) in sims.items():
                ax.errorbar(x, y[key] + off, xerr=e, fmt=marker, color=color, ms=3.2, lw=0.8, zorder=4)
        if k == 0:
            lo, hi = bnds["sarsop"]
            x, e = sims["sarsop"]
            axes[1].annotate(f"solver bounds {lo:.2f} to {hi:.2f}\nsimulated {x:.2f} ± {e:.2f}",
                             (lo, y["sarsop"] - 0.2), xytext=(-2.55, y["sarsop"] - 0.55), fontsize=6.2, color=INK,
                             arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
    axes[0].set_xlim(-12, 6)
    axes[1].set_xlim(-2.7, 0.35)
    for ax in axes:
        zero_line(ax)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=6.6)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Value at the start, relative to the visible-bug oracle\n"
                       "(outage-equivalent minutes per 100 releases; higher is better)")
    axes[1].set_xlabel("Zoom on the top policies (same units)")
    axes[0].set_title("(a) Exact references, solver bounds and simulated returns", loc="left", fontsize=7.2)
    axes[1].set_title("(b) Simulated SARSOP is within 0.1 min of its bounds", loc="left", fontsize=7.2)
    axes[0].text(0.4, y["sprt"] + 0.5, "Off scale: QMDP and FIB as policies\nnever ship (-125); the BAWS\n"
                 "lower bound is -2,511", fontsize=6, color=MUTED, va="center")
    handles = [plt.Line2D([], [], marker="D", markerfacecolor="white", markeredgecolor=INK, ls="", ms=3.5),
               plt.Line2D([], [], color=INK, lw=4, alpha=0.35),
               plt.Line2D([], [], marker="o", color=INK, ls="-", lw=0.8, ms=3)]
    handles += [plt.Line2D([], [], marker=DRIFT_STYLE[d][1], color=DRIFT_STYLE[d][0], ls="", ms=3.5) for d in MAINS]
    labels = ["exact value", "SARSOP solver bounds (lower to upper)", "simulated return, 95% interval"] + \
             [DRIFT_STYLE[d][2] for d in MAINS]
    fig.legend(handles, labels, loc="lower center", ncol=5, fontsize=6.3, bbox_to_anchor=(0.55, -0.06))
    fig.text(0.99, 0.995, "simulation; post hoc figure of pre-registered runs", ha="right", va="top", fontsize=6,
             color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.97), w_pad=1.0)
    save(fig, "bounds")


def _lower_frontier(df: pd.DataFrame) -> pd.DataFrame:
    """Points no other point beats on both minutes and mild bugs shipped (lower-left frontier)."""
    df = df.sort_values(["minutes", "mild"])
    keep, best = [], np.inf
    for i, r in df.iterrows():
        if r.mild < best - 1e-12:
            keep.append(i)
            best = r.mild
    return df.loc[keep]


def tradeoff(drift: float | None = None, name: str = "tradeoff") -> None:
    """D81: minutes to ship a healthy release against mild bugs shipped, SARSOP's harm-weight curve vs every rule.

    Evaluation releases (1,500 per health); rule settings with at most 0.2% wrong rollbacks, on three inputs.
    Lines are each input's lower-left frontier (no setting of that input is both faster and safer).
    """
    drift = MAIN_DRIFTS[0] if drift is None else drift
    if not (CAL_RESULTS / "frontier_grid.csv").exists():
        print(f"  skipped {name}: no frontier_grid.csv for this calibration")
        return
    g = pd.read_csv(CAL_RESULTS / "frontier_grid.csv")
    g = g[np.isclose(g.main_drift, drift) & (g.seed == "eval") & (g.fr <= 0.002 + 1e-12) & (g.truncated == 0)]
    fig, ax = plt.subplots(figsize=(3.5, 3.0))
    rules = [("9 symbols", "rules on the 9 symbols", RULE_GREY, "o"),
             ("16 symbols", "rules on the 16 symbols", "#b8b7b1", "^"),
             ("raw numbers", "rules on raw numbers", INK, "s")]
    for who, label, color, marker in rules:
        r = g[g.who == who]
        ax.scatter(r.minutes, 100 * r.mild, s=6, color=color, marker=marker, alpha=0.35, lw=0, zorder=2)
        f = _lower_frontier(r)
        ax.step(f.minutes, 100 * f.mild, where="post", color=color, lw=1.1, zorder=3, label=label)
    for who, label, color in (("SARSOP, tuned symbols", "SARSOP, 16-symbol set", BLUE),
                              ("SARSOP, 9 symbols", "SARSOP, 9-symbol set", "#8fb6e8")):
        r = g[g.who == who].assign(w=lambda d: d.setting.str.extract(r"([0-9.]+)$")[0].astype(float)).sort_values("w")
        ax.plot(r.minutes, 100 * r.mild, color=color, lw=1.4, marker="o", ms=3, zorder=5, label=label)
        if who == "SARSOP, tuned symbols":
            for _, x in r[r.w.isin([1.0, 8.0])].iterrows():
                ax.annotate(f"harm x{x.w:g}", (x.minutes, 100 * x.mild), xytext=(4, 4), textcoords="offset points",
                            fontsize=6.5, color=BLUE)
    ax.set_xlim(24, 46)
    ax.set_ylim(0, 12)
    ax.set_xlabel("Minutes to ship a healthy release (lower is better)")
    ax.set_ylabel("Mild-bug releases shipped (%)")
    ax.legend(fontsize=6.5, loc="upper right", frameon=False)
    ax.set_title("Speed against mild bugs shipped (wrong rollbacks \u2264 0.2%)", loc="left", fontsize=8)
    fig.tight_layout()
    save(fig, name)


def tradeoff_2x() -> None:
    tradeoff(MAIN_DRIFTS[1], "tradeoff_2x")


FIGURES = {"sweep_margins": sweep_margins, "misspec_regret": misspec_regret, "cost_margins": cost_margins,
           "pareto": pareto, "real_false_alarms": real_false_alarms, "information_by_stage": information_by_stage,
           "policy_pictures": policy_pictures}
if ITER5_FAMILY:  # D57 figures read that calibration's results only
    FIGURES.update({"scorecard": scorecard, "value_ceiling": value_ceiling, "margins_forest": margins_forest,
                    "model_diagram": model_diagram, "pareto_simple": pareto_simple,
                    "d57_policy_pictures": d57_policy_pictures, "realdata_forest": realdata_forest,
                    "worked_example": worked_example, "curves_mozilla": curves_mozilla, "overview": overview,
                    "injection": injection, "key_results": key_results, "bounds": bounds, "policy_bands": policy_bands,
                    "heldout_shift": heldout_shift, "tradeoff": tradeoff, "tradeoff_2x": tradeoff_2x})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", choices=list(FIGURES), help="make only these figures")
    names = parser.parse_args().only or list(FIGURES)
    for name in names:
        print(name)
        FIGURES[name]()


if __name__ == "__main__":
    main()
