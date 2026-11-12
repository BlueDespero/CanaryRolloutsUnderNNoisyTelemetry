# Iteration 2 findings (13 Nov 2026)

Produced by `uv run python scripts/run_iter2.py --timeout 1800`. Numbers: `results/iter2_table.csv`, `results/iter2_checks.json`; figures: `figures/iter2_policy_maps.png`, `figures/iter2_belief_traces.png`.

**Question:** does SARSOP beat tuned industry static thresholds and the simpler belief/statistical rules once the simulator includes what the public data shows (`results/realism_findings.md`)?

**Setup:**
- **Main scenario:** P(bad) 0.15, of which 30% silent (no visible effect); window latency drift τ 0.10; per-window error-rate variation (log-sd) 0.5; in-flight cost 0.005 per step; R = 3e4 requests per window. Sources are in the docstring of `scripts/run_iter2.py`.
- **Sweeps:** each knob varied one at a time around the main scenario (13 scenarios).
- **Evaluation:**
  - 1,500 episodes per true health state, prior-weighted, on raw simulated telemetry with common random numbers;
  - baselines tuned on 200 episodes per health state from a separate seed;
  - ± is a 95% paired confidence interval.

## Results

| Varied | Value | SARSOP return | Best tuned baseline | SARSOP gain over it | Gain over best tuned raw-metric gate | SARSOP: regressions shipped / healthy rolled back | SARSOP holds per healthy rollout |
|---|---|---|---|---|---|---|---|
| main | — | 0.148 | Flagger static | +0.0068 ± 0.0016 | +0.0068 ± 0.0016 | 4.3% / 0.3% | 1.8 |
| drift | 0 | 0.157 | B7 belief threshold | +0.0006 ± 0.0008 | +0.0153 ± 0.0013 | 0.0% / 0.0% | 0.0 |
| drift | 0.05 | 0.150 | Flagger static | +0.0080 ± 0.0015 | +0.0080 ± 0.0015 | 3.0% / 0.3% | 1.7 |
| drift | 0.18 | 0.148 | Flagger static | +0.0073 ± 0.0018 | +0.0073 ± 0.0018 | 4.3% / 0.4% | 1.8 |
| error variation | 0 | 0.157 | B7 belief threshold | +0.0010 ± 0.0004 | +0.0151 ± 0.0015 | 0.0% / 0.1% | 0.0 |
| error variation | 1.0 | — | not evaluated: SARSOP gap 3.7% after 30 min | | | | |
| error variation | 1.5 | — | not evaluated: SARSOP gap 2.6% after 30 min | | | | |
| silent share | 0 | 0.191 | Flagger static | +0.0084 ± 0.0017 | +0.0084 ± 0.0017 | 2.1% / 0.4% | 2.8 |
| silent share | 0.7 | — | not evaluated: relative gap 0.104% (limit 0.1%) | | | | |
| in-flight cost | 0 | 0.152 | Flagger static | +0.0026 ± 0.0015 | +0.0026 ± 0.0015 | 4.1% / 0.1% | 1.9 |
| in-flight cost | 0.02 | 0.138 | B7 belief threshold | +0.0106 ± 0.0032 | +0.0199 ± 0.0018 | 4.5% / 0.8% | 1.6 |
| requests R | 1e4 | 0.144 | Flagger static | +0.0090 ± 0.0017 | +0.0090 ± 0.0017 | 6.7% / 0.3% | 3.0 |
| requests R | 1e5 | 0.151 | Flagger static | +0.0077 ± 0.0014 | +0.0077 ± 0.0014 | 4.7% / 0.3% | 0.7 |

Main-scenario detail per policy (the table in the status update):

| Policy | Return | Regressions shipped | Criticals shipped | Healthy rolled back | Steps for a healthy release |
|---|---|---|---|---|---|
| SARSOP | 0.148 | 4.3% | 0% | 0.3% | 6.8 |
| Flagger static, tuned (success ≥ 99.9%) | 0.142 | 1.3% | 0% | 0.9% | 8.9 |
| B1 Flagger-style on statistical flags, tuned | 0.136 | 6.6% | 0% | 0.8% | 11.4 |
| B7 myopic belief threshold, tuned | 0.134 | 11.2% | 0% | 7.9% | 4.9 |
| Kayenta-style score | 0.115 | 7.1% | 0% | 18.7% | 5.6 |
| CodeDeploy alarm, tuned | 0.116 | 19.9% | 0% | 8.3% | 10.3 |
| SLO burn rate, tuned | 0.113 | 44.2% | 0% | 4.3% | 6.2 |
| Argo, tuned | 0.113 | 46.5% | 0% | 4.1% | 5.8 |
| Documented defaults (Flagger, Argo, CodeDeploy, SLO) | 0.059–0.083 | 95–100% | 0%, Argo 60% | ≤ 0.2% | 6.0 |
| QMDP / FIB | −0.228 | 0% | 0% | 0.1% | never finishes |

## Findings

1. **SARSOP beats every baseline in every evaluated scenario,** by 2–8% of return over the best tuned rule when the noise is realistic. Against the documented tool defaults the gain is +0.07 to +0.09 in the main scenario (about half of SARSOP's return).
2. **The gain needs realistic window noise, and that is where the POMDP's lookahead pays.**
   - With *either* drift or error-rate variation removed, the myopic belief threshold B7 ties SARSOP (+0.0006 ± 0.0008 and +0.0010 ± 0.0004), and SARSOP never holds.
   - With both present, a single window is unreliable (0.20–0.30 bits per window instead of up to 0.52). SARSOP then holds about 1.8 windows per rollout to confirm, B7's false rollbacks rise to 7.9%, and the best baseline becomes a strict raw-metric gate.
   - Interpretation (inference): information gathering ("hold") has value exactly when windows are noisy, which is the case the data supports.
3. **The size of the gain depends on the in-flight cost, an assumption.** It is +0.0026 ± 0.0015 without the cost, +0.0068 at the main value and +0.0106 at 0.02. The paper must show this sweep, not only the main value.
4. **SARSOP does not stop more bugs than the best tuned gate; it stops them faster.** It ships 4.3% of regressions against tuned Flagger's 1.3%. The gain comes from shorter exposure: criticals cost −0.014 against Flagger's −0.068 (Flagger waits for 10 failed checks); bad releases are ended in half the steps; healthy ones finish in 6.8 steps instead of 8.9.
5. **Silent faults ship under every policy** (81–100% in the main scenario). Static gates' apparent "catches" of silent faults equal their false-rollback rate on healthy releases (e.g. Kayenta 19% and 18.7%), so they are luck, not detection.
6. **False rollbacks stay low for SARSOP** (0–0.8% across scenarios). Several tuned gates accept 4–19% because the reward makes a false rollback cheap (−0.03 plus the forgone +0.25). The false-rollback cost sweep is needed to check that this does not favour SARSOP unfairly.
7. **QMDP and FIB hold forever** on every model with silent faults: they assume the health is revealed after one step, and a quiet window never fully clears a release. Without silent faults they finish in about 9 steps. Their upper bounds at b0 (0.203) are therefore loose (SARSOP 0.148).

## Correctness checks

| Check | Result |
|---|---|
| SARSOP convergence (relative gap ≤ 1e-3) | 10 of 13. Error variation 1.0 and 1.5 did not converge in 30 minutes (gaps 3.7% and 2.6%); silent share 0.7 reached SARSOP's absolute precision target, but its small value makes the relative gap 0.104% |
| Bound order, Monte Carlo return in SARSOP's own model vs its value, vertex test | Pass in all evaluated scenarios |
| Truncation | SARSOP and the baselines: none. QMDP and FIB: 100% of healthy and silent episodes (finding 7) |
| Action switches along rays (≤ 2 expected) | **Flagged in 6 scenarios:** 3–4 switches. In the main scenario the extra switch is a narrow hold band at the 5% stage (progress → hold → progress → rollback along the healthy-to-mixed-bad ray, t = 0.10–0.15), where hold beats progress by at most 5.3e-4, just above the near-tie margin of 5e-4 (5 × SARSOP's gap). That is 0.4% of the return: a near-tie, not a structural feature. Left flagged rather than widening the margin |

## Open issues for the next iteration

- **Unevaluated scenarios.** The pipeline skips evaluation when SARSOP has not converged. A timed-out SARSOP policy is still a valid policy, so it should be evaluated and reported with its gap. The 0.7-silent case needs a relative precision target.
- **SARSOP is evaluated in the world it planned for.** Robustness to a misspecified model is untested, and it is the main threat to the result.
- **Baseline tuning uses 200 episodes per health state.** An oracle-tuned check (tuned on the evaluation episodes) would rule out under-tuned baselines.
- **Runtime.** Before the speed-ups of 13 Nov a scenario took about 23 minutes, mostly in QMDP/FIB episodes running to the 2,000-step cap. With the faster sampler and parallel scenarios, the 9 Iteration 1 scenarios now finish in about 4 minutes.
