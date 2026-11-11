"""Iteration 0 result: compare SARSOP, QMDP and FIB on the two-state toy canary.

Writes
  figures/toy_policy.png       value and chosen action vs P(bad)
  results/toy_thresholds.csv   P(bad) interval in which each solver picks each action
  results/toy_simulation.csv   Monte Carlo outcome rates of each policy from the prior

Usage: uv run python scripts/run_toy.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from canary import belief as bayes
from canary.models.toy import BAD, DONE, GOOD, HOLD, ROLLED_BACK, belief, toy_canary
from canary.solvers import sarsop
from canary.solvers.fib import fib
from canary.solvers.qmdp import qmdp

ROOT = Path(__file__).resolve().parent.parent
GRID = np.linspace(0.0, 1.0, 401)
SOLVER_COLORS = {"SARSOP": "#2a78d6", "QMDP": "#eb6834", "FIB": "#1baf7a"}  # categorical slots 1-3
ACTION_COLORS = {"progress": "#eda100", "hold": "#e87ba4", "rollback": "#008300"}  # slots 4-6
INK, MUTED = "#1f1f1e", "#6b6a63"


def action_intervals(name: str, actions: np.ndarray, labels: tuple[str, ...]) -> list[dict]:
    rows, start = [], 0
    for i in range(1, len(GRID) + 1):
        if i == len(GRID) or actions[i] != actions[start]:
            rows.append({"solver": name, "action": labels[actions[start]],
                         "p_bad_from": GRID[start], "p_bad_to": GRID[i - 1]})
            start = i
    return rows


def simulate(model, policy, n: int, seed: int, max_steps: int = 500) -> dict:
    """Roll the policy out from the prior; the same seed gives every policy the same releases."""
    rng = np.random.default_rng(seed)
    outcomes = {"ship_good": 0, "ship_bad": 0, "rollback_good": 0, "rollback_bad": 0, "truncated": 0}
    returns, holds = np.empty(n), np.empty(n)
    for i in range(n):
        s = rng.choice(2, p=model.b0[:2] / model.b0[:2].sum())
        obs_noise = rng.random(max_steps)
        b, total, k = model.b0.copy(), 0.0, 0
        for t in range(max_steps):
            a = policy.action(b)
            total += model.gamma**t * model.R[s, a]
            s_next = int(np.argmax(model.T[a, s]))  # deterministic transitions in the toy
            if s_next in (DONE, ROLLED_BACK):
                kind = "ship" if s_next == DONE else "rollback"
                outcomes[f"{kind}_{'good' if s == GOOD else 'bad'}"] += 1
                break
            o = int(obs_noise[t] < model.O[a, s_next, 1])
            b = bayes.update(model, b, a, o)
            k += a == HOLD
        else:
            outcomes["truncated"] += 1
        returns[i], holds[i] = total, k
    row = {k: v / n for k, v in outcomes.items()}
    row.update(mean_return=returns.mean(), se_return=returns.std(ddof=1) / np.sqrt(n),
               mean_holds=holds.mean())
    return row


def main() -> None:
    model = toy_canary()
    result = sarsop.solve(model, precision=1e-5, timeout=60)
    print(f"SARSOP bounds at b0: [{result.lower:.5f}, {result.upper:.5f}], "
          f"converged={result.converged}, {result.seconds:.2f}s")
    policies = {"SARSOP": result.policy, "QMDP": qmdp(model), "FIB": fib(model)}

    values = {n: np.array([p.value(belief(x)) for x in GRID]) for n, p in policies.items()}
    actions = {n: np.array([p.action(belief(x)) for x in GRID]) for n, p in policies.items()}

    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "figures").mkdir(exist_ok=True)
    thresholds = pd.DataFrame(
        [r for n in policies for r in action_intervals(n, actions[n], model.actions)]
    )
    thresholds.to_csv(ROOT / "results" / "toy_thresholds.csv", index=False, float_format="%.4f")
    print(thresholds.to_string(index=False))

    sims = pd.DataFrame([{"policy": n, **simulate(model, p, n=20_000, seed=228)}
                         for n, p in policies.items()])
    sims.to_csv(ROOT / "results" / "toy_simulation.csv", index=False, float_format="%.4f")
    print(sims.to_string(index=False))

    fig, (ax_v, ax_a) = plt.subplots(
        2, 1, figsize=(7, 5.2), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]}
    )
    same = np.allclose(values["QMDP"], values["FIB"])
    for n in ("SARSOP", "FIB", "QMDP"):  # QMDP last and dashed so it stays visible when equal to FIB
        label = "QMDP (identical to FIB here)" if n == "QMDP" and same else n
        ax_v.plot(GRID, values[n], color=SOLVER_COLORS[n], lw=2,
                  ls="--" if n == "QMDP" else "-", label=label)
    ax_v.set_ylabel("Value U(b)", color=INK)
    ax_v.set_title("Toy canary: value and chosen action vs belief that the release is bad",
                   color=INK, fontsize=11, loc="left")
    ax_v.legend(frameon=False, loc="upper right")
    ax_v.grid(axis="y", color="#e4e3dd", lw=0.8)

    for row, n in enumerate(policies):
        for r in thresholds[thresholds.solver == n].itertuples():
            ax_a.barh(row, r.p_bad_to - r.p_bad_from + GRID[1], left=r.p_bad_from, height=0.7,
                      color=ACTION_COLORS[r.action], edgecolor="white", linewidth=2)
            if r.p_bad_to - r.p_bad_from > 0.08:
                ax_a.text((r.p_bad_from + r.p_bad_to) / 2, row, r.action, ha="center",
                          va="center", fontsize=8, color=INK)
    ax_a.set_yticks(range(len(policies)), list(policies))
    ax_a.invert_yaxis()
    ax_a.set_xlabel("P(bad) before the decision", color=INK)
    ax_a.set_xlim(0, 1)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in ACTION_COLORS.values()]
    ax_a.legend(handles, list(ACTION_COLORS), frameon=False, ncol=3, fontsize=8,
                loc="upper center", bbox_to_anchor=(0.5, -0.45))
    for ax in (ax_v, ax_a):
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors=MUTED)
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "toy_policy.png", dpi=200)
    print(f"wrote {ROOT / 'figures' / 'toy_policy.png'}")


if __name__ == "__main__":
    main()
