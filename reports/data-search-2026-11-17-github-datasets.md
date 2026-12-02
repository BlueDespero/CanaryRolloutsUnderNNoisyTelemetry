# Data search 2026-11-17: production datasets on GitHub and arXiv

Scope: the five candidates the 2026-11-14 search could not open. Access this time: raw.githubusercontent.com and `git clone` over github.com worked; api.github.com is blocked ("GitHub access to this repository is not enabled"); www.lemmarca.info is blocked (needs host `www.lemmarca.info`); export.arxiv.org is blocked (needs host `export.arxiv.org`), but arxiv.org abs/pdf/search pages worked. About 25 requests, 1 s apart, User-Agent canary-pomdp-research/1.0. Helper script (stats): `/tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/search_github/stats.py`, run with `python3 -I`.

**Short verdict.** None of these contain deployments, canary-vs-control splits, error counts with a request denominator, or per-minute latency of a service. They are labelled anomaly series from production, useful as a *realism check on false alarms of generic detectors* (use A, weakly) and as *examples of real anomaly shapes* (use B, weakly). The best of them is the Microsoft set (hourly and per-minute service series with labels, MIT licence). The closest to our noise question is the Microsoft "data-ingress-rate" and "mongodb-*" per-minute series, but they are request or query rates, not error rates.

## 1. Microsoft cloud-monitoring-dataset

| Item | Value |
|---|---|
| Production evidence | Yes: "collected from production Microsoft service telemetry" (README). Series are anonymised and scaled. |
| Metrics | 67 series in 9 folders: app crash rate by OS/country (19 series, normalised by launch counts), purchase counts (6), data ingress rate (5), e-commerce API requests/s (1), middle-tier API dependency latency (23, mean latency per dependency), MongoDB queries/s per application (4) and per machine (1), "Service Unavailable" results from a client (1). |
| Resolution / length | Hourly for crash, purchase, API, latency (176 to 6192 points, 6 to 257 days); per minute for ingress, MongoDB, service-unavailable (10 to 14 days, 15,840 to 20,160 points). 225,445 points in all. |
| Labels | Expert-labelled anomaly points (Label 0/1). 299 anomaly segments, 4,555 anomalous points. By folder: crash-1 83, crash-2 67, latency 74, machine rps 25, API 19, purchase 18, ingress 11, mongo app 2, unavailable 0. Typical segment 3 to 30 points (hours or minutes); ingress dips are 49 to 294 minutes long. Some series deliberately have no labels (false-positive tests). |
| Causes | None given (no incident or change text). |
| Licence | MIT. |
| Size | 9.9 MB (125 files). |
| Fetched | Yes: `data/cloud-monitoring-dataset/` |

Stats computed (healthy points only, after removing a 61-point rolling median to take out the slow trend):
- Latency series (hourly means across calls): SD of log-latency 0.04 to 0.39 (median 0.19) for the 17 clean series; six are noisier (0.9 to 13) because of near-zero values. This is hourly averaged, so it understates per-request or per-window spread.
- Per-minute ingress rate: SD of log residual 0.025 to 0.063; Pearson dispersion (variance / mean) 60 to 300 times Poisson, because the counts are in the millions and the variation is slow-wave, not count noise.
- Per-minute MongoDB app query rate: SD of log 0.03 to 0.14.
- Crash counts (hourly, small counts): Pearson dispersion about 1.3 to 12 (median 3.7) for crash-1, i.e. over-dispersed versus Poisson. Crash-2 is mostly zeros (mean under 0.1/h), so dispersion is meaningless.
- Not usable for "errors vs Binomial": no request denominator except crash-1/2 (normalised, denominator hidden).

## 2. Numenta NAB (realKnownCause, realAWSCloudwatch; also realTraffic looked at)

| Item | Value |
|---|---|
| Production evidence | Real series from AWS CloudWatch, a server room, NYC taxis, ad exchange, traffic sensors. Not all web-service. |
| Metrics | realKnownCause (7): CPU under an Auto Scaling misconfiguration, **EC2 request latency before a system failure** (4,032 points, 5 min, 14 days, 3 labelled windows), machine and ambient temperature, taxi counts, two "rogue agent" series. realAWSCloudwatch (17): EC2/RDS CPU, network in, disk write, **ELB request count** (1 series, 5 min, 14 days, 2 windows). |
| Resolution / length | Mostly 5 min, 4 to 78 days; some 1 h or 30 min. |
| Labels | `labels/combined_windows.json`: 1 to 5 windows per series (the window is about 10 percent of the file length divided over the anomalies, so wider than the anomaly itself); 0 for one series. Causes only for the "known cause" files (system failure, misconfiguration, key hold), described in the NAB wiki, not in the data. |
| Licence | The repo LICENSE.txt is an MIT-style permission notice, Copyright Numenta Inc. 2014-2024 (the older NAB was AGPL; the file in master is not). |
| Size | data/ 9.3 MB, labels small. (The repo's results/ folder is 294 MB, deleted, not needed.) |
| Fetched | Yes: `data/NAB/` (data, labels, code; results/ and .git removed). |

Stats: `ec2_request_latency_system_failure` healthy SD of log latency (5-min value, 61-point median removed) = 0.040. ELB request count SD of log 1.07 (very spiky, mean 62 per 5 min). CPU series 0.03 to 0.65 for the stable ones. These are single servers, not fleet aggregates. The unique value is one real latency series ending in a real failure.

## 3. AIOps Challenge 2018 KPI dataset (NetManAIOps)

| Item | Value |
|---|---|
| Production evidence | Yes: KPIs from large internet companies, anonymised, per README and the challenge page (competition.aiops-challenge.com, not opened: not in the allowed host list). The README gives no metric names. |
| Metrics | 26 anonymous KPIs in the preliminary training file, plus a finals set. Looks like a mix of rates (values 0 to 1), counts (to 18,000) and scaled values. The meaning of each KPI is not stated. |
| Resolution / length | 1 min (17 KPIs, 45 to 103 days) or 5 min (9 KPIs, about 30 days). 2.48 million points. |
| Labels | Operator-labelled: 933 anomaly segments, 53,500 anomalous points (2.2 percent). Segment length up to 6,643 minutes; median segment is a few minutes to about an hour. No causes. |
| Licence | MIT (LICENSE in repo, Copyright NetManAIOps_KAD). Data terms in the competition page not read. |
| Size | Preliminary train 99 MB, test 89 MB, finals two zips of 16 MB each (about 212 MB). |
| Fetched | Partly: `data/KPI-Anomaly-Detection/Preliminary_dataset/train.csv` only (95 MiB, to stay under 100 MB). Test file and finals zips not kept. |

Stats: per-minute KPIs have a relative SD of residual (SD / median) of 0.01 to 0.16 for the smooth ones. Because KPI semantics are hidden, I cannot tell error rate from latency, so no Binomial or log-latency dispersion can be stated. Value: a large set of labelled anomalies and "false-alarm" stretches at 1-minute resolution for testing generic detectors.

## 4. mooselab DevOpsDataCollection

A single README that is a **list of links** to other datasets (Google, Alibaba, Azure traces, Loghub, IBM telemetry, Backblaze, NetManAIOps, MongoDB performance data (ICPE 2022: change points, triage decisions, tickets), JMH benchmarks, etc.). It has no data and no deployment or change records of its own; licence not stated; 216 KB. Fetched (README only): `data/DevOpsDataCollection/`. Two links worth a follow-up are already in our log (IBM Zenodo 14062900 and Mozilla). New to our log: the MongoDB ICPE 2022 performance-change dataset (CI performance, not production; same kind as the Mozilla Perfherder data) and the Yahoo S5/Webscope sets (login required, skip).

## 5. ChronoGraph and LEMMA-RCA

| Item | ChronoGraph (arXiv 2509.04449) | LEMMA-RCA (arXiv 2406.05375, CIKM 2026) |
|---|---|---|
| Production | Yes: six months from a large enterprise's microservice platform (Bitdefender, per the repo README) | Mixed: "real-world" faults, but the IT parts are an OpenShift product-review app (6 nodes, 216 pods, 4 fault types, at least 49 h) and a cloud-computing platform on AWS CloudWatch (6 fault types incl. config-change failure, GitOps mistake, cryptojacking). Fault types appear injected or staged on a test platform, so treat as lab-like. Other two sub-datasets are water-treatment plants (SWaT, WADI). |
| Metrics | 708 services, 5 node metrics (CPU, memory, working set, network in/out) at 30-min resolution, 8,005 steps; edges (1,529) carry 8 features including **total requests, latency and 2xx/4xx/5xx counts** | Pod/node metrics (Prometheus, 1 s), KPI latency, error rate and request counts on the cloud-computing set, plus logs. Hundreds of entities. |
| Labels | 17 anomaly segments tied to services, from internal incident reports; no cause categories | Per-fault timestamps and root-cause entities; 10 IT fault types |
| Licence | Apache-2.0 (LICENSE in repo) | Paper and record are CC BY-NC-ND 4.0 / CC BY-ND 4.0: **no commercial use, no derivatives**. Data hosted at www.lemmarca.info, whose licence is in a supplementary file. |
| Size | node_features.json 1.79 GB, three edge files about 1.1 GB each (Git LFS) | 765 GB and 540 GB originals; Zenodo holds only 7.5 kB of documentation |
| Fetched | No (over the 100 MB limit; the edge files, the only ones with request, 5xx and latency, are about 1 GB each) | No (needs host www.lemmarca.info; huge) |

ChronoGraph is the only candidate with 5xx and latency between services in production, but at 30-minute resolution (6 windows of 5 minutes per sample) and only 17 labelled segments. Its edge files could be fetched one part at a time (Git LFS, about 1.1 GB, needs host `media.githubusercontent.com` or `github.com` LFS endpoint; not tried) if we want 30-minute error-rate noise; I would not.

## Verdicts

**Use A (healthy-noise calibration and false alarms).**
- Microsoft ingress and MongoDB minute series: real per-minute noise on request-rate-like series, about 3 to 6 percent SD on log scale after trend removal. Useful only for a sanity check of our telemetry noise; not errors, not per-version.
- Microsoft middle-tier latency (hourly): log SD about 0.04 to 0.4 hourly; consistent with, but coarser than, what we measured from Wikimedia.
- NAB latency (1 series), KPI (anonymous): too thin or unlabeled in meaning. ChronoGraph: too coarse.
- Nothing here beats the Wikimedia canary-vs-main data we already hold for the claim "real error-count dispersion".

**Use B (testing detection on real anomalies).**
- Microsoft (299 segments) and KPI (933 segments) give many labelled real anomalies, but they are demand or system-level shifts, not release regressions, and they have no "this was a bad release" label. We could run our static gates and the belief filter on the series as a generic change detector to compare false-alarm and delay, but that tests anomaly detection, not rollout decisions, so I recommend at most one paragraph or an appendix line.
- LEMMA-RCA has real labelled faults including a configuration-change failure but is huge and blocked; ChronoGraph has 17 labels only.

**Overall.** Do not spend more time here for the paper's main claims. Cite NAB, Microsoft, KPI as context for generic-anomaly benchmarks if the related-work section needs it, and keep Wikimedia as the real-data anchor.

## Hosts needed
- `www.lemmarca.info` (LEMMA-RCA data), `export.arxiv.org` (arXiv API; not needed since arxiv.org pages work), `competition.aiops-challenge.com` (KPI terms and finals), `media.githubusercontent.com` or the github.com LFS endpoint (ChronoGraph edge files, not tried), `api.github.com` (blocked for the session).

## Next steps (optional, in order of value)
1. If wanted, run one script that applies our five static gates and the belief filter to the Microsoft ingress/MongoDB minute series and NAB `ec2_request_latency_system_failure` and reports false alarms per day and detection delay (small, about an hour).
2. Add rows to `reports/data-search-log.md` (below).

## Rows for reports/data-search-log.md
| Microsoft cloud-monitoring-dataset | github.com/microsoft/cloud-monitoring-dataset | 2026-11-17 | 3, 4 (generic) | MIT; 9.9 MB; 67 production series hourly/minute, 299 labelled segments | Fetched to `data/cloud-monitoring-dataset/`; not canary or errors; sanity check only |
| Numenta NAB | github.com/numenta/NAB | 2026-11-17 | 3, 4 (generic) | MIT-style; data 9.3 MB | Fetched to `data/NAB/`; one real latency series with 3 windows |
| AIOps 2018 KPI | github.com/NetManAIOps/KPI-Anomaly-Detection | 2026-11-17 | 3, 4 (generic) | MIT; anonymous KPIs, 1 and 5 min, 933 segments | Train file in `data/KPI-Anomaly-Detection/`; meanings hidden |
| mooselab DevOpsDataCollection | github.com/mooselab/DevOpsDataCollection | 2026-11-17 | — | README of links only | Fetched README; no data; nothing new of value |
| ChronoGraph | arxiv.org/abs/2509.04449, github.com/bit-ml/ChronoGraph | 2026-11-17 | 3 | Apache-2.0; 708 services, 30-min, 17 labels; Git LFS 1.8 GB + 3 x 1.1 GB | Not fetched (size); edge files have 5xx, latency but coarse |
| LEMMA-RCA | arxiv.org/abs/2406.05375, zenodo.org/records/20516735 | 2026-11-17 | 4 | CC BY(-NC)-ND; data on www.lemmarca.info (blocked), 765 GB | Not fetched; lab-like microservice faults |
