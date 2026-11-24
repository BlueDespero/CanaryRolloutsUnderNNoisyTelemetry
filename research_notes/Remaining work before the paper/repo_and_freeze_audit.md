# Repository and freeze audit: what is still unfinished (as of Tue 24 Nov 2026)

Scope: code, results, decisions and the freeze process on branch `iter-4` (clean, HEAD `75a550a`, identical to `origin/iter-4`). Sources are repository files (links are relative to this notes file) and commands run in this container on 24 Nov. Effort estimates are my own judgement and are marked as inferences.

Key dates (D57): no new experiments after **Fri 27 Nov**; final `/code-review`, `paper-freeze` tag and figure rerun by **Sun 29 Nov**; merge into `master` only with the user's OK (D52); paper due **Fri 4 Dec, 5pm Pacific**.

## Q1. Which freeze steps remain, and in what order?

### Takeaway
None of the freeze steps has started: there is no tag, `master` is 91 commits behind `iter-4`, and about 1,680 changed lines in 14 code files since the last review (18 Nov, 00:38 UTC) are unreviewed. No single command regenerates every table and figure, although the plan's exit criterion requires one. The inputs needed to regenerate (solution cache, data, SARSOP binary) are all present in this container, and all 185 tests pass.

### Cited Findings
- **No work since 18 Nov.** The last commit is `75a550a` (18 Nov 13:45 UTC). 36 commits landed on 18 Nov UTC; none on 19–24 Nov — `git log --since="2026-11-18 00:00 +0000"`. Note: plain `git log --since=2026-11-18` lists only 17 of them, because git reads a bare date as "that date at the current time of day".
- **Freeze steps as planned:** "Final `/code-review`, tag `paper-freeze`, regenerate every table and figure on the tag, merge into `master` with the user's OK, `/export` the transcript". Exit criterion: "Every paper table and figure regenerates from the `paper-freeze` tag in one command" — [docs/plans/iteration-5.md](../../docs/plans/iteration-5.md) lines 70–71, 86.
- **Status of each freeze step in the handover:** "7. Freeze (by Sun 29 Nov) | Not started" and iteration 4's "5. Freeze (29 Nov) | Not started" — [docs/handover.md](../../docs/handover.md) sections 4–5.
- **No tag exists:** `git tag` returns nothing (24 Nov).
- **Merge state:** `master` is at `8b79ebf`, "Merge iteration 4 so far" (16 Nov). `iter-4` has 91 commits that are not in `master`, and `master` has 1 (that merge commit). `origin/master` equals local `master` — `git log master..iter-4`.
- **D52 and the merge:** a second merge happens "at the freeze, after the final review, the `paper-freeze` tag and the figure rerun". Until 29 Nov the work is "freeze preparation only" — [docs/decisions.md](../../docs/decisions.md) D52. D57 keeps "Merging into `master` still needs the user's OK (D52)".
- **Last code review:** D56 records the iteration 5 review on 18 Nov. Its fixes are commits `be26a38`/`8c6bcf7` (00:38 UTC) — [docs/decisions.md](../../docs/decisions.md) D56. These later commits are unreviewed:
  - `10513ec`: IBM per-incident checkpoints;
  - `df6ecd8`: the IBM rerun;
  - every D57 commit, `a16e377`–`9159847`.
- **What changed after that review** (`git diff --stat be26a38 75a550a -- src scripts tests`): 14 files, +1,681/−49 lines.
  - New scripts: `scripts/cusum.py` (112), `distill_policy.py` (175), `paper_stats.py` (271), `policy_structure.py` (83), `tuning_seeds.py` (86), `value_ceiling.py` (165).
  - Changed scripts: `make_figures.py` (+428), `ibm_incidents.py`, `real_false_alarms.py`.
  - Library: `src/canary/policies.py` (+124: `CusumPolicy`, `points_table`, `DistilledTable`), `real_windows.py` (block bootstrap), `replay.py`.
  - Tests: `test_policies.py`, `test_real_false_alarms.py`.
- **No one-command regeneration exists.** `scripts/` has no driver, and there is no Makefile, justfile, noxfile or tasks.py (`ls`, 24 Nov). The README lists no commands. Regenerating takes about 15 separate commands with hidden ordering dependencies:
  - `ibm_incidents.py` adds CUSUM only "when `results/iter5/cusum_tuned.json` exists (written by `cusum.py`)" — [scripts/ibm_incidents.py](../../scripts/ibm_incidents.py) line 16;
  - `value_ceiling.py` reads `sweep_table.csv` and `cusum_table.csv` — [scripts/value_ceiling.py](../../scripts/value_ceiling.py) lines 19–28;
  - `paper_stats.py` reads `cusum_table.csv`, `value_ceiling.csv`, `distilled_eval.csv`, `ibm_incidents_runs.csv` and `real_false_alarms.csv` — [scripts/paper_stats.py](../../scripts/paper_stats.py) lines 45–174;
  - `make_figures.py` registers the D57 figures only when `CANARY_CALIBRATION=iter5` — [scripts/make_figures.py](../../scripts/make_figures.py) lines 958–963.
- **Regeneration commands, in dependency order** (from the scripts' usage lines and CLAUDE.md):
  1. `fit_noise.py`
  2. `CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions`, then:
     - `run_iter2.py --name iter5/sweep`
     - `run_iter3.py`
     - `run_iter4.py costs`, `run_iter4.py pareto`
  3. `cusum.py`
  4. `ibm_incidents.py`, `real_false_alarms.py`, `firefox_replay.py`, `gitlab_false_alarms.py --results results/iter5`
  5. `value_ceiling.py`, `distill_policy.py`, `policy_structure.py`, `tuning_seeds.py`
  6. `paper_stats.py`
  7. `iter3_tables.py --dir results/iter5`
  8. `make_figures.py`

  Sources: [CLAUDE.md](../../CLAUDE.md) Commands; script docstrings.
- **Re-solves are not reproducible bit for bit:** "SARSOP's wall-clock limit makes re-solves vary slightly" — [scripts/tuning_seeds.py](../../scripts/tuning_seeds.py) docstring. `tuning_seeds.py` runs without `CANARY_SOLUTION_CACHE` in its usage line, so it re-solves. The full rerun is "about 12 hours of computing" — [reports/Canary POMDP paper template.md](../../reports/Canary%20POMDP%20paper%20template.md), reproducibility statement.
- **PDFs are written without a creation date,** "so an unchanged figure gives an unchanged file", which makes a byte-identical check possible — [scripts/make_figures.py](../../scripts/make_figures.py) `save()`.
- **The inputs needed to regenerate are present in this container (24 Nov):**
  - `.cache/solutions`: 220 pickles, 587 MB with `.cache/ibm_incidents_v2/iter5` (50 checkpoint files). The cache keys of both iteration 5 main solutions resolve to existing files (`0c4170ef….pkl` for drift 0.0373, `3bfb7b1f….pkl` for 0.0746; checked with `experiment._cache_path`).
  - `data/`: 503 MB, including `wikimedia/week_a…week_d.csv`, `ibm/`, `gitlab/`, `mozilla/`, `ipfs`, `nasa` and `zenodo_ob`.
  - `tools/sarsop/pomdpsol` (Linux).
- **Tests:** `uv run pytest -q -m "not sarsop"` gave "181 passed, 4 deselected in 59.75s", and `uv run pytest -q -m sarsop` gave "4 passed", so 185 in total pass (24 Nov). The handover still says "should show 159 passed" — [docs/handover.md](../../docs/handover.md) section 2 step 5.
- **Stale worktrees and branches:**
  - two agent worktrees from 13 Nov remain under `.claude/worktrees/` (`worktree-agent-a9981be8…`, `worktree-agent-aaee7075…`); the second has 4 commits not in `iter-4` (13 Nov real-false-alarm work, likely superseded);
  - branch `ccr-577815e3-e8pvgt` has 0 commits not in `iter-4`.

  Source: `git worktree list`, `git log iter-4..<branch>`.
- **Commit hygiene since 18 Nov:** all 17 later commits carry the Co-Authored-By trailer. Two subjects exceed 50 characters: "Add research notes on applied POMDP paper conventions" (53) and "Add research notes on the paper's format and rubric" (51). Both are already pushed.
- **/export:** the handover asks to "Export the transcript of each session (`/export`) before switching machines; local transcripts are not synced" — [docs/handover.md](../../docs/handover.md) section 6. No exported transcript is in the repository (a `find` for `*transcript*`/`*export*` found none).

### Inferences
- **Recommended order (inference).** "Regenerate on the tag" should mean re-running the post-solve steps against the committed solution cache, not the 12-hour re-solve. Re-solves are not bit-reproducible, and the D57 analyses are built on the cached solutions.
  1. **By Fri 27 Nov: settle anything that could change a number.** The user answers D56 (refit or keep), MongoDB (download or drop) and any other new-experiment question (see Q3). Any approved experiment runs now.
  2. **Fri–Sat: pre-review hygiene that changes no number.**
     - Add tests for the untested script logic (Q4).
     - Add the missing commands to CLAUDE.md.
     - Write the one-command regeneration driver.
     - Apply the 11 figure fixes (Q2).
     - Fix the stale docs: handover, the decisions index, the iteration 5 plan date.
  3. **Sat: final `/code-review`** of `be26a38..HEAD` (about 1,700 lines). Apply the fixes. If a fix changes an output, rerun only the affected post-solve script(s) and record the change in `docs/decisions.md`.
  4. **Sat–Sun: rerun and tag.**
     - Run the regeneration driver on a clean tree and confirm `git status` stays clean (byte-identical outputs), or commit the regenerated outputs.
     - Tag `paper-freeze`.
     - Check out the tag in a fresh worktree, rerun the driver and confirm nothing changes.
  5. **Sun 29 Nov: merge and wrap up.**
     - Ask the user's OK, then merge `iter-4` into `master` (91 commits) and push. Pushing `master` and the tag needs asking (handover section 7: "never push `master` without asking").
     - `/export` the session transcripts.
     - Update `docs/handover.md`.
     - Remove the stale worktrees and the `ccr-…` branch, if the user agrees.
- **Effort (inference):**
  - code review plus fixes: 2–4 h;
  - regeneration driver: about 1 h to write, plus run time (unknown; see Gaps);
  - tag, verification on the tag and merge: about 1 h;
  - export and handover: about 30 min.

### Gaps
- **Run time of the post-solve chain is unknown.** Most logs have no timing; only `real_false_alarms_log.txt` says "Runtime 100 s". `tuning_seeds.py` re-solves SARSOP for 2 mains × 4 seeds × 5 alphabets and is likely the longest step; it may need to stay opt-in in the driver.
- **Not verified:** whether the post-solve chain actually reproduces the committed CSVs and figures byte for byte. Running it would overwrite repository files, which this audit was not allowed to do. D56 reports that `noise_fit.json`, T1 and every figure regenerated byte-identically on 18 Nov — [docs/decisions.md](../../docs/decisions.md) D56.
- **Not verifiable from the repository:** whether earlier sessions' transcripts were exported, because they live outside git.

## Q2. Which figure fixes and document inconsistencies are still open?

### Takeaway
The four figure bugs found on 18 Nov are fixed in commit `9159847`. All eleven later figure defects in the template are still open, because `make_figures.py` has not changed since that commit. Of the content inventory's 12 inconsistencies, four are fixed (CLAUDE.md state count, CLAUDE.md freeze date, the forest-plot colours, the "never holds at 10%" wording in the findings). The rest are open: the D19 index status and other stale "Active" entries, the stale handover and iteration 5 plan, CUSUM missing from `tables.md`, and wording conflicts the paper must word consistently.

### Cited Findings
- **Fixed in `9159847` (18 Nov):**
  - `margins_forest` colours sweep points by their own main, with grey drift-sweep points;
  - `value_ceiling` uses B1 at both drifts;
  - `policy_map_row` states its drift;
  - `model_diagram`'s arrow points at the stage;
  - the findings' "never holds at 10%" now says "on reached beliefs only", and the IBM sensitive-rule range includes Argo.

  Source: `git show --stat 9159847`.
- **Fixed in `7de49c2`:** CLAUDE.md now says 28 states and "10-17 observation symbols", and its status line says "freeze by Sun 29 Nov" — [CLAUDE.md](../../CLAUDE.md).
- **No later change to the figures code:** `75a550a` touches only the template, so every defect in the template table below is still open in `scripts/make_figures.py` — `git log -- scripts/make_figures.py`.
- **The 11 open figure defects** ("None changes a number"), from [reports/Canary POMDP paper template.md](../../reports/Canary%20POMDP%20paper%20template.md), "Four figures are fixed; eleven smaller defects remain". Each still matches the code:
  - **model_diagram:** "100%: shipped" touches its box edge (code line 771). The "action" label floats at a fixed position, `ax.text(0.585, 0.48, "action", …)` (line 790). The figure is wide (about 2.8:1).
  - **scorecard:**
    - no intervals on the minutes panel;
    - the intervals hide behind the markers;
    - the 0.0746 "best default" is B1, not CodeDeploy;
    - the "flagger" label is lower-case.
  - **value_ceiling:** the bar-end labels overlap the error bars and the dashed 100% line. B1 reads 23% at 0.0746, where older notes say 25%.
  - **margins_forest:**
    - the legend covers the "one knob changed" points;
    - the square post-hoc markers (`marker="s" if r.post_hoc`) have no legend entry;
    - the "67 of 72" heading silently counts 2 post-hoc worlds and 2 CUSUM margins.
  - **pareto_simple:** the silent-bug label overlaps the frontier, and the figure shows drift 0.0373 only.
  - **policy_map_row:** shipping from 50% is invisible, and the 10% map shows a large hold region.
  - **belief_traces_vs_sprt:** the titles print medians of 20 releases (`np.median(s_end)`, lines 936–937), not the tables' means, and no drift is stated.
  - **real_false_alarms:** months instead of weeks C/D, and no error-vs-latency split. The template says to replace it with Table 3.
  - **pareto:** the legend entry "SARSOP plus a blind coin-flip rollback at the start" (line 331) is not visibly drawn.
  - **information_by_stage:** plots mutual information in bits, while the text quotes KL retention.
  - **All figures:** the in-figure titles and annotations were written by Claude.
- **Retiring figures:** the template proposes to "Retire `sweep_margins`, `misspec_regret` and `cost_margins`; the forest plot supersedes them". All three are still built by `FIGURES` in `make_figures.py` and committed in `figures/paper/iter5/` — [reports/Canary POMDP paper template.md](../../reports/Canary%20POMDP%20paper%20template.md), appendix list; [scripts/make_figures.py](../../scripts/make_figures.py) line 958.
- **Content-inventory inconsistencies** — [research_notes/Canary POMDP paper template/content_inventory.md](../Canary%20POMDP%20paper%20template/content_inventory.md), "Cross-file inconsistencies":
  - **#1 state count:** fixed in CLAUDE.md. Still stale elsewhere: staff question 10 says "Plain 21-state POMDP" — [docs/staff-questions.md](../../docs/staff-questions.md) row 10.
  - **#2 slowdown percentages** (log difference vs ratio, 6.0/7.7% vs 6.1/8.0%; D37's 5.3% is a ratio): open, a wording duty for the paper.
  - **#3 week order:** the pre-registration says "weeks C+D … Mar and Sep 2026" (reversed against C = Sep, D = Mar), and the figure uses month names — [docs/plans/iteration-5-preregistration.md](../../docs/plans/iteration-5-preregistration.md) line 24. The pre-registered file should stay unchanged, so the paper must state the mapping.
  - **#4 T2 range:** fixed in the findings (`9159847`).
  - **#5 scratch value-ceiling numbers** in the Improving report: a wording duty, citing only the committed CSVs.
  - **#6 "best tool default":** changed in `value_ceiling` to B1 at both drifts. The findings §1 still use per-drift defaults (25% = CodeDeploy at 0.0746), and the template flags 23% vs 25%.
  - **#7 "never holds at 10%":** fixed in the findings.
  - **#8 belief-trace medians vs means:** open (figure defect above).
  - **#9 QMDP's "+124.96":** a wording duty ("never ships").
  - **#10 freeze date:** fixed in CLAUDE.md. Still "Mon 30 Nov" in [docs/plans/iteration-5.md](../../docs/plans/iteration-5.md) lines 3 and 70.
  - **#11 D19:** still "Active" in the index — [docs/decisions.md](../../docs/decisions.md) line 33.
  - **#12 forest colours:** fixed.
- **Other stale "Active" index entries** (no entry in the log has ever been marked "Superseded", although the header requires it — [docs/decisions.md](../../docs/decisions.md) line 3):
  - **D19** (τ = 0.10) and **D34** (mains 0.05 and 0.10): D54 replaced their values with the refit mains 0.0373 and 0.0746.
  - **D18** (error-rate log-sd 0.5): refitted to 0.46 under D54 — [results/iter5_findings.md](../../results/iter5_findings.md); handover section 5.
  - **D51** (narrow bad-release search): D53 says it "replaces D51's narrow target".
  - **The freeze date:** D48 and D52 (29 Nov) → D54 (30 Nov) → D57 (29 Nov). D54 and D57 say "supersedes", but the index rows were never updated.
  - The index also lists D51 after D57, out of order.
- **Stale handover** — [docs/handover.md](../../docs/handover.md):
  - header "updated 18 Nov 2026";
  - "D1–D55" (now D57);
  - "159 passed" (now 185);
  - the freeze steps "Not started";
  - step 6 says only "Analyses, CUSUM, points table, tuning seeds and figures done (18 Nov)", with no mention of the template or the open figure defects.
- **CUSUM (B8) is missing from the main tables:** `results/iter5/tables.md` has 0 mentions of CUSUM, and `scripts/iter3_tables.py` never reads `cusum_table.csv`. B8 appears only in `stats.md` (9 mentions), `cusum_table.csv` and the findings §11 — `grep -c -i cusum`. `tables.md` was last written in `737da89`, before the D57 work.
- **A possibly stale findings caveat:** "Real-data intervals treat windows as independent … too narrow" — [results/iter5_findings.md](../../results/iter5_findings.md), Caveats. Section 11 of the same file has since added block-bootstrap intervals for T1 ("intervals roughly double") and a cluster bootstrap for IBM. The caveat now holds only for intervals not yet bootstrapped (T3, T4?).
- **Outside claims to verify before citing** (8 items): the AA228 rubric (an 11 Nov copy; the host was blocked on 18 Nov), Smith 1989, DORA's ≤5%, Google SRE's 70%, Li–Mao–Bojinov, Meta SHC, Krishnamurthy and Lovejoy, blocked-host claims, Rougier and Mensh–Kording wording, the IEEEtran/AAAI details, and AFDM page numbers against `docs/dm.pdf` — [reports/Canary POMDP paper template.md](../../reports/Canary%20POMDP%20paper%20template.md), "Label four post-hoc results and verify eight outside claims".
- **Post-hoc labelling:** `stats_margins.csv` marks the CUSUM simulation margins `post_hoc=False`. The template says the paper should still say "added after the main results" — same section.

### Inferences
- **Effort (inference):**
  - the 11 figure fixes (label nudges, a legend outside the axes, a square legend entry, captions in titles, means instead of medians or a stated median): 2–3 h, including viewing each PNG again;
  - dropping or keeping the three retired figures: 10 min once the user decides;
  - the decisions-index superseded markers (D18, D19, D34, D51, freeze-date rows) and the index order: 30 min;
  - the handover refresh and the iteration-5 plan date: 30 min;
  - adding a CUSUM row to `tables.md` via `iter3_tables.py`: about 30–45 min (code plus a test).

  None of these changes a headline number, so all can be done after Fri 27 Nov and before the tag.
- **Must not be edited:** the pre-registration's "Mar and Sep" order (#3). It should stay as committed; the paper and the findings state the C = Sep, D = Mar mapping.

### Gaps
- The figures were not viewed by eye in this audit. The open-defect list relies on the 18 Nov template plus the fact that the plotting code has not changed since.
- I did not check whether T3/T4 report intervals that still assume independent windows (the caveat's remaining scope).

## Q3. Which decisions are still open or await the user's review?

### Takeaway
Two recorded decisions say "user to review" (D55, D56). D31 is formally Open. None of the 22 staff questions is answered. Several new choices have no decision entry yet:
- the MongoDB download (3.07 GB);
- the paper template (the proposal's `jmlr2e` vs IEEE two-column);
- whether Claude-written figure text gets rewritten or disclosed;
- which figures go in the main text;
- the freeze-time merge and push;
- whether the repository goes public.

Only D56 and MongoDB touch the 27 Nov experiment cut-off.

### Cited Findings
- **D55** — "IBM replay also from the incident's start … (2026-11-17, Claude; post hoc, user to review)". It keeps the pre-registered 90-minute warm-up run and adds a **post hoc** variant. "Revisit if: the user prefers reporting only the pre-registered run" — [docs/decisions.md](../../docs/decisions.md) D55. Since then the CUSUM result says "the IBM tie is not explained by the static-health assumption (D55)" — [results/iter5_findings.md](../../results/iter5_findings.md) §11.
- **D56** — "keep 0.0373 … report 0.034 as a sensitivity … (Claude; user to review)". "Revisit if: the user prefers refitting with adjacent windows only and rerunning iteration 5 (about 12 hours of computing)" — [docs/decisions.md](../../docs/decisions.md) D56.
- **D31** (human reports of silent bugs) — "Open | Not planned … The user's call" — [docs/decisions.md](../../docs/decisions.md) index and entry.
- **D57's revisit lines** — "Revisit if: CUSUM matches SARSOP in simulation … or the experiments are not done by 27 Nov". Neither condition holds: SARSOP beats CUSUM by +1.53 ± 0.22 and +1.66 ± 0.20, and all three experiments were done on 18 Nov — [docs/decisions.md](../../docs/decisions.md) D57; [results/iter5_findings.md](../../results/iter5_findings.md) §11.
- **D52 also left open** "Which figures go in the paper's main text is left for later" — [docs/decisions.md](../../docs/decisions.md) D52.
- **D54's revisit line** ("if the rerun or a test is not done and checked by the freeze") does not apply: all of iteration 5's steps are marked Done — [docs/handover.md](../../docs/handover.md) section 5.
- **MongoDB:** "MongoDB Performance Test Result Dataset (ICPE 2022 …, Zenodo 5138516, CC BY 4.0) … one 3.07 GB tgz (needs the user's approval, over 100 MB) | Lead: CI performance results with detected change points and triage decisions; could give a real 'share of automated alerts that were noise' beside T4; not downloaded" — [reports/data-search-log.md](../../reports/data-search-log.md) row 126. Also listed as "Open lead needing the user's OK" — [docs/handover.md](../../docs/handover.md) section 5.
- **Other data leads blocked on new hosts:**
  - Ubuntu SRU regression rate "needs hosts api.launchpad.net …";
  - Fedora Bodhi "needs host bodhi.fedoraproject.org".

  Source: [reports/data-search-log.md](../../reports/data-search-log.md) rows 118–119. D53/D54 say the data search "continues until the freeze".
- **Staff questions:** the "Answered" section reads "_None yet._". All 22 rows (1–22) are under "Open" — [docs/staff-questions.md](../../docs/staff-questions.md). The ones that bear on the paper's format are 6 (do references and appendices count?), 7 (AI disclosure format), 8 (how to cite SARSOP) and 9 (Project 3 overlap). The rest have defaults in use. The template adds 11 open format questions for Ed/TA, among them:
  - does the AI disclosure count toward the page limit;
  - is `jmlr2e` acceptable;
  - must AI-written figure text be disclosed or rewritten;
  - is a public repository link expected;
  - Gradescope page tagging.

  Source: [reports/Canary POMDP paper template.md](../../reports/Canary%20POMDP%20paper%20template.md), table "Open question for Ed or a TA".
- **Paper template:** "Switching from the proposal's style is the student's decision, so it belongs in `docs/decisions.md` as a new entry". The template recommends IEEE conference two-column, with AAAI as runner-up and `jmlr2e` costing "about a third less space". No decisions entry mentions a template (`grep -i "jmlr\|IEEEtran\|template" docs/decisions.md` returns nothing). The template's conclusion lists three student decisions: "confirm the page-limit treatment on Ed", "record the template switch from `jmlr2e`", and "decide whether captions and in-figure text will be rewritten or disclosed" — [reports/Canary POMDP paper template.md](../../reports/Canary%20POMDP%20paper%20template.md).
- **Course rule:** prose for the paper must be the student's own; Claude may generate tables and figures but not draft prose — [CLAUDE.md](../../CLAUDE.md), course rules; D7.

### Inferences
Each open decision, with its options and the trade-off in plain words (inference):
- **D56: keep the pre-registered drift (0.0373) or refit with adjacent windows only (0.034)?**
  - **(a) Keep it, and report 0.034 as a sensitivity.** Recommended: it honours the pre-registration.
  - **(b) Refit and rerun.** About 12 h of computing for iteration 5. Every D57 analysis (value ceiling, points table, CUSUM, tuning seeds, statistics, figures) was built on the cached 0.0373 solutions and would have to be rerun too, all before Fri 27 Nov.
  - Trade-off: (b) uses a slightly "cleaner" estimate, but changes the estimator after the results were seen, which is exactly what pre-registration forbids. The difference (8%) is inside the tested sweep (0, 0.0373, 0.0746, 0.34, all wins).
- **D55: report the post-hoc IBM "from the incident's start" variant?**
  - **(a) Keep both, the variant labelled post hoc** (current).
  - **(b) Report only the pre-registered run.**
  - Trade-off: the variant matches what the model assumes (a release bad from its first window), and CUSUM now uses it to rule out the static-health explanation. But it is post hoc, and it shows SARSOP detecting 8–15 points *less* than SPRT/CUSUM. Dropping it would hide an unflattering result, against D6 ("realism over flattering results"). Changing nothing needs only the user's sign-off; no work.
- **MongoDB (3.07 GB download).**
  - **(a) Approve now, and treat it as a fifth, clearly post-hoc check.**
  - **(b) Drop it and name it as future work.**
  - Trade-off: it could give a second real "share of automated alerts that are noise" beside GitLab's 27–67%, but it is CI benchmark data, not live traffic. Using it is a new experiment, so it would have to be downloaded, condensed, analysed and checked by Fri 27 Nov (D57). That leaves about 3 days, with a code review still to do.
  - Same logic for the Launchpad/Bodhi host requests: either allow the hosts now, or close the data search (D53) at the freeze.
- **Paper template:**
  - **(a) IEEE two-column** (recommended; on the course list; fits about a third more);
  - **(b) AAAI** (same density; forbids some packages);
  - **(c) the proposal's `jmlr2e`** (continuity; less room; arguably not "conference style").

  Needs a decisions entry. Asking on Ed whether references and appendices count (staff Q6) changes how much goes into the appendix.
- **Figure text written by Claude:**
  - **(a) The student rewrites every in-figure title and annotation as their own caption**, and Claude strips the titles from `make_figures.py`;
  - **(b) Keep them and name them in the AI disclosure.**

  Trade-off: (a) is safest under the own-words rule but costs the student time; (b) is faster but relies on a reading of the course rule that staff have not confirmed (template Ed question 5). If (a), stripping the titles is a 1–2 h code change that should happen before the tag.
- **Main-text figures (D52 left open), and retiring `sweep_margins`/`misspec_regret`/`cost_margins`.** The template's plan is 5 figures and 3 tables, with value_ceiling, pareto and belief_traces_vs_sprt in the appendix. This decides which of the 11 figure defects are worth fixing: appendix figures can take a caption clause instead of a code fix.
- **The merge at the freeze, and pushes.** Merge `iter-4` (91 commits) into `master`, then push `master` and the `paper-freeze` tag. Each needs the user's explicit OK (D52; handover section 7).
- **Public repository link** (template Q8): (a) make the repository public at the tag, without `data/`, the SARSOP binary or `dm.pdf` (all gitignored); (b) keep it private. This decides whether the paper's reproducibility statement can give a URL.
- **D31:** close it as "future work, not modelled", so the index has no dangling Open entry. A one-line decision for the user.
- **Staff questions:** the user picks which to post on Ed now. With the paper due 4 Dec, Q6 (page limits), Q7 (disclosure format) and the template's format questions 1–5 are time-critical. The modelling questions (1–5, 18–22) can only go into the paper as stated assumptions.

### Gaps
- **Not verifiable here:** whether any staff question was answered on Ed or in status-update feedback outside the repository. The repository records none.
- **Not visible:** whether the user has already chosen a template, or started a paper on Overleaf (CLAUDE.md says the paper is expected to be written there).

## Q4. Which new scripts lack tests or documentation, and can one command regenerate everything?

### Takeaway
The new *library* code (CUSUM, points table, distilled policy, block bootstrap) has unit tests. The analysis logic inside the six new D57 scripts has none: Holm, Wilson, TOST, the cluster bootstrap, the value-ceiling DP, the threshold fitting, the convexity check and the seed loop. None of the six scripts is in CLAUDE.md's Commands section, and neither is `wikimedia_canary.py`. There is no one-command regeneration.

### Cited Findings
- **Library additions with tests** — [tests/test_policies.py](../../tests/test_policies.py):
  - `CusumPolicy`: 4 tests, e.g. `test_cusum_sum_never_goes_below_zero_and_carries_over_stages`, `test_cusum_detects_a_late_fault_faster_than_sprt_after_calm_windows`;
  - `points_table`/`DistilledTable`: 3 tests, `test_points_table_scores_alarms_up_and_normal_windows_down`, `test_distilled_table_follows_its_thresholds…`, `test_additive_points_are_error_points_plus_latency_points`;
  - block bootstrap: 2 tests, `test_block_bootstrap_widens_the_interval_for_runs_of_alarms`, `test_block_bootstrap_of_too_few_windows_is_the_plain_rate` — [tests/test_real_false_alarms.py](../../tests/test_real_false_alarms.py).
- **Script logic without tests.** No test imports `paper_stats`, `value_ceiling`, `distill_policy`, `policy_structure`, `tuning_seeds` or `scripts/cusum` (`grep -rln` over `tests/` returns nothing). Untested functions:
  - [scripts/paper_stats.py](../../scripts/paper_stats.py): `holm()` (l.81), `wilson()` (l.93), the TOST verdict (l.74), `ibm()` (the cluster bootstrap, l.122), `ladder()` (l.170);
  - [scripts/value_ceiling.py](../../scripts/value_ceiling.py): `stage_chain_value()` (l.53, the exact DP for the blind, oracle and full-information references), `references()`, `evidence()` (the KL evidence per window);
  - [scripts/distill_policy.py](../../scripts/distill_policy.py): `fit_thresholds()` (l.80);
  - [scripts/policy_structure.py](../../scripts/policy_structure.py): `action_values()` and the convexity and near-tie computation in `main()`;
  - [scripts/tuning_seeds.py](../../scripts/tuning_seeds.py): `one()`;
  - [scripts/cusum.py](../../scripts/cusum.py): `tune()`/`evaluate()`, which reuse the tested `CusumPolicy` and the experiment pipeline.
- **Not in CLAUDE.md's Commands:** `cusum.py`, `distill_policy.py`, `paper_stats.py`, `policy_structure.py`, `tuning_seeds.py`, `value_ceiling.py` and `wikimedia_canary.py`. `grep` of CLAUDE.md and README.md finds none of these names in commands. The D57 work appears only in the status sentence ("paper-improvement work (D57: analyses, CUSUM, distilled table, extra tuning seeds)") — [CLAUDE.md](../../CLAUDE.md). Each script's own docstring has a usage line, for example `CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/value_ceiling.py`, and five of them refuse to run without both variables (`raise SystemExit("set CANARY_CALIBRATION=iter5 and CANARY_SOLUTION_CACHE …")`).
- **CLAUDE.md's code map** does not mention the new `policies.py` classes (`CusumPolicy`, `DistilledTable`, `points_table`) or B8 — [CLAUDE.md](../../CLAUDE.md), code map.
- **One-command regeneration:** none exists (see Q1). The iteration 5 plan's exit criterion requires it — [docs/plans/iteration-5.md](../../docs/plans/iteration-5.md) line 86.
- **Caches and data for regeneration:** present and verified (see Q1): the cache keys of both mains hit, and the T1–T4 data files exist.

### Inferences
- **Priority list of remaining technical tasks, with effort (inference):**
  1. **Before Fri 27 Nov (P0): get the user's answers.** D56 (keep or refit), MongoDB (approve or drop), the remaining data-search hosts, and whether Claude-written figure text is stripped. Each is needed before anything that would change a number.
  2. **P1: tests for the D57 script logic.** 1.5–2 h. Candidates:
     - `holm` on a textbook example;
     - `wilson` against a known interval;
     - a TOST "equivalent" vs "inconclusive" case;
     - `stage_chain_value` equal to a hand-computed value on a 2-stage toy;
     - `fit_thresholds` recovering known thresholds from synthetic logs;
     - the convexity check on a synthetic convex region.

     These may need small refactors so the functions can be imported without the cache.
  3. **P1: a one-command regeneration driver.** 1–1.5 h. For example `scripts/make_paper.py` or a shell script, running the post-solve chain in order (cusum → ibm/T1–T4 → value_ceiling, distill, policy_structure → paper_stats → iter3_tables → make_figures), with `tuning_seeds.py` and the SARSOP rerun steps opt-in. Then check that `git status` stays clean.
  4. **P1: the final `/code-review`** of `be26a38..HEAD`. 2–4 h including fixes.
  5. **P2: the 11 figure fixes plus the retirement decision.** 2–3 h.
  6. **P2: a CUSUM (B8) row** in `tables.md` via `iter3_tables.py`. 30–45 min.
  7. **P2: docs.** About 1 h:
     - CLAUDE.md Commands (7 scripts plus the dependency order) and the code map (B8, the distilled table);
     - the decisions-index superseded markers;
     - the handover refresh;
     - the iteration-5 plan date;
     - staff question 10's state count;
     - the findings caveat on independent windows.
  8. **P3: freeze mechanics.** About 1.5 h: tag, verify on the tag, merge with OK, push with OK, `/export`, clean up the worktrees and branches.

  **Total: about 10–14 h of Claude-side work** over Wed 25 – Sun 29 Nov, plus the user's decision time. That fits the window, as long as no rerun-scale change (D56 option b, MongoDB) is approved.
- The 4-test SARSOP marker set passes (Tiger ground truth), so solver plumbing is not a freeze risk.

### Gaps
- Run times of the D57 scripts were not measured (not run, to avoid overwriting committed results). The driver's total run time is unknown.
- Whether `tuning_seeds.py` should be part of "regenerate every table and figure": it re-solves SARSOP, and its own docstring says re-solves vary slightly, so its output cannot be byte-identical.
