# Kubernetes scalability regressions vs. CI run noise: check, 2026-11-24

Scope: public Kubernetes scale-test runs in the GCS bucket `kubernetes-ci-logs`, and the 24 kubernetes/kubernetes issues labelled `sig/scalability` with "regression" in the title. Question: can a documented regression be seen in the per-run `APIResponsivenessPrometheus` latency files, and how large is it compared with run-to-run noise?

**Result: no documented regression falls inside the retained run range, so the planned before/during comparison could not be run.** No run data beyond the listings and two `started.json` files was downloaded (well under 100 MB; about 2 KB of listings per page).

## 1. Retained range

| Prefix | Runs listed | Earliest run | Latest run |
|---|---|---|---|
| `logs/ci-kubernetes-e2e-gce-scale-performance-100/` | 3,141 (numeric build IDs, 63 listing pages) | ID 2092199099909541888, `started.json` 2026-08-25 10:35 UTC (the first listed ID, 2092176447643848704, has artifacts uploaded 2026-08-25 09:48 UTC; its `started.json` is missing) | ID 2125186401480740864, `started.json` 2026-11-24 11:15 UTC (today) |
| `logs/ci-kubernetes-e2e-gce-scale-performance-5000/` | 47 | ID 2092296238891274240 | ID 2124911336205848576 |

So the bucket keeps about three months of scale runs, from **2026-08-25 to 2026-11-24**. The 100-node listing matches the lead's count of 3,141.

## 2. Regression issues inside the retained range

All 24 issues from the search were created between 2015-09-25 and 2025-08-19. **None was created inside 2026-08-25 to 2026-11-24, so none is kept.** The most recent one, #133600 "Regression in events POST latency at scale" (2025-08-19), is a year before the earliest retained run.

| # | Created | Closed | Title (abridged) |
|---|---|---|---|
| 133600 | 2025-08-19 | 2025-09-03 | Regression in events POST latency at scale |
| 131720 | 2025-05-12 | 2025-05-13 | Regression in memory usage of audit logging for large LIST responses |
| 115752 | 2023-02-14 | 2024-03-22 | Auto detection of DNS performance regression in performance tests at scale |
| 107033 | 2021-12-14 | 2021-12-15 | Regression in JSON logging throughput |
| 97685 | 2021-01-04 | 2021-01-08 | performance regression on ARM: 1.20 apiserver has high cpu usage |
| 86302 | 2019-12-16 | 2019-12-17 | Scheduler throughput regression |
| 86217 | 2019-12-12 | 2019-12-13 | GCE 1.14, 1.15 pod startup latency regression |
| 83016 | 2019-09-23 | 2019-09-23 | Regression of watch bookmarks |
| 83020 | 2019-09-23 | 2019-09-23 | [Failing Test] GCE 5K Performance - COS regression |
| 76579 | 2019-04-15 | 2019-05-31 | API call latency regression |
| 80212 | 2019-07-16 | 2019-07-31 | Performance regression(s) in ci-kubernetes-e2e-gci-gce-scalability |
| 55060 | 2017-11-03 | 2017-11-09 | Pod startup latency regression |
| 45512 | 2017-05-08 | 2017-05-11 | Regression in gce-scalability density test |
| 45216 | 2017-05-02 | 2017-05-26 | Upgrade to Go 1.8 resulted in significant performance regression |
| 42000 | 2017-02-23 | 2017-02-27 | Possible regression in pod-startup-time |
| 41013 | 2017-02-06 | 2017-02-07 | Performance regression in handling watches |
| 40291 | 2017-01-23 | 2017-02-16 | Investigate Kubemark regression caused by #39033 |
| 38610 | 2016-12-12 | 2017-01-27 | Performance regression |
| 22585 | 2016-03-05 | 2016-03-11 | v1.2.0-alpha8: performance regression |
| 16076 | 2015-10-21 | 2016-02-13 | Regression: identical writes to storage interface are not ignored |
| 14552 | 2015-09-25 | 2016-02-08 | API call latency regression |
| 14554 | 2015-09-25 | 2015-10-02 | Regression in performance of small clusters on GCE |
| 8119 | 2015-05-12 | 2015-07-21 | Large throughput performance regression |
| 7790 | 2015-05-05 | 2015-07-17 | Adding Red Flag Performance Regression in e2e tests |

Steps 2 and 3 of the plan (affected metric, claimed size, sampling 15 runs before and 15 during, at most 120 files) therefore have no input. No `APIResponsivenessPrometheus_*.json` file was fetched, so there are no before/during medians and no CV.

## 3. Closest in-window leads (not sampled, outside the plan's issue set)

A broader search (`label:sig/scalability`, created since 2026-08-01, no "regression" requirement) gives in-window reports that could be checked next. These were not sampled here because they are not among the 24 issues the plan named:

- #144371 "grpc-go>=1.77 causes decreased K8s>=1.36 watch throughput" (opened 2026-11-20). Likely to have a fix or pin, but the fix date is unknown, and it is only four days old, so there may be too few runs on either side.
- #142228 "API Server Write Throughput: Reduce Write Allocations" (opened 2026-09-18, closed 2026-10-27) and #142223 (same period). These are improvement work, not regressions; a before/after split at the close date would test whether the write-latency metrics improve against noise.
- #143229 "ci-kubernetes-e2e-ec2-scale-correctness-2000 has never passed" (closed 2026-10-27). A job-health issue, not a latency regression.
- #144231 "[Failing test] ci-kubernetes-e2e-ec2-scale-performance-5000 - pods DELETE p99 latency SLO violation" (opened 2026-11-17). Its job is in the AWS 5000 prefix, not the GCE 100 prefix, so it needs a separate listing.

## 4. Verdict

- As a real-data example of a documented regression with per-run telemetry: **not usable with the 24 issues as they stand.** All are at least a year older than the bucket's retained runs.
- A full version would need: (a) an older archive of these runs, if one is public (the older `kubernetes-jenkins` bucket returns 401/403 anonymously, see the GCS note); or (b) a 2026 regression in the retained window, such as #144371 or the ec2 DELETE p99 SLO violation (#144231), each needing its fix commit mapped to a run ID (the `repo-commit` in `started.json`) and a per-metric before/after split; (c) and ideally a multi-metric check on the 5000-node prefix, which has only 47 runs.
- The lead's noise figure (CV 0.8% to 15% on 30 runs of one commit) was not re-checked here.

Nothing was committed. Scratch files (listings, page JSON, issue search) are in `/tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/k8s_reg/`.
