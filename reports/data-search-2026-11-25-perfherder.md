# Data search 2026-11-25: Mozilla Perfherder (Treeherder performance API)

Question: can Perfherder alert summaries plus the series around them serve as a real, labelled test of a detector that watches a noisy series after a change?

Short answer: yes as a before/after change-detection test with real noise and real (if coarse) labels; no as a canary-vs-baseline test. There is no concurrent control arm. Backed-out regressions are rare (6 talos and 17 browsertime summaries on autoland, all time), so the labelled set is small unless "fixed" is also counted as bad.

## What exists

- Base URL https://treeherder.mozilla.org/api/, public, no auth, JSON. Source of the API: github.com/mozilla/treeherder, `treeherder/webapp/api/performance_data.py` and `treeherder/perf/models.py`.
- Repositories (`/api/repository/`): autoland = 77, mozilla-central = 1, try = 4. Frameworks (`/api/performance/framework/`): talos 1, build_metrics 2, awsy 4, browsertime 13, mozperftest 15, js-bench 11, and others.
- Endpoints used (all worked with the plain User-Agent):
  - `/api/performance/alertsummary/?framework=<id>&repository=<id>&status=<int>&page=N&limit=100`. The repository must be the numeric id, not the name (a name returns "Enter a number"). Returns `count`, `next`, and `results`; each summary holds its `alerts`, each with `series_signature` (id, suite, test, platform, lower_is_better), `prev_value`, `new_value`, `amount_pct`, `is_regression`, `detection_methods`, `noise_profile`, `severity`. It also has `push_id`, `prev_push_id`, `push_timestamp`, `bug_number`, `status`. The `status=` filter works.
  - `/api/project/<repo>/performance/data/?signature_id=<id>&start_date=YYYY-MM-DDTHH:MM:SS&end_date=...` (or `interval=<seconds back from now>`; the two cannot be combined). Returns `{signature_hash: [{id, signature_id, job_id, push_id, revision, push_timestamp, value}, ...]}`. Per source, the date filter is on push_timestamp.
  - Also exist (not used): `/api/performance/alert/`, `/api/performance/signatures/`, `/api/project/<repo>/performance/summary/`.

## Status mapping (source: treeherder/perf/models.py)

Alert summary `status` (class PerformanceAlertSummaryBase):

| int | meaning |
|---|---|
| 0 | Untriaged |
| 1 | Downstream |
| 2 | Reassigned |
| 3 | Invalid |
| 4 | Improvement |
| 5 | Investigating |
| 6 | Won't fix |
| 7 | Fixed |
| 8 | Backed out |
| 9 | Infra |

Note: the task brief's list lacked "Infra" (9). Individual alert `status` (class PerformanceAlertBase) is a different scale: 0 Untriaged, 1 Downstream, 2 Reassigned, 3 Invalid, 4 Acknowledged, 5 Infra. Summary `bug_resolution` is another scale (0 NEW, 1 FIXED, 2 INVALID, 3 INACTIVE, 4 DUPLICATE, 5 WONTFIX, 6 WORKSFORME, 7 INCOMPLETE, 8 MOVED).

Caveats on labels:
- Summary "Invalid" means the sheriff judged the alert not a real regression (noise, infra, test artifact). The alert-level invalid flag is the finer label.
- "Backed out" means the causing change was reverted: a real bad change by operational definition. "Fixed" means a follow-up fix landed: also real, but maybe less clean.
- "Reassigned" (the majority) means the alert was moved to another summary, so the real cause is elsewhere. It is not a usable label by itself.
- Improvement summaries are real changes in the good direction (useful as negatives for a regression detector, or as a second class).

## Sample counts

Framework browsertime (13), repository autoland (77), push_timestamp within the last 90 days (to 2026-11-25): 994 summaries, 11,367 alerts.

| summary status | count |
|---|---|
| reassigned | 519 |
| invalid | 146 |
| improvement | 104 |
| investigating | 87 |
| untriaged | 67 |
| infra | 67 |
| wontfix | 4 |
| fixed, backed out, downstream | 0 |

By change type: 513 regression, 481 improvement. Alert-level: 5,792 reassigned, 3,246 acknowledged, 1,657 infra, 516 invalid, 156 untriaged. Backed-out summaries are absent in this 90-day window for browsertime. All time on autoland (status filter count): browsertime backed out 17, fixed 41; talos backed out 6, fixed 20; mozilla-central has 0 summaries for either (alerts are raised on autoland). 3,610 browsertime autoland summaries exist in total.

## Series sample

Window = 3.5 days either side of the alert push, one request per series. Six backed-out summaries (2 talos, 4 browsertime; single or first alert, regressions) and six invalid summaries (browsertime speedometer3, single-alert, alert marked invalid), chosen without looking at the data. "pre" and "post" are points before and after the alert push; shift is mean(post)/mean(pre) - 1; shift/sd = shift in units of the pre-change standard deviation of single points.

| label | summary | suite | points | reps per push | pre CV % | shift % | alert-reported % | shift/sd |
|---|---|---|---|---|---|---|---|---|
| backedout | 54748 | pdfpaint_main_hwa (talos) | 231 | 1.9 | 2.8 | +1.1 | 6.05 | +0.41 |
| backedout | 54304 | pdfpaint_main_hwa (talos) | 198 | 2.1 | 2.9 | +6.6 | 15.73 | +2.26 |
| backedout | 51166 | ve-av1-q | 102 | 1.7 | 2.5 | +3.5 | 5.95 | +1.39 |
| backedout | 51090 | speedometer3 | 681 | 6.7 | 1.2 | +2.7 | 3.05 | +2.26 |
| backedout | 50077 | speedometer3 | 184 | 1.3 | 2.6 | +4.1 | 4.14 | +1.58 |
| backedout | 47726 | jetstream3 | 198 | 2.7 | 4.4 | +8.9 | 8.9 | +2.05 |
| invalid | 54899 | speedometer3 | 336 | 3.6 | 3.0 | -0.1 | 4.98 | -0.03 |
| invalid | 54887 | speedometer3 | 180 | 1.2 | 17.0 | +4.0 | 23.6 | +0.24 |
| invalid | 54873 | speedometer3 | 129 | 3.3 | 4.4 | +1.2 | 7.65 | +0.28 |
| invalid | 54861 | speedometer3 | 466 | 3.7 | 26.6 | +1.5 | 54.53 | +0.06 |
| invalid | 54860 | speedometer3 | 653 | 3.6 | 26.6 | +7.6 | 15.93 | +0.29 |
| invalid | 54820 | speedometer3 | 250 | 3.4 | 4.2 | -0.6 | 4.22 | -0.14 |

Findings:
- Density: about 100-700 points in 7 days, i.e. 15-100 per day, grouped into roughly 10-25 pushes per day with 1-7 replicate test runs per push (pre-aggregated per job; each value is one test run's summary value, e.g. a subtest median). Replicates are real but are on different machines and jobs, not matched.
- Noise: backed-out series have a pre-change CV of 1.2-4.4 percent (quiet). Invalid series are bimodal: three are quiet (3-4 percent) and two are very noisy (17-27 percent, outlier-prone; the alert's reported percentage there is larger than the actual change in the mean). Noise profile is also in each alert (`noise_profile`, e.g. OUTLIERS).
- Shift: backed-out shifts are 1-9 percent, mostly 1.4-2.3 pre-change standard deviations of a single point, so at one point per window they are hard to see and need a few windows to accumulate. The invalid ones are mostly 0-0.3 sd, with a few percent of apparent mean change driven by outliers. The two classes separate fairly well on shift/sd in this tiny sample; one backed-out case (54748) looks like a small or late shift, which may mean my window or the first alert was not the culprit.
- Caveats for the shift numbers: the window is only 3.5 days, the push timestamp used is the alert push, and trend or neighbouring changes are not removed. These are indicative only.
- Structure: there is no canary-vs-baseline split. It is before vs after a push on the same signature, in time order. Each push has its own job(s). The nearest analogue to a canary arm is a replicate within the same push.

## Size and time for a full pull

- 90 days of one (framework, repository) is about 1,000 summaries and 11,400 alerts, i.e. about 4,000 summaries a year (3,610 over its whole life on browsertime autoland). Summary listing: about 10 pages of 100 per 90 days; one pull of all time for one framework is about 40 pages. The 90-day summaries file I saved is 11 MB in total directory size (the first version was 23 MB; I stripped task and profile metadata).
- Series: one request per alert signature is about 11,400 per 90 days, which would be roughly 45,000 requests a year per framework-repository (many alerts share a signature, so deduplication cuts this, perhaps by half). Each 7-day window is 100-700 points, roughly 10-50 KB, so about 0.5-2 GB per framework-year. At 1 request per second, 45,000 requests is about 12.5 hours (6 hours if deduplicated).
- Realistic labelled pull: only the labelled classes. Backed out (browsertime 17 + talos 6) and fixed (41 + 20) over all time are about 84 summaries, i.e. about 90 series and 2 minutes of requests. Invalid at about 15 percent of summaries is about 600 a year per framework, i.e. about 10 minutes of requests and under 50 MB. That is cheap; the limiting factor is the small number of bad examples, not bandwidth.
- Other frameworks (awsy, build_metrics, mozperftest, js-bench) may add more bad cases. I did not count them.

## Could this serve as a real labelled test?

Yes, with limits.
- For: real telemetry with real noise (replicates, outliers, platform noise), real change points with a known push, and human triage labels. "Backed out" is an operationally clean positive. "Invalid" is a clean negative-with-alert, i.e. a hard false alarm. Improvement summaries are another real-change class.
- Against: very few backed-out cases (tens, not hundreds), several of them multi-alert. The negatives are conditional on an alert having fired, so the test only measures discrimination between real and spurious detections, not an unconditional false-alarm rate per window. For an unconditional rate, take unalerted series stretches (every signature is available). There is no staged exposure or canary arm, so stage and exposure structure in our simulator cannot be tested. Shifts are small (1-9 percent, about 1-2 sd per point), and each datum is a test-run summary value, not an error count, so the Binomial model of the simulator does not map directly; the log-normal or Gaussian latency-style model does.
- How a detector would use it: feed the series from the alert push (or from a few pushes earlier to cover detection delay), at stage-free time steps (per push, averaging replicates), and ask whether it holds (invalid) or rolls back (backed out) within N pushes. Treat fixed as a secondary positive.

## Files

Saved in /home/user/CanaryRolloutsUnderNNoisyTelemetry/data/perfherder/ (gitignored, 11 MB):
- `summaries_browsertime_autoland_90d.json`: 994 summaries, slimmed (assignee, notes, classifier, task and profile metadata removed).
- `summaries_backedout_autoland_talos_browsertime.json`: all backed-out summaries, talos and browsertime, autoland (23).
- `series_sample.json`: the 12 series windows with labels and my chosen metadata.

No names or emails are kept. Request rate was at most 1 per second with a descriptive User-Agent.
