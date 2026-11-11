"""Iteration 1: solve the 21-state canary POMDP, compare with baselines, run early-warning checks.

Scenarios: P(bad) in {0.02, 0.15, 0.25} x requests per window R in {1e4, 3e4, 1e5};
the main scenario is the justified default (P(bad) 0.15, R 3e4). Baselines are tuned
on seed set A and reported on seed set B.

Writes
  results/iter1_table.csv        one row per (scenario, policy)
  results/iter1_checks.json      early-warning check values per scenario
  figures/iter1_policy_maps.png  SARSOP action over the health simplex, per stage
  figures/iter1_belief_traces.png  P(bad) over time for sample regression episodes

Usage: uv run python scripts/run_iter1.py [--quick]
"""

from __future__ import annotations

import argparse
import itertools
import json
import time
from dataclasses import replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mpltern  # noqa: F401  (registers the "ternary" projection)
import numpy as np
import pandas as pd

from canary import simulate as sim
from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import AlphaVectorPolicy, BeliefThreshold, FixedSchedule, FlaggerThreshold, p_bad
from canary.solvers import sarsop
from canary.solvers.baws import baws
from canary.solvers.fib import fib
from canary.solvers.qmdp import qmdp

ROOT = Path(__file__).resolve().parent.parent
SEED_TUNE, SEED_EVAL = 1001, 2002
ACTION_COLORS = {"progress": "#eda100", "hold": "#e87ba4", "rollback": "#008300"}
INK = "#1f1f1e"


def scenario_params(p_bad_total: float, requests: float) -> cm.CanaryParams:
    base = cm.CanaryParams()
    crit_share = base.prior[2] / (base.prior[1] + base.prior[2])  # keep critical:regression ~ 1:3
    prior = (1 - p_bad_total, p_bad_total * (1 - crit_share), p_bad_total * crit_share)
    return replace(base, prior=prior, telemetry=replace(base.telemetry, requests_per_window=requests))


def baseline_grid():
    yield from (FixedSchedule(windows=w, name=f"B0 fixed-schedule (bake {w})") for w in (1, 2, 3))
    for k, n in itertools.product((1, 2, 3), (1, 2, 3, 5, 10)):
        yield FlaggerThreshold(passes=k, failures=n, name=f"B1 flagger (k={k}, N={n})")
    for theta in (0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9):
        yield BeliefThreshold(theta=theta, name=f"B7 belief-threshold (theta={theta})")


def family(name: str) -> str:
    return name.split(" (")[0]


def tune(model, params, n: int) -> dict[str, object]:
    """Best configuration of each baseline family on the tuning seed set."""
    best: dict[str, tuple[float, object]] = {}
    for pol in baseline_grid():
        value = sim.summarise(sim.run(model, params, pol, n, SEED_TUNE), params.prior)["return"]
        fam = family(pol.name)
        if fam not in best or value > best[fam][0]:
            best[fam] = (value, pol)
    return {fam: pol for fam, (_, pol) in best.items()}


def defaults() -> list:
    """Documented tool defaults, reported alongside the tuned versions."""
    return [FlaggerThreshold(passes=1, failures=10, name="B1 flagger default (k=1, N=10)")]


def simplex_grid(m: int = 30) -> np.ndarray:
    return np.array([(i / m, j / m, (m - i - j) / m) for i in range(m + 1) for j in range(m + 1 - i)])


def check_vertices(model, params, alphas) -> dict:
    """Certain healthy must progress; certain regression/critical must roll back, at every stage."""
    bad = []
    for c in range(len(params.stages)):
        for h, want in ((0, cm.PROGRESS), (1, cm.ROLLBACK), (2, cm.ROLLBACK)):
            vec = np.eye(3)[h]
            got = alphas.action(cm.belief(params, c, vec))
            if got != want:
                bad.append(f"stage {c}: {cm.HEALTH[h]} -> {cm.ACTIONS[got]}")
    return {"vertex_failures": bad}


def check_rays(model, params, alphas, steps: int = 101) -> dict:
    """Count action switches along rays from certain-healthy toward each bad vertex (<= 2 expected)."""
    worst = 0
    for c in range(len(params.stages)):
        for target in (np.array([0, 1, 0]), np.array([0, 0, 1]), np.array([0, 0.73, 0.27])):
            acts = [alphas.action(cm.belief(params, c, (1 - t) * np.array([1, 0, 0]) + t * target))
                    for t in np.linspace(0, 1, steps)]
            worst = max(worst, int(np.sum(np.diff(acts) != 0)))
    return {"max_action_switches_on_rays": worst}


def disagreement(model, params, alphas, theta: float) -> dict:
    """Share of simplex beliefs (per stage) where SARSOP and the tuned B7 choose differently."""
    grid = simplex_grid(30)
    out = {}
    for c in range(len(params.stages)):
        diff = 0
        for v in grid:
            b = cm.belief(params, c, v)
            b7 = cm.ROLLBACK if p_bad(b) > theta else cm.PROGRESS
            diff += alphas.action(b) != b7
        out[f"{params.stages[c]:.0%}"] = diff / len(grid)
    return {"sarsop_vs_b7_disagreement": out}


def hold_counts(episodes) -> dict:
    return {f"{cm.HEALTH[h]}_mean_holds": float(np.mean([e.holds for e in episodes if e.health == h]))
            for h in range(3)}


def policy_maps(model, params, alphas, path: Path) -> None:
    grid = simplex_grid(40)
    fig = plt.figure(figsize=(12, 3.2))
    for c, share in enumerate(params.stages):
        ax = fig.add_subplot(1, len(params.stages), c + 1, projection="ternary")
        actions = np.array([alphas.action(cm.belief(params, c, v)) for v in grid])
        for a, name in enumerate(cm.ACTIONS):
            mask = actions == a
            if mask.any():
                ax.scatter(grid[mask, 0], grid[mask, 1], grid[mask, 2], s=9,
                           color=ACTION_COLORS[name], label=name, edgecolors="none")
        ax.set_title(f"stage {share:.0%}", color=INK, fontsize=10, pad=18)
        ax.set_tlabel("healthy", fontsize=8)
        ax.set_llabel("regression", fontsize=8)
        ax.set_rlabel("critical", fontsize=8)
        ax.tick_params(labelsize=6)
    handles = [plt.Line2D([], [], marker="o", ls="", color=c) for c in ACTION_COLORS.values()]
    fig.legend(handles, list(ACTION_COLORS), loc="lower center", ncol=3, frameon=False)
    fig.suptitle("SARSOP policy over the health belief at each stage (main scenario)",
                 color=INK, fontsize=11, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def belief_traces(model, params, alphas, path: Path, n: int = 12) -> None:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for i in range(n):
        pol = AlphaVectorPolicy(alphas, name="SARSOP")
        trace = []
        orig_observe = pol.observe

        def observe(a, o, _pol=pol, _trace=trace, _orig=orig_observe):
            _orig(a, o)
            _trace.append(p_bad(_pol.b))

        pol.observe = observe  # record P(bad) after every belief update
        ep = sim.run_episode(model, params, pol, health=1, seed=SEED_EVAL, episode=i)
        ax.plot(range(len(trace) + 1), [1 - params.prior[0]] + trace, lw=1.5, color="#2a78d6", alpha=0.7)
        ax.plot(len(trace), trace[-1] if trace else 1 - params.prior[0], "o", ms=4,
                color=ACTION_COLORS["rollback" if ep.outcome == "rollback" else "progress"])
    ax.set_xlabel("decision step", color=INK)
    ax.set_ylabel("P(bad)", color=INK)
    ax.set_title("SARSOP belief on 12 regression releases (dot: rollback green, shipped yellow)",
                 color=INK, fontsize=10, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def run_scenario(p_bad_total: float, requests: float, n_tune: int, n_eval: int, main: bool):
    params = scenario_params(p_bad_total, requests)
    model = cm.canary_pomdp(params)
    t0 = time.perf_counter()
    result = sarsop.solve(model, precision=1e-4, timeout=300)
    q, f, lo = qmdp(model), fib(model), baws(model)
    b0 = model.b0
    checks = {
        "p_bad": p_bad_total, "requests": requests, "sarsop_lower": result.lower,
        "sarsop_upper": result.upper, "sarsop_relative_gap": result.relative_gap,
        "sarsop_converged": result.converged, "sarsop_seconds": result.seconds,
        "fib": f.value(b0), "qmdp": q.value(b0), "baws": lo.value(b0),
        "observation_information_bits": {
            f"{s:.0%}": obs.mutual_information(np.asarray(params.prior),
                                                obs.symbol_probabilities(params.telemetry, s))
            for s in params.stages
        },
    }
    tol = 1e-3
    checks["bounds_ordered"] = bool(
        checks["baws"] <= result.lower + tol
        and result.lower <= result.upper + tol
        and result.upper <= checks["fib"] + tol
        and checks["fib"] <= checks["qmdp"] + tol
    )
    if not result.converged or result.relative_gap > 1e-3:
        raise SystemExit(f"SARSOP not converged for P(bad)={p_bad_total}, R={requests}")

    tuned = tune(model, params, n_tune)
    policies = [AlphaVectorPolicy(result.policy, name="SARSOP"),
                AlphaVectorPolicy(q, name="QMDP"), AlphaVectorPolicy(f, name="FIB"),
                *tuned.values(), *defaults()]
    runs = {pol.name: sim.run(model, params, pol, n_eval, SEED_EVAL) for pol in policies}
    rows = []
    for name, eps in runs.items():
        diff, se = sim.paired_difference(runs["SARSOP"], eps, params.prior)
        rows.append({"p_bad": p_bad_total, "requests": requests, "policy": name,
                     **sim.summarise(eps, params.prior),
                     "sarsop_minus_policy": diff, "se_paired": se})

    sarsop_summary = rows[0]
    checks["sarsop_mc_return"] = sarsop_summary["return"]
    checks["sarsop_mc_se"] = sarsop_summary["return_se"]
    checks["mc_matches_bound"] = bool(abs(sarsop_summary["return"] - result.lower)
                                      <= 1.96 * sarsop_summary["return_se"] + 1e-3)
    checks.update(check_vertices(model, params, result.policy))
    checks.update(check_rays(model, params, result.policy))
    b7 = tuned["B7 belief-threshold"]
    checks.update(disagreement(model, params, result.policy, b7.theta))
    checks["sarsop_holds"] = hold_counts(runs["SARSOP"])
    checks["truncated_rate_max"] = max(r[f"{h}_truncated_rate"] for r in rows for h in cm.HEALTH)
    checks["tuned_baselines"] = {fam: pol.name for fam, pol in tuned.items()}
    best_baseline = max((r for r in rows[3:]), key=lambda r: r["return"])
    checks["best_baseline"] = best_baseline["policy"]
    checks["sarsop_minus_best_baseline"] = best_baseline["sarsop_minus_policy"]
    checks["sarsop_minus_best_baseline_se"] = best_baseline["se_paired"]
    checks["seconds"] = time.perf_counter() - t0

    if main:
        (ROOT / "figures").mkdir(exist_ok=True)
        policy_maps(model, params, result.policy, ROOT / "figures" / "iter1_policy_maps.png")
        belief_traces(model, params, result.policy, ROOT / "figures" / "iter1_belief_traces.png")
    return rows, checks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="main scenario only, fewer episodes")
    args = parser.parse_args()
    n_tune, n_eval = (100, 300) if args.quick else (300, 2000)
    grid = [(0.15, 3e4)] if args.quick else list(itertools.product((0.02, 0.15, 0.25), (1e4, 3e4, 1e5)))

    all_rows, all_checks = [], []
    for p, r in grid:
        main_scenario = (p, r) == (0.15, 3e4)
        rows, checks = run_scenario(p, r, n_tune, n_eval, main_scenario)
        all_rows += rows
        all_checks.append(checks)
        print(f"\nP(bad)={p} R={r:.0e}: SARSOP [{checks['sarsop_lower']:.4f}, {checks['sarsop_upper']:.4f}] "
              f"FIB {checks['fib']:.4f} QMDP {checks['qmdp']:.4f} ordered={checks['bounds_ordered']} "
              f"MC={checks['sarsop_mc_return']:.4f}±{1.96 * checks['sarsop_mc_se']:.4f} "
              f"({checks['seconds']:.0f}s)")
        print(f"  best baseline {checks['best_baseline']}: SARSOP - it = "
              f"{checks['sarsop_minus_best_baseline']:+.4f} ± {1.96 * checks['sarsop_minus_best_baseline_se']:.4f}")
        print(f"  holds {checks['sarsop_holds']}  vertex failures {checks['vertex_failures']}  "
              f"ray switches {checks['max_action_switches_on_rays']}")

    (ROOT / "results").mkdir(exist_ok=True)
    table = pd.DataFrame(all_rows)
    table.to_csv(ROOT / "results" / "iter1_table.csv", index=False, float_format="%.5f")
    (ROOT / "results" / "iter1_checks.json").write_text(json.dumps(all_checks, indent=2, default=str))
    cols = ["p_bad", "requests", "policy", "return", "return_se", "false_rollback_rate",
            "escape_rate_regression", "escape_rate_critical", "healthy_mean_steps",
            "sarsop_minus_policy", "se_paired"]
    print("\n" + table[(table.p_bad == 0.15) & (table.requests == 3e4)][cols].to_string(index=False))


if __name__ == "__main__":
    main()
