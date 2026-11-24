# Data search, 24 Nov 2026: numbers usable in the paper

One row per checked number, grouped by the model assumption it bears on. All
are post hoc except T5. "Re-checked" means the coordinator re-ran the count or
re-read the source. Details and caveats are in the linked reports. This is a
table of facts, not paper text.

## How often automated alarms on a change are noise (the cost of a wrong rollback, D9)

| Source | Measure | Value | 95% interval | Re-checked | Report |
|---|---|---|---|---|---|
| MongoDB CI change points (T5, pre-registered) | false_positive / triaged | 55.3% | 46.6–65.6% (cluster bootstrap) | own script | results/t5_mongodb/findings.md |
| GitLab.com canary alerts (T4) | not change-caused | 27–67% | range | earlier | results/iter5_findings.md |
| Rust compiler perf triage, 2025 | noise / judged | 33.0% | 24.9–42.3% (Wilson); 28–43% range | interval | data-search-2026-11-24-rustc-triage-labels.md |
| .NET perf auto-filed issues | Noise label / closed | 25.7% (3,037 of 11,830) | — | counts | data-search-2026-11-24-perf-triage.md |
| Mozilla perf-alert bugs, 2025 (second stage) | INVALID+WORKSFORME / resolved | 9.6% (about 14% with noise-like WONTFIX) | 7.8–11.7% | counts | data-search-2026-11-24-mozilla-perf-bugs.md |
| Fedora updates, 2025: negative karma | -1 naming a real defect (sample 50) | 74% real, so about 26% false alarm | 60–84% | status counts | data-search-2026-11-24-fedora-bodhi.md |

## How often a release or change is bad (prior P(bad) = 5%, D54)

| Source | Unit | Value | Re-checked | Report |
|---|---|---|---|---|
| Ubuntu stable updates (phased rollout), 2023–25 | regression-update bugs per 100 source publications | 0.38 (0.33–0.45) | no | data-search-2026-11-24-ubuntu-sru-rate.md |
| Fedora updates 2025 | unpushed share | 0.58% (0.52–0.65%) | yes | data-search-2026-11-24-fedora-bodhi.md |
| Ten large OSS projects, 2025 | merged PRs titled "revert" | 0.77% per change (0.46–1.42%) | no | data-search-2026-11-24-revert-rates.md |
| PyPI / crates.io / npm, top packages | yanked or deprecated versions | 0.86% / 6.4% / 5.9% | no | data-search-2026-11-24-yanked-releases.md |
| GitLab.com incidents with a root-cause label | change-caused | 46.6% (912 of 1,957) | yes | data-search-2026-11-24-change-incidents.md |
| Wikimedia weekly trains, 2016–Nov 2023 (staged group0→group2) | trains with at least one rollback (about 300 patches each) | 49% (163 of 330); 39.5% in 2023 | yes | data-search-2026-11-24-wikimedia-train-rollbacks.md |

All of these are per package update or per change. A service release bundles many
changes, so per-release rates are higher. 5% is within the range but not measured.

## Telemetry noise and effect sizes (D54, D58, D18)

| Source | Measure | Value | Re-checked | Report |
|---|---|---|---|---|
| Identical cloud instances (Leitner and Cito 2016) | between-instance spread, CPU-bound | 0.1–0.2% (modern EC2), 3–19% (older or mixed CPU), Java 5–10% | table re-read | data-search-2026-11-24-instance-variability.md |
| CPython benchmarking-public | between-commit SD per benchmark | median 1.15%; A/A pairs 1.0–1.6% | no | data-search-2026-11-24-cpython-bench.md |
| Kubernetes 100-node scale test | run-to-run p99 CV, same commit | 0.8% (pod GET) to 15% (pod DELETE) | no | data-search-2026-11-24-gcs-perf.md |
| Mozilla CI regression alerts | magnitude | median +10%, 90th percentile +59% | no | data-search-2026-11-24-effect-sizes.md |
| Error-count wobble s = 0.46 | no literature value; Wikimedia implies 0.5–0.6 | — | conversion | data-search-2026-11-24-error-overdispersion.md |

## Real bad changes with public before/after measurements (illustrations)

| Change | Metric | Before → after | Size vs noise | Re-checked | Report |
|---|---|---|---|---|---|
| Kubernetes #144231 (13 Nov 2026), 5000-node EC2 test | pods DELETE latency, load phase | p50 89 → 922 ms; p99 739 → 3,049 ms (medians of 25 and 7 runs) | 3.0 SD (p99) | two runs | data-search-2026-11-24-k8s-recent-regressions.md |
| CPython #132952 (Mar 2025) | python_startup_no_site | 7.07 → 8.19 ms (+16%) | about 20 SD | means | data-search-2026-11-24-cpython-bench.md |

## Checks on our own tests

| Finding | Effect | Report |
|---|---|---|
| 4 of T3's 8 "good" Firefox releases (153.0, 154.0, 155.0, 158.0) were held at 25% | T3's good set is not clean; user decision pending | data-search-2026-11-24-firefox-labels.md |
| Practitioner Flagger threshold median 5 vs our documented-default 10 | defaults row is lenient; user decision pending | data-search-2026-11-24-canary-configs.md |

## Still blocked (one approval when the user is at a computer)

See data-search-blocked-hosts.md: Google SRE and CAS texts, Chromium perf alerts,
ASOS A/B data, a 200 MB labelled canary benchmark, a 2.3 GB labelled series package,
Treeherder, OpenShift and IODA.
