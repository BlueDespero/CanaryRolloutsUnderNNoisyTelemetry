# Handover, updated 15 Nov 2026 (cloud session)

The state of the project and what to do next. Read this together with `CLAUDE.md` (conventions and course rules), `docs/plans/iteration-3.md` (the approved plan, with a glossary at the end), `docs/decisions.md` (every decision, D1–D41, with its reasons) and `results/iter3/tables.md` (the iteration 3 numbers in measurable units).

## 1. Where the code is

- **Branch `iter-3`** holds all current work and is pushed to GitHub. It is built on `master` (iterations 0–2 merged).
- **Not in git** (recreate; see section 2): the SARSOP binary in `tools/`, the datasets in `data/` (about 300 MB), the textbook `docs/dm.pdf`, `.venv`, and the solution cache `.cache/solutions`.

## 2. Setting up the new machine (Claude Code on the web: Linux x86-64)

1. **Network access** (cloud environment settings) must reach:
   - github.com, which hosts the SARSOP download;
   - pypi.org, for `uv sync`;
   - for the real-data steps only: zenodo.org, huggingface.co, ita.ee.lbl.gov, grafana.wikimedia.org and the Wikimedia train-stats host.

   If the default "limited" network blocks these, allow them or use full access. Since 14 Nov a personal cloud environment named after the repository allows zenodo.org, ita.ee.lbl.gov, grafana.wikimedia.org and gitlab.wikimedia.org, with a setup script that runs `uv sync` and the SARSOP download (untested in a fresh session so far).
2. **Clone and branch.** The cloud session clones the GitHub repo. Run `git checkout iter-3`, since all current work is there.
3. **Python.** Install `uv` if it is missing (`pip install uv` or the official installer), then `uv sync` (Python 3.12).
4. **SARSOP.** `uv run python scripts/fetch_sarsop.py` picks the build for the platform: Linux x86-64 (`SARSOP.v0.96.1.x86_64-linux-gnu-cxx11`, sha256-pinned, needs only the system libstdc++) or Windows x86-64. The Linux build was tested in WSL on 14 Nov and reproduces Tiger (19.3713 / 19.3714). `CANARY_SARSOP_DIR` overrides the directory.
5. **Tests.** `uv run pytest` should show 150 passed. SARSOP tests skip if the binary is missing.
6. **Real data, only when needed:**
   - `uv run python scripts/fetch_data.py` (about 300 MB);
   - `uv run python scripts/wikimedia_canary.py` (about 8 polite requests).
7. **Textbook.** `docs/dm.pdf` is not in git (copyright). Upload it to the session by hand if a textbook lookup is needed.
8. **CPU and restarts.** The cloud container had 4 CPUs and was restarted several times on 14 Nov, killing long runs. Run long jobs with `CANARY_SOLUTION_CACHE=.cache/solutions`: solved scenarios are cached, so rerunning the same command resumes. Cloud containers may have few CPUs. `run_scenarios` defaults to half the logical CPUs. Scenario sweeps may run slower than on the 16-thread laptop (a full 13-scenario sweep took about 40–60 minutes there).

## 3. Iteration 3 status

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

## 4. Since 14 Nov evening (branch `iter-4`)

- `iter-3` merged into `master` and pushed (D42). Work continues on `iter-4`.
- **D43, wider alphabet shortlist:** no gain in the sweep; less robust under misspecification (`results/iter4/d43_findings.md`, tables in `results/iter4/tables.md`). Iteration 3's numbers in `results/iter3/` remain valid.
- **Real data:** four Wikimedia weeks now (Mar, Sep, late Oct, early Nov 2026). A steady 5–8% canary slowdown appears in 3 of 4 weeks (D37, staff question 21). Results: `results/iter4/real_false_alarms*`.
- **Data searches (D44):** `reports/data-search-2026-11-14-*.md`, merged into the search log. The bad-release search is blocked: sal.toolforge.org, phabricator.wikimedia.org and wikitech.wikimedia.org are not on the environment's allowlist.
- **Status update:** keyword notes, table and timeline refreshed (D45); the student writes the prose. Not compiled here (no LaTeX).
- **Iteration 4 plan:** `docs/plans/iteration-4.md`, drafted, waiting for approval (D46).

## 5. Waiting for the user, then next steps

1. **D47:** which alphabet protocol the headline uses. Recommended (a): iteration 3's, with D43 reported as a check.
2. **Approve the iteration 4 plan** and answer its 3 questions (cost ranges, Pareto axes, allowing the three Wikimedia hosts).
3. Then: harm in outage-minutes per release, cost sweeps, the Pareto plot, `scripts/make_figures.py`, freeze on 29 Nov.
4. Long runs: use `CANARY_SOLUTION_CACHE=.cache/solutions` and detached processes. Containers restart and background watchers stop after 2 hours.

## 6. Deadlines and course rules

- **Status update:** due Fri 13 Nov, 5pm Pacific; penalty-free until Mon 16 Nov, 5pm Pacific. The skeleton is `docs/status-update/status_update.tex`; its notes reflect iteration 2. If the user wants the newer facts in it, update **only the keyword notes and the table**: the text must be the student's own (CLAUDE.md).
- **Project 3:** due Fri 20 Nov; hand-typed by the student; no Claude code for it.
- **Final paper:** due Fri 4 Dec. **Peer reviews:** due Fri 11 Dec.
- **AI audit trail:** every commit carries the Co-Authored-By trailer. Export the transcript of each session (`/export`) before switching machines; local transcripts are not synced.

## 7. Working style that worked

- Use background agents for independent pieces: a smaller model for web or data searches, and a worktree or strictly separate files for code. Always review their code; the SPRT agent's first version silently ignored critical bugs.
- Keep `reports/data-search-log.md` as the deduplication record for any data search.
- Record every decision in `docs/decisions.md` when it is made; add staff-relevant ones to `docs/staff-questions.md`.
- Keep commits small, with subjects of 50 characters or fewer. Push `iter-3` after each finished step (D41); never push `master` without asking.
