# D75 held-out test T6h: Mozilla Perfherder alerts from May 2023 to May 2024 (written before any replay)

Written on Thu 26 Nov 2026 (UTC). The dataset's format has been checked: file layout, columns, date range, and counts of summaries per status and repository. No segment has been built and no policy has been replayed. Nothing about how any method does on these cases has been seen.

## Why this test is held out

- **T6 and T6b**, whose results motivated the onset model, used alerts pushed between 25 Nov 2025 and 25 Nov 2026 (live Treeherder API).
- **This dataset** covers 22 May 2023 to 8 May 2024 (Besbes et al. 2025, Zenodo 14642239, CC BY 4.0, extracted May 2024). The two periods do not overlap.
- **Nothing here is fitted on Mozilla data:**
  - the noise model comes from the pre-registered refit (D58);
  - the rules were tuned in simulation;
  - the onset hazard q = 0.002 is E1's value, fixed before E1.

So the onset result on T6 (D74) gets a test on cases nobody has looked at. This is the only part of D75 that is not post hoc in its data. Its hypothesis was formed after T6, which is stated as such.

## Cases

- **Source:** `curated_alerts_data.csv` in the Zenodo archive.
- **Repository:** autoland only, as in T6.
- **Frameworks:** the union of T6 and T6b: talos (1), build_metrics (2), awsy (4), devtools (12), browsertime (13) and mozperftest (15).
- **Labels:** as in T6.
  - **Real:** summary status backed out (8) or fixed (7).
  - **Noise:** invalid (3).
  - Every other status is excluded.
- **Alert per summary:** as T6's `pick_alert`:
  - the lowest-id alert marked as a regression;
  - for noise summaries, it must also have alert status invalid (3).
- **Counts before the segment filters:** 93 real summaries (79 fixed, 14 backed out) and 431 invalid, over all frameworks. The counts after filtering are reported.

## Series and segments

- **Series:** the alert's signature, from the raw folders `data/all-datasets/autoland*/<signature>_timeseries_data.csv`, not the annotated ones.
  - Columns used: `push_timestamp`, `value` and `revision`, with the revision standing in for the push id when averaging values per push.
- **Window:** 72 h before to 48 h after the alert push, as T6's fetch.
- **Segments:** T6's `perfherder_test.segment`, unchanged:
  - baseline: the median of the values from 72 h to 24 h before;
  - replay: from 24 h before to 48 h after;
  - a case needs at least 5 baseline values and at least 5 pushes after the alert;
  - shift sign set by `lower_is_better`.
- **Converted layout:** `data/perfherder/t6h/` (`summaries.json` and `series/`), the same layout as T6, so the T6 code reads it unchanged.

## Policies

Everything at both drifts (0.0344 headline, 0.0688), stage 10%:
- **The full T6 set:**
  - the window gates from `kayenta_benchmark.policies`;
  - the latency-only correction of D71 (`latency_only.corrected_policies`: latency-only SARSOP, B7, SPRT, CUSUM, defaults);
  - merged as in `latency_only.main`.
- **Onset SARSOP:** latency-only view, q 0.002 (D74 part A's policy). The q 0.0002 check is also run.
- **A1's five scores**, for the AUC on this test.

## Analysis

- **Primary contrast:** onset SARSOP against the tuned SPRT (B6) at the fitted drift, under the D68 rule.
  - Measures: detection share and wrong-flag share.
  - Bootstrap: cases within class, 2,000 resamples, seed 76.
  - **Prediction, from T6:** onset SARSOP detects more. Its detection interval's lower end is above 0.
  - Under D68, it counts as "better" only if its wrong-flag share is also no higher at the point estimate.
- **Secondary, stated now (non-inferiority):** onset SARSOP is "better with a margin" if:
  - its detection interval's lower end is above 0;
  - its wrong-flag difference's upper end is at most **+5 percentage points**.

  This is the margin the deep research suggested. It is reported beside the D68 verdict and never instead of it.
- **Also reported:**
  - static SARSOP against SPRT;
  - onset and static against every tuned rule;
  - A1's AUC contrasts on this test.
- **Pooling:** T6h is reported on its own. It is not added to the pooled D74 analysis, which stays as registered.

## Outputs

- `results/iter5r/heldout_t6h_{runs,summary,decisions}.csv`;
- `results/iter5r/heldout_t6h_log.txt`;
- `scripts/heldout_mozilla.py`.
- Findings section 10, and the outcome in D75.
