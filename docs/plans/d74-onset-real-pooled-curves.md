# D74: onset-aware SARSOP on the real labelled tests, a pooled real-data analysis, and matched operating curves (written before any run)

Written on 26 Nov 2026 (UTC), before any solve or replay below. Everything here is post hoc,
chosen by the user after the results of T6 (corrected), T6b, T7 and T8 were known.
Each part is run once and reported whatever the outcome. Nothing is tuned on the test
data.

## Part A: onset-aware SARSOP on T6 (corrected), T6b, T7 and T8

**Why:** in every one of these replays, about 10 calm windows come before the change. The
static-health SARSOP grows confident that the release is healthy during those windows,
then reacts slowly. This was the explanation the D68 diagnostic supported on IBM. The
onset model (D69, E1) lets a healthy release turn bad partway through, and it was the only
SARSOP variant that beat most tuned rules on IBM.

**Models:**
- T6, T6b and T8: `latency_only(onset_pomdp(sarsop_params, q))`, the D71 latency-only
  view of the E1 onset model.
- T7: `error_only(onset_pomdp(sarsop_params, q))`.
- Both are re-solved with SARSOP (900 s) on each headline main scenario's tuned
  alphabet, at both drifts.

**Hazard:**
- q = 0.002 per window: the E1 main value, fixed before E1 and not fitted.
- q = 0.0002 as the check, as in E1.
- One window is a push (T6, T6b), a Nightly build (T7) or a commit (T8), not an hour.
  The value is kept the same as in E1 so that nothing is chosen with this data in view.

**Replay:**
- Each test's own segments, mapping, stage (10%), alarm dating and measures are used,
  unchanged.
- The replayer filters with the onset model in the same evidence view, latency-only or
  error-only.

**Comparison:**
- The onset SARSOP is compared with the same tuned rules as each test's registered run.
  Their rows are reused from that run, not re-run.
- The D68 rule is applied to detection and wrong flags, with a bootstrap over cases within
  each class (2,000 resamples, seed 68).
- Results are reported at both drifts. The headline is q = 0.002 at the fitted drift.

**Outputs:** `results/iter5r/onset_real_{t6,t6b,t7,t8}_{runs,summary,decisions}.csv`.

## Part B: pooled real-data analysis

**Tests pooled:**
- T6 (corrected, D71);
- T6b;
- T7;
- T8.

**Left out:**
- T9: not completed.
- IBM (T2): its measures differ (incident detection and false alarms per calm window,
  with no noise class). It is shown in the figure as a separate panel and not pooled.
- E2: synthetic.

**Measures:** for SARSOP minus each tuned rule:
- the difference in detection share (real regressions flagged at or after the change);
- the difference in wrong-flag share (noise cases flagged at or after the change).

Delays are not pooled, because their units differ (hours, pushes, builds, commits).

**SARSOP variants:**
- the static SARSOP registered in each test;
- the Part A onset SARSOP at q = 0.002.

Each is pooled separately.

**Pooling:**
- **Primary:** case-weighted. All cases of the four tests are put together. The rates and
  their differences are computed over all of them. The bootstrap resamples cases within
  each test-by-class stratum (2,000 resamples, seed 74).
- **Secondary:** equal test weights. The pooled difference is the mean of the four
  per-test differences, with the same stratified bootstrap.
- **Verdict:** the D68 rule on the primary pooling, for each tuned rule family present in
  all four tests, at each drift. The headline is the fitted drift.

**Figure:** `figures/paper/realdata_forest.pdf`.
- One row per test, plus the pooled row.
- Two panels: the difference in detection and the difference in wrong flags.
- Each row shows the point estimate and its 95% interval.
- The comparator is the tuned SPRT (B6). Its results in the earlier tests were the
  closest to SARSOP's, and it was chosen as the figure comparator before this analysis.
- The table gives every tuned rule.

**Outputs:** `results/iter5r/pooled_real_{summary,decisions}.csv`.

## Part C: matched operating curves on the Mozilla data (T6 corrected and T6b together)

**Why:** in T6b and T8, SARSOP catches more and also flags more noise. A comparison at a
single operating point cannot tell whether its trade-off is better or only different. This
repeats D68 step 3 (IBM) on labelled data.

**Data:** the T6 (corrected) and T6b segments, latency-only, fitted drift only.

**Families:**
- **SARSOP (static):** the latency-only re-solve of the headline scenario at false-rollback
  costs 0.01, 0.03 (the registered value), 0.1 and 0.3.
  - Each cost other than 0.03 is a fresh `solve_scenario` with the tuned alphabet and
    `tune_baselines=False`, as in D68 step 3.
- **SARSOP (onset, q 0.002):** the same four costs.
- **SPRT:** every setting of the B6 grid, latency-only.
- **CUSUM:** every setting of the B8 grid, latency-only.

**Budgets on the wrong-flag share:** 5%, 10% and 15%.
- At each budget, each family's best setting is the one with the highest detection among
  settings within the budget.
- Each SARSOP family is compared with the SPRT and the CUSUM by the D68 rule. The
  bootstrap is over cases within class (seed 74).

**Outputs:** `results/iter5r/curves_mozilla_{runs,points,decisions}.csv`.

## Known limits, stated in advance

- Everything here is post hoc and comes after earlier real-data results were known.
- The hazard per window is not comparable across tests, because a window means a
  different thing in each.
- Pooling mixes benchmark timings (T6, T6b, T8) and crash shares (T7). The pooled result
  is a summary across sources, not a single population estimate.
- The curves use the same data as the point comparisons. They show trade-offs and are not
  an independent test.

## Reporting

- Findings section 9 and the D74 outcome in `docs/decisions.md`.
- In the paper: the forest figure and at most one pooled table row, each labelled post
  hoc.
