# Status update kit (due Fri 13 Nov 2026, 5pm PT)

Raw material for the 1-page status update. Course policy requires the written update to be **in your own words**, so this file holds only facts, numbers and pointers. Spec: "re-introduce the problem, outline what you have been able to accomplish, and provide a revised timeline to completion"; you can also say what you would like feedback on.

> **Superseded on 13 Nov:** the current facts are in `docs/status-update/status_update.tex` (one page, the version to submit) and `status_update_long.tex`, drawn from `results/iter2_findings.md`. The sections below describe the state after Iteration 1.

## Problem, as sharpened since the proposal

- **State:** hidden health h ∈ {healthy, regression, critical}, which is **static within a rollout**, × stage c ∈ {1, 5, 10, 25, 50, 100%, RolledBack}, which is **fully observed**. 100% and RolledBack are absorbing.
- **Belief:** because the stage is observed, the belief only has to cover the 3 health states. The model is formally a mixed-observability POMDP (MOMDP, Ong et al. 2010).
- **Actions:** progress, hold (observe one more 5-minute analysis window), rollback.
- **Observations:** discretised telemetry, built from request exposure. The canary gets n = share × R requests per window, errors ~ Binomial, and mean log-latency ~ Normal. The fault signal therefore grows with stage share, as the proposal intended.
- **Rewards:** costs in "full-outage minutes", normalised so that a critical bug reaching 100% = −1 (DMU15 §3.1.6). Every value is justified or swept: `reports/Canary POMDP parameters and risks.md`.
- **Solver:** SARSOP (Kurniawati et al. 2008) as the main solver, through a prebuilt binary. QMDP and FIB are hand-written baselines and bounds. Python implementation.

## Accomplished (Iteration 0, merged 12 Nov)

- **Toolchain and solvers:** Python package with tests (31 passing). The SARSOP wrapper reproduces the published Tiger values: 1.933 at γ = 0.75 and 19.371 at γ = 0.95.
- **Toy result:** one-stage, two-state canary; elevated telemetry with probability 0.1 if good, 0.6 if bad. Figure: `figures/toy_policy.png`. Tables: `results/toy_thresholds.csv`, `results/toy_simulation.csv`.

| Policy | Holds when P(bad) in | Ships a bad release | Rolls back a good release | Mean holds | Return (paired difference vs SARSOP) |
|---|---|---|---|---|---|
| SARSOP | [0.025, 0.90] | 1.5% | 0.5% | 4.4 | 0.368 |
| QMDP (= FIB here) | [0.01, 0.97] | 0.7% | 0.3% | 5.9 | −0.032 ± 0.005 (paired SE) |

  Based on 20,000 episodes per policy with common random numbers. SARSOP's Monte Carlo return matches its computed value at b0 (0.371).
- **Finding that contradicts an earlier assumption:** QMDP *over*-holds. It assumes the state is revealed after one step, so waiting looks almost free. The optimal policy commits earlier and accepts slightly more risk for speed.
- **Parameter set:** a justified parameter set for the 21-state model. The draft values made the 1% stage detect every regression in one window, so "hold" would have had no value. The revised values give per-window regression detection of 0.18 / 0.71 / 0.92 / 1.0 at 1 / 5 / 10 / 25%.

## Accomplished (Iteration 1, 12 Nov)

- **Model and pipeline:**
  - the 21-state model, built from the justified parameters;
  - Flagger-style, fixed-schedule and belief-threshold baselines, tuned on separate seeds;
  - a seeded simulator with common random numbers;
  - 9 scenarios: P(bad) 0.02/0.15/0.25 × traffic 1e4/3e4/1e5 requests per window.
- **Correctness checks pass (one warning: a mildly non-monotone policy in 2 of 9 scenarios):**
  - bound ordering;
  - Monte Carlo return = SARSOP value;
  - SARSOP relative gap < 6e-4;
  - certain-bad → rollback and certain-healthy → progress at every stage.
- **Main finding (early warning), evaluated on raw simulated telemetry:** SARSOP beats the best tuned baseline only at the lowest traffic (+0.003 on returns of about 0.2, ~1.5%). It ties at medium traffic, and at high traffic a myopic belief-threshold rule is slightly better. QMDP is near-optimal.
  - Every policy catches every bad release by 25%, so the problem collapses into a "screen at each stage" funnel.
  - The policy maps (`figures/iter1_policy_maps.png`) show that the reward makes it nearly free to keep canarying a 97%-likely regression at low stages.
  - The planned fix is latent-onset faults plus a cost for keeping a suspected-bad release in flight (`results/iter1_findings.md`). This is the strongest question for staff (entry 18 in `docs/staff-questions.md`).

## Revised timeline

| Dates | Work |
|---|---|
| 14–17 Nov | Iteration 1 follow-up: reformulate (latent-onset faults + in-flight cost) based on the degeneracy found on 12 Nov; re-run the checks |
| 18–22 Nov | Iteration 2: calibrate from public data (NASA-HTTP errors, RCAEval faults, Perfherder effect sizes). Lighter week: Project 3 is due 20 Nov |
| 23–29 Nov | Iteration 3: all tuned baselines incl. SPRT and Kayenta-style; robustness and Pareto sweeps; code freeze 29 Nov |
| 30 Nov – 4 Dec | Paper |

## Feedback to request

Choose from `docs/staff-questions.md`, entries marked SU. The recommended top four:
1. the convincing comparison against a tuned SPRT;
2. static health and γ vs latent-onset faults, anchored to the toy result above;
3. whether synthetic plus deliberately misspecified evaluation is acceptable;
4. a scalar reward with a Pareto sweep vs a constrained POMDP.

Phrase each as "I plan X because Y; would you recommend Z?" with a commit-by date.

## AI-use facts for the disclosure line

- **Claude Code** (Anthropic; Claude Fable 5.2 and Claude Opus 5.5) was used for:
  - literature and source research;
  - writing and reviewing the Python code and tests, which you reviewed;
  - running the experiments and producing the figures.
- Every AI-assisted commit carries a `Co-Authored-By` trailer.
- The text of the status update is your own.
