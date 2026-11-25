# T6: Mozilla Perfherder regressions as a real labelled test (D70): written before the full pull

Written on 25 Nov 2026 (UTC) and committed before the labelled data set below is
downloaded. Post hoc: chosen after D68 and D69 showed that SARSOP does not beat the tuned
rules on IBM. One caveat: during the feasibility search an agent looked at 12 example
series (6 backed out, 6 invalid; `reports/data-search-2026-11-25-perfherder.md`). Nothing
below is tuned on them. Every policy is run once and reported, whatever the outcome.

## Data (public Treeherder API, https://treeherder.mozilla.org/api/)

- **Repository and frameworks:** autoland (id 77); talos (1) and browsertime (13).
- **Positives (real bad changes):** every alert summary with status 8 (backed out) or
  7 (fixed), all time.
- **Negatives (alerts judged noise):** every alert summary with status 3 (invalid) whose
  push is from 25 Nov 2025 to 25 Nov 2026.
- **The alert used per summary:** its alert with the lowest id among those that are
  regressions (`is_regression` true). For an invalid summary, the alert must also have
  alert-level status 3 (invalid). A summary without such an alert is dropped and counted.
- **Series:** the alert's signature, from 72 hours before to 48 hours after the alert's
  push (`push_timestamp`).
- **Privacy:** no author, assignee or email field is kept.

## Mapping to the replay (fixed now)

- **One window = one push:** the mean of the push's replicate values.
- **Baseline:** the median of all values in [-72 h, -24 h) before the alert push. This
  range never overlaps the replayed segment.
- **Direction:**
  - latency_shift = ln(window mean / baseline) when lower is better;
  - ln(baseline / window mean) when higher is better (scores);
  - so a regression is always a positive shift.
- **Replayed segment:** every push from -24 h to +48 h around the alert push. The first
  24 hours are the calm warm-up, as in T2.
- **Requests and errors:**
  - Requests per window and the healthy error rate are the main scenario's at the 10%
    stage.
  - Errors are the neutral expected count (only the latency channel exists, as in E2).
- **Dropped series:** fewer than 5 baseline values, or fewer than 5 pushes after the
  alert. Both are counted.

## Policies

- The headline SARSOP, every tuned rule, the tuned CUSUM and the documented defaults, at
  both headline drifts.
- All are replayed at the fixed 10% stage with `canary.replay` (as T2 and E2).
- No policy is tuned on this data.

## Measures and decision rule

- **Detection:** the share of positives rolled back at or after the alert push.
- **Wrong flags:** the share of negatives rolled back at or after the alert push. These
  are alerts the sheriffs judged noise.
- **False alarms:** rollbacks before the alert push, per 100 calm windows, pooled over
  both classes.
- **Decision rule (D68), applied to detection and wrong flags:**
  - the bootstrap resamples summaries 2,000 times (seed 68), within each class;
  - "SARSOP better" or "rule better" needs a 95% interval for one measure on one side,
    with the other measure no worse at the point estimate.
- **Reported as well:**
  - the median delay in pushes and hours;
  - the results by framework;
  - the counts of dropped summaries.

## Reporting

- **Files:** `results/iter5r/perfherder_*.csv` and section 8 of
  `results/iter5r_findings.md`, labelled post hoc.
- **Paper:** one row in the real-data table, described as before/after performance
  series (no canary arm, latency channel only), never as canary telemetry.
