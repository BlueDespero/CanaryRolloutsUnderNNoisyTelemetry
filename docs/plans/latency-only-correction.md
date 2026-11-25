# Correction to T6 and E2: latency-only evidence (D71): written before the corrected runs

Written on 25 Nov 2026 (UTC) and committed before any corrected run. This is a deviation
from `docs/plans/t6-perfherder-preregistration.md` (T6) and
`docs/plans/reviewer-batch-preregistration.md` (E2), found after seeing the T6 results.
The original results stay as they are and are reported first. The corrected runs are
labelled "deviation, after seeing results".

## The flaw

T6 (Mozilla performance series) and E2 (the Kayenta benchmark's latency families) have no
error counts. Both plans fed every window the expected healthy error count, meant to be
neutral. It is not neutral:
- In our model, a mild bug raises the error rate as well as latency.
- So "errors look healthy" in every window is strong evidence against a mild bug. In the
  symbol table, P(errors normal | mild) is about 0.27 against about 0.86 when healthy.
- In T6, SARSOP's belief in a bug collapses within a few windows, although 82% of the
  windows after a real regression raise a latency flag (`results/iter5r/perfherder_log.txt`,
  diagnosis in commit a0db10a).
- Every policy that weighs evidence through the model's symbol table pays this penalty:
  SARSOP, the belief threshold B7, the SPRT and the CUSUM. SPRT and CUSUM pay less,
  because SPRT restarts its sum and CUSUM's sum never drops below zero.

## The correction (fixed now)

- **Latency-only model:** sum each observation table over its error part. The symbols
  become the 4 latency levels plus the terminal symbol. Transitions and rewards are
  unchanged. A window's symbol is its latency level only.
- **SARSOP:** re-solved on the latency-only version of each headline model, on the same
  tuned latency cut-offs, timeout 900 s, at both drifts. The result is used whether or not
  SARSOP converges.
- **B7, SPRT (tuned and default) and CUSUM:** the same settings as before, not re-tuned.
  They read evidence through the latency-only model built from the default alphabet.
  None of these is tuned on test data.
- **Unchanged and not rerun** (they read raw latency or count flags, and the error channel
  never fires): Flagger's counter B1, the fixed schedule B0, Flagger static, Argo,
  CodeDeploy, SLO burn rate and Kayenta. Their original rows are reused.
- **Same everything else:** data, windows, segments, measures, bootstrap and the D68
  decision rule as in the original T6 and E2.

## Reporting

- **Findings:** section 8 of `results/iter5r_findings.md` shows the original and the
  corrected numbers side by side.
- **Paper:** the original is the registered result, and the correction is a labelled
  deviation with its reason.
- **Results files:** `results/iter5r/latency_only_*.csv`.
