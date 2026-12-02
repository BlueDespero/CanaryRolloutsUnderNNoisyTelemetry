# T5 pre-registration: share of MongoDB's automated change-point alerts triaged as noise (D60)

Written 24 Nov 2026, before any triage label was read. At this point only the archive's
file list and its `README.md` had been read (checksum checked against Zenodo: md5
4c2eb1fa11373d87fd3b4c51842f43a6). This file is committed before the analysis script
opens `change_points` or `processed_change_points`. Anything decided after that is
labelled post hoc.

## Data

The MongoDB Performance Test Result Dataset (ICPE 2022 data challenge), Zenodo 5138516,
CC BY 4.0. It is in `data/mongodb/` (gitignored). The README says there are two databases:

- `expanded_metrics` (the newer production data). `change_points` holds one document per
  automatically detected change point (e-divisive means). Each has `triage.triage_status`,
  which is one of `not_triaged`, `false_positive`, `true_positive` or
  `under_investigation`.
- `perf` (the legacy data). `processed_change_points` holds the change points a person
  processed, with `processed_type` set to `hidden` or `acknowledged`.

## Primary measure (expanded_metrics)

- **Unit:** one change-point document, meaning one automated alert, as stored.
- **Primary share:** false_positive / (false_positive + true_positive). This is the share
  of alerts with a final verdict that were judged not a real regression.
- **Range:** `under_investigation` counts as noise at the upper end and as real at the
  lower end, as "unknown" did in T4:
  - lower = FP / (FP + TP + UI);
  - upper = (FP + UI) / (FP + TP + UI).
- **Not triaged:** `not_triaged` documents, and documents with no triage field, are left
  out of every share. Their count is reported.
- **Interval:** a 95% interval from a cluster bootstrap over commits (2,000 resamples,
  seed 60). Alerts from one commit are not independent: one regression trips many
  tests. The Wilson interval, which assumes independence, is reported beside it.
- **Breakdown:** by year of `calculated_on`, and by `project`. Every project is included
  in the primary share; none is chosen after looking.

## Secondary measures

1. **Per commit (closer to "one release, one decision"):** change points are grouped by
   (`time_series_info.project`, `commit`).
   - A group is real if any of its alerts is `true_positive`.
   - It is noise if every triaged alert in it is `false_positive`.
   - It is unresolved otherwise. Unresolved groups count as noise at the upper end and
     as real at the lower end.
2. **Legacy `perf` data:** hidden / (hidden + acknowledged) in `processed_change_points`.
   - Caveat, stated now: "hidden" may also mean a duplicate or an alert that is not
     actionable, not only noise. This share is therefore an upper bound on noise.
3. **Sensitivity check:** the primary share with the change points removed whose time
   series appears in `suspect_points.json`. This is the known issue in the README, where
   some documents mix projects.

## What it is compared with (no pass/fail)

T5 has no pass/fail threshold, like T4. It is reported beside:

- T4's GitLab range: the share of canary alerts not caused by a change, 27–67%;
- the simulated share of rollbacks that hit healthy releases, per policy, at both main
  scenarios. The formula is the same as T4's and is computed by
  `scripts/gitlab_false_alarms.py` for the headline calibration (iter5r, D58).

## Interpretation, fixed in advance

These are CI benchmark alerts on dedicated test machines, not canary traffic. So T5 is
evidence on how often an automated alarm on a code change is noise in practice, not a
test of any policy. The policies are not replayed on these series (D60). A high noise
share supports modelling false alarms as common (the cost of a wrong rollback, D9). It
says nothing about the per-window noise levels fitted in D54/D58.

## Handling of personal data

`change_points` and `versions` carry commit `author`, `author_email` and `message`
fields. The script drops them when it loads the data. No name, email or commit message
is written to any output, log or report.

## Not possible

If `triage_status` is missing or `not_triaged` for nearly all documents, so that fewer
than 100 alerts have a verdict, T5 is reported as not possible (D60, "Revisit if"). Only
the counts are given.
