# GCS performance-result buckets: search, 2026-11-24

Scope: public Google Cloud Storage buckets that hold open-source performance results, looking for (a) repeated runs of the same code (run-to-run noise) and (b) measurements around a known regression or revert. Only listings and a few sample files were opened (about 3 MB downloaded in total, scratch files under the session scratchpad `gcs/`). Nothing was executed.

## Leads, best first

### 1. Kubernetes scale and benchmark jobs in `kubernetes-ci-logs` (Candidate, strongest lead)

- **Bucket and prefixes.** Bucket `kubernetes-ci-logs`, listed with `https://storage.googleapis.com/storage/v1/b/kubernetes-ci-logs/o?prefix=...&delimiter=/`. Anonymous listing works here (the bucket is not the same as `kubernetes-jenkins`, see below).
  - `logs/ci-kubernetes-e2e-gce-scale-performance-100/` : 3,141 run directories.
  - `logs/ci-kubernetes-e2e-gce-scale-performance-5000/` : 47 runs.
  - `logs/ci-kubernetes-benchmark-write-throughput/` : 542 runs (plus `-max-scale`, `-500qps-10kpods-10kb`, `-idle-watchers`, and `ci-kubernetes-benchmark-list*`, `etcd-write-throughput*` variants).
  - `logs/ci-kubernetes-e2e-gci-gce-scalability-1-35/` : 181 runs (`-1-34` also exists).
  - `logs/periodic-kueue-test-scheduling-perf-main/` and related kueue perf jobs (not opened).
- **One run contents.** Each run directory has `started.json`, `prowjob.json`, `clone-log.txt`, and an `artifacts/` folder. The scale jobs also hold pprof profiles (CPU, memory, block; several MB to ~33 MB per run in the 5000 job, so these must be avoided).
- **Result file format.** `APIResponsivenessPrometheus_<scope>_<timestamp>.json`, about 50-80 KB. Top-level keys `version`, `dataItems`. Each item: `data` with `Perc50`, `Perc90`, `Perc99` (milliseconds), `unit`, and `labels` with `Verb`, `Resource`, `Scope` (cluster/namespace/resource), `Subresource`, `Count` (requests in the window), `SlowCount` (requests over the SLO). Other artifacts: `APIAvailability_*.json`, `GenericPrometheusQuery <name>_*.json` (etcd latency, Go scheduler latency, informer lag, etc.), `DnsLookupLatency_*.json`.
- **Sample numbers (scale-100 job, `load` scope, 30 most recent runs, all with the same `repo-commit`, see below).**

  | Verb, pods, scope resource | runs | median requests | p99 median (ms) | p99 range (ms) | mean, sd (ms) | CV |
  |---|---|---|---|---|---|---|
  | GET | 30 | 39,792 | 96.6 | 94.3 to 97.8 | 96.4, 0.8 | 0.8% |
  | DELETE | 30 | 10,114 | 109.1 | 96.7 to 157.5 | 115.2, 17.5 | 15.2% |
  | PATCH | 30 | 590 | 49.5 | 0 to 49.5 | 44.5, 15.1 | 34% (zeros are missing data, not latency) |
  | POST | 30 | 5,100 | 49.5 | 49.5 to 49.5 | 49.5, 0 | 0% |

  The p99 values sit on histogram bucket edges (49.5, 96.x, 109.x ms), so the true run-to-run variance is understated for the fast verbs and coarse. Raw values: `scratchpad/gcs/scale100_api.json`.
- **Same-code repeats.** All 30 sampled scale-100 runs record `repo-commit` = `43cbb94ee845ad387717fe851bf5f421b7284329` in `started.json`, and so do the sampled write-throughput run and the 5000 scale run checked. This is the closest thing to pure noise in this search. It rests on one metadata field and was not cross-checked against `clone-records.json`; treat it as a claim to verify.
- **Sample from the 5000-node job (one file, not a CV).** `APIResponsivenessPrometheus_load` 2026-11-23, LIST pods cluster scope: count 3,912, p50 23,325 ms, p99 29,866.5 ms, SlowCount 1.
- **Write-throughput job (weaker).** The PATCH pods resource row exists in only about a third of runs, with 24 to 147 requests per run; p99 of 98 to 280 ms. Too few requests for a stable percentile; not used for CV.
- **Run span.** Run IDs are time-ordered. The 30 sampled runs fall on 2026-11-23 and 2026-11-24. The first run's `started.json` returned 404, so the full span of the 3,141 runs is not established.
- **Known regressions.** GitHub search `repo:kubernetes/kubernetes is:issue label:sig/scalability regression in:title` returns 24 issues; examples with dates: #133600 "Regression in events POST latency at scale" (2025-08-19), #131720 "Regression in memory usage of audit logging for large LIST responses" (2025-05-12), #115752 "Auto detection of DNS performance regression in performance tests at scale" (2023-02-14), #83020 "[Failing Test] GCE 5K Performance - COS regression" (2019-09-23), #76579 "API call latency regression" (2019), #55060 "Pod startup latency regression" (2017-11-03). Each still needs its fix/revert commit SHA to place the before/after runs; not done. The first run timestamp gap means the 2019 to 2023 issues probably fall outside the listed runs.
- **Licence.** Public CI logs of the Kubernetes project. Project code is Apache-2.0; the licence of the log artifacts is not stated in what was read. Attribute the source.
- **Verdict: Candidate.** Use for (a) the scale-100 job's same-commit repeats, computing run-to-run CV of p99 per verb and resource (with the histogram caveat). For (b), match the 2025 regression issues to commit dates and compare the p99 run series before and after.

### 2. `kubernetes-jenkins` (the older Kubernetes GCS bucket) (Dead end here)

- Listing with the JSON API returns HTTP 401 (`storage.objects.list` denied for anonymous callers); the XML listing returns HTTP 403. The logs under `logs/ci-kubernetes-e2e-gce-scale-performance/` are therefore not reachable from this session. Use `kubernetes-ci-logs` above; it has the same job names.

### 3. `k8s-metrics` (Dead end for performance)

- Public, listable. Prefixes: `build-stats/`, `failures/`, `flakes/`, `flakes-daily/`, `job-flakes/`, `job-health/`, `job-health-weekly/`, `pr-consistency/`, `presubmit-health/`, `weekly-consistency/`. These are test pass/flake statistics, not latency or throughput. Useful only as a flake-rate proxy.

### 4. `istio-prow` (Dead end so far)

- Public listing works (HTTP 200), with prefixes such as `api-postsubmit/`. Only the listing was seen; no performance results were found in the first page. Not opened further.

### 5. Buckets probed and not found or refused

- `gvisor-prow`, `envoy-prow`, `golang-perf`, `android-perf-results`, `kubernetes-ci-logs-canary`, `k8s-infra-perf`: HTTP 404 (no such public bucket at these names).
- `go-perf`, `chromium-perf`: HTTP 401 (exists or not, not readable anonymously).
- Bucket names were guessed from memory; a 404 does not prove the project keeps no public results elsewhere.

## Not done

- Commit-to-run mapping for the known regressions (needs the fix SHA per issue and the run timestamps).
- Full run-count and date span for the 3,141 scale-100 runs (needs paging through every prefix; not run).
- Istio, Envoy, gVisor and Go perf results under other names (needs project docs, not checked this session).

## Summary for the iteration

- Strong lead: `kubernetes-ci-logs`, scale-100 job, 3,141 runs; 30 sampled runs share one commit, giving a run-to-run CV of 0.8% (GET p99) to 15% (DELETE p99) in quantized histogram data.
- Kind 1 (repeated same-code runs) and kind 2 (regression issues) are both available here; kind 4 is not, because the figures are latency percentiles, not per-request fault sizes.
