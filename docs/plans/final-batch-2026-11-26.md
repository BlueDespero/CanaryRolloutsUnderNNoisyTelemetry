# Final batch before the freeze: gaps and plan (26 Nov 2026)

Written on Thu 26 Nov 2026 (UTC), after D74. It answers two questions:
- Can we still improve the paper?
- What is missing?

It builds on two earlier reports:
- `reports/Remaining work before the paper.md` (24 Nov);
- `reports/Canary POMDP paper final improvements.md` (26 Nov, the deep research).

Nothing here is run or changed until the user picks items. Decisions are in section 4.

**Calendar:**
- Experiments stop **Sat 28 Nov noon**.
- Freeze by **Sun 29 Nov** (D59).
- Paper due **Fri 4 Dec, 5pm Pacific**.

Hour figures are estimates.

## 1. Where things stand

**The science is done and checked.**
- **Simulation:** SARSOP beats the best tuned rule in both main scenarios (Holm-corrected).
- **Real data:**
  - The earlier labelled tests each end in "no clear difference".
  - D74 adds a clear, tested explanation of why. The static-health model grows confident during the calm windows before a change, then reacts slowly. Letting health turn bad partway through a rollout fixes this.
  - Pooled across the four labelled tests (208 real regressions, 496 noise cases), onset SARSOP catches 13 more regressions per 100 than the tuned SPRT (interval 8 to 18). It also flags about 3 more noise cases per 100. The pre-registered rule still calls this "no clear difference".

**The paper does not exist yet.**
- `paper/main.tex` has headings, floats and keyword notes only.
- Prose is the student's own (course rule, D7), so it is the critical path and only the student can do it.
- Five of the ten rubric criteria (writing, structure, abstract, problem, approach) have no evidence until a draft exists.

## 2. Gaps found in the audit (26 Nov)

Each gap was checked in the repository today. None needs a new SARSOP solve.

| # | Gap | Evidence | Risk if left |
|---|---|---|---|
| G1 | No prose. The page budget is tighter than the earlier estimate | The floats in `main.tex` are 2 full-width figures, 2 tables, 3 column figures and the 17-row real-data table. Adding the forest figure and the per-1,000 table makes about 2 pages of floats. 36 references take about 0.75 page. If references count toward 6 pages (D59 assumes so), about 3 pages remain for text, **about 3,000-3,300 words**, not the 4,000-4,500 planned on 24 Nov | Over-length paper, or late cuts made in a hurry |
| G2 | No compile has ever been run | No LaTeX in the container. The page count is arithmetic only | Discovered on 3-4 Dec |
| G3 | The skeleton notes are stale | §6 note lists only T1-T5. Nothing on T6-T8, the pooled analysis, the operating curves, the onset explanation, why T9 is missing, or the hedged novelty claim | The student writes from an out-of-date outline |
| G4 | Two finished artefacts are not wired in | `paper/tables/per1000.tex` is not `\input`. `realdata_forest.pdf` is not in `paper_tables.FIGURES`, so it never reaches `paper/figures/` | Practitioner units (bugs shipped per 1,000 releases) and the main real-data figure are missing from the paper |
| G5 | The real-data table is too long | 17 rows. The deep research suggests 5-6 in the main text and the rest in an appendix. It has no pooled or onset row for T6-T8 yet (D74 allows one) | It eats a third of a page; the key result is hard to find |
| G6 | 19 analysis scripts are outside `run_all.py` | All post hoc work D61-D74 is outside the chain. Examples: `fair_tests`, `onset_model`, `onset_real`, `pooled_real`, `perfherder_*`, `series_tests`, `nightly_crash_test`, `kayenta_benchmark`, `stage_robustness`. The freeze check (`run_all --analysis-only`, D59) never regenerates them | The claim "the tables regenerate from the tag" would be false for half the real-data table |
| G7 | Bibliography is not verified | 8 entries are marked UNVERIFIED and 1 says VERIFY. Data citations are missing for Wikimedia, GitLab, Rust rustc-perf, Mozilla crash-stats and .NET. Hunter (arXiv 2301.03034) and TCPDBench (arXiv 2003.06222) are not in the bib. Only arxiv.org is reachable: crossref, doi.org and dblp are blocked here | References is a full 10-point criterion |
| G8 | The AI-disclosure facts do not match the record | D59 and the note name Opus 5.5 and Fable 5.2. 466 commits carry an Opus 5.5 trailer and none carries Fable. Research and search subagents were started with the Sonnet model setting. Three data-search rounds used Gemini (D74 says so) | An incomplete disclosure is a course-policy problem |
| G9 | No list tying paper numbers to results files | Nothing maps "+13.0 [8.2, 17.8]" to `pooled_real_decisions.csv`, row X | Stale or mistyped numbers after the freeze |
| G10 | Real-data verdicts have stated weak spots | The D68 rule judges the "no worse" side on a point estimate and applies no multiplicity correction. Part C's best-setting search was done on the test data. The skeleton says none of this | Reviewers find it first |
| G11 | Small housekeeping | `docs/handover.md` says 24 Nov. Staff question 17 (novelty) is still Open though the related-work check answered it. The course page is unreachable from here (HTTP 403), so rubric changes and staff question 6 (do references count?) can only be checked by the student on Ed | Low, but cheap to fix |
| G12 | No code review since be26a38 | `onset_real.py`, `pooled_real.py` and the refactors of T7 and T8 have no unit tests. The refactors were checked for identical outputs | A bug in a number that goes into the paper |

## 3. The plan

### 3a. Analyses: Thu 26 to Sat 28 Nov noon, no new solves

These are the only remaining analyses worth doing. Each is post hoc. Each gets a written plan committed before it runs, as for D74.

| Rank | Item | Hours | Why it pays |
|---|---|---|---|
| A1 | **Threshold-free evidence audit.** For each labelled case in T6, T6b, T7 and T8, take each method's peak score after the change: the SPRT sum, the CUSUM sum, static SARSOP's belief in "bad" and onset SARSOP's belief in "bad". Report the case-level AUC (the chance that a random real regression scores above a random noise case) with bootstrap intervals (seed 75), per test and pooled. It reuses the cached solutions and the existing replayers | 3-4 | An AUC has no threshold. That settles Part C's two weak spots: grids that are too small, and settings chosen on the test data. It shows directly whether the onset model ranks cases better, or whether the data cap every method at the same ceiling |
| A2 | **Reference rows:** "never flag" (0% detection, 0% wrong flags) and "always flag" (100%, 100%) under each real-data table and in the forest figure | 0.5 | Shows readers what a wrong-flag share is worth (the TCPDBench practice) |
| A3 | **Leave-one-test-out pooled check:** the pooled onset-minus-SPRT difference with each of the four tests dropped in turn, and the number of tests with a same-sign difference | 0.5 | Shows the pooled +13 is not one dataset (T6b) carrying it |
| A4 | *Optional:* SPRT-reduction check. How often SARSOP's action matches the best SPRT's along the real belief paths | 2-3 | Supports the "Bayes is an SPRT with a wrongly timed prior" paragraph. Do it only if A1-A3 finish by Fri evening |

**Skip:** GLR-CUSUM, semi-synthetic injection, cross-fitting (A1 covers its purpose), online planners, new data. The deep research gives the reasons.

### 3b. Paper package: Thu to Sun, alongside 3a

Claude produces structure, tables, figures, the bib and checklists. It writes no prose.

| Rank | Item | Hours | Gap |
|---|---|---|---|
| P1 | Refresh the skeleton notes in `main.tex`. Cover T6-T8, pooled, curves and the onset explanation. Explain why T9 is missing (8 of 150 alerts passed the per-class minimum). Say real-data verdicts are descriptive and uncorrected (G10). Add a hedge checklist for the novelty claim. Set per-section word budgets that fit G1's arithmetic | 0.5 | G1, G3, G10 |
| P2 | Wire in `per1000.tex`, as a candidate that replaces the scorecard figure. Add `realdata_forest` to `paper_tables.FIGURES` | 0.3 | G4 |
| P3 | Split the real-data table: 5-6 main rows plus an appendix table. Add status labels (pre-registered or post hoc) from `docs/analysis-registry.md`, the pooled onset row, and A2's reference rows | 1 | G5 |
| P4 | Bibliography. Verify the 9 flagged entries from arXiv pages and the user's own lookups. Add the missing data and related-work citations. Read the secondary-source numbers in their primary sources (for example the Google SRE "70% of outages") | 2-3 | G7 |
| P5 | `paper/NUMBERS.md`: every number in the tables, figures and notes, mapped to its results file and row | 1.5 | G9 |
| P6 | Reproducibility: either add the post hoc scripts to `run_all.py` as analysis-only steps that read the caches, or write `paper/REPRODUCE.md` listing them as manual steps. Both include commands, seeds, the SARSOP version and hash, and run times | 1-2 | G6 |
| P7 | Figure pass with `scripts/figure_audit.py` on the chosen 4-5 figures: greyscale, and legible at 3.5 inches | 1 | rubric |
| P8 | AI-disclosure facts table (tool, model, what it did, what the student wrote, audit trail) once the user confirms the list in section 4 | 0.5 | G8 |
| P9 | Housekeeping: refresh the handover, mark staff question 17 answered, record the D75 outcome | 0.5 | G11 |

### 3c. Freeze: Sun 29 Nov (D59, unchanged)

1. `/code-review` of `iter-4` since be26a38, with fixes. Add small unit tests for the pooling arithmetic in `pooled_real.py`, so G12 does not rely on the review alone.
2. `run_all.py --analysis-only` leaves a clean tree, together with the P6 post hoc steps or the manual list.
3. Regenerate tables and figures. Check `paper/NUMBERS.md` against them.
4. Tag `paper-freeze`. Merge `iter-4` into `master`. Push both and the tag (allowed by D59 after a clean check).
5. Remind the user about `/export` and `cleanupPeriodDays`.

### 3d. The student's own work (not Claude's)

- **Draft the prose,** about 3,000-3,300 words if references count. Order: Approach (§2-3), Results (§5-6), Introduction, Discussion, Abstract last.
- **Compile on Overleaf** by Mon 30 Nov with `\finaltrue` off, and note the page count.
- **Check Ed and the live course page.** Look for rubric edits and staff question 6 (do references count toward 6 pages?).
- **Captions and the disclosure paragraph,** in the student's own words.

## 4. Decisions for the user

1. **Analyses before Sat noon.**
   - *Recommended:* A1 + A2 + A3, about 5 hours, with A4 only if time is left.
   - *Alternative:* A2 + A3 only. Arithmetic, about 1 hour, low risk.
   - *Trade-off:* A1 is the only remaining analysis that could change what the paper says about real data. If onset SARSOP has a higher AUC than the SPRT and CUSUM with intervals above zero, it has a better ranking at every threshold, not just in our grids. If the AUCs tie, the paper says "the data set the ceiling".
2. **Reproducibility.**
   - *Recommended:* add the post hoc scripts to `run_all.py` as analysis-only steps, if they run from the caches in under about an hour.
   - *Alternative:* `paper/REPRODUCE.md` as a manual list.
   - *Trade-off:* the chain is the stronger claim but costs freeze time. The list is honest and cheap.
3. **Compile check.**
   - *Recommended:* the student compiles on Overleaf. No download.
   - *Alternative:* install TeX Live in the container, roughly 300-500 MB. That is over the 100 MB limit, so it needs approval. Claude could then report page counts after each change.
4. **Bibliography lookups.**
   - *Recommended:* allow `api.crossref.org` (metadata only) through the environment prompt, so the DOIs, pages and venues of the flagged entries can be checked from here.
   - *Alternative:* the student checks the remaining entries by hand.
5. **AI disclosure list.**
   - *Recommended:* name Claude Opus 5.5 (main sessions, commit trailers) and the Sonnet-class Claude model (research and search subagents).
   - Add Gemini for three data-search rounds, if the student agrees that counts as AI use for the project.
   - Fable 5.2 is in D59, but no commit or session record here shows it. The student should keep it only if they used it elsewhere.
6. **Main-text floats.**
   - *Recommended:* keep model diagram, per-1,000 table (replacing the scorecard), ladder table, the margins forest, the real-data table (6 rows) and the real-data forest.
   - Pareto goes to one sentence; policy maps and the Kubernetes figure go to the appendix or are cut.
   - *Trade-off:* the scorecard figure is more visual. The per-1,000 table gives the practitioner units the rubric rewards and is smaller.
