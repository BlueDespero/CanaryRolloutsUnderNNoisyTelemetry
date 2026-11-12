"""Shared experiment machinery: solve a canary scenario, check it, compare with baselines.

Used by ``scripts/run_iter1.py`` and ``scripts/run_iter2.py``. Baselines are tuned
on SEED_TUNE and reported on SEED_EVAL; every policy is evaluated on raw simulated
telemetry with common random numbers, and SARSOP is additionally checked against
its own computed value inside the planning model.
"""

from __future__ import annotations

import itertools
import os
import time
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mpltern  # noqa: F401  (registers the "ternary" projection)
import numpy as np

from canary import simulate as sim
from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import AlphaVectorPolicy, BeliefThreshold, FixedSchedule, FlaggerThreshold, p_bad
from canary.solvers import sarsop
from canary.solvers.baws import baws
from canary.solvers.fib import fib
from canary.solvers.qmdp import qmdp
from canary.static_policies import ArgoStatic, CodeDeployAlarm, FlaggerStatic, KayentaScore, SloBurnRate

SEED_TUNE, SEED_EVAL = 1001, 2002
ACTION_COLORS = {"progress": "#eda100", "hold": "#e87ba4", "rollback": "#008300"}
INK = "#1f1f1e"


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
    # Scores are 0, 50 or 100 with two metrics, so these three are the distinct behaviours:
    # roll back on any High; roll back only if both High (else hold); progress unless both High.
    for fail, ok in ((75.0, 95.0), (25.0, 95.0), (25.0, 50.0)):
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
    """Certain healthy must progress; any certain bad health must roll back, at every stage.

    Only health states the scenario's prior allows are checked, at reachable beliefs:
    with silent faults in the prior, "certain healthy" means certain the release looks
    healthy (silent keeps its prior share; see ``reachable_belief``), and "certain
    silent" can never be reached, so it is skipped.
    """
    bad = []
    healths = [h for h in range(3) if params.prior[h] > 0]
    for c in range(len(params.stages)):
        for h in healths:
            want = cm.PROGRESS if h == 0 else cm.ROLLBACK
            got = alphas.action(reachable_belief(params, c, np.eye(3)[h]))
            if got != want:
                bad.append(f"stage {c}: {cm.HEALTH[h]} -> {cm.ACTIONS[got]}")
    return {"vertex_failures": bad}


def action_margin(alphas, b: np.ndarray) -> tuple[int, float]:
    """Greedy action and how much it beats the best alternative action at belief ``b``."""
    values = np.full(3, -np.inf)
    for a in range(3):
        mask = alphas.actions == a
        if mask.any():
            values[a] = (alphas.alphas[mask] @ b).max()
    best = int(values.argmax())
    return best, float(values[best] - np.delete(values, best).max())


def reachable_belief(params, stage: int, visible) -> np.ndarray:
    """Belief with visible-health weights (healthy, regression, critical) on the reachable manifold.

    Silent faults emit healthy telemetry, so Bayes updates never change the ratio
    P(silent) / P(healthy): it stays at its prior value. Grids and rays must keep it,
    or they describe beliefs the policy can never visit.
    """
    tel = params.telemetry
    if len(params.prior) > 3 and params.prior[3] > 0:
        if tel.error_rate[3] != tel.error_rate[0] or tel.latency_increase[3] != tel.latency_increase[0]:
            raise ValueError("reachable_belief assumes silent faults emit exactly healthy telemetry")
        if params.prior[0] <= 0:
            raise ValueError("reachable_belief needs a healthy prior above zero")
    healthy, regression, critical = visible
    ratio = params.prior[3] / params.prior[0] if len(params.prior) > 3 and params.prior[3] > 0 else 0.0
    w = np.array([healthy, regression, critical, healthy * ratio], dtype=float)
    return cm.belief(params, stage, w / w.sum())


def check_rays(model, params, alphas, steps: int = 101, margin: float = 1e-3) -> dict:
    """Count action switches along rays from healthy-looking toward bad beliefs (<= 2 expected).

    Rays run on the reachable manifold (see ``reachable_belief``). Beliefs where the
    chosen action beats the runner-up by less than ``margin`` are near-ties (within
    solver precision) and are skipped; switches among them are not a structural
    property of the policy. Both counts are reported.
    """
    worst, worst_raw = 0, 0
    healthy = np.array([1.0, 0.0, 0.0])
    targets = [np.array([0.0, 1.0, 0.0]), np.array([0.0, 0.0, 1.0]), np.array([0.0, 0.73, 0.27])]
    for c in range(len(params.stages)):
        for target in targets:
            decided = [action_margin(alphas, reachable_belief(params, c, (1 - t) * healthy + t * target))
                       for t in np.linspace(0, 1, steps)]
            raw = [a for a, _ in decided]
            clear = [a for a, m in decided if m >= margin]
            worst_raw = max(worst_raw, int(np.sum(np.diff(raw) != 0)))
            worst = max(worst, int(np.sum(np.diff(clear) != 0)) if len(clear) > 1 else 0)
    return {"max_action_switches_on_rays": worst, "max_action_switches_incl_near_ties": worst_raw}


def disagreement(model, params, alphas, theta: float) -> dict:
    """Share of simplex beliefs (per stage) where SARSOP and the tuned B7 choose differently."""
    grid = simplex_grid(30)
    out = {}
    for c in range(len(params.stages)):
        diff = 0
        for v in grid:
            b = reachable_belief(params, c, v)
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
        actions = np.array([alphas.action(reachable_belief(params, c, v)) for v in grid])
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
    fig.suptitle("SARSOP policy over reachable beliefs at each stage (silent:healthy at its prior ratio)",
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


def run_scenario(
    params: cm.CanaryParams,
    label: dict,
    n_tune: int,
    n_eval: int,
    figures: dict[str, Path] | None = None,
    sarsop_timeout: float = 300.0,
) -> tuple[list[dict], dict]:
    """Solve one scenario, check the solution, tune baselines on SEED_TUNE and report on SEED_EVAL.

    ``label`` (e.g. {"p_bad": 0.15, "requests": 3e4}) is copied into every row and the
    checks. ``figures`` maps "policy_maps" / "belief_traces" to output paths.
    """
    model = cm.canary_pomdp(params)
    t0 = time.perf_counter()
    result = sarsop.solve(model, precision=1e-4, timeout=sarsop_timeout)
    q, f, lo = qmdp(model), fib(model), baws(model)
    b0 = model.b0
    checks = {
        **label, "sarsop_lower": result.lower,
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
        rows.append({**label, "policy": name,
                     **sim.summarise(eps, params.prior),
                     "sarsop_minus_policy": diff, "se_paired": se})

    sarsop_summary = rows[0]
    checks["sarsop_telemetry_return"] = sarsop_summary["return"]
    checks["sarsop_telemetry_se"] = sarsop_summary["return_se"]
    checks.update(check_vertices(model, params, result.policy))
    # Near-tie margin scaled to the solver's certified gap at b0, never below 1e-4.
    checks.update(check_rays(model, params, result.policy, margin=max(5 * result.gap, 1e-4)))
    if checks["vertex_failures"]:
        failures.append(f"vertex test: {checks['vertex_failures']}")
    if checks["max_action_switches_on_rays"] > 2:
        failures.append(f"non-monotone policy: {checks['max_action_switches_on_rays']} switches on a ray")
    b7 = tuned["B7 belief-threshold"]
    checks.update(disagreement(model, params, result.policy, b7.theta))
    checks["sarsop_holds"] = {f"{h}_mean_holds": sarsop_summary.get(f"{h}_mean_holds")
                              for h in cm.HEALTH if f"{h}_mean_holds" in sarsop_summary}
    # QMDP and FIB are bounds, not candidate policies: they can wait forever for information
    # they assume will arrive (the toy's over-holding). Report that, but check the others.
    def truncated(r):
        return max(r.get(f"{h}_truncated_rate", 0.0) for h in cm.HEALTH)

    checks["bound_policies_truncated"] = {r["policy"]: truncated(r) for r in rows if r["policy"] in ("QMDP", "FIB")}
    checks["truncated_rate_max"] = max(truncated(r) for r in rows if r["policy"] not in ("QMDP", "FIB"))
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

    if figures:
        policy_maps(model, params, result.policy, figures["policy_maps"])
        belief_traces(model, params, result.policy, figures["belief_traces"])
    return rows, checks




def run_scenarios(jobs: list[dict], workers: int | None = None) -> Iterator[tuple[dict, list[dict], dict]]:
    """Run :func:`run_scenario` for each job, in parallel processes, yielding as each finishes.

    Each job is a dict of ``run_scenario`` keyword arguments; it is yielded back with
    that scenario's (rows, checks). Scenarios share nothing: every episode is seeded by
    (seed, health, episode, stage, visit) and every SARSOP run has its own temporary
    directory, so the evaluation does not depend on ``workers`` or completion order.
    SARSOP's time limit is wall-clock, though: a solve that hits it under heavy CPU
    contention can stop at a different policy than it would alone. The default
    therefore uses one worker per physical core (half the logical CPUs), and every
    result records whether SARSOP converged. ``workers=1`` runs in this process, in
    job order.
    """
    workers = min(len(jobs), workers or max(1, (os.cpu_count() or 2) // 2))
    if workers <= 1:
        for job in jobs:
            yield job, *run_scenario(**job)
        return
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(run_scenario, **job): job for job in jobs}
        for future in as_completed(futures):
            yield futures[future], *future.result()
