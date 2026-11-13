# Handover, 14 Nov 2026

The state of the project when work moved to another machine, and what to do next. Read this together with `CLAUDE.md` (conventions and course rules), `docs/plans/iteration-3.md` (the approved plan, with a glossary at the end) and `docs/decisions.md` (every decision so far, with its reasons).

## 1. Where the code is

- **Branch `iter-3`** holds all current work, built on `master` (iterations 0–2 merged). `iter-0` … `iter-2` are historical.
- **Nothing ran in the background at handover.** Every result is committed.
- **Not in git** (recreate on the new machine; see section 2):
  - the SARSOP binary in `tools/`;
  - the downloaded datasets in `data/` (about 300 MB);
  - the textbook `docs/dm.pdf` (copy by hand; never commit it);
  - `.venv`.

## 2. Setting up the new machine (Claude Code on the web: Linux x86-64)

1. **Network access** (cloud environment settings) must reach:
   - github.com, which hosts the SARSOP download;
   - pypi.org, for `uv sync`;
   - for the real-data steps only: zenodo.org, huggingface.co, ita.ee.lbl.gov, grafana.wikimedia.org and the Wikimedia train-stats host.

   If the default "limited" network blocks these, allow them or use full access.
2. **Clone and branch.** The cloud session clones the GitHub repo. Run `git checkout iter-3`, since all current work is there.
3. **Python.** Install `uv` if it is missing (`pip install uv` or the official installer), then `uv sync` (Python 3.12).
4. **SARSOP.** `uv run python scripts/fetch_sarsop.py` picks the build for the platform: Linux x86-64 (`SARSOP.v0.96.1.x86_64-linux-gnu-cxx11`, sha256-pinned, needs only the system libstdc++) or Windows x86-64. The Linux build was tested in WSL on 14 Nov and reproduces Tiger (19.3713 / 19.3714). `CANARY_SARSOP_DIR` overrides the directory.
5. **Tests.** `uv run pytest` should show 105 passed. SARSOP tests skip if the binary is missing.
6. **Real data, only when needed:**
   - `uv run python scripts/fetch_data.py` (about 300 MB);
   - `uv run python scripts/wikimedia_canary.py` (about 8 polite requests).
7. **Textbook.** `docs/dm.pdf` is not in git (copyright). Upload it to the session by hand if a textbook lookup is needed.
8. **CPU.** Cloud containers may have few CPUs. `run_scenarios` defaults to half the logical CPUs. Scenario sweeps may run slower than on the 16-thread laptop (a full 13-scenario sweep took about 40–60 minutes there).

## 3. What happened since the iteration 3 plan was approved (13–14 Nov)

Plan steps refer to `docs/plans/iteration-3.md`.

| Plan step | Status | Result |
|---|---|---|
| 0. Close iteration 2, docs | Done, except the glossary page | Code review fixed; `iter-2` merged; decisions log started; staff questions, reports and CLAUDE.md updated. **The glossary still has to be published as an artifact page** (its text is at the end of the plan) |
| 1. Unconverged SARSOP | Done | Policies are evaluated with a warning instead of dropped. A 3-hour run (`results/iter3/sarsop_3h_bounds_*.csv`) shows SARSOP's guaranteed value stops improving after minutes, so non-convergence is a slow *proof*, not a weak policy |
| 2. Fair baseline tuning | Done; last grid widening not yet rerun | Grids declared per family with an edge warning; oracle tuning (rules re-tuned on the test episodes). In the main scenario SARSOP beats the best oracle-tuned rule by +0.0063 ± 0.0014 |
| 3. SPRT baseline (B6) | Done | Tests healthy against a prior-weighted mix of regression and critical (D32). It is the best rule in 5 of 13 scenarios; SARSOP still beats it wherever SARSOP converged (+0.0035 to +0.0078). `results/iter3/sprt_fair_tuning_*` |
| 4. Misspecification | **Not started** | — |
| 5. Real data | Feasibility done; the per-policy false-alarm check is not done | Wikimedia's public Grafana has real MediaWiki canary-vs-main telemetry: about 1.2% canary, about 2,000 five-minute windows per week, about a year of history (`reports/wikimedia-feasibility.md`). Canary-minus-main latency wobble is 0.03–0.06 (quiet week) to 0.10 (noisy week); calm-window 5xx dispersion is 1.3–1.4 |
| 6. Findings | Not written | — |

**Bug found and fixed (14 Nov):** the planning model averaged over the per-window error-rate variation with 40-point Gauss–Hermite quadrature, which was up to 5 percentage points wrong at high variation. It now uses a dense grid, and the model matches the simulator within 0.004. Effect at the main variation (0.5) was small.

**Model changes decided by the user (14 Nov) that no full run has used yet:**
- **D30:** a deployed silent fault now harms users every window, like a regression (`CanaryParams.silent_harm_ratio`, default 1.0).
- **D34:** two co-equal main scenarios, drift τ = 0.05 (measured canary-vs-main) and τ = 0.10 (noisy).

**The one loss so far:** with very bursty errors (rate log-sd 1.0 and 1.5), SARSOP loses to a strict raw-latency Flagger gate (−0.0038 ± 0.0031 and −0.0051 ± 0.0041; `results/iter3/bursty_after_fix_*`). Cause: SARSOP's 9 observation labels mark latency as "elevated" only above ×1.22 and errors only above 0.66–1.3%, so a regression (×1.05, 0.3%) leaves almost no trace. The tuned gate counts many weak signals.

## 4. Waiting for the user: decision D35

Explained in plain words in `docs/decisions.md` (D35). Should SARSOP's label cut-offs be chosen as fairly as the baselines' thresholds were?
- **A (recommended):** add or move cut-offs (e.g. a "slightly elevated" label), chosen on the tuning episodes and judged on the separate test episodes; also report the old labels' results.
- **B:** keep the labels and report the loss as a limitation.
- **C:** an online solver on the raw numbers (the plan's stretch goal; much more work).

## 5. Next steps, in order

1. **Get the user's answer on D35** and implement it. For A: candidate cut-offs per signal, chosen by mutual information or by tuned return on `SEED_TUNE`. Add tests, update `decisions.md`, rerun the bursty scenarios.
2. **Full rerun of the iteration 2 sweep** with all changes (D30 silent harm, quadrature fix, widened grids, SPRT, D35 if adopted), for both main scenarios (τ = 0.05 and 0.10, D34). `scripts/run_iter2.py` has a single `MAIN`; add the second main scenario rather than editing results by hand. Save the outputs under `results/iter3/`, not over `results/iter2_*`.
3. **Plan step 4, misspecification:**
   - add `world: CanaryParams | None` to `simulate.run_episode` / `run` and to `experiment.run_scenario`: the true world gives the raw telemetry and rewards, while the assumed world gives the symbols and beliefs;
   - add a test that `world == params` reproduces the current numbers exactly;
   - write `scripts/run_iter3.py` with the world list from the plan, and **commit it before running** (pre-registration). It must not include delayed onset (D16).
4. **Plan step 5:** count how often each policy's window test fires on real healthy Wikimedia canary windows (and Zenodo/NASA), and compare with the simulated rate. Report incident windows separately.
5. **Publish the glossary page** (Artifact tool; plan step 0).
6. **Write `results/iter3_findings.md`** in measurable units. Every headline shows SARSOP vs documented defaults *and* tuned rules (D29), for both τ values. Then `/code-review` and merge `iter-3`.
7. **Iteration 4 (23–29 Nov):** cost sweeps, the Pareto plot, all paper figures from one script; code freeze 29 Nov. The paper is written by the student, 30 Nov – 4 Dec.

## 6. Deadlines and course rules

- **Status update:** due Fri 13 Nov, 5pm Pacific; penalty-free until Mon 16 Nov, 5pm Pacific. The skeleton is `docs/status-update/status_update.tex`; its notes reflect iteration 2. If the user wants the newer facts in it, update **only the keyword notes and the table**: the text must be the student's own (CLAUDE.md).
- **Project 3:** due Fri 20 Nov; hand-typed by the student; no Claude code for it.
- **Final paper:** due Fri 4 Dec. **Peer reviews:** due Fri 11 Dec.
- **AI audit trail:** every commit carries the Co-Authored-By trailer. Export the transcript of each session (`/export`) before switching machines; local transcripts are not synced.

## 7. Working style that worked

- Use background agents for independent pieces: a smaller model for web or data searches, and a worktree or strictly separate files for code. Always review their code; the SPRT agent's first version silently ignored critical bugs.
- Keep `reports/data-search-log.md` as the deduplication record for any data search.
- Record every decision in `docs/decisions.md` when it is made; add staff-relevant ones to `docs/staff-questions.md`.
- Keep commits small, with subjects of 50 characters or fewer, and never push without the user asking.
