# T6b: Mozilla Perfherder, four more test suites (D72): written before the pull

Written on 26 Nov 2026 (UTC) and committed before this data is downloaded. It is post hoc:
the user chose it after T6 and its latency-only correction (D70, D71). It is reported
separately from T6 and run once, whatever the outcome.

- **Data:** exactly as in `docs/plans/t6-perfherder-preregistration.md`, except the
  frameworks. They are build_metrics (2), awsy (4), devtools (12) and mozperftest (15) on
  autoland (77).
  - Positives: summaries with status 8 or 7, all time.
  - Negatives: status 3 in the year to 25 Nov 2026.
  - Alert selection, series window and privacy rules: unchanged.
- **Mapping:** as in T6, with the D71 latency-only evidence from the start.
  - The error channel is absent, not healthy.
  - SARSOP is the latency-only re-solve; B7, SPRT and CUSUM read latency-only evidence.
  - The other policies read raw latency, as in T6.
- **Measures, bootstrap and decision rule:** as in T6. The results are reported overall
  and by framework.
- **Known differences from T6:**
  - build_metrics series are sizes, times and counts. Some are almost constant, so a
    change is a clean step.
  - awsy memory can be bimodal.
  - Neither is a latency, so the mapping treats them as a latency-like
    "higher is worse" measure. This is an assumption.
- **Results:** `results/iter5r/perfherder_t6b_*.csv`, findings section 8, labelled post hoc.
