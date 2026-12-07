# Handover, updated 27 Nov 2026 (cloud session; latest status in the last section)

The state of the project and what to do next. Read this together with `CLAUDE.md` (conventions and course rules), `docs/plans/iteration-4.md` (the approved plan), `docs/decisions.md` (every decision, D1–D60, with its reasons), `results/iter5r/` (the headline from 24 Nov: drift refitted from adjacent windows, D58), `results/iter5_findings.md` and `results/iter5/tables.md` (the pre-registered iteration 5 results, now robustness), and `results/iter3/`, `results/iter4/` (the P(bad) 15% results, kept as a robustness check).

## 1. Where the code is

- **Branch `iter-4`** holds all current work and is pushed to GitHub. It is built on `master` (iterations 0–3 merged, D42).
- **Not in git** (recreate; see section 2): the SARSOP binary in `tools/`, the datasets in `data/` (about 500 MB, plus the 3 GB MongoDB archive for T5, D60), the textbook `docs/dm.pdf`, `.venv`, and the solution cache `.cache/solutions`.

## 2. Setting up the new machine (Claude Code on the web: Linux x86-64)

1. **Network access** (cloud environment settings) must reach:
   - github.com, which hosts the SARSOP download;
   - pypi.org, for `uv sync`;
   - for the real-data steps only: zenodo.org, huggingface.co, ita.ee.lbl.gov, grafana.wikimedia.org and the Wikimedia train-stats host.

   If the default "limited" network blocks these, allow them or use full access. Since 14–15 Nov a personal cloud environment named after the repository allows zenodo.org, ita.ee.lbl.gov, grafana.wikimedia.org, gitlab.wikimedia.org, sal.toolforge.org, phabricator.wikimedia.org and wikitech.wikimedia.org, with a setup script that runs `uv sync` and the SARSOP download (untested in a fresh session so far).
2. **Clone and branch.** The cloud session clones the GitHub repo. Run `git checkout iter-4`, since all current work is there.
3. **Python.** Install `uv` if it is missing (`pip install uv` or the official installer), then `uv sync` (Python 3.12).
4. **SARSOP.** `uv run python scripts/fetch_sarsop.py` picks the build for the platform: Linux x86-64 (`SARSOP.v0.96.1.x86_64-linux-gnu-cxx11`, sha256-pinned, needs only the system libstdc++) or Windows x86-64. The Linux build was tested in WSL on 14 Nov and reproduces Tiger (19.3713 / 19.3714). `CANARY_SARSOP_DIR` overrides the directory.
5. **Tests.** `uv run pytest` should show 194 passed (190 without the SARSOP tests, `-m "not sarsop"`). SARSOP tests skip if the binary is missing.
6. **Real data, only when needed:**
   - `uv run python scripts/fetch_data.py` (about 300 MB);
   - `uv run python scripts/wikimedia_canary.py` (about 8 polite requests).
7. **Textbook.** `docs/dm.pdf` is not in git (copyright). Upload it to the session by hand if a textbook lookup is needed.
8. **CPU and restarts.** The cloud container had 4 CPUs and was restarted several times on 14 Nov, killing long runs. Run long jobs with `CANARY_SOLUTION_CACHE=.cache/solutions`: solved scenarios are cached, so rerunning the same command resumes. Cloud containers may have few CPUs. `run_scenarios` defaults to half the logical CPUs. Scenario sweeps may run slower than on the 16-thread laptop (a full 13-scenario sweep took about 40–60 minutes there).

## 3. Iteration 3 (merged into `master`, D42)

Plan steps refer to `docs/plans/iteration-3.md`.

| Plan step | Status | Result |
|---|---|---|
| 0. Close iteration 2, docs | Done | The glossary is `docs/glossary.html`; it stays local, not published (D41) |
| 1. Unconverged SARSOP | Done | Evaluated with a warning (D27); a 3-hour run shows non-convergence is a slow proof, not a weak policy |
| 2. Fair baseline tuning | Done | Widened grids, edge warnings, oracle tuning (D33); Flagger latency 1.02×/1.03× added (D40) |
| 3. SPRT baseline (B6) | Done | Often the best rule; SARSOP beats it everywhere |
| D35. Tuned SARSOP alphabets | Done | 5 candidate alphabets per scenario, picked on the tuning seed. A 16-symbol "slight level" alphabet wins almost everywhere. See below |
| Full rerun (both main scenarios, D34) | Done | `results/iter3/sweep_*`: SARSOP beats the best tuned rule in all 22 scenarios |
| 4. Misspecification | Done | `results/iter3/misspec_*`: SARSOP beats the best assumed-world-tuned rule in 26 of 28 worlds; it loses at τ 0.10 with a wrong healthy baseline and when it plans as if metrics were clean. 2 post-hoc "canary 5.3% slower" worlds (D37): SARSOP still wins |
| 5. Real data | Done | `results/iter3/real_false_alarms*`: per-window false alarms, real vs simulated, including the tuned alphabets |
| 6. Findings | Done | `results/iter3_findings.md`; tables in `results/iter3/tables.md` (`scripts/iter3_tables.py`) |
| Code review | Done | `/code-review` of `iter-3` on 14 Nov: 9 findings fixed (none changed a result); one 51-character commit subject left as pushed |

**Headline numbers** (SARSOP with tuned alphabet minus the best tuned rule; 1 score unit = 2.94 outage-minutes, so ×294 gives outage-minutes per 100 releases):
- **Main, drift 0.05:** +0.0102 ± 0.0013 (best rule: SPRT); oracle-tuned rule: the same.
- **Main, drift 0.10:** +0.0125 ± 0.0013 (Flagger static); oracle-tuned (SPRT): +0.0119 ± 0.0015.
- **Bursty errors (wobble 1.0, 1.5), lost before D35:** now +0.0148 and +0.0188 (drift 0.05), +0.0188 and +0.0249 (drift 0.10).
- **Smallest margins:** no noise (drift 0 or error wobble 0), +0.0009 to +0.0013.
- **Tuned vs fixed alphabet:** +0.0045 and +0.0058 in the main scenarios; up to +0.030.

**Caveats to carry into the findings:**
- Four scenarios chose α = 0.4, the looser of the two shortlisted "slight" lines. A looser line might do better still; checking needs 3 candidates per shape (the user chose 2).
- On real healthy Wikimedia windows the tuned "slight" latency flag fires 50% and 81% of the time at drift 0.05, against 30% simulated. The weak flags that win in simulation are the most exposed to the realism gap. The post-hoc slowdown world measures the cost.
- 7 sweep scenarios keep the known near-tie "non-monotone policy" flag (D21). The bursty scenarios did not converge (evaluated anyway, D27).

## 4. Iteration 4 (branch `iter-4`, plan approved 15 Nov as D48)

- **D43, wider alphabet shortlist:** no gain in the sweep, less robust under misspecification (`results/iter4/d43_findings.md`). The headline keeps iteration 3's protocol (D47): `results/iter3/` holds the headline numbers.
- **Real data:** four Wikimedia weeks; a steady 5–8% canary slowdown in 3 of 4 (D37, staff question 21). `results/iter4/real_false_alarms*`.
- **Real bad releases (D44):** 14 timed Wikimedia train rollbacks; the 5 with canary data show no canary signal. Evidence for silent faults (note after D49).
- **Status update:** keyword notes, table and timeline refreshed (D45); the student writes the prose.

| Plan step | Status | Result |
|---|---|---|
| 1. Harm in outage-minutes | Done | `harm_table`, `Episode.harm`, `harm_minutes_per_100` in every summary (D48) |
| 2. Price sweep | Done | `results/iter4/costs_*`: SARSOP beats the best tuned rule at all 18 prices, +0.52 to +5.22 outage-min / 100 releases (`results/iter4_findings.md` section 1) |
| 3. Pareto points | Done | `results/iter4/pareto_points.csv`: no rule setting is both faster and less harmful than SARSOP; B7 touches its curve at drift 0.05 with 12% wrong rollbacks; harm below the silent-bug line comes only from blind rollbacks (D50) |
| 4. Figures script | Done | `scripts/make_figures.py`: 9 figures in `figures/paper/`, each checked by eye; the belief traces were redrawn after user feedback (healthy vs mild-bug releases, labelled) |
| Code review (early) | Done | `/code-review` of `iter-4` on 15 Nov: 6 fixes (physical harm at 100%, stable real-data seeds, headline alphabets in the real-data check, five label levels, figure safeguards), none changing a headline number; 3 findings needed no change; 4 commit subjects over 50 characters left as pushed |
| 5. Freeze (29 Nov) | Not started | `/code-review`, tag `paper-freeze`, final figures run, merge with the user's OK, `/export` |

## 5. Iteration 5 (plan `docs/plans/iteration-5.md`, approved 17 Nov as D54)

| Step | Status | Where |
|---|---|---|
| Data search (D53, to the freeze) | Ongoing | `reports/data-search-2026-11-17-*.md`, `reports/data-search-log.md` |
| 1. Pre-registration | Done (commit 0ecb7f8) | `docs/plans/iteration-5-preregistration.md` |
| 2. Noise refit | Done (commit 6e212d6, after the pre-registration) | `scripts/fit_noise.py`, `results/iter5/noise_fit.json`: drift 0.037 (mains 0.037 and 0.075), wobble 0.46, P(bad) 0.05 |
| 3. Full rerun | Done (18 Nov) | `results/iter5/`: sweep (24 scenarios), misspec (28 worlds), costs (18 prices), Pareto points with extra weights; all logs in `results/iter5/*_log.txt` |
| 4. Real-data tests T1-T4 | Done (18 Nov) | `results/iter5/real_false_alarms*` (T1), `ibm_incidents_*` (T2), `firefox_replay*` (T3), `gitlab_false_alarms.csv` (T4) |
| 5. Findings, tables, figures | Done (18 Nov) | `results/iter5_findings.md`, `results/iter5/tables.md`, `figures/paper/iter5/` (each figure checked by eye) |
| 6. Paper-improvement work (D57; experiments stop Fri 27 Nov) | Analyses, CUSUM, points table, tuning seeds and figures done (18 Nov) | `results/iter5_findings.md` section 11; `results/iter5/stats.md`; plan in `reports/Improving the canary POMDP paper.md` |
| 7. Freeze (by Sun 29 Nov) | Not started | — |

- **Finding while building T2 (D55):** with health fixed for a whole rollout, a belief policy is slow to notice a failure that starts after calm windows. The IBM replay also reports a post-hoc variant that starts at the incident's start.
- **Headline results (iteration 5):** SARSOP beats the best tuned rule in both mains (+1.43 ± 0.21 and +1.69 ± 0.20 outage-min / 100 releases), 22 of 24 sweep scenarios (2 ties), 24 of 26 pre-registered wrong-model worlds (2 ties, no losses) and all 18 prices; no rule setting is both faster and less harmful.
- **Real-data results (iteration 5):** T1: error channel calibrated, latency channel not (steady 6–8% canary slowdown on the held-out weeks). T2: SARSOP ties the best rule on IBM incidents at an equal false-alarm rate; every policy detects little. T3: crash counts cannot separate Firefox 151.0. T4: GitLab's real canary alerts are false in 27–67% of cases, simulated rollbacks of tuned policies in 0–21%.
- **Open lead needing the user's OK:** MongoDB CI change-point dataset (Zenodo 5138516, one 3.07 GB archive), a second real "share of automated alerts that were noise" beside T4.

## 6. Deadlines and course rules

- **Status update:** due Fri 13 Nov, 5pm Pacific; penalty-free until Mon 16 Nov, 5pm Pacific. The skeleton is `docs/status-update/status_update.tex`; its notes reflect iteration 3 (D45). If the user wants the newer facts in it, update **only the keyword notes and the table**: the text must be the student's own (CLAUDE.md).
- **Project 3:** due Fri 20 Nov; hand-typed by the student; no Claude code for it.
- **Final paper:** due Fri 4 Dec. **Peer reviews:** due Fri 11 Dec.
- **AI audit trail:** every commit carries the Co-Authored-By trailer. Export the transcript of each session (`/export`) before switching machines; local transcripts are not synced.

## 7. Working style that worked

- Use background agents for independent pieces: a smaller model for web or data searches, and a worktree or strictly separate files for code. Always review their code; the SPRT agent's first version silently ignored critical bugs.
- Keep `reports/data-search-log.md` as the deduplication record for any data search.
- Record every decision in `docs/decisions.md` when it is made; add staff-relevant ones to `docs/staff-questions.md`.
- Keep commits small, with subjects of 50 characters or fewer. Push the iteration branch after each finished step (D41); never push `master` without asking.

## 24 Nov: what is running and what is left (D58-D60)

- **Rerun at the refitted drift** (`CANARY_CALIBRATION=iter5r uv run python scripts/run_all.py`, resumable; markers in `.cache/run_all/iter5r/`). Order: sweep, wrong-model worlds, CUSUM, T1-T4, value ceiling, points table, policy structure, tuning seeds, prices, Pareto, statistics, tables, figures, paper tables. Anything not done by Sat 28 Nov noon keeps its iter5 result, labelled (D58). After a container restart, rerun the same command.
- **MongoDB T5** (D60): pre-register the test in `docs/plans/t5-mongodb-preregistration.md` before reading the triage labels, then compute the share of alerts triaged as noise.
- **Paper package** in `paper/` (D59): skeleton, `refs.bib` (unverified fields marked), generated tables and figures. The student writes every sentence.
- **Freeze by Sun 29 Nov:** `/code-review` of everything since `be26a38`; `run_all.py --analysis-only` on a clean tree must leave `git status` clean; tag `paper-freeze`; merge `iter-4` into `master` and push both (allowed by D59); the student runs `/export`.


## 24 Nov evening: status

- **iter5r rerun: done.** All 18 steps finished 18:12 UTC; findings in `results/iter5r_findings.md`; `paper/tables` and `paper/figures` are rebuilt from iter5r. The headline holds (+1.42 and +1.71 outage-min/100). One post-hoc world (canary 5.3% slower for every release) is now a loss at the fitted drift.
- **Container restarts:** the container was reclaimed four times when the session sat idle (10:44, 11:31, 14:40, 17:00 UTC). A harness-tracked watcher (`while pgrep -f scripts/run_all.py ...` with `run_in_background`, at most 2 h) plus check-ins every 12-15 min kept it alive. Recovery: rerun the same `run_all.py` command; the solution cache and step markers survive.
- **T5 MongoDB: done** (pre-registered, 228e918): 55.3% of triaged alerts were noise (`results/t5_mongodb/findings.md`).
- **Data search:** 24 Nov results are collected in `reports/data-search-2026-11-24-summary.md`. Blocked hosts and large downloads await one user approval (`reports/data-search-blocked-hosts.md`). Search agents must be told not to clone repositories or call session tools; Haiku agents ignored the second rule, so use Sonnet.
- **Open user decisions:** T3 post-hoc relabel (4 held Firefox releases); .NET noise share as T6; Flagger baseline at threshold 5; Kubernetes or CPython regression as an illustration; Rust triage share in the real-data table; a 1% P(bad) case; the blocked-host approval.

## 26 Nov 02:35 UTC: pause for quota; how to resume

**Done and pushed (branch `iter-4`):**
- **D68 fair IBM tests:** V1-V3, operating curves and the Wikimedia check (findings section 6).
- **D69 reviewer batch** (findings section 7):
  - the five tables: analysis registry (`docs/analysis-registry.md`), per-1,000 table, compute table, IBM diagnostic, figure audit (every figure now prints at 6 pt or more);
  - E1 onset model: simulation and IBM. On IBM, headline calibration, it is better than SPRT, CUSUM, B7 and Kayenta, worse than Argo at the fitted drift (4/1/5), and 5/0/5 at 2×;
  - E2 Kayenta synthetic benchmark;
  - E3 IBM at 5% and 25% stages: no change.
- **D70-D73 real labelled tests** (findings section 8, paper `realdata.tex` rows), fitted drift, real regressions flagged then noise flagged:
  - **T6, Mozilla:** registered 3.9%/3.9%; corrected latency-only (D71) 41.6%/11.5% against the SPRT's 39.0%/12.3%.
  - **T6b:** 44.7%/12.0% against 39.5%/4.3%.
  - **T7, Nightly crashes:** 13 cases; 61.5%/23.1% against 69.2%/30.8%.
  - **T8, Rust:** 16.2%/6.1% against 11.2%/3.0%.
  - **Overall:** no clear difference with the tuned SPRT or CUSUM anywhere, and SARSOP flags later.
- **Searches:** `reports/data-search-2026-11-25*` and `-26*`; `reports/datasets-checked.md` (the list given to Gemini); `reports/data-search-2026-11-26-gemini-leads.md` (assessment of Gemini's 22 suggestions).
- **Hosts allowed this session:** the 29 blocked ones (D67), 6 benchmark dashboards (perf.rust-lang.org and others), and 5 more for Skia Perf and Bencher.

**In progress when paused (none needs the session to survive; data lands in gitignored `data/`):**
1. **T9 Chromium (D73), data assembly** by a background search agent, using `scripts/chromium_fetch.py`.
   - `data/chromium_t9/index.json` exists, with 260 series files so far.
   - A `--retry-failed` pass was running at the pause.
   - To resume: `python3 -I scripts/chromium_fetch.py --retry-failed` (or rerun without the flag, which is resumable).
   - Then `CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/series_tests.py t9`.
   - Then write the T9 subsection in findings section 8, with the caveat that a filed bug is not proof the regression was real.
   - Then `uv run python scripts/paper_tables.py` (the T9 row slot already exists) and add the D73 outcome to `docs/decisions.md`.
   - Time box: Fri 27 Nov 18:00 UTC; report "not completed" if fewer than 30 usable alerts per class.
2. **Skia Perf (AndroidX, ANGLE, WebRTC, Emscripten) and Bencher: verification** by a background search agent.
   - It writes `reports/data-search-2026-11-26-skiaperf-bencher.md`. If the agent died, rerun the check (the prompt is in the transcript).
   - If triage labels and series are public: ask the user, then write a T10 plan BEFORE pulling. Same pipeline as T6b: `perfherder_t6b.all_policies` + `perfherder_test.summarise`, or `series_tests.py` style.

**Open user choices:**
- ChronoGraph (Bitdefender production 5xx and latency, 17 incidents) needs a 1.79 GB download, over the 100 MB limit: the user must approve or decline.
- Whether to keep searching after Skia and Bencher (continuous search until Sat 28 Nov noon, D67).

**Freeze (Sun 29 Nov, D59):**
- `/code-review` of everything since be26a38;
- `CANARY_CALIBRATION=iter5r uv run python scripts/run_all.py --analysis-only` must leave `git status` clean;
- tag `paper-freeze`, merge `iter-4` into `master`, push both;
- remind the user about `/export` and `cleanupPeriodDays`.
- The new scripts are NOT yet in `run_all.py`: decide whether to add them, or list them as manual steps in the paper's reproducibility note:
  - `fair_tests.py`, `onset_model.py`, `kayenta_benchmark.py`, `stage_robustness.py`;
  - `perfherder_*.py`, `latency_only.py`, `nightly_crash_*.py`, `rust_perf_fetch.py`, `chromium_fetch.py`, `series_tests.py`;
  - `reviewer_tables.py`, `figure_audit.py`.

**Long runs:** a background job is stopped after 2 hours, but every replay script resumes from its runs CSV. `.cache/solutions`, `.cache/onset`, `.cache/latency_only` and `.cache/error_only` hold the solved policies.

## 26 Nov afternoon: D74-D75 done; what is left before the freeze

**New calendar (D75, amends D59):** experiments stop **Sun 29 Nov noon (UTC)**, and the freeze is on **Mon 30 Nov morning**. The student starts the prose after that.

**Done and pushed:**
- **D74:** onset SARSOP on T6-T8, pooled analysis and Mozilla curves (findings section 9).
- **D75 plan and gap audit:** `docs/plans/final-batch-2026-11-26.md`. The analyses are in `docs/plans/d75-analyses.md`, and the held-out test in `docs/plans/d75-heldout-mozilla.md`.
- **D75 results** (findings section 10):
  - T6h, the held-out Mozilla 2023-24 test (pre-registered);
  - the AUC audit;
  - the GLR rule;
  - leave-one-test-out pooling;
  - the prior curve and cross-fitting;
  - the worked example.
- **Paper package:**
  - `refs.bib` verified against Crossref;
  - skeleton notes refreshed, with word budgets for about 3,200 words;
  - per-1,000 table wired in;
  - real-data table split into main and appendix;
  - full-width real-data forest, worked-example and curves figures;
  - `paper/REPRODUCE.md`, `paper/NUMBERS.md` and `paper/AI-DISCLOSURE-FACTS.md`;
  - `run_all.py --posthoc` covers D61-D75.
- **T9 Chromium:** dropped. Only 8 of 150 alerts passed the per-class minimum (D73).
- **Data search:** stopped. Four rounds found nothing usable beyond T6h's Zenodo archive.

- **D75 #3, offset+onset:** done. The gate passed, and on IBM at the fitted drift it keeps the onset model's detection (12.6%) with half its false alarms (0.70 against 1.60 per 100 calm windows). The D75 outcome is in `docs/decisions.md`.

**Still to do:**
1. **Freeze (Mon 30 Nov morning):**
   - `/code-review` of everything since be26a38, and fix what it finds;
   - unit tests for the pooling arithmetic in `pooled_real.py`;
   - `CANARY_CALIBRATION=iter5r uv run python scripts/run_all.py --fresh --analysis-only --posthoc`, after which `git status` must be clean;
   - tag `paper-freeze`, merge `iter-4` into `master`, and push both with the tag (D59);
   - remind the student about `/export` and `cleanupPeriodDays`.

**For the student:**
- the prose;
- an Overleaf compile and page count by Mon 30 Nov;
- check Ed for rubric changes and staff question 6 (do references count toward the 6 pages?).

**Run hygiene:** start parallel jobs with `OMP_NUM_THREADS=1` (NumPy threads oversubscribed the 4 CPUs). Write the logs of running jobs to the scratchpad: the Stop hook requires a clean tree.

## 27 Nov 01:40 UTC: D76 done; only the freeze is left

The user asked (26 Nov, `/goal`) for every "highest value" and "solid, smaller gain" item; that is D76 (plan `docs/plans/d76-analyses.md`, results in `results/iter5r_findings.md` section 11, ranked in `paper/CLAIMS.md`).

- **#1 raw numbers instead of symbols:**
  - Simulation: fewer mild bugs shipped (1.9% to 0.8%).
  - Real labelled tests: better ranking (held-out AUC +0.050), and 4.2 points fewer noise flags on pooled T6-T8 (not on T6h).
  - Over-confident on calm real data and on IBM: more false alarms.
  - The 12-level alphabet halves the onset policy's IBM false alarms.
- **#2 offset+onset on Mozilla:** adds wrong flags (+6.2 points); the prediction failed.
- **#3 dial:**
  - A threshold on static P(bad) beats the GLR at 10% wrong flags on Mozilla.
  - The price sweep is flat.
  - The dial does not work on T6h or IBM.
- **#4 injected slowdowns:** at 10% false alarms, the offset+onset belief detects 57% of 5% slowdowns against 11% for CUSUM and GLR.
- **#5:** `paper/CLAIMS.md`: one primary claim, four secondary, exploratory E1-E10.
- **#6:**
  - `results/iter5r/solution_manifest.csv` (712 cached policies; 601 repeat exactly);
  - `solution_manifest.py --check` at the end of `run_all.py --posthoc`;
  - a determinism test.
- **Run lessons:**
  - Start jobs longer than 2 hours detached (`nohup ... &`): background tool commands are stopped at 2 hours.
  - pomdpsol's `--timeout` counts CPU time, while our wrapper kills it at twice that in wall time. Do not overload the CPUs while long solves run.

**Still to do:** the freeze on Mon 30 Nov morning, as in the 26 Nov section:
- code review;
- `run_all.py --fresh --analysis-only --posthoc` with a clean `git status` (the D76 steps add several hours; the IBM and injection steps reuse their `.cache` checkpoints unless those are cleared);
- tag, merge and push;
- the `/export` reminder.
- **Freeze-day risk found on 27 Nov:** scripts that write run files as parallel jobs finish (`fair_tests.py curves`, `d75_curves.py replay`, `onset_model.py ibm`) may write rows in a different order on a fresh run, which would make `git status` dirty with no real change. Compare such files ignoring row order (`sort a.csv | cmp - <(sort b.csv)`), or sort them before writing, as D76 now does.

## 30 Nov evening: D77 done; the freeze is next

The user asked (30 Nov, two `/goal`s) for the skimming-reviewer report's relabelling and its three additions, then for an up-to-date paper template tested by trial drafts and role-played reviewers.

- **D77 analyses** (`results/iter5r_findings.md` §12):
  - bounds figure (appendix);
  - held-out matched budgets: no method separates from the tuned rules once settings are chosen on other data;
  - per-stage belief rules: a tuned two-threshold rule with hold reaches 88% (rules' symbols) and 94% (SARSOP's symbols) of the attainable gain against SARSOP's 91% and 95%. CLAIMS S1 is reworded.
- **Paper plan:** `paper/SECTION-PLAN.md` version 5, after three trial-draft and review rounds. The trial drafts stayed in the session scratchpad and were never committed or shown to the user (course rule D7).
- **Figures:** a Times-like serif at 7 pt or more; one unit (outage-equivalent minutes per 1,000 releases) in the body; Figure 1 is the ladder; new `policy_bands`, `heldout_shift` figures and `realdata_verdicts` table.
- **TeX Live** is installed in this container (apt, `texlive-publishers` for IEEEtran); `paper/main.tex` builds cleanly. A container restart keeps it, but a fresh session will not have it.
- **Run lesson:** a container restart killed a 2-hour job. `stage_thresholds.py` now checkpoints each finished job and can resume from its log.

**Still to do:** the freeze (code review, `run_all.py --fresh --analysis-only --posthoc` with a clean `git status`, tag, merge, push, `/export` reminder). The D77 steps add about 2.5 hours (`d77_stage_thresholds`). `reviewer_tables.py` writes timing numbers into `compute.tex`, so expect that file to differ after a rerun.

## 2-3 Dec: freeze partly done; the student writes; D78-D84

- **Merged:** `iter-4` into `master` on 2 Dec before the regeneration check finished (D78); the `paper-freeze` tag waits for a clean check.
- **Paper repository (D80):** the student writes in a separate Overleaf-synced repository, `BlueDespero/pomdp-canary-paper` (cloned at `/home/user/pomdp-canary-paper` in this session). Prose lives only there. Claude fixes pure formatting directly, pushes generated tables/figures and section packs (`notes/packs/`), and never pushes while the student may be editing. The first Overleaf project, synced to this repository, pushed a partial copy that deleted 276 files; only its `main.tex` was merged.
- **How the student wants help:** `CLAUDE.md` "Paper section packs and reviews": paragraph-by-paragraph packs, three-line review comments, plain words with numbers.
- **Headline changed (D79, then D81/D84):** the simulation headline is now **speed at equal safety**: at every mild-bug budget SARSOP ships healthy releases 5-9 minutes (about 20%) faster than the fastest tuned rule, whatever the rule reads (9 symbols, 16 symbols, raw numbers); the pre-registered overall score stays the formal test. "1.9% vs 5.2% mild bugs" depends on the rule's input; "no wrong rollbacks" is not significant. Figure `tradeoff`, table `tradeoff.tex`, `results/iter5r/frontier_summary.md`, findings §15.
- **Real data (D82, D83; findings §13-14):** equivalence within 10 points cannot be shown on the held-out alerts (SARSOP static is at most ~6 points worse than the SPRT at equal noise); per-series calibration of the drift makes every method more sensitive and noisier and does not change the verdict (the problem is the shape of real noise).
- **New code:** `RawSprt`/`RawCusum` (`src/canary/rawfilter.py`), `scripts/rules_tuned_symbols.py`, `frontier.py` (checkpoints in `.cache/frontier`), `frontier_tables.py`, `calibrated_real.py`; all in `run_all.py`'s post hoc list.
- **Run lesson (2 Dec):** the container restarts after roughly 15-60 minutes of an idle session, killing running jobs. Long jobs must checkpoint (frontier and stage_thresholds do) and the session must stay active, or be resumed on wake-up.
- **Regeneration check:** steps through `d62_low_prior` reproduced (order and timings only); `d61_offset` was skipped because it re-solves without a cache for over an hour and kept being killed; the rest is running from `d68_ibm` (2 Dec, 19:00 UTC).

**Still to do:** finish the regeneration check (then tag `paper-freeze` and merge again); review the student's sections as they come; `/export` before the session ends.

## 3 Dec, early morning: freeze check result (D85)

Reproduced: sweep, misspec, cusum, T1-T4, costs, pareto (both), d64, d62, d68 wiki/summary/curves/curves summary, e1 ibm/sim/summary, e2, T6, D71, T6b, T7, T8, T5, d66, d69, d74 solve/replay/curves/pooled, d75 loo/t6h convert and replay/evidence audit/curves solve-replay-analyse/worked example/offset-onset summary, d76 solve/pooled/auc/dial/sim/inject/manifest check, d77 held-out budget and stage thresholds, stats, tables, figures, paper tables; plus tonight's D81-D83 steps, run fresh. Not rerun: d61_offset, d68_ibm, e3_stage_run/summary, d76_traces, d76_ibm_replay/summary (see D85). `paper-freeze` tag: awaiting the student's OK.

## 3 Dec, 03:30 UTC: D86 and D87 done

- **D86 (findings §16):** a heavy-tailed (t3) latency model helps the rules more than SARSOP on real alerts; held-out verdict still "no clear difference".
- **D87 (findings §17, CLAIMS E14):** the speed headline in three wrong-model worlds. Held at every budget with 60% silent bad releases (+5.1 to +8.2 min); with 10× latency drift every raw-number rule wrongly rolls back about half of healthy releases (no matched budget, SARSOP far ahead); with twice-as-noisy errors SARSOP cannot get below about 8% mild bugs, so the pre-registered budgets fail (descriptive: at its most cautious weight it is 7.9 min faster at equal mild bugs).
- **Merged** `iter-4` into `master` (D86, D87) at 03:36 UTC with the student's OK. Waiting on the student: the `paper-freeze` tag (student said wait).
- **Number checker:** `scripts/check_paper_numbers.py` flags numbers in `main.tex` that no fact sheet or result file contains; on 3 Dec 03:55 it flagged one (a skeleton note's "36"). Run it on each section the student pushes.
