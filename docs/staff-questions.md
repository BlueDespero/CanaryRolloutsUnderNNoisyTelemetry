# Questions for course staff

A running log of decisions that AA228/CS238 staff or experienced POMDP researchers could settle better than we can. Add an entry whenever research or coding hits such a decision; don't settle it silently. The student picks which ones go into the status update or an Ed post, and writes that text in their own words.

**Columns**
- **Channel:** **SU** = status update, which needs POMDP judgement; **Ed** = one private Ed post (logistics, quick yes/no); **Self** = we decide, and mention it only if there is space.
- **Default:** what we do if there is no answer.
- **Added:** the date added and the source.

Phrasing advice from the research: ask closed questions with a stated default ("I plan X because Y; would you recommend Z?"). Anchor each question to a result already produced, such as the toy figure or the Tiger check. Give a commit-by date, and say what gets cut if staff add work.

## Open

| # | Channel | Decision | Options | Why staff help | Default | Added |
|---|---|---|---|---|---|---|
| 1 | SU (top) | How do we show the POMDP is worth it against a tuned SPRT and threshold suite? SPRT is optimal within one stage | (a) beat tuned B0–B7; (b) decompose the gain into belief tracking (B7) vs lookahead; (c) frame it as "recovers SPRT within a stage, adds cross-stage planning" | They know which comparisons POMDP reviewers find convincing | (a) + (b), reporting both the documented defaults and the tuned baselines | 2026-11-12, staff-questions research |
| 2 | SU (top) | Static hidden health vs latent-onset faults, together with discounted vs undiscounted. Both decide whether "hold" has any value | Static; latent onset in planning; latent onset in evaluation only. γ = 0.995 vs γ → 1 with a step cap | γ and the dynamics change whether information gathering is optimal (the crying-baby effect) | Static in planning, latent onset in evaluation, γ = 0.995 with a sweep. Switch to latent onset if SARSOP never holds. Lock by 17 Nov. **Toy evidence (12 Nov):** SARSOP holds for P(bad) ∈ [0.025, 0.90]; QMDP over-holds ([0.01, 0.97]) and loses 0.032 ± 0.005 (paired SE) | 2026-11-12, staff-questions + parameter research |
| 3 | SU | Is a calibrated synthetic simulator plus a deliberately misspecified evaluation simulator acceptable evidence, or is a trace-driven replay expected? | Synthetic + sweeps; + misspecified simulator; + RCAEval/AnoMod replay | Their evaluation-fidelity norms (ACAS X, *Algorithms for Validation*) | The first two; replay as a stretch | 2026-11-12, staff-questions research |
| 4 | SU | Safety vs velocity: one scalar reward, a Pareto sweep, or a constrained POMDP (Jamgochian, Corso & Kochenderfer 2023)? | Scalar (critical at 100% = −1); Pareto sweep over a weight (AFDM Ex. 14.5); CPOMDP with a cap on P(escape) | SISL publishes on CPOMDPs | Scalar for the headline, Pareto sweep for the trade-off figure | 2026-11-12, staff-questions research |
| 5 | SU (optional) | Discretised observations with SARSOP vs an online solver on continuous telemetry | Bins only; + POMCPOW to measure the loss | POMCPOW is Sunberg & Kochenderfer's own work | Bins (alphabet chosen by mutual information); POMCPOW as a stretch | 2026-11-12, staff-questions research |
| 6 | Ed | Do references and appendices count toward the 4–6 pages? | — | Only staff can answer | References excluded; appendix allowed but not graded | 2026-11-11, course-requirements research |
| 7 | Ed | Format and detail of the AI disclosure | Paragraph vs a tool × purpose table | Course policy owner | Short table + a statement that the prose is the student's own | 2026-11-12, staff-questions research |
| 8 | Ed | How to cite a prebuilt SARSOP binary run as a subprocess (mixed Apache-2.0/zlib/GPL-2.0 licence) | Cite the algorithm only; or the algorithm + APPL + the build | Confirms the rubric's "cite software" expectation | Kurniawati et al. 2008 + APPL + SARSOP_jll v0.96.1 | 2026-11-12, staff-questions research |
| 9 | Ed (optional) | Project 3 overlap: may insights cross over, if no code does? | — | Policy | Keep code strictly separate; say so in the disclosure | 2026-11-12, staff-questions research |
| 10 | Ed | Present the model as a mixed-observability POMDP (MOMDP, Ong et al. 2010), since the stage is fully observed? | Plain 21-state POMDP vs MOMDP framing via the factored `.pomdpx` | A quick check that the framing is right and valued | MOMDP framing, if the `.pomdpx` flag works | 2026-11-12, staff-questions research |
| 11 | Ed | Episode counts and statistics | 1–2k per policy; stratified by health; paired-difference CIs with common random numbers | Staff may want a specific test | 2,000 per true health state, paired CIs | 2026-11-12, pitfalls research |
| 12 | Ed | How deep should the hand-written solvers go? | SARSOP + QMDP/FIB; or also own PBVI + grid upper bound | Whether implementation depth or analysis is graded | SARSOP + QMDP/FIB (decided 12 Nov) | 2026-11-12, solver decision |
| 18 | SU (top, new) | Iteration 1: with static health, every sensible policy catches every bad release by 25%, and SARSOP beats tuned baselines by only ~1% (QMDP near-optimal). The reward also makes it nearly free to keep canarying a 97%-likely regression. Which change makes the decision problem genuinely partially observable? | (A) latent-onset / load-dependent faults; (B) a fraction of low-observability regressions; (C) a cost for keeping a suspected-bad release in flight; (D) harder detection; (E) velocity pressure (deadline) | Choosing a formulation where planning matters is core POMDP judgement | Applied 12–13 Nov: B (30% silent faults, from RCAEval RE3), C, and the data-backed noise (window drift, error-rate variation). A was dropped: the fault-injection data shows no delayed onset, so it stays a stress test only. Result (`results/iter2_findings.md`): SARSOP beats every tuned baseline by 2–8% of return, and holding gains value only when windows are noisy. Still worth asking whether this formulation is convincing | 2026-11-12, `results/iter1_findings.md`; updated 2026-11-13 |
| 19 | SU | SARSOP's gain over the best tuned baseline depends on the assumed cost of keeping a bad release in flight: +0.0026 ± 0.0015 without it, +0.0068 at 0.005 per step, +0.0106 at 0.02. No source pins this cost. How should a paper present a result whose size hinges on an assumed cost? | Report the main value plus the sweep; make the sweep the headline; drop the cost from the headline | Staff judge how reviewers read cost-dependent results | Main value with the full sweep beside it, and the no-cost result stated explicitly | 2026-11-13, `results/iter2_findings.md` |
| 13 | Self | Value of shipping a healthy release (the positive reward): no published source | Free parameter, bounded by revealed preference ≥ 0.09–0.18 | — | +0.25, swept 0.05–1 | 2026-11-12, parameter research |
| 14 | Self | Three-way health vs binary | 3 vs 2 states | — | 3: this is where the POMDP can beat a two-hypothesis SPRT | 2026-11-12 |
| 15 | Self | Observations independent across windows (latency lag-1 autocorrelation 0.98+) | i.i.d. vs AR(1) in evaluation | — | i.i.d. in planning, AR(1) in evaluation | 2026-11-12 |
| 16 | Self | Prior and cost calibration | Fixed values vs sweep grid | — | Sweep: P(bad) 0.02/0.15/0.25; cost weights per the parameter report | 2026-11-12 |
| 17 | Self | Novelty claim ("first POMDP for canary rollout") | Claim vs hedge | Staff may know related work | Hedge, after a Google Scholar check | 2026-11-12 |

## Answered

_None yet._
