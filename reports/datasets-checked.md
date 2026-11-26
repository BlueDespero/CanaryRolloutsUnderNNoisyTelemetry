# Datasets and sources already checked (26 Nov 2026), for a further search

## What we are looking for

Public, downloadable data from real software releases or changes. Best first:
1. **Canary data:** per-window error counts or latency for a canary next to its baseline,
   during real releases, labelled with which releases were bad (rolled back, reverted,
   incident).
2. **Deployment data:** real service telemetry around real deployments or config changes,
   with timestamps and labels for which changes caused problems.
3. **Benchmark data:** real per-commit performance series, with human labels saying which
   detected regressions were real and which were noise.

Synthetic, fault-injection or lab data is not wanted. Neither is data without labels for
bad versus good changes.

## Already used in tests

| Source | Use | Note |
|---|---|---|
| Wikimedia public Grafana (canary vs main 5xx, latency) | noise fit, healthy windows | no labelled bad releases in the canary phase |
| IBM data-centre incidents (multi-DC latency/errors) | test T2 | incidents, not releases |
| Firefox release crash data (crash-stats, product-details) | test T3 | 9 releases |
| GitLab.com canary alerts and incidents | test T4 | alert triage, no series |
| MongoDB CI change-point alerts (Zenodo 5138516) | test T5 | triage labels |
| Mozilla Perfherder alerts (talos, browsertime) | test T6 | real labelled before/after series |
| Mozilla Perfherder (build_metrics, awsy, devtools, mozperftest) | test T6b | real labelled before/after series |
| Firefox Nightly crash regressions (Bugzilla topcrash+regression, crash-stats) | test T7 | 13 cases; crash-stats keeps about 6 months |
| Rust compiler perf triage reports (rustc-perf) | test T8 | per-commit wall-time series, triage labels |
| .NET perf auto-filed issues (dotnet/perf-autofiling-issues) | noise-share row | labels only |
| Chromium perf alerts (chromeperf, 2024) | test T9 | not completed: 8 usable ignored alerts |
| Kubernetes 5000-node scale tests (GCS kubernetes-ci-logs) | illustration figure | one regression |
| Kayenta AI-judge benchmark (Zenodo 24021904, generator Zenodo 22553878) | test E2 | synthetic |

## Checked and not usable (reason)

- **Large cloud traces, no errors and no release labels:**
  - Alibaba cluster traces (v2018, v2021 microservices, v2022): also 25-61 GB
  - Google cluster traces (Borg 2011, 2019)
  - Microsoft Azure Public Dataset (VM, Functions 2019/2021, LLM)
  - Huawei cloud traces
  - Twitter cache traces
- **Fault-injection or lab benchmarks (synthetic):**
  - RCAEval RE1-RE3 (Zenodo 14504480), AnoMod, Nezha, Eadro, GAIA, LO2
  - OpenRCA, CCF AIOps 2022, AIOps 2018/2020, OpenStack-RCA-Bench, ChangeRCA
  - TrainTicket, Online Boutique and Sock Shop testbeds
  - Per-endpoint microservice anomaly set (Zenodo 24097673)
- **Production data that was never released:** Microsoft Gandalf (NSDI 2020), Google
  Canary Analysis Service, Meta safe deployment, SCWarn (bank), LinkedIn, Uber, Prime
  Video, Microsoft Safe Velocity.
- **Netflix:** Kayenta and Spinnaker docs, code and test fixtures (made-up series), Atlas
  and Spectator examples, Netflix tech blog. No real canary data.
- **Incident text or durations, no telemetry:**
  - Cloud Uptime Archive (Zenodo 14712442)
  - Cloud incident reports 2016-2024 (Zenodo 14010282)
  - the VOID
  - Statuspage JSON histories (GitHub, Atlassian, Cloudflare, Discord, Reddit, DigitalOcean, CircleCI, Netlify, OpenAI, npm)
- **Release labels without telemetry:**
  - Ubuntu SRU phased updates and Error Tracker
  - Fedora Bodhi karma
  - package yanks (PyPI, crates.io, npm)
  - revert rates in large OSS repos
  - ApacheJIT bug-inducing commits (Zenodo 5907847)
  - flaky-test logs (Zenodo 10531160)
- **Staged rollouts, no usable per-stage error series:**
  - Wikimedia weekly train: SAL, Phabricator and train-stats; 166 trains since 2023, 20.5% rolled back; per-group data is browser timings only, from Sep 2025
  - Wikimedia backports and SWAT
  - Firefox staged rollouts
  - mobile app staged rollouts (Google Play, App Store)
- **Noise only, no labels:**
  - ASOS A/B experiments (osf.io, 4.5 MB; its file hosts are blocked here)
  - CPython benchmarking-public
  - Kubernetes perf-dash
  - Mozilla change-point annotation set (Zenodo 20382322)
  - Firefox 133 crash lifecycle (Zenodo 23609896, 564 MB)
- **Regression and benchmark sets over 100 MB or unlabelled for noise:**
  - Jetty (12.8 GB), PcMiner (10 GB), RegMiner (up to 9.5 GB)
  - a 905 MB CI-benchmark set
  - Zenodo 18889836 (2.3 GB; GraalVM, MongoDB, SAP HANA change points)
- **Engineering blogs** (Netflix, GitHub, Cloudflare, Meta, Uber, LinkedIn, Slack,
  Shopify, Dropbox, Stripe, Spotify, Zalando and others): no released numbers on canary
  false alarms or healthy offsets.
- **Not yet reachable from here:**
  - (perf.rust-lang.org became T8; chromeperf.appspot.com became T9, which was not
    completed because only 8 ignored alerts had usable series; lnt.llvm.org and
    perf.skia.org: see below; perf.golang.org and speed.python.org: series only, no labels)
  - Lucene and Elasticsearch nightly benchmarks
  - ClickHouse public CI database (play.clickhouse.com)
  - GH Archive
  - OpenDev Zuul and openSUSE openQA

## Checked after the list went to Gemini (26 Nov)

- **Gemini's 22 leads:** `reports/data-search-2026-11-26-gemini-leads.md`.
- **Skia Perf (androidx, angle, webrtc, emscripten) and Bencher:**
  `reports/data-search-2026-11-26-skiaperf-bencher.md`. Not usable as a labelled test.
  - Skia Perf: only androidx has alerts (about 620 regressions in a year), and every one
    readable without login is "untriaged"; the triage labels need a Google login. ANGLE
    needs a login for everything.
  - Bencher: one public project (633 alerts); its statuses (active, dismissed, silenced)
    say nothing about real vs noise.
- **Gemini's second round** (LLVM LNT, WebKit perf, Grambow et al., Mooselab):
  `reports/data-search-2026-11-26-gemini-round2.md`. None usable: LNT has 28
  regressions in total, WebKit has 2 analysis tasks, and the two research packages have
  too few or circular labels.
- **Gemini's third round** (Go, .NET, Lucene, Elasticsearch, Mozilla Beta/Android data
  artifact, Tor, Socorro and others): `reports/data-search-2026-11-26-gemini-round3.md`.
  None usable. Mozilla Beta has 0 backed-out or fixed alerts and 11 invalid (its
  regressions are triaged on autoland), and Go has under 30 confirmed regressions with a
  series.

## Ideas not yet tried

- **Other projects whose public performance dashboards carry human regression triage**
  (marked real or noise, like Mozilla Perfherder): Chromium and Skia, V8, WebKit, LLVM,
  Go, Dart and Flutter, JetBrains, GraalVM, Android.
- **Public datasets of real canary or progressive-delivery runs** from open-source
  operators: CNCF projects running Flagger or Argo Rollouts with public Prometheus.
- **Research replication packages with real deployment metrics and labels:** ICSE, FSE,
  ASE, NSDI, SoCC and OSDI papers on safe deployment or change-induced incidents.
