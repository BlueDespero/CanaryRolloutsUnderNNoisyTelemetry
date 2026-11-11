# Plan: Iterations 0 and 1 (Python canary-rollout POMDP)

## Context

The repo has no code yet: only README, `.gitignore` (Python template), CLAUDE.md, `docs/`, `reports/` and `research_notes/`.
- **Deadlines:** status update Fri 13 Nov, 5pm PT. The plan schedules Iteration 0 for Wed 11 to Fri 13 Nov and Iteration 1 for Sat 14 to Tue 17 Nov.
- **Goal:** the user wants both iterations done quickly, so that problems with the approach show up early.
- **Settled:** Python 3.12 via `uv`. The user writes the status update's prose; Claude supplies only the figures, numbers and checklist.

### Solver decision (revised after review): use a pre-existing solver for the main results

Answer to "should we use a pre-existing solver?": **yes, for the solver that produces the headline policy.**
- **Main solver:** SARSOP is mature and state of the art. Its prebuilt Windows `pomdpsol.exe` already solved Tiger on this machine (19.3711/19.3721, 0.02 s). It takes `.pomdpx` input and returns alpha vectors with a certified upper/lower bound gap. We don't need finer control than that: its alpha vectors give the policy, the belief-space policy maps and the bound gap the paper reports.
- **Hand-written, only where nothing usable exists:**
  - the Bayes belief update: about 10 lines, and every simulated policy needs it;
  - QMDP and FIB: about 20 lines each. No Windows-installable Python package provides them, and they are analysed baselines in the paper ("QMDP never holds" is a result).
- **Dropped:**
  - own PBVI;
  - own exact value iteration (SARSOP solves the toy exactly enough).
- **Second pre-existing cross-check, used only if a SARSOP result looks wrong:** `pomdp-toolkit` 0.0.4. It is pure Python with Perseus/HSVI. It is immature and has no docs, so it is a dev-only dependency.
- **Main risk:** the `.pomdpx` writer and exe are proven on Tiger only. They are therefore built and tested first, in Iteration 0.

### Housekeeping before coding (once plan mode ends)

- ~~Save the Python/Windows report to `reports/`~~ (done).
- Update the plan report's stack section (and CLAUDE.md's stack bullets, which still list own PBVI and exact VI) to match the solver decision above, as part of commits 3 and 4.
- ~~Move the parameters-and-risks research into the project~~ (done: it was written directly to `research_notes/` and `reports/`).

## Running list of questions for course staff

- **The file:** add `docs/staff-questions.md` to the repo, committed on `master` with the housekeeping commits.
- **Format:** each entry gives the decision at stake, the options, our default, why staff expertise helps, and when the entry was added and from which source.
- **CLAUDE.md rule:** whenever research or coding hits a decision that course staff or experienced POMDP researchers could settle better than we can, append it to this file. Typical examples are modelling-formulation choices, acceptability of synthetic evaluation, and course-policy ambiguity. The user picks the top 3–5 for the status update.
- **Seed entries:** take all 17 candidates, with options and defaults, from `research_notes/Canary POMDP parameters and risks/status_update_questions.md`, grouped as follows.
  - **Status update, ranked.** Each question is closed, states our default and a commit-by date, and is anchored to the toy or Iteration 1 result.
    1. Which comparison against a tuned SPRT and threshold suite would convince a POMDP reviewer? Should the paper break the POMDP's gain down into what comes from belief tracking and what comes from lookahead?
    2. Static health with γ = 0.995 vs latent-onset faults or an undiscounted formulation. This decides whether "hold" has value.
    3. Is a calibrated synthetic simulator plus a deliberately misspecified one acceptable evidence, or is trace replay expected?
    4. A scalar reward with a Pareto sweep vs a constrained POMDP (Jamgochian, Corso & Kochenderfer 2023).
    5. Optional: discretised SARSOP vs POMCPOW on continuous telemetry.
  - **One private Ed post this week:**
    - Do references and appendices count toward the 4–6 pages?
    - What format should the AI disclosure take?
    - How should a prebuilt solver binary be cited?
    - Optional: confirm that Project 3 code is kept separate.
    - Search Ed for existing answers first.
  - **Decide ourselves:**
    - SARSOP licensing: mixed Apache-2.0 / zlib / GPL-2.0, which is fine as a subprocess;
    - paper rather than video;
    - 3 health states;
    - prior calibration;
    - marking the stage as fully observed in the `.pomdpx`, MOMDP-style (Ong et al. 2010), once the attribute name is verified.

## Commit conventions (from cbea.ms/git-commit, git-commit(1), conventionalcommits.org)

- **One logical change per commit, and each commit builds and passes the tests.** If the subject needs "and", split the commit.
- **Subject line:**
  - imperative mood ("Add QMDP solver");
  - capitalized, with no trailing period;
  - 50 characters or fewer (72 is the hard limit).
- **Body:**
  - separated from the subject by a blank line, wrapped at 72 columns;
  - explains *what and why*, not how;
  - names the textbook algorithm or source when relevant.
- **Trailer:** end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. This doubles as the AI-disclosure audit trail.
- **No Conventional-Commit `type:` prefixes.** There is no release tooling to consume them, and the prefix clashes with the capitalized-subject rule.
- **Branches:** housekeeping commits go to `master`, then one branch per iteration (`iter-0`, `iter-1`), merged after `/code-review`.

## Repo layout

```
pyproject.toml  uv.lock  .python-version
src/canary/
  pomdp.py        TabularPOMDP: T[a,s,s'], O[a,s',o], R[s,a], gamma, b0, names; validate()
  belief.py       Bayes update (AFDM eq. 19.7), floored, never divides by zero
  solvers/        qmdp.py, fib.py, sarsop.py (.pomdpx writer + subprocess + policy parser)
  models/         tiger.py, toy.py, observation.py, canary.py
  policies.py     AlphaVectorPolicy, FixedSchedule (B0), FlaggerThreshold (B1)
  simulate.py     seeded episodes with common random numbers; metrics
scripts/          fetch_sarsop.py, run_toy.py, run_iter1.py
tests/            pytest, one file per module
tools/sarsop/     pomdpsol.exe + 3 DLLs + licence files (gitignored; mixed Apache-2.0/zlib/GPL-2.0)
data/             downloads (gitignored)    results/, figures/  script outputs
```

Port code from the research prototype `scratchpad/solvers/mini_solvers.py` (belief update, QMDP, FIB) and the `.pomdpx` writer and parser in the Python-on-Windows report (Step 3). Neither needs writing from scratch.

## Iteration 0: toolchain, SARSOP proven, toy result (target Thu 12 Nov)

| # | Commit (branch) | Content and test |
|---|---|---|
| 1 | Ignore local textbook PDF (`master`) | The `.gitignore` change already made |
| 2 | Add project proposal (`master`) | `docs/AA228_CS238_Project_Proposal___Cezary_Troska.pdf` |
| 3 | Add research reports and notes (`master`) | `reports/`, `research_notes/` |
| 4 | Add CLAUDE.md project guidance (`master`) | Current CLAUDE.md, plus the rule to log staff questions |
| 4a | Add running list of staff questions (`master`) | `docs/staff-questions.md`, seeded as above |
| 5 | Set up uv project on Python 3.12 (`iter-0`) | `uv python pin 3.12`, `uv init --package --name canary`, `uv add numpy scipy matplotlib mpltern pandas`, `uv add --dev pytest`; gitignore `tools/`, `data/` |
| 6 | Add tabular POMDP container | `validate()` checks stochastic rows, non-negativity and absorbing terminals; tests |
| 7 | Add Bayes belief update | Floored update; test that the posterior shifts the right way |
| 8 | Add Tiger reference model | Listen −1, wrong door −100, right door +10, accuracy 0.85 |
| 9 | Add QMDP, FIB and BAWS bound | BAWS is the one-line best-action-worst-state lower bound used in the bound-ordering check. Test: Tiger γ = 0.75 QMDP U(b0) = 29.0, derived by hand (fully observed V = 10/(1−0.75) = 40, so listen gives −1 + 0.75·40). FIB is checked to lie between the true value 1.933 and QMDP, and below QMDP everywhere |
| 10 | Add SARSOP binary download script | Downloads both JuliaBinaryWrappers tarballs and verifies the sha256 hashes (`23E5A5…6CC6`, `AE97A9…52CB`); extracts `pomdpsol.exe`, `pomdpsim.exe` (independent Monte Carlo check), the 3 DLLs and the licences into `tools/sarsop/` |
| 11 | Add SARSOP solver via pomdpx files | Test: Tiger γ = 0.95 lower bound ≈ 19.371 and γ = 0.75 ≈ 1.933 (both published values). Skipped if the binary is absent |
| 12 | Add two-state toy canary model | Health {good, bad}, one stage plus {Done, RolledBack}; observations normal/elevated (0.1 / 0.6); γ = 0.95 |
| 13 | Add toy policy comparison script | Solves with SARSOP and QMDP; plots U(b) and action vs P(bad) → `figures/toy_policy.png`. Expected: QMDP never holds, SARSOP holds in a middle band |
| 14 | Document project commands in CLAUDE.md | `uv run pytest`, a single test, the scripts |

**Exit criteria:**
- `uv run pytest` passes.
- Tiger matches the published values.
- The toy figure exists.
- `/code-review` has been run, then merge to `master`.
- I hand over a status-update kit: the figure, the threshold table, the revised timeline, three staff questions, and a disclosure line for the user to reword.

## Iteration 1: full 21-state model (start immediately after Iteration 0)

### Parameters (justified in `reports/Canary POMDP parameters and risks.md`)

All values live in a `CanaryParams` dataclass. Each field's docstring cites the report row that justifies it. Physical quantities are stored in physical units (requests, error rates, minutes). Rewards are derived from them in **full-outage minutes**, normalised so that a critical bug reaching 100% = −1 (DMU15 §3.1.6; that outcome costs 2.94 full-outage minutes, with a 99.9% SLO allowing 43.2 per month). Iteration 1 uses no downloads. Iteration 2's data replaces the numbers without code changes.

| Parameter | Value | Basis (details in the report) | Sweep |
|---|---|---|---|
| Prior healthy / regression / critical | 0.85 / 0.11 / 0.04 | A bundle of ~80–160 changes at 0.1–0.2% bad per change (Meta, IBM); between DORA's elite and high tiers; critical:regression ≈ 1:3 (Teams sev split) | P(bad) 0.02, 0.15, 0.25 |
| Critical reaches 100% | −1 | Normalisation anchor | via severity / mitigation time |
| Regression reaches 100% | −1 | Linear error-budget accounting; regressions go undetected far longer (ratio ≈ 1.2–2.0) | 0.1, 0.3, 1, 3 |
| Healthy completion | +0.25 | Free but bounded: revealed preference ≥ 0.09–0.18; +1 made a false rollback as costly as a critical bug | 0.05 – 1 |
| False rollback | −0.03, plus forfeiting the +0.25 | 2–4 engineer-hours (hourly rate assumed) | 0.003, 0.03, 0.1 |
| Time cost | −0.001 per step, on hold and progress | An engineer watching one window; must not exceed the hidden discount cost | 0 – 0.005 |
| γ | 0.995 | 0.95 hid a delay cost 25× the explicit one and gave a 20-step horizon | 0.95, 0.99, 0.995, 0.999 |
| Step length | 5 min, one analysis window | Argo's 5-min analysis example; Flagger's interval is 1 min | 1, 5, 15 min |
| Per-step exposure | derived: critical 0.083 × share, regression 0.0034 × share | Share × excess failure × 5 min ÷ 2.94 | follows error rates |
| Residual exposure after rollback | one step's exposure, at every stage | A canary tool shifts traffic in minutes; incident MTTR measures human response | 0, 5, 30 min |
| Stages | 1, 5, 10, 25, 50, 100% | Apple, Uber, Slack, Flagger, AWS one-box | ablation {1, 10, 50, 100} |
| Requests per window R | 3e4 (100 req/s × 5 min) | Assumption; **main difficulty knob** | 1e4, 3e4, 1e5 |
| Error rate healthy / regression / critical | 0.1% / 0.3% / 5% | 0.1% is within 99.9% SLO practice; regression ×3; Kayenta's "≤10% tolerated, ≥50% fails" framing | regression ×2–×10; critical up to 50% |
| σ of log-latency | 1.0 | ln(p99/p50)/2.326 with a tail ratio of ~10 | 0.5, 1.0, 1.5 |
| Latency shift regression / critical | +5% / +100% | SRE Workbook examples ("10% longer", "10× latency") | +5–20%; +50% to ×10 |
| Observation alphabet | Each window is flagged by an exact Binomial / normal p-value (cut ≈ z 2). Flagged windows are split by effect size. 9 telemetry symbols + 1 terminal | z-bins at 2/4 saturated and merged regression with critical; exact p-values fix the small-n miscalibration; 3 levels keep 85–89% of the mutual information | flag cut z 1.64/2/2.33; 3–4 levels |
| No-data symbol | dropped (n_min 50 never triggers at R = 3e4) | — | revisit if R = 1e4 |
| Observation floor | 1e-3 | 1e-6 let a single window carry a likelihood ratio near 1e6 | 1e-6, 1e-4, 1e-3 |
| `max_steps` | ≥ 2,000 | γ^50 = 0.78 at 0.995, so 50 truncated returns | — |

With these values, detection per window at the 1/5/10/25% stages is 0.18/0.71/0.92/1.0 for regressions, and false alarms are 0.026–0.044. Hold versus progress is therefore a real trade-off at low stages. **Known limitation:** critical bugs are caught in one window at every stage, so the policies differ only on regressions. If Iteration 1 confirms that, the fallback is latent-onset faults or R = 1e4.

### Commits

| # | Commit (`iter-1`) | Content and test |
|---|---|---|
| 15 | Add telemetry observation model | n_c = s·R. Errors ~ Binomial(n_c, p_h). Mean log-latency ~ N(μ+δ_h, σ/√n_c). Each window is flagged by an exact p-value, and flagged windows are split by effect size (9 symbols + 1 terminal). Analytic O(o|h,c), floored at 1e-3. Tests: agrees with Monte Carlo; per-stage detection rates match the report (0.18/0.71/0.92/1.0); maximum |log likelihood ratio| per window is reported |
| 16 | Add 21-state canary POMDP | {healthy, regression, critical} × {1, 5, 10, 25, 50, 100, RolledBack}; 100% and RolledBack are absorbing and zero-reward. Test: `validate()` passes; progress, hold and rollback transitions are correct |
| 17 | Add alpha-vector and baseline policies | The alpha-vector policy tracks the exact belief. B0 is a fixed schedule. B7 is a myopic belief threshold (roll back when P(bad) > θ, else progress), needed by the SARSOP-vs-B7 disagreement check. B1 is Flagger-style: pass on all-normal; progress after k passes; roll back after N failures (N in 2, 5, 10) |
| 18 | Add seeded episode simulator | The same seed per episode for all policies; `max_steps` ≥ 2,000. Noise indexed by (episode, stage, visit). 2,000 episodes per true health state, prior-weighted. Metrics overall and per true health: return ± 1.96 SE, false-rollback rate, escape rate, steps to 100%, stage at rollback. Test on a deterministic tiny case |
| 19 | Add iteration 1 experiment script | Solves with SARSOP (`--precision 1e-4 --timeout --srand`), QMDP and FIB. Asserts SARSOP LB ≤ SARSOP UB ≤ FIB ≤ QMDP at b0. Tunes B1 on seed set A and reports on set B; runs the per-health-state episodes → `results/iter1_table.csv`, per-stage ternary policy maps (mpltern), belief traces. Also runs 3 prior points (P(bad) 0.02, 0.15, 0.25) × R ∈ {1e4, 3e4, 1e5} |
| 20 | Record iteration 1 findings | `results/iter1_findings.md`: answers to the early-warning checks below |

**Exit criteria:**
- Tests pass.
- The SARSOP relative gap is < 1e-3.
- The Monte Carlo return of the SARSOP policy matches its alpha-vector value at b0 within the 95% CI.
- The findings file is written, then `/code-review`, then merge.

## Early-warning checks (the reason to move fast)

The full list of 20 checks, each with a test and a response, is in `reports/Canary POMDP parameters and risks.md`. Each check below becomes a pytest test or an assertion in `run_iter1.py`.

| Check | What a failure means | Response |
|---|---|---|
| `.pomdpx` round-trip; re-solve with states/observations permuted (value unchanged); asymmetric tell-tale model | Ordering or transposition bug in the export | Fix before trusting anything |
| Bounds: BAWS ≤ SARSOP LB ≤ UB ≤ FIB ≤ QMDP at b0. Every run sets `--precision 1e-4 --timeout --srand`, and the relative gap is computed ourselves | Solver not converged; the default precision is an absolute 1e-3, and a timed-out run still writes a policy | Raise the time limit; report the gap |
| Monte Carlo return ≈ SARSOP value at b0, cross-checked with `pomdpsim` | Model or simulator mismatch | Compare symbol-sampled vs telemetry-binned evaluation |
| Vertex test: certain critical → roll back, certain healthy → progress, at every stage. Procrastination test: share of episodes hitting `max_steps` | Reward or discount pathology | Revisit γ and the time cost |
| Ray test: action changes along healthy→bad lines (≤ 2 expected) | Bug, unconverged bound, or an unordered alphabet | Inspect the policy map |
| Observations are drawn at the post-transition stage; decide whether the first action is taken blind on the prior | Evidence double-counted or misattributed | Test explicitly |
| Does SARSOP hold, counting post-first-window holds separately from confirmatory holds after an alarm? | No value of information | Low-traffic sweep R = 1e4; latent-onset faults |
| Do policies tie, i.e. does a tuned B1 match SARSOP? Re-solve with 2 health states; count beliefs where SARSOP and B7 disagree | The problem degenerates into a per-stage SPRT | Emphasise cross-stage and 3-way advantages; add B6 SPRT early |
| 2,000 episodes per true health state per policy, weighted by the prior (AFDM eq. 14.4); common random numbers indexed by (episode, stage, visit), with the return correlation verified | Too few critical episodes; CRN not effective | Increase n; fix the noise indexing |
| Baselines tuned on seed set A, reported on seed set B | In-sample inflation (the 2018 Roomba project) | Always split |
| Conclusions stable across the 3 prior points and the 3 R values | Results driven by the prior or by difficulty | Make that the main sweep axis in Iteration 3 |

## Verification

1. `uv run pytest` passes, with SARSOP tests running once `uv run python scripts/fetch_sarsop.py` has been executed.
2. `uv run python scripts/run_toy.py` produces `figures/toy_policy.png` showing QMDP vs SARSOP behaviour.
3. `uv run python scripts/run_iter1.py` prints the bound checks and the policy table, and writes the CSV and figures.
4. `git log --format='%s'` shows small, imperative subjects of 50 characters or fewer, one change each.
