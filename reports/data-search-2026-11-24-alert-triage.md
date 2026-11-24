# Data search: public alert datasets with triage labels (2026-11-24)

Scope: public datasets of automated performance, canary or deployment alerts with human triage labels (real regression vs noise). Web search and reading only; nothing downloaded; no contact with anyone. Leads already in `reports/data-search-log.md` were not repeated except where they are re-checked for labels.

## New leads

- **Chromium perf dashboard (chromeperf) sheriffing** — https://chromium.googlesource.com/chromium/src/+/refs/heads/main/docs/speed/perf_regression_sheriffing.md
  - Contains: process docs. Sheriffs mark alerts "Invalid" (e.g. when the reference build moved at the same time) and file bugs; bisects run automatically per bug.
  - Labels: triage states exist in the dashboard, but no public dump was found.
  - Size/licence: docs under the Chromium licence; no data.
  - Use: would give a share of alerts that were invalid, but only if an anomalies export exists. Public `/api/alerts` code references exist (catapult `benchmark_health_report/dashboard_api.py`, chromium `tools/perf/core/services/dashboard_service.py`), but no documented open-data endpoint for triage state. Verdict: candidate for a small API pull; needs a check of the Catapult API README and Skia `API.md` (not opened).

- **Chromeperf / Skia Perf anomaly API** — https://skia.googlesource.com/buildbot/+/main/perf/
  - Same host as above. Anomaly lists with paging cursors; no documented triage-state filter. Verdict: not yet usable without a documented endpoint.

- **ICPE 2022 data challenge triage papers (Bauer et al.; Chen, Hu, Yu)** — https://research.spec.org/icpe_proceedings/2022/companion/p29.pdf, https://research.spec.org/icpe_proceedings/2022/companion/p33.pdf, https://par.nsf.gov/servlets/purl/10354070
  - Contains: MongoDB change points with triage decisions, classified by random forest. The Bauer paper names a GitHub repo `DescartesResearch/ICPE_DATA_CHALLENGE22` as its replication package (not opened).
  - Labels: pre-labelled triage decisions (true/false change point).
  - Size/licence: MongoDB dataset is the one already in the log (Zenodo 5138516, 3.07 GB); the GitHub repo size and licence unknown.
  - Use: the same labelled data as the existing lead; the replication repo could give a precise "share of change-point alerts that were noise" with a stated labelling rule. Verdict: check the repo's size and licence before any download.

- **Pinterest deployment validation talk (InfoQ)** — https://www.infoq.com/presentations/pinterest-deployment-validation-degradation/
  - Engineers label each flagged canary as a real problem or a false positive. No rates reported in the search snippet.
  - Access: www.infoq.com does not resolve from this session (ENOTFOUND); the talk was not read. Needs the host allowed.
  - Verdict: qualitative only per snippet; low priority.

- **Go perf dashboard and perf-regression issue label** — https://go.googlesource.com/wiki/+/HEAD/PerfDashboard.md, https://go.dev/wiki/PerformanceMonitoring
  - Contains: the regression view ranks benchmarks by change. The wiki says the dashboard is unmaintained and not active.
  - Labels: none found. Searching golang/go issues by the `perf-regression` label could give issue outcomes; the label was not verified.
  - Verdict: dead end for curated labels; a live issue query is a possible later step (not done).

- **Evaluating Change Point Detection Methods for Software Performance Regression Analysis (arXiv 2610.09023)** — https://arxiv.org/pdf/2610.09023
  - Seen in search snippet only. Likely benchmarks CPD methods on labelled performance series; data availability unknown.
  - Verdict: candidate; check its data-availability section.

- **Hunter (DataStax, change point detection for regressions; arXiv 2301.03034)** — https://arxiv.org/pdf/2301.03034
  - Seen in search snippet only. Describes a CI regression pipeline with human-confirmed change points; no dataset release seen.
  - Verdict: candidate; check for a data release.

## Dead ends (this round)

- Netflix, Spotify and Meta published alert precision or false-positive rates for canary analysis: none found. Kayenta and LaunchDarkly describe too many metrics causing false failures, with no rates.
- A public Zenodo or Figshare dataset of performance regressions with human false-alarm labels, beyond the Mozilla and MongoDB sets already logged: none found.
- ICPE 2023 or 2024 data challenges: none found in search; only the 2022 MongoDB track and the 2025 Mozilla artifact.
- Chromeperf open triage-state export: no documented public endpoint.

## Already known (re-confirmed)

- Mozilla performance time series and alerts (Zenodo 14642238 / 15465568, CC BY 4.0), 17,989 alerts with validation: the log already holds this. The search did not show whether dismissed alerts are marked as false positives; the record page or paper data description would settle that.

## Best 3 leads

1. Mozilla Zenodo 15465568 alerts (already in use): human-validated alerts, 18.1% of triaged groups noise; CI data, not production.
2. MongoDB ICPE 2022 replication repo (`DescartesResearch/ICPE_DATA_CHALLENGE22`): labelled change-point triage with a published classifier; check size and licence first.
3. Chromeperf anomaly export (Chromium): would have invalid-alert labels at scale, but no documented open endpoint yet; check the Catapult API README and Skia API.md.
