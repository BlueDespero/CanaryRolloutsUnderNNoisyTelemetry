# Data search 2026-11-17: two GitHub leads

Both leads were opened on 2026-11-17 through a shallow, metadata-only git clone (github.com only). Neither contains canary-vs-baseline production telemetry. One gives a small labelled set of real performance series that is useful for healthy-noise and effect-size context.

## 1. SAP/performance-regression-data-set

**What it is.** Time series of performance measurements of one database product's internal test runs (not live user traffic). Each row is one measurement of one benchmark for one build (build number), ordered by time. Units are mostly ms and s (also TPS, counts, percent).
- `hana/small_2021`: 25 series, 117 to 2,462 rows each, 0.28 MB. Hand-labelled by the owners: type (Stable, Spike, High deviation, Build-dependent, regression) and the change point (the last index before a regression). Licence CC BY 4.0.
- `hana/large_2022`: 7,522 series, about half a year, 1.68 GB (not downloaded: over our 50 MB limit). Only a series id, unit and category are given. It has no change-point labels or regression labels.

**Fit to our needs.**
- (a) healthy noise: partial. Builds with several repeated runs give a run-to-run wobble for the same build. It is a test-rig measure, not canary-vs-baseline, and has no error counts. Latency-like series only.
- (b) share of bad releases: no. The 25 series were picked as 5 per class, so 5 of 25 (20%) regressions is a sampling choice, not a base rate. The large set has no labels.
- (c) replay of real bad releases: weak. 5 real labelled regressions as step sizes, but there is no traffic stage, so nothing to replay in the canary model.

**Numbers computed** (downloaded `data/sap_hana_small/`, gitignored; spread measured as coefficient of variation, CV = standard deviation / mean):
- 5 Stable series: CV of all measurements 0.8% to 1.7%; median within-build CV (repeats of the same build) 0.5% to 0.8%; standard deviation of the log ratio between consecutive builds 0.5% to 1.2%.
- 5 Spike series: consecutive-build log-ratio SD 1.7% to 7.7%.
- 10 High-deviation and Build-dependent series (no regression, noisy): within-build CV 3.4% to 22.8%, consecutive-build log-ratio SD 3.4% to 22%. So healthy builds can wobble by tens of percent in this product, the same order as our noisier scenarios.
- 5 regressions: median step after the change point +8.6%, +9.0%, +15.7%, +24.8%, +67.9%; the median step is 15.7%. Before the change, the CV of these series was 0.8% to 6.0%.

**Verdict.** Useful as a small real reference for how large healthy build-to-build wobble is versus real regression size (our log-latency noise and fault-size assumptions). Not a canary dataset and gives no base rate. The large set could give noise statistics by unit if we ever need more (download is 1.68 GB; skip unless asked).

## 2. mooselab/DevOpsDataCollection

**What it is.** A single `README.md` (14 KB), no data files and no licence file. It is an index of about 30 DevOps/AIOps datasets (cluster traces, logs, failure data, performance data) with one-line descriptions.

**Fit.** (a), (b), (c): none directly. No deployment, canary or release-label data inside.

**Leads worth noting from the index** (not opened; hosts outside the allowed list):
- IBM Cloud telemetry dataset for anomaly detection (zenodo.org/records/14062900): production cloud telemetry, may serve (a).
- ICPE 2022 Data Challenge (MongoDB performance results with change points, triage decisions and tickets): labelled regressions from production CI; may serve (b) and (c) in a CI sense.
- ICPE 2023 Data Challenge JMH (github.com/SEALABQualityGroup/icpe-data-challenge-jmh): 30 Java projects' microbenchmarks, run-to-run noise.
- NAB (github.com/numenta/NAB): 50+ labelled real time series for anomaly detection.
- Others are already logged or are logs and traces without versions.

**Verdict.** Not useful itself; no download. Its pointers are new candidates only (the ICPE 2022 set is the most relevant).
