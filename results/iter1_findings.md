# Iteration 1 findings (12 Nov 2026)

Produced by `uv run python scripts/run_iter1.py`. Numbers: `results/iter1_table.csv`, `results/iter1_checks.json`; figures: `figures/iter1_policy_maps.png`, `figures/iter1_belief_traces.png`.

**Setup:**
- **Scenarios:** 9, combining P(bad) ∈ {0.02, 0.15, 0.25} with R ∈ {1e4, 3e4, 1e5} requests per window. The other parameters follow the justified table.
- **Baselines:** tuned on seed set A (300 episodes per health state), reported on seed set B (2,000 per health state) with common random numbers.
- **Evaluation:** reported numbers use **raw simulated telemetry** (Binomial errors and Normal latency, classified into symbols), not the planning model's floored observation table. The model-sampled run is used only to check SARSOP against its own computed value. This follows the iteration 1 code review; the first run of this file used model-sampled symbols, which favoured SARSOP.

## Correctness checks: pass, with one flagged warning

| Check | Result |
|---|---|
| Bound order BAWS ≤ SARSOP lower ≤ SARSOP upper ≤ FIB ≤ QMDP at b0 | Holds in 9/9 scenarios |
| SARSOP convergence | Relative gap 1.5e-4 to 5.5e-4, about 10 s per scenario including evaluation |
| Monte Carlo return in SARSOP's own model vs its computed value | Within the 95% CI in 9/9 |
| Vertex test (certain healthy → progress, certain bad → rollback, every stage) | No failures |
| Episodes truncated at `max_steps` | 0 |
| Action switches along rays from healthy to bad | **Flagged:** 3 switches (more than the expected 2) in 2 scenarios (P(bad) 0.15 with R 1e4 and 3e4). A mild non-monotonicity, to be inspected in iteration 2 |
| `.pomdpx` round trip, permutation invariance, Tiger values | Pass (test suite) |

## Early-warning result: the model is degenerate. It is not buggy; it is too easy and mis-costed

1. **Policies tie.** SARSOP's paired advantage over the best tuned baseline ranges from −0.0003 to +0.0029, on returns of 0.18–0.24.
   - **Significantly better** only at the lowest traffic (R = 1e4): +0.0027 ± 0.0005 and +0.0029 ± 0.0006 (about 1.5%), plus +0.0008 at P(bad) 0.02.
   - **Tied** at R = 3e4.
   - **Slightly worse** than the myopic belief threshold B7 at R = 1e5 (−0.0002 to −0.0003). The planning model's 1e-3 floor makes SARSOP more cautious than the real telemetry warrants.
   - **Best baseline:** B7 in 7 scenarios, Flagger-style B1 (k=1, N=3) in 2.
2. **QMDP is essentially optimal.** FIB − SARSOP ≤ 0.0017, and QMDP's simulated return equals SARSOP's within 0.0001. There is almost no value of information left to exploit.
3. **Nothing escapes.** Every policy except the fixed schedule rolls back 100% of regressions and criticals. Detection at 25% is certain, so the only differences are a few steps of time cost.
4. **"Hold" is used, but only as a cheap confirmation.** SARSOP holds about 0.4–1.2 windows per regression release and almost never on healthy ones.
5. **The policy keeps canarying near-certain regressions at low stages.** `figures/iter1_policy_maps.png` shows SARSOP progressing at 1–5% even at P(regression) ≈ 0.97. Under the current reward that is rational:
   - a regression costs 0.0034 × share per step, which is negligible below 25%;
   - rolling back has no upside beyond forfeiting the small chance of +0.25.
   No operator would do this. It means the reward is missing a cost of *keeping* a suspected-bad release in flight.

### Why (inference)

- **Critical bugs are always caught in the first window,** at every stage and traffic level.
- **Regression detection is certain at 25% or above.** Exposure below that is two orders of magnitude cheaper than reaching 100%.
- **The rollout therefore becomes a screening funnel:** walk up the stages and stop at the first alarm. Every reasonable rule does this, so they all tie.
- **This matches the risks flagged in `reports/Canary POMDP parameters and risks.md`:** degeneration into a per-stage test, and "critical is trivial".

## Correction to the research

QMDP does **not** "never hold". On the toy it over-holds; on the 21-state model it is near-optimal, because progressing also yields an observation.

## Options before Iteration 2

These decisions belong to the user and to course staff. They are logged in `docs/staff-questions.md`.

| Option | What it changes | Expected effect |
|---|---|---|
| A. Latent-onset or load-dependent faults (a hidden "dormant → manifest" phase, or effects that grow with stage) | Hidden dynamics, about 30 states | Early silence stops being conclusive, so hold and slow ramps gain value. This is the strongest fix, and the research's main recommendation |
| B. Low-observability regressions (14–45% of real incidents are missed by monitors) | Effect near zero on metrics for a fraction of bad releases | Escapes become possible and policies differ in risk. The paper must say no policy can catch these |
| C. Cost of in-flight suspicion: a per-step cost while a bad release is deployed (engineer attention, blocked pipeline), or a reward for early rollback | Reward only | Removes the "keep canarying a 97%-bad release" behaviour |
| D. Harder detection: R = 1e4 with σ_log 1.5, or smaller regression effects (×2, +5%) | Parameters only | Partial: R = 1e4 already gives the largest SARSOP edge, still only about 1% |
| E. Velocity pressure: a larger time cost, or a deadline (finite horizon) | Reward only | Rewards faster ramps, so the trade-off becomes speed vs safety, as in the proposal |

**Recommendation:** A plus C as the core of Iteration 2, with D as the sweep axis. Keep B for the robustness evaluation. All five keep the stack and the test harness; only the model and the parameters change.
