# Telemetry Data and Observation Modelling for a Canary-Rollout POMDP

Scope: public datasets for calibrating healthy and faulty service telemetry (error counts, latency, CPU/memory), the evidence on parametric observation models, how to make the canary stage amplify the fault signal, confounders, discretising observations for offline solvers, fitting tools, and a minimum-viable calibration plan. Research done on 2026-11-11.

Labelling convention: anything marked **[own analysis]** was computed in this session from a public file whose URL is given, so it can be reproduced. Anything marked **[modelling suggestion]** is my own proposal, not an empirical finding. The Inferences sections hold reasoning, not sourced facts.

---

## 1. Which public datasets contain realistic service telemetry, and how suitable is each for fitting healthy-vs-faulty observation distributions?

### Takeaway
No public dataset contains real production canary-vs-baseline telemetry with labelled bad releases. The best pragmatic pair is:
- **RCAEval** (MIT, about 3.4 GB on Hugging Face; Online Boutique, Sock Shop and Train Ticket). It has 1-second per-service CPU, memory, load, latency and error series, a recorded fault-injection timestamp, 11 fault types, and 90 code-level fault cases (RE3). Use it for healthy-vs-faulty shapes and effect sizes.
- **One production trace for healthy background noise and seasonality.** Choose by need:
  - **Alibaba microservices v2022:** 13 days, 60-second mean response time and call rate per container. It has no error codes.
  - **WorldCup98 HTTP logs:** 1.35 billion requests with HTTP status codes but no latency. Use it for diurnal traffic and baseline error rates.
  - **Azure Functions 2021 invocation trace:** per-invocation durations. Use it for latency shape.

### Cited Findings

**RCAEval (top candidate for faulty-state calibration)**
- RCAEval has 735 failure cases in three suites over Online Boutique (12 services, gRPC), Sock Shop (15 services, HTTP) and Train Ticket (64 services). Fault types:
  - RE1 (375 cases, metrics only): CPU, MEM, DISK, DELAY, LOSS.
  - RE2 (270 cases): adds SOCKET, plus logs and traces.
  - RE3 (90 cases): code-level faults.

  — [RCAEval paper, arXiv 2412.17015](https://arxiv.org/html/2412.17015v5); [RCAEval GitHub](https://github.com/phamquiluan/RCAEval)
- The RE3 code-level faults are: F1 incorrect parameter values, F2 missing parameters, F3 missing function call, F4 incorrect return values, F5 missing exception handlers. These are the closest public analogue to a "bad code release". — [RCAEval paper](https://arxiv.org/html/2412.17015v5)
- Injection and collection:
  - Resource faults injected with stress-ng; network faults (delay, loss) with tc.
  - Load: "a random load of 10–200 requests per second across all services".
  - Metrics via Prometheus, cAdvisor and Istio; logs via Vector/Loki; traces via Jaeger.
  - The paper gives no fault magnitudes (ms of delay, % loss).

  — [RCAEval paper](https://arxiv.org/html/2412.17015v5)
- Format, access and size:
  - Each case directory has `metrics.json` (or `data.csv`) and `inject_time.txt` (Unix timestamp).
  - Hugging Face mirror: Parquet, about 3.4 GB, with a `cases.parquet` index listing root-cause service, fault, inject_time, n_timesteps, and normal/faulty timestep counts.
  - Zenodo 10.5281/zenodo.14590730: about 5.2 GB zipped, about 38 GB extracted.
  - Python helpers: `download_re1_dataset()` and siblings.
  - Licence: MIT.

  — [RCAEval GitHub README](https://github.com/phamquiluan/RCAEval); [Hugging Face dataset card](https://huggingface.co/datasets/phamquiluan/RCAEval)
- Case lengths in `cases.parquet`: 70-minute cases have 4,201 timesteps (2,100 normal and 2,101 faulty); 12-minute cases have 721. Durations range from 1 to 70 minutes. — [Hugging Face viewer](https://huggingface.co/datasets/phamquiluan/RCAEval)
- An earlier, smaller artifact from the same author is on Zenodo record 13305663 ("RCA for Microservice System based on Causal Inference: How Far Are We?", ASE 2024):
  - Contents: Sock Shop, Online Boutique and Train Ticket on a 4-node AWS Kubernetes cluster; five faults (CPU hog, memory leak, disk IO stress, network delay, packet loss) × 5 services; 100–200 concurrent users; Istio, Prometheus and cAdvisor.
  - Licence: CC BY 4.0.
  - Files: online-boutique.zip 31.0 MB, sock-shop-1.zip 3.5 MB, sock-shop-2.zip 79.1 MB, train-ticket.zip 279.7 MB; 606 MB in total.

  — [Zenodo 13305663](https://zenodo.org/records/13305663)
- **[own analysis]** I downloaded and inspected `online-boutique.zip` from [Zenodo 13305663](https://zenodo.org/records/13305663/files/online-boutique.zip?download=1). It has 125 cases (5 services × 5 faults × 5 repetitions). Each case is one `data.csv` plus `inject_time.txt`.
  - Columns in the adservice_cpu case (51 columns): `time`; `{svc}_cpu`, `{svc}_mem`, `{svc}_load` and `{svc}_latency` per service; and `frontend_error`, `frontend-external_error`, `PassthroughCluster_error`.
  - Sampling is 1 s. The case has 4,201 rows: 2,100 s (35 min) before injection and 2,101 s after.
  - Column sets differ between cases: the disk, delay and loss cases lack `*_latency` under those names. Expect to write per-case column mapping.
- **[own analysis]** Healthy-period error counts are almost always zero. `frontend_error` was 0 in 100%, 99.95% and 99.72% of 1-second samples in the cases checked. Resource faults on adservice did not visibly raise `frontend_error`. Error-count observations in this benchmark are therefore very sparse.
- **[own analysis]** Effect sizes (pre-fault mean → post-fault mean, two repetitions):
  - Memory stress on adservice: adservice latency 0.064 → 0.172 (about +170%); frontend latency 3.29 → 4.27 (about +30%); adservice memory about 0.10 → 1.05 (×10, in units of 10⁹, i.e. ≈1 GB).
  - CPU stress on adservice: adservice CPU 1.8 → 96.7; adservice latency 4.67e-3 → 4.72e-3 (about +1%); frontend latency did not rise.
  - Units are not documented. Latency is probably seconds.
- **[own analysis]** Latency series are extremely smooth at 1 s: lag-1 autocorrelation 0.98–0.997 in healthy periods. These are most likely Prometheus rate/quantile windows sliding over 1-second steps. Consecutive 1-s samples are not independent observations.
- **[own analysis]** Baseline levels move a lot between runs. Healthy frontend latency averaged about 0.25 in the adservice_cpu runs and about 3.3 in the adservice_mem runs. Run-to-run (environment) variance is large compared with some fault effects.

**Nezha (FSE 2023)**
- Two systems: OnlineBoutique (fault data 2022-08-22/23, 56 faults) and TrainTicket (2023-01-29/30, 45 faults).
- Fault types include `return`, `exception`, `network_delay`, `cpu_contention` and `cpu_consumed`. The `return` and `exception` types are code-level faults that should produce error signals.
- Includes fault-free data (`construct_data`), and logs, metrics and traces per day.
- MIT licence; hosted in the GitHub repo.

  — [IntelligentDDS/Nezha](https://github.com/IntelligentDDS/Nezha)

**PetShop (Amazon)**
- 68 injected performance issues (request overload, memory leaks, CPU hog, misconfigurations) in a 41-component system. Latency, request and availability metrics, annotated with ground truth.
- Dataset licence CC-BY-4.0. The repo was archived (read-only) on 2025-11-11.

  — [amazon-science/petshop-root-cause-analysis](https://github.com/amazon-science/petshop-root-cause-analysis)

**GAIA / MicroSS (CloudWise)**
- More than 6,500 metrics (Metricbeat CSV), OpenTracing traces with `status_code`, and about 7 million business logs. Two weeks of data (July 2021, plus August 2021 in v1.10).
- Anomalies were simulated "by controlling user behavior and mimicking incorrect operations", and injection records are provided.
- The licence is inconsistent: the README says Apache 2.0, the repo sidebar says GPL-2.0.

  — [GAIA-DataSet](https://github.com/CloudWise-OpenSource/GAIA-DataSet)

**LEMMA-RCA**
- Multi-domain RCA data, including Product Review and Cloud Computing microservice systems.
- Licence reported as CC BY-NC 4.0 by a secondary page only.
- The LEMMA authors call PetShop "small" and Nezha "limited in size with missing monitoring data".

  — [LEMMA-RCA arXiv 2406.05375](https://arxiv.org/html/2406.05375v3)

**AIOps Challenge 2020 (NetManAIOps)**
- Business metrics, platform metrics and call-chain traces, plus a fault-record CSV. Only the Stage One release is available.
- Downloads via Tsinghua Cloud or Google Drive. Non-commercial (research or teaching) use only.

  — [AIOps-Challenge-2020-Data](https://github.com/NetManAIOps/AIOps-Challenge-2020-Data)

**Server Machine Dataset (SMD)**
- 28 machines, 38 KPIs per machine, 1-minute frequency, from "a large Internet company". MIT licence. Host-level metrics only, with no request errors or latency.

  — [OmniAnomaly repo](https://github.com/NetManAIOps/OmniAnomaly); [NCAD paper, arXiv 2107.07702](https://arxiv.org/pdf/2107.07702)

**Alibaba cluster-trace-microservices-v2022**
- 13 days at 60-second granularity, about 2 TB compressed.
- Tables:
  - Node: CPU and memory utilisation.
  - MSResource: per-container CPU and memory; 470,000+ containers, 28,000+ microservices.
  - MSRTMCR: per container, `_rt` (ms, described as an average) and `_mcr` (call rate, min-max normalised to 0–1) for each of providerrpc, consumerrpc, readmc/writemc, readdb/writedb, providermq/consumermq and http.
  - MSCallGraph: 20M+ call graphs, per-call `rt`.
- No error or HTTP status-code columns and no percentiles. Downloaded with `fetchData.sh`. No licence is stated in the README.

  — [Alibaba v2022 README](https://github.com/alibaba/clusterdata/blob/master/cluster-trace-microservices-v2022/README.md)
- The v2021 trace (MS_MCR_RT table) covers 1,300+ microservices and 90,000+ containers. — [Alibaba clusterdata commit mirror](https://code.gitlink.org.cn/baohan/clusterdata/commit/2c9879e690f478d761a76e4777fcbb451bfd10cc)
- The SoCC'21 characterisation (Luo et al.), per secondary summaries:
  - Response time stays fairly flat as call rate rises, because most calls do not queue and most containers run under 10% CPU.
  - Call rate correlates strongly with CPU and Young GC counts but weakly with memory.
  - Memory varies by less than 10% in most containers.
  - Most microservices are more sensitive to CPU interference than to memory interference.

  — [reading note (Chinese)](https://jiengup.github.io/2023/04/05/15/45); [CDS Macau abstract](https://cds-macau.github.io/publication/conference-paper/characterizing-microservice-dependency-and-performance-alibaba-trace-analysis)

**Google cluster data (Borg)**
- Available traces: ClusterData2011 (one 12.5k-machine cell, May 2011), ClusterData2019 (eight cells, May 2019) and PowerData2019. CC-BY 4.0.
- The repo page mentions no request latency or error counts. These are scheduler and resource-usage traces.

  — [google/cluster-data](https://github.com/google/cluster-data)

**Azure Public Dataset** (repo licences CC-BY-4.0 and MIT)
- VM traces: 2017 (about 2M VMs, 1.2B utilisation readings) and 2019 (about 2.6M VMs, 1.9B readings).
- Azure Functions 2019: per-minute invocation counts per function, plus per-function execution-time distributions.
- Azure Functions 2021 invocation trace: per-invocation end timestamp and duration in ms, two weeks from 2021-01-31.
- Azure VM Benchmark Noise 2024: 483 days of repeated benchmarks.
- No error or failure counts.

  — [Azure/AzurePublicDataset](https://github.com/Azure/AzurePublicDataset)

**Loghub**
- 19 log corpora (HDFS, BGL, Thunderbird, OpenStack and others; some labelled). The only web-server entry is an Apache **error** log: no access logs, no status-code counts, no latency.
- Zenodo record 8196385. "Freely available for research or academic work".

  — [logpai/loghub](https://github.com/logpai/loghub)

**Numenta Anomaly Benchmark (NAB)**
- 58 time-series files, mostly real (including AWS server metrics), with labelled anomaly windows in `combined_windows.json`. MIT licence.

  — [numenta/NAB](https://github.com/numenta/NAB)

**Yahoo Webscope S5**
- 367 series in four classes (A1 real Yahoo service data, the others synthetic). Access by request through Webscope. Partial copies ship in the R package `harbinger`.

  — [harbinger A1Benchmark docs](https://rdrr.io/cran/harbinger/man/A1Benchmark.html); [awesome-ts-anomaly-detection list](https://awesome.ecosyste.ms/projects/github.com%2FOliverHennhoefer%2Fawesome-ts-anomaly-detection-datasets)

**Exathlon**
- Spark streaming traces with six injected anomaly types and ground-truth labels. Dataset licence CC BY-NC-SA 4.0.

  — [exathlonbenchmark/exathlon](https://github.com/exathlonbenchmark/exathlon)

**Meta distributed_traces (ATC'23)**
- The `summary_data_atc23` folder holds summary tracing data from Meta's architecture (about 18,500 services and 12 million instances in the paper). Licence CC BY-NC 4.0.
- The repo page does not confirm per-request latency or error fields.

  — [facebookresearch/distributed_traces](https://github.com/facebookresearch/distributed_traces); [USENIX ATC'23 Huye et al.](https://usenix.org/conference/atc23/presentation/huye)
- A secondary source says the traces are a 6.5M subset from 2022-12-21, about 0.5% of that day's traces. Not verified. — [Tiwari blog](https://www.abhishek-tiwari.com/distributed-traces-of-microservices-architecture-publicly-available-datasets/)

**WorldCup98 HTTP logs**
- 1,352,804,107 requests over 88 days (1998-04-30 to 1998-07-26) on 33 servers in 4 regions.
- Per-request fields: 1-s timestamp, client, object, bytes, method, **HTTP status**, type and server. **No latency field.**
- Binary format in 249 gzipped files at `ftp://ita.ee.lbl.gov/traces/WorldCup/`. Logs are freely redistributable with the copyright notice; the tools are for non-commercial use.

  — [ITA WorldCup98 page](https://ita.ee.lbl.gov/html/contrib/WorldCup.html)

**Wikimedia public Grafana**
- Wikimedia exposes metrics through public Grafana dashboards ("from a global datacenter overview to API request rates"). I could not confirm which MediaWiki 5xx or latency panels are anonymously exportable.

  — [Grafana Labs blog](https://grafana.com/blog/worth-a-look-public-grafana-dashboards/)

### Inferences
- **Best fit to the POMDP:** RCAEval RE2/RE3 or Nezha (code-level faults with error signals), with 10-second to 1-minute windows aggregated from the 1-s series. Use the pre-injection segment as "healthy" and the post-injection segment as "faulty".
  - Neither dataset has a canary/control split.
  - Canary/control behaviour can be simulated: treat the post-injection series as the canary's per-instance metrics, the pre-injection (or fault-free) series as control, and subsample request counts to emulate a 1%–50% traffic share. **[modelling suggestion]**
- **Resource faults are poor proxies for "regression" and "critical bug".** They often barely change latency or errors at the entry service (own analysis: CPU stress gave about +1% latency and no errors). The RE3/Nezha code-level faults (wrong return values, missing exception handlers, `return`/`exception` faults) are the better proxy for software releases.
- **Alibaba v2022** is useful only for healthy latency (mean RT) and call-rate noise and seasonality. Its RT is a per-minute mean, so it cannot calibrate percentiles or errors.
- **WorldCup98** is the only large, freely redistributable public source found with per-request status codes at production scale. It suits fitting baseline 5xx count noise (over-dispersion, diurnal cycle) per 1-minute window, despite being from 1998.
- **For latency shape:** the Azure Functions 2021 per-invocation durations are a large real per-request duration sample (serverless, not a web service).

### Gaps
- Not researched in this session (no claims made): NASA HTTP logs, DeathStarBench-generated traces, the TrainTicket FSE'18 fault-replication dataset, the AIOps 2018 KPI dataset and the 2021 challenge data, Uber/Lyft trace releases, and GitHub/Cloudflare/Atlassian Statuspage incident histories.
- Undocumented values:
  - RCAEval metric units and per-suite column naming.
  - Alibaba trace licence.
  - Google 2019 trace field-level details.
  - The exact RCAEval fault magnitudes (not reported in the paper).

---

## 2. Is there public data on real deployments/rollouts with outcomes that can inform the prior on bad releases and severity?

### Takeaway
The single best public source is the **Wikimedia train-stats SQLite database** (GPL-3.0, about 63 MB). It covers 330 weekly MediaWiki deployment trains from March 2016 to November 2023, with patches, rollbacks, delays and blockers. It also records the rollout group in which each blocker was found, which is a staged-rollout analogue (group0 → group1 → group2).
- 49% of trains needed at least one rollback.
- 92% had at least one blocker.

Gandalf (Azure), Google SRE and DORA give only aggregate figures.

### Cited Findings
- **[own analysis] Data source and coverage.** I downloaded `data/train.db` from [gitlab.wikimedia.org/repos/releng/train-stats](https://gitlab.wikimedia.org/repos/releng/train-stats/-/raw/main/data/train.db) and queried it with Node's built-in sqlite module.
  - Tables: `train` (patches, rollbacks, rollbacks_time, group0/1/2_delay_days, start_time), `patch`, `blocker` (with `group_blocked`), `bug`, `bug_train` and others.
  - 330 trains, versions 1.27.0-wmf.16 to 1.42.0-wmf.4, start times 2016-03-08 to 2023-11-07. Mean 339 patches per train.
- **[own analysis] Rollbacks per train**: 0 → 167 trains, 1 → 98, 2 → 40, 3 → 17, 4 → 5, 5 → 2, 7 → 1.
  - 163/330 = 49.4% of trains had at least one rollback. Mean 0.81 rollbacks per train, variance about 1.14.
  - Dispersion ratio ≈ 1.4: over-dispersed relative to Poisson. Poisson(0.81) predicts 44.7% zero, 0.9% four or more; observed 50.6% and 2.4%.
- **[own analysis] Rollbacks by year** (trains with at least one rollback / trains): 2016 17/37, 2017 19/36, 2018 20/40, 2019 18/42, 2020 25/42, 2021 28/42, 2022 19/48, 2023 17/43.
- **[own analysis] Delays and blockers**:
  - 124/330 = 37.6% of trains were delayed in at least one group.
  - 1,386 blockers in total (mean 4.2 per train); only 25 trains (7.6%) had none. Blockers per train range up to 20.
- **[own analysis] Where blockers were found** (`group_blocked`): before the train started, 520; group0, 329; group1, 397; group2, 140. Of the 866 found during rollout, 38% were found at group0, 46% at group1 and 16% at group2.
- The Wikimedia blog on this data reports:
  - Blockers per train follow a power law.
  - More patches per train correlate with more blockers; more code-review discussion correlates with fewer.
  - Over 13,000 changes were deployed in 2021.

  — [Phabricator: Diving into our deployment data](https://phabricator.wikimedia.org/phame/post/view/272/diving_into_our_deployment_data)
- 2026 Wikimedia train reports show low per-train numbers: one February 2026 train had 346 patches, 0 rollbacks and 3 blockers. Wikimedia RelEng notes say 60% of defects are found by the train conductor watching logs. — [Wikimedia RelEng Essential work 2026-02-20](https://www.mediawiki.org/wiki/Wikimedia_Release_Engineering_Team/Essential_work/2026-02-20)
- **Microsoft Gandalf** (NSDI'20; Azure safe deployment):
  - Rollout stages: stage → canary → light region → heavier region → half of region pairs → the other half.
  - Caught 155 critical failures in 8 months at an early stage, with 92.4% precision and 100% recall (data plane); control plane 94.9% precision and 99.8% recall.
  - "Most catastrophic Azure issues occur within 1 hour of rollout".
  - More than 20% of rollouts last more than 1,000 minutes.
  - Total rollouts and the percentage blocked are not reported.

  — [Acolyer summary of Gandalf](https://blog.acolyer.org/2020/02/28/microsoft-gandalf/); [USENIX NSDI'20 page](https://www.usenix.org/conference/nsdi20/presentation/li)
- Google SRE: about 70% of outages are due to changes in a live system. — [O'Reilly "Tenets of SRE"](https://oreilly.com/ideas/tenets-of-sre)
- DORA change-failure-rate tiers. Octopus quotes Low 64%, Medium 15%, High 10%, Elite 5%, with no report year. In 2024 the medium cluster had a lower change failure rate than the high cluster. — [Octopus DORA metrics](https://octopus.com/devops/metrics/dora-metrics); [RedMonk on DORA 2024](https://redmonk.com/rstephens/2024/11/26/dora2024/)
- **Mozilla.** Public crash data is the `telemetry.socorro_crash` dataset ("publicly-safe" subset), plus the crash-stats.mozilla.org API. The older `crash_aggregates` dataset with rates per usage hour is deprecated. I found no public staged-rollout crash-rate series. — [Mozilla data docs: Socorro crash](https://docs.telemetry.mozilla.org/datasets/other/socorro_crash/reference); [crash_aggregates (obsolete)](https://docs.telemetry.mozilla.org/datasets/obsolete/crash_aggregates/reference)

### Inferences
- **Prior on a bad release** depends heavily on batch size. Wikimedia's weekly train bundles about 340 patches and needs a rollback about half the time (≈0.81 rollbacks per 339 patches, roughly 0.24% per patch). A single-change canary should use a much lower prior. **[modelling suggestion]**
  - A defensible prior grid: P(regression) ∈ {0.05, 0.10, 0.20}, P(critical) ∈ {0.01, 0.02, 0.05}.
  - Anchors: DORA change failure rates of 5–15% for good teams, and the Wikimedia per-bundle 49% as an upper extreme.
  - Report a sensitivity analysis over this grid.
- **Stage-wise detection.** The Wikimedia blocker split (38% / 46% / 16% across group0/1/2) is a real, public example that many faults first appear only at later, larger exposure stages. It can motivate a "load-dependent or exposure-dependent fault" component. Caveat: Wikimedia groups differ in which wikis they serve, not only in traffic share.
- Severity is not labelled in train-stats. A proxy: whether the rollback followed a blocker found at group0 versus later. Bug priority is available in the `bug` table but was not analysed.

### Gaps
- No public dataset found that links deploy events to telemetry time series with rollback labels, at Wikimedia or elsewhere.
- The meaning of `rollbacks_time` in train-stats is unclear. The DB snapshot stops at 1.42.0-wmf.4 (November 2023), though trains continue.
- Not investigated: Chrome staged-rollout data and Kubernetes/OSS CI data. The exact 2024 DORA tier values were not verified from the primary report.

---

## 3. What is the evidence for and against the proposed distributions (Poisson for 5xx, log-normal for latency)?

### Takeaway
**Error counts.** Poisson is the right first-order model only after conditioning on request volume. Prefer a Binomial (or Poisson) with exposure = canary requests: errors ~ Bin(n_c, p_h), ≈ Poisson(n_c p_h). Then add over-dispersion through a Beta-Binomial or Negative-Binomial (Poisson-Gamma) random rate, because real error counts are bursty and correlated. Healthy windows at low traffic are mostly zeros.

**Latency.** Log-normal is a reasonable body model, but production latency is often multimodal or heavy-tailed. Window-level percentiles, not raw requests, are what the agent sees. Their sampling distribution is approximately normal with variance p(1−p)/(n f(x_p)²), which grows sharply at p99 and small n.

### Cited Findings
- **Poisson vs over-dispersion:**
  - Poisson forces variance = mean.
  - The Negative Binomial has variance μ(1+σ²μ) and arises as Poisson with a multiplicative Gamma random effect (unobserved heterogeneity).
  - Positive correlation between events (clustering, "contagion") also produces over-dispersion.
  - Ignoring over-dispersion gives invalid inference.
  - Diagnostic: Pearson χ²/df ≫ 1.

  — [Rodríguez, GLM notes on over-dispersion](https://grodri.github.io/glms/notes/c4a.pdf); [Rodríguez overdispersion page](https://grodri.github.io/glms/notes/overdispersion)
- Netflix models error and success counts in canaries as counting processes. Lindon & Malek build anytime-valid tests for time-inhomogeneous Bernoulli and Poisson counting processes and illustrate the Poisson case with "monitoring a safe software rollout". — [Lindon & Malek, NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/file/12f3bd5d2b7d93eadc1bf508a0872dc2-Paper-Conference.pdf)
- Lindon, Sanden & Shirikian (Netflix) on modelling choices:
  - They decline to assume a time-inhomogeneous Poisson process for failures ("would prefer not to make such strong assumptions") and use a renewal process on inter-event times.
  - For count data under time-inhomogeneity they suggest a sequential multinomial test, which compares the canary share of events with the expected traffic split.
  - They argue against comparing means only, because tail increases matter.

  — [Rapid Regression Detection in Software Deployments through Sequential Testing, arXiv 2205.14762](https://ar5iv.labs.arxiv.org/html/2205.14762)
- Lindon & Kallus extend this to anytime-valid A/B tests of counting processes (crash events, support calls). — [AISTATS 2025](https://proceedings.mlr.press/v258/lindon25a.html)
- **[own analysis]** In RCAEval Online Boutique (Zenodo 13305663), healthy per-second `frontend_error` is 0 in ≥99.7% of seconds. Error observations at fine granularity are dominated by zeros.
- **Log-normal evidence for:**
  - Mielke argues ERP transaction response times are generically log-normal, and that heavy tails signal performance problems.
  - Paxson found log-normal fits well for telnet, nntp, smtp and ftp statistics.

  — [Mielke, "Elements for Response Time Statistics in ERP Transaction Systems", arXiv cs/0404035](https://ar5iv.arxiv.org/html/cs/0404035)
- **Evidence against or mixed:**
  - Marron et al. find "neither of the Pareto, nor the log-normal provides a perfect fit" for heavy-tailed network data. — [Marron group, UNC](https://mail.marronwebfiles.sites.oasis.unc.edu/NetworkData/LogNorm2LRD/LogNorm2LRD1.pdf)
  - In a vertical search engine study, Exponential, Gamma, Weibull and Lognormal all fit fairly well, while Pareto failed. — [Capacity Planning for Vertical Search Engines, arXiv 1006.5059](https://arxiv.org/pdf/1006.5059)
  - In storage traces, a 2-phase hyper-exponential beat Gamma and Weibull. — [Stony Brook PEVA 2020](https://www3.cs.stonybrook.edu/~anshul/peva20_h2.pdf)
  - A CNSM 2023 paper argues microservice response times "cannot be approximated by simple standard forms" and uses mixture density networks. — [CNSM 2023](https://dl.ifip.org/db/conf/cnsm/cnsm2023/1570931820.pdf)
  - Service demands from microservice traces have been modelled as acyclic phase-type distributions. — [Casale et al., TOMACS 2023](https://www.doc.ic.ac.uk/~gcasale/content/pdfs/tomacs23servicedemand.pdf)
- **Tail amplification by fan-out:** a server with a 10 ms typical latency and a 1 s p99 makes 63% of requests exceed 1 s when each request fans out to 100 such servers. — [Acolyer on "The Tail at Scale"](https://blog.acolyer.org/2015/01/15/the-tail-at-scale/)
- **Sample-quantile asymptotics:** for a continuous distribution, the sample p-quantile is ≈ N(x_p, p(1−p)/(N f(x_p)²)). This fails for discrete distributions. Streaming sketches (t-digest, KLL) can be merged. — [Wikipedia: Quantile](https://en.wikipedia.org/wiki/Quantile)
- **Averaging percentiles is wrong:**
  - Averaging two hosts' p99s gave 550 ms when the true combined p99 was 1,000 ms. Merge histograms or sketches instead. — [ClickHouse: percentiles vs averages](https://clickhouse.com/resources/engineering/percentiles-vs-averages)
  - "Coordinated omission" by closed-loop load generators deletes the worst samples. HdrHistogram can correct for it. — [Gil Tene, mechanical-sympathy](https://groups.google.com/d/msg/mechanical-sympathy/icNZJejUHfE/BfDekfBEs_sJ)

### Inferences
- **Worked example: p99 is noisy at small n.** For a log-normal with median 100 ms and σ_log = 0.5, using the quantile formula above **[own calculation]**:
  - p99 = 320 ms and f(p99) ≈ 1.67e-4 per ms, so SE(p99) ≈ 597/√n ms.
  - n = 100 requests: SE ≈ 60 ms (19%). n = 10,000: SE ≈ 6 ms (1.9%).
  - The median's SE is about 63/√n ms (6.3% at n = 100).
  - So at a 1% canary on a low-traffic service, window p99 is too noisy to detect a 5–20% regression. Use the median or the mean of log-latency, or pool windows.
- **Recommended generative model [modelling suggestion]:**
  - **Errors:** E_c ~ BetaBinomial(n_c, α, β), with mean p_h and over-dispersion ρ, or E_c ~ NegBin(mean = n_c p_h, shape k). Fit p_0 and k on healthy windows; check Pearson χ²/df.
  - **Latency:** per-request log-latency ~ N(μ_h, σ²), or a 2-component log-normal mixture if a QQ plot shows bimodality. The window statistic is the median or mean of log-latency over n_c requests. Its sampling noise follows the formula above, plus a window-level random effect for shared drift.
- The Wikimedia rollback counts (dispersion ≈ 1.4) are a second, independent example that operational count data are over-dispersed.

### Gaps
- No public study was found that fits Poisson vs NB to production 5xx counts per window. Do this yourself, e.g. on WorldCup98 status codes per minute or RCAEval error series.
- The Dean & Barroso primary paper and Tene's talk were not read directly; secondary sources are used.

---

## 4. How should the dependence on canary stage be modelled so that higher stages amplify the fault signal?

### Takeaway
If the canary receives n_c = s·R requests per window, the canary-vs-control test statistic for an error-rate change grows like √(s(1−s)R), which peaks at s = 50%. A fleet-wide aggregate grows linearly in s. Both emerge automatically from a request-count (exposure) observation model, with no hand-tuned stage-dependent noise.

Industrial canary judges use fixed-confidence nonparametric comparisons:
- Kayenta: Mann-Whitney U with a 98% CI and a tolerance band.
- Netflix (newer work): sequential tests, which avoid inflated false positives from repeated peeking.

### Cited Findings
- **Exposure and error budget:** a 5% canary with a 20% error rate yields a 1% overall error rate. Aggregate-only views can hide the canary.
- **Before/after comparisons are confounded by time.** Use a simultaneous control.
- **Staged progression:** the first stage relies on clear signals (crashes, request failures); later, larger stages support more nuanced metrics.
- **Representativeness:** larger canary populations reduce outlier and shared-failure-domain effects, and higher processing rates need less time to collect a representative sample.

  — [Google SRE Workbook, Canarying Releases](https://sre.google/workbook/canarying-releases/)
- **Kayenta NetflixACAJudge:**
  - Mann-Whitney U per metric. A metric is High or Low only if the 98% CI lies outside a tolerance band of ±0.25 × |Hodges-Lehmann estimate|.
  - Score = % of metrics passing; critical metrics can force a score of 0; 50% Nodata fails the run.
  - Optional IQR outlier removal (factor 3).

  — [Spinnaker: How canary judgment works](https://spinnaker.io/docs/guides/user/canary/judge)
- **Netflix sequential testing:**
  - Under the null, continuous monitoring with fixed-n tests on Gamma(10,10) data produced 64 false positives (KS) and 57 (Mann-Whitney), versus none for the sequential test.
  - Case studies: a PlayDelay regression detected after about 65 s (median +11 to +255 ms, p75 +51 to +635 ms at 0.99 confidence); a play-start failure bug detected in about 11 s, versus "upwards of 30 minutes" for fixed-n.

  — [arXiv 2205.14762](https://ar5iv.labs.arxiv.org/html/2205.14762)
- **Gandalf** compares against a Holt-Winters baseline built on 30 days of hourly data, and uses spatial and temporal correlation across concurrent rollouts. — [Acolyer on Gandalf](https://blog.acolyer.org/2020/02/28/microsoft-gandalf/)

### Inferences (derivations are **[own calculation / modelling suggestion]**)
- **Notation:** total requests per window R; canary share s; n_c = sR and n_0 = (1−s)R; healthy error probability p_0; faulty p_h.
- **Canary-vs-control two-proportion z (signal-to-noise):**
  - SNR_cmp ≈ (p_h − p_0) / √(p̄(1−p̄)(1/n_c + 1/n_0)) ≈ (p_h − p_0)·√(R·s(1−s)/p_0), for small p.
  - It grows as √s at small s, peaks at s = 0.5, and is undefined at s = 1 (no control). At 100%, only before/after or absolute-SLO evidence remains.
- **Fleet-aggregate SNR:** SNR_agg ≈ s(p_h − p_0)·√(R/p_0), which is linear in s (the dilution effect).
- **Latency:** with per-request log-latency σ and a relative regression δ (δ ≈ Δμ on the log scale):
  - SNR ≈ δ / (σ√(1/n_c + 1/n_0)).
  - Example: δ = 0.10, σ = 0.5, R = 10⁵ requests per window. At s = 1%, n_c = 1,000, SNR ≈ 6.3. At s = 0.1% or R = 10³, SNR < 1.
  - This ignores the shared drift and autocorrelation in Section 5. Real SNR is lower.
- **Worked error-count example:** R = 10⁵ requests per window, p_0 = 0.1%, regression p = 0.5%, critical p = 5%.
  - s = 1%: canary expects 1 / 5 / 50 errors (healthy / regression / critical). Under Poisson, the rule "alarm if ≥5" has false-positive rate ≈ 0.4% and catches the regression only about 56% of the time per window. Critical is caught essentially always.
  - s = 5%: means 5 / 25 / 250, so the regression is clearly separable (z ≈ 9). Over-dispersion will widen these distributions.
- **Effect-size grid for sensitivity [modelling suggestion; not from a dataset]:**
  - Error rate: healthy 0.05–0.5%; regression ×2–×10; critical 5–50%.
  - Latency: regression +5–30% in median log-latency; critical +50–300% or timeouts.
  - Grounding: RCAEval memory faults gave about +30% at the frontend and +170% at the faulty service; Netflix PlayDelay medians moved by tens to hundreds of ms.
- **POMDP stage dependence [modelling suggestion]:** make the stage a fully observed state component and generate the observation through n_c(stage). The amplification then follows from the binomial/quantile variance. Optionally add a load-dependent effect multiplier m(s), e.g. a fault active only when s ≥ 25% with some probability, to reflect the SRE workbook remark that performance defects appear only under heavy load.

### Gaps
- No public, empirical distribution of canary effect sizes (e.g. "error rate rose from X to Y in bad releases") was found. Effect sizes must come from fault-injection benchmarks and sensitivity analysis.
- The Google "Canary Analysis Service" ACM Queue article could not be fetched (HTTP 403).

---

## 5. How should confounders and non-stationarity be represented in a simulator, and which can be folded into a small POMDP state?

### Takeaway
The main confounders are:
- time-of-day and weekly seasonality;
- strong autocorrelation between consecutive windows;
- shared-fate incidents and dependency failures that hit canary and control together;
- concurrent changes (overlapping canaries);
- load-dependent and delayed-onset (latent) faults.

Canary-vs-control differencing cancels most shared-fate and seasonal effects. The rest can be represented by:
- a small "background incident" state bit;
- a window-level random effect;
- a latent-onset sub-state of the fault.

### Cited Findings
- **Confounders named in the SRE workbook:**
  - Before/after comparisons confound with time (e.g. Monday vs weekend).
  - Canary and control share backends, so each can affect the other, and a failing canary check is not always the canary's fault.
  - Overlapping canaries contaminate signals; run only one canary at a time.
  - Isolate signals (CPU used serving requests rather than whole-machine CPU).
  - Performance bugs may only show under heavy load.
  - Aggregation windows must not exceed the canary duration.
  - Prefer error rate and latency over noisy CPU.

  — [Google SRE Workbook, Canarying Releases](https://sre.google/workbook/canarying-releases/)
- **Gandalf:**
  - Ambient noise includes hardware faults, network timeouts and gray failures. Rollout-caused faults are separated by correlating faults with deployment times (votes after, vetoes before) using exponential decay.
  - Most catastrophic issues appear within 1 hour; latent faults are handled by a batch layer over days.

  — [Acolyer on Gandalf](https://blog.acolyer.org/2020/02/28/microsoft-gandalf/)
- **Netflix:** the sequential tests assume stationary inter-event times within short tests. For long tests, time-varying usage may violate this, though both arms are affected equally. — [arXiv 2205.14762](https://ar5iv.labs.arxiv.org/html/2205.14762)
- **[own analysis]** RCAEval Online Boutique latency series have lag-1 autocorrelation of 0.98–0.997 at 1-s sampling, and healthy baselines shift several-fold between runs. — [Zenodo 13305663](https://zenodo.org/records/13305663)
- **Alibaba:** RT degrades under high host CPU, and microservices are more sensitive to CPU interference than to memory interference. This is a hardware or co-location noise source unrelated to the release. — [CDS Macau abstract](https://cds-macau.github.io/publication/conference-paper/characterizing-microservice-dependency-and-performance-alibaba-trace-analysis)
- **Wikimedia:** 38% of in-rollout blockers surfaced at group0, 46% at group1 and 16% at group2 (own analysis above). Faults surface progressively with exposure. — [train-stats DB](https://gitlab.wikimedia.org/repos/releng/train-stats)

### Inferences **[modelling suggestion]**
- **Observation = canary-minus-control statistics, not raw canary levels.** This removes diurnal load, shared dependency outages and most hardware drift, keeping the POMDP observation model stationary given (h, c).
  - In the simulator, generate a shared factor z_t (diurnal sinusoid plus AR(1) with ρ ≈ 0.7–0.9 at 1-minute windows) that multiplies both arms' rates.
  - Show that the differenced observation is robust to it.
- **Autocorrelation violates conditional independence of observations.** Mitigations:
  - Use longer decision windows (e.g. 5–10 min) so residual correlation is small.
  - Report how policy performance degrades in the simulator when the AR noise is turned on but the POMDP assumes independence (a robustness experiment).
- **Background incident** b ∈ {0, 1}: a Markov chain with small onset probability (e.g. 1–2% per step) and a mean duration of a few steps. When on, it inflates errors in **both** arms, plus some asymmetric canary noise (e.g. one bad canary host). The full state becomes h × c × b = 3 × 6 × 2 = 36 states. Alternatively keep b only in the simulator and treat it as model misspecification.
- **Load-dependent bug:** health "regression-under-load", whose effect is zero for s < 10% and positive for s ≥ 25%. Or simpler: effect = m(s)·Δ with m increasing in s.
- **Delayed-onset (memory leak):** split the fault into latent and manifest sub-states with a per-step hazard of becoming manifest. This adds one state value per fault type and keeps the POMDP small.
- **Unrelated parallel changes:** a small probability of a control-side or both-side shift. Use the same mechanism as b.

### Gaps
- No public measurement of the rate of background incidents or concurrent-change contamination during canaries was found. These parameters must be set by sensitivity analysis.

---

## 6. What are sound ways to discretise multivariate continuous observations into a small alphabet for offline POMDP solvers?

### Takeaway
Quantise sufficient statistics (canary-vs-control log-likelihood ratios or z-scores), not raw metrics. Likelihood-ratio quantisers are provably optimal for binary detection, and Hoey & Poupart show that observations leading to the same decision can be merged without loss. In practice, 3–5 bins per signal (e.g. normal / elevated / severe), combined across error and latency into about 9–16 symbols, is typical. Validate with mutual information I(H; O) or by comparing policy value against a continuous-observation online solver.

### Cited Findings
- **Hoey & Poupart (IJCAI 2005):** the complexity of observation spaces can often be significantly reduced without affecting decision quality. Their method partitions observations by the conditional plans they induce. — [Hoey & Poupart, IJCAI 2005](https://mlanthology.org/ijcai/2005/hoey2005ijcai-solving)
- Sunberg & Kochenderfer describe the Hoey & Poupart method as partitioning large observation spaces "without information loss", demonstrated only on small problems. They propose POMCPOW and PFT-DPW for continuous observations. — [Sunberg & Kochenderfer, arXiv 1709.06196](https://arxiv.org/pdf/1709.06196v4)
- **Tsitsiklis (1993):** likelihood-ratio quantisers are optimal for a broad class of quantisation problems, including maximising Ali-Silvey distances (which include KL-type divergences) and Neyman-Pearson decentralised detection. — [Tsitsiklis, "Extremal properties of likelihood-ratio quantizers", IEEE Trans. Commun. 1993 (MIT DSpace)](https://dspace.mit.edu/handle/1721.1/3163?show=full)
- **Kara, Bayraktar & Yüksel (2024/2025):**
  - They discretise the observation space and build a finite MDP from a finite window of discrete observations and actions.
  - The resulting policies are near-optimal under channel regularity and "controlled filter stability".
  - Quantised Q-learning converges.

  — [arXiv 2410.02895](https://arxiv.org/abs/2410.02895)
- **Medical screening:** Ayer, Alagoz & Stout's mammography POMDP (Operations Research 2012) uses a few discrete observations (negative/positive test, biopsy outcomes, self-detection), with age-specific sensitivity and specificity as the observation model. — [IDEAS/RePEc](https://ideas.repec.org/a/inm/oropre/v60y2012i5p1019-1034.html); [Haugh summary PDF](https://martin-haugh.github.io/files/Research/POMDP_Mammography_ForWebsite.pdf)
- **Maintenance POMDPs:**
  - Continuous-state degradation with continuous observations is routinely mapped onto discrete models.
  - Adaptive discretisation has been proposed to tame large discrete observation spaces.
  - Point-based solvers handle realistic structural maintenance problems.

  — [Papakonstantinou & Shinozuka 2014, RESS 130](https://ideas.repec.org/a/eee/reensy/v130y2014icp202-213.html); [Morato PhD thesis 2021](https://orbi.uliege.be/bitstream/2268/260783/1/PhD_Thesis_Pablo_G__Morato_August2021.pdf); [search hit: SHM adaptive discretisation, SAGE 2023](https://journals.sagepub.com/doi/ref/10.1177/14759217231160412)
- Continuous-observation online solvers that avoid discretisation exist, e.g. POWSS (Lim, Tomlin & Sunberg). — [arXiv 1910.04332](https://arxiv.org/pdf/1910.04332v1)

### Inferences **[modelling suggestion]**
1. **Per-window statistics:**
   - Error statistic: the Binomial/Beta-Binomial log-likelihood ratio of canary-vs-control counts, or a two-proportion z.
   - Latency statistic: a Mann-Whitney or Hodges-Lehmann shift of log-latency, or a difference in mean log-latency divided by its SE.
2. **Thresholds:** bin each statistic into 3 levels: normal (|z| < 2), elevated (2–4) and severe (> 4). Alternatively, set cut points at healthy-model quantiles (e.g. 95% and 99.9%), so the false-alarm rate per symbol is controlled.
3. **Product alphabet:** combine as {err bin} × {lat bin} = 9 symbols, or 16 with 4 bins. Add a "no-data / too few requests" symbol, important at the 1% stage. Kayenta's Nodata label is a precedent.
4. **Observation matrix:** compute O(o | h, c) by Monte Carlo from the generative model in Section 3 for each stage c. Do not compute it from the data directly. Stage enters through n_c.
5. **Information-loss check:** report I(H; O | c) for 2, 3, 4 and 5 bins against a fine-grained (e.g. 50-bin) reference. Choose the smallest number capturing, say, ≥90% of the information. Also compare the offline-policy value with a POMCPOW (continuous-observation) baseline as an upper reference.
6. **Three-state health:** a single scalar LLR does not suffice for three hypotheses. Use the two LLRs, regression-vs-healthy and critical-vs-healthy (or the error and latency statistics separately). This is consistent with Tsitsiklis's result, which is cleanest in the binary case.

### Gaps
- The full text of Hoey & Poupart was downloaded but not parsed (no PDF text extractor available locally), so its formal lossless-partition conditions are not quoted here.
- No source was found giving a general rule for "how many bins are enough". The 3–5 recommendation rests on screening and maintenance practice and Kayenta's three-way labels (Pass / High / Low), not on a theorem.

---

## 7. What tools and methods should be used for fitting/validating distributions and generating synthetic telemetry with injected faults?

### Takeaway
Fit by maximum likelihood, compare with AIC/BIC, and check with QQ plots and Anderson-Darling or KS tests.
- KS/AD p-values are invalid when parameters are estimated from the same data. Use a parametric bootstrap.
- Bootstrap confidence intervals propagate parameter uncertainty into the POMDP sensitivity analysis.

If the datasets are inadequate, the standard route is Online Boutique or Sock Shop on a local Kubernetes cluster, with a load generator (Locust or k6) and fault injection (Chaos Mesh, LitmusChaos, stress-ng or tc), as RCAEval itself did.

### Cited Findings
- RCAEval generated its data with stress-ng for CPU, memory, disk and socket faults, tc for delay and loss, a random load of 10–200 requests per second, and Prometheus, cAdvisor and Istio for metrics. RCAEval is pip-installable (`RCAEval`) with data download helpers. — [RCAEval paper](https://arxiv.org/html/2412.17015v5); [RCAEval GitHub](https://github.com/phamquiluan/RCAEval)
- The "How Far Are We" artifact used each system's own load generator with 100–200 concurrent users. — [Zenodo 13305663](https://zenodo.org/records/13305663)
- Coordinated omission: closed-loop load generators under-sample stalls. HdrHistogram can correct for this when the expected interval is known. — [Gil Tene, mechanical-sympathy](https://groups.google.com/d/msg/mechanical-sympathy/icNZJejUHfE/BfDekfBEs_sJ)
- Over-dispersion diagnostics: Pearson χ²/df; quasi-Poisson vs NB full likelihood. — [Rodríguez GLM notes](https://grodri.github.io/glms/notes/c4a.pdf)
- **Tool pointers.** These are standard, well-known libraries; their URLs were not re-fetched in this session.
  - scipy.stats `fit` and distribution classes: [docs](https://docs.scipy.org/doc/scipy/reference/stats.html)
  - statsmodels NegativeBinomial / GLM: [docs](https://www.statsmodels.org/stable/glm.html)
  - Distributions.jl `fit_mle`: [docs](https://juliastats.org/Distributions.jl/stable/fit/)
  - fitter (bulk distribution fitting): [GitHub](https://github.com/cokelaer/fitter)
  - Online Boutique: [GitHub](https://github.com/GoogleCloudPlatform/microservices-demo)
  - Chaos Mesh: [site](https://chaos-mesh.org/)
  - LitmusChaos: [site](https://litmuschaos.io/)
  - Locust: [site](https://locust.io/)
  - k6: [site](https://k6.io/)

### Inferences **[modelling suggestion]**
- **Count model:** fit Poisson, NB and Beta-Binomial (with exposure n) by MLE on healthy windows. Choose by AIC/BIC and a randomised-quantile-residual QQ plot.
- **Latency model:** fit log-normal, gamma, Weibull and a 2-component log-normal mixture to per-request or per-window latencies. Compare with AIC/BIC and QQ plots of log-latency. AD is more sensitive in the tails than KS, which matters for p99.
- **Bootstrap:** resample whole windows, or use a block bootstrap because of autocorrelation, to get CIs on p_0, k, μ and σ. Feed the CI endpoints into the sensitivity analysis.
- **Building your own testbed** (Online Boutique plus Locust plus Chaos Mesh) is a multi-day effort. Given a one-week budget, reuse RCAEval/Nezha data instead and simulate the canary split.

### Gaps
- No head-to-head study comparing these fitting tools was found or needed. The 2026 versions and URLs of the tools listed were not re-verified.

---

## 8. What is a realistic minimum-viable calibration for one student in about a week, and what caveats must be disclosed?

### Takeaway
Fit the healthy baseline from one public source, set faulty-state parameters from RCAEval/Nezha effect sizes and a stated literature grid, generate stage dependence through request exposure, discretise via z/LLR bins, and run sensitivity analysis over priors, effect sizes, over-dispersion and autocorrelation. Disclose that no public dataset has real canary splits or labelled bad releases.

### Cited Findings
- No public dataset combining canary/control telemetry with release outcomes was found (see Sections 1 and 2).
- Best available pieces:
  - RCAEval: MIT, 1-s metrics, injection timestamps, code-level faults. — [RCAEval GitHub](https://github.com/phamquiluan/RCAEval)
  - Wikimedia train-stats: rollback and blocker rates by rollout group. — [train-stats](https://gitlab.wikimedia.org/repos/releng/train-stats)
  - WorldCup98: per-request status codes at scale. — [ITA WorldCup98](https://ita.ee.lbl.gov/html/contrib/WorldCup.html)
- The RCAEval authors acknowledge that "no single system can fully capture the diversity of real-world environments". — [RCAEval paper](https://arxiv.org/html/2412.17015v5)
- Fault-injection benchmarks do not match real bad releases. Resource faults can leave entry-point latency and errors almost unchanged (own analysis, Section 1). — [Zenodo 13305663](https://zenodo.org/records/13305663)

### Inferences: suggested one-week plan **[modelling suggestion]**
1. **Day 1:** Download RCAEval RE2-OB and RE3-OB from Hugging Face (allow_patterns `re2-ob*`, `re3-ob*`; a few hundred MB). Optionally download Zenodo 13305663 `online-boutique.zip` (31 MB) for quick prototyping; already verified to work.
2. **Day 2 (healthy model):** Aggregate pre-injection data into 1-minute windows. Fit:
   - frontend request rate R (mean and variance; diurnal shape from Alibaba or WorldCup98 if wanted);
   - error probability p_0 and over-dispersion (NB k or Beta-Binomial ρ);
   - log-latency μ_0, σ, and the AR(1) coefficient of window means.
3. **Day 3 (faulty models):** From post-injection windows of the code-level faults (RE3 F1–F5, Nezha return/exception), compute error-rate multipliers and latency shifts. Map them to "regression" (moderate) and "critical" (large) using the effect-size grid in Section 4. State clearly which numbers are measured and which are assumed.
4. **Day 4 (simulator and observation model):**
   - Simulator: n_c = s·R, Beta-Binomial errors and log-normal latency for canary and control, a shared AR(1) factor, background incident b and latent-onset faults.
   - Compute canary-vs-control z/LLR, discretise into 3 × 3 (+ no-data) symbols, and Monte Carlo the observation matrix O(o | h, c).
5. **Days 5–6:** Solve the offline POMDP (e.g. SARSOP/QMDP/PBVI) and evaluate in the richer simulator, including the misspecified features (autocorrelation, incidents, load-dependent faults). Run sensitivity over:
   - prior P(bad) (anchored by DORA 5–15% and Wikimedia's 49% per bundle);
   - effect sizes;
   - over-dispersion;
   - bin thresholds.
6. **Day 7:** Write up.

**Caveats to disclose**
- No real canary data. The canary/control split is simulated by subsampling.
- Fault-injection benchmarks run on small demo apps (10–200 requests per second, 4-node clusters), not production scale.
- Fault severity is mapped to health states by assumption.
- Window statistics are autocorrelated, which violates the POMDP conditional-independence assumption.
- Discretisation loses information; report I(H; O).
- Baseline levels vary strongly across runs.
- Priors come from heterogeneous sources (Wikimedia weekly bundles vs single changes).
- Licences:
  - RCAEval MIT; Zenodo 13305663 CC BY 4.0; PetShop CC BY 4.0; SMD and Nezha MIT; Google CC-BY 4.0.
  - Meta and LEMMA-RCA are CC BY-NC; Exathlon is CC BY-NC-SA; AIOps 2020 is non-commercial.
  - Wikimedia train-stats is GPL-3.0; GAIA's licence is ambiguous.
  - All are acceptable for a class project with citation.

### Gaps
- The time estimates are my judgement, not sourced.
- I did not verify per-suite RCAEval column names or whether RE3/Nezha code-level faults produce non-zero error series at the frontend. Check this first on Day 1. If they do not, error-rate parameters for faulty states must come entirely from the assumed grid.
