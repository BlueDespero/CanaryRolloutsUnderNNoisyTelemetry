# Production telemetry and trace datasets for calibrating the canary simulator (new sources only)

Research date: 2026-11-11. Scope: sources NOT already listed in `research_notes/Canary rollout POMDP project plan/telemetry_data_and_modelling.md` (that note already covers RCAEval, Zenodo 13305663, Nezha, PetShop, GAIA, LEMMA-RCA, AIOps 2020, SMD, Alibaba microservices v2022 (and a one-line mention of v2021), Google Borg 2011/2019, Azure VM 2017/2019, Azure Functions 2019/2021, Azure VM Noise 2024, Loghub, NAB, Yahoo S5, Exathlon, Meta distributed_traces, WorldCup98, Wikimedia public Grafana). Where a listed source has new information, it is flagged "UPDATE".

Bottom line up front: no new public dataset combines per-request latency **and** per-request status codes at production scale. The useful additions are (a) the **Wikimedia pageviews hourly API** for diurnal request-volume shape (tiny, no registration, verified working), (b) **NASA-HTTP 1995** as a small (≈42 MB gz) second source of per-request status codes, (c) the **Huawei Cloud 2023 private serverless trace** for per-second/per-minute request counts paired with mean latency (CC BY 4.0), and (d) field-level details for **Alibaba microservices v2021** (per-call `rt` in ms, 0.5% sampled, about 61 GiB). Baseline 5xx rate and log-latency sigma still have no clean public empirical source and remain assumptions to sweep.

## Which cluster/microservice traces have per-call latency and error/status?

### Takeaway
None of the big cloud traces (Alibaba, Azure, Huawei, Google, Twitter) has a status-code or error field. Per-call latency exists only in Alibaba microservices v2021/v2022 `MS_CallGraph` (`rt`, ms) and Azure Functions 2021 (`duration`, already listed). The Huawei 2023 private trace is the best new source for **request-volume time series at 1 s and 1 min jointly with mean latency**, which suits fitting volume noise/autocorrelation and latency drift, not per-request shape.

### Cited Findings

**Alibaba cluster-trace-microservices-v2021 (UPDATE: field-level detail)**
- Tables: `node` (30 s; cpu/mem), `MS_Metrics`/`MS_Resource` (60 s; per-container cpu/mem), `MS_MCR_RT_Table` (timestamp, msname, msinstanceid, metric, value: consumerRPC/providerRPC/HTTP/MQ call rate (MCR, calls/s) and RT), `MS_CallGraph_Table` (timestamp, traceid, rpcid, um, rpctype, interface, dm, **rt**). — [Alibaba v2021 README](https://github.com/alibaba/clusterdata/blob/master/cluster-trace-microservices-v2021/README.md)
- RT is in milliseconds; values under 1 ms are recorded as 0; for RPC/HTTP the upstream side is positive and the downstream side negative. Call graphs are **sampled at 0.5%**. Span: 12 hours (timestamps 0–43,200,000 ms). — [same README](https://github.com/alibaba/clusterdata/blob/master/cluster-trace-microservices-v2021/README.md)
- **No status or error columns.** Sizes: node 1.1 GiB, MSCallGraph 25 GiB, MSResource 16 GiB, MSRTQps 19 GiB (about 61 GiB total), downloaded with `bash fetchData.sh`, `.tar.gz` parts. No licence stated in the README; users asked to cite the SoCC'21 paper. — [same README](https://github.com/alibaba/clusterdata/blob/master/cluster-trace-microservices-v2021/README.md)
- The SoCC'21 Luo et al. paper's heavy-tail finding is about **call-graph size** (about 10% of graphs have >40 stages), not response time; RT was reported as degraded by high host CPU. — [CDS Macau abstract](https://cds-macau.github.io/publication/conference-paper/characterizing-microservice-dependency-and-performance-alibaba-trace-analysis); [Murat Demirbas summary](https://hn.jakechampion.name/reader/http://muratbuffalo.blogspot.com/2023/03/characterizing-microservice-dependency.html)

**Alibaba clusterdata — newer releases (UPDATE: new since the plan)**
- The repo now also lists cluster-trace-gpu-v2023, gpu-v2025 (150+ DLRM inference services), gpu-v2026 (six-month Alibaba Serverless GPU trace, up to 155,410 GPUs), **cluster-trace-v2026-GenAI (GenTD26: stable-diffusion serving across application/middleware/infrastructure layers, with application-layer end-to-end latency)**, cluster-trace-v2026-maas (six months of production LLM inference) and v2026-spot-gpu. None is described as containing error or status codes. — [alibaba/clusterdata](https://github.com/alibaba/clusterdata)

**Azure Public Dataset (UPDATE: full current list)**
- Additions beyond the listed ones: AzureTracesForPacking2020, AzureFunctionsBlobDataset2020, **AzureLLMInferenceDataset2023** (11 Nov 2023; input/output tokens for two LLM services), **AzureLLMInferenceDataset2024** (one week, May 2024), **AzureLMMInferenceDataset2025** (one week, Oct 2024; images, input/output tokens per request), **GitHubCopilotCodingAgentDataset2026** (1–7 June 2026; ~301K sessions; LLM call metadata, tool calls, token accounting, cache behaviour), AzureGreenSKUFramework2023. — [Azure/AzurePublicDataset](https://github.com/Azure/AzurePublicDataset)
- There is **no Azure Functions 2023/2024 trace** in the repo; the Functions traces are 2019, 2020 (blob) and 2021. No dataset has an error field; LLM traces have token counts and arrival timestamps but no latency. Files are now hosted as GitHub Release assets (old Azure Blob URLs redirect). Repo licences CC-BY-4.0 and MIT. — [Azure/AzurePublicDataset](https://github.com/Azure/AzurePublicDataset)

**Huawei Cloud serverless traces (NEW) — sir-lab/data-release, CC BY 4.0**
- Huawei Public 2023 (SoCC'23 "How Does It Function?"): 26 days, 5,093 functions, one availability zone, **only `requests_minute`** (invocations per minute), files `day_00.csv`…`day_25.csv`, Google Drive download. — [README_data_release_2023](https://github.com/sir-lab/data-release/blob/main/README_data_release_2023.md)
- Huawei Private 2023: 200 functions, 141 days of data over 235 days; metrics **per second and per minute**: requests (count), function delay (mean execution time across pods), platform delay (mean scheduling/network overhead); per minute only: CPU %, memory %, CPU/memory limits, instance count. Latency is **mean only, no percentiles**; no errors/failures. Units of delay not stated. Per-minute requests = sum of per-second; per-minute delays = mean over 60 s. — [README_data_release_2023](https://github.com/sir-lab/data-release/blob/main/README_data_release_2023.md)
- The two 2023 traces together span over 7 months and over 1.4 trillion invocations. — [arXiv 2312.10127](https://arxiv.org/abs/2312.10127)
- Huawei Public cold-start traces 2025 (EuroSys 2025, "Serverless Cold Starts and Where to Find Them"): 31 days, 5 regions, about 85 billion requests, 11.9 million cold starts, 19 metrics per function; fields include hashed function/user/request IDs, execution time, CPU and memory. — [sir-lab/data-release](https://github.com/sir-lab/data-release); [arXiv 2410.06145](https://arxiv.org/html/2410.06145v1)
- File sizes are not stated on the repo pages; zip archives, the README suggests 7-Zip to extract selectively. Licence CC BY 4.0. — [sir-lab/data-release](https://github.com/sir-lab/data-release)

**Twitter cache traces (NEW, low relevance)**
- Anonymised production traces from 153 in-memory cache clusters (OSDI'20, Yang, Yue, Rashmi); per-request rows with timestamp, anonymised key, key size, value size, client id, operation, TTL; zstd-compressed; CC-BY; mirrors at CMU/SNIA. **No latency, no status.** — [twitter/cache-trace](https://github.com/twitter/cache-trace); [USENIX OSDI'20](https://www.usenix.org/conference/osdi20/presentation/yang)

### Inferences
- **Request volume R and its noise:** Huawei Private 2023 per-second requests aggregated to the simulator's window length (1–5 min) give a direct empirical estimate of window-to-window volume variance, a Poisson vs over-dispersed check on counts, and AR(1) coefficients — for 200 real production functions, freely licensed. This is the cleanest new source for the "n_c = sR" exposure model's R process. **[modelling suggestion]**
- **Latency drift (window-level random effect):** Huawei per-minute mean function delay gives the window-level log-mean wander and its autocorrelation for a healthy service, i.e. the shared drift term, though not per-request σ. **[modelling suggestion]**
- **Per-request log-latency σ:** Alibaba v2021 MSCallGraph `rt` is the only new per-call latency source; filter one (interface, dm) pair with many calls, take log(rt) for rt ≥ 1 ms, and fit σ. The 1-ms floor (rt < 1 ms → 0) truncates fast calls, so drop zeros or fit a censored log-normal. The 25 GiB call-graph table is in parts, so download only a few parts on a laptop. **[modelling suggestion]**
- Azure LLM/LMM/Copilot and Alibaba 2026 GenAI/MaaS traces are about AI serving, not web services; skip unless an LLM-serving framing is wanted.

### Gaps
- Huawei 2023/2025 file sizes and the delay unit (ms vs s) were not documented on the pages read; check after download.
- Alibaba v2021/v2022 licence is not stated in the READMEs.
- Not checked (no claims): IBM Docker registry / IBM Cloud Object Storage traces, Meta Kangaroo/CacheLib traces, Google Borg 2019 field updates, DeathStarBench-derived trace releases, SNIA IOTTA beyond the Twitter mirror.

## Which public HTTP/web-server logs or CDN logs give status-code rates, latency and diurnal load?

### Takeaway
Two practical new sources: **NASA-HTTP 1995** (3.46 M requests, per-request status code, 42 MB gz, freely redistributable, no latency) as a smaller WorldCup98 alternative, and the **Wikimedia pageviews REST API** (hourly, back to July 2015, no registration) for diurnal and weekly volume shape. No freely downloadable public log with per-request latency at production scale was found.

### Cited Findings

**NASA-HTTP (Internet Traffic Archive) — NEW**
- Two months (July and August 1995) of all HTTP requests to the NASA Kennedy Space Center web server; ASCII, one line per request: host, timestamp (1-s resolution, −0400), request, **HTTP reply code**, bytes. 3,461,612 requests. July: 20.7 MB gz / 205.2 MB raw; August: 21.8 MB gz / 167.8 MB raw. No latency field. Gap from ~14:52 on 1 Aug to ~04:36 on 3 Aug 1995 (server down, Hurricane Erin). "May be freely redistributed"; users asked to limit analysis to general traffic patterns. The page has internal inconsistencies about duration ("two week period" vs two months). — [ITA NASA-HTTP](https://ita.ee.lbl.gov/html/contrib/NASA-HTTP.html)
- ClarkNet-HTTP (two weeks, Aug–Sep 1995, Baltimore–Washington ISP), EPA-HTTP and SDSC-HTTP are sibling ITA traces with the same Common Log Format including reply code. — [ITA ClarkNet-HTTP](https://ita.ee.lbl.gov/html/contrib/ClarkNet-HTTP.html); [ITA trace list](https://ita.ee.lbl.gov/html/traces.html)

**Wikimedia pageviews REST API — NEW (verified live)**
- The Wikimedia Analytics API page-view endpoints serve data from 1 July 2015; content CC BY-SA 4.0. — [Wikimedia Analytics API reference](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/reference/page-views.html)
- **[own analysis]** A query to `https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/en.wikipedia/all-access/user/hourly/2025010600/2025010800` returned 49 hourly counts for English Wikipedia (user agents only). Range 8,014,817 (08 UTC, 7 Jan) to 13,364,610 (02 UTC, 6 Jan): **peak/trough ratio ≈ 1.67**. Trough each day at 07–09 UTC, plateau 16–21 UTC. Largest hour-to-hour change observed ≈ −14.6% (04→05 UTC); most changes are a few percent. — [Wikimedia pageviews API](https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/en.wikipedia/all-access/user/hourly/2025010600/2025010800)
- Bulk hourly dump files exist under dumps.wikimedia.org (project, page, count per hour); old `pagecounts` formats are deprecated and included crawlers. — [Research:Page view/Background](https://meta.wikimedia.org/wiki/Research:Page_view/Background); [pagecounts-ez (deprecated)](https://ftp.sunet.se/mirror/wikimedia.org/other/pagecounts-ez/index.html)
- WikiBench 2007 trace (10% sample of all Wikipedia requests, 19 Sep 2007–2 Jan 2008; fields: count, unix timestamp, URL, DB-update flag) is not reliably downloadable: one course page says it is kept on a university server and is about 1.5 TB per month. — [Phabricator T128132](https://phabricator.wikimedia.org/T128132); [UMass CS691 datasets](https://people.cs.umass.edu/~arun/691/datasets/wikipedia.html)

**Wikimedia Grafana / SLOs (UPDATE)**
- Public Grafana has "MediaWiki Action API Summary" and "Breakdown" dashboards (grafana.wikimedia.org/d/000000002); SLOs are tracked in Pyrra (slo.wikimedia.org). One Pyrra config for a backend API uses a 98.5% target over 4 weeks with a 10 s latency cutoff; an older guideline asked new services for at least 95% availability and 95% of requests under a latency threshold; a dashboard proposal suggested 95% of requests returning 2xx/3xx/4xx and 90% under 1000 ms. — [Phabricator search results incl. T254916, T407503](https://phabricator.wikimedia.org/T254916); [Pyrra puppet class (abstract_wikipedia)](https://doc.wikimedia.org/puppet/puppet_classes/profile_3A_3Apyrra_3A_3Afilesystem_3A_3Aslos_3A_3Aabstract_wikipedia.html)
- A Phabricator comment states mean MediaWiki backend latency rose about 60% between October and December 2025 (search snippet only, not read in full). — [Phabricator transaction](https://phabricator.wikimedia.org/transactions/detail/PHID-XACT-TASK-6eidgfpliioviuu/)

**Grafana Play / demo Prometheus (NEW, not recommended)**
- Grafana's public play instance exposes a `grafanacloud-play-prom` source with a QuickPizza demo counter `quickpizza_server_http_requests_total` carrying a status label. This is synthetic load on a demo app, not production. — [Grafana Learning Hub: queries](https://grafana.com/docs/learning-hub/basic-alerting/02-name-and-query/06-queries/)

**Kaggle web logs**
- I could not verify the commonly cited Kaggle "zanbil.ir" e-commerce access log (size, fields, licence) in this session; search found only unrelated or synthetic logs (e.g. a Hugging Face synthetic web-server log set with a response-time column). — [Hugging Face web-server-logs (synthetic)](https://huggingface.co/datasets/linaaaaaaaaaaaaa/web-server-logs)

### Inferences
- **Diurnal shape for the evaluation simulator:** use R(t) = R̄·(1 + A·sin(2πt/24h + φ)) with A ≈ 0.25 (peak/trough 1.67 ⇒ A = (1.67−1)/(1.67+1) ≈ 0.25) from the en.wikipedia hourly series, as a stated example of a large consumer service; a global audience flattens diurnality, so regional services would have larger A. One `curl`/`requests` call per week of data, no download burden. **[modelling suggestion; A computed from the 2-day sample above]**
- With 1-hour volume changes of a few percent, at a 5-minute decision window the volume is nearly constant within a canary stage; diurnal effects matter only for multi-hour bakes. This argues for keeping diurnality in the evaluation simulator only. **[inference]**
- **5xx dispersion:** NASA-HTTP is small enough to parse on a laptop in seconds and gives per-minute 5xx (and 4xx) counts against request counts; fit Binomial vs Beta-Binomial/NB with exposure, as a cross-check on WorldCup98. Caveat: a 1995 static-file server; 5xx there is mostly server overload, not application bugs. **[modelling suggestion]**

### Gaps
- No public, freely downloadable HTTP log with per-request **latency** and status at production scale was found.
- Whether Wikimedia Grafana panels for 5xx rate/latency can be exported anonymously (e.g. via the Grafana API) was not tested.
- Not checked: Calgary/Saskatchewan ITA logs, CAIDA, Cloudflare Radar HTTP status aggregates.

## Published empirical distributions of service latency and 5xx baseline rates

### Takeaway
This round found no new primary source giving a fitted log-normal σ for production service latency or a measured baseline 5xx rate. The best evidence remains the already-listed sources (Mielke, Tail at Scale, Netflix sequential testing) plus SLO targets, which bound acceptable error rates rather than measure them.

### Cited Findings
- Wikimedia SLO practice uses availability targets of about 95–98.5% for internal/backend services (see above), far looser than the 99.9% example in the Google SRE book already in the plan. — [Pyrra puppet class](https://doc.wikimedia.org/puppet/puppet_classes/profile_3A_3Apyrra_3A_3Afilesystem_3A_3Aslos_3A_3Aabstract_wikipedia.html); [Phabricator T254916](https://phabricator.wikimedia.org/T254916)
- Luo et al. (Alibaba v2021) characterise heavy tails in call-graph size, and RT sensitivity to CPU interference, but the sources read do not give a fitted RT distribution. — [CDS Macau abstract](https://cds-macau.github.io/publication/conference-paper/characterizing-microservice-dependency-and-performance-alibaba-trace-analysis)

### Inferences
- An SLO is a ceiling, not a typical rate. A healthy-service baseline 5xx rate of 0.01–0.5% per request, swept, stays consistent with 99.5–99.9% SLOs and with the plan's 0.05–0.5% grid. **[modelling suggestion, not measured]**
- σ_log should be measured from Alibaba v2021 `rt` or Azure Functions 2021 `duration` rather than taken from literature; until then sweep σ_log ∈ {0.3, 0.5, 1.0}. **[modelling suggestion]**

### Gaps
- No public measurement of production baseline 5xx rate per request was found; no paper found reporting σ of log-latency for microservices. Both remain assumptions or must be computed from the traces above.
- Dean & Barroso "The Tail at Scale" primary text and the full Luo et al. paper were not read in this session.

## Practicality summary (Windows laptop)

| Source | Calibrates | Access | Size | Laptop? |
|---|---|---|---|---|
| Wikimedia pageviews API (hourly) | Diurnal/weekly shape of R | REST, no registration, CC BY-SA | KB per query | Yes, trivial |
| NASA-HTTP 1995 | Per-minute 5xx/4xx counts vs volume; over-dispersion | Direct download, freely redistributable | 42 MB gz / 373 MB raw | Yes |
| ClarkNet / EPA / SDSC (ITA) | Same as NASA, cross-check | Direct download | Small | Yes |
| Huawei Private 2023 (sir-lab) | Per-second/per-minute request counts, mean latency drift, AR(1) | Google Drive links, CC BY 4.0 | Not stated (per-metric folders, 235 daily CSVs) | Likely yes (download only requests + function delay) |
| Huawei Public 2023 | Per-minute request counts for 5,093 functions | Google Drive, CC BY 4.0 | Not stated | Likely yes |
| Huawei cold-start 2025 | Per-function execution time; cold-start tail | CC BY 4.0 | Not stated | Check first |
| Alibaba microservices v2021 | Per-call rt (ms) ⇒ log-latency σ; call rates | `fetchData.sh`, no licence stated | ~61 GiB (CallGraph 25 GiB) | Only a few parts |
| Azure LLM/LMM 2023–2025, Copilot 2026 | Not relevant (token traces) | GitHub releases | — | — |
| Twitter cache-trace | Not relevant (no latency/status) | CC-BY, mirrors | Large | No |
| Alibaba 2026 GenAI (GenTD26) | E2E latency of an AI serving app (optional) | GitHub | Not checked | Unknown |
