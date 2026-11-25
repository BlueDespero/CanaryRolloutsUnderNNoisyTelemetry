# Wide data search, 25 Nov 2026

Goal: real public data close to (a) canary vs baseline per-window counts with bad-release labels, (b) real telemetry around deployments with incident labels, (c) real perf series around commits with regression and noise labels. Excluded as already covered: Wikimedia Grafana, IBM incidents, Firefox crash rates, GitLab canary alerts, MongoDB change points, Rust and .NET perf triage, Kubernetes scale tests, Mozilla Perfherder and synthetic-benchmark provenance (another agent).

Bottom line: no new public dataset of type (a) exists in anything I could reach. Every dataset with deployment or change events AND telemetry is injected-fault (synthetic) or private. The best new real material is a label-noise dataset (Mozilla engineers annotating real perf series), a real A/B-test dataset (ASOS, one blocked host away), and several real change-labelled corpora with no telemetry. Searches were run with web search plus curl against Zenodo's API, the GitHub search API, Statuspage JSON and several hosts.

## Ranked leads

| Rank | Lead | Real? | Labelled? | Size / licence | Reachable | Closest to |
|---|---|---|---|---|---|---|
| 1 | ASOS Digital Experiments Dataset (78 real online A/B tests, daily checkpoints, 2-5 variants, 4 metrics) | real | no bad-release labels; experiment outcomes | 4.5 MB, CC-BY 4.0 | metadata yes (osf.io); files NO (files.de-1.osf.io and api.osf.io refused) | (a) in form (arm-vs-arm counts over time); noise scale only |
| 2 | Mozilla annotation experiment, Zenodo 20382322: 350 real perf series, 975 annotation tasks, 6,397 change-point annotations by 11 engineers | real | yes, human labels (mean, variance, both) | 3.4 MB, CC-BY 4.0 | yes, downloaded | (c): how much humans disagree on what a change is (label noise) |
| 3 | Mozilla Firefox 133.0 post-release crash lifecycle, Zenodo 23609896: 4,077 crash signatures, 603,395 reports, 90 days | real | signature clusters, no good/bad release label | 563.7 MB, CC-BY 4.0 | yes (not downloaded, over 100 MB) | (b): one release's crash arrival curve; Firefox already covered |
| 4 | Flaky and true failure logs, Zenodo 10531160: 230,439 failure messages from 22 Java projects, flaky vs true | real | yes (flaky = noise, true = real bug) | about 1.6 GB in 22 tarballs (individual files 0.1-625 MB), CC-BY 4.0 | yes | (c) labels for noise vs signal in CI, not telemetry |
| 5 | ApacheJIT, Zenodo 5907847: 106,674 commits in 14 Apache projects, 28,239 bug-inducing | real | yes (bug-inducing commit) | 82.8 MB, CC-BY 4.0 | yes | (b)/(c) base rate of bad changes, about 26% of commits (SZZ-labelled, noisy) |
| 6 | Cloud incident reports 2016-2024, Zenodo 14010282: AWS 774, Azure 127, GCP reports, part hand-labelled | real | partly (150 AWS, 95 Azure labelled) | 5.8 MB, CC-BY 4.0 | yes | (b): share of incidents caused by changes; text only |
| 7 | Statuspage incident feeds (GitHub, CircleCI, Atlassian, Discord, DigitalOcean, Reddit, npm, OpenAI) | real | no, text only | 36-340 KB each, no licence stated | yes (last 50 incidents each) | (b) weak: time from incident start to rollback-worded fix |
| 8 | Ubuntu Error Tracker daily crash rate per release | real | no | JSON API, no licence stated | yes | (b) weak: release-level, not per update |
| 9 | Injected-fault microservice sets (LO2/LO2v2, AnoMod, RCAEval, Nezha, GAIA, CCF AIOps 2022, ChangeRCA) | synthetic faults | yes | 0.1 MB to 70 GB | mostly yes | none: faults are injected, not releases |

## Details

### 1. ASOS Digital Experiments Dataset (blocked, high value)
- The datasets paper says: "dataset contains multiple (78), real experiments, with two to five variants in each experiment and four decision metrics", with "daily or 12-hourly checkpoints of the metric values cumulative from the start" (https://arxiv.org/pdf/2111.10198). Project page https://osf.io/64jsb/ (datasheet https://osf.io/vyuce). The legacy endpoint https://osf.io/api/v1/project/64jsb/ answers and says: public, CC-BY 4.0, 4.5 MB, storage in Frankfurt, waterbutler host `https://files.de-1.osf.io`.
- The file listing needs `files.de-1.osf.io` (HTTP 403 from the egress proxy) or `api.osf.io` (refused). Unblock: allow `files.de-1.osf.io` and `api.osf.io`. Correction to the blocked-hosts list: `osf.io` itself is now reachable, but only the HTML shell and the v1 project metadata, not files.
- Caveats from the paper's commentary: experiments are not representative of the business; some have sample-ratio mismatch. No bad-release labels. Use: arm-difference spread at each checkpoint as a real noise scale for D54/D58, and peeking behaviour over days.

### 2. Mozilla change-point annotation experiment (downloaded and counted)
- https://zenodo.org/records/20382322, "Exploring Statistical Change Point Detection Techniques for Performance Anomaly Detection at Mozilla" (CC-BY 4.0, 3.4 MB). Counted from the files: `tasks_anonymized.csv` 975 tasks over 174 series, `annotations_anonymized.csv` 6,397 annotations by 11 annotators (mean 4,468, mean_variance 1,313, variance 577, 39 blank), `timeseries.zip` holds 350 series.
- This is perf-alert territory (Perfherder is another agent's job), so treat as a cross-reference. The new angle is that several engineers labelled the same series, so disagreement between annotators measures how noisy "ground truth" labels are for change detection. Not tested for how many tasks have two or more annotators.

### 3. Firefox 133.0 crash lifecycles (over 100 MB)
- https://zenodo.org/records/23609896 (CC-BY 4.0): 4,077 signatures, 603,395 reports from Firefox 133.0 over 90 days after release. "Replication Package.zip" is 563.66 MB, not downloaded. Could give a real hours-after-release arrival curve for a single healthy release (how quickly crash signatures appear, which bears on how long to hold at a stage). Firefox crash rates were covered already (T3), so only worth it if the user approves the size.

### 4. Flaky vs true failure logs
- https://zenodo.org/records/10531160: 498 flaky tests from 22 Java projects, 230,439 failure messages (flaky and not). Per-project tarballs range 0.11 MB to 625 MB (activiti 625 MB, okhttp 161 MB, wildfly 114 MB); about 25 of them are under 30 MB. Real, labelled noise vs real failures, but it is log text, so it only informs the rate of false alarms in CI, comparable to the MongoDB and Rust numbers already collected.

### 5. ApacheJIT
- https://zenodo.org/records/5907847. From the dataset's paper: 106,674 commits, 28,239 bug-inducing (26.5%), 78,435 clean, 14 Apache projects (SZZ-style labels, so noisy; test sets are the last three years). Gives a commit-level base rate of "bad change" far above the 0.4-0.8% per-change figures in the 24 Nov table, since it counts any later fix, not an outage. Useful only as the upper end of the P(bad) range, with that caveat.

### 6. Cloud incident reports
- https://zenodo.org/records/14010282 (AWS 774, Azure 127 reports; folders raw/clean/sampled/labelled). Text only. A related set, https://zenodo.org/records/14018219, has 8 LLM service status histories (OpenAI, Anthropic, Character.AI) to August 2024, 0.25 MB. Both are real, but neither has telemetry; they could back up the "share of incidents caused by a change" row (GitLab 46.6%), not the telemetry model.

### 7. Statuspage JSON feeds (computed here)
Each feed returns only the 50 most recent incidents, so these are small samples. Counting updates that mention deploy, release, change, config, rollback or revert:

| Service | Incidents | Span | Mention change/deploy words | Mention rollback/revert | Median minutes to resolve |
|---|---|---|---|---|---|
| GitHub | 50 | 5 Oct to 25 Nov 2026 | 11 | 2 | 64 (45 for rollback ones) |
| CircleCI | 50 | 10 Jun to 24 Nov 2026 | 10 | 1 | 83 |
| DigitalOcean | 50 | 8 May to 19 Nov 2026 | 6 | 1 | 166 |
| Discord | 50 | 28 Feb to 16 Nov 2026 | 3 | 1 | 58 |
| Atlassian | 34 | 2019 to Mar 2025 | 3 | 2 | 124 |
| Reddit | 50 | Jul 2024 to Nov 2026 | 2 | 0 | 67 |
| npm | 50 | Jun 2024 to Nov 2026 | 0 | 0 | 109 |
| OpenAI | 25 | 27 Oct to 25 Nov 2026 | 0 | 0 | 116 |

Example URL pattern: https://www.githubstatus.com/api/v2/incidents.json. A word match is not a cause label, and counts are tiny. Rollback-worded incidents resolved in about 45-85 minutes, which is a rough real "time to roll back" scale (n = 1-2 per service, anecdotal).

### 8. Ubuntu Error Tracker
- https://errors.ubuntu.com/api/1.0/average-crashes/?format=json&release=Ubuntu%2024.04&days=30 returns about 339 daily points (average crashes per system, about 0.09 for 24.04 in this pull). Package-level endpoints I tried (`package-version-new-buckets`, `versions`) answered "could not be processed". Release-level only, no update labels, so it cannot test canary decisions.

### 9. Injected-fault AIOps data (all synthetic faults)
- ChangeRCA (FSE 2024) code at https://github.com/IntelligentDDS/ChangeRCA (data is OnlineBoutique, with injected faulty changes; 51 cases in the README run). GitHub contents API for it refused here.
- GAIA/MicroSS (https://github.com/CloudWise-OpenSource/GAIA-DataSet): "simulate the anomalies" on a business simulation system; anomaly injections recorded.
- CCF AIOps 2022 set (https://github.com/bbyldebb/Aiops-Dataset, data on mega.nz): e-commerce simulation, 46 instances, failures "derived from real system failures and replayed", labelled with root cause. Closest to real, still replay.
- LO2/LO2v2 (https://zenodo.org/records/18937117, 69.96 GB, too big), AnoMod (https://zenodo.org/records/18342898), RCAEval (5.2 GB), OpenStack-RCA-Bench (29 MB, https://zenodo.org/records/20136820), Zenodo 22942816 (7.8 GB) and 24097673 (12.4 GB): injected faults on benchmark apps.
- Nothing here has "release X was bad and was rolled back" labels, so these only exercise fault detection, not the progress/hold/rollback decision with a real prior.

## Dead ends

- Gandalf, SCWarn, the bank change-risk study (arXiv 2604.13462, one year of 175k tickets), Prime Video diff-aware deployment risk (arXiv 2607.06766, private production set plus public ApacheJIT) and Microsoft "Safe Velocity" (ICSE-SEIP 2019, hundreds of real controlled rollouts): data private; no public release found. I could not read Safe Velocity's data section (the PDF fetched as binary; saved by the tool at /root/.claude/projects/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/tool-results/webfetch-1795646595528-awe3ci.pdf, not yet parsed).
- Tsinghua NetMan AIOps sets (KPI anomaly 2018, multidimensional localisation 2019, AIOps 2020): KPI and traces with injected or business failures, no change events. The 2020 stage-two data is listed "Not Available".
- Zenodo keyword searches for canary, rollback, change failure, progressive delivery, Argo Rollouts, Flagger, feature flag, staged rollout and crash rate: hits were prose papers, simulation outputs (e.g. https://zenodo.org/records/17309883 is a 1 MB paper PDF on blue-green vs canary on a test cluster; https://zenodo.org/records/21747268 is simulation) or unrelated (Canary Islands, slab rollback).
- Large perf/regression sets, all over 100 MB and unlabelled for noise, so not downloaded: Jetty performance-change dataset (https://zenodo.org/records/6321211, 12.8 GB), PcMiner (https://zenodo.org/records/11523322, 10 GB), RegMiner (2 to 9.5 GB), "Including Performance Benchmarks into CI" (https://zenodo.org/records/11409, 905 MB), AMBER JMH (96 MB).
- GitHub repo search (api.github.com search endpoint works; per-repo API calls are refused in this session): queries for canary, rollback, change-incident and AIOps datasets found only the repos listed above.
- Public Grafana dashboards: no public instance with deploy annotations found beyond Wikimedia and GitLab (both covered). playground.demo.grafana.com, snapshots.raintank.io and demo.promlabs.com are blocked, and the last is synthetic anyway.
- Chrome release crash rates: Chromium docs describe Crashpad/UMA only; no public per-channel numbers found.
- Debian testing migration (britney/autopkgtest gating with flaky tags) would be a real staged-promotion gate, but ci.debian.net, release.debian.org, snapshot, tracker and qa hosts are blocked. Ubuntu's autopkgtest site (https://autopkgtest.ubuntu.com/) and NixOS Hydra (https://hydra.nixos.org/) respond but I found no machine-readable history in the time (Hydra's JSON evals returned empty).

## Blocked hosts seen in this search (all HTTP 403 from the proxy or DNS refusal)

arxiv.org via WebFetch only (curl works for arxiv.org/abs and /pdf), export.arxiv.org, huggingface.co, kaggle.com, figshare.com, data.mendeley.com, dataverse.harvard.edu, github.com web pages (403), api.github.com per-repo calls (403), api.osf.io, files.de-1.osf.io, www.usenix.org, data.gharchive.org, play.clickhouse.com (ClickHouse public CI database), zuul.opendev.org, openqa.opensuse.org, status.cloud.google.com, status.azure.com, ci.debian.net and other Debian hosts, people.canonical.com, crater.rust-lang.org, crater-reports.s3.amazonaws.com, elasticsearch-benchmarks.elastic.co, home.apache.org (Lucene nightly benchmarks), speed.pypy.org, perf.golang.org, analytics.home-assistant.io, collector/metrics.torproject.org, status.openstreetmap.org, letsencrypt.org/stats, monitor.archive.org, dl.acm.org, ieeexplore.ieee.org, semantic scholar, crossref, openalex, doi.org, Google search, status.docker.com, status.twilio.com, status.hashicorp.com, vercel-status.com, status.fastly.com, status.datadoghq.com (403).

Hosts worth asking for if the user is at a computer, by likely value:
1. `files.de-1.osf.io`, `api.osf.io` (ASOS, 4.5 MB).
2. `play.clickhouse.com` (public ClickHouse CI test-results and performance-test database: real per-commit pass/fail and perf changes, flaky labels; could not be checked).
3. `home.apache.org` (Lucene nightly benchmarks keep a list of annotated real regressions and fixes on long series) and `elasticsearch-benchmarks.elastic.co` (same idea). Unverified: I could not open either.
4. `data.gharchive.org` (GitHub Archive: DeploymentEvent and DeploymentStatusEvent give real deployment outcomes; hourly files are about 100 MB, so would need sampling).
5. `zuul.opendev.org`, `openqa.opensuse.org` (per-change CI results with recheck history).

## Reachable and useful for later

zenodo.org (API search works with curl), arxiv.org (curl only), osf.io (project metadata), pypi.org, bodhi.fedoraproject.org, api.launchpad.net, errors.ubuntu.com, crash-stats.mozilla.org, raw.githubusercontent.com, storage.googleapis.com (bucket paths), several Statuspage hosts.
