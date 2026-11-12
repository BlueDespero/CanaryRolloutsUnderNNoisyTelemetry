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
from collections.abc import Callable, Iterator
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mpltern  # noqa: F401  (registers the "ternary" projection)
import numpy as np

from canary import simulate as sim
from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import AlphaVectorPolicy, BeliefThreshold, FixedSchedule, FlaggerThreshold, SprtPolicy, p_bad
from canary.solvers import sarsop
from canary.solvers.baws import baws
from canary.solvers.fib import fib
from canary.solvers.qmdp import qmdp
from canary.static_policies import ArgoStatic, CodeDeployAlarm, FlaggerStatic, KayentaScore, SloBurnRate

SEED_TUNE, SEED_EVAL = 1001, 2002
REL_GAP = 1e-3  # SARSOP counts as converged when (upper - lower) / |lower| is at most this
ACTION_COLORS = {"progress": "#eda100", "hold": "#e87ba4", "rollback": "#008300"}
INK = "#1f1f1e"


@dataclass(frozen=True)
class Knob:
    """One tuning dimension. An edge is "open" if a value beyond it is meaningful.

    Closed edges are natural limits (e.g. at least 1 failed check, a failure limit of 0),
    so a tuned choice there is not a sign of an under-sized grid.
    """

    values: tuple
    open_low: bool = True
    open_high: bool = True


@dataclass(frozen=True)
class Family:
    make: Callable[..., object]  # keyword arguments = knob names, plus name=
    knobs: dict[str, Knob]
    label: Callable[..., str]  # the configuration's display name


# Industry static-threshold gates (src/canary/static_policies.py) judge raw telemetry;
# B0, B1 and B7 use the symbols or the belief. Ranges were widened in iteration 3 after
# the tuned Flagger gate chose the strictest success threshold offered.
GRID: dict[str, Family] = {
    "B0 fixed-schedule": Family(
        FixedSchedule, {"windows": Knob((1, 2, 3), open_low=False)},
        lambda windows: f"B0 fixed-schedule (bake {windows})"),
    "B1 flagger": Family(
        FlaggerThreshold,
        {"passes": Knob((1, 2, 3, 5), open_low=False), "failures": Knob((1, 2, 3, 5, 10, 20), open_low=False)},
        lambda passes, failures: f"B1 flagger (k={passes}, N={failures})"),
    "B6 SPRT": Family(
        SprtPolicy,
        {"alpha": Knob((1e-5, 1e-4, 0.001, 0.01, 0.05, 0.1, 0.2)), "beta": Knob((0.05, 0.2, 0.5, 0.8, 0.95), open_high=False)},
        lambda alpha, beta: f"B6 SPRT (alpha={alpha}, beta={beta})"),
    "B7 belief-threshold": Family(
        BeliefThreshold, {"theta": Knob((0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 0.95))},
        lambda theta: f"B7 belief-threshold (theta={theta})"),
    "Flagger static": Family(
        FlaggerStatic,
        {"min_success": Knob((0.99, 0.995, 0.999, 0.9995, 0.9999)),
         "max_latency_ratio": Knob((1.05, 1.1, 1.25, 1.5, 2.0, 3.0)),
         "threshold": Knob((1, 2, 5, 10, 20, 50), open_low=False)},
        lambda min_success, max_latency_ratio, threshold:
            f"Flagger static (success>={min_success}, latency<={max_latency_ratio}x, threshold {threshold})"),
    "Argo static": Family(
        ArgoStatic,
        {"min_success": Knob((0.95, 0.99, 0.995, 0.999, 0.9995)), "failure_limit": Knob((0, 1, 3, 5, 10, 20), open_low=False)},
        lambda min_success, failure_limit: f"Argo static (success>={min_success}, failureLimit {failure_limit})"),
    "CodeDeploy alarm": Family(
        CodeDeployAlarm,
        {"bake_windows": Knob((1, 2, 3), open_low=False),
         "max_error_rate": Knob((0.0015, 0.002, 0.003, 0.005, 0.01)),
         "max_latency_ratio": Knob((1.05, 1.1, 1.25, 1.5, 2.0, 3.0))},
        lambda bake_windows, max_error_rate, max_latency_ratio:
            f"CodeDeploy alarm (bake {bake_windows}, errors>{max_error_rate}, latency>{max_latency_ratio}x)"),
    "SLO burn rate": Family(
        lambda slo, burn, name: SloBurnRate(slo=slo, rollback_burn=burn[0], hold_burn=burn[1], name=name),
        {"slo": Knob((0.995, 0.999, 0.9995, 0.9999)),
         # (rollback, hold) burn multiples, least to most sensitive.
         "burn": Knob(((28.8, 12.0), (14.4, 6.0), (6.0, 3.0), (3.0, 1.5), (2.0, 1.0)))},
        lambda slo, burn: f"SLO burn rate (SLO {slo}, rollback {burn[0]}x, hold {burn[1]}x)"),
    # Scores are 0, 50 or 100 with two metrics, so these three are the distinct behaviours:
    # roll back on any High; roll back only if both High (else hold); progress unless both High.
    "Kayenta score": Family(
        lambda rule, name: KayentaScore(fail_below=rule[0], pass_at=rule[1], name=name),
        {"rule": Knob(((75.0, 95.0), (25.0, 95.0), (25.0, 50.0)), open_low=False, open_high=False)},
        lambda rule: f"Kayenta score (fail<{rule[0]}, pass>={rule[1]})"),
}


def configurations(fam: Family):
    """Every (knob settings, policy) in a family's grid."""
    names = list(fam.knobs)
    for combo in itertools.product(*(fam.knobs[k].values for k in names)):
        setting = dict(zip(names, combo))
        yield setting, fam.make(**setting, name=fam.label(**setting))


def baseline_grid():
    for fam in GRID.values():
        for _, pol in configurations(fam):
            yield pol


def family(name: str) -> str:
    return name.split(" (")[0]


def tune(model, params, n: int, seed: int = SEED_TUNE) -> tuple[dict[str, object], dict[str, list[str]]]:
    """Best configuration of each baseline family on ``seed``'s episodes.

    Returns the tuned policies and, per family, the knobs whose chosen value sits on
    an open edge of the grid (the grid may be too small there).
    """
    tuned, edges = {}, {}
    for fam_name, fam in GRID.items():
        best_value, best = -np.inf, None
        for setting, pol in configurations(fam):
            value = sim.summarise(sim.run(model, params, pol, n, seed), params.prior)["return"]
            if value > best_value:
                best_value, best = value, (setting, pol)
        setting, tuned[fam_name] = best
        at_edge = []
        for k, knob in fam.knobs.items():
            if knob.open_low and setting[k] == knob.values[0]:
                at_edge.append(f"{k}={setting[k]} (lowest offered)")
            if knob.open_high and setting[k] == knob.values[-1]:
                at_edge.append(f"{k}={setting[k]} (highest offered)")
        if at_edge:
            edges[fam_name] = at_edge
    return tuned, edges


def defaults() -> list:
    """Documented tool defaults, reported alongside the tuned versions."""
    return [
        FlaggerThreshold(passes=1, failures=10, name="B1 flagger default (k=1, N=10)"),
        SprtPolicy(name="B6 SPRT default (alpha=0.05, beta=0.2)"),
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
    oracle: bool = False,
) -> tuple[list[dict], dict]:
    """Solve one scenario, check the solution, tune baselines on SEED_TUNE and report on SEED_EVAL.

    ``label`` (e.g. {"p_bad": 0.15, "requests": 3e4}) is copied into every row and the
    checks. ``figures`` maps "policy_maps" / "belief_traces" to output paths.

    A SARSOP policy that misses the relative-gap target is still evaluated (with a
    warning): it is a valid policy that may be slightly worse than optimal, so any
    shortfall counts against SARSOP. ``oracle=True`` also re-tunes every baseline on
    the evaluation episodes themselves (in-sample, deliberately favouring the
    baselines) and reports those rows with the suffix " [oracle-tuned]".
    """
    model = cm.canary_pomdp(params)
    t0 = time.perf_counter()
    result = sarsop.solve(model, precision=1e-4, timeout=sarsop_timeout)
    if result.converged and result.relative_gap > REL_GAP:
        # SARSOP met its absolute target, but the value is small: re-solve to a relative one.
        result = sarsop.solve(model, precision=0.5 * REL_GAP * abs(result.lower), timeout=sarsop_timeout)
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
    failures, warnings = [], []
    if not checks["bounds_ordered"]:
        failures.append("bound ordering violated")
    if not result.converged or result.relative_gap > REL_GAP:
        warnings.append(f"SARSOP not converged (relative gap {result.relative_gap:.1e}); "
                        "its policy is evaluated anyway, so any shortfall counts against SARSOP")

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

    tuned, edges = tune(model, params, n_tune)
    checks["tuned_at_grid_edge"] = edges
    for fam, knobs in edges.items():
        warnings.append(f"{fam} tuned at the edge of its grid: {', '.join(knobs)}")
    oracle_tuned = {}
    if oracle:
        found, oracle_edges = tune(model, params, n_eval, seed=SEED_EVAL)
        checks["oracle_tuned_at_grid_edge"] = oracle_edges
        oracle_tuned = {fam: replace(pol, name=f"{pol.name} [oracle-tuned]") for fam, pol in found.items()}
    policies = [AlphaVectorPolicy(result.policy, name="SARSOP"),
                AlphaVectorPolicy(q, name="QMDP"), AlphaVectorPolicy(f, name="FIB"),
                *tuned.values(), *defaults(), *oracle_tuned.values()]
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
    honest = [r for r in rows if r["policy"] not in solvers and not r["policy"].endswith("[oracle-tuned]")]
    best_baseline = max(honest, key=lambda r: r["return"])
    checks["best_baseline"] = best_baseline["policy"]
    checks["sarsop_minus_best_baseline"] = best_baseline["sarsop_minus_policy"]
    checks["sarsop_minus_best_baseline_se"] = best_baseline["se_paired"]
    if oracle:
        best_oracle = max((r for r in rows if r["policy"].endswith("[oracle-tuned]")), key=lambda r: r["return"])
        checks["best_oracle_baseline"] = best_oracle["policy"]
        checks["sarsop_minus_best_oracle"] = best_oracle["sarsop_minus_policy"]
        checks["sarsop_minus_best_oracle_se"] = best_oracle["se_paired"]
    checks["failed_checks"] = failures
    checks["warnings"] = warnings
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
