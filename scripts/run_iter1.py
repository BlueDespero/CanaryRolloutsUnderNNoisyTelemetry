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
from canary.static_policies import ArgoStatic, CodeDeployAlarm, FlaggerStatic, KayentaScore, SloBurnRate

ROOT = Path(__file__).resolve().parent.parent
RESULTS, FIGURES = ROOT / "results", ROOT / "figures"
SEED_TUNE, SEED_EVAL = 1001, 2002
ACTION_COLORS = {"progress": "#eda100", "hold": "#e87ba4", "rollback": "#008300"}
INK = "#1f1f1e"


def scenario_params(p_bad_total: float, requests: float) -> cm.CanaryParams:
    base = cm.CanaryParams()
    crit_share = base.prior[2] / (base.prior[1] + base.prior[2])  # keep critical:regression ~ 1:3
    prior = (1 - p_bad_total, p_bad_total * (1 - crit_share), p_bad_total * crit_share, 0.0)
    return replace(base, prior=prior, telemetry=replace(base.telemetry, requests_per_window=requests))


def baseline_grid():
    yield from (FixedSchedule(windows=w, name=f"B0 fixed-schedule (bake {w})") for w in (1, 2, 3))
    for k, n in itertools.product((1, 2, 3), (1, 2, 3, 5, 10)):
        yield FlaggerThreshold(passes=k, failures=n, name=f"B1 flagger (k={k}, N={n})")
    for theta in (0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9):
        yield BeliefThreshold(theta=theta, name=f"B7 belief-threshold (theta={theta})")
    # Industry static-threshold gates on raw telemetry (src/canary/static_policies.py).
    for ok, lat, n in itertools.product((0.99, 0.995, 0.999), (1.1, 1.5), (1, 2, 5, 10)):
        yield FlaggerStatic(min_success=ok, max_latency_ratio=lat, threshold=n,
                            name=f"Flagger static (success>={ok}, latency<={lat}x, threshold {n})")
    for ok, limit in itertools.product((0.95, 0.99, 0.995), (0, 1, 3)):
        yield ArgoStatic(min_success=ok, failure_limit=limit,
                         name=f"Argo static (success>={ok}, failureLimit {limit})")
    for bake, err, lat in itertools.product((1, 2), (0.002, 0.005, 0.01), (1.1, 1.5)):
        yield CodeDeployAlarm(bake_windows=bake, max_error_rate=err, max_latency_ratio=lat,
                              name=f"CodeDeploy alarm (bake {bake}, errors>{err}, latency>{lat}x)")
    for slo, (fast, slow) in itertools.product((0.999, 0.995), ((14.4, 6.0), (6.0, 3.0), (3.0, 1.5))):
        yield SloBurnRate(slo=slo, rollback_burn=fast, hold_burn=slow,
                          name=f"SLO burn rate (SLO {slo}, rollback {fast}x, hold {slow}x)")
    for fail, ok in ((75.0, 95.0), (25.0, 95.0), (75.0, 50.0)):
        yield KayentaScore(fail_below=fail, pass_at=ok, name=f"Kayenta score (fail<{fail}, pass>={ok})")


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
    return [
        FlaggerThreshold(passes=1, failures=10, name="B1 flagger default (k=1, N=10)"),
        FlaggerStatic(name="Flagger static default (success>=0.99, latency<=1.5x, threshold 10)"),
        ArgoStatic(name="Argo static default (success>=0.95, failureLimit 3)"),
        CodeDeployAlarm(name="CodeDeploy alarm default (bake 1, errors>0.01, latency>1.5x)"),
        SloBurnRate(name="SLO burn rate default (SLO 0.999, rollback 14.4x, hold 6x)"),
        KayentaScore(name="Kayenta score default (fail<75, pass>=95)"),
    ]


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


class RecordingAlphaPolicy(AlphaVectorPolicy):
    """SARSOP policy that also records P(bad) after every belief update."""

    def reset(self, model) -> None:
        super().reset(model)
        self.trace: list[float] = []

    def observe(self, action: int, observation: int) -> None:
        super().observe(action, observation)
        self.trace.append(p_bad(self.b))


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
        pol = RecordingAlphaPolicy(alphas, name="SARSOP")
        ep = sim.run_episode(model, params, pol, health=1, seed=SEED_EVAL, episode=i)
        trace = pol.trace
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
    failures = []
    if not checks["bounds_ordered"]:
        failures.append("bound ordering violated")
    if not result.converged or result.relative_gap > 1e-3:
        failures.append(f"SARSOP not converged (relative gap {result.relative_gap:.1e})")
        checks["failed_checks"] = failures
        return [], checks  # do not evaluate an unconverged policy; keep the other scenarios

    # Solver check: inside its own model, the policy's Monte Carlo return must match its value.
    own = sim.run(model, params, AlphaVectorPolicy(result.policy, name="SARSOP"), n_eval, SEED_EVAL,
                  observations="model")
    own_summary = sim.summarise(own, params.prior)
    checks["sarsop_mc_return_model"] = own_summary["return"]
    checks["sarsop_mc_se_model"] = own_summary["return_se"]
    checks["mc_matches_bound"] = bool(abs(own_summary["return"] - result.lower)
                                      <= 1.96 * own_summary["return_se"] + 1e-3)
    if not checks["mc_matches_bound"]:
        failures.append("Monte Carlo return does not match SARSOP value")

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
    checks["sarsop_telemetry_return"] = sarsop_summary["return"]
    checks["sarsop_telemetry_se"] = sarsop_summary["return_se"]
    checks.update(check_vertices(model, params, result.policy))
    checks.update(check_rays(model, params, result.policy))
    if checks["vertex_failures"]:
        failures.append(f"vertex test: {checks['vertex_failures']}")
    if checks["max_action_switches_on_rays"] > 2:
        failures.append(f"non-monotone policy: {checks['max_action_switches_on_rays']} switches on a ray")
    b7 = tuned["B7 belief-threshold"]
    checks.update(disagreement(model, params, result.policy, b7.theta))
    checks["sarsop_holds"] = {f"{h}_mean_holds": sarsop_summary[f"{h}_mean_holds"] for h in cm.HEALTH}
    checks["truncated_rate_max"] = max(r[f"{h}_truncated_rate"] for r in rows for h in cm.HEALTH)
    if checks["truncated_rate_max"] > 0:
        failures.append(f"episodes truncated (rate {checks['truncated_rate_max']:.3f})")
    checks["tuned_baselines"] = {fam: pol.name for fam, pol in tuned.items()}
    solvers = {"SARSOP", "QMDP", "FIB"}
    best_baseline = max((r for r in rows if r["policy"] not in solvers), key=lambda r: r["return"])
    checks["best_baseline"] = best_baseline["policy"]
    checks["sarsop_minus_best_baseline"] = best_baseline["sarsop_minus_policy"]
    checks["sarsop_minus_best_baseline_se"] = best_baseline["se_paired"]
    checks["failed_checks"] = failures
    checks["seconds"] = time.perf_counter() - t0

    if main:
        policy_maps(model, params, result.policy, FIGURES / "iter1_policy_maps.png")
        belief_traces(model, params, result.policy, FIGURES / "iter1_belief_traces.png")
    return rows, checks


def main() -> None:
    global RESULTS, FIGURES
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true",
                        help="main scenario only, fewer episodes; writes to results/quick and figures/quick")
    args = parser.parse_args()
    n_tune, n_eval = (100, 300) if args.quick else (300, 2000)
    grid = [(0.15, 3e4)] if args.quick else list(itertools.product((0.02, 0.15, 0.25), (1e4, 3e4, 1e5)))
    if args.quick:
        RESULTS, FIGURES = RESULTS / "quick", FIGURES / "quick"
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)

    all_rows, all_checks = [], []
    for p, r in grid:
        rows, checks = run_scenario(p, r, n_tune, n_eval, main=(p, r) == (0.15, 3e4))
        all_rows += rows
        all_checks.append(checks)
        # Write after every scenario so a late failure does not lose earlier results.
        pd.DataFrame(all_rows).to_csv(RESULTS / "iter1_table.csv", index=False, float_format="%.5f")
        (RESULTS / "iter1_checks.json").write_text(json.dumps(all_checks, indent=2, default=str))
        print(f"\nP(bad)={p} R={r:.0e}: SARSOP [{checks['sarsop_lower']:.4f}, {checks['sarsop_upper']:.4f}] "
              f"FIB {checks['fib']:.4f} QMDP {checks['qmdp']:.4f}")
        for failure in checks["failed_checks"]:
            print(f"  CHECK FAILED: {failure}")
        if not rows:
            continue
        print(f"  model-sampled MC {checks['sarsop_mc_return_model']:.4f} "
              f"+/- {1.96 * checks['sarsop_mc_se_model']:.4f}; telemetry return "
              f"{checks['sarsop_telemetry_return']:.4f} ({checks['seconds']:.0f}s)")
        print(f"  best baseline {checks['best_baseline']}: SARSOP - it = "
              f"{checks['sarsop_minus_best_baseline']:+.4f} +/- {1.96 * checks['sarsop_minus_best_baseline_se']:.4f}")
        print(f"  SARSOP holds {checks['sarsop_holds']}")

    table = pd.DataFrame(all_rows)
    cols = ["p_bad", "requests", "policy", "return", "return_se", "false_rollback_rate",
            "escape_rate_regression", "escape_rate_critical", "healthy_mean_steps",
            "sarsop_minus_policy", "se_paired"]
    main_rows = table[(table.p_bad == 0.15) & (table.requests == 3e4)] if len(table) else table
    print("\n" + main_rows[cols].to_string(index=False))
    failed = sum(bool(c["failed_checks"]) for c in all_checks)
    print(f"\n{failed} of {len(all_checks)} scenarios have failed checks (see iter1_checks.json)")


if __name__ == "__main__":
    main()
