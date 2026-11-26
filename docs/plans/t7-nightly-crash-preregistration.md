# T7: Firefox Nightly crash regressions as a real labelled test (D72): written before the data is assembled

Written on 26 Nov 2026 (UTC), before any T7 case list or crash series is built. Post hoc,
chosen by the user after D70-D71. Run once and reported whatever the outcome. Dropped if the
data cannot be assembled by Fri 27 Nov 18:00 UTC (D72).

## Idea

Each Nightly build is one window of a canary:
- the "requests" are all crash reports from that build;
- the "errors" are the reports with one crash signature.

The signature's share of all crash reports works like an error rate. It needs no
per-build user count, which is not public.
- **Real regression:** a signature whose share jumps at the first build containing the
  regressing change.
- **Noise:** a common signature with no regression, whose share only fluctuates.

## Cases (Bugzilla REST, public)

- **Selection:**
  - bugs with both keywords `topcrash` and `regression`, a non-empty `regressed_by` and a
    non-empty `cf_crash_signature`;
  - created from 1 Jan 2024 to 20 Nov 2026;
  - the signature used is the first in `cf_crash_signature`.
- **First bad build:**
  - The landing time is the regressor's resolution time (`cf_last_resolved` of the first
    `regressed_by` bug). This approximates its landing on mozilla-central.
  - The first bad build is the first Nightly build id (a UTC timestamp) after that time,
    among the builds with crash reports.
- **Inclusion:** at least 20 reports of the signature over the case window. This is
  chosen by volume, never by timing; dropped cases are counted.
- **Negatives:** one control signature per case.
  - It is the most frequent Nightly signature in the case window that is not the case
    signature.
  - It must not be the signature of any bug in the case list.
  - It uses the same window and the same "first bad build" time; its label is noise.

## Series (crash-stats SuperSearch, public, no key)

- **Builds:** Nightly builds from 7 days before to 7 days after the first bad build.
- **Per build:** reports in the build's first two UTC days (the build day and the next).
  - All signatures → requests.
  - The case or control signature → errors.
- **Baseline rate:** the signature's share over builds from day -7 to day -3, floored as
  in `real_windows`.
- **Replayed segment:** builds from day -3 to day +7. Days -3 to 0 are the calm warm-up.

## Policies and mapping

- **Model-based policies** (SARSOP, B7, SPRT, CUSUM) read errors only. The latency
  channel is summed out (the D71 correction mirrored), and SARSOP is re-solved on the
  errors-only model at both drifts.
- **Raw-telemetry rules:** they get the error counts with latency_shift 0.
- **Stage and calibration:**
  - fixed 10% stage;
  - per-window calibration from the window's request count and the baseline rate, as in
    T2;
  - headline calibration at both drifts;
  - no tuning on this data.

## Measures and rule

- **Detection:** the share of real-regression cases flagged at or after the first bad
  build.
- **Wrong flags:** the same share for the controls.
- **False alarms:** flags before the first bad build, per 100 calm windows.
- **Decision rule:** the D68 rule, bootstrapping over cases (2,000 resamples, seed 68).

## Known limits, stated in advance

- A share of crash reports is not a per-user rate.
- The landing time is approximate.
- The detector watches the signature that is known to be bad, as a per-signature monitor
  would. This helps every policy equally.
- The label means "this change caused crashes", not "a rollout was halted".

## Reporting

`results/iter5r/nightly_crash_*.csv`, findings section 8, and one real-data table row,
labelled post hoc.

## Addendum (26 Nov 2026, technical, before any T7 result)

The first run stopped with an error before producing any result. The model rebuilds every
rollout stage at the window's report count, so a build with fewer than 10 crash reports in
its first two days leaves the 1% stage with no reports, and the model cannot be built. Such
builds are now skipped, and their number is reported.

The data also limits the case count: crash-stats keeps about six months of reports, so 187
of the 216 candidate bugs have no data. After the volume rule, 13 cases and 13 controls
remain.
