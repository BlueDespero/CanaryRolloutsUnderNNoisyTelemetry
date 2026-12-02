# Zenodo sweep (2026-11-24)

Metadata only. No data file was downloaded. Zenodo's REST search (`/api/records`, `type=dataset`, quoted phrases, 25 results per page) was queried with curl. Records already in `reports/data-search-log.md` (by Zenodo id) were skipped: 13305663, 13947828, 14010282, 14062900, 14642238, 14712442, 15465568, 18311353, 18342898, 18937117, 20516735, 24097673, 3484801, 5138516, 7615394, 7876622.

## Best leads

**1. Zenodo 24021904: "Result data for: Can Large Language Model and Vision-Language Model Judges Enhance Automated Canary Analysis?"** (DOI 10.5281/zenodo.24021904, v1.1.1, published 2026-11-06)
- Contents: result artefacts of a paper on LLM judges for canary verdicts. It has a 180-scenario labelled fault-injection benchmark (nine fault families, seeded), a 45-scenario pilot and a five-seed sweep, plus the Mann-Whitney-based baseline and the scripts that regenerate its tables. The testbed is a Kayenta judge (Zenodo 22553878).
- Time resolution: not stated in the metadata. The scenarios are synthetic, so the data is not production telemetry. Verdicts are labelled good or bad by construction.
- Size: 200.4 MB (one zip, `kayenta-ai-canary-judge-results.zip`). Over the 100 MB limit, so not downloaded.
- Licence: CC BY 4.0.
- Verdict: **Candidate** (metadata only). Useful as a second, independent Kayenta-style canary benchmark with labelled outcomes, to compare against our tuned Kayenta-style baseline (B-series). Not usable for per-window noise calibration. Worth a look at the zip's per-scenario CSV layout when the project is allowed to fetch files over 100 MB.

**2. Zenodo 22553878: "Kayenta AI Canary Judge: a model-agnostic remote judge and benchmark for automated canary analysis"** (DOI 10.5281/zenodo.22553878, version 1.0.0, published 2026-09-06)
- Contents: software record. A zip (`kayenta-ai-canary-judge-v1.0.0.zip`) with the remote judge, a tuned statistical ensemble baseline, and the seeded nine-family fault-injection generator (180 labelled scenarios) with the scoring harness.
- Size: 0.3 MB. Licence: Apache-2.0.
- Verdict: **Candidate**. It is small and open, so it could be downloaded under the rules. The use would be to reuse the fault-family generator as an extra synthetic stress test beside our misspecification worlds (D28/D36). It holds no production telemetry, so it cannot calibrate noise. The record is not downloaded here; the next step is a download of this zip only (under 1 MB).

**3. Zenodo 18829344: JIT-Mozilla-Perf, a dataset for performance regression prediction** (DOI 10.5281/zenodo.18829344)
- Contents: curated Mozilla performance regression data from Treeherder alerts, Bugzilla culprit links and Mercurial autoland commits. The unit is the commit, not the time window. Mozilla's Besbes et al. dataset (14642238) is already logged and covers similar alert data.
- Size: 3,051 MB. Licence: CC BY 4.0.
- Verdict: **Dead end** for this project. It is commit-level, not per-window canary telemetry, and the size rules out a download. Mention only as overlap with the logged Mozilla source.

## Dead ends (metadata read, not usable)

- Zenodo 24298721, ICAN-Deploy runtime evidence (4.4 MB, AGPL-3.0). A robot canary deployment with policy and action traces, not web-service error or latency telemetry. Dead end.
- Zenodo 5014076, FlakeFlagger flaky test dataset (16,198 MB, CC BY 4.0). Test flakiness, unrelated to rollouts. Dead end.
- Zenodo 23178136, GAP-M governance-aligned post-deployment monitoring (5.8 MB, CC BY 4.0). Governance paper, no telemetry. Dead end.
- Zenodo 23726630, LLM clinical software systematic review data (0.9 MB). Unrelated. Dead end.
- Zenodo 17032490, CollectiveOS white paper (no data). Dead end.
- Zenodo 24038775, OWASP DSOMM activity reference (0.1 MB, GPL-3.0). Unrelated. Dead end.

## Query table

Hits are the `hits.total` returned by Zenodo, `type=dataset`. Every query was run once.

| # | Query | Hits | Promising records |
|---|---|---|---|
| 1 | "canary release" | 0 | none |
| 2 | "canary deployment" | 2 | 24298721 (dead end) |
| 3 | "progressive delivery" | 2 | 24021904 (lead 1), 17032490 (dead end) |
| 4 | "staged rollout" | 0 | none |
| 5 | "rollback deployment" | 0 | none (first pass) |
| 6 | "rollback deployment" | 0 | none (repeat) |
| 7 | "release engineering dataset" | 1 | 18829344 (dead end) |
| 8 | "performance regression dataset" | 0 | none |
| 9 | "change point performance alerts" | 0 | none |
| 10 | "microservice traces deployment" | 0 | none (retried after a timeout) |
| 11 | "AIOps dataset incident" | 0 | none |
| 12 | "software deployment failure" | 0 | none |
| 13 | "A/A test" | 0 | none |
| 14 | "online controlled experiments dataset" | 0 | none |
| 15 | "error rate time series web service" | 0 | none |
| 16 | "latency time series production" | 0 | none |
| 17 | "flaky test dataset" | 1 | 5014076 (dead end) |
| 18 | "post-deployment monitoring" | 2 | 23178136, 23726630 (dead ends) |
| 19 | "canary analysis" | 1 | 24021904 (lead 1) |
| 20 | "automated canary analysis" | 1 | 24021904 (lead 1) |
| 21 | "blue green deployment" | 0 | none |
| 22 | "change failure rate deployments" | 0 | none |
| 23 | "continuous deployment incidents" | 0 | none |
| 24 | "deployment regression detection" | 0 | none |
| 25 | "service latency anomaly detection benchmark" | 0 | none |
| 26 | "SRE incident postmortem dataset" | 0 | none |
| 27 | "bad release detection" | 0 | none |

Totals: 27 queries; 20 queries returned no hits, and the other 7 returned 1 to 2 hits each. Zenodo's search is sparse for these terms. Searches for `q=` with unquoted terms were not run.

## Notes

- Two queries (10 and 17) timed out once and were retried successfully.
- The Zenodo API answers for this session. No other host was contacted, and no proxy 403 occurred.
- Nothing was committed to git.
