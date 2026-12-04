# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Solo final project for Stanford AA228/CS238 (Decision Making Under Uncertainty), Autumn 2026: model the progress/hold/rollback decision in a staged canary rollout as a POMDP, solve it, and show it beats tuned industry heuristics in a credible simulator. The submitted proposal is `docs/AA228_CS238_Project_Proposal___Cezary_Troska.pdf`.

## Current state

Iterations 0–3 are merged into `master` (findings: `results/iter1_findings.md`, `results/iter2_findings.md`, `results/realism_findings.md`, `results/iter3_findings.md`). Iteration 4 (harm in outage-minutes, price sweeps, the speed-vs-harm Pareto plot, one figures script; `results/iter4_findings.md`) is done; iteration 5 (refit on production data with a pre-registered fit/test split, P(bad) 5%, full rerun, real-data tests T1-T4; plan `docs/plans/iteration-5.md`, D54; `results/iter5_findings.md`) is done on branch `iter-4`; paper-improvement work (D57: analyses, CUSUM, distilled table, extra tuning seeds) is done; on 24 Nov the user chose to refit the drift from adjacent windows only (D58: calibration `iter5r`, tau 0.0344 and 0.0688, the paper's headline; `iter5` stays as robustness) and to add the MongoDB test T5 (D60); reruns run until Sun 29 Nov noon, freeze on Mon 30 Nov morning (D59, dates amended by D75: IEEE two-column, merge and push allowed at the freeze; the last batch is planned in `docs/plans/final-batch-2026-11-26.md`). The paper skeleton, tables and bibliography are in `paper/` (structure only; the prose is the student's). The latest status is `docs/handover.md`. Every decision and its reasons are in `docs/decisions.md`. Iteration 2 parameter values are in `scripts/run_iter2.py`; the iteration 1 values and their justification are in `reports/Canary POMDP parameters and risks.md`. The planning material is:
- `reports/Canary rollout POMDP project plan.md` — the working plan: course requirements, baselines, data/calibration approach, solver stack, and the iteration schedule (iterations 0–6 with exit criteria). Read it before planning any iteration.
- `research_notes/Canary rollout POMDP project plan/*.md` — detailed, source-cited notes behind the plan (course rules, past projects, textbook map, solver software, canary domain/baselines, telemetry modelling, Claude Code commands).

## Commands

```
uv sync                                        # create .venv from uv.lock (Python 3.12)
uv run python scripts/fetch_sarsop.py          # one-off: SARSOP binaries into tools/sarsop/ (gitignored)
uv run pytest                                  # all tests; SARSOP tests skip if the binary is absent
uv run pytest tests/test_sarsop.py::test_pomdpx_round_trip   # a single test
uv run pytest -m "not sarsop"                  # skip tests that call the SARSOP binary
uv run python scripts/run_toy.py               # Iteration 0: figures/toy_policy.png, results/toy_*.csv
uv run python scripts/run_iter1.py             # Iteration 1: 9 scenarios in parallel -> results/iter1_*, figures/iter1_* (~4 min)
uv run python scripts/run_iter1.py --quick     # main scenario only -> results/quick, figures/quick (gitignored)
uv run python scripts/fetch_data.py            # one-off: public datasets into data/ (gitignored, ~280 MB)
uv run python scripts/realism_check.py         # realism checks -> results/realism/ (see results/realism_findings.md)
uv run python scripts/run_iter2.py [--quick] [--timeout S] [--retry-unconverged]  # Iteration 2: 13 calibrated scenarios in parallel (~30 min, set by the SARSOP timeout) -> results/iter2_*
uv run python scripts/run_iter2.py --main-drifts 0.05,0.10 --name iter3/sweep  # Iteration 3 rerun: both D34 main scenarios + sweeps (22 scenarios, SARSOP alphabet tuned per scenario, D35; --fixed-alphabet skips that) -> results/iter3/sweep_*
uv run python scripts/run_iter3.py [--quick | --smoke] [--workers N] [--timeout S]  # Iteration 3 misspecification: 26 pre-registered + 2 post-hoc test worlds (27 solves) -> results/iter3/misspec_*; --smoke is a 1-world check (~1.5 min) written to a temp dir
CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/...  # opt-in: reuse solved scenarios across runs (gitignored; also a checkpoint after a restart)
uv run python scripts/real_false_alarms.py     # Iteration 3 step 5: each rule's per-window false alarms, real (Wikimedia, Zenodo, NASA) vs simulated (~3 min) -> results/iter3/real_false_alarms*; cached data only, CANARY_DATA_DIR if data/ is elsewhere
uv run python scripts/iter3_tables.py [--dir results/iter4]   # tables in measurable units -> <dir>/tables.md
CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/run_iter4.py costs|pareto [--workers N] [--quick]  # Iteration 4: price sweep (18 scenarios, ~1 h on 3 workers) / Pareto points (~1-2 h) -> results/iter4/
CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/make_figures.py [--only NAME ...]  # every paper figure from committed results -> figures/paper/
uv run python scripts/fit_noise.py             # Iteration 5: pre-registered noise refit (docs/plans/iteration-5-preregistration.md) -> results/iter5/noise_fit.json
CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/run_iter2.py --name iter5/sweep  # Iteration 5 rerun on the refitted mains (also run_iter3.py, run_iter4.py costs|pareto, make_figures.py -> figures/paper/iter5)
CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/ibm_incidents.py   # tests T2-T4: ibm_incidents.py, firefox_replay.py, gitlab_false_alarms.py --results results/iter5; T1 = real_false_alarms.py under iter5
uv run python scripts/fit_noise.py --adjacent-only   # D58 refit (tau from adjacent windows only) -> results/iter5r/noise_fit.json
CANARY_CALIBRATION=iter5r uv run python scripts/run_all.py [--analysis-only] [--fresh] [--only STEP ...]  # every step for one calibration, in priority order, resumable (.cache/run_all); --analysis-only = the freeze check (D59)
CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/cusum.py|value_ceiling.py|distill_policy.py|policy_structure.py|tuning_seeds.py   # D57 analyses (run_all runs them in order)
CANARY_CALIBRATION=iter5r uv run python scripts/paper_stats.py   # Holm, TOST, Wilson, IBM cluster bootstrap, ablation ladder -> results/<cal>/stats.md
CANARY_CALIBRATION=iter5r uv run python scripts/paper_tables.py  # LaTeX tables and main-text figure PDFs -> paper/
CANARY_CALIBRATION=iter5r uv run python scripts/check_paper_numbers.py [main.tex] [--csv]  # flag numbers in the paper prose that no fact sheet or result file contains (critique only)
```

## Code map

- `src/canary/pomdp.py`: `TabularPOMDP` with arrays `T[a,s,s']`, `O[a,s',o]`, `R[s,a]`, and `validate()`. Every model and solver uses these conventions.
- `src/canary/belief.py`: the Bayes filter used by every simulated policy.
- `src/canary/solvers/`: each solver returns `AlphaVectors` (`value(b)`, `action(b)`).
  - `sarsop.py` writes `.pomdpx`, runs `tools/sarsop/pomdpsol.exe` and parses the policy and the final bounds. Check `converged` and `relative_gap`; a timed-out run still returns a policy.
  - `qmdp.py`, `fib.py` (upper bounds) and `baws.py` (lower bound) are the hand-written baselines.
- `src/canary/models/`: `tiger.py` is the solver ground truth (1.933 at γ = 0.75, 19.371 at 0.95); `toy.py` is the two-state Iteration 0 model.
- `src/canary/policies.py` also holds `CusumPolicy` (B8, D57: an SPRT whose sum never drops below 0) and `DistilledTable` with `points_table` (SARSOP distilled into per-stage points and two thresholds, D57).
- Calibrations: `run_iter2.CALIBRATION` (`iter3`, `iter5`, `iter5r`); `ITER5_FAMILY` and `CAL_RESULTS` (results/<calibration>) are what every iteration 5-style script uses.
- `src/canary/static_policies.py`: industry static-threshold gates (Flagger, Argo, CodeDeploy alarm, SLO burn rate, Kayenta-style). They judge raw window telemetry delivered through `Policy.see_telemetry`.
- `src/canary/experiment.py`: the shared pipeline (solve, check, tune baselines on seed A, report on seed B, figures) used by `run_iter1.py` and `run_iter2.py`.
- Observation alphabets (D35): `TelemetryParams.flag_alphas` (loosest first; None = the 9 default symbols). `experiment.solve_scenario` solves SARSOP for 5 candidate alphabets (`alphabet_candidates`: default + 2 "slight level" + 2 "moved line", shortlisted by I(H;O)) and keeps the best on SEED_TUNE; rows show "SARSOP" (tuned) and "SARSOP [fixed 9 symbols]". Baselines keep the default alphabet; B1 and Kayenta refuse others. The terminal observation is the model's last index (`policies.terminal_index`).
- Misspecification (D28, D36): `simulate.run(..., world=...)` lets a true world make the telemetry and rewards while policies believe the assumed one; `experiment.solve_scenario` returns a reusable, picklable `Solution` and `run_misspecified` evaluates it in a true world with paired regret against the re-solved/re-tuned reference. `scripts/run_iter3.py` holds the pre-registered test worlds (commit changes to them before running).
- Realism options (`TelemetryParams.latency_drift`, `error_rate_cv`, the `silent` health, `CanaryParams.inflight_cost`) default to the Iteration 1 behaviour. Their calibrated values and sources are in `scripts/run_iter2.py` and `results/realism_findings.md`.
- Harm (D48): `canary.harm_table(params)` gives each (state, action)'s harm to users in full-outage minutes, counted from the rollout start; `simulate` records it per episode and `summarise` reports `harm_minutes_per_100`. `CanaryParams.harm_weight` multiplies only the reward's harm terms (Pareto sweeps). The Pareto speed axis is minutes until a healthy release ships, a false rollback counting as a retry (D49).
- Finding from Iteration 0: QMDP over-holds rather than never holding. It assumes the state is revealed after one step, so waiting looks almost free. Some research notes predict the opposite.

## Language and stack: Python (user decision)

The user wants the project in **Python, not Julia**. The plan report has been updated accordingly; `research_notes/Canary rollout POMDP project plan/solver_software.md` still describes the superseded Julia stack. The Python/Windows findings are in `research_notes/Python POMDP solvers on Windows/`.
- The model is tiny (28 states = 4 healths x 7 stages, 3 actions, 10-17 observation symbols with the tuned alphabets): an explicit NumPy model (T[a,s,s'], O[a,s',o], R[s,a]). **SARSOP is the main solver.** Only the Bayes filter, QMDP, FIB and the BAWS lower bound are hand-written; they are baselines and bounds. Own PBVI and exact VI were deliberately dropped. `pomdp-toolkit` (dev-only) is a fallback cross-check. Validate everything on Tiger first.
- SARSOP: the prebuilt binary from the JuliaBinaryWrappers SARSOP_jll v0.96.1 release, picked per platform by `scripts/fetch_sarsop.py`: Windows `pomdpsol.exe` (`x86_64-w64-mingw32-cxx11`, plus `libstdc++-6.dll`, `libgcc_s_seh-1.dll`, `libwinpthread-1.dll` from CompilerSupportLibraries_jll) or Linux `pomdpsol` (`x86_64-linux-gnu-cxx11`, system libstdc++ only; used on Claude Code on the web). **Only `.pomdpx` input works** (its `.pomdp` parser crashes); policy output is XML. Licence is mixed (Apache-2.0 from ZMDP, zlib for the pomdpx parser, GPL-2.0 for the rest): run it as a subprocess and keep the binary out of the repo.
- `pomdp_py` has only Linux wheels; on native Windows it needs MSVC Build Tools to compile (venv/conda don't help). If needed (optional POMCP stretch), use it inside WSL2 with Python 3.12.
- Use `uv` with Python 3.12 (no system Python; only the Microsoft Store alias). pytest for tests, matplotlib + mpltern for figures. Windows long paths are disabled, so keep `UV_CACHE_DIR` short if a build hits the 260-character limit.

As of 2026-11-11 the machine had no Python or LaTeX installed (only `uv`, Git, WSL); the paper is expected to be written on Overleaf.

## Model (from the proposal, sharpened by research)

- State: hidden health h ∈ {healthy, regression, critical, silent} × observed stage c ∈ {1, 5, 10, 25, 50, 100 %, RolledBack}. Health is static within a rollout and stage is fully observed, so the belief is a point on a 3-simplex per stage — exploit this (exact/grid VI per stage is feasible and gives an upper bound to check solvers against).
- Actions: progress, hold, rollback. Completing 100 % and RolledBack are absorbing terminals.
- Observations: telemetry generated from request exposure (canary requests ∝ stage share); error counts Binomial/Negative-Binomial, latency log-normal (use median/mean log-latency, not p99, at small stages). Offline solvers use a discretised alphabet built from likelihood-ratio/z statistics, not raw metric bins.
- Baselines must be *tuned* versions of real tool logic (Flagger/Argo-style thresholds, Kayenta-style scoring, SLO burn-rate, SPRT, belief-threshold), not naive thresholds — see the plan's baseline table (B0–B7).
- Evaluation: seeded Monte Carlo with common random numbers across policies, results ± standard error, split by true health state.

## Course rules that constrain how Claude helps

- AI-written code is allowed if the student reviews and understands it. **Prose for the status update, final paper, and peer reviews must be the student's own** — Claude may critique, check against the rubric, or generate tables/figures, but must not draft that prose.
- The separate course assignment Project 3 requires hand-typed code; never produce code intended to be pasted into it.
- An AI-use disclosure is required in the paper, so keep the audit trail: commits carry the Co-Authored-By trailer, and transcripts should be exported (`/export`) per iteration since local transcripts expire after 30 days.
- Deadlines (5pm Pacific, 72-hour penalty-free grace then zero): status update Fri 13 Nov, Project 3 Fri 20 Nov, final paper (4–6 pages) Fri 4 Dec, peer reviews Fri 11 Dec 2026.

## How to write for the user

The user asked (13 Nov) for plans, findings and replies that need little domain knowledge:
- Explain every technical term briefly where it first appears (e.g. "SPRT, a test that adds up evidence window by window until it crosses a limit"), including our own labels (B0–B7, "oracle tuning"). The glossary is for reference only.
- Give the *why* for every modelling choice, not just the choice.
- Report comparisons in measurable units: % of bad releases shipped, % of healthy releases wrongly rolled back, minutes to ship, outage-minutes. A bare score difference is not enough.
- When asking the user to decide something, explain the trade-off in plain words first, with a concrete example from the project.

### Paper section packs and reviews (the user's preferences, 2 Dec)

The student writes the paper section by section (prose in `BlueDespero/pomdp-canary-paper`, D80). What helps them understand and write fast:
- **Section packs (format revised 4 Dec, after the §2-§3 rounds; template `notes/packs/FORMAT.md` in the paper repo).** One layered pack per section, so a second "catch-up" pack is never needed. In order:
  1. Header: the section's job, word budget, the floats it owns and where they sit, and "checked on <date> against D<n>"; every number recomputed from its result file that day (an earlier pack carried a stale unit, and a review rounded 53.6 to 53).
  2. Units card: every quantity the section uses, under the exact name the tables use, one name per quantity (the student was lost when "overall score" replaced harm).
  3. Background first, only what is new in this section (4 Dec: "why do we repeat the error wobble and latency drift from the table?"; earlier sections and tables get a pointer, not a re-explanation): the 2-5 ideas the section rests on, each as numbered steps with one worked example in real numbers: how it works, not just what it is (they asked how the bounds are computed, how the belief threshold works, how the 16-symbol set was selected).
  4. Already in the paper: what earlier sections say, quoted with ¶ numbers, so nothing is repeated or contradicted (they asked "Don't I do it already?").
  5. At a glance: one table row per paragraph (reader's question | what to say | key number | source).
  6. Per paragraph: **For the paper** (the facts to state, one per bullet, source file each); **For you only** (background that stays out); **Sceptic's question** (the strongest objection and the honest answer, weak spots included; they asked whether SARSOP grades itself and whether the symbols were chosen to favour it); **If left out** (what the reader would get wrong, which answers "must we include it?"); **Terms** (each marked textbook with § / cited source / our label); strength and pitfalls.
  7. Comparisons with three or more items go in small tables (who reads what, who was tuned on what), not prose.
  8. Choices last, after the background they need, as clickable questions; each option says what it changes in the paper ("I have no idea what the answer is to any of these questions").
  9. Self-check questions, with answers at the end.
  - Writing: one idea per sentence, no nested clauses ("The best one at the prior is therefore a value its policy actually achieves" was too dense); define every label at first use (which healths "bad" covers); standard names with their source (the 68-95-99.7 rule, not a coined name); ready-to-paste LaTeX for tables; example sentences only when asked.
- **Reviews use the same paragraph numbers;** each comment is three short lines (you wrote, the issue, what is true), marked must fix / should fix / optional. Quote the student's own text instead of naming things ("the rule"), and refer to tables and figures by label, since numbers move.
- **Every review and every pack checks terms against the course textbooks** (4 Dec: "Add verification of the paper terminology with the book to regular tasks you do during the reviews"). Books: `docs/dm.pdf` (*Algorithms for Decision Making*, cited `kochenderfer2022afdm`) and `docs/dmu.pdf` (*Decision Making Under Uncertainty*), both gitignored; extract with `pdftotext -layout` and grep. The term table is `notes/terminology.md` in the paper repo; add new terms to it. Reviews get a **Terms** block: a term the book names differently, a method attributed to the book that is not in it (Tiger, SPRT, CUSUM, GLR), or a coined name where a standard one exists. Swap a term in the student's prose only when they ask; otherwise report it.
- Explain every term in plain words with a concrete number the first time; never assume jargon (they asked about "one-sided tail probability", "per-request spread of log-latency", "16 symbols").
- Give the reason for every suggestion; respect the student's authorial choices when they have one (signpost sentences, "In this project" to mark modelling assumptions, deliberate repetition).
- State uncertainty and fairness caveats up front for every number they will quote; they check whether differences could be chance.
- Don't push to the paper repository while they may be editing; ask them to push first (two Overleaf merge conflicts on 2 Dec). Push only with `git -C /home/user/pomdp-canary-paper push origin master` (the exact command the user allowed in the permissions, 3 Dec), always after a pull.
- Fix pure formatting errors in the paper (dashes, braces, math notation, LaTeX markup) and plain typos (3 Dec: "Please correct such typos yourself") directly, without listing them in reviews; pull first, push right away, and tell them to pull. Wording stays theirs.
- Add missing citations directly too (3 Dec: "fill in missing citations by yourself, no need to flag that"): a `\cite{}` with a key from `refs.bib` where the text names a method, tool, dataset or claim from the literature.
- Name the observation alphabets "the 9-symbol set" and "the 16-symbol set" (3 Dec), never "SARSOP's symbols" or "SARSOP's tuned set": the rules read the same set as SARSOP or the raw numbers, never less (D88; the pre-registered 16-against-9 pairing was dropped, D90).
- One home per number (3 Dec): a value lives in one place (Table `tab:model` for parameters and their sources, Table `tab:reward` for rewards, the equation for γ); the text explains what a symbol does and points to the table.

## Decisions log

Record every decision that shapes the project in `docs/decisions.md`: modelling, evaluation, data, process, and the user's choices. Give the date, who decided, the alternatives, the reason and evidence, and what would reopen it. Add the entry when the decision is made, not later. When a decision changes, mark the old entry superseded and add a new one; never delete. Undecided questions go in as **Open**.

## Questions for course staff

Whenever research or coding hits a decision that course staff or experienced POMDP researchers could settle better than we can, append it to `docs/staff-questions.md`. Typical examples are formulation choices, acceptability of synthetic evaluation, and course-policy ambiguity. Give the decision, the options, our default, why their expertise helps, and the date and source. Don't decide such things silently. The user picks which ones go into the status update or an Ed post.

## Git

- Small commits, one logical change each, each passing the tests.
- Subject: imperative mood, capitalized, no trailing period, 50 characters or fewer. Blank line, then a body wrapped at 72 columns that explains what and why (cite the textbook algorithm or source).
- No `type:` prefixes.
- One branch per iteration (`iter-0`, `iter-1`, ...), reviewed with `/code-review` before merging to `master`.

## Working with the docs

- `docs/dm.pdf` is *Algorithms for Decision Making* (~12 MB). It is gitignored (local only, never commit it), so it won't show in `@` autocomplete or Grep results; open it with Read by its path. Read it by page range, never whole. Relevant parts: ch. 19–21 (beliefs, exact and offline belief-state planning), ch. 22 (online planning), ch. 14 (policy validation); exercise 20.5 is the closest structural template. `textbook_methods.md` in the research notes gives section, algorithm and page numbers.
- Environment is Windows 11 (PowerShell primary, Git Bash available); quote paths that contain spaces, such as the research folders.
