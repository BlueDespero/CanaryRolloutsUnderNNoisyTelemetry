# T8 (Rust compiler) and T9 (Chromium): real labelled before/after tests (D73), written before the pull

Written on 26 Nov 2026 (UTC), before any T8 or T9 series is downloaded. Both are post hoc,
chosen by the user after D70-D72. They are run once each and reported whatever the
outcome, separately from T6, T6b and T7. The feasibility search
(`reports/data-search-2026-11-26-rust-chromium-series.md`) looked at 10 Rust series and 1
Chromium series; nothing below is tuned on them.

Common to both:
- **Evidence:** the latency-only mapping of T6b (D71):
  - SARSOP is the latency-only re-solve;
  - B7, SPRT and CUSUM read latency-only evidence;
  - the other policies read raw values.
- **Replay:** fixed 10% stage, both headline drifts.
- **Window:** one window is one commit (Rust) or one revision point (Chromium), in time
  order.
- **Shift:** shift = ln(value / baseline), with higher meaning worse. For Chromium a
  regression's direction is taken from the alert: for an alert where lower is worse, the
  sign is flipped.
- **Measures:**
  - detection: the share of real regressions flagged at or after the change;
  - wrong flags: the share of noise alerts flagged at or after the change;
  - false alarms: flags before the change, per 100 calm windows.
- **Decision rule:** the D68 rule, with a bootstrap over cases within each class
  (2,000 resamples, seed 68).

## T8: Rust compiler (perf.rust-lang.org)

**Labels:** `data/perfsearch/rust_all/labels.csv`, built by the search agent's keyword
classifier from the 52 weekly triage reports of 2025. It is used as it stands, with no
hand edits.
- Positives: entries in a Regressions or Mixed section labelled `real_fixed_or_followup`
  or `real_accepted`.
- Negatives: entries in those sections labelled `noise`. Entries labelled
  `noise_partial`, `other` or `improvement` are excluded.

**Series:**
- The benchmark per case is the relevant one with the largest absolute instructions:u
  change in the PR's comparison (`POST /perf/get`, start and end shas from the triage
  entry).
- The telemetry is that benchmark's `wall-time`, because instruction counts are almost
  noise-free. It is taken from `GET /perf/graphs` for 40 commits before and 25 after the
  PR's end commit.

**Baseline and replay:**
- Baseline: the median wall-time over commits -40 to -11 before the change.
- Replay: commits -10 to +25. The first 10 commits are the calm warm-up.

**Dropped:** cases with under 15 baseline commits or under 10 commits after the change;
they are counted.

## T9: Chromium (chromeperf.appspot.com public API)

**Labels:**
- Positives: alerts from 2024 with a positive `bug_id`, meaning a bug was filed. That is
  weaker than "real": it means a sheriff thought the alert worth a bug.
- Negatives: alerts from 2024 with `bug_id = -2` (ignored).
- Improvements are excluded.
- If there are more than 150 alerts in a class, 150 are drawn at random (seed 73) before
  any series is fetched.

**Series:** `POST /api/timeseries2` (revision, avg), 4,000 revisions before and 2,000
after the alert's start revision.

**Baseline and replay:**
- Baseline: the median of points more than 10 points before the alert.
- Replay: from 10 points before the alert to 30 points after.

**Dropped:** alerts whose series request fails, or with under 15 baseline points or under
10 points after. They are counted, by class.

**Time box:** if fewer than 30 alerts per class have usable series by Fri 27 Nov 18:00
UTC, T9 is reported as not completed.

## Reporting

- **Files:** `results/iter5r/rust_*` and `chromium_*` CSVs, and findings section 8.
- **Paper:** one real-data table row each, labelled post hoc, with the label caveats
  (Rust: a keyword classifier; Chromium: a filed bug, not proof).
