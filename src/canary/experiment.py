"""Shared experiment machinery: solve a canary scenario, check it, compare with baselines.

Used by ``scripts/run_iter1.py``, ``run_iter2.py`` and ``run_iter3.py``. Baselines
are tuned on SEED_TUNE and reported on SEED_EVAL; every policy is evaluated on raw
simulated telemetry with common random numbers, and SARSOP is additionally checked
against its own computed value inside the planning model.

A scenario is solved and tuned once (:func:`solve_scenario`, a picklable
:class:`Solution`). :func:`run_scenario` evaluates it in its own world;
:func:`run_misspecified` evaluates it in a different true world (decision D28).
"""

from __future__ import annotations

import hashlib
import itertools
import os
import pickle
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
from canary.pomdp import TabularPOMDP
from canary.solvers import sarsop
from canary.solvers.alpha import AlphaVectors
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
         # 1.02 and 1.03 added after the no-drift scenario chose 1.05 (decision D40).
         "max_latency_ratio": Knob((1.02, 1.03, 1.05, 1.1, 1.25, 1.5, 2.0, 3.0)),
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
    """Every valid (knob settings, policy) in a family's grid.

    SPRT settings with alpha + beta >= 1 are skipped: their rollback limit is at or
    below 0, so they roll back before seeing any evidence (not a meaningful test).
    """
    names = list(fam.knobs)
    for combo in itertools.product(*(fam.knobs[k].values for k in names)):
        setting = dict(zip(names, combo))
        if "alpha" in setting and "beta" in setting and setting["alpha"] + setting["beta"] >= 1:
            continue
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


# Looser flag levels offered to SARSOP's alphabet (decision D35): with a "slight" level
# below the default flag (4 levels), or as the moved single flag (3 levels).
ALPHABET_ALPHAS = (0.05, 0.1, 0.2, 0.3, 0.4)
# Offered only with ADD_NEXT_LOOSER (D43), so that a line looser than the shortlist exists.
D43_EXTRA_ALPHAS = (0.5, 0.6)
ALPHABETS_PER_SHAPE = 2  # shortlisted by information per window, then picked by tuning return
# Plus, per shape, the next looser line than the shortlist's loosest (D43): in iteration 3
# the tuning often chose the looser shortlisted line, so the edge is tested directly.
ADD_NEXT_LOOSER = False  # D47: the headline uses iteration 3's protocol; True reproduces results/iter4 (D43)


def offered_alphas() -> tuple[float, ...]:
    """Flag levels the alphabet search may use: iteration 3's five, plus D43's two with ADD_NEXT_LOOSER."""
    return ALPHABET_ALPHAS + (D43_EXTRA_ALPHAS if ADD_NEXT_LOOSER else ())


def with_alphabet(params: cm.CanaryParams, flag_alphas) -> cm.CanaryParams:
    return replace(params, telemetry=replace(params.telemetry, flag_alphas=flag_alphas))


def mean_information(params: cm.CanaryParams) -> float:
    """I(H; O) of one window in bits, under the prior, averaged over the live stages."""
    prior = np.asarray(params.prior)
    return float(np.mean([obs.mutual_information(prior, obs.symbol_probabilities(params.telemetry, s))
                          for s in params.stages]))


def alphabet_candidates(params: cm.CanaryParams, per_shape: int = ALPHABETS_PER_SHAPE) -> list[dict]:
    """The default alphabet plus, for each shape, the ``per_shape`` most informative ones
    and (``ADD_NEXT_LOOSER``, D43) the next looser line than those.

    Shapes: "slight level" adds a looser flag below the default one (the default
    alphabet is a coarsening of it); "moved line" replaces the default flag by a looser
    one. Candidates are ranked by :func:`mean_information`, which needs no solving.
    """
    base = params.telemetry.alpha
    shapes = {"slight level": [(a, base) for a in offered_alphas() if a > base],
              "moved line": [(a,) for a in offered_alphas() if a != base]}
    out = [{"shape": "default", "flag_alphas": None, "information_bits": mean_information(params)}]
    for shape, options in shapes.items():
        scored = [(mean_information(with_alphabet(params, fa)), fa) for fa in options]
        scored.sort(key=lambda x: -x[0])
        picked = [fa for _, fa in scored[:per_shape]]
        if ADD_NEXT_LOOSER:
            loosest = max(fa[0] for fa in picked)
            looser = [fa for fa in options if fa[0] > loosest]
            if looser:
                picked.append(min(looser, key=lambda fa: fa[0]))  # the next looser line
        info = dict((fa, i) for i, fa in scored)
        out += [{"shape": shape, "flag_alphas": fa, "information_bits": info[fa]} for fa in picked]
    return out


def solve_sarsop(model: TabularPOMDP, timeout: float) -> sarsop.SarsopResult:
    result = sarsop.solve(model, precision=1e-4, timeout=timeout)
    if result.converged and result.relative_gap > REL_GAP:
        # SARSOP met its absolute target, but the value is small: re-solve to a relative one.
        result = sarsop.solve(model, precision=0.5 * REL_GAP * abs(result.lower), timeout=timeout)
    return result


@dataclass(frozen=True)
class Solution:
    """A scenario solved (SARSOP and the bounds) and its baselines tuned, in its own world.

    Built once by :func:`solve_scenario` and reused: :func:`run_scenario` evaluates it
    in its own world, :func:`run_misspecified` in any number of other true worlds.
    Every field pickles, so a Solution can be sent to worker processes.

    ``model`` is the scenario's model with the default 9-symbol alphabet: the baselines
    and ``fixed`` (SARSOP on that alphabet) use it. ``sarsop`` is SARSOP with the
    alphabet tuned on SEED_TUNE (decision D35), solved on ``sarsop_params`` /
    ``sarsop_model``; ``alphabets`` records every candidate. QMDP, FIB and BAWS are
    computed on ``sarsop_model``, so they bound the tuned SARSOP.
    """

    params: cm.CanaryParams
    model: TabularPOMDP
    sarsop: sarsop.SarsopResult
    qmdp: AlphaVectors
    fib: AlphaVectors
    baws: AlphaVectors
    tuned: dict[str, object]  # family -> best configuration on SEED_TUNE
    edges: dict[str, list[str]]  # family -> knobs tuned at an open grid edge
    n_tune: int
    seconds: float
    sarsop_params: cm.CanaryParams
    sarsop_model: TabularPOMDP
    fixed: sarsop.SarsopResult  # SARSOP on the default alphabet
    alphabets: tuple[dict, ...] = ()


def _solve_scenario_cached(params: cm.CanaryParams, n_tune: int, sarsop_timeout: float = 300.0,
                   tune_alphabet: bool = True, tune_baselines: bool = True) -> Solution:
    """Solve ``params`` with SARSOP, compute QMDP/FIB/BAWS and tune every baseline family.

    With ``tune_alphabet`` (decision D35), SARSOP is also solved for each alphabet of
    :func:`alphabet_candidates`; the one whose policy has the best return on SEED_TUNE
    (``n_tune`` episodes per health state, raw telemetry) is kept, as the baselines'
    settings are. Without it, SARSOP uses the default alphabet. ``tune_baselines=False``
    skips the baselines (e.g. SARSOP-only Pareto points; ``tuned`` is then empty). Solutions are cached on
    disk when ``CANARY_SOLUTION_CACHE`` is set (see :func:`_cache_path`).
    """
    if params.telemetry.flag_alphas is not None:
        raise ValueError("solve_scenario expects the default alphabet; it tunes SARSOP's itself")
    path = _cache_path(params, n_tune, sarsop_timeout, tune_alphabet, tune_baselines)
    if path is not None and path.exists():
        return pickle.loads(path.read_bytes())
    solution = _solve_scenario(params, n_tune, sarsop_timeout, tune_alphabet, tune_baselines)
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_bytes(pickle.dumps(solution))
        tmp.replace(path)  # atomic: parallel workers never read a half-written file
    return solution


def solve_scenario(*args, **kwargs) -> Solution:
    """:func:`_solve_scenario_cached`; with ``CANARY_SYMBOLS=9`` (decision D90) SARSOP is its 9-symbol-set policy.

    The real-data replays read ``sarsop``, ``sarsop_params`` and ``sarsop_model``; under the switch
    they get the policy solved on the default alphabet (``fixed``), the alphabet the rules read, so
    every comparison is like for like. The bounds (QMDP, FIB, BAWS) are left as solved.
    """
    solution = _solve_scenario_cached(*args, **kwargs)
    if os.environ.get("CANARY_SYMBOLS") == "9":
        solution = replace(solution, sarsop=solution.fixed, sarsop_params=solution.params,
                           sarsop_model=solution.model)
    return solution


# Bump when solving or tuning changes, so cached solutions from older code are not reused.
CACHE_VERSION = "iter4-v2"  # bumped for D43 and again for iteration 4 (D47, D48)


def _cache_path(params, n_tune, sarsop_timeout, tune_alphabet, tune_baselines=True) -> Path | None:
    """Where a solution is cached, if ``CANARY_SOLUTION_CACHE`` names a directory (opt-in).

    The key covers everything a solution depends on: the parameters, tuning size, SARSOP
    time limit, alphabet tuning, the offered alphabets and baseline grids, and
    :data:`CACHE_VERSION`. Reusing a solution keeps the sweep and the misspecification
    run on the very same SARSOP policies (SARSOP's wall-clock limit makes re-solves vary).
    """
    root = os.environ.get("CANARY_SOLUTION_CACHE")
    if not root:
        return None
    grids = {name: {k: knob.values for k, knob in fam.knobs.items()} for name, fam in GRID.items()}
    key = (CACHE_VERSION, params, n_tune, sarsop_timeout, tune_alphabet,
           offered_alphas(), ALPHABETS_PER_SHAPE, ADD_NEXT_LOOSER, grids)
    key = repr(key if tune_baselines else (*key, "no baselines"))
    return Path(root) / f"{hashlib.sha256(key.encode()).hexdigest()[:24]}.pkl"


def _solve_scenario(params, n_tune, sarsop_timeout, tune_alphabet, tune_baselines=True) -> Solution:
    t0 = time.perf_counter()
    model = cm.canary_pomdp(params)
    fixed = solve_sarsop(model, sarsop_timeout)
    chosen = (params, model, fixed)
    trials = []
    if tune_alphabet:
        best = -np.inf
        for cand in alphabet_candidates(params):
            p = with_alphabet(params, cand["flag_alphas"])
            m, r = (model, fixed) if cand["flag_alphas"] is None else (cm.canary_pomdp(p), None)
            r = r or solve_sarsop(m, sarsop_timeout)
            tuning = sim.summarise(sim.run(m, p, AlphaVectorPolicy(r.policy, name="SARSOP"), n_tune, SEED_TUNE),
                                   params.prior)
            trials.append({**cand, "n_symbols": p.telemetry.n_symbols, "sarsop_lower": r.lower,
                           "sarsop_upper": r.upper, "sarsop_relative_gap": r.relative_gap,
                           "sarsop_converged": r.converged, "sarsop_seconds": r.seconds,
                           "tuning_return": tuning["return"], "tuning_return_se": tuning["return_se"]})
            if tuning["return"] > best:
                best, chosen = tuning["return"], (p, m, r)
        for t in trials:
            t["chosen"] = t["flag_alphas"] == chosen[0].telemetry.flag_alphas
    sparams, smodel, result = chosen
    q, f, lo = qmdp(smodel), fib(smodel), baws(smodel)
    tuned, edges = tune(model, params, n_tune) if tune_baselines else ({}, {})
    return Solution(params=params, model=model, sarsop=result, qmdp=q, fib=f, baws=lo, tuned=tuned,
                    edges=edges, n_tune=n_tune, seconds=time.perf_counter() - t0,
                    sarsop_params=sparams, sarsop_model=smodel, fixed=fixed, alphabets=tuple(trials))


FIXED_SARSOP = "SARSOP [fixed 9 symbols]"  # SARSOP on the default alphabet, reported beside the tuned one
SOLVERS = ("SARSOP", FIXED_SARSOP, "QMDP", "FIB")


def summary_rows(runs: dict[str, list[sim.Episode]], prior, label: dict, reference: str = "SARSOP") -> list[dict]:
    """One row per policy: its summary under ``prior`` and its paired difference from ``reference``."""
    rows = []
    for name, eps in runs.items():
        diff, se = sim.paired_difference(runs[reference], eps, prior)
        rows.append({**label, "policy": name, **sim.summarise(eps, prior),
                     "sarsop_minus_policy": diff, "se_paired": se})
    return rows


def _truncated(row: dict) -> float:
    return max(row.get(f"{h}_truncated_rate", 0.0) for h in cm.HEALTH)


def run_scenario(
    params: cm.CanaryParams,
    label: dict,
    n_tune: int,
    n_eval: int,
    figures: dict[str, Path] | None = None,
    sarsop_timeout: float = 300.0,
    oracle: bool = False,
    solution: Solution | None = None,
    tune_alphabet: bool = True,
) -> tuple[list[dict], dict]:
    """Solve one scenario, check the solution, tune baselines on SEED_TUNE and report on SEED_EVAL.

    ``label`` (e.g. {"p_bad": 0.15, "requests": 3e4}) is copied into every row and the
    checks. ``figures`` maps "policy_maps" / "belief_traces" to output paths.
    ``solution`` (from :func:`solve_scenario` for the same ``params``) skips solving
    and tuning; ``n_tune``, ``sarsop_timeout`` and ``tune_alphabet`` are then ignored.
    "SARSOP" is SARSOP with its alphabet tuned on SEED_TUNE (decision D35) unless
    ``tune_alphabet`` is False; "SARSOP [fixed 9 symbols]" is always reported beside it.

    A SARSOP policy that misses the relative-gap target is still evaluated (with a
    warning): it is a valid policy that may be slightly worse than optimal, so any
    shortfall counts against SARSOP. ``oracle=True`` also re-tunes every baseline on
    the evaluation episodes themselves (in-sample, deliberately favouring the
    baselines) and reports those rows with the suffix " [oracle-tuned]".
    """
    t0 = time.perf_counter()
    if solution is None:
        solution = solve_scenario(params, n_tune, sarsop_timeout, tune_alphabet)
    elif solution.params != params:
        raise ValueError("the solution was computed for different parameters")
    else:
        t0 -= solution.seconds  # report the time it took to solve and tune as well
    model, result, tuned, edges = solution.model, solution.sarsop, solution.tuned, solution.edges
    smodel, sparams, fixed = solution.sarsop_model, solution.sarsop_params, solution.fixed
    q, f, lo = solution.qmdp, solution.fib, solution.baws
    b0 = smodel.b0
    checks = {
        **label, "sarsop_alphabet": sparams.telemetry.alphas, "sarsop_n_symbols": sparams.telemetry.n_symbols,
        "alphabet_candidates": list(solution.alphabets),
        "fixed_sarsop_lower": fixed.lower, "fixed_sarsop_upper": fixed.upper,
        "fixed_sarsop_relative_gap": fixed.relative_gap, "fixed_sarsop_converged": fixed.converged,
        "sarsop_lower": result.lower,
        "sarsop_upper": result.upper, "sarsop_relative_gap": result.relative_gap,
        "sarsop_converged": result.converged, "sarsop_seconds": result.seconds,
        "fib": f.value(b0), "qmdp": q.value(b0), "baws": lo.value(b0),
        "observation_information_bits": {
            f"{s:.0%}": obs.mutual_information(np.asarray(params.prior),
                                                obs.symbol_probabilities(sparams.telemetry, s))
            for s in params.stages
        },
        "fixed_observation_information_bits": {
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
    if fixed is not result and (not fixed.converged or fixed.relative_gap > REL_GAP):
        warnings.append(f"fixed-alphabet SARSOP not converged (relative gap {fixed.relative_gap:.1e})")
    chosen = [a for a in solution.alphabets if a.get("chosen")]
    if chosen and chosen[0]["flag_alphas"] is not None and chosen[0]["flag_alphas"][0] in (
            max(offered_alphas()), min(offered_alphas())):
        warnings.append(f"SARSOP's alphabet tuned at the edge of the offered alphas: {chosen[0]['flag_alphas']}")

    # Solver check: inside its own model, the policy's Monte Carlo return must match its value.
    own = sim.run(smodel, sparams, AlphaVectorPolicy(result.policy, name="SARSOP"), n_eval, SEED_EVAL,
                  observations="model")
    own_summary = sim.summarise(own, params.prior)
    checks["sarsop_mc_return_model"] = own_summary["return"]
    checks["sarsop_mc_se_model"] = own_summary["return_se"]
    checks["mc_matches_bound"] = bool(abs(own_summary["return"] - result.lower)
                                      <= 1.96 * own_summary["return_se"] + 1e-3)
    if not checks["mc_matches_bound"]:
        failures.append("Monte Carlo return does not match SARSOP value")

    checks["tuned_at_grid_edge"] = edges
    for fam, knobs in edges.items():
        warnings.append(f"{fam} tuned at the edge of its grid: {', '.join(knobs)}")
    oracle_tuned = {}
    if oracle:
        found, oracle_edges = tune(model, params, n_eval, seed=SEED_EVAL)
        checks["oracle_tuned_at_grid_edge"] = oracle_edges
        oracle_tuned = {fam: replace(pol, name=f"{pol.name} [oracle-tuned]") for fam, pol in found.items()}
    # SARSOP and the bounds believe in the tuned alphabet; the rest use the default one.
    # The raw telemetry does not depend on the alphabet, so all runs stay paired.
    own_alphabet = [AlphaVectorPolicy(result.policy, name="SARSOP"),
                    AlphaVectorPolicy(q, name="QMDP"), AlphaVectorPolicy(f, name="FIB")]
    policies = [AlphaVectorPolicy(fixed.policy, name=FIXED_SARSOP),
                *tuned.values(), *defaults(), *oracle_tuned.values()]
    runs = {pol.name: sim.run(smodel, sparams, pol, n_eval, SEED_EVAL) for pol in own_alphabet}
    runs.update({pol.name: sim.run(model, params, pol, n_eval, SEED_EVAL) for pol in policies})
    rows = summary_rows(runs, params.prior, label)

    sarsop_summary = rows[0]
    fixed_row = next(r for r in rows if r["policy"] == FIXED_SARSOP)
    checks["tuned_minus_fixed_sarsop"] = fixed_row["sarsop_minus_policy"]  # SARSOP (tuned) minus fixed
    checks["tuned_minus_fixed_sarsop_se"] = fixed_row["se_paired"]
    checks["sarsop_telemetry_return"] = sarsop_summary["return"]
    checks["sarsop_telemetry_se"] = sarsop_summary["return_se"]
    checks.update(check_vertices(smodel, sparams, result.policy))
    # Near-tie margin scaled to the solver's certified gap at b0, never below 1e-4.
    checks.update(check_rays(smodel, sparams, result.policy, margin=max(5 * result.gap, 1e-4)))
    if checks["vertex_failures"]:
        failures.append(f"vertex test: {checks['vertex_failures']}")
    if checks["max_action_switches_on_rays"] > 2:
        failures.append(f"non-monotone policy: {checks['max_action_switches_on_rays']} switches on a ray")
    b7 = tuned["B7 belief-threshold"]
    checks.update(disagreement(smodel, sparams, result.policy, b7.theta))
    checks["sarsop_holds"] = {f"{h}_mean_holds": sarsop_summary.get(f"{h}_mean_holds")
                              for h in cm.HEALTH if f"{h}_mean_holds" in sarsop_summary}
    # QMDP and FIB are bounds, not candidate policies: they can wait forever for information
    # they assume will arrive (the toy's over-holding). Report that, but check the others.
    checks["bound_policies_truncated"] = {r["policy"]: _truncated(r) for r in rows if r["policy"] in ("QMDP", "FIB")}
    checks["truncated_rate_max"] = max(_truncated(r) for r in rows if r["policy"] not in ("QMDP", "FIB"))
    if checks["truncated_rate_max"] > 0:
        failures.append(f"episodes truncated (rate {checks['truncated_rate_max']:.3f})")
    checks["tuned_baselines"] = {fam: pol.name for fam, pol in tuned.items()}
    honest = [r for r in rows if r["policy"] not in SOLVERS and not r["policy"].endswith("[oracle-tuned]")]
    best_baseline = max(honest, key=lambda r: r["return"])
    checks["best_baseline"] = best_baseline["policy"]
    checks["sarsop_minus_best_baseline"] = best_baseline["sarsop_minus_policy"]
    checks["sarsop_minus_best_baseline_se"] = best_baseline["se_paired"]
    checks.update(like_for_like(runs, honest, params.prior))
    if oracle:
        best_oracle = max((r for r in rows if r["policy"].endswith("[oracle-tuned]")), key=lambda r: r["return"])
        checks["best_oracle_baseline"] = best_oracle["policy"]
        checks["sarsop_minus_best_oracle"] = best_oracle["sarsop_minus_policy"]
        checks["sarsop_minus_best_oracle_se"] = best_oracle["se_paired"]
    checks["failed_checks"] = failures
    checks["warnings"] = warnings
    checks["seconds"] = time.perf_counter() - t0

    if figures:
        policy_maps(smodel, sparams, result.policy, figures["policy_maps"])
        belief_traces(smodel, sparams, result.policy, figures["belief_traces"])
    return rows, checks


def like_for_like(runs: dict[str, list], honest: list[dict], prior) -> dict:
    """SARSOP on the 9 default symbols minus the best rule on the same symbols (decision D88).

    The pre-registered margin compares SARSOP with its tuned alphabet against rules on the
    default one; this one gives both the same input. ``honest`` are the rule rows (tuned
    rules and documented defaults); the paired difference uses the same episodes.
    """
    best = max(honest, key=lambda r: r["return"])
    margin, se = sim.paired_difference(runs[FIXED_SARSOP], runs[best["policy"]], prior)
    return {"best_baseline_9": best["policy"], "fixed_minus_best_baseline": margin,
            "fixed_minus_best_baseline_se": se}


def solve_and_run(params: cm.CanaryParams, **kwargs) -> tuple[Solution, list[dict], dict]:
    """:func:`solve_scenario`, then :func:`run_scenario` on it; returns the solution as well.

    Keyword arguments are those of ``run_scenario``. Use it when the solution will be
    reused, e.g. as the assumed world of :func:`run_misspecified`.
    """
    solution = solve_scenario(params, kwargs["n_tune"], kwargs.get("sarsop_timeout", 300.0),
                              kwargs.get("tune_alphabet", True))
    rows, checks = run_scenario(params, solution=solution, **kwargs)
    return solution, rows, checks


def priced_like(world: cm.CanaryParams, assumed: cm.CanaryParams) -> cm.CanaryParams:
    """``world`` with its harm priced in ``assumed``'s cost unit (decision D36).

    A world whose critical bug differs would otherwise normalise its per-window harm
    by a different unit, and returns across worlds would not be comparable. A world
    that already uses the same unit is returned unchanged, so a world equal to the
    assumed one stays equal to it (and shares its solution).
    """
    if world.cost_unit == assumed.cost_unit:
        return world
    if world.reward_unit is None:
        return replace(world, reward_unit=assumed.cost_unit)
    raise ValueError(f"the world prices harm in {world.reward_unit}, the assumed world in {assumed.cost_unit}")


MATCHED_SARSOP = "SARSOP [re-solved]"  # SARSOP solved for the true world itself
MATCHED_FIXED = "SARSOP [fixed 9 symbols] [re-solved]"
MATCHED = " [re-tuned]"  # suffix of baselines re-tuned in the true world


def run_misspecified(
    solution: Solution,
    world: cm.CanaryParams,
    label: dict,
    n_eval: int,
    reference: Solution | None = None,
    bounds: bool = False,
) -> tuple[list[dict], dict]:
    """Evaluate policies prepared in their assumed world in a different true world (decision D28).

    ``solution`` is the assumed world's: SARSOP's policy and the baselines tuned there.
    Every policy believes and classifies as in the assumed world, while ``world``
    produces the telemetry, the rewards and the mix of releases (see
    :mod:`canary.simulate`); ``world`` is first priced in the assumed world's cost unit
    (:func:`priced_like`). Rows: SARSOP, QMDP and FIB if ``bounds``, the tuned
    baselines and the documented defaults, summarised with the true world's prior.
    ``sarsop_minus_policy`` is the paired difference from the assumed-world SARSOP;
    ``prepared_in`` says where a policy was solved or tuned.

    ``reference`` is the "if you had known the truth" version: the priced true world
    solved and tuned in itself (:func:`solve_scenario`). Its SARSOP ("SARSOP
    [re-solved]") and tuned baselines ("... [re-tuned]") run on the same episodes, and
    every SARSOP and tuned row gets ``regret``: matched minus misspecified return, with
    its paired standard error ``regret_se``.
    """
    t0 = time.perf_counter()
    assumed = solution.params
    world = priced_like(world, assumed)
    # SARSOP (and the bounds) believe and classify with its alphabet tuned in the assumed
    # world (D35); the fixed-alphabet SARSOP and the baselines with the default one.
    own_alphabet = [AlphaVectorPolicy(solution.sarsop.policy, name="SARSOP")]
    if bounds:
        own_alphabet += [AlphaVectorPolicy(solution.qmdp, name="QMDP"), AlphaVectorPolicy(solution.fib, name="FIB")]
    policies = [AlphaVectorPolicy(solution.fixed.policy, name=FIXED_SARSOP), *solution.tuned.values(), *defaults()]
    runs = {pol.name: sim.run(solution.sarsop_model, solution.sarsop_params, pol, n_eval, SEED_EVAL, world=world)
            for pol in own_alphabet}
    runs.update({pol.name: sim.run(solution.model, assumed, pol, n_eval, SEED_EVAL, world=world) for pol in policies})
    matched = {}  # misspecified policy name -> its matched counterpart's name
    if reference is not None:
        if reference.params != world:
            raise ValueError("the reference must be solved for the priced true world (see priced_like)")
        # Well specified: each believes, classifies and is scored in the true world, SARSOP
        # with the alphabet re-tuned there. The raw telemetry is the same in every run.
        counterparts = [("SARSOP", AlphaVectorPolicy(reference.sarsop.policy, name=MATCHED_SARSOP),
                         reference.sarsop_model, reference.sarsop_params),
                        (FIXED_SARSOP, AlphaVectorPolicy(reference.fixed.policy, name=MATCHED_FIXED),
                         reference.model, world)]
        counterparts += [(solution.tuned[fam].name, replace(pol, name=f"{pol.name}{MATCHED}"), reference.model, world)
                         for fam, pol in reference.tuned.items()]
        for prepared, pol, m, p in counterparts:
            runs[pol.name] = sim.run(m, p, pol, n_eval, SEED_EVAL)
            matched[prepared] = pol.name
    rows = summary_rows(runs, world.prior, label)
    tuned_names = {pol.name for pol in solution.tuned.values()}
    for row in rows:
        name = row["policy"]
        row["prepared_in"] = ("true world" if name in matched.values()
                              else "assumed world" if name in tuned_names or name in SOLVERS
                              else "documented default")
        row["regret"], row["regret_se"] = (sim.paired_difference(runs[matched[name]], runs[name], world.prior)
                                           if name in matched else (np.nan, np.nan))

    by_name = {r["policy"]: r for r in rows}
    s = solution.sarsop
    checks = {**label, "assumed_sarsop_alphabet": solution.sarsop_params.telemetry.alphas,
              "assumed_sarsop_lower": s.lower, "assumed_sarsop_relative_gap": s.relative_gap,
              "assumed_sarsop_converged": s.converged,
              "sarsop_return": by_name["SARSOP"]["return"], "sarsop_return_se": by_name["SARSOP"]["return_se"]}
    failures, warnings = [], []
    if not s.converged or s.relative_gap > REL_GAP:
        warnings.append(f"assumed-world SARSOP not converged (relative gap {s.relative_gap:.1e})")
    checks["truncated_rate_max"] = max(_truncated(r) for r in rows if r["policy"] not in ("QMDP", "FIB"))
    if checks["truncated_rate_max"] > 0:
        failures.append(f"episodes truncated (rate {checks['truncated_rate_max']:.3f})")
    honest = [r for r in rows if r["prepared_in"] != "true world" and r["policy"] not in SOLVERS]
    best = max(honest, key=lambda r: r["return"])
    checks["best_baseline"] = best["policy"]
    checks["sarsop_minus_best_baseline"] = best["sarsop_minus_policy"]
    checks["sarsop_minus_best_baseline_se"] = best["se_paired"]
    checks.update(like_for_like(runs, honest, world.prior))
    best_tuned = max((r for r in rows if r["policy"] in tuned_names), key=lambda r: r["return"])
    checks["best_tuned"] = best_tuned["policy"]
    checks["sarsop_minus_best_tuned"] = best_tuned["sarsop_minus_policy"]
    checks["sarsop_minus_best_tuned_se"] = best_tuned["se_paired"]
    if reference is not None:
        r = reference.sarsop
        checks.update({"matched_sarsop_lower": r.lower, "matched_sarsop_upper": r.upper,
                       "matched_sarsop_relative_gap": r.relative_gap, "matched_sarsop_converged": r.converged,
                       "matched_tuned_at_grid_edge": reference.edges})
        checks["regret_sarsop"] = by_name["SARSOP"]["regret"]
        checks["regret_sarsop_se"] = by_name["SARSOP"]["regret_se"]
        checks["regret_fixed_sarsop"] = by_name[FIXED_SARSOP]["regret"]
        checks["regret_fixed_sarsop_se"] = by_name[FIXED_SARSOP]["regret_se"]
        checks["matched_sarsop_alphabet"] = reference.sarsop_params.telemetry.alphas
        # The best tuned rule under each preparation: re-tuned minus prepared in the assumed world.
        retuned = max((x for x in rows if x["prepared_in"] == "true world"
                       and x["policy"] not in (MATCHED_SARSOP, MATCHED_FIXED)),
                      key=lambda x: x["return"])
        checks["best_retuned"] = retuned["policy"]
        checks["regret_best_tuned"], checks["regret_best_tuned_se"] = sim.paired_difference(
            runs[retuned["policy"]], runs[best_tuned["policy"]], world.prior)
        checks["matched_sarsop_minus_best_retuned"], checks["matched_sarsop_minus_best_retuned_se"] = (
            sim.paired_difference(runs[MATCHED_SARSOP], runs[retuned["policy"]], world.prior))
        if not r.converged or r.relative_gap > REL_GAP:
            warnings.append(f"re-solved SARSOP not converged (relative gap {r.relative_gap:.1e})")
    checks["failed_checks"] = failures
    checks["warnings"] = warnings
    checks["seconds"] = time.perf_counter() - t0
    return rows, checks


def default_workers() -> int:
    """One worker per physical core (half the logical CPUs); see :func:`run_scenarios`."""
    return max(1, (os.cpu_count() or 2) // 2)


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
    workers = min(len(jobs), workers or default_workers())
    if workers <= 1:
        for job in jobs:
            yield job, *run_scenario(**job)
        return
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(run_scenario, **job): job for job in jobs}
        for future in as_completed(futures):
            yield futures[future], *future.result()
