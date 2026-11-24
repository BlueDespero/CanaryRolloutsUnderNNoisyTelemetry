# Data search: CI and release-gate records (2026-11-24)

Goal: (a) how often a gate's alarm is noise rather than a real defect; (b) per-stage records of a change promoted or rejected, later labelled good or bad. Best leads first. Sources already in `reports/data-search-log.md` were skipped.

## Reachability this session

| Host | Result |
|---|---|
| storage.googleapis.com (k8s-triage bucket, public JSON) | 200, reachable |
| zenodo.org (API and files) | 200, reachable |
| api.github.com | 403 (not used) |
| treeherder.mozilla.org | CONNECT tunnel 403 (blocked this session; the 2026-11-13 log says it returned 200 then) |
| sippy.dptools.openshift.org | CONNECT tunnel 403, blocked |
| mirror.openshift.com | not reachable (000) |
| testgrid.k8s.io, prow.k8s.io | CONNECT tunnel 403, blocked |
| ci.chromium.org, amp.dev | CONNECT tunnel 403, blocked |
| export.arxiv.org | does not resolve; arxiv.org not re-tested for this round |

Do not work around these blocks.

## Leads

### 1. Kubernetes CI failure-triage data (Usable, noise proxy only)

- Link: `https://storage.googleapis.com/k8s-triage/failure_data.json` (public GCS, the data behind the public triage page `storage.googleapis.com/k8s-triage/index.html`).
- Downloaded: `failure_data.json` (gzip-encoded, 6.58 MB, stored under the scratchpad at `/tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/ci/`, not in the repo).
- Content: `builds` (296,824 job runs, 5,189 jobs, 2026-11-10 to 2026-11-24) with `result` (SUCCESS, FAILURE, ABORTED, error, etc.), `started`, `elapsed`, and `pr` (non-empty for 173,265 presubmit runs), plus `clustered` (1,475 failure clusters, each listing the tests and jobs it appears in). The bucket also has `history/YYYYMMDD.json` daily files from 2017 onwards (about 1.4 to 1.8 MB each, not downloaded beyond the listing).
- What is labelled: run outcome only. No noise or flake label. A cluster is a group of similar error texts, not a judgement that it is noise.
- Counts (query: finished runs with result in SUCCESS/FAILURE/failure, all jobs, run on 2026-11-24):
  - FAILURE share of finished runs: 5.1%.
  - Periodic (no PR) jobs: 4,990 failed runs; the next run of the same job passed in 49.5% of cases.
  - Presubmit (PR) jobs: 8,462 failed runs; the next run of the same job passed in 60.2%.
- Caveat: these pass-after-fail rates are only a loose flake proxy. The next run usually has different code (especially PR runs, where the next run is often another PR), so a pass does not prove the failure was noise. Not a gate-noise share.
- Gate mapping: per-run outcomes for a CI system with many jobs. Could give a base rate for alarm frequency, not a labelled noise share. No promote or reject record per stage.
- Licence: not stated in the bucket; the data is intentionally public. Treat as public, cite the source.
- Verdict: **Usable** for alarm base rates; **Candidate** for a noise share if a rerun-based label is found.

### 2. Zenodo 10531160: "Flaky and True Failures Logs" (Candidate)

- Link: `https://zenodo.org/records/10531160` (companion to "230,439 Test Failures Later: An Empirical Evaluation of Flaky Failure Classifiers", record date 2024-01-19), CC BY 4.0.
- Content: per-project archives (JUnit/PIT logs and a per-failure CSV). Each CSV row is one test failure with a `FailureStatus` label. Labels seen: `FLAKY` and `KILLED`.
- Downloaded (under 5 MB each, scratchpad only): apache-commons-exec, elasticjob-elastic-job-lite, ninjaframework-ninja, doanduyhai-Achilles, kevinsawicki-http-request.
- Counts (raw CSV rows, not deduplicated, five projects): FLAKY 3,766; KILLED 831. Flaky share about 82%. Per project: commons-exec 34 / 59; Achilles 121 / 154; elastic-job 7 / 111; http-request 3,501 / 387; ninja 503 / 120 (FLAKY / KILLED).
- Caveats: (1) the meaning of `KILLED` is not verified here; it is likely the "true failure" class (a failure that detects a mutant), but this must be checked in the paper before use. (2) Rows repeat per failure occurrence; one project (http-request) dominates. (3) Labels are from reruns on a single test suite, not from a release gate.
- Gate mapping: test-level noise labels. Gives a labelled noise share for test failures, which is the closest public thing to "is this alarm noise". No promote or reject record.
- Verdict: **Candidate**. Next step if wanted: read the paper's label definitions and deduplicate by test and failure ID.
- Other Zenodo records seen in the search (not downloaded): 5014076 (FlakeFlagger flaky-test dataset, CC BY 4.0, 175 MB file, too large); 13912487 (retry and smart-selection study, CC BY 4.0, 0.3 MB); 10639030 (regression-test history for flaky-test research, 534 MB, over the limit).

### 3. Blocked sources (Dead end this session)

- OpenShift release controller and Sippy: blocked (sippy 403, mirror not reachable). The release-controller JSON was not tested.
- Mozilla Treeherder (intermittent vs fixed-by-commit labels; backout records): blocked this session. The 2026-11-13 log says it was reachable, so retry in a later session.
- Kubernetes TestGrid and Prow: blocked.
- Chromium LUCI and the culprit finder: blocked. Chromium sheriff docs were already logged (process only).

## Summary for the project

- Best lead for alarm noise: Zenodo 10531160 (labelled FLAKY vs other, about 82% flaky in the five sampled projects, after checking what KILLED means).
- Best lead for alarm base rate: Kubernetes triage `failure_data.json` (296,824 runs, 5.1% failed, reachable).
- No public per-stage promote or reject record with a later good or bad label was found. Treeherder and OpenShift would be the candidates, but both are blocked here.
