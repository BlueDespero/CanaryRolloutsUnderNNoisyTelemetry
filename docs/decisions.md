# Decisions log

Every decision that shapes the project, so it can be revisited with its original reasons in view. Add an entry whenever a decision is made. Never delete one: when a decision changes, mark the old entry **Superseded by D*n*** and add a new entry.

**Fields:**
- **Who:** *User* (decided by the student), *Accepted* (proposed by Claude and approved in a plan or reply), *Course* (a course rule), or *Open* (not decided yet).
- **Revisit if:** the evidence that would reopen the decision.

Questions for course staff live in `docs/staff-questions.md`; an entry here links to them when staff could change it.

## Index

| # | Date | Decision | Who | Status |
|---|---|---|---|---|
| D1 | 2026-11-11 | Python, not Julia | User | Active |
| D2 | 2026-11-11 | Keep the textbook PDF out of git | User | Active |
| D3 | 2026-11-12 | SARSOP (prebuilt) is the main solver; no own PBVI or exact VI | User + Accepted | Active |
| D4 | 2026-11-12 | Small self-contained commits with conventional messages | User | Active |
| D5 | 2026-11-12 | Every parameter value is justified or swept | User | Active |
| D6 | 2026-11-12 | Realism over flattering results | User | Active |
| D7 | 2026-11-11 | Status update, paper and peer reviews are the student's own words | Course | Active |
| D8 | 2026-11-12 | Static hidden health, observed stage | Accepted | Active |
| D9 | 2026-11-12 | Reward in outage minutes, critical at 100% = −1 | Accepted | Active |
| D10 | 2026-11-12 | 9 telemetry symbols from exact p-values, floored at 1e-3 | Accepted | Active |
| D11 | 2026-11-12 | Evaluate every policy on raw simulated telemetry | Accepted | Active |
| D12 | 2026-11-12 | Tune baselines on one seed set, report on another; common random numbers | Accepted | Active |
| D13 | 2026-11-12 | Compare with industry static thresholds, defaults and tuned | User | Active |
| D14 | 2026-11-12 | Check the simulator against downloaded public data | User | Active |
| D15 | 2026-11-12 | Add a cost for keeping a bad release in flight (0.005 per step) | User | Active |
| D16 | 2026-11-12 | No delayed-onset faults, not even as a stress test | User | Active |
| D17 | 2026-11-12 | Add a 4th health state, "silent" (30% of bad releases) | Accepted | Active |
| D18 | 2026-11-12 | Binomial errors with per-window rate variation, not Poisson | Accepted | Active |
| D19 | 2026-11-12 | Latency drift τ = 0.10 per window | Accepted | Superseded (values by D34, then D54/D58) |
| D20 | 2026-11-12 | No AR(1) noise | Accepted | Active |
| D21 | 2026-11-12 | Leave the near-tie non-monotone ray check flagged | Accepted | Active |
| D22 | 2026-11-13 | Optimise the simulator before rerunning; scenarios in parallel | User | Active |
| D23 | 2026-11-13 | One-page status update | User | Active |
| D24 | 2026-11-13 | Headline uses the main in-flight cost, with the full sweep beside it | User | Active |
| D25 | 2026-11-13 | Real data: per-window false-alarm check, not stitched replay | User | Active |
| D26 | 2026-11-13 | Only intentionally public data | Accepted | Active |
| D27 | 2026-11-13 | Evaluate SARSOP's policy even when it has not converged | Accepted | Active (implemented 13 Nov) |
| D28 | 2026-11-13 | Misspecification test: both sides prepared in the assumed world; test worlds committed before running | Accepted | Active (iteration 3) |
| D29 | 2026-11-13 | Report documented defaults *and* tuned rules in every headline | User | Active |
| D30 | 2026-11-14 | Silent bugs harm users every window they are deployed, like regressions | User | Active (implemented) |
| D31 | 2026-11-13 | Human reports that slowly reveal silent bugs | User, 24 Nov (D59) | Closed: future work |
| D32 | 2026-11-13 | SPRT's "bad" hypothesis is the prior-weighted mix of regression and critical | Accepted | Active |
| D33 | 2026-11-13 | Wider tuning grids, a grid-edge warning, oracle tuning for the main scenario | Accepted | Active |
| D34 | 2026-11-14 | Two co-equal main scenarios: drift τ = 0.05 (measured canary-vs-main) and 0.10 (noisy) | User | Superseded for the headline by D54, then D58 (iter3/iter4 results keep it) |
| D35 | 2026-11-13 | Tune SARSOP's observation cut-offs per scenario, like the baselines' thresholds | User | Active (decided 2026-11-14) |
| D36 | 2026-11-14 | Misspecified worlds price harm in the assumed world's outage unit | User (confirmed) | Active |
| D37 | 2026-11-14 | Add a post-hoc "steady canary slowdown" test world, labelled as added after seeing data | User | Active |
| D38 | 2026-11-14 | Wrong-baseline world: harm counted above that world's real healthy error rate | User | Active |
| D39 | 2026-11-14 | Real-data SPRT test: bad-release error rates scaled to each window's baseline | User | Active |
| D40 | 2026-11-14 | Widen Flagger static's latency grid with 1.02x and 1.03x | User | Active |
| D41 | 2026-11-14 | Push `iter-3` after each finished step; glossary stays local | User | Active |
| D42 | 2026-11-14 | Merge iteration 3 into `master`; iteration 4 work on `iter-4` | User | Active |
| D43 | 2026-11-14 | Alphabet shortlist: top 2 per shape by information plus the next looser line; rerun sweep and misspecification | User | Active |
| D44 | 2026-11-14 | Two more data searches (bad Wikimedia releases; broad), search and small queries only | User | Active |
| D45 | 2026-11-14 | Status update: refresh keyword notes and table only; staff questions 3 and 20 | User | Active |
| D46 | 2026-11-14 | Iteration 4 plan drafted for approval before any iteration 4 code | User | Active |
| D47 | 2026-11-15 | Headline uses iteration 3's alphabet protocol (2 per shape); the wider search (D43) is reported as a check | User | Active |
| D48 | 2026-11-15 | Iteration 4 plan approved: harm in outage-minutes, cost sweeps, Pareto plot, figures script; Wikimedia hosts allowed | User | Active |
| D49 | 2026-11-15 | Pareto x-axis: expected minutes until a healthy release ships, a false rollback counting as a retry | Claude; accepted by the user 16 Nov (refines D48) | Active |
| D50 | 2026-11-15 | Pareto plot: harm below the silent-bug line comes only from blind rollbacks; shown with a SARSOP + coin-flip line, not claimed as a rule advantage | Claude; accepted by the user 16 Nov | Active |
| D51 | 2026-11-16 | Keep running and refining the bad-release search agent until it finds a canary-only window of a real bad release | User | Superseded by D53 |
| D52 | 2026-11-16 | Merge `iter-4` into `master` now and again at the 29 Nov freeze; until then freeze prep only | User | Active (freeze date moved to 29 Nov by D57) |
| D53 | 2026-11-17 | Widen the data search to other production sources: GitLab.com canary, Firefox staged rollouts, other public dashboards, published incident statistics | User | Active |
| D54 | 2026-11-17 | Iteration 5 approved: main scenario at 5% bad releases, pre-registered refit of healthy noise, three real-data tests, freeze by 30 Nov | User | Active (freeze date superseded by D57; drift by D58) |
| D55 | 2026-11-17 | IBM replay: add a post-hoc variant that starts at each incident's start, beside the pre-registered 90-minute warm-up | Claude (post hoc, user to review) | Active |
| D56 | 2026-11-18 | Code review: keep the pre-registered drift fit (0.0373) although differences across removed windows inflate it; report the adjacent-only value (0.034) as a sensitivity; fix and rerun T2/T3 alarm dating | Claude; superseded by D58 (user, 24 Nov) | Superseded by D58 |
| D57 | 2026-11-18 | Paper-improvement plan: analyses from committed results, plus three new experiments (CUSUM baseline, distilled per-stage table, extra tuning seeds); no new experiments after Fri 27 Nov, freeze by Sun 29 Nov | User | Active |
| D58 | 2026-11-24 | Refit the latency drift from adjacent windows only (0.0344, noisy main 0.0688) as the paper's headline; the pre-registered 0.0373 results become robustness; rerun everything, most important first, until Sat 28 Nov noon | User | Active |
| D59 | 2026-11-24 | Paper and freeze: IEEE two-column; figures keep their text, disclosed; disclosure names Opus 5.5 and Fable 5.2; repo private; no Ed post (6 pages incl. references assumed); keep the IBM from-start variant; D31 closed as future work; merge and push at the freeze | User | Active (dates and disclosure list amended by D75) |
| D60 | 2026-11-24 | MongoDB CI performance data (Zenodo 5138516, 3.07 GB) approved; test T5 = share of automated change-point alerts triaged as noise, pre-registered before the labels are read | User | Active |
| D61 | 2026-11-24 | Offset-aware model (post hoc): a hidden canary latency offset {0, +5.3%}, prior 50/50, static per rollout (56 states), tested in worlds with and without the offset at both mains | User | Active |
| D62 | 2026-11-24 | Add a post-hoc P(bad) = 1% scenario at both mains, beside 5% (main) and 15% | User | Active |
| D63 | 2026-11-24 | T3: keep as registered, state the flaw, and add a post-hoc relabel with 153.0, 154.0, 155.0, 158.0 counted as bad | User | Active |
| D64 | 2026-11-24 | Add a post-hoc 'common practice' Flagger default row: documented default with threshold 5 | User | Active |
| D65 | 2026-11-24 | Real-data table gains post-hoc rows: Rust perf triage (2025) and .NET auto-filed perf issues (closed, 2023-25; definitions committed before extraction) | User | Active |
| D66 | 2026-11-24 | Kubernetes #144231 before/after figure: built, optional in main.tex, second to cut | User | Active |
| D67 | 2026-11-24 | Blocked hosts and the 200 MB canary benchmark: approve all, but only when the user signals they are at a computer; the background data search stays continuous until Sat 28 Nov noon; order of work: D61, D62, D63, D64, D65, D66 | User | Active |
| D68 | 2026-11-25 | Fair real-data tests after T2 (post hoc, written first): offset model on IBM (V1); calibrate everyone to IBM's quiet days and re-tune the rules (V2); both (V3); optional operating curves; Wikimedia consistency check | User | Active |
| D69 | 2026-11-25 | Reviewer batch: five tables from existing results; onset model (E1), independent Kayenta-benchmark simulator (E2), IBM at 5% and 25% stages (E3), pre-registered in docs/plans/reviewer-batch-preregistration.md; blocked hosts allowed | User | Active |
| D70 | 2026-11-25 | T6: Mozilla Perfherder alerts (backed out / fixed vs invalid) as a real labelled before/after test, pre-registered in docs/plans/t6-perfherder-preregistration.md | User | Active |
| D71 | 2026-11-25 | Correct T6 and E2 for latency-only data: drop the error channel (it was fed as healthy, which reads as evidence against a bug); re-solve SARSOP; report original and corrected (deviation after seeing results) | User | Active |
| D72 | 2026-11-26 | T6b: four more Perfherder suites (build_metrics, awsy, devtools, mozperftest) with the latency-only mapping; and T7: Nightly crash regressions (bug-to-build mapping, raw crash counts), both post hoc, plans written first | User | Active |
| D73 | 2026-11-26 | T8 Rust compiler (triage-labelled regressions, wall-time series) and T9 Chromium (bug-filed vs ignored alerts, 2024), latency-only mapping, post hoc, plans written first | User | Active |
| D74 | 2026-11-26 | Onset-aware SARSOP on the real labelled tests (T6, T6b, T7, T8), a pooled real-data analysis with a forest figure, matched operating curves on the Mozilla data, and a related-work check; post hoc, plan written first | User | Active |
| D75 | 2026-11-26 | Final batch before the freeze: experiments stop Sun 29 Nov noon, freeze Mon 30 Nov morning (amends D59's dates); held-out Mozilla test on Zenodo 14642239 (1.1 GB approved); AUC audit, reference rows, leave-one-out, SARSOP curve, worked example, GLR-CUSUM, cross-fit, offset+onset trial; paper package P1-P9; disclosure names Opus 5.5, Sonnet subagents and Gemini | User | Active |
| D76 | 2026-11-26 | Six more post hoc items before the stop: raw-number filtering with SARSOP's plan (plus a fine alphabet), offset+onset SARSOP on the Mozilla and Rust tests, a threshold dial and wider price sweep, injected regressions in real calm data, a claims hierarchy, repeatable solves | User | Active |
| D77 | 2026-11-30 | Figure relabelling for skimming reviewers (report items 1-10) and three post hoc additions: a solver bounds-and-returns figure, a per-stage belief-threshold ladder rung, a held-out matched-budget real-data table; the freeze moves to after them | User | Active |

## Entries

### D1. Python, not Julia (2026-11-11, User)
- **Decision:** implement everything in Python 3.12 with `uv`.
- **Alternatives:** Julia with POMDPs.jl, as the research suggested.
- **Reason:** the student's choice.
- **Consequence:** `pomdp_py` has no Windows wheels, so SARSOP runs as a prebuilt binary (D3).

### D2. Keep the textbook PDF out of git (2026-11-11, User)
- **Decision:** `docs/dm.pdf` is gitignored but stays local, readable by path.
- **Reason:** copyright; the repo may be shared.

### D3. SARSOP is the main solver (2026-11-12, User + Accepted)
- **Decision:** use the prebuilt SARSOP binary (SARSOP_jll v0.96.1, `.pomdpx` input) for the headline policy. Hand-write only the Bayes filter, QMDP, FIB and the BAWS bound. Drop own PBVI and exact value iteration.
- **Alternatives:** write our own point-based solver; `pomdp-toolkit`.
- **Reason:** the user asked whether a pre-existing solver should be used. SARSOP is mature, reproduced Tiger exactly, and gives a certified gap.
- **Constraint:** the binary has a mixed licence (Apache-2.0, zlib, GPL-2.0), so it runs as a subprocess from gitignored `tools/`.
- **Revisit if:** SARSOP cannot converge on models we need (see D27).

### D4. Commit conventions (2026-11-12, User)
- **Decision:**
  - one logical change per commit, each passing the tests;
  - an imperative subject of 50 characters or fewer;
  - a body explaining what and why;
  - a `Co-Authored-By` trailer, which doubles as the AI audit trail;
  - one branch per iteration, reviewed with `/code-review` before merging.

### D5. Justify every parameter (2026-11-12, User)
- **Decision:** each value cites a source or is marked as an assumption and swept.
- **Where:** `reports/Canary POMDP parameters and risks.md` (iterations 0–1) and `scripts/run_iter2.py` (iteration 2 values).

### D6. Realism over flattering results (2026-11-12, User)
- **Decision:** model changes must be backed by data, not chosen because they make the POMDP look better. If the POMDP ties the baselines, report the tie.
- **User's words:** "I don't want to diviate from real world scenarios just to make results look beter".
- **Consequences:** D14, D16, D17.

### D7. Student's own words (course rule)
- **Rule:** AI may write code. The status update, paper and peer reviews must be the student's own text; Claude supplies facts, tables, figures and critique only.
- **Source:** AA228/CS238 LLM policy.

### D8. Static hidden health, observed stage (2026-11-12, Accepted)
- **Decision:** the release's health does not change during a rollout; the stage is known exactly (mixed observability, Ong et al. 2010).
- **Alternatives:** health that changes over time (latent onset; see D16).
- **Revisit if:** data shows faults that appear only after a delay; staff question 2.

### D9. Reward scale (2026-11-12, Accepted)
- **Decision:** costs in full-outage minutes, normalised so a critical bug reaching 100% = −1 (2.94 outage minutes).
  - healthy completion +0.25;
  - false rollback −0.03 plus the forgone +0.25;
  - time −0.001 per step;
  - regression at 100% = −1;
  - γ = 0.995.
- **Reason and sources:** the parameters report (DMU15 §3.1.6 normalisation; γ chosen so discounting does not hide a large delay cost).
- **Revisit if:** the cost sweeps (iteration 4) show the result hinges on one of these.

### D10. Observation symbols (2026-11-12, Accepted)
- **Decision:** each window's errors and latency are each flagged by an exact one-sided p-value (α = 0.0228, i.e. z = 2), and flagged windows are split by effect size. That gives 9 symbols plus 1 terminal symbol. The planning model floors probabilities at 1e-3.
- **Alternatives:** z-score bins, which saturated and merged regression with critical.
- **Reason:** the exact p-values stay calibrated at small n; 3 levels keep 85–89% of the mutual information.

### D11. Evaluate on raw telemetry (2026-11-12, Accepted, from code review)
- **Decision:** simulated policies see raw Binomial/Normal telemetry classified into symbols, not symbols sampled from SARSOP's own floored table. The model-sampled mode is used only to check SARSOP against its computed value.
- **Reason:** evaluating inside the planning model favoured SARSOP.

### D12. Seed split and common random numbers (2026-11-12, Accepted)
- **Decision:** baselines are tuned on seed 1001 and reported on seed 2002. Every policy sees the same telemetry, keyed by (seed, health, episode, stage, visit), and differences are paired.
- **Reason:** avoids in-sample inflation and gives precise comparisons.
- **Extension (iteration 3):** oracle tuning on the evaluation seed, as a deliberately unfair-to-SARSOP check.

### D13. Industry static thresholds (2026-11-12, User)
- **Decision:** compare against Flagger, Argo, CodeDeploy alarm, SLO burn-rate and Kayenta-style rules on raw metrics, each in its documented default and its best tuned setting.
- **Reason:** the proposal's success criterion.
- **See also:** D29.

### D14. Check realism against public data (2026-11-12, User)
- **Decision:** before reformulating after iteration 1's tie, download RCAEval RE3, Zenodo 13305663, NASA-HTTP and Wikimedia train-stats and compare them with the simulator.
- **Outcome:** `results/realism_findings.md`. The simulator was too easy; this led to D16–D19.

### D15. In-flight cost (2026-11-12, User)
- **Decision:** −0.005 per step while a bad release (regression, critical, silent) is deployed, on hold and on progress.
- **User's words:** "we want to reward ending bad releases quickly".
- **Evidence:** none direct (assumption); swept over 0, 0.005 and 0.02.
- **Known effect:** SARSOP's gain is +0.0026 without it, +0.0068 at 0.005 and +0.0106 at 0.02 (staff question 19).

### D16. No delayed-onset faults (2026-11-12, re-confirmed 2026-11-13, User)
- **Decision:** bad releases show their effect from the first window. No "fault appears after a delay", neither in the main model nor as a misspecification stress test.
- **Evidence:** RCAEval faults became visible within 22–35 s; Wikimedia's slow detection is explained equally well by low observability.
- **Revisit if:** new data shows real delayed onset.

### D17. Silent health state (2026-11-12, Accepted)
- **Decision:** add "silent", a bad release with exactly healthy telemetry: 30% of bad releases in the main scenario, swept over 0 and 0.7.
- **Evidence:** 21 of 30 RCAEval RE3 faults invisible on frontend metrics; incident studies find 14–45% missed by monitoring.
- **Why a separate state:**
  - a quiet window becomes weaker evidence of health (P(bad) cannot fall below about 5%);
  - outcomes differ from healthy;
  - escapes are reported honestly.
- **Technical note:** decision-equivalent to a 3-state model with an averaged "looks healthy" reward.
- **Open:** see D30 and D31.

### D18. Binomial errors with per-window rate variation (2026-11-12, Accepted)
- **Decision:** the error count is Binomial(n, rate), and the rate varies per window, log-normally, with log-sd 0.5; swept over 0, 1.0 and 1.5.
- **Alternatives:** Poisson, as in the proposal; a Negative Binomial.
- **Reason:** Binomial is the exact count of failures among n requests, and Poisson only approximates it for rare errors (it is wrong at 5%). Real counts are over-dispersed: NASA 4.3× and Zenodo about 2× Binomial (Pearson).
- **Caveat:** the dispersion cannot be calibrated precisely at such low error counts.

### D19. Latency drift (2026-11-12, Accepted)
- **Decision:** mean log-latency drifts per window by N(0, τ²) with τ = 0.10; swept over 0, 0.05 and 0.18.
- **Evidence:** Zenodo healthy runs show 0.04–0.18 (median 0.12).
- **Revisit if:** Wikimedia canary-vs-main data (iteration 3) measures the drift of the *difference*. If the canary and main drift together, the true τ is smaller.
- **Update 2026-11-13:** measured. It is smaller in quiet weeks (0.03–0.06); see D34.

### D20. No AR(1) noise (2026-11-12, Accepted)
- **Decision:** windows are independent given the health.
- **Evidence:** lag-1 autocorrelation of minute means is about 0.12 in Zenodo. This corrects an earlier research claim of 0.98.

### D21. Leave the ray-check flag on (2026-11-12, Accepted)
- **Decision:** the non-monotone "progress → hold → progress → rollback" band at the 5% stage stays flagged. The check is not loosened until it passes.
- **Evidence:** hold beats progress there by at most 5.3e-4 (0.4% of the return), a near-tie.

### D22. Optimise before rerunning (2026-11-13, User)
- **Decision:** faster error sampling (scipy's quantile kernel, identical draws) and parallel scenarios before any further long runs.
- **Result:** iteration 1 went from about 3 hours to about 4 minutes.

### D23. One-page status update (2026-11-13, User)
- **Decision:** follow the course's 1-page limit, in the proposal's LaTeX style; skeleton in `docs/status-update/status_update.tex`.

### D24. Headline in-flight cost (2026-11-13, User)
- **Decision:** the paper leads with the main value (0.005 per step) and shows the full sweep, including the no-cost result, beside it.
- **Alternative:** the conservative no-cost headline.

### D25. Real-data check type (2026-11-13, User)
- **Decision:** a per-window false-alarm check on real healthy windows (Wikimedia canary vs main, Zenodo, NASA).
- **Alternative:** a stitched whole-rollout replay. Not chosen because splicing destroys real time structure.
- **Revisit if:** the Wikimedia series are long and continuous enough for an unstitched replay.

### D26. Only intentionally public data (2026-11-13, Accepted)
- **Decision:** published datasets and public dashboards only. Never use accidentally exposed servers, and send no personal details in requests.
- **Log:** `reports/data-search-log.md`.

### D27. Evaluate unconverged SARSOP policies (2026-11-13, Accepted, iteration 3)
- **Decision:** evaluate a timed-out SARSOP policy anyway, reporting its gap.
- **Reason:** a suboptimal policy can only make SARSOP look worse, so a win is conservative.
- **Pending:** a 3-hour run to show whether non-convergence is just runtime.

### D28. Misspecification test design (2026-11-13, Accepted, iteration 3)
- **Decision:** SARSOP and the tuned baselines are prepared in the assumed (main) world, then evaluated in a different true world. Oracle versions (re-solved or re-tuned for the true world) measure the regret. The world list is committed before the first run.

### D29. Defaults and tuned rules in every headline (2026-11-13, User)
- **Decision:** every headline reports SARSOP's margin over both the documented tool defaults (what companies run) and the tuned rules.
- **Also reported as a finding:** tuned gates hit the strictest settings offered.

### D30. Per-window harm of silent bugs (2026-11-13; decided 2026-11-14, User)
- **Question:** a silent bug currently costs nothing per window while deployed; it pays only −1 at 100% plus the in-flight cost. A regression costs a little every window, in proportion to its share of users.
- **Options:**
  - (a) give silent bugs the same per-window harm as a regression;
  - (b) keep the current model and state it as a limitation.
- **Recommendation:** (a). It needs a rerun.
- **Found by:** code review, 2026-11-13.
- **Decided 2026-11-14 (User): (a).** A deployed silent fault now costs `silent_harm_ratio` (default 1.0) times a regression's per-window harm, at its stage share, on hold, progress and rollback (`CanaryParams.harm_rate`). Results computed before this date (iterations 2 and early iteration 3) used the old, harmless-until-100% model.

### D31. Human reports of silent bugs (2026-11-13, Open, not planned)
- **Idea:** a small per-window chance that people report a silent bug (Wikimedia blockers arrived a median 17.7 h after exposure, about 0.3% per 5-minute window). This would make silent slowly distinguishable and give baking some value.
- **Status:** not planned, because the effect is small (about 2% over a 30-minute rollout). The user's call.

### D32. SPRT tests "healthy" against a mix of the visible bad states (2026-11-13, Accepted)
- **Decision:** B6 SPRT compares P(window | healthy) with P(window | bad), where "bad" is regression and critical weighted by their prior.
- **Alternative:** "bad" = regression only (the first implementation).
- **Reason:** with regression alone, the severe-error windows a critical bug produces have the same (floored) probability under both hypotheses, so the test would ignore obvious critical bugs. Silent faults cannot be included in any telemetry test.
- **Defaults reported:** α = 0.05, β = 0.2 (the textbook values in the plan's baseline table); tuned over α ∈ {0.001 … 0.2} × β ∈ {0.05 … 0.95}.

### D33. Give the baselines every fair chance (2026-11-13, Accepted, plan step 2)
- **Decision:**
  - widen every tuning grid;
  - warn when a tuned rule chooses a value on the open edge of its range (then widen again);
  - re-tune every rule on the evaluation episodes themselves ("oracle tuning", in-sample, deliberately favouring the baselines) for the main scenario.
- **Reason:** the tuned Flagger gate had chosen the strictest success threshold offered. Possible under-tuning must not explain SARSOP's lead.
- **First result (quick run, 300 episodes per health state):** Flagger's best setting stayed at success ≥ 99.9% (no longer at the edge). SARSOP minus the best oracle-tuned rule was +0.0058 ± 0.0016. Edges then hit by SPRT β, the Argo failure limit and the CodeDeploy latency limit were widened.

### D34. Recalibrate latency drift from real canary-vs-main data? (2026-11-13; decided 2026-11-14, User)
- **New evidence:** `reports/wikimedia-feasibility.md`. Wikimedia's MediaWiki canary (about 1.2% of traffic) vs the main fleet, about 2,000 five-minute windows per week:
  - the SD of log mean latency for canary minus main is 0.099 in a noisy week (robust 0.056) and 0.032 in a quiet one (robust 0.028);
  - for the canary alone it is 0.11–0.18, so comparing with main cancels much of the wobble.
- **Implication:** our τ = 0.10 (from Zenodo, which has no control group) is the pessimistic end. A canary system that compares with the old version sees about 0.03–0.06.
- **Options:**
  - (a) keep 0.10 as the main value and treat 0.03–0.06 as the realistic-best case;
  - (b) move the main value to 0.05 and keep 0.10 as the noisy case;
  - (c) report both as co-equal scenarios.
- **What we already know:** the iteration 2 drift sweep found SARSOP's gain about the same at τ = 0.05 (+0.0080) as at 0.10 (+0.0068), and gone at 0. So the choice changes the headline little, but the paper must say which τ is realistic.
- **Recommendation:** (b), because it is the measured value for exactly the signal a canary system watches.
- **Decided 2026-11-14 (User): (c), both co-equal.** Every headline result is reported for τ = 0.05 and τ = 0.10 side by side.
- **Also measured:** canary 5xx counts in calm windows are close to Binomial (Pearson dispersion 1.3–1.4). That is lower than the 2–4× from NASA and Zenodo, which has a bearing on the error-rate wobble (D18).

### D35. Observation cut-offs chosen for information? (2026-11-13; decided 2026-11-14, User)
- **Finding:** in the two burstiest scenarios (error-rate wobble 1.0 and 1.5), SARSOP loses to the tuned Flagger static gate. After the quadrature fix the losses are −0.0038 ± 0.0031 and −0.0051 ± 0.0041 (`results/iter3/bursty_after_fix_*`).
  - **Not a convergence problem:** the policy's guaranteed value stops improving after minutes (3-hour run).
  - **Not a model mismatch** any more: model and simulation agree.
- **Cause:** the 9 symbols (D10) flag a window only when a single healthy window would do so about 2% of the time. Under drift that means latency above ×1.22, while a regression shifts latency by ×1.05. Under heavy error wobble the error flag sits at 0.66–1.3% errors, while a regression has 0.3%. So the symbols carry almost no regression evidence. Flagger's tuned gate counts windows above ×1.05–1.1: many weak signals that add up over windows, which is what a POMDP should exploit but our alphabet throws away.
- **Asymmetry:** every baseline's thresholds are tuned; SARSOP's cut-offs were fixed in advance.
- **Options:**
  - (a) keep the alphabet and report the loss as a limitation of discretised POMDPs (ties into staff question 5);
  - (b) choose the cut-offs (e.g. add a "slightly elevated" level per signal) to maximise the information per window, I(H;O), or the tuned return. Choose them on the tuning seed and evaluate on the evaluation seed, exactly like the baselines, and report both alphabets;
  - (c) an online solver on raw telemetry (POMCPOW; the plan's stretch goal).
- **Recommendation:** (b), reporting (a)'s numbers too. It is the symmetric treatment, and choosing an alphabet by information is standard. The risk to guard against is choosing cut-offs by peeking at the evaluation results, which the seed split prevents.
- **Decided 2026-11-14 (User): (b), with these details:**
  - **Candidates, 5 per scenario:** the old 9-symbol alphabet; 2 alphabets with a 4th "slightly elevated" level per signal (16 symbols; the old alphabet is a coarsening of them, so they can only add information in the model); 2 alphabets with the "elevated" cut-off moved down (still 9 symbols).
  - **Selection:** the 2 candidates per shape are shortlisted by information per window, I(H;O); then SARSOP is solved for each candidate and the one with the best return on the tuning seed (SEED_TUNE) is kept and reported on the evaluation seed, exactly as the baselines are tuned.
  - **Scope:** re-tuned in every scenario (both main scenarios and all sweep points), as the baselines are.
  - **Headline:** SARSOP with the tuned alphabet; the old alphabet stays in every table as a reference row.
  - **Misspecification:** the alphabet is part of SARSOP's preparation: tuned in the assumed world, re-tuned in the true world for the "if you had known the truth" reference.
- **Revisit if:** the tuned alphabet changes the result only through a candidate at the edge of the shortlist (then widen it), or the compute cost makes the full sweep impossible.
- **Result 2026-11-14 (`results/iter3/sweep_*`, 22 scenarios):**
  - A 16-symbol "slight level" alphabet wins the tuning in 21 of 22 scenarios (mostly α = 0.3; 0.4 in four; 0.2 at 1e5 requests); "moved line" (0.1) wins only at drift 0.18.
  - Tuned minus fixed SARSOP: +0.0045 ± 0.0018 (drift 0.05) and +0.0058 ± 0.0018 (drift 0.10) in the main scenarios; up to +0.030 with heavy error wobble; about 0 without any noise.
  - The two bursty scenarios SARSOP lost with the fixed alphabet are now wins: +0.0148 ± 0.0021 and +0.0188 ± 0.0028 (drift 0.05).
  - **The "revisit if" condition is partly met:** four scenarios chose α = 0.4, the looser of the two shortlisted, so an even looser line might score higher. Widening needs a 3rd candidate per shape (the user chose 2); not done, flagged to the user.
  - **Realism caveat:** on real healthy Wikimedia windows the slight latency flag fires 50% and 81% of the time at drift 0.05 (30% simulated), driven by the steady canary slowdown (D37) and week-a wobble (`results/iter3/real_false_alarms.csv`). The weak flags that win in simulation are the ones most exposed to the realism gap.

### D36. One reward unit across misspecified worlds (2026-11-14, proposed by Claude, confirmed by the user the same day)
- **Decision:** in the misspecification test (D28), every true world prices user harm in the assumed (main) world's unit: outage minutes divided by the main scenario's critical bug reaching everyone (4.9% excess errors × 60 min = 2.94 full-outage minutes). The true world gets `CanaryParams.reward_unit` = the assumed world's `cost_unit`. The completion values (critical or regression at 100% = −1, healthy +0.25, false rollback −0.03) stay as they are: they are a business valuation, not a measurement.
- **Why it matters:** the harm of one window is excess error rate × traffic share × minutes, divided by the unit. Normally the unit comes from the world's own critical bug. In the "milder critical bug" world (2% errors instead of 5%) it would shrink from 2.94 to 1.14 outage minutes, so the same minute of a regression at 25% of traffic would cost 2.6 times more reward there. Returns across worlds, and each method's loss from wrong assumptions, would then mix a real change with a change of currency.
- **Alternative:** rewards from the true world's own normalisation (`reward_unit` left unset). Rejected for the reason above: it changes the price of every outage minute whenever the critical bug's error rate changes, although nothing about the business changed.
- **Where:** `CanaryParams.reward_unit` (None keeps the old behaviour), `experiment.priced_like` and `experiment.run_misspecified`. The "re-solved for the true world" reference is solved with the same unit.
- **Revisit if:** the user prefers to value a critical bug by its own outage size in each world; that would also move the −1 anchor.
- **Confirmed 2026-11-14 (User).**

### D37. Post-hoc "steady canary slowdown" test world (2026-11-14, User)
- **Finding that prompted it:** in Wikimedia week b the healthy canary's mean latency ran 5.3% above main's all week (`results/iter3/real_false_alarms_notes.md`; mean log difference 0.052). That is a constant offset, not window-to-window wobble, and the simulator has nothing like it. A regression is also +5% latency, so the offset looks exactly like one. At drift 0.05 it makes SARSOP's symbols flag 2–3× more often than simulated.
- **Decision:** add one misspecification world, "canary 5.3% slower for every release" (all health states shifted by +5.3% latency on top of their own effect), assumed world = each main scenario.
- **Why all releases:** the likely cause is the canary machines or caches, which slow down any code running there.
- **Honesty:** this world was chosen *after* seeing real data, so it is not part of the pre-registered list. Code and results label it "post-hoc (added after seeing data)", and it is kept out of any summary of the pre-registered worlds.
- **Alternatives:** report it only as a finding; build a per-release offset into the main model (larger change, would alter every result).
- **Staff question:** added as question 21.
- **Update 2026-11-14:** two more healthy Wikimedia weeks (Mar and Sep 2026, D44) show the same thing: the canary is 7.7% and 6.1% slower than main all week (mean log difference 0.077, 0.059). Three of four measured weeks have a steady slowdown of 5–8%; only one has none. A persistent offset looks like the normal case, not an outlier (`results/iter4/real_false_alarms_notes.md`).

### D38. Harm in the wrong-baseline world (2026-11-14, User)
- **Decision:** in the misspecification world whose healthy error rate is 0.15% while monitoring assumes 0.1%, user harm is counted above that world's real healthy rate. A regression (0.3%) therefore does 0.15% excess harm there instead of 0.2%.
- **Reason:** harm means what users lose compared with the old version actually running; that is how it is defined everywhere else.
- **Alternative:** harm above the assumed 0.1%, which would isolate the monitoring error from the change in stakes.

### D39. Real-data SPRT test scaled to the baseline (2026-11-14, User)
- **Decision:** in the per-window false-alarm check on real data (`scripts/real_false_alarms.py`), the bad hypotheses' error rates are scaled to each window's baseline with the model's ratios (regression 3×, critical 50× the healthy rate), not kept at 0.3% and 5%.
- **Reason:** real baselines are tiny (0.001–0.016% on Wikimedia). With absolute rates any quiet window was overwhelming evidence of health, so the SPRT row no longer meant what it means in the simulator.

### D40. Wider Flagger latency grid (2026-11-14, User)
- **Decision:** add 1.02× and 1.03× to Flagger static's `max_latency_ratio` grid before the iteration 3 rerun.
- **Evidence:** with no drift the tuned gate chose 1.05×, the lowest value offered (edge warning, D33).

### D41. Pushing and publishing (2026-11-14, User)
- **Decision:** push `iter-3` (never `master`) after each finished step without asking. The glossary page stays a local file (`docs/glossary.html`), not published.

### D42. Merge iteration 3; iteration 4 on its own branch (2026-11-14, User)
- **Decision:** `iter-3` merged into `master` and pushed (merge commit "Merge iteration 3: stress tests of the result"). Follow-up work, starting with D43, goes on `iter-4` (one branch per iteration, CLAUDE.md).

### D43. Wider alphabet shortlist (2026-11-14, User; extends D35)
- **Finding:** in 4 of 22 iteration 3 scenarios the tuning picked α = 0.4, the looser of the two shortlisted "slight" lines (D35's revisit condition).
- **Decision:** per shape, keep the 2 most informative lines and add the next looser one (`experiment.ADD_NEXT_LOOSER`); the offered alphas gain 0.5 and 0.6, so a looser line exists. 7 candidates per scenario. The rule was committed before the rerun. Rerun both the sweep and the misspecification test; the solution cache version is bumped so nothing from the old shortlist is reused.
- **Alternatives:** the 3rd most informative line (rejected: probably stricter, so it would not test the edge); keep 2 and report the edge.
- **Caveat kept in view:** looser lines are the ones that misfire most on real Wikimedia windows (D35 result), so a gain here must be read with the real-data check.
- **Result 2026-11-14 (`results/iter4/sweep_*`):** 18 of 22 scenarios keep their iteration 3 alphabet, with identical results. Four pick a looser line (0.4 or 0.5) on the tuning seed; on the evaluation seed SARSOP's margin over the best tuned rule is then equal or slightly smaller (drift 0.10 main: +3.67 → +3.40 outage-minutes per 100 releases). The looser lines win by tuning-seed noise; the iteration 3 shortlist was not leaving a gain on the table.
- **Misspecification result 2026-11-15 (`results/iter4/misspec_*`):** the wider search is less robust: 25 of 28 wins (26 before), 3 significant losses (2 before); the reverse case (SARSOP planned as if metrics were clean) worsens from −1.21 to −5.18 outage-minutes per 100 releases at drift 0.10. Summary: `results/iter4/d43_findings.md`. Leads to D47.

### D44. More data searches (2026-11-14, User)
- **Decision:** two background agents: (1) real canary windows from known-bad Wikimedia releases (deploy and revert times in the Server Admin Log matched to Grafana canary-vs-main windows) plus a few more healthy weeks; (2) a broad search for new canary-vs-control or labelled-deployment datasets.
- **Scope:** web search, reading pages and small polite cached queries to already-allowed hosts; new hosts and downloads over about 100 MB need the user's approval. Each agent writes its own report under `reports/`; Claude reviews them and merges the sources into `reports/data-search-log.md`.

### D45. Status update content (2026-11-14, User)
- **Decision:** Claude refreshes only the keyword notes and the numbers table of `docs/status-update/status_update.tex` with iteration 3 results; the prose is the student's (D7). Staff questions 3 (is the evaluation evidence enough) and 20 (tuning SARSOP's labels) go in.

### D46. Iteration 4 needs an approved plan (2026-11-14, User)
- **Decision:** Claude drafts `docs/plans/iteration-4.md` (cost sweeps, Pareto plot, figures) for approval; no iteration 4 code beyond D43 before then. Project 3 (due 20 Nov) needs the student's time.

### D47. Alphabet protocol for the headline (2026-11-15; decided 2026-11-15, User)
- **Question:** the paper's headline numbers can use the iteration 3 shortlist (2 per shape, D35; `results/iter3/`) or the wider one (2 + next looser, D43; `results/iter4/`).
- **Evidence:** the wider search adds nothing measurable in the sweep (margins equal or 0.1–0.3 outage-minutes per 100 releases smaller where it changes the choice), and it is less robust in the misspecified worlds (the reverse case, −1.21 → −5.18 at drift 0.10). Its looser lines also misfire most on real Wikimedia windows.
- **Options:**
  - (a) iteration 3's protocol as the headline, and report D43 as a sensitivity check showing that wider tuning overfits;
  - (b) D43's protocol as the headline (the most thorough tuning, as the edge rule asks);
  - (c) both side by side.
- **Recommendation:** (a). The protocol was fixed before any result was seen, and widening was tested honestly. Reporting the wider search as a check shows that the choice of protocol is not cherry-picked: both are in the repository.
- **Decided 2026-11-15 (User): (a).** Headline numbers come from `results/iter3/` (2 candidates per shape). The D43 rerun (`results/iter4/`) is reported as a sensitivity check: a wider label search adds no gain and is less robust. Iteration 4 code should therefore use `ADD_NEXT_LOOSER = False`.

### D48. Iteration 4 plan approved (2026-11-15, User)
- **Decision:** build `docs/plans/iteration-4.md` steps 1–4, after a round of questions:
  - **Harm:** each episode's harm in outage-minutes, counted from the rollout start. Every window a bad release serves costs (excess error rate × share × 5 min). Reaching 100% adds the model's completion cost in outage-minutes (2.94 for a critical bug; mild and silent by their cost ratios). A rollback adds 5 minutes of residual exposure. Healthy releases cause no harm; engineer time and the in-flight penalty are not harm.
  - **Cost sweeps:** false rollback 0.01/0.1, value of shipping 0.05/1.0, mild-bug cost 0.1×/3×, time 0/0.005, around both main scenarios; SARSOP re-solved and rules re-tuned at each price.
  - **Pareto plot:** x = minutes to ship a healthy release, y = outage-minutes of harm per 100 releases; every rule setting as a point; SARSOP as a curve from re-solving with a weight on all harm; documented defaults marked.
  - **Figures:** one script from committed results; final run on the `paper-freeze` tag (29 Nov) so figures, tables and the method text describe the same code.
- **Also:** sal.toolforge.org, phabricator.wikimedia.org and wikitech.wikimedia.org were added to the environment's allowlist for the bad-release search (D44).
- **Not in this iteration:** an online solver; modelling the persistent canary offset (waits for staff question 21).

### D49. Pareto speed axis counts false rollbacks (2026-11-15, Claude; refines D48; accepted by the user 2026-11-16)
- **Problem found in a trial run:** SARSOP solved with a large harm weight (8) rolls back every release immediately. On "minutes per healthy release" it then looks fastest (5 minutes) and almost harmless, although it never ships anything.
- **Decision:** the x-axis is the expected minutes until a healthy release reaches 100%, counting a false rollback as a retry: minutes per attempt ÷ share of healthy attempts that complete. A policy that never ships gets infinity and is left off the plot (listed in the table). Minutes per attempt is kept as a column.
- **Alternative:** a third axis or a marker for the false-rollback rate (harder to read).
- **Revisit if:** the user prefers another speed measure.

### Note 2026-11-15: real bad Wikimedia releases are invisible on the canary (evidence for D17)
- The bad-release search (D44, `reports/data-search-2026-11-15-bad-releases.md`) timed 14 group1 train rollbacks (Oct 2025 – Oct 2026) and fetched canary-vs-main windows for 5.
- None shows a canary signal outside normal variation in 5xx or latency. Canary 5xx is about 0.001%, so there are 0–31 errors over 3–39 bad windows.
- The bugs that forced these rollbacks (WikiLambda, OAuth on metawiki, Wikidata entity ids) were invisible to the canary's aggregate metrics: real "silent" faults. This supports the silent state (D17) and suggests a silent share above 30% for this kind of fault. Not used to change any parameter; a staff-relevant point for the paper's discussion.

### D50. Harm below the silent-bug line on the Pareto plot (2026-11-15, Claude; accepted by the user 2026-11-16, option c; also staff question 22)
- **Found:** on the Pareto plot the rules' frontier continues below the harm of silent bugs alone (13.2 outage-min per 100 releases). It gets there by rolling back 19–99% of healthy releases: their false alarms also stop some silent bugs by luck. SARSOP never goes there. Raising its harm weight switches it straight from "catch visible bugs" (weight 5: 11.9 outage-min, 10.6% healthy rolled back) to "roll back every release" (weight 5.25). Its model knows a silent bug cannot be told from a healthy release.
- **Why the region is not a real advantage:**
  - The speed axis counts a wrong rollback of a healthy release as a retry (D49). The harm axis does not: a silent bug rolled back by chance is never retried.
  - In practice, engineers would find no cause for that rollback either, retry it, and the silent bug would ship. So harm below the line is bought by an accounting asymmetry, not by detection.
- **Shown:** a dotted line for SARSOP plus a blind coin flip that rolls back a release at the start with probability q. It is computed exactly from the simulated points, because the coin is independent of the telemetry. It reaches far lower harm than every rule setting at the same speed below the line. For example, at drift 0.05 and about 35 minutes: 5.2 against 12.0 (Kayenta default) and 10.6 (best rule). So pure chance beats the rules there. The figure's legend says that below the dashed line, harm falls only through blind rollbacks.
- **Alternatives:**
  - (a) Count retries in harm as well, with every rolled-back release retried until shipped. That is consistent, but needs a retry model for caught visible bugs, which would loop.
  - (b) Cut the plot at the line.
  - (c) Keep the region and label it (chosen). It shows the data as simulated and makes the asymmetry visible.
- **Revisit if:** the user or staff prefer (a) or (b); a staff question could ask how to treat undetectable faults in a speed/harm trade-off.

### D51. Repeated bad-release search (2026-11-16, User)
- **Decision:** keep running a small search agent in rounds, each refined from the last round's report, until it finds what the paper lacks: real per-window telemetry of a known-bad release while only the canary ran it.
- **Why that target:**
  - The 15 Nov check compared canary with main over the whole deploy-to-revert period. After scap's production stage, both serve the new code, so that comparison cannot show a difference.
  - The signal, if any, is in the few canary-only minutes, or in an error metric split by version.
- **Scope, as in D44:** search, read pages, and make small polite queries to allowed hosts. Each round has a request cap (80 Grafana requests in round 1). New hosts and downloads over about 100 MB need the user's approval.
- **When a round stops being useful:** if the leads run out, the agent reports the sourced reason why the canary-only phase cannot be observed in public data, and Claude reports back to the user rather than looping.

### D52. Work until the freeze, and merging (2026-11-16, User)
- **Until 29 Nov, freeze preparation only:** bad-release search rounds (D51), a final `/code-review`, and tidying tables and figures. No new experiments, so the numbers the paper cites stay stable.
- **Not done:**
  - modelling the persistent canary offset (it waits for staff question 21);
  - an online solver.
- **Merge:** `iter-4` into `master` now (16 Nov), so `master` carries iteration 4. A second merge at the freeze, after the final review, the `paper-freeze` tag and the figure rerun.
- **Also decided 16 Nov:**
  - Iteration 4 keywords, a harm column and the timeline go into the status update notes. The student writes the prose (D7).
  - Which figures go in the paper's main text is left for later.

### D53. Search for more production data (2026-11-17, User)
- **Decision:** after the status update, focus on finding more production data to improve the model and test the policies. This replaces D51's narrow target, the Wikimedia canary-only window. Round 1 showed it lasts only 1–3 minutes, with almost no traffic.
- **Four parallel search agents** (a small model, low effort, as before):
  1. GitLab.com's canary stage: public dashboards and the production issue tracker.
  2. Firefox staged rollouts, with public crash counts per version.
  3. Other organisations' public production monitoring with deploy or canary information.
  4. Published production statistics on bad deploys: change failure rate, severity mix, detection, mitigation time and canary practice. These calibrate the prior and the costs.
- **Scope, as in D44:** web search and reading. Small polite queries only to allowed hosts. Each agent lists the hosts it would need; new hosts are proposed to the user for approval, never worked around.
- **Freeze:** findings that would change the model or rerun experiments go to the user first (D52 says no new experiments before the freeze unless agreed).

### D54. Iteration 5 plan approved (2026-11-17, User)
- **Share of bad releases:** 5% becomes the main scenario (was 15%). Production sources put about 2–5% of deploys at causing an incident: Prime Video about 5%, a bank 2.4%, DORA elite 5%, Meta 5.4%. Claude recommended keeping 15% (one release bundles many changes) and adding 5% beside it. The user chose to switch. The 15% results stay as a robustness check.
- **Refit with a split written down first:**
  - Only the healthy noise is refitted (latency drift, error wobble).
  - Main values come from Wikimedia weeks A+B (the only real canary data); the IBM quiet days and the IPFS gateway logs set the sweep's range.
  - Bug sizes, the silent share and costs keep their sourced values, so the bad-event tests stay out-of-sample.
  - Tests use only data the fit never sees: Wikimedia weeks C+D, the IBM incidents, Firefox 151.0 and the GitLab alerts.
- **Mains:** the fitted drift and twice it. The wrong-model worlds keep their definitions relative to the new main.
- **Real-data tests:** all three, run on the refitted model:
  - IBM incidents: detection, speed and false alarms;
  - Firefox 151.0 replay;
  - GitLab's real canary false-alarm share.
- **IPFS:** the 3.9 GB download is approved over the 100 MB limit, streamed once and condensed to per-minute summaries.
- **Also decided:**
  - no online solver in iteration 5 (named as future work);
  - the data search continues until the freeze;
  - the freeze moves to Mon 30 Nov at the latest (supersedes the 29 Nov date in D48 and D52).
  - Hosts allowed on 17 Nov: github.com, raw.githubusercontent.com, lists.ubuntu.com, thevoid.community, www.githubstatus.com and status.atlassian.com, in addition to the Ubuntu, Mozilla, GitLab and paper hosts allowed earlier that day.
- **Revisit if:** the rerun or a test is not done and checked by the freeze. The paper then keeps the existing results as its headline and reports the finished parts as extra checks.

### D55. IBM replay also from the incident's start (2026-11-17, Claude; post hoc, user to review)
- **Found while testing the replay** (before any IBM test data was run): the model holds health fixed for a whole rollout, as a bad release is bad from its first canary window. After many calm windows, a belief policy (SARSOP, B7) almost rules a bug out, so a failure that starts later takes about as many windows to show. SPRT recovers faster, because it restarts its sum after each "progress". The finding is recorded in `tests/test_replay.py`.
- **Consequence for T2:** the pre-registered run starts 90 minutes before each IBM incident, so it measures detection of a failure that begins mid-rollout. That is a case the model does not plan for and that favours rules that forget.
- **Decision:** keep the pre-registered run unchanged and report it, and add a variant labelled **post hoc** that starts at the incident's start. That variant matches a bad release, which is bad from the start of its canary. The variant's false alarms are not measured (no healthy windows before the start); false alarms come from the pre-registered run only.
- **Revisit if:** the user prefers reporting only the pre-registered run.

### D56. Code review of iteration 5: keep the fitted drift, fix T2/T3 (2026-11-18, Claude; user to review)
- **Finding:** `noise_fit.detrended_sd` takes differences between consecutive *remaining* rows. In the Wikimedia fit, the incident windows (top 5% of main's error rate) were removed first, so 56 (week A) and 67 (week B) of about 1,880 differences span a gap. Counting only adjacent 5-minute windows gives τ = 0.044 instead of 0.049 (week A) and 0.020 instead of 0.021 (week B); pooled, **0.034 instead of 0.0373** (8% lower).
- **Decision:** keep 0.0373. The pre-registration specifies "SD of first differences ... as in `scripts/wikimedia_canary.py`" and the code does exactly that; changing the estimator after seeing results would break the pre-registration and cost about 12 hours of reruns. The difference is small against the range already tested: the sweep runs drift 0, 0.0373, 0.0746 and 0.34, and SARSOP wins at each. The findings report 0.034 as a sensitivity.
- **Fixed (no result changed):** the estimators' edge cases (a negative log argument, a missing estimate read as 0), the duplicated window calibration in the replay, and the figures' second copy of the main drifts. `noise_fit.json`, T1 and every figure regenerate byte-identical.
- **Fixed and rerun:** T2 dated an alarm by the end of its triggering window but compared it with the incident's start using "<", so an alarm triggered by the last calm window counted as a 0-minute detection; and an alarm on a segment's last window could count as neither. Now a false alarm is one whose triggering window ended by the start; any later alarm is a detection. T3 reported a rollback before any evidence as hour 1 (now 0) and rebuilt models for every run. Effect of the rerun (18 Nov): SARSOP's pre-registered T2 numbers are unchanged (6.9%/7.4% detected, 1.27/0.68 false alarms per 100 calm windows); some rules gain up to 5 detected incidents in the post-hoc variant; the T2 verdict (a tie) stands. T3's output is identical.
- **Left as pushed:** two commit subjects of 51 and 52 characters.
- **Revisit if:** the user prefers refitting with adjacent windows only and rerunning iteration 5 (about 12 hours of computing).

### D57. Paper-improvement plan (2026-11-18, User)
- **Context:** the user postponed the freeze ("there is no point in freezing this early") and asked what would make the paper more useful and impressive. The research report `reports/Improving the canary POMDP paper.md` found that the rubric gives 60 of 100 quality points to clarity and none to novelty, and that the evaluation is already strong; the weak spots are presentation and explaining where the margin comes from.
- **Decision (the user agreed to every item proposed):**
  - **From committed results, no new simulation:** an ablation ladder (QMDP/FIB, B7, SARSOP on fixed and tuned symbols, SPRT); a value ceiling (best telemetry-blind plan, an oracle that sees visible bugs, full information) giving each policy's share of the attainable gain, plus the evidence each alphabet keeps; a statistics package (Holm correction over the reported margins, equivalence tests for ties, block and cluster bootstrap for the real-data tests, Wilson intervals); figures (model diagram, practitioner scorecard, simpler Pareto, one forest plot of margins, one row of policy maps, belief traces with SPRT's decision times); a check of the 50%-stage policy map and of the rollback region's convexity.
  - **New experiments approved:** (1) a CUSUM baseline (Page 1954: an SPRT whose sum resets at zero, so it forgets earlier calm windows), tuned on the tuning seed like every rule and run on the mains and the IBM replay; its IBM numbers are post hoc. (2) A per-stage decision table distilled from SARSOP's policy, evaluated as a policy on the same seeds. (3) Baseline tuning repeated on extra tuning seeds for the mains.
  - **Not taken now:** the mid-rollout onset hazard (D16 stays). CUSUM tests the same question more cheaply: if it beats SARSOP on IBM but loses in the static-health simulator, the IBM tie is attributed to the static-health assumption.
  - **Dates:** no new experiments after Fri 27 Nov; final review, `paper-freeze` tag and figure rerun by Sun 29 Nov (supersedes D54's 30 Nov). Merging into `master` still needs the user's OK (D52).
- **How:** new code goes into separate scripts that reuse the cached iteration 5 solutions, so the existing results and the solution cache stay valid.
- **Revisit if:** CUSUM matches SARSOP in simulation (then the "why a POMDP" argument needs rethinking), or the experiments are not done by 27 Nov (report the finished parts only).

### D58. Refit the drift from adjacent windows and make it the headline (2026-11-24, User; supersedes D56)
- **Question (from the D56 code review):** the pre-registered estimator took differences between consecutive *remaining* windows, so differences across removed incident windows inflated the drift. Keep the pre-registered 0.0373 (D56, Claude's recommendation) or refit?
- **Decision (user):** refit with differences between windows exactly 5 minutes apart only (`noise_fit.detrended_sd(times, step)`, `scripts/fit_noise.py --adjacent-only`), in every fit source (Wikimedia A+B, IBM quiet days, IPFS). Result: tau 0.0344 (was 0.0373); noisy main 0.0688 (twice the fit, as D54's rule); error wobble 0.4628 and every other value unchanged; sweep drift values 0, 0.0688, 0.3359; wrong-model drift 0 and 0.3626.
- **New calibration** `CANARY_CALIBRATION=iter5r` writing to `results/iter5r/` and `figures/paper/iter5r/`; `iter5` stays as committed.
- **Headline:** iter5r. The pre-registered iter5 results are reported as robustness. The paper states that the estimator was changed after a code review found the gap bug, i.e. after results were seen (not pre-registered).
- **Rerun scope:** everything, most important first: mains and sweep, wrong-model worlds, CUSUM, T1-T4, the D57 analyses (value ceiling, points table, policy structure, statistics, tuning seeds), prices, Pareto. Anything unfinished by **Sat 28 Nov noon** keeps its iter5 result, labelled (this extends D57's Fri 27 Nov cut-off by half a day).
- **Revisit if:** the rerun changes a qualitative conclusion (then the paper reports both and explains).

### D59. Paper format and freeze process (2026-11-24, User)
- **Template:** IEEE two-column conference (`IEEEtran`); the proposal's jmlr2e style and its running head are dropped.
- **Figure text:** titles and in-plot notes written by Claude stay; the AI disclosure says so.
- **AI disclosure** names Claude Opus 5.5 and Claude Fable 5.2, each with its uses.
- **Repository:** stays private; the paper gives no code link, so it must be reproducible from its text.
- **Ed:** no post; defaults: 6 pages include the references, a short disclosure table at the end, captions in the student's words.
- **Main-text figures:** model diagram, scorecard, zoomed Pareto, forest plot of margins; policy-map row only if it fits; tables: model and parameters, ablation ladder, real-data tests; the rest to an appendix.
- **D55:** the IBM from-start variant stays, labelled post hoc.
- **D31:** closed; human reports of silent bugs are future work.
- **Freeze:** "regenerate on the tag" means rerunning the analysis steps from saved solver outputs (SARSOP re-solves are not byte-identical), through one driver command. After the code review passes and the regeneration check is clean, Claude may merge `iter-4` into `master` and push `master` and the `paper-freeze` tag (by Sun 29 Nov). Stale 13 Nov agent worktrees are removed after checking their commits.

### D60. MongoDB alert-noise test T5 (2026-11-24, User)
- **Data:** MongoDB Performance Test Result Dataset (ICPE 2022 data challenge, Zenodo 5138516, CC BY 4.0, 3.07 GB): CI performance results with automatically detected change points and engineers' triage decisions. Download approved over the 100 MB limit.
- **Test:** the share of automated change-point alerts that engineers triaged as not a real regression, beside GitLab's 27-67% (T4) and the simulated wrong-rollback rates. The definitions are written into `docs/plans/t5-mongodb-preregistration.md` and committed before the triage labels are read.
- **Not done:** replaying our policies on the CI series (benchmarks are not canary traffic).
- **Revisit if:** the data lacks usable triage labels (then T5 is reported as not possible).

### D61. Offset-aware model as a post-hoc extension (2026-11-24, User)
- **Why:** under the D58 headline fit, the post-hoc world where the canary is 5.3% slower for every release (the steady healthy offset T1 measured in Wikimedia data) became a loss: SARSOP rolls back 6.5% of healthy releases and is 3.66 outage-min/100 behind Flagger's documented default (`results/iter5r_findings.md`). Re-solved with the offset known, the loss disappears, but a deployer does not know the offset in advance.
- **Decision:** add a hidden factor "canary offset" taking 0 or +5.3% latency, prior 50/50, fixed within a rollout, so the state becomes health x offset x stage (56 states). Evaluate at both iter5r mains in the true worlds without an offset and with +5.3%.
- **Alternatives:** assume +5.3% fixed (shows only the cost of a wrong assumption); estimate the offset from an A/A warm-up (needs a warm-up length); three offset values {0, 3, 6%} (84 states).
- **Status:** a labelled post-hoc extension; the headline model and numbers (D58) do not change. Reported as the answer to the main limitation.
- **Revisit if:** it costs more than about 0.5 outage-min/100 in the no-offset world, which would mean it is a trade-off rather than a fix.

### D62-D66. Post-hoc additions after the 24 Nov data search (2026-11-24, User)
- **D62:** P(bad) = 1% at both mains. Sources found on 24 Nov give 0.4-0.9% per single change and far more per bundled release (`reports/data-search-2026-11-24-summary.md`).
- **D63:** T3 relabel. Mozilla's meeting notes show 4 of T3's 8 good releases were held at 25% (`reports/data-search-2026-11-24-firefox-labels.md`). The pre-registered T3 stays as it is.
- **D64:** a Flagger row at threshold 5, the median of 23 public configs, against the docs example of 10 (`reports/data-search-2026-11-24-canary-configs.md`).
- **D65:** Rust (33%, 24.9-42.3%) and .NET noise-share rows. For .NET the unit is a closed regression issue created 2023-2025: noise = labelled "Noise", real = closed without it; "Look Again" and open issues are reported but excluded. The definitions are committed before the extraction.
- **D66:** a Kubernetes #144231 figure (pods DELETE latency over 32 runs) as an optional figure, second to cut after the policy map.
- **All:** labelled post hoc in tables and text.

### D67. Network approvals, search pace and order (2026-11-24, User)
- **Approvals:** every host in `reports/data-search-blocked-hosts.md` plus the 200 MB canary benchmark (Zenodo 24021904); not the 2.3 GB package. The request is sent only after the user says they are at a computer, because the prompt cannot be answered from the phone app.
- **Search:** continuous background rounds until Sat 28 Nov noon. New data after that is future work only (D58).
- **Order:** D61, D62, D63, D64, D65, D66. Whatever is unfinished by Sat noon becomes future work.

### D68. Fair real-data tests after T2 (2026-11-25, User)
- **Why:** SARSOP wins clearly in simulation, but not on the IBM incidents (T2). The user asked how to win fairly.
- **Decision:** run the variants written in `docs/plans/real-data-fair-tests.md`, committed before any run.
  - V1: the D61 offset model on IBM, which is held out.
  - V2: SARSOP and every rule calibrated to IBM's quiet days (tau 0.3359, s 0.6372, the 22 Nov pre-registered fit, disjoint from the incidents), with the rules re-tuned the same way.
  - V3: both together.
  - Optional operating curves.
  - A Wikimedia consistency check, labelled as not independent.
- **Fairness rules:** written first; the fit data is separate from the test data; the rules get the same calibration; every variant is reported; the pre-registered T2 stays primary; nothing is added after the plan.
- **Rejected:** tuning SARSOP on the incidents; changing T2 or T3; modelling onset mid-rollout (no time; future work, D31).

- **Outcome (25 Nov):** V1-V3 and the Wikimedia check ran once each (`results/iter5r_findings.md` section 6). No variant makes SARSOP better than most tuned rules on IBM: the usual result is a trade-off (fewer false alarms, fewer detections). Under V2 three re-tuned rules (CUSUM, CodeDeploy, SLO burn rate) are better than SARSOP. The offset model removes most Wikimedia false rollbacks (74% to 20% of healthy 2-hour segments, fitted drift). Step 3 (operating curves, run the same day since V2 and V3 had finished): SARSOP's operating point barely moves with its false-rollback cost (4.6-5.1% detected, 0.70-0.82 false alarms per 100 calm windows); at the same false-alarm rate the best SPRT setting detects 12.0% against 5.1% (interval of the difference -12.0 to -1.7 points), a "no clear difference" under the rule only because its false-alarm point is 0.005 higher.
- **Analysis detail fixed before the summary ran:** the post-hoc from-start segments have no calm windows, so their verdict uses the detection interval only.
- **Would reopen:** nothing within the freeze; onset mid-rollout and offset fitting per deployment stay future work.

### D69. Reviewer batch (2026-11-25, User)
- **Why:** the review analysis (`reports/peer-review-preemption.md`) found that the main weakness reviewers will raise is the IBM result. Other gaps: practical units, a list of what was pre-registered, compute and reproducibility, figure legibility.
- **Decision:** the user chose all of it.
  - Five tables from existing results.
  - E1, an onset model: hazard 0.2% per window as the main value, 0.02% as a check, neither fitted on IBM. Tested on IBM (both calibrations) and in simulation with and without onset.
  - E2, the published Kayenta-judge generator as an independent synthetic simulator. The user chose it after being told it is synthetic, not real.
  - E3, IBM at 5% and 25% stages.
  - Settings are fixed in `docs/plans/reviewer-batch-preregistration.md` before any run.
- **Also:** the user, now at a computer, approved the 29 blocked hosts (two requests, because the server takes at most 20 hosts per call) and the 200 MB Zenodo 24021904 download, closing the D67 approval.
- **Rejected:** fitting the onset hazard on the IBM incidents (that would train on the test set); calling E2 real data.
- **Would reopen:** nothing before the freeze; the outcome is added here.

### D70. T6: Mozilla Perfherder as a real labelled test (2026-11-25, User)
- **Why:** the D69 searches found no public canary-vs-baseline data with labels. The best real labelled lead is Mozilla's performance alerts: real series around real code changes. Sheriffs triage them as backed out or fixed (a real regression) or invalid (noise). Regression shifts are +1-9%, close to our +5% mild bug.
- **Decision:** the user chose to add T6, after being told the limits:
  - before/after data, no canary arm or staged exposure;
  - the latency channel only;
  - about 84 positives;
  - negatives conditional on an alert having fired.
- **Fixed before the full pull:** `docs/plans/t6-perfherder-preregistration.md`. An agent had looked at 12 example series during the feasibility check; nothing is tuned on them.
- **Rejected:** a report-only use (it would not test the method); waiting for canary data (none found).
- **Would reopen:** nothing before the freeze.

### D71. Latency-only correction to T6 and E2 (2026-11-25, User)
- **Why:** T6 and E2 have no error counts, and their plans fed every window the healthy error count. Our mild bug also raises errors, so this reads as evidence against a bug. SARSOP's belief in a regression collapsed even though 82% of the windows after a real regression were latency-flagged. The flaw is in Claude's plan, not in the data.
- **Decision:** the user chose to rerun both with latency-only evidence.
  - The error channel is summed out of the model.
  - SARSOP is re-solved; B7, SPRT and CUSUM keep their settings.
  - Policies that read raw latency are reused unchanged.
  - Written first in `docs/plans/latency-only-correction.md`; the original results stay and are reported first.
- **Rejected:** reporting only the flawed numbers (they would mislead); dropping T6 (it is the only real labelled test besides IBM).
- **Would reopen:** nothing before the freeze.

### D72. More real labelled data: T6b and T7 (2026-11-26, User)
- **Why:** the user wants more real data points. A search found about 41 more labelled real regressions in four more Perfherder suites. It also found about 50-70 Nightly crash regressions: Bugzilla bugs marked topcrash and regression with a regressed_by link and a crash signature.
- **Decision:** the user chose both.
  - T6b runs the T6 pipeline on the four suites with the latency-only mapping (`docs/plans/t6b-perfherder-more-frameworks.md`).
  - T7 tries the Nightly crash regressions; its plan is written before its data is assembled. The user was told it is the riskiest to finish and defend: each bug needs mapping to its first bad build, and there are raw crash counts but no user counts.
- **Rejected for T6b:** pooling it with T6 (it is reported separately so T6 stays as registered).
- **Would reopen:** T7 is dropped if its data cannot be assembled by Fri 27 Nov 18:00 UTC.
- **Outcome of D70-D72 (26 Nov):** all at the fitted drift; real regressions flagged, then noise flagged; findings section 8.
  - **T6, registered mapping:** SARSOP 3.9% and 3.9%, an artefact of the neutral error channel.
  - **T6 corrected (D71):** SARSOP 41.6% and 11.5% against the tuned SPRT's 39.0% and 12.3%.
  - **T6b:** SARSOP 44.7% and 12.0% against 39.5% and 4.3%.
  - **T7:** 13 cases; SARSOP 61.5% and 23.1% against 69.2% and 30.8%.
  - **Overall:** no clear difference against the tuned SPRT or CUSUM anywhere. SARSOP flags later.

### D73. T8 Rust and T9 Chromium (2026-11-26, User)
- **Why:** more real labelled data from projects other than Mozilla, after the newly allowed benchmark hosts (perf.rust-lang.org, chromeperf.appspot.com) turned out to be reachable.
- **Decision:** the user chose both.
  - T8 Rust: about 81 real (fixed or accepted) and 33 noise triage entries of 2025; wall-time series.
  - T9 Chromium: alerts with a filed bug against ignored alerts of 2024, in spite of the warnings: a filed bug is not proof the regression was real, and the series API failed on 2 of 3 tries.
  - Plans in `docs/plans/t8-t9-rust-chromium-preregistration.md`; T9 is time-boxed to Fri 27 Nov 18:00 UTC.
- **Rejected:** hand-editing Rust labels (the keyword classifier is used as it stands); Chromium positives restricted to fixed bugs (the issue tracker is not reachable).
- **Outcome of D69 (26 Nov):** findings section 7.
  - **E1 simulation:** the onset model costs nothing without onset.
  - **E1 on IBM, headline calibration:** better than the tuned SPRT, CUSUM, B7 and Kayenta, worse than Argo at the fitted drift (4/1/5); 5/0/5 at 2×.
  - **E1 on IBM, IBM calibration:** CUSUM and CodeDeploy better (0/2/8).
  - **E2 (synthetic):** says little either way.
  - **E3:** the stage does not change T2.
  - **Tables and figure audit:** done.
- **Outcome of D73 (26 Nov):**
  - **T8 (Rust):** SARSOP 16.2% and 6.1% against the tuned SPRT's 11.2% and 3.0%; no clear difference anywhere.
  - **T9 (Chromium):** not completed. Only 8 of 150 ignored alerts passed the drop rules (under the planned 30 per class), so it is reported descriptively and has no paper row.

### D74. Onset model on the real tests, pooling, operating curves (2026-11-26, User)
- **Why:** after four search rounds (three with Gemini) found no new usable data, the user asked what would help the paper most. Each real labelled test on its own ends in "no clear difference", and the onset model (D69, E1) is the only SARSOP variant that beat most tuned rules on real data (IBM).
- **Decision:** the user chose all four proposed items:
  - A: onset-aware SARSOP (q 0.002, check 0.0002, as in E1) on T6 (corrected), T6b, T7 and T8;
  - B: a pooled analysis over those four tests (case-weighted primary, equal-weight secondary) with a forest figure;
  - C: matched operating curves on the Mozilla data (SARSOP at four false-rollback costs, static and onset, against the SPRT and CUSUM grids; wrong-flag budgets of 5%, 10% and 15%);
  - D: a related-work check of the novelty claim.
- **Plan:** `docs/plans/d74-onset-real-pooled-curves.md`, committed before any solve or replay.
- **Rejected:** more data searching (four rounds found nothing new); new simulation scenarios.
- **Reopen if:** a part cannot finish by Sat 28 Nov noon; it is then reported as not completed.
- **Outcome (26 Nov):** findings section 9.
  - **A, onset SARSOP against the tuned SPRT at the fitted drift:**
    - T6: +15.6 pts detection and +3.4 pts wrong flags.
    - T6b: +26.3 and +4.3.
    - T8: +7.5 and +3.0.
    - T7: -7.7 and -7.7.
    - Verdict: "no clear difference" against SPRT, CUSUM and B7; better than the Flagger gates on T6/T6b and Argo on T7.
  - **B, pooled (208 real, 496 noise):**
    - Onset: +13.0 [8.2, 17.8] detection, +3.2 [0.8, 5.8] wrong flags.
    - Static: +3.4 and +0.8.
    - Verdict: "no clear difference".
  - **C, Mozilla:**
    - No SPRT or CUSUM setting in the grid flags more than 42.6% of regressions. The onset SARSOP reaches 58.3% at 14.2% wrong flags.
    - The pre-registered budget verdict at 15% is "no clear difference" (+15.7 detection, +3.1 wrong flags, interval -0.4 to +6.2).
  - **D:** the related-work check is in `reports/related-work-check-2026-11-26.md`. Hedge the novelty claim.

### D75. Final batch before the freeze (2026-11-26, User)
- **Question:** what work is left that would still improve the paper, and what is missing? The user set this as the session goal after D74.
- **Plan:** `docs/plans/final-batch-2026-11-26.md`.
  - 12 gaps, each checked in the repository.
  - Three groups of work:
    - analyses with no new solves, before Sat 28 Nov noon;
    - the paper package (no prose);
    - the freeze.
  - Six decisions for the user.
- **Key gaps:**
  - The prose budget is about 3,000-3,300 words if references count, not 4,000-4,500.
  - 19 post hoc scripts are outside `run_all.py`.
  - The AI-disclosure list in D59 does not match the record:
    - Sonnet-class subagents and Gemini search rounds are not named;
    - no commit shows Fable 5.2.
  - Nine bibliography entries are unverified.
  - The forest figure and the per-1,000 table are not wired into the paper.
- **Recommended:**
  - a threshold-free evidence audit (case-level AUC) plus reference rows and a leave-one-test-out check;
  - the paper package P1-P9;
  - the freeze as in D59.
- **Decision (26 Nov, user):**
  - **Calendar** (amends D59's dates; the user starts the prose in about 72 hours):
    - experiments stop **Sun 29 Nov noon**;
    - freeze on **Mon 30 Nov morning**.
  - **Held-out test:** the Besbes et al. Mozilla dataset (Zenodo 14642239, 1.1 GB, CC BY 4.0) is approved.
    - Why: the live Treeherder API serves alerts only from about Aug 2025. T6 already used 25 Nov 2025 to 25 Nov 2026, leaving too few unused cases (talos, Aug-Nov 2025: 1 backed out, 8 fixed, 17 invalid).
    - Its own plan is written before any outcome is looked at. If the data cannot be replayed, the test is dropped and reported as such.
  - **Analyses:**
    - all three planned analyses (A1-A3);
    - the extras: #2 SARSOP operating curve, #4 worked example figure, #5 GLR-CUSUM, #7 cross-fitting;
    - #3 offset+onset model, only if a 1-hour trial solve converges.
    - Not done: semi-synthetic injection (future work).
  - **The six plan decisions,** all as recommended:
    - add the post hoc scripts to `run_all.py`;
    - the student compiles on Overleaf;
    - allow api.crossref.org for bibliography checks;
    - the per-1,000 table replaces the scorecard figure;
    - the disclosure names Claude Opus 5.5 (main sessions), the Sonnet-class Claude model (subagents) and Gemini (three data-search rounds). This amends D59, which named Opus 5.5 and Fable 5.2; Fable is dropped unless the student used it elsewhere.
- **Reopen if:** an item cannot finish by Sun 29 Nov noon. It is then reported as not completed.
- **Outcome (26 Nov):** `results/iter5r_findings.md` section 10. Every item finished before the stop.
  - **Held-out T6h (pre-registered; 88 real, 203 noise):**
    - Onset SARSOP minus tuned SPRT: +19.3 [11.4, 28.4] pts detection, +9.4 [5.4, 13.8] pts wrong flags.
    - The predicted extra detection replicates. The D68 verdict is "no clear difference", and the +5-point non-inferiority margin is not met.
    - Static SARSOP: +12.5 [2.3, 22.7] detection, +1.0 [-4.4, 6.4] wrong flags; also "no clear difference".
  - **A1, AUC audit (pooled T6-T8):**
    - Onset P(bad) 0.655 ranks better than CUSUM (+0.054 [0.027, 0.084]) and the static model.
    - On T6h every contrast is "no clear difference".
    - A GLR detector on the raw values ranks best (0.695): the symbol alphabet loses evidence on real benchmark series.
  - **A2, A3:** reference rows added. Leaving out any one test keeps onset minus SPRT detection between +10.0 and +16.4, each interval above 0.
  - **#2:** the planning prior barely moves SARSOP's operating point (static 41-44% detected at 9-12% wrong flags), so it is no smooth knob.
  - **#5, #7:** GLR reaches 68% at 14.4% wrong flags. Under cross-fitting, static SARSOP ties SPRT and CUSUM at 15%, GLR beats it, and onset SARSOP has no qualifying setting.
  - **#4:** worked example on T6 cases 46547 (regression) and 48878 (noise).
  - **#3:** the model has 56 states, not the plan's 112: the onset adds transitions, not states. The 1-hour trial passed the gate (relative gap 2.2e-3); the 2× drift solve's gap is 3.2e-3. On IBM's pre-registered segments at the fitted drift it detects 12.6% with 0.70 false alarms per 100 calm windows (onset only: 10.9%, 1.60): better than 4 tuned rules, worse than none. Against onset only: detection +1.7 [-2.3, 6.3], false alarms -0.89 [-1.21, -0.61]. At 2× drift little changes. From the incident start (post hoc) the rules detect more in 8 of 10 comparisons.

### D76. Six more items before the stop (2026-11-26, User)
- **Why:** asked what would still improve the project regardless of the freeze, Claude proposed six items aimed at three D75 weaknesses: the symbol alphabet loses evidence (the GLR on raw values ranks best), SARSOP's operating point cannot be dialled, and the onset model's extra wrong flags on T6h.
- **Decision (26 Nov, user, via `/goal`):** do all six:
  1. raw-number filtering with SARSOP's plan, and a fine 12-level alphabet as the stronger version;
  2. offset+onset SARSOP on T6, T6b, T8 and T6h;
  3. a threshold dial on SARSOP's belief, and a wider false-rollback price sweep;
  4. known regressions injected into real calm series;
  5. a claims hierarchy for the paper;
  6. repeatable SARSOP solves (a policy manifest, a determinism test, gap-based stopping for new solves).
- **Plan:** `docs/plans/d76-analyses.md`, committed before any run. All items are post hoc.
- **Alternatives:** stop at D75 and freeze (rejected by the user's goal); a per-stage grid solve with continuous observations instead of the fine alphabet (2-3 days to build and check, too long before the stop).
- **Reopen if:** an item cannot finish by Sun 29 Nov noon; it is then reported as not completed. The freeze date (D75) is unchanged.
- **Outcome (27 Nov):** `results/iter5r_findings.md` section 11; ranked in `paper/CLAIMS.md` (E4-E10).
  - **#1 raw numbers:**
    - Simulation: mild bugs shipped 1.9% to 0.8%, −0.19 ± 0.02 outage-min/100.
    - Real tests: ranks regressions better (AUC +0.050 on held-out T6h) and cuts pooled noise flags by 4.2 points at equal detection ("better" than the tuned SPRT), but not on T6h. On injected calm series it raises 3-8 points more false alarms.
    - Fine alphabet: little gain on Mozilla (the latency-only solves end at gaps of 3-9%); on IBM it halves the onset policy's false alarms.
  - **#2 offset+onset on Mozilla:** the prediction failed: +6.2 [2.8, 9.7] points of wrong flags against onset alone.
  - **#3 dial:** a threshold on static P(bad) beats the best GLR setting at 10% wrong flags on Mozilla (+11.3 [3.5, 19.1]). The price sweep is flat over costs 0.003-1. No dial works on T6h.
  - **#4 injection:** at 10% false alarms the offset+onset belief detects 57% of 5% slowdowns against 11% for CUSUM and GLR. 15% and 20% budgets were added post hoc (plan addendum), because most families had no setting within 10%.
  - **#5:** `paper/CLAIMS.md`.
  - **#6:** `results/iter5r/solution_manifest.csv` (712 policies: 601 repeatable, 111 stopped by their time limit), a determinism test, and a freeze-check step.
  - **IBM (#1, #3):** raw numbers double or triple false alarms on the pre-registered segments. The 12-level onset policy halves them at equal detection (11.4%, 0.74 per 100 calm windows; better than 3 tuned rules, worse than none). The dial cannot reach 1 false alarm per 100 calm windows except with offset+onset.

### D77. Figure relabelling and three additions on freeze day (2026-11-30, User)
- **Why:** four role-played readers misread the same figures (`reports/Paper figures for skimming reviewers.md`): the forest-plot sign, undefined jargon, an overview panel that contradicts its neighbour without saying so, an injection figure that overclaims, units that never become concrete, and status shown in one figure only. The two PhD readers also asked for three things the paper lacks: a solver certificate, a check on whether the ladder's lookahead gap is really stage-dependent thresholds, and a real-data comparison with thresholds chosen on data the score never sees.
- **Decision (30 Nov, user, via `/goal`):** do the report's relabelling items 1-10 and its three additions (items 11-13). Item 14 (a classmate staff test) is the student's.
- **Plan, fixed before any run:**
  1. **Bounds and returns (item 11):** for both main scenarios, plot on one value axis the BAWS lower bound, SARSOP's final lower and upper bounds, FIB and QMDP upper bounds, the blind, visible-oracle and full-information references (`value_ceiling.csv`), and the simulated return ± 2 SE of SARSOP and the tuned rules. No new solve. Prediction: the simulated SARSOP return lies within 2 SE of its bound interval, and the order BAWS <= SARSOP lower <= upper <= FIB <= QMDP holds (as checked in `sweep_checks.json`).
  2. **Per-stage belief thresholds (item 12):** three new belief rules, each tracking the exact belief and never looking ahead:
     - per-stage roll-back threshold, no hold (B7 with one threshold per stage);
     - per-stage two thresholds with hold (progress below the lower, roll back above the upper, hold between), on the rules' default 9 symbols; compared with SARSOP on the same 9 symbols;
     - the same two-threshold rule on SARSOP's tuned alphabet; compared with SARSOP.
     Tuned by coordinate descent (start from the tuned B7, 3 sweeps over stages, thresholds on 25 values evenly spaced in log-odds from 0.001 to 0.999) on the tuning seed with 1,000 releases per health, 5 times the rules' usual 200: generous to the rules, so a remaining gap is a conservative estimate of lookahead's value. Reported on the evaluation seed (1,500 per health), paired with SARSOP, as share of attainable gain and outage-min/100. Prediction (from CLAIMS S1): SARSOP keeps a gap over every per-stage rule. If the two-threshold rule closes it, the ladder takeaway becomes "a stage-aware belief rule captures the gain; SARSOP finds its thresholds without tuning", and S1 is softened.
  3. **Held-out matched budget (item 13):** each family's setting is chosen on Mozilla T6 + T6b (fitted drift; the best detection with wrong flags at most 10% or 15%, as D75) and scored on T6h (May 2023 to May 2024, disjoint in time). Families: SPRT, CUSUM, GLR on raw values, the dial on static and onset P(bad) (symbols and raw), and static and onset SARSOP as solved. The bootstrap resamples both the selection cases and the T6h cases (alert summaries, the incident unit) and redoes the selection inside each resample (2,000 resamples, seed 79). Verdicts use the D68 rule. Prediction: none; this is descriptive.
- **Status:** all three are post hoc and labelled so in every figure and table.
- **Alternatives:** freeze this morning with the figures as they are (rejected by the user's goal); cut the three additions and only soften captions (the report's fallbacks; kept for any item that fails).
- **Freeze:** moves from Mon 30 Nov morning to after this work (code review, clean regeneration, `paper-freeze` tag, merge and push as D59/D75). The paper deadline (Fri 4 Dec) is unchanged.
- **Reopen if:** a run cannot finish today; the report's fallback for that item is used instead.

- **Paper plan (30 Nov, user asked for an up-to-date, non-repeating template):** `paper/SECTION-PLAN.md` replaces the 18 Nov template. Each result has one home section. The body has seven floats: Fig. 1 overview, model diagram, Table I model, Table II per 1,000, the 72-margin forest, the real-data forest, and Table III (the real-data checks that no figure shows). The ladder table, bounds, full ladder, Mozilla curves, injection, worked example, scorecard and belief traces go to the appendix. `key_results.pdf` is not used, because every row repeats a body float. The model table gets a Source column instead of decision numbers. Reopen if staff say appendices are not read; the cut order is in the plan.
- **Outcome (30 Nov):** `results/iter5r_findings.md` section 12.
  - **Bounds (item 11):** the final SARSOP gap is 0.05%; the simulated return lies within 0.1 outage-min/100 of the bounds (figure `bounds.pdf`, appendix).
  - **Held-out matched budgets (item 13):** chosen on Nov 2025-26 alerts, every method flags about twice its noise budget on the 2023-24 alerts; SARSOP, SPRT and CUSUM tie; the in-sample GLR lead disappears (68% to 38% detected).
  - **Per-stage rules (item 12):** a tuned two-threshold rule with hold reaches 88% on the rules' symbols (SARSOP 91%, still +0.27 ± 0.12 ahead) and 94% on SARSOP's symbols (SARSOP 95%, +0.15 ± 0.09, not significant; +0.51 ± 0.15 at 2× drift). The prediction held only in part; CLAIMS S1 now says most of the gain is holding with stage-dependent thresholds, which planning finds without a search.
  - **Presentation:** three rounds of trial drafts and role-played reviews (TA scores 71, 75, 72) shaped plan version 5 and the figure set.


### D78. Merge before the regeneration check; the student writes in Overleaf on master (2026-12-02, User)

- **Decision:** merge `iter-4` into `master` (merge commit `06f8707`) right after the freeze code review, without waiting for the full regeneration check (`run_all.py --fresh --analysis-only --posthoc`), which takes most of a night. The `paper-freeze` tag still waits for a clean check. Amends D59's order (review, regenerate, then merge).
- **Why:** the student writes in an Overleaf project synced by GitHub to the default branch only (`master`), and the deadline is Fri 4 Dec. The paper's source files do not depend on the check; the only expected differences are run times (`compute.tex`, `sweep_checks.json`) and the per-1,000 table's bold, changed by the review.
- **Alternatives:** wait for the check (loses an evening of writing); upload `paper/` to an unsynced Overleaf project (loses the history used for the AI-use audit trail).
- **Process from now on:** the student's prose arrives on `master` from Overleaf. Claude does not edit `paper/main.tex` (no merge conflicts with Overleaf); fixes found by the check go on `iter-4` and are merged again, and the student is told which numbers changed. Claude may critique drafts the student pushes (numbers against `paper/NUMBERS.md` and `CLAIMS.md`, compile warnings, page fit, the section plan), but does not write the prose.
- **Freeze-review outcome:** no bug changing a reported number; three small fixes (`6d7dbed`) and one recorded caveat (`b6730ff`).
- **Reopen if:** the regeneration check finds a difference in a reported number.

### D79. Lead with concrete outcomes, not the composite score (2026-12-02, User)

- **Decision:** the abstract reports two outcomes an engineer already measures: mild-bug releases shipped (1.9% against 5.2% for the tuned SPRT) and time to ship a healthy release as a relative saving (about 22% less: 25.7 against 33.0 minutes). The composite score (outage-equivalent minutes per 1,000 releases, 14.2 better) moves to §5, after the concrete outcomes, as the pre-registered formal test. Table II (`per1000.tex`) now shows rates per kind of release and a "Time saved by SARSOP" column.
- **Why:** the student found the composite unintuitive for a software engineer deciding whether to use the approach, and minutes alone do not carry over to rollouts with other check lengths. SARSOP is at least as good as the SPRT on every component, so showing the parts needs no trade-off explanation.
- **Alternatives:** keep the composite as the headline (rejected: every trial reader asked what the unit means); the share of the attainable gain (95% against 82%), kept for the ladder in §5; per-1,000 counts for mild bugs (0.5 against 1.3), rejected as looking trivially small.
- **Caveat to state:** harm to users barely differs (46 against 48 per 1,000), so the claim is "more mild bugs caught and faster shipping", not "fewer outages"; the speed result holds at the simulated traffic per check.
- **Reopen if:** the course staff ask for a single score in the abstract.

### D80. The paper moves to its own repository (2026-12-02, User)

- **Decision:** the student writes in a new Overleaf project synced to its own private repository, `BlueDespero/pomdp-canary-paper`, created from a zip of `paper/` at `master` `fe1b274`. Amends D78's process: drafts no longer arrive on this repository's `master`.
- **Why:** the first Overleaf project, synced to this repository, never held the whole repository. Its push (branch `overleaf-2026-12-02-0335`) deleted 276 files and reverted 12 code files; only its `paper/main.tex` was merged (`fe1b274`). A further push without a conflict would have landed those deletions on `master` directly.
- **Process:** Claude reads drafts from the paper repository to review them, and pushes regenerated tables or figures there when they change, telling the student to pull in Overleaf. `paper/` in this repository stays the source of the generated files; the prose lives only in the paper repository.
- **Reopen if:** the student wants the final `main.tex` copied back here for the archive at the end.

### D81. The best rules on SARSOP's tuned symbols (2026-12-02, User; post hoc)

- **Question (the student's):** the headline compares SARSOP on its tuned 16-symbol alphabet with the SPRT and CUSUM on the default 9, so the rules play at a lower resolution. How much of the headline is the alphabet?
- **Plan, fixed before the run (`scripts/rules_tuned_symbols.py`):** tune the SPRT and CUSUM on SARSOP's alphabet with the headline protocol unchanged (the same grids, 200 releases per health on the tuning seed), score them on the evaluation seed (1,500 per health) paired with SARSOP, at both drifts. Report share of the attainable gain, mild-bug releases shipped, minutes to ship, healthy releases rolled back, and SARSOP's paired lead.
- **Prediction:** the rules improve on 16 symbols, mostly in mild bugs shipped (D77: a tuned per-stage belief rule on these symbols reaches 94%); SARSOP keeps a lead of about the size of its like-for-like lead on 9 symbols (+0.94 outage-min/100 over the SPRT).
- **Status:** post hoc; it does not replace the pre-registered headline, but the paper should report it next to the like-for-like row.

### D81 (extension, 2026-12-02, User): the trade-off frontier, fairly (post hoc)

The student asked whether SARSOP is "worse, just faster" and approved four analyses. Fixed before any run (`scripts/frontier.py`):

1. **Matched-budget frontier comparison.** For mild-bug budgets 2%, 1.5%, 1%, 0.75% and 0.5% (share of mild-bug releases shipped), with wrong rollbacks at most 0.2% (the headline SPRT's rate), choose on the *tuning* seed (500 releases per health) the fastest rule setting (SPRT or CUSUM grid) and the fastest SARSOP harm weight (0.25-8, `run_iter4.HARM_WEIGHTS`, cached solves) that meet the budget. Score both on the *evaluation* seed (1,500 per health), paired, with 95% bootstrap intervals (2,000 resamples of release indices within health) on the differences in minutes to ship a healthy release, mild bugs shipped, wrong rollbacks and harm. Both drifts.
2. **Intervals on the headline's components:** the same paired bootstrap for SARSOP against the headline SPRT and CUSUM (9 symbols), and SARSOP on 9 symbols against them.
3. **Like-for-like frontier:** item 1 with SARSOP solved on the rules' 9 symbols (the `fixed` solution of each harm-weight solve) against the rules on 9 symbols; and SARSOP's tuned alphabet against the rules on that alphabet.
4. **Rules on raw numbers:** an SPRT and a CUSUM whose window evidence is the log likelihood ratio of the window's raw error count and latency shift under the model (the D76 raw likelihood, no floor), same grids; in items 1-2 against SARSOP on its tuned symbols.

**Prediction:** at every budget SARSOP (any alphabet) ships healthy releases faster than the best rule on the same input, by several minutes, with intervals excluding zero at the fitted drift; raw-number rules are the strongest rules but stay slower than SARSOP at equal mild-bug budgets. **Reopen if** a rule input matches SARSOP's speed at some budget.

### D82. Equivalence bounds for the real-data matched-budget comparisons (2026-12-03, User; post hoc)

- **Why:** the student asked what a definitive real-data outcome would take. A clear win is out of reach with the public samples (held-out intervals about ±10-15 points), but a bounded statement is not: "at equal noise, no difference larger than X points".
- **Plan, fixed before computing:** for the held-out matched-budget comparisons of D77 (`heldout_budget.py`: settings chosen on Mozilla T6+T6b, scored on T6h; budgets 10% and 15%), add 90% bootstrap intervals (the same 2,000 resamples, seed 79) for the differences in detection and in wrong flags. Two one-sided tests at 5% (TOST, Schuirmann 1987): a pair is **equivalent within m** if the 90% interval lies inside (−m, +m). Margins: **10 points (primary)** and 5 points (secondary), for detection; the wrong-flag difference is reported beside it.
- **Caveat stated in the paper:** the margins are chosen after seeing that held-out intervals are about ±10-15 points wide, so they are a description of what the data can rule out, not a pre-registered test.
- **Prediction:** at 15%, SARSOP (static, as solved) against SPRT and CUSUM is equivalent within 10 points or close to it; nothing is equivalent within 5.

### D83. A per-series calibrated observation model on real Mozilla alerts (2026-12-03, User; post hoc)

- **Why:** on real calm latency the model's flags fire 3-5 times too often (T1), and every method flags about twice its noise budget on the held-out period (D77). Real deployment tools calibrate on each service's own baseline; our model uses one drift τ = 0.0344 for every benchmark, whose noise in fact ranges widely. The student chose to spend up to a day on whether calibrating the noise per series changes the real-data verdict.
- **Method, fixed before any run (`scripts/calibrated_real.py`):**
  - For each Mozilla case (T6, T6b, T6h; latency only), estimate the series' drift from its pre-alert windows (the 24 hours before the alert, already in each replay segment): τ̂ = 1.4826 × median absolute deviation of the latency shifts. With fewer than 5 pre-alert windows, use τ = 0.0344.
  - Snap τ̂ to the grid τ ∈ {0.0086, 0.0172, 0.0344, 0.0688, 0.1376, 0.2752} (powers of two around the fitted drift; nearest on a log scale, clipped to the ends).
  - Per grid value: SARSOP re-solved on the latency-only model with that drift and the headline alphabet (900 s limit, cached); the tuned SPRT and CUSUM settings (headline) read the default-alphabet latency-only model with that drift. Everything else as in the D71/D74 replays (fitted drift's other parameters, fixed stage, the same segments).
  - **Analyses:** (a) as-solved verdicts (D68 rule, D74 pooling and bootstrap) for calibrated SARSOP against the calibrated tuned SPRT and CUSUM, and against the uncalibrated tuned SPRT, on T6+T6b pooled and on T6h; (b) the D77 held-out matched-budget protocol with three calibrated families added (a threshold dial on calibrated SARSOP's P(bad), 40 thresholds as D76; the calibrated SPRT grid; the calibrated CUSUM grid), selection on T6+T6b, scored on T6h, budgets 10% and 15%, the uncalibrated families kept for reference.
- **Primary outcome:** (b) at 15%: calibrated SARSOP dial minus the best calibrated rule family, detection and wrong flags on T6h, with the D68 verdict.
- **Prediction (honest):** calibration lowers every method's noise flags; whether SARSOP gains relative to the rules is open. A "SARSOP better" held-out verdict would be reported as post hoc but held-out; a tie or loss is reported the same way.
- **Reopen if:** too few cases fall on some grid values to solve for (then merge neighbouring values and say so).

### D84. The headline after D81: speed at equal safety (2026-12-03; the student's choice of 2 Dec, applied to the results)

- **Decision:** the paper's simulation headline becomes "at equal mild-bug rates, SARSOP ships healthy releases about 20% faster than the best tuned rule, whatever the rule reads" (D81, figure `tradeoff`), with the pre-registered overall score (+1.42 [1.23, 1.61] outage-min/100 over the SPRT) as the formal test. It **supersedes D79's abstract numbers** ("mild bugs shipped 1.9% vs 5.2%"; "no wrong rollbacks").
- **Why:** D81 showed that the mild-bug gap depends on the rules' input (the SPRT on 16 symbols or raw numbers ships fewer mild bugs than SARSOP) and the wrong-rollback gap is not significant (0 vs 3 of 1,500), while the speed advantage holds at every matched mild-bug budget, both drifts and all three inputs (+5 to +15 minutes, intervals far from zero), and SARSOP keeps an overall lead over the strongest rule found (CUSUM on raw numbers, +0.70 [+0.57, +0.87]).
- **Status:** the frontier comparison is post hoc and is labelled so; the pre-registered overall comparison is unchanged.
- **Open for the student:** whether the trade-off figure replaces Table `tab:per1000` in the body or joins it (space).

### D85. Outcome of the freeze regeneration check (2026-12-03)

- **What ran** (`run_all.py --fresh --analysis-only --posthoc`, resumed step by step across about a dozen container restarts on 2-3 Dec): every step that feeds a number, table or figure in the paper reproduced its committed output. Differences were only row order (parallel writes) or run times, except two summaries whose bootstrap follows row order (`fair_tests_curves.csv` reproduced exactly on the committed row order; `offset_onset_decisions.csv` gives the same estimates and verdicts, intervals moving by up to 4.2 points because its input is now written sorted, and was recommitted). Figures were redrawn in the D77 STIX style with tighter wrapped labels; no data changed.
- **Not rerun** (each longer than the time between restarts; committed outputs kept, none in the paper's body): `d61_offset` (re-solves the 56-state model for over an hour), `d68_ibm` (about 8 hours), `e3_stage_run` and its summary (about 2.5 hours; appendix E3), `d76_traces` (about 4 hours at the observed rate) and `d76_ibm_replay`/`d76_ibm_summary`.
- **Tag:** D59/D78 tie `paper-freeze` to a clean check. The check is clean for everything it covered; whether to tag with these five steps documented as unrerun is the student's call (recommended: tag, with this entry as the record).
- Full step list: the scratchpad verdicts, copied into `docs/handover.md`.

### D86. A heavy-tailed latency model on the real Mozilla alerts (2026-12-03, User; post hoc)

- **Why:** D83 found that the real-data problem is the shape of the calm-window noise (occasional large jumps), not its size. The student approved one test of that diagnosis (proposal 1, 3 Dec).
- **Method, fixed before any run (`scripts/heavytail_real.py`):** the agent's latency model becomes a Student-t with 3 degrees of freedom and the same scale as the normal model (se = sqrt(σ²/n + τ²), τ = 0.0344), as the D76 raw filter's `t3` check variant. Only O changes: each latency level's probability is the t3 tail beyond the same cut-offs; the symbol rule that turns a window into a symbol is unchanged, so under the model a calm window is flagged more often than 2.3%, as real calm windows are (T1: 3-5 times). SARSOP is re-solved on the latency-only model with SARSOP's alphabet (900 s); the rules (SPRT and CUSUM grids, D83's fast replay) read the same t3 model on the 9 symbols. Analyses as D83: (a) as-solved verdicts (D68, D74 pooling) on T6+T6b and T6h; (b) the D77 held-out matched-budget protocol with the heavy-tailed families added (dial on SARSOP's P(bad), SPRT grid, CUSUM grid), selection on T6+T6b, scored on T6h, budgets 10% and 15%.
- **Primary outcome:** (b) at 15%: heavy-tailed SARSOP dial minus the best heavy-tailed rule family, and minus the best uncalibrated rule family, detection and noise flags on T6h with the D68 verdict.
- **Prediction:** the heavy tail reduces every model-based method's noise flags on the held-out period (closer to its budget than D77's ~2×); whether SARSOP gains relative to the rules is open.

### D87. The speed-at-equal-safety headline in wrong-model worlds (2026-12-03, User; post hoc)

- **Why:** D84's headline (SARSOP faster at equal mild-bug rates) was shown only in the assumed world; the student approved checking it where the model is wrong (proposal 3).
- **Plan, fixed before any run (`scripts/frontier_worlds.py`):** three pre-registered test worlds from `run_iter3.test_worlds` at the fitted drift: "latency drift 0.3626", "error wobble 0.9255", "silent share 0.6". In each, the policies keep their assumed-world models and settings: SARSOP at the nine harm weights (16 symbols, the `run_iter4` solves) and every SPRT and CUSUM setting reading raw numbers (the strongest rules, D81). The true world makes the telemetry and is priced like the assumed one (D36). The D81 protocol: for mild-bug budgets 2%, 1.5%, 1%, 0.75%, 0.5% with wrong rollbacks at most 0.2%, the fastest rule setting and the fastest SARSOP weight are chosen on the tuning releases (500 per health) in that world and scored on the evaluation releases (1,500 per health), paired, 95% bootstrap intervals.
- **Prediction:** SARSOP stays faster at matched budgets in all three worlds; the margin may shrink in the drift-0.36 world, where latency carries almost no information.
- **Addendum after the run (3 Dec, 03:20 UTC; descriptive, chosen after seeing the results):** the pre-registered budgets are reachable only in the silent-share world. In the drift world no raw-number rule keeps wrong rollbacks below 48% (SARSOP: 0.6-1.2% on the tuning releases); in the error-wobble world SARSOP's lowest mild-bug rate is 8.4% (tuning releases), above every budget. A second, descriptive comparison is added (`frontier_worlds.py describe`): for each SARSOP harm weight that meets the wrong-rollback cap, the fastest rule setting with at most SARSOP's mild-bug rate and wrong rollbacks at most 0.2%, both on the tuning releases, scored paired on the evaluation releases. It is reported as descriptive, not as a test of the prediction.

### D88. Like-for-like inputs in every reported comparison (2026-12-03, User)

- **Decision (user):** the paper compares SARSOP and the rules on the same input everywhere: 9 symbols against 9, 16 against 16, and the rules on raw numbers against SARSOP on its 16 symbols (the rules then see more, not less). Table `tab:per1000` is rebuilt in these three blocks, each block's gap and time saving measured against the SARSOP with the same input. The pre-registered pairing (SARSOP on its tuned 16 symbols against the rules on 9, D35/P) is named once as such and keeps its role as the formal test; "mild bugs 1.9% against 5.2%" is no longer quoted, because it holds only in that unequal pairing.
- **Why:** the student: "It immediately strikes me as incomparable if rules are delegated to use less expressive alphabet." A reader would discount the headline for the same reason.
- **Evidence (D81, already run):** like for like SARSOP still leads: on 9 symbols +0.94 [+0.73, +1.14] outage-min/100 over the SPRT, 6 min faster; on 16 symbols +0.96 ± 0.12 over the best rule (CUSUM); against rules on raw numbers +0.70 [+0.57, +0.87] (CUSUM). At matched mild-bug rates the rules are slower on every input (D81, `fig:tradeoff`). On 16 symbols the SPRT ships fewer mild bugs than SARSOP (1.1% against 1.9%) but takes 34 against 26 minutes and wrongly rolls back 0.53%.
- **Alternatives:** all comparisons on 16 symbols (drops the pre-registered test and the rules' usual alphabet from the body); all on 9 (most conservative, smallest lead).
- **Would reopen:** none expected; the frontier figure already compares on all three inputs.

### D89. Harm and the overall score in bad requests (2026-12-03, User)

- **Decision (user):** the paper reports harm and the overall score in **bad requests**: requests that fail because of the new version, above the healthy release's 0.1% failure rate. Latency stays a warning signal only and is not charged as harm. The student's reason: a request that is too slow hits its deadline and fails ("deadline exceeded"), so it is already counted as a bad request.
- **Why:** the old unit ("full-outage minutes, −1 = a critical bug reaching all users = 2.94 outage-minutes") was defined by the critical bug alone, so it read as if mild bugs did not count. Its size of 2.94 came from multiplying two assumptions (4.9% extra failures × 60 minutes). And "outage" has no shared definition: cloud contracts disagree (Azure counts a minute only if every request fails, Google counts one above an error-rate limit, AWS averages error rates over 5 minutes). Research (`reports/Harm units for release safety.md`) found no standard unit of harm for a bad release; the bad request, read against an error budget, is the closest thing SRE practice has.
- **Consistent with the data:** the error rates come from Wikimedia's 5xx counts, which include 504 gateway timeouts, so "failed requests" already contain requests that ran out of time.
- **Effect on the results:** none on any policy. Harm per window was already (excess failure rate) × (requests served by the new version); the old unit divided that by 6,000 requests per minute (100 requests per second, the stated traffic). Multiplying every reward by one positive constant leaves the best policy unchanged, so nothing is re-solved, retuned or rerun. 1 reward unit = 17,640 bad requests (4.9% × 60 min × 6,000 per minute). Conversion: outage-minutes per 1,000 releases × 6 = bad requests per release (SARSOP's 46 → about 276).
- **Alternatives:** % of a 99.9%/30-day error budget (259,200 bad requests; familiar to SRE readers but every number scales with the assumed SLO); keep outage-minutes with a printed definition (least work, still unintuitive); count slow requests above the healthy 99th percentile as harm (a mild bug would harm 0.34% instead of 0.2% and a critical one about 9% instead of 4.9%; changes the rewards, so a full re-solve and rerun, past the deadline).
- **Would reopen:** a reader showing that slow-but-successful requests matter on their own (then the slow-request option above).

### D90. Drop the pre-registered 16-against-9 pairing; real-data tests like for like (2026-12-03, User; post hoc)

- **Decision (user):** the paper no longer reports the pre-registered pairing (SARSOP on the 16-symbol set against rules on the 9-symbol set), not even as the formal test: "I don't think such comparison makes sense." Every comparison gives the rules the same symbol set as SARSOP or the raw numbers. This extends D88 to the real-data tests (Table `tab:realverdict`), where the replays had used SARSOP's chosen alphabet (16 symbols) against rules on the 9-symbol set: they are rerun with SARSOP on the 9-symbol set (`CANARY_SYMBOLS=9`, results in `results/iter5r_s9/`), static and onset models alike.
- **Why:** with unequal input, a lead could come from the input rather than from planning; the comparison does not answer the research question.
- **Honesty cost:** the pairing was pre-registered (D35/P). Dropping it is a post hoc change; it gave SARSOP the larger lead (+1.42 against +0.94 outage-min/100 on the 9-symbol set), so the change is conservative. The paper should say in one clause that the pre-registered comparison was replaced (the student's call how).
- **Alternatives:** keep it once as the formal test (my earlier recommendation, D88); label the real-data table instead of rerunning it.
- **Would reopen:** none expected.

## D91 — Call the objective "total cost" in tables and figures (3 Dec 2026)

- **Decided by:** the user ("I have a problem with 'Overall score behind SARSOP'… we introduced harm as a scoring unit and here we pivot to something else"), choosing the recommended option.
- **Decision:** the last column of Table `tab:per1000` is headed "Total cost above SARSOP" with a table note: the objective of Eq. `eq:objective` times C, in bad-request equivalents per release, i.e. harm plus the Table `tab:reward` prices for each check and each wrong rollback, minus the (discounted) reward for shipping a healthy release. Fig. `fig:forest` ("Total cost SARSOP saves over the best rule") and Fig. `fig:overview` ("Total cost saved over ignoring telemetry") use the same name and unit.
- **Alternatives:** split the column into harm, waiting and wrong-rollback parts (wider table, no single ranking number); drop it (the 63-of-72 result and both figures are measured in it, so it would still need explaining).
- **Reason:** harm and the objective are different quantities, and the table showed them side by side with no definition. Example: on the 16-symbol set the SPRT causes less harm than SARSOP (270 against 278 bad requests per release) but costs 86 more, because it ships later (34 against 26 minutes) and wrongly rolls back 0.5% of healthy releases.
- **Would reopen:** a reader or grader finding "bad-request equivalents" unclear.

### D92. Section IV choices and the pack format (2026-12-04, User)
- **Decided by:** the user, answering the Section IV pack's four questions, and asking for packs to be reformatted and for every review to check terms against the textbooks.
- **Decision:**
  - The repository is made public before submission, and §4 gives its link once.
  - ~~§4 ¶1 states the drift refit with numbers: SARSOP's total-cost lead over the tuned SPRT on the 9-symbol set is 60 bad-request equivalents per release at the pre-registered drift (0.0373) and 56 at the refit (0.0344) (`results/iter5/sweep_table.csv`, `results/iter5r/sweep_table.csv`).~~ Amended the same day (user): the refit is disclosed in Table `tab:model`'s drift row ("revised after a code review (post hoc); the pre-registered estimate (0.037) gives the same result"), and §4 does not mention it. Reason: one home per number, and in the prose it muddied the protocol paragraph.
  - The status labels (pre-registered, planned, post hoc) are defined in §4, one sentence each.
  - ~~The metrics go in one sentence with a semicolon list.~~ Superseded by D93: the definitions live in the table notes.
  - Packs follow the layered format in the paper repo's `notes/packs/FORMAT.md` (units card, background with worked examples covering only what the section adds, what the paper already says, sceptic's questions, terms). Reviews and packs check terms against both course textbooks (`notes/terminology.md`).
- **Alternatives:** "code available on request"; one clause with no number; status labels in a footnote; a bulleted metric list; the 2 Dec pack format.
- **Reason:**
  - Reproducibility is graded, and a trial reader counted the missing link against it.
  - The numbers answer "was the noise picked to suit SARSOP?" directly.
  - The format changes answer what confused the student in the §2 and §3 packs.
- **Before making the repository public:** check it for anything private: the user's email outside the paper's author block, data whose licence forbids redistribution (`data/` is gitignored), credentials.
- **Would reopen:** a reason the repository cannot be public.

### D93. Metric definitions in the table notes; Wikimedia data committed (2026-12-04, User)
- **Decided by:** the user, asking "Shouldn't we have a table for that? Are we just repeating here?" about the planned §4 metrics paragraph, and "Maybe we should just link the specific data we gathered in the repo? … Telemetry data rarely sticks around" about naming the fit weeks.
- **Decision:**
  - The metric definitions go in the notes of Tables `tab:per1000` (`scripts/reviewer_tables.py`) and `tab:realverdict` (`scripts/paper_tables.py`); Section IV has no metrics paragraph. Supersedes D92's one-sentence metrics list.
  - The paper does not name the fit and test weeks. The four Wikimedia week files are committed to `data_snapshot/wikimedia/` with a README (source, query, dates, fit/test roles, attribution), and the repository link covers them.
- **Licence check:** no licence is stated for Wikimedia's Grafana/Prometheus metrics; only the software licences are (Grafana AGPLv3, Prometheus Apache 2.0). Wikitech calls the dashboards and JSON API public. The files are aggregate counters with no user data, so they are redistributed with attribution and a "removed on request" note. The user chose this over leaving them out.
- **Alternatives:** a metrics paragraph in §4; name the weeks in the paper; fetch script only (the data may be purged, so the fit could not be checked).
- **Reason:** one home per definition, next to the numbers it defines; reproducibility without depending on Wikimedia's retention.
- **Would reopen:** a request from Wikimedia to remove the files, or a licence that forbids redistribution.

### D94. Holm and ties go in Section V (2026-12-04, User)
- **Decided by:** the user, asking why a Section IV paragraph explained numbers of Sections V and VI, and choosing the recommended option.
- **Decision:** Holm's correction of the 72 robustness comparisons and the meaning of a tie (interval crosses 0; 3 equivalent by TOST at ±0.5 outage-min/100, i.e. about ±30 bad-request equivalents per release, and 4 inconclusive) are stated in Section V, next to Fig. `fig:forest`. Section IV keeps only the status labels and the repository link.
- **Alternatives:** the usual methods-section layout (statistics defined in Section IV, used in V).
- **Reason:** only Section V uses them, so one home next to the numbers; the verdict rule and the brackets already live in Table `tab:realverdict`'s note (D93).
- **Would reopen:** a Section VI result that needs Holm or TOST.

### D95. Drop the IBM outage test from the paper (2026-12-04, User)
- **Decided by:** the user: "Outage may have many more sources than just a new release. I think we are comparing apples to oranges here." After being told the test was a deliberate stand-in (D54: each data centre stands in for a canary), not a misunderstanding, and that a pre-registered test left out after its result is seen must be disclosed: "One sentence is ok."
- **Decision:**
  - Table `tab:realverdict` loses its IBM rows; Section VI does not report the IBM outage test (T2, D54) or its follow-ups (D55, D68, E1/E3 on IBM).
  - Section VI says in one sentence (the student's prose) that the IBM test was planned and run but left out because outages have many causes besides releases, so it does not measure release gating; its result stays in the repository.
  - Table `tab:model` keeps the IBM noise ranges (measured on IBM's quiet days; they bound the robustness sweep), with `data_ibm` cited.
  - The 9-symbol rerun (D90) skips the IBM steps.
- **Reason:** the test answers "is this outage detectable?", not "is this release bad?". Its unfavourable pre-registered result (about 3 times the false alarms of Flagger's defaults at similar detection, 16-symbol run) is therefore about a different question.
- **Honesty cost:** the exclusion comes after the result was seen, so it is a disclosed deviation from the pre-registration, not a silent one. The pre-registered results stay in `results/iter5`, `results/iter5r`.
- **Alternatives:** keep IBM as a stress test of mid-run failures; move it to the appendix.
- **Would reopen:** a grader or reviewer who wants the pre-registered result in the paper itself.

### D96. Real-data replays start at the code change (2026-12-04, User)
- **Decided by:** the user: "shouldn't we use the period before the change as a baseline but start the rollout only after the code change appears? … why would we progress or roll back if the code change isn't applied yet?" Chose "Start at the change, drop 2nd model (Recommended)".
- **Decision (written before any run):**
  - The replays of T6 (Mozilla, latency-only as corrected in D71), T6b, T7 (Firefox crashes), T8 (Rust) and the held-out Mozilla test T6h start at the change: the alerted push, the first bad build, or the change point. The baselines are unchanged (T6/T6b/T6h: median of 72 h to 24 h before the push; T7: 7 to 3 days before the first bad build; T8: as registered).
  - Everything else is unchanged: fixed 10% stage, each test's filters (cases with too little data are dropped as registered), policies and tuned settings, seeds (pooled 74, held-out 76), the D68 verdict rule, the held-out +5-point secondary verdict.
  - SARSOP is the fixed-health model on the 9-symbol set (D88, D90), with the error or latency channel summed out where a test lacks it (D71). The "may turn bad" (onset) model is dropped: with a change present from the first window, no case remains where a release turns bad mid-run.
  - Measures: detection (share of real regressions flagged), noise flagged (share of noise cases flagged). With no windows before the change, "false alarms per 100 calm windows" is not measured.
  - Table `tab:realverdict` reports SARSOP against the tuned SPRT for the case-weighted pool (T6, T6b, T7, T8) and the held-out test, whatever the result. Results go to `results/iter5r_s9_change/` (`CANARY_REPLAY_FROM_CHANGE=1`); the pre-registered runs (starting 24 h, or 3 days for T7, before the change) stay in `results/iter5r` and are named in one clause of Section VI.
- **Reason:** a canary starts at deployment. Before the change, the "canary" runs the old code, so a rollback there is not a gating decision; it also ends the replay, which mixes early false alarms into detection and noise flagged.
- **Honesty cost:** a post hoc change to pre-registered tests (D70, D72, D73, D75), made after their results were seen. It removes a handicap of the fixed-health model, so it could favour SARSOP; it is disclosed and its result is reported either way.
- **Alternatives:** keep the pre-registered design with the onset model (Table IV's 4 rows); keep both models on the new design.
- **Would reopen:** none expected before submission.
- **Outcome (4 Dec, `results/iter5r_s9_change/`):**
  - Pooled (208 real regressions, 496 noise alerts): SARSOP minus the tuned SPRT, detection +2.9 points [+0.5, +5.8], noise flagged +0.6 [−0.8, +2.2]; verdict "no clear difference" (the noise interval reaches above 0). SARSOP detects 37.0% and flags 29.8% of noise; the SPRT 34.1% and 29.2%. They make the same call on 681 of 704 cases (97%).
  - Held out (88, 203): detection −1.1 [−6.8, +3.4], noise flagged −2.5 [−5.4, +0.5]; no clear difference.
  - Every method flags far more noise than before (SARSOP 11.5% → 29.8%, SPRT 10.7% → 29.2%): before, a false alarm in the day before the change ended many replays early, so those cases counted as neither caught nor flagged. The gap between methods barely moved (pooled detection +3.4 → +2.9, noise +0.8 → +0.6; old numbers on the 16-symbol set).
  - Raw numbers still rank held-out regressions better than symbols for the same SARSOP plan: AUC +0.057 [+0.013, +0.101] (was +0.050). The GLR still ranks best pooled (AUC 0.706, against 0.603 for SARSOP's belief).
  - The D76 trace step first reused a stale checkpoint from the unfinished `iter5r` run and failed its checks; checkpoints are now named per results folder and the step was rerun clean ("checks passed").

### D97. Drop the held-out figure (Fig. 5) and Section VI ¶3 (2026-12-04, User)
- **Decided by:** the user, choosing "Drop Fig. 5 and ¶3 (Recommended)".
- **Evidence:** under D96, the held-out figure's design (each method's setting chosen on the 2025–26 Mozilla alerts to flag at most 15% of noise, then scored on 2023–24) has nothing to plot. The least noise each method can flag on T6 + T6b: SPRT 24%, CUSUM 21%, SARSOP as solved 32%, belief dial 28% (symbols) or 34% (raw numbers). Only the GLR meets 10% or 15% (`results/iter5r_s9_change/heldout_budget_points.csv`). Every method has a setting only from a 35% budget up.
- **Decision:** remove `fig:heldout` from the paper and `heldout_shift` from the main-text figure list (`scripts/paper_tables.py`); Section VI has three paragraphs (noise check, labelled regressions with Table `tab:realverdict`, the verdict). The pre-registered figure stays in `figures/paper/iter5r/`. The Section VII "dial" paragraph is recommended cut for the same reason (its facts came from the old replays and the dropped onset model).
- **Alternatives:** redo the figure at a 35% budget (one more post hoc choice, made after seeing these numbers); keep the old figure (inconsistent with Table `tab:realverdict` and D96).
- **Reason:** Table `tab:realverdict`'s held-out row already scores settings never fitted on real data on 2023–24, which is what the figure was for; it saves about a third of a column.
- **Would reopen:** a reviewer who asks how the methods trade detection against noise on real data.

### D98. Cut repeats across sections; fold Section IV into Section III (2026-12-04, User)
- **Decided by:** the user: "Please also check if some other sections or paragraphs are redundant and should be cut", then choosing every recommended option.
- **Decision:**
  - Section VII (Discussion): the "dial" paragraph is cut (D97's reason: no belief threshold flags under 28% of real noise after D96; the price facts came from the dropped onset model). The "solves stopped at a time limit" limitation is cut: the time-limited solves were the dropped real-data variants, and only 5 of 24 robustness solves stopped, all within 0.4% of the bound. The D83/D86 observation-model variants are left out (run on the old replays only).
  - Section VI (Real data): the verdict paragraph merges into ¶2, which ends on the bottom line (the same call on 97% of cases). The one-stage caveat is a clause in VI and explained once, in VII ¶1 (it was in three places). Two paragraphs.
  - Section V (Simulation): the separate "fair comparison, 91% vs 82%" paragraph merges into the ladder paragraph; the QMDP/FIB clause goes (Section III ¶2 explains QMDP). Table `tab:per1000` is the headline; the trade-off figure is dropped and its result becomes one sentence (closes D81's open choice). Three paragraphs.
  - Section IV is folded into Section III as one paragraph (common random numbers, weighting by the initial belief, the pre-registered fit/test split, the doubled drift, status labels, code link). Its Wikimedia sentence (Table `tab:model` holds it) and its second "1,500" (Section III gives it) go. Later sections move up one number; Table `tab:realverdict`'s note now points to `\ref{sec:real}`.
  - Three repeats in the student's Section II prose (traffic numbers also in Table `tab:model`; the silent-bug caution said twice; τ described twice) are reported for the student to fix, not edited.
- **Alternatives:** keep Section IV with the repeats removed (about 50 words under a heading); keep everything; delete the prose repeats for the student.
- **Reason:** one home per fact (D93, the user's 3 Dec rule); about a third of a column saved for the unwritten sections.
- **Would reopen:** the page budget turning out loose enough to restore the trade-off figure.

### D99. The folded protocol paragraph: no split sentence, two labels (2026-12-04, User)
- **Decided by:** the user, asking "Why do we mention the specific Wikimedia dataset here? Does it fit the section?" and "For what are these labels used?", then choosing both recommended options.
- **Decision:**
  - The end of Section III does not say that the Wikimedia fit/test split was pre-registered: Table `tab:model`'s κ and τ rows already name the data, and the τ row says "revised post hoc; the pre-registered estimate (0.037) gives the same result".
  - Only two status labels are defined: pre-registered (written down before the result was seen) and post hoc (chosen after seeing results). "Planned" is dropped because the body never uses it.
  - What remains to write there: the doubled drift (the noisier setting behind "at both drifts"), the two labels, the code link.
- **Alternatives:** keep one clause on the split; define all three labels.
- **Reason:** one home per fact (D93); define only what the paper uses.
- **Would reopen:** a section that needs "planned".

### D100. The ladder figure: moved to Section IV, shares only, "bad requests" (2026-12-04, User)
- **Decided by:** the user: "That figure is at the very beginning of the paper for some reason, while we talk about it far later … Can you move it to the correct spot?" and, on the axis "Total cost saved over ignoring telemetry (bad-request equivalents per release)": "Ignoring telemetry is … a scarecrow. Maybe turning it around would be better - present it as gains from seeing telemetry. Also let's just phrase it as bad-requests … I would also stick to just percentage value."
- **Decision:**
  - `fig:overview` moves from the Introduction to Section IV (Results in Simulation), where ¶2 discusses it. It was placed first after a trial review asked for a key result up front (D77); the Introduction now cites no result figure.
  - The figure shows only shares: the gain from reading telemetry as a percentage of the most it can bring (0% = a plan that ignores telemetry, 100% = told about every visible bug), with 95% intervals; axis "Gain from reading telemetry (% of the gain from being told about every visible bug)". The absolute values (634 for the oracle) stay in the pack's context part.
  - Figure axes say "bad requests per release" instead of "bad-request equivalents per release" (`make_figures.COST_AXIS`); the forest figure's axis adds "incl. waiting and rollbacks", because harm itself is about equal and the saving is mostly time and avoided rollbacks. Table `tab:per1000`'s note already says total cost includes the prices.
- **Alternatives:** keep the figure first as a teaser; keep absolute values.
- **Reason:** a figure belongs next to its discussion; a share needs no sense of scale; the reader sees what telemetry buys, not a gain over a strawman.
- **Would reopen:** a reviewer asking for absolute sizes in the figure.

### D101. The ladder figure's 100% is SARSOP's upper bound, not the visible-bug oracle (2026-12-04, User)
- **Decided by:** the user: "The measurement does not represent a telemetry we work with and plays out a scenario which is contradictory to the concept of having a hidden state for health", then choosing the recommended option.
- **Decision:** in `fig:overview`, 100% is SARSOP's own upper bound at the start belief on the 16-symbol set (fitted drift: 0.211449 against a blind plan of 0.17702, i.e. 607 bad requests per release; doubled drift 0.210963): the most any policy reading that symbol set can gain with the health kept hidden. The dashed line reads "upper bound"; the axis "Gain from telemetry (% of the best possible)" (the user found a longer axis title "too enigmatic and … repetitive"); the caption says the best possible is SARSOP's upper bound for any policy on the 16-symbol set. Shares at the fitted drift: belief threshold 74%, SPRT and CUSUM (9-symbol set) 85% and 86%, per-stage belief rule 92%, SARSOP (9-symbol set) 95%, CUSUM and SPRT (16-symbol set) 90% and 85%, SARSOP (16-symbol set) 99%. `value_ceiling.csv` gains a `sarsop_upper_bound` reference row; its share columns and the full `value_ceiling` figure (not in the paper) keep the visible oracle.
- **Caveats stated in the pack:** the bound is a ceiling only for policies on the 16-symbol set (the 9-symbol set is a different summary, not a coarsening of it), and only inside the model, like every number in the figure. A rule on raw numbers could in principle exceed it; none in the figure reads raw numbers.
- **Alternatives:** keep the oracle and relabel it as an unreachable bound (the textbook's value of information, AfDM §6.6); SARSOP = 100% (no ceiling); drop the figure.
- **Reason:** the oracle's gap to 100% mixes imperfect reading with the cost of gathering evidence that every policy must pay under a hidden health, so "95%" could not be read as "5% left to gain"; the upper bound keeps the health hidden and needs no extra concept.
- **Would reopen:** a reviewer asking how far any telemetry policy is from knowing the health (then cite the oracle in the text).

### D102. Exposure-price check: does SARSOP stop mild bugs earlier when exposing users costs? (2026-12-04, User; post hoc)
- **Why:** the student: "I am somewhat worried about the tendency of the SARSOP to rush to 50% of the users and gather information there … it doesn't sound like a responsible approach from the engineering perspective." The data agree: on the 9-symbol set SARSOP stops 41% of mild-bug releases at the 50% stage (the SPRT 9%) and every critical bug at 5% (the SPRT at 1%), with the same harm (292 and 291 bad requests per release), because harm counts bad requests (share × time), not how many users ever see the bug. The student chose to report it and to run one quick check.
- **Plan, fixed before the run (`scripts/exposure_price.py`):**
  - An exposure price λ: each time a release with a visible bug (mild or critical) moves to a larger stage, the reward loses λ × the share of users newly exposed (to 100% included). λ is in reward units per 100% of users (a mild bug reaching everyone costs 1, a healthy release shipped earns 0.25). Silent bugs are left out: every policy ships them to everyone, so the price would act on all policies alike. The price is a cost, not harm: harm stays in bad requests.
  - λ ∈ {0.03, 0.1, 0.3}, main setting, fitted drift, 9-symbol set only (like for like). For each λ: SARSOP re-solved (300 s), the SPRT re-tuned on its usual grid (200 releases per health, tuning seed). The headline (λ = 0) comes from the cached solution.
  - Scored on the evaluation seed (1,500 per health): minutes to ship a healthy release, healthy releases rolled back, mild bugs shipped, the stage where mild bugs are stopped, the share of mild-bug releases that reach 50%, the stage where critical bugs are stopped, harm (bad requests per release), and SARSOP's paired lead in total cost (with the price).
- **Prediction:** with the price, SARSOP stops mild bugs earlier (fewer reach 50%) and becomes slower; the SPRT changes less, since it already stops them early. Whether SARSOP keeps its lead is open.
- **Status:** post hoc, one setting, one drift; not in the robustness count.
- **Outcome (4 Dec, `results/iter5r/exposure_price.csv`; every solve within 0.05% of its bound):**

  | Price λ | SARSOP: mild bugs reaching 50% | minutes to ship healthy | mild shipped | harm | lead over SPRT (bad requests/release) |
  |---|---|---|---|---|---|
  | 0 (headline) | 45% | 27.0 | 4.7% | 292 | 56 [44, 68] |
  | 0.03 | 20% | 27.1 | 5.0% | 292 | 56 [46, 67] |
  | 0.1 | 14% | 27.3 | 4.7% | 291 | 54 [44, 64] |
  | 0.3 | 12% | 27.6 | 4.6% | 290 | 52 [42, 62] |

  The re-tuned SPRT keeps the same setting at every price: 14% of mild bugs reach 50%, 33.0 minutes, 5.2% shipped, 291 bad requests. With λ = 0.1 (exposing every user to a visible bug costs a tenth of shipping a mild bug) SARSOP lets as many mild bugs reach 50% as the SPRT, stays 6 minutes faster and keeps its lead. At λ = 0.3 it stops 21% of mild bugs already at 5%. Critical bugs: SARSOP still stops them at 5% at every price (it never watches a 1% window); the SPRT at 1%.
- **Reading:** the 50% behaviour comes from the objective, which counts bad requests and is indifferent to how many users see them, not from planning; a small price on exposure removes it for well under a minute per healthy release. Prediction partly right: SARSOP stops mild bugs earlier, but barely slows down.
- **In the paper:** Section IV ¶2 states where mild bugs are stopped and this check in one or two sentences (post hoc); the Discussion names the objective's blind spot (users exposed) as a limitation.

### D103. First-look check: SARSOP made to watch one 1% window (2026-12-04, User; post hoc)
- **Why:** checking D102, about 5.5 of SARSOP's 6-minute speed lead over the SPRT (9-symbol set) turned out to come from the 1% stage: the SPRT always watches at least one window there (1.11 holds per healthy release; its evidence sum starts between its limits), SARSOP never does (it goes straight to 5%, and so stops critical bugs at 5%, not 1%). Real tools (Flagger, Argo) analyse the first step before promoting. The student chose to measure how much of SARSOP's lead survives when it must also watch the first stage.
- **Plan, fixed before the run (`scripts/first_look.py`):** SARSOP's 9-symbol policy with its first action forced to hold (watch one 1% window), then its own policy from the updated belief. Only the first action is forced, so the rest is still SARSOP's best continuation: this is the best policy, within SARSOP's gap, among those that watch 1% once. Run without and with D102's exposure price 0.1 (re-solved). Against the tuned SPRT, on the evaluation seed (1,500 per health), fitted drift: minutes to ship a healthy release, healthy releases rolled back, mild bugs shipped, mild bugs reaching 50%, the stage where critical bugs are stopped, harm, and SARSOP's paired lead in total cost.
- **Prediction:** about 32 minutes to ship, so the speed lead nearly vanishes; critical bugs stopped at 1%; the cost lead shrinks to roughly a fifth (the 1% window costs time on every release).
- **Status:** post hoc, one setting, one drift; not in the robustness count.
- **Outcome (4 Dec, `results/iter5r/first_look.csv`):**

  | 9-symbol set, fitted drift | minutes to ship healthy | mild shipped | mild reaching 50% | critical stopped at 1% | harm | lead over SPRT (bad requests/release) |
  |---|---|---|---|---|---|---|
  | SPRT (tuned) | 33.0 | 5.2% | 14% | 100% | 291 | — |
  | SARSOP | 27.0 | 4.7% | 45% | 0% | 292 | 56 [44, 68] |
  | SARSOP, first look at 1% | 31.8 | 5.4% | 44% | 98% | 293 | 18 [6, 30] |
  | SARSOP, exposure price 0.1 | 27.3 | 4.7% | 14% | 0% | 291 | 54 [44, 64] |
  | SARSOP, price 0.1 and first look | 32.2 | 4.7% | 13% | 98% | 289 | 18 [8, 29] |

  Watching the first stage once costs SARSOP about 5 minutes per healthy release; it stays 1 minute faster than the SPRT and keeps a positive lead in total cost, about a third of the headline one. With both changes it matches the SPRT on mild bugs shipped, on mild bugs reaching 50% and on critical bugs stopped at 1%, and is still ahead by 18 [8, 29]. Prediction: minutes right (about 32); the lead shrank to a third, not a fifth.
- **Reading:** most of the headline's speed gain is SARSOP's judgement, under our prices and a 300-request 1% window, that the first stage is not worth watching. Real tools watch it. What survives a like-for-like first stage is a smaller but clear cost lead and about 1 minute.
- **Open (the user's call):** how the paper reports this, and whether the headline should use the first-look variant.

### D104. First look at 1% becomes the main comparison (2026-12-04, User; post hoc)
- **Decided by:** the user, asking "Which option is the most honest and will result in the most useful paper to the engineers?", then choosing the recommended plan.
- **Decision:** SARSOP made to watch one 1% window before its first decision (D103's `FirstLook`) is the main SARSOP in Table `tab:per1000` (9- and 16-symbol blocks), the ladder figure gets its bar, and the 72 robustness comparisons are re-scored with it (`scripts/first_look_robustness.py`; same solved policies, same best rules, same evaluation releases; the run without the first look must reproduce the committed margins). SARSOP as solved stays in the table as "skips the 1% window". The exposure price (D102) is one sentence (one setting).
- **Alternatives:** report only (headline unchanged); add rows only.
- **Reason:** the headline's speed came mostly from skipping a step every real tool keeps (D103); a comparison under the same first-stage check is the one engineers can act on, and the skip itself is reported as what the POMDP trades away.
- **Would reopen:** none planned; the pre-registered comparison (SARSOP as solved against the SPRT) is still reported.
- **Amendment before the final run (4 Dec):** the first re-scoring (results overwritten) gave SARSOP a first look but not the belief threshold, which also never watches a 1% window (a probe of every rule's first action: all others hold first). That handicapped SARSOP alone, so the belief threshold is made to watch one 1% window too and re-tuned that way on the tuning seed, and the best rule is picked again from the other rules' committed returns. Only the belief threshold changes.
- **Outcome (4 Dec, `results/iter5r/first_look_margins.csv`, `first_look_main.csv`):** the run without the first look reproduced every committed margin. With every policy watching 1% first, SARSOP (9-symbol set) beats the best rule in 56 of 72 comparisons (42 after Holm), ties in 13 (6 equivalent within ±30 bad requests, 7 inconclusive) and loses 3: the latency drift 0.3626 at both drifts (−776 [−862, −690] and −34 [−62, −6] bad requests per release) and the post-hoc slower canary at the fitted drift (−581 [−657, −505]). Before: 63 wins, 7 ties, 2 losses. Main model at the fitted drift: +17.6 [5.5, 29.6] bad requests per release against the SPRT; 31.8 minutes to ship a healthy release; 5.4% of mild bugs shipped; 97.5% of critical bugs stopped at 1%. On the 16-symbol set: 30.6 minutes, 1.8% of mild bugs shipped. The belief threshold with a first look (theta 0.3): 29.9 minutes but 17.5% of mild bugs shipped.

### D105. The matched-budget frontier with the first look (2026-12-04, User; post hoc)
- **Decided by:** the user ("Yes please"), after D104 left one Section IV number (the D81 trade-off: "5-10 minutes sooner at the same share of mild bugs shipped") computed with SARSOP skipping the 1% window.
- **Plan, fixed before the run (`scripts/frontier_first_look.py`):** D81's protocol unchanged (budgets 2%, 1.5%, 1%, 0.75%, 0.5% of mild bugs shipped; wrong rollbacks at most 0.2%; fastest setting chosen on the tuning seed, scored paired on the evaluation seed with 2,000 bootstrap resamples; both drifts; three input pairings). Only SARSOP's points change: each cached harm-weight solve is wrapped in `FirstLook`. The rules' tuning rows are the committed `frontier_grid.csv` (they already look first).
- **Would reopen:** none; the paper quotes whatever this gives, or drops the sentence.
- **Outcome (4 Dec, `results/iter5r/frontier_first_look_budget.csv`):** at the fitted drift, at mild-bug budgets from 0.5% to 2% (met on the tuning releases), the fastest rule within budget is slower than the fastest first-look SARSOP by 3.5 to 5.4 minutes on the 16-symbol set and by 0.3 to 3.4 minutes on raw numbers (all intervals above zero); on the 9-symbol set by 21 to 34 minutes, but first-look SARSOP meets only the budgets of 1% and above. At the doubled drift: 4.7 to 9.8 minutes (16 symbols) and 2.6 to 4.0 (raw numbers). Before D104 the 16-symbol and raw-number range was 5 to 10 minutes. Caveat as in D81: the budgets are met on the tuning releases, so on the evaluation releases SARSOP's mild-bug share can exceed the rule's (fitted drift, raw numbers, 1.5% budget: 2.33% against 1.67%).

### D106. SARSOP as solved leaves the table and the ladder (2026-12-04, User)
- **Decided by:** the user, worried that readers would mix up the "skips the 1% window" rows (27 minutes, total cost −39) with SARSOP's result; chose the recommended option.
- **Decision:** Table `tab:per1000` and Fig. `fig:overview` show only policies that watch the 1% window first. SARSOP as solved is one sentence in Section IV (5 minutes faster, 36–39 bad requests per release cheaper, critical bugs stopped at 5% instead of 1%); its rows stay in `results/iter5r/` (`sweep_table.csv`, `value_ceiling.csv`).
- **Alternatives:** keep both (risk of misreading); drop the rows but keep the pale bar.
- **Would reopen:** none.

### D107. The ladder's 100% line for policies that watch 1% first (2026-12-04, User; post hoc)
- **Decided by:** the user chose to compute it (option 2), after D106 left SARSOP's as-solved upper bound as the ladder's 100% line, a ceiling set by policies that skip the 1% window.
- **Plan, fixed before the run (`scripts/first_look_bound.py`):** add one "1%, not yet watched" state per health (32 states), where every action acts as a hold (stays at 1%, pays the hold's reward, then sees a 1% window); start belief = the prior on those states. Solve with SARSOP (precision 1e-5, 300 s) on both symbol sets at both drifts. The 16-symbol upper bound becomes the overview ladder's 100% line; the blind plan stays at 0%. Check: SARSOP-with-first-look's simulated return must lie at or below this bound (within simulation error).
- **Would reopen:** a simulated first-look return clearly above the bound (a bug in the construction).
- **Outcome (4 Dec, `results/iter5r/first_look_bound.csv`):** the bound for policies that watch 1% first is 0.209287 on the 16-symbol set at the fitted drift (as solved: 0.211449), with the solve's gap 0.006% (stopped at 300 s); 9-symbol set 0.207721 (converged). Check passed: SARSOP with the first look simulates at 0.20915 ± 0.00009 (16 symbols) and 0.20740 ± 0.00024 (9 symbols), both below their bounds. On the new 100% line the ladder reads: SARSOP 100% (99.6) on the 16-symbol set and 94% on the 9-symbol set; CUSUM 96% and SPRT 91% on the 16-symbol set; per-stage belief rule, SPRT and CUSUM 91% and belief threshold 81% on the 9-symbol set. So forcing the first hold onto the solved policy loses almost nothing against a policy planned with it (0.4% of the gain on the 16-symbol set), which answers follow-up 1.3's main worry.

### D108. Three cuts after the first look (2026-12-04, User)
- **Decided by:** the user ("Please cut these").
- **Cut:** (1) the exposure-price result (D102) from the paper plan: it was computed before the 1% check; the users-exposed limitation stays in the Discussion with first-look numbers (44% of mild bugs reach 50% against 14% for the SPRT, D103). (2) SARSOP as solved as a result: it appears only in Section III, without numbers, as the reason every policy watches 1% first. (3) The tuning-luck sentence in Section III (rules tuned on the evaluation releases); the robustness forest makes the fairness point.
- **Kept in the repository:** `exposure_price.csv`, the as-solved rows, `value_ceiling.csv` (oracle-tuned rules).

### D109. Staged rollouts on real canary latency noise (2026-12-04, User; post hoc)
- **Decided by:** the user ("Please do that"), after noting that every real-data test has one stage, so the staged decision, where SARSOP's simulated lead comes from, is tested only in simulation. No public dataset has real multi-stage rollouts labelled good or bad (D44, D51, D53, D67).
- **Plan, fixed before the run (`scripts/staged_real_noise.py`):**
  - **Data:** Wikimedia mw-web canary-vs-main 5-minute windows (`real_windows.wikimedia_windows`). Main result on the held-out weeks C and D; weeks A and B (used to fit tau and s, D58) reported apart.
  - **Rollouts:** one rollout per start window, for every window with at least 288 earlier windows (24 hours) in the same week. Step t of a rollout reads the week's window start + t; windows are taken in order and missing windows are skipped. A rollout that outlives its week is counted as truncated and reported.
  - **Latency:** shift = delta_h + (L_{start+t} - b) + sigma/sqrt(n_k) * z, where L is the real log(canary mean latency) - log(main mean latency), b is the median of L over the 288 windows before the start (the pre-deployment comparison a team can make), n_k the stage's requests in the main model (300 at 1%, ..., 15,000 at 50%), sigma = 1 and z a seeded standard normal. The model's tau term is replaced by the real series. Sensitivity run: b = 0 (no pre-deployment comparison; weeks B to D have a steady canary offset of 5-8%).
  - **Errors:** the simulator's error model (Binomial with the fitted wobble s = 0.4628), not the real counts: Wikimedia's canary has 0.6-10 errors per window at a rate near 0.001% (the model's healthy rate is 0.1%), so its per-window rate is mostly counting noise. Errors matched the real flag rates in T1; latency did not.
  - **Bugs:** the main model's health effects added (mild: +5% latency, 0.3% errors; critical: +100%, 5%; silent: none), prior 95 / 2.57 / 0.93 / 1.5%. Every (start, health) pair is run, so the four healths share their real windows.
  - **Policies:** the nine rows of Table `tab:per1000`, with their simulator-tuned settings, unchanged (none has seen this data): 9-symbol set: belief threshold (theta 0.3, first look), CUSUM (h=5, bake 1, clear 0.25), SPRT (headline setting), SARSOP (first look); 16-symbol set: CUSUM and SPRT (`rules_tuned_symbols.csv`), SARSOP (first look); raw numbers: CUSUM and SPRT (best return, `frontier_headline.csv`), Argo gate (tuned). Common random numbers: z, the error draws and the window sequence depend only on (start, health, step).
  - **Measures:** share of healthy releases rolled back, mild and critical bugs shipped, minutes to ship a healthy release, bad requests per release, total score in bad requests per release, and each policy's gap to SARSOP in its block. 95% intervals from a cluster bootstrap over start days (2,000 resamples), because overlapping rollouts share windows.
  - **Verdict rule:** in each block, SARSOP's gap to the best rule decides: interval above zero = "the lead survives real latency noise"; below zero = "reverses"; otherwise "not distinguishable".
  - **Scope:** real noise, simulated rollout and bugs (latency real; errors, stages and bugs from the model). It tests whether the staged lead survives real latency noise, not real bad releases.
- **Would reopen:** none; reported whatever it shows (paper or appendix at the user's choice, else `docs/follow-up-work.md`).
- **Code check (`--check`, `staged_real_noise_check.csv`):** with the model's own drift in place of the real series, every row matches Table `tab:per1000` within simulation error (mild bugs shipped, minutes and bad requests within a few tenths; healthy rollbacks within about 1.5 standard errors).
- **Outcome (4 Dec, `results/iter5r/staged_real_noise.csv`; held-out weeks C+D, 14 start days, about 3,450 rollouts per health):**
  - Real latency noise makes every policy that reads latency roll back 7-12% of healthy releases (95% intervals roughly 2-20%), against 0-1% in simulation. On the fit weeks A+B: 4-7%. The Argo gate reads errors only, so it is unchanged (0.4%) and gets no real-noise test here.
  - Verdicts (SARSOP minus the best rule in the block, bad requests per release): 9-symbol set, best rule CUSUM: -17 [-59, +21], not distinguishable (simulation: +16). 16-symbol set, best rule CUSUM: +62 [+30, +100], the lead survives (simulation: +21); SARSOP also rolls back the fewest healthy releases there (6.9% against 8.6% and 11.4%). Raw numbers, best rule the Argo gate: -181 [-474, +58], not distinguishable; SARSOP on the 16-symbol set beats both raw-number rules that read latency (+222 [+110, +343] CUSUM, +279 [+151, +424] SPRT).
  - Fit weeks A+B give the same three verdicts (-3 [-50, +34]; +59 [+11, +111]; -37 [-242, +121]).
  - Sensitivity without the pre-deployment comparison (`staged_real_noise_no_baseline.csv`): 39-47% of healthy releases rolled back on weeks C+D (11-17% on A+B) by every latency-reading policy, because of the canary's steady 5-8% offset; only the errors-only Argo gate is usable.
  - Reading: on real latency noise, the planning lead over the best rule survives on the 16-symbol set and is not distinguishable on the 9-symbol set; the larger finding is that no tuned policy, SARSOP included, is usable on this service's latency without recalibrating the latency noise (consistent with T1's 3-5 times more latency flags).
- **Diagnosis (7 Dec, post hoc, descriptive; prompted by the user asking whether the latency-shape explanation still holds):** on the held-out weeks, healthy windows only, the 9-symbol latency flag line (model rate 2.3% at tau = 0.0344) is crossed by 39.6% (week C) and 55.1% (week D) of real windows (`real_false_alarms.csv`; the pre-registered 2.95 and 4.76 are the 16-symbol set's loosest line). Subtracting the median of the previous 288 windows: week D 3.4% (kurtosis 47, so heavy tails exist but add about 1 point), week C 21.7% (robust spread 1.4826 x MAD = 0.080 against tau 0.0344; fit weeks A and B gave 0.044 and 0.020). D109's healthy rollbacks split the same way: 13-21% in week C, 1-4% in week D. Reading: the extra latency flags come mostly from (1) a steady canary offset, which tau (fitted on adjacent-window differences) cannot see, and (2) a noise level that changes from week to week; the Normal shape is a minor part. The paper packs (Sections V-VIII, Abstract) were corrected; the paper's "spikes" sentence is the student's to change.
- **Diagnosis refined (7 Dec, same day):** across all four weeks (healthy windows), the window-to-window noise level tau (adjacent-window estimator) is 0.044, 0.020, 0.063, 0.025 (weeks A-D), a factor of 3; adjacent differences are heavy-tailed in every week (excess kurtosis 34, 10, 6, 46); in weeks A and C the spread around the previous day's median (0.079, 0.114) exceeds tau (slow wandering over hours). Fit week A, offset removed, still has 13% of windows over the 9-symbol line. So the Normal model fails in three ways (no offset, a fixed level, light tails); the earlier "shape only" reading and the first diagnosis's "tails minor" were each partial. In the held-out weeks the offset (week D) and the level (week C) produce most of the extra flags.

### D110. Staged rollouts on the labeled real changes (2026-12-07, User; post hoc)
- **Decided by:** the user ("There is no point in reporting non canary results in a paper about canary rollouts"), choosing "Yes, run it" after the D109 staged run.
- **Plan, fixed before the run (`scripts/staged_labeled.py`):**
  - **Cases:** the D96 labeled cases with latency series: T6 (Mozilla, latency only, D71), T6b (Mozilla), T8 (Rust); held out: T6h (Mozilla 2023-24). T7 (Firefox crashes, error counts only) is left out: turning crash counts into stage shares needs another assumption. Same baselines and drop filters as D96.
  - **Windows:** one real data point (push or commit) per 5-minute check, from the code change on, shift = sign x ln(value / baseline median) as in D96. The series after the change is extended to every available point up to 7 days (Mozilla) or the end of the series (Rust), so rollouts rarely run out; a rollout that does is "truncated" and reported.
  - **Stages:** the main model's stages (1, 5, 10, 25, 50%, then 100%). At each step the check reads the next real point plus the stage's per-request noise, sigma / sqrt(n_k) * z (z seeded by case and step, shared by all policies).
  - **Policies (9-symbol set, latency only as in D71/D90):** SARSOP (latency-only solve, cached) with the first look (D104); the tuned SPRT and CUSUM; the belief threshold with the first look (theta 0.3). Settings unchanged from simulation.
  - **Measures:** real regressions stopped before 100% (and the stage), noise cases rolled back, minutes to ship a noise case, truncated share. No total cost (these regressions have no failed requests).
  - **Verdict:** SARSOP minus the tuned SPRT, the D68 rule on (stopped, noise rolled back), bootstrap within test x class (2,000, seed 110); case-weighted pool (T6, T6b, T8) and held out (T6h). Fitted drift only.
  - **Scope:** real effect sizes and real noise, simulated stages and exposure. Reported whatever it shows; if used, it replaces the single-stage rows of Table `tab:realverdict` (the student's choice).
- **Outcome (2026-12-07; `results/iter5r_s9_change/staged_labeled_*.csv`):**
  - **Cases:** pooled 195 regressions and 483 noise cases (T6 77/358, T6b 38/92, T8 80/33); held out 88 and 203 (T6h). Truncated rollouts: at most 2.2% (the SPRT, pooled).
  - **Code check (`--check`, the model's own latency):** noise cases rolled back 0-1.5%, shipped in 30-35 minutes; SARSOP stops 60% of synthetic latency-only mild bugs, the SPRT 35%. The pipeline behaves as in simulation.
  - **SARSOP minus the tuned SPRT, pooled:** regressions stopped +4.6 points [+2.1, +7.7] (37.9% against 33.3%); noise rolled back +6.6 [+4.6, +8.9] (26.7% against 20.1%). Held out: +4.5 [0.0, +10.2] (46.6% against 42.0%) and +3.4 [+1.0, +5.9] (31.0% against 27.6%).
  - **Verdict:** no clear difference against the SPRT, CUSUM and the belief threshold, in both pools. SARSOP stops more regressions and rolls back more noise; neither trade dominates.
  - **When it stops (descriptive, not in the verdict, added after the run):** regressions stopped at 1% or 5%: SARSOP 7.7% against the SPRT's 26.7% pooled (difference -19.0 [-24.6, -13.8]), 11.4% against 35.2% held out (-23.9 [-33.0, -14.8]). Median stop stage: SARSOP 25%, the SPRT 1%. SARSOP's extra catches come late, at 10-50%, so the regressions it stops reach more users first. The minutes to ship a noise case are about equal (34.5 against 36.9 pooled).
  - **Agreement:** SARSOP and the SPRT reach the same outcome on 93.2% of the 969 cases (pooled and held out).
  - **Reading:** with real effect sizes and noise in a staged rollout, the simulation's lead does not appear. The rules act on the first windows; SARSOP holds and decides later, which in simulation saves bad requests but here only trades earlier stops for a few more late ones.

### D111. Only staged rollouts as evidence in the paper (2026-12-07, User; post hoc)
- **Decided by:** the user ("Search if in our tests results are any other instances of rollouts which are not staged and rollout the change all at once. We should not use them and their data must be correctly modified as well.").
- **Rule:** a test that compares policies in the paper must run each release through the stages (1, 5, 10, 25, 50, 100%), with the exposure of each stage. A replay held at one stage tests detection, not a canary rollout. Measurements of noise (not policy comparisons) may stay.
- **Audit of every real-data and external test:**
  - **Replaced by a staged version:** T6, T6b, T6h, T8 (Table `tab:realverdict`, D96 single stage) by D110; the Wikimedia noise check's staged version is D109.
  - **Dropped, cannot be staged without new assumptions:** T7 (Firefox Nightly crash counts, one build per window, no usage counts); T3 (Firefox 151 hourly crash counts, no usage counts); T2 and E3 (IBM outages at fixed stages; already out, D95).
  - **Not to be used, single stage:** E2 (Kayenta benchmark replayed at the fixed 10% stage); the D74 onset, pooling and operating curves; the D75-D77 matched budgets and held-out budget; the AUC rankings (GLR 0.706 against 0.611; raw numbers +0.057); D76 #4 injection; D82 equivalence bounds; D83 per-series drift; D86 heavy tails; `realdata_appendix.tex`. All are single-stage replays of the same labeled cases.
  - **Kept, measurements and not rollouts:** T1 per-window flag rates on real noise (Wikimedia, Zenodo, NASA), T4 GitLab, T5 MongoDB and D65 .NET alert-noise shares (the introduction's motivation), the fitted noise parameters in Table `tab:model`, the Kubernetes illustration (D66, not in the paper).
  - **Simulation:** every simulated comparison already runs the full stages.
- **Paper consequences:** Table `tab:realverdict` is regenerated from D110 (`tables/realdata_verdicts.tex`); Section V ¶2 and the packs drop "the same call on 97%" and every single-stage verdict and AUC; the Discussion's "one stage hides planning" argument is no longer the explanation, since the staged tests show the same result.
- **What would reopen it:** a labeled real test with real stage shares (none public was found, D62-D73).
- **Table format (2026-12-07, User):** Table `tab:realverdict` becomes a results table like Table `tab:per1000`: all four policies (belief threshold, CUSUM, SPRT, SARSOP) per dataset, rows named by their data ("Mozilla and Rust, 2025-26", "Mozilla, 2023-24") instead of "pooled" and "held out", no intervals in the cells; one note states which SARSOP gaps exceed chance (95% bootstrap). Generated by `scripts/staged_labeled_table.py`. Alternatives: the SARSOP-minus-SPRT difference table (the user found it hard to read and inconsistent with the other tables), or the results table plus interval rows.
- **D109 in the paper (2026-12-07, User):** the Wikimedia staged run gets its own table, Table `tab:realnoise` (`scripts/staged_real_noise_table.py`): Table `tab:per1000`'s rows and columns on the held-out weeks C+D, no intervals in the cells, one note naming which total-cost gaps exceed chance. Alternatives: two sentences in the text, or leaving it out. The minutes note of Table `tab:per1000` was corrected: minutes are the mean over all healthy releases, a rolled-back one counting until its rollback, so "at least 30" holds only for releases that ship.
- **Post hoc wording (2026-12-07, User):** the student holds that the staged tests replaced the single-stage ones because a single-stage test does not measure a rollout, whatever its result; the table notes say "Post hoc", and the text need not. Recorded fact: the single-stage verdict was already "no clear difference", and the staged one is not more favourable to SARSOP.
- **Table format, both real-data tables (2026-12-07, User):** Table `tab:realnoise` follows Table `tab:realverdict`'s approach: notes say only what the test is and what each column counts, no results or chance statements (the student removed the chance note from Table `tab:realverdict` in Overleaf; the generators now match). Which total-cost gaps exceed chance is printed by `scripts/staged_real_noise_table.py` for the text: beyond chance SPRT (9), CUSUM and SPRT (16), CUSUM and SPRT (raw numbers); within chance belief threshold and CUSUM (9), Argo gate.
- **D110b, the same blocks as Table `tab:realnoise` (2026-12-07, User; post hoc):** the labeled staged run gains the 16-symbol set (SARSOP re-solved latency-only on the 16-symbol set, cached; CUSUM and SPRT with their 16-symbol settings) and the rules on the raw numbers (CUSUM and SPRT with their raw-number settings, latency part of the likelihood ratio only; the Argo gate reads only errors, which these data lack). Raw-number rules are compared with SARSOP on the 16-symbol set, as in Table `tab:per1000`. The 9-symbol rows are unchanged (checked against the D110 files). Code check (model noise): noise rolled back 0-1.5% for every policy. Result: the same pattern in every block. SARSOP stops 2-11 points more real regressions, rolls back up to 4 points more noise, and stops far fewer at 1% or 5% (by 21-32 points); verdict "no clear difference" against every rule in both datasets. Both tables' notes now hold only the column definitions and "Post hoc." (the student's choice; the prose explains the tests).
- **Aligned columns (2026-12-07, User):** Tables `tab:realverdict` and `tab:realnoise` share four columns: regressions stopped (real regressions; mild bugs in the Wikimedia run), stopped at 1% or 5%, healthy changes rolled back (noise cases; healthy releases), minutes to ship a healthy change (over the changes that ship). Table `tab:realnoise` keeps harm and drops total cost (the student's choice). The Wikimedia run now records the stop stage; its rerun reproduced every earlier number exactly. New Wikimedia facts: SARSOP stops 93% (9-symbol) and 97% (16-symbol) of mild bugs, about as many as the rules or more, but almost none at 1% or 5% (0.1%, 0.7%) where the rules stop 19-71%.

### D112. Section IV keeps the policy and forest figures; the overview ladder is dropped (2026-12-07, User)

- **Decision:** Fig. `fig:overview` (gain from reading telemetry, with the per-stage belief rule at 91% against SARSOP's 94%) leaves the paper. Section IV keeps Table `tab:per1000`, Fig. `fig:policy` (one paragraph on where SARSOP holds) and Fig. `fig:forest` (one paragraph on the 72 comparisons).
- **Alternatives:** keep all three (about 280 words of prose plus three captions); the forest only; the overview and the forest.
- **Why:** the paper was already 6 full pages with about 800 words of Abstract, Introduction, Related Work and Conclusion still to write. The forest carries the robustness claim; the policy figure is the only picture of what the POMDP policy does. The ladder's point (most of the lead comes from holding with per-stage bars, not from planning) is lost from the paper.
- **Reopen if:** the course confirms references do not count and space remains after the other sections are written.

### D113. A counts table replaces the robustness forest figure (2026-12-07, User)

- **Decision:** Table `tab:robustness` (`scripts/robustness_table.py`, from `results/iter5r/stats_margins_first_look.csv`) replaces Fig. `fig:forest` in Section IV: one row per kind of change (one model setting, wrong model, prices, against CUSUM, all), counting the comparisons SARSOP is better in, ties and is worse in (95% interval of its saving above, containing, below zero), with the median and range of its saving over the wins in bad requests per release. The three losses, Holm and TOST go in the prose.
- **Alternatives:** keep the forest with an explanation; one stacked bar per kind of change; two sentences without a float.
- **Why:** the student said they "would have no idea what to make of" the forest. The table reads without a key, shows counts and sizes, and is smaller than the figure.
- **Reopen if:** a reviewer asks to see each comparison's interval (the forest stays in `figures/paper/iter5r/`).
- **Amended 7 Dec:** the main setting gets its own row (4 comparisons: against the best rule, the SPRT, and against CUSUM, each at both drifts). Before, its two SPRT comparisons sat in "One model setting changed", where nothing was changed.
- **Amended again 7 Dec (User):** the main setting is left out altogether. The student: it "doesn't seem like a robustness check... it doesn't state how the world has changed." The main setting against the SPRT and CUSUM is Table `tab:per1000`'s headline (one home per number). The table now counts 68 comparisons in 34 changed settings: 52 better (40 after Holm's correction over 68), 13 ties (6 equivalent), 3 worse.

### D114. Table tab:per1000 in the real-data tables' columns (2026-12-07, User; post hoc)

- **Decision:** the simulation table uses the columns of Tables `tab:realverdict` and `tab:realnoise`: mild bugs stopped, stopped at 1% or 5%, healthy releases rolled back, minutes to ship a healthy release (over those that ship), harm; it keeps its own last column, the total cost above SARSOP (the objective). "Time saved by SARSOP" is dropped. Same group headings (9-symbol set, 16-symbol set, raw numbers) and the same bolding (best in its group). The three tables stay separate.
- **Alternatives:** one merged page-wide table (about 18 number columns, many blanks: the Argo gate is absent from the latency-only Mozilla and Rust tests); leave as is.
- **How:** `scripts/table3_stages.py` re-runs the ten policies with their committed settings on the evaluation seed and records the stage of each rollback; every committed rate, minute and harm value is reproduced exactly (`results/iter5r/table3_stages.csv`). `reviewer_tables.latex_per_1000` writes the table from it.
- **New number:** SARSOP stops 0.0% (9-symbol set) and 0.5% (16-symbol set) of mild bugs at 1% or 5%, against 14-77% for the rules; the same pattern as on the real data.
- **Reopen if:** space runs out (the table is one column wide, as before).

### D115. Fig. fig:policy shows SARSOP's measured action shares per stage (2026-12-07, User; post hoc)

- **Decision:** Fig. `fig:policy` (`make_figures.py policy_bands`, same file name) shows the share of progress, hold and roll back among SARSOP's decisions at each stage, in three panels by true health (healthy with silent, which looks the same to every window; mild bug; critical bug). SARSOP on the 16-symbol set at the fitted drift with the first look, as in Table `tab:per1000`; the forced first hold is left out; 1,500 releases per health on the evaluation seed.
- **Alternatives:** (A) a map over the belief in a mild bug on a stretched (logit) axis, silent at its 1.5% floor, with dots for typical releases (rollback above 88-89% at every stage; holds only at 25%, above 17%, and 50%, above 0.3%); (C) keep the belief-slice map.
- **Why:** the old map held the unhealthy part of the belief at the prior mix (51% mild bug, 19% critical, 30% silent). After the first window no real belief keeps that mix: critical bugs are settled, silent bugs stay at their prior because no window shows them, so the 50% row looked like a near-permanent hold while SARSOP progresses there in 90.4% of healthy releases. The student found B easiest to read; it matches their caption "Rates of SARSOP actions per stage".
- **Numbers (progress/hold/roll back, %):** healthy 100/0/0 at 1-10%, 98.6/1.4/0 at 25%, 90.4/9.6/0 at 50%; mild bug 100/0/0 at 1%, 99.5/0/0.5 at 5%, 86.7/0/13.3 at 10%, 10.4/46.2/43.3 at 25%, 3.7/65.3/30.9 at 50%; critical 1.2/49.5/49.3 at 1%, 0/0/100 at 5%.
- **Lost:** the figure no longer shows a belief, so "the rollback threshold is the same at every stage" has no support in it (true on both slices: 46% on the prior mix, 88-89% on the mild-bug slice; draft A is in the scratchpad history of this session, not committed).
- **Reopen if:** the paper needs the belief view back (draft A's code is a few lines on top of this function).

### D116. Robustness count corrected to 66; a per-setting table drafted (2026-12-07, Claude, found while drafting the per-setting table)

- **Correction:** the price sweep includes its own centre point, `main = None`, which is the main setting (the same margins: 18 [6, 30] and 27 [15, 39]). D113's amendment removed `case == "main"` but not this copy, so the table counted the main setting twice. Without it: 66 comparisons in 33 changed settings (22 model-and-world, 28 world-only, 16 price); 50 better (40 after Holm's correction over 66), 13 ties (6 equivalent within ±30), 3 worse; typical saving 26 (7 to 89). `scripts/robustness_table.changed` drops it; the paper table and packs updated.
- **Row names:** "Model and world changed", "Only the world changed", "Prices changed" (the student: the table was "very vague about how the worlds were changed").
- **Drafted, not used (User, 7 Dec):** `robustness_table.py --full` writes one row per changed setting (main value, changed to, SARSOP's saving at the fitted and the doubled drift; "tie" when the 95% interval contains zero). The student chose the short counts table plus one or two sentences of prose naming the changed settings (alternatives: the 33-row table in the main text, about a third of a column more; or in the appendix).
- **Amended 7 Dec (User):** the student found the per-setting list "too fine grained" and asked for broader but descriptive categories. The counts table now carries one note per kind of change naming, in grouped terms, what was changed (telemetry noise, traffic, how many releases are unhealthy or silent, bug strength, a slower canary, each price lower and higher), and a column "After Holm" (16, 11, 13; 40 in all), so the prose need not repeat the table's counts.
- **Amended again 7 Dec (User):** "too much information in the footnotes". The long notes become a short descriptor under each row name (noise, traffic, share of unhealthy releases; bug strength, noise, slower canary; each price, lower and higher); three short notes remain; the per-setting list moves to `docs/robustness_settings.md` (`robustness_table.py --md`), cited from the table note through `canary_code`. The link works for readers only once the repository is public and this branch is on its default branch.

### D117. Publish the research repository (2026-12-07, User)

- **Decision:** make the research repository public so the paper's code citation (`canary_code`) and the robustness table's per-setting list can be read. `iter-4` merged into `master` (the default branch the link opens; fast tests pass, 225), with an MIT licence (`LICENSE`; the README notes that the Wikimedia snapshot and the SARSOP binary keep their own terms).
- **Privacy and licence check (7 Dec, whole history, 743 commits):** no keys, tokens or passwords; no textbook PDFs or SARSOP binary (history 1.6 MB); no Project 3 code. The only raw third-party data is the Wikimedia snapshot (aggregated public Grafana counts; licence not confirmed, low risk). The student's Gmail address is the author email on 91 commits and is in `pyproject.toml`; the student chose to publish as is (alternatives: rewrite the history with the GitHub noreply address; fix the files only; keep it private).
- **Status:** the visibility change itself is refused through this session's GitHub proxy (repository settings writes are not permitted); the student flips it in GitHub (Settings, General, Danger Zone, Change visibility).

### D118. Publish the final paper under CC BY 4.0 (2026-12-11, User)

- **Decision:** the final paper (the private paper repository at commit 5a8602b, submitted 7 Dec) replaces the pre-submission skeleton in `paper/`: `main.tex`, `refs.bib`, `tables/`, `figures/` and a built `main.pdf` (6 pages). The paper is licensed CC BY 4.0 (`paper/LICENSE`); `LICENSE` now says MIT covers everything except `paper/` and third-party material. The planning notes in `paper/` stay as the pre-submission record.
- **Alternatives:** all rights reserved for the paper (Claude's recommendation: keeps every option open for a later copyright transfer); keep it under MIT (a software licence, odd for a paper); don't publish until a venue is chosen.
- **Reason:** the student wants the paper public and may submit an extended version to a venue later. CC BY 4.0 is the usual preprint licence and is accepted by IEEE, ACM and most CS venues; it cannot be withdrawn, and a later version should cite or disclose this report.
- **Notes:** the PDF was built here from the final source, not downloaded from Overleaf; `placeins` was stubbed in the local build (loaded but unused). No private address in the paper; the author's university email is on the title, as in the proposal already in `docs/`.
- **Reopen if:** a venue's preprint policy conflicts, or the Overleaf PDF differs from this build.
