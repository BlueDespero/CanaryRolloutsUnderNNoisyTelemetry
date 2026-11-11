# Fault-injection benchmarks and labelled regression datasets (new sources only)

Scope: sources NOT already listed in `research_notes/Canary rollout POMDP project plan/telemetry_data_and_modelling.md`. That file already covers RCAEval (RE1-RE3, HF 3.4 GB), Zenodo 13305663, Nezha, PetShop, GAIA, LEMMA-RCA, AIOps Challenge 2020, SMD, NAB, Yahoo S5, Exathlon, Loghub, Alibaba, Google, Azure, Meta traces, WorldCup98, Online Boutique, Chaos Mesh and LitmusChaos. Searched 11 Nov 2026; about 15 web calls, so some items are only partly verified (noted per item).

## Root-cause-analysis benchmark datasets with metrics (newer versions and new entries)

### Takeaway
The main new items are three. AnoMod (MSR 2026, CC BY 4.0) is the newest RCA dataset that includes **code-level faults and recorded HTTP status codes**. Eadro's Zenodo data (128 MB) is a small, quick download. RCAEval has had format and processing updates (all 735 cases as Parquet on Hugging Face, Aug 2026; the TORAI pre-aggregated subset), but it has no new fault suites. RCAEval RE3 plus AnoMod's code-level faults are the best public "bad release" analogues for fitting effect sizes. None of them has a canary/control split.

### Cited Findings
**RCAEval: newer version (update to an existing entry)**
- Changelog Aug 2026: "Published all nine datasets (735 cases) on Hugging Face as Parquet." The same cases are on Zenodo (5.2 GB zipped, about 38 GB extracted) and Figshare. The newest changelog entry (Oct 2026) adds LLM-agent onboarding, not data. There is no RE4 and no new system. — [RCAEval GitHub](https://github.com/phamquiluan/RCAEval)
- New: **TORAI datasets (270 cases)**, a processed version of RE2 with pre-aggregated metrics, logs and traces, on Figshare ([doi:10.6084/m9.figshare.31925976](https://doi.org/10.6084/m9.figshare.31925976)). Download sizes via the helpers: RE1 about 390 MB, RE2 about 4.21 GB, RE3 about 534 MB. Full download and extraction takes about 30 minutes. Hugging Face loading: `snapshot_download(repo_id="phamquiluan/RCAEval", repo_type="dataset", allow_patterns="re3*")`. — [RCAEval GitHub](https://github.com/phamquiluan/RCAEval)
- Metric names include e.g. `checkoutservice_latency`. The README does not list which suites carry error metrics; check `metrics.parquet` per case. — [RCAEval GitHub](https://github.com/phamquiluan/RCAEval)

**AnoMod (MSR 2026): new**
- Multimodal dataset on **SocialNetwork (DeathStarBench) and TrainTicket**. Four anomaly categories: **performance, service, database and code-level**. Modalities:
  - Prometheus metrics: CPU, memory, disk, network, **request counts**, process-level;
  - logs;
  - traces (Jaeger and SkyWalking);
  - **API responses with HTTP status codes**;
  - code-coverage reports (gcov/JaCoCo).
  Each anomaly run is in its own folder. — [Zenodo 18342898](https://zenodo.org/records/18342898)
- Access: AnoMod.zip, 201.9 MB, **CC BY 4.0**; the record states 243.3 GB total data volume (apparently the full raw data; the relation to the 202 MB zip is unclear). Paper: "AnoMod: A Dataset for Anomaly Detection and Root Cause Analysis in Microservice Systems", MSR'26, DOI 10.1145/3793302.3793324. — [Zenodo 18342898](https://zenodo.org/records/18342898)
- Contrasted with Eadro's performance-only faults, AnoMod "covers more anomaly categories". — [search summary of Zenodo/arXiv 2601.22881](https://arxiv.org/html/2601.22881)
- Not verified: the number of cases, the metric sampling interval, and per-case injection timestamps.

**Eadro (ICSE 2023): new**
- TrainTicket and SocialNetwork in Docker; logs, KPIs (metrics) and traces. **162 injections on TrainTicket, 72 on SocialNetwork**; fault durations 10 min and 2 min respectively. Faults are performance-type (resource/network). — [Eadro paper, arXiv 2302.05092](https://arxiv.org/pdf/2302.05092)
- Zenodo 7615394: `SN Dataset.zip` 78.8 MB and `TT Dataset.zip` 48.9 MB (127.7 MB total), "Open" access, **no licence named**, citation requested. — [Zenodo 7615394](https://zenodo.org/records/7615394)
- The GitHub URL `github.com/BEbillionaire/Eadro` returned 404 when checked. Use Zenodo. — own check

**AIOps Challenge 2022 (Tsinghua/CCF/CCB): new, partly verified**
- Hipster Shop (Online Boutique) deployment, 40 service instances on 6 nodes; 56 metrics per instance; traces with timestamps and **status codes**; faults injected at service, pod and node level. No download URL or licence was found. A 2023 challenge dataset (50 services, 200 pods) is different. — [Twin-graph AD paper, arXiv 2310.04701](https://arxiv.org/pdf/2310.04701); [failure-diagnosis survey, arXiv 2407.01710](https://arxiv.org/pdf/2407.01710)

**ITBench (IBM, ICML 2025): new; a benchmark harness, not a dataset**
- Agent benchmark with SRE, CISO and FinOps scenarios. The runner deploys environments and **injects faults**. The README lists 6 open SRE scenarios and 21 mechanisms. The paper describes 94 scenarios and the ICML abstract 102. The full suite is IBM-managed; researchers submit outputs. A May 2026 ITBench-AA leaderboard has 59 SRE tasks. — [itbench-hub/ITBench](https://github.com/itbench-hub/ITBench); [arXiv 2502.05352](https://arxiv.org/abs/2502.05352v1); [IBM blog](https://www.research.ibm.com/blog/it-agent-benchmark)
- Repos: [IBM/itbench-sample-scenarios](https://github.com/IBM/itbench-sample-scenarios), [IBM/itbench-sre-agent](https://github.com/IBM/itbench-sre-agent).

**AIOpsLab (Microsoft): new; a runnable framework**
- MIT licence. It deploys microservice environments, injects faults (application-level injector `inject_app.py` plus virtualisation-level; example problem: a Kubernetes TargetPort misconfiguration), generates workloads, and exports telemetry: Prometheus metrics, Filebeat/Logstash logs and traces. Apps: HotelReservation; SocialNetwork referenced. Needs Python ≥ 3.11, Helm, Poetry/pip, and a **kind** cluster or a remote cluster. Docker is needed locally for some injectors. No releases; about 1.0k stars. WSL is not mentioned. — [microsoft/AIOpsLab](https://github.com/microsoft/AIOpsLab)

### Inferences
**Overall ranking for this project (new items only)**

| Rank | Source | Year | Licence | Size | Labelled | Metrics | Practicality (Windows/WSL) |
|---|---|---|---|---|---|---|---|
| 1 | RCAEval RE3 via HF Parquet (update) | 2024-26 | MIT | RE3 about 534 MB | 90 code-level faults, injection time | 1-s latency/error/resource | Download in minutes, pandas/pyarrow on Windows; best effect-size source |
| 2 | AnoMod | 2026 | CC BY 4.0 | 202 MB zip | 4 categories incl. code-level, per-run folders | Prometheus request counts, HTTP status codes, traces | Easy download; schema unverified; the 243 GB raw is not needed |
| 3 | Mozilla Perfherder alerts (see Q3) | 2025 | Zenodo (licence unverified) | about 12M points | 17,989 alerts, triaged true/false | Per-revision perf measurements | Easy CSV; best real "is this a regression?" label noise and effect-size distribution |
| 4 | Flagger + podinfo on kind (see Q4) | — | Apache-2.0 (Flagger) | — | Self-generated, exact | Prometheus request success rate and latency | Runnable in WSL2+kind in about 1 day; gives true canary-vs-primary telemetry |
| 5 | Argo rollouts-demo (see Q4) | — | unclear | — | Self-generated (`bad-*`, `slow-*` images; `ERROR_RATE`, `LATENCY` env) | HTTP 500 rate, latency | Same as Flagger; tunable error and latency effect sizes |
| 6 | MongoDB ICPE 2022 perf dataset | 2022 | unverified | unknown | Change points plus triage decisions | Perf-test results | CSV/Zenodo; good for regression-size priors |
| 7 | Eadro Zenodo | 2023 | none stated | 128 MB | 234 injections, performance faults | KPIs, logs, traces | Quick download; resource faults are a weak proxy (as the existing notes found) |
| 8 | AIOpsLab | 2024-26 | MIT | — | Self-generated | Prometheus | Needs kind + Helm; heavier than Flagger; good if code-level faults are wanted |
| 9 | ITBench | 2025 | open (repo) | — | Scenario ground truth | Varies | Agent-evaluation oriented; little value for observation-model fitting |
| 10 | AIOps 2022 challenge | 2022 | unknown | unknown | Fault records | 56 metrics/instance, traces | Download location not found |

- For fitting O(o | h, c): RCAEval RE3 and AnoMod code-level faults give "regression/critical" effect sizes. Self-generated Flagger/Argo runs give the only data with a genuine **simultaneous canary vs primary split at a known traffic weight**, which is exactly the project's observation structure.
- For out-of-model validation: replay RCAEval/AnoMod post-injection segments as the canary's per-request process, subsampled at stage share s, and the pre-injection segments as control. Report this as "trace-driven evaluation", distinct from the parametric planning model.

### Gaps
- AnoMod: case counts, sampling interval and the injection-timestamp format were not verified (the Zenodo page does not state them). Its paper DOI was not opened.
- Not re-researched this session (no new claims): MicroCERCL; the LEMMA-RCA licence (still secondary-only); a TrainTicket FSE'18 fault-replication dataset; "multi-source" Zenodo datasets beyond Eadro/AnoMod.
- No AIOps 2022 download URL or licence was found.

## Metric anomaly-detection benchmarks with web-service KPIs

### Takeaway
Only the AIOps 2018 KPI dataset (NetManAIOps, MIT on GitHub) is a labelled benchmark drawn from real web-service KPIs. Its exact KPI semantics could not be verified this session. Generic AD benchmarks (TSB-UAD, UCR) label point anomalies in mostly non-service series, so they are of little use for healthy-vs-regression observation models.

### Cited Findings
- AIOps 2018 KPI dataset: repo "2018AIOps: The 1st match for AIOps", folders `Preliminary_dataset` and `Finals_dataset`, MIT licence on the repo. — [NetManAIOps/KPI-Anomaly-Detection](https://github.com/NetManAIOps/KPI-Anomaly-Detection)
- The accompanying paper describes three public AIOps datasets (KPI anomaly detection; root-cause localisation on multi-dimensional data; failure discovery/diagnosis) used in competitions held in 2018, 2019 and 2020. Paper licence CC BY-NC-SA 4.0. Its Table 1 lists per-KPI point counts, anomaly ratios (< 0.1% to about 4%) and spans (about 60-183 days). — [Li et al., arXiv 2208.03938](https://arxiv.org/abs/2208.03938); [search summary](https://deepai.org/publication/constructing-large-scale-real-world-benchmark-datasets-for-aiops)

### Inferences
- KPI 2018 is useful only for the **healthy-noise / evaluation-confounder** side: seasonality and anomaly frequency in real business KPIs. Its labels are point anomalies, not release regressions, and are not tied to deployments.
- The 2019 multi-dimensional RCA dataset (in the same paper) may contain success-rate-style aggregates sliced by dimensions. This is unverified, and worth a look only if time permits.

### Gaps
- Unverified: KPI count (commonly cited as 29), sampling interval (1 or 5 min) and KPI types (success rate, response time, PV). Read arXiv 2208.03938 §3 to confirm.
- TSB-UAD and the UCR anomaly archive were not researched (deprioritised as low relevance). No claims are made.

## Datasets specifically about canary / A-B release comparisons and performance regressions

### Takeaway
No public labelled canary-vs-control release dataset was found, which confirms the plan's statement. The closest real labelled "regression vs not" corpora are performance-testing datasets from CI. **Mozilla Perfherder (2025, 17,989 triaged alerts)** and **MongoDB's ICPE 2022 Data Challenge** (change points plus triage decisions) both give real distributions of regression effect sizes and of false-alarm rates for threshold or change-point detectors.

### Cited Findings
- **Mozilla Perfherder dataset (MSR 2025 data artifact)**:
  - Contents: 5,655 time series across 186 test suites and 5 platforms; about 12M measurements; May 2023 to May 2024; 17,989 alerts in 3,912 alert summaries; 482 linked bugs.
  - Labels: True 56.31% (reassigned, improvement, fixed, backedout, downstream, wontfix); False 12.47% (status "invalid"); Uncertain 31.21% (investigating, untriaged).
  - Format: one CSV per series, plus alerts and bugs CSVs and scripts; granularity is per code revision.
  - Location: Zenodo DOI 10.5281/zenodo.14642238 (record 14642239 also referenced). The licence is not stated on the arXiv page.
  - — [arXiv 2503.16332](https://arxiv.org/html/2503.16332v1)
- **MongoDB performance dataset (ICPE 2022 Data Challenge)**: performance results from hundreds of tests across configurations over multiple years, with computed change points, triage decisions and tickets. Download [doi:10.5281/zenodo.5138516](https://doi.org/10.5281/zenodo.5138516). Size and licence are not stated on the page. — [ICPE 2022 Data Challenge](https://icpe2022.spec.org/tracks-and-submissions/data-challenge-track)
- MongoDB's detector is E-divisive means with engineer triage. The code is open in [mongodb/signal-processing-algorithms](https://github.com/mongodb/signal-processing-algorithms). — [Daly ICPE 2020 slides](https://icpe2020.spec.org/slides/Daly_Use.pdf); [Daly et al. arXiv 2003.00584](https://arxiv.org/pdf/2003.00584v1.pdf)
- Hunter (DataStax) reused the MongoDB dataset to compare change-point methods. — [Hunter, arXiv 2301.03034](https://arxiv.org/pdf/2301.03034)
- A Netflix-style streaming canary A/B experiment on playback delay appears in the anytime-valid linear-models paper. It is the closest to real canary telemetry, but it is a worked example, not a labelled set of bad releases. — [arXiv 2210.08589](https://arxiv.org/pdf/2210.08589)
- The "State of Canary Deployments 2026" report states its figures are modelled estimates, so it is not ground truth. — [Latchkey](https://latchkey.dev/learn/reports/state-of-canary-deployments-2026)

### Inferences
- Mozilla's True/False/Uncertain triage labels give an empirical **false-positive rate of a deployed threshold-style detector** (about 12.5% invalid among triaged alerts, with roughly a third untriaged). This is a credible real-world anchor for baseline-detector noise and for the prior P(alert is real).
- The magnitudes of the true regressions (percent change per alert) could anchor the "regression" effect-size grid in place of an arbitrary ×2-×10. These are CI benchmark runs, not production traffic, so the mapping is analogical. State it as such.

### Gaps
- Licences of the Mozilla and MongoDB Zenodo records were not verified (open the records).
- The Chromium perf dashboard was not researched.
- Whether the arXiv 2210.08589 playback-delay data is downloadable was not checked.

## Runnable testbeds to generate own canary data (Windows/WSL + kind)

### Takeaway
The cheapest way to get **true canary-vs-primary telemetry at a controlled traffic weight with known ground truth** is Flagger + podinfo + flagger-loadtester (or Argo Rollouts + rollouts-demo) on kind in WSL2. Both ship ready-made "bad" behaviours: podinfo has `/status/500` and `/delay/N` endpoints, and Argo's demo has `bad-*` and `slow-*` images. AIOpsLab is the heavier option with application-level faults.

### Cited Findings
- **Flagger** (no mesh: `meshProvider=kubernetes`). Components:
  - podinfo, the target app with an HPA;
  - the `flagger/loadtester` Helm chart, which runs `hey -z 1m -q 10 -c 2 http://podinfo-canary.test:9898/`;
  - Prometheus, installed with `--set prometheus.install=true`.

  Fault injection is done from the loadtester pod with `watch curl http://podinfo-canary.test:9898/status/500` (errors) and `.../delay/1` (latency). Requires Kubernetes ≥ 1.16. kind is not mentioned, but the setup has no special requirements. — [Flagger blue/green tutorial](https://docs.flagger.app/tutorials/kubernetes-blue-green)
- **Argo rollouts-demo**: base colour images (`argoproj/rollouts-demo:yellow`, ...), `bad-*` images with a high error rate and `slow-*` images with high latency. `main.go` reads the env vars `LATENCY` (float, default 0) and `ERROR_RATE` (int, default 0). The code returns HTTP 500 when `rand.Intn(100) >= envErrorRate` (with `ERROR_RATE > 0`), so the effective 500 probability is **(100 − ERROR_RATE)%**, inverted relative to the name. No licence file was visible. — [argoproj/rollouts-demo](https://github.com/argoproj/rollouts-demo); [main.go](https://raw.githubusercontent.com/argoproj/rollouts-demo/master/main.go)
- **AIOpsLab**: kind or a remote cluster, Helm, Python ≥ 3.11, Docker for some injectors. It ships Prometheus, log and trace exporters plus workload generators. — [microsoft/AIOpsLab](https://github.com/microsoft/AIOpsLab)

### Inferences
- **Recipe for this project (1-2 days in WSL2):**
  1. Create a kind cluster.
  2. Install Prometheus and Flagger (or Argo Rollouts) and deploy podinfo or rollouts-demo.
  3. Set the canary weight to each stage (1/5/10/25/50%) manually or via `stepWeights`, with analysis disabled or set to record-only.
  4. Drive load with hey/k6 at a fixed RPS. Inject the fault with a wrapper that makes a fraction p of requests hit `/status/500` or `/delay/x` (podinfo), or set `ERROR_RATE` and `LATENCY` (rollouts-demo; mind the inversion).
  5. Scrape per-window canary and primary request totals, 5xx counts and latency histograms from Prometheus.

  This yields labelled (health, stage) → window statistics, ideal for checking the Binomial/NB exposure model and z/LLR binning.
- Caveat: synthetic error injection reproduces the model's own assumptions (i.i.d. Bernoulli errors). Its value is in validating the **measurement pipeline**: Prometheus rate windows, histogram-quantile noise, and the actual traffic split at low weights (with only 2-3 pods, 1% weights are approximate without a mesh). It does not validate realism. Pair it with RCAEval/AnoMod for realistic fault shapes.
- Running podinfo replicas with Flagger's `meshProvider=kubernetes` does blue/green, not weighted canary. Weighted splits at 1-5% need a mesh or ingress (e.g. NGINX ingress, Gateway API, Istio/Linkerd). This is an inference from Flagger's design; the tutorial fetched was blue/green.

### Gaps
- DeathStarBench, TrainTicket and Online Boutique + Chaos Mesh on kind/WSL were not freshly researched. Resource needs (TrainTicket's about 40+ services) likely exceed a laptop comfortably; unverified.
- The exact Flagger canary-with-ingress tutorial (NGINX/Gateway API) on kind was not fetched. Confirm which provider gives 1% weight granularity.
- The rollouts-demo licence was not found.
