# Iteration 1 findings (12 Nov 2026; numbers refreshed 13 Nov)

Produced by `uv run python scripts/run_iter1.py`. Numbers were refreshed on 13 Nov after the simulator started drawing error counts by inverse CDF (aligned common random numbers); the conclusions did not change. Numbers: `results/iter1_table.csv`, `results/iter1_checks.json`; figures: `figures/iter1_policy_maps.png`, `figures/iter1_belief_traces.png`.

**Setup:**
- **Scenarios:** 9, combining P(bad) ∈ {0.02, 0.15, 0.25} with R ∈ {1e4, 3e4, 1e5} requests per window. The other parameters follow the justified table.
- **Baselines:** tuned on seed set A (300 episodes per health state), reported on seed set B (2,000 per health state) with common random numbers.
- **Evaluation:** reported numbers use **raw simulated telemetry** (Binomial errors and Normal latency, classified into symbols), not the planning model's floored observation table. The model-sampled run is used only to check SARSOP against its own computed value. This follows the iteration 1 code review; the first run of this file used model-sampled symbols, which favoured SARSOP.

## Correctness checks: pass, with one flagged warning

| Check | Result |
|---|---|
| Bound order BAWS ≤ SARSOP lower ≤ SARSOP upper ≤ FIB ≤ QMDP at b0 | Holds in 9/9 scenarios |
| SARSOP convergence | Relative gap 1.5e-4 to 5.5e-4, about 1 minute per scenario including evaluation |
| Monte Carlo return in SARSOP's own model vs its computed value | Within the 95% CI in 9/9 |
| Vertex test (certain healthy → progress, certain bad → rollback, every stage) | No failures |
| Episodes truncated at `max_steps` | 0 |
| Action switches along rays from healthy to bad | **Flagged:** 3 switches (more than the expected 2) in 1 scenario (P(bad) 0.15, R 1e4); with near-ties counted, also at R 3e4. Inspected in iteration 2: a near-tie hold band, where the action values differ by under 4e-4 |
| `.pomdpx` round trip, permutation invariance, Tiger values | Pass (test suite) |

## Early-warning result: the model is degenerate. It is not buggy; it is too easy and mis-costed

1. **Policies tie.** SARSOP's paired advantage over the best tuned baseline ranges from −0.0002 to +0.0021, on returns of 0.18–0.24.
   - **Significantly better** only at the lowest traffic (R = 1e4): +0.0021 ± 0.0009, +0.0019 ± 0.0004 and +0.0020 ± 0.0004 (about 1%).
   - **Tied** at R = 3e4.
   - **Tied or marginally worse** than the myopic belief threshold B7 at R = 1e5 (−0.0002 ± 0.0002 to +0.0001 ± 0.0003). The planning model's 1e-3 floor makes SARSOP more cautious than the real telemetry warrants.
   - **Best baseline:** B7 in 7 scenarios, Flagger-style B1 (k=1, N=3) in 2.
2. **QMDP is essentially optimal.** FIB − SARSOP ≤ 0.0016, and QMDP's simulated return equals SARSOP's within 0.0001. There is almost no value of information left to exploit.
3. **Almost nothing escapes.** SARSOP, QMDP and FIB roll back at least 99.75% of regressions, B1 at least 99.2% and B7 at least 95.8%; every one of them catches every critical. Detection at 25% is certain, so the only differences are a few steps of time cost.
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

## Addendum (12 Nov): industry static-threshold gates

These gates were added after the user asked for a comparison with industry-standard static thresholds. They threshold *raw* window metrics (`src/canary/static_policies.py`) and were rerun on the same 9 scenarios. Each is reported with its documented default and its best tuned configuration.

| Gate | SARSOP minus gate (return) | Regression escape | Notes |
|---|---|---|---|
Return differences for the defaults are for the main scenario (P(bad) 0.15, R 3e4); they grow with P(bad), from about +0.02 at 0.02 to about +0.2 at 0.25.

| Gate | SARSOP minus gate (return) | Regression escape | Notes |
|---|---|---|---|
| Flagger default (success ≥ 99%, threshold 10) | +0.11 | 100% | A 0.3% error regression never crosses 1% |
| Argo example (success ≥ 95%, failureLimit 3) | +0.13 | 100% | Also lets **40–46%** of 5%-error criticals ship |
| CodeDeploy alarm default (errors > 1%) | +0.11 | 98% | |
| SLO burn rate (14.4× / 6×) | +0.11 | 99.7% | |
| **Best tuned raw-metric gate** in each scenario | **+0.0067 to +0.0155** (95% CI ≤ ±0.0017), significant in 9/9 | ≈ 0, except at P(bad) 0.02, R 3e4, where the best gate (Argo, tuned) ships 92% because bad releases are rare | Pays with 1–2% false rollbacks or about 9 steps to ship instead of 5 |
| Kayenta-style score, best tuned (uses the statistical flags) | +0.0017 to +0.0032 | 0% | Near-tie, like B1 and B7 |

**Conclusion:** on this model, POMDP planning beats the fixed raw-metric thresholds production tools ship with, by about 50% against their defaults and 3–7% against the best-tuned versions. The near-ties are only with rules that already run a statistical test or a belief (B1, B7, Kayenta). The model is known to be optimistic (`results/realism_findings.md`), so iteration 2 repeats this comparison on the data-calibrated model.
