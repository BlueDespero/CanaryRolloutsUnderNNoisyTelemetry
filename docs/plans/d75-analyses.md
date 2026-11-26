# D75 analyses (written before any run)

Written on Thu 26 Nov 2026 (UTC), before any of the computations below.

Everything here is **post hoc**: it was chosen after the results of T6-T8 and D74 were known. Each item is:
- run once;
- reported whatever the outcome;
- not tuned on its own results.

The held-out Mozilla test gets its own plan (`docs/plans/d75-heldout-mozilla.md`). That plan is written after the dataset's format is checked and before any outcome is read.

**Deadline:** experiments stop Sun 29 Nov noon (UTC). Anything unfinished then is reported as not completed.

**Common settings:**
- Calibration `iter5r`, at the fitted drift 0.0344 (the headline) and at 2× drift 0.0688.
- Each test's own segments, mapping, stage (10%) and alarm dating, as in D70-D74.
- **"At or after the change":**
  - real regressions: at or after the alert push (or build, or commit);
  - noise cases: at or after the push of the alert that was triaged as noise.

**Bootstrap:** 2,000 resamples of cases within each test-by-class stratum, seed 75, unless stated otherwise.

**Real-data verdicts are descriptive.** No multiplicity correction is applied, as in D68-D74, and the paper says so.

## A1. Threshold-free evidence audit (case-level AUC)

**Question:** do the methods differ in how well they *rank* real regressions above noise cases? This needs no threshold or setting, so neither a small grid nor a setting chosen on the test data can affect it.

**Data:**
- T6 (corrected, latency-only);
- T6b (latency-only);
- T7 (errors-only);
- T8 (latency-only).

**Statistics:** each is computed window by window from the segment's first window, as in the replays. A case's score is the statistic's **maximum over the windows at or after the change**. Earlier windows feed the statistic but are not in the maximum.

1. **Wald sum:** the cumulative log likelihood ratio, bad against healthy, with no limits and no resets. It uses the same per-window ratio as B6 SPRT (`SprtPolicy.log_ratio`) on the rules' model, the default alphabet in the test's evidence view.
2. **CUSUM statistic:** the same ratio, with the sum held at or above 0 (B8 without limits).
3. **Static belief:** P(bad) (`policies.p_bad`) from filtering with the static-health model that SARSOP plans with. That model uses the tuned alphabet in the test's view.
4. **Onset belief:** the same with the onset model (q 0.002, D74's main value).
5. **GLR statistic** (item #5 below), on the raw window values.

**AUC:**
- **Per test:** the share of (regression, noise case) pairs in which the regression scores higher. Ties count one half.
- **Pooled:** pairs are formed only within a test and weighted by their count. It reads as the chance that a random regression outscores a random noise case from the same test.

**Contrasts (paired bootstrap):**
- onset - CUSUM;
- onset - GLR;
- onset - Wald sum;
- onset - static;
- static - CUSUM.

A contrast is "higher" or "lower" when its 95% interval excludes 0, and "no clear difference" otherwise.

**Reading:** the headline is the pooled onset-minus-CUSUM contrast at the fitted drift.
- If the onset belief ranks better, SARSOP's operating points lie on a better curve, whatever the grids.
- If the AUCs tie, the data cap every method alike.

**Outputs:**
- `results/iter5r/evidence_auc_{scores,auc,contrasts}.csv`;
- `scripts/evidence_audit.py`.

## A2. Reference rows

These are added beside the real-data rates in the pooled table, the forest figure and the curves:
- **"Never flag":** detection 0%, wrong flags 0%.
- **"Always flag at the change":** detection 100%, wrong flags 100%.

No computation is needed beyond the existing counts.

## A3. Leave-one-test-out pooling

This repeats D74 part B's case-weighted pooled comparison (onset and static SARSOP against each tuned rule present in all four tests) four times, leaving one test out each time.
- Same bootstrap as part B (seed 74, so it matches the registered pooled row).
- Also reported: the number of tests in which the onset-minus-SPRT detection difference is positive.
- Output: `results/iter5r/pooled_real_loo.csv`.

## #2. A real operating curve for SARSOP

**Problem:** D74 part C found that the false-rollback cost barely moves SARSOP's operating point, so SARSOP had 4 near-identical settings against 271 rule settings.

**Knob:** the planning prior of a bad release, P(bad), in {0.01, 0.02, 0.05 (headline), 0.1, 0.2, 0.4}.
- It is split across the bad healths in the headline proportions (`canary.split_prior` with the headline silent share).
- Everything else is the headline scenario at the fitted drift: tuned alphabet, false-rollback cost 0.03.
- The alphabet is not re-tuned, so the symbols stay those of the registered runs.

**Families:** both latency-only.
- static SARSOP;
- onset SARSOP (q 0.002).

This makes 10 new SARSOP solves (900 s each, as D74), cached in `.cache/onset_real/`. Replay is on the Mozilla segments (T6 corrected plus T6b), as in part C.

**Analysis:** part C repeated, with these changes:
- Each SARSOP family holds its 4 cost settings plus its 5 new prior settings.
- The rule families are SPRT (B6 grid), CUSUM (B8 grid) and GLR (#5's grid).
- Wrong-flag budgets 5%, 10% and 15%.
- Each family's best setting has the highest detection within the budget.
- The D68 rule compares each SARSOP family with each rule family (seed 75).

**Outputs:**
- `results/iter5r/curves2_mozilla_{runs,points,decisions}.csv`;
- a detection-versus-wrong-flag figure, `figures/paper/iter5r/curves_mozilla.pdf`.

## #5. GLR-CUSUM rule

A change detector that does not need the effect size fixed in advance (Lorden 1971, Siegmund and Venkatraman 1995; both to be verified before citing). It reads the raw window values, not the symbols.

**Latency (T6, T6b, T8):**
- Each window gives z = latency_shift / se. Here se is the latency standard error in the rules' model for that window (`TelemetryParams.latency_se` at the window's calibrated request count).
- The statistic after window t is the maximum over start windows k ≤ t of max(0, S)² / (2m), where:
  - S is the sum of z over windows k..t;
  - m = t - k + 1.
- Only increases in the direction the test treats as worse count (the existing sign convention).

**Errors (T7):**
- For windows k..t, let K be the error count and E the expected count (requests × baseline rate).
- The statistic is the maximum over k of K ln(K/E) - (K - E) when K > E, and 0 otherwise. This is the Poisson rate-ratio GLR, restricted to increases.

**Use:**
- **Alarm:** the first window whose statistic reaches h.
- **Grid:** h takes 40 log-spaced values from 1 to 1,000.
- It enters A1 (as a score) and #2 and #7 (as a rule family).
- It is not added to the per-test registered comparisons, because it was never tuned in simulation like B0-B8.

## #7. Cross-fitted matched budgets

The Mozilla curve data (#2, all five families) are split into two halves, stratified by test (T6, T6b) and class, with seed 75. Then, for each family and budget:
- the best setting within the budget is chosen on half A and scored on half B, and the halves are then swapped;
- each case is therefore scored by a setting chosen without it.

The cross-fitted detection and wrong-flag shares are the means over both held-out halves.

**Comparison:**
- The D68 rule compares each SARSOP family with each rule family.
- The bootstrap (seed 75, 2,000 resamples) redoes the selection inside every resample.

**Sensitivity:** split seeds 75-84, reporting the range of the point estimates.

**Output:** `results/iter5r/crossfit_mozilla.csv`.

## #4. Worked example figure

**Data:** T6 (registered T6 data, latency-only), fitted drift.

**Cases**, chosen by this rule, fixed now:
- **Regression:** among T6 regressions that onset SARSOP flags at or after the change and static SARSOP does not, the one whose number of pre-change windows is the median. Ties go to the smallest summary id.
- **Noise case:** the same rule among T6 noise cases that onset flags and static does not. If there is none, the rule applies among the noise cases that onset flags.

The second case shows the cost of the onset model, so the figure is not one-sided.

**Panels**, x axis = windows relative to the alert push:
1. the latency shift z;
2. static and onset P(bad), with each SARSOP rollback marked;
3. the tuned SPRT sum and CUSUM statistic, with their limits and alarms.

**Output:** `figures/paper/iter5r/worked_example.pdf`. The caption says the cases were selected by the rule above.

## #3. Offset and onset in one model (only if the trial converges)

**Model:**
- D61's offset model: canary latency offsets {0, +5.3%}, prior 50/50, static per rollout.
- E1's onset transition is added: a healthy release with offset k turns into each bad health with the same offset k, at hazard q = 0.002 per window.
- 112 states.

**Trial:**
- One SARSOP solve on the full-evidence model at the fitted drift, with a 3,600 s limit.
- "Converges" means SARSOP's relative gap is at most 1% at the limit.
- If it does not, #3 stops and is reported as not completed.

**If it converges:**
- **IBM (T2):** replayed at both drifts, as D61 and E1, against:
  - the same tuned rules (D68 rule);
  - onset-only SARSOP (difference in incident detection and false alarms per 100 calm windows).
- **T6-T8:** in their evidence views, as a secondary check. This needs 4 more solves of up to 3,600 s each.

**Output:** `results/iter5r/offset_onset_*`.

## Order of work

1. A2 and A3: arithmetic.
2. The #2 solves, in the background.
3. A1 together with #5, since #5's statistic is one of A1's scores.
4. #4.
5. The #2 curves and #7, once the solves land.
6. The #3 trial solve, in the background, from Fri.
7. The held-out test, under its own plan, once the download is checked.

Results go to `results/iter5r_findings.md` section 10, and the outcome to D75.
