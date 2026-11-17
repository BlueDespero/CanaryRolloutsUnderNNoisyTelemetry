# Request-level production logs search, 2026-11-17

Goal: real, modern (2015+) production request logs or per-minute aggregates with HTTP status and, ideally, response time. Use: how bursty 5xx counts are minute to minute (over-dispersion against a Binomial), how latency wanders between windows when healthy, and how both scale with traffic.

Dedupe: read `reports/data-search-log.md` and `reports/data-search-2026-11-14-broad.md` first. Already known and not repeated here: IBM Cloud Console anomaly dataset (Zenodo 14062900), Alibaba clusterdata (re-checked below for fields), Azure Public Dataset (re-checked for fields), Wikimedia Grafana, NASA-HTTP.

Method: web search plus Zenodo API and a few fetches. Nothing larger than a few KB was downloaded. Polite (well under 30 requests per host). No IP addresses were extracted.

## Ranked candidates

| # | Candidate | Production? | Status code | Latency | Volume | Period | Size | Licence | Host needed | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **IPFS gateway logs, ipfs.io** (Zenodo 7876622) | Yes: logs of the public ipfs.io gateway, an nginx fleet serving real users (the paper says "one of the most popular gateways") | Yes (`status`) | Yes: `request_time` plus `upstream_response_time` and `upstream_header_time`, ms resolution, plus cache status HIT/MISS | Not stated in the record; a 2-week log of a very busy gateway (tens to hundreds of millions of lines expected, to be confirmed) | 7 to 21 Mar 2022 | 3.9 GB (one tar.bz2) | CC BY 4.0 | zenodo.org (reachable) | **Best fit.** Per-request status and latency, high volume, so minute-level over-dispersion and volume scaling can be measured. Caveat: latency includes content retrieval from a peer-to-peer network on cache misses, so it is wider than a normal web tier. Use cache HIT rows for the "healthy" latency. IPs were removed by the authors. |
| 2 | **EClog, Polish online store access logs** (Chodak, Suchacka, Chawla; Harvard Dataverse DOI 10.7910/DVN/Z834IK) | Yes: real store, anonymised access log | Yes (`ResponseCode`) | No (NCSA combined format has bytes but no time-taken) | 35.2M records | 30 Nov 2019 to 31 May 2020 | one 9.1 GB CSV; one-day sample `eclog_1day.csv` (11 Dec 2019) | Dataverse terms not read (likely CC0) | dataverse.harvard.edu (not reachable: connection refused) | Good for 4xx/5xx burstiness and volume scaling, no latency. Would need the host allowed; sample file is the cheap first step. |
| 3 | **Zaker 2019 "Online Shopping Store - Web Server Logs"** (Iranian site zanbil.ir, Harvard Dataverse) | Yes (nginx logs of a real shop) | Yes | Probably not (default nginx combined) | about 1.6M parsed entries | 22 to 26 Jan 2019 | about 3.5 GB | not read | dataverse.harvard.edu (blocked) | Only 5 days and small volume: weak for burst statistics. Dataverse DOI not confirmed. Second to EClog if the host is allowed. |
| 4 | **Campus web servers, encrypted-web-traffic dataset** (Zenodo 7687642, journal Data in Brief 2022) | Yes: 8 production IIS servers, 800+ sites, a large campus | Yes (IIS event log, status) | Yes (IIS `time-taken`, ms) | not stated | 7 days, 30 Jul to 6 Aug 2021 (summer, low traffic) | Zenodo record holds only the paper PDF; the data files are hosted elsewhere (link not found) | CC BY 4.0 | host of the data files unknown (PMC article pmc.ncbi.nlm.nih.gov was blocked, so the pointer was not read) | Right fields, but data location unknown and only one summer week. Check the paper's data-availability line. |
| 5 | **Anonymised Zenodo Org X / Org Y web logs** (Zenodo 20001206) | Yes: two Indonesian public-sector sites | Yes | Unknown (Apache and OpenLiteSpeed default) | small (2 MB and 390 MB zipped) | Aug to Oct 2025 and Apr 2025 | 392 MB | MIT | zenodo.org | Dominated by attack scans (forensics research), so the error process is not healthy-traffic noise. Low value. |
| 6 | **Alibaba microservice traces 2021 and 2022** | Yes (production, 0.5% sampled) | **No status field** (columns: timestamp, traceid, rpcid, um, rpctype, interface, dm, rt) | Yes (`rt`, ms; values under 1 ms stored as 0) | 20M traces (2021, 12 h); about 13B (2022, 13 days) | 2021, 2022 | 25 GiB for the 2021 call graph | licence not stated on the README | github.com/alibaba (reachable by snippet only; repo not enabled this session) | Latency only. Useful for latency wander and volume scaling per service, not for errors. Known data-quality problems (99.5% of 2021 traces inconsistent with the spec). Zenodo 10475644 is a small 30-second call-rate and response-time series (591 MB zip, CC BY 4.0, reachable) that is easier to use. |
| 7 | **Azure Functions invocation trace 2021** | Yes | **No failure field** (app, function, end time in s, duration in s) | Yes (duration) | large | two weeks from 31 Jan 2021 | not checked | CC BY | github.com/Azure | Latency only, per invocation, serverless durations (not request latency). Timestamps modified. Low fit. |
| 8 | **IBM Cloud Object Storage traces** (SNIA IOTTA key-value 36305) | Yes | Not seen (only GET/PUT/HEAD/DELETE, ms timestamp, size) | No | 1.6 billion requests per trace | 2019 | large | SNIA Trace Data Files licence | iotta.snia.org (does not resolve) | Request counts per ms only, no status or latency from what the SNIA slides list. Not useful for errors. |
| 9 | **IPFS gateway logs, related repo** (SCICO-D-23-00391, github.com) | Yes | Yes | Yes | 80 MB sample | March 2022 | 80 MB sample log | not read | github.com (this repo is not enabled for the session; web fetch works but raw download gave 403) | A ready 80 MB sample of the same logs as candidate 1 plus the parser; useful as the "under 10 MB sample" substitute if the repo is added with `add_repo`. |
| 10 | **Meta Canopy traces 2022** | Yes | not checked | spans | 6.5M traces, one day (21 Dec 2022) | 2022 | not checked | not checked | github.com/facebookresearch (snippet only) | Single day, trace spans: worth a second look only if nothing else works. |
| 11 | **Tor web server logs** (metrics.torproject.org) | Yes | Unknown (probably anonymised, aggregated) | Unlikely | unknown | unknown | unknown | CC0 (assumed) | metrics.torproject.org (does not resolve) | Unchecked. Blocked. |
| 12 | Wikimedia webrequest sampled logs | Yes | Yes | time_firstbyte | big | - | - | - | - | Not public: only 2007 samples, clickstream and pageview aggregates. Dead end. |
| 13 | IEEE DataPort "web response time measurements" | No (browser measurements) | - | per resource | - | - | - | - | needs login | Exclude (not server-side, login). |
| 14 | Kaggle "web server access logs" | mixed | mixed | rarely | - | - | - | - | kaggle.com (connection refused) | Unchecked; most known sets are the 2019 Iranian logs above or synthetic. |
| 15 | LO2v2, Eadro, AnoMod, DeathStarBench, Train-Ticket | No: lab | | | | | | | | Excluded as lab data. |

## Top 3 in detail

### 1. IPFS gateway logs (Zenodo record 7876622)
- Page: https://zenodo.org/records/7876622 ; API: https://zenodo.org/api/records/7876622
- File: `ipfs_gateway_logs_march2022.tar.bz2`, 3,877 MB, CC BY 4.0. Authors (Costa, Leitao, Psaras) removed IP addresses and supplied a map from the replaced ID to country and network number. Do not extract the map; we do not need it.
- Period: 7 to 21 March 2022 (two weeks).
- Line format, confirmed from the authors' parser (`scripts/parsing/gateway.py`, SCICO-D-23-00391): `<ip> - - [ISO time, seconds] "GET path HTTP/1.1" status body_bytes request_length request_time upstream_response_time upstream_header_time cache_status "referer" "user_agent" server_name http_host scheme`. Example shape: status 200, request_time 12.823 s, cache MISS.
- Timestamp resolution is 1 second; latency in seconds with ms precision. A 1-minute or 5-minute count of 5xx and a median or log-mean latency per window are easy to compute.
- Why it fits: real public production traffic, so errors per window with the traffic volume can be compared with Binomial variance, and latency per window against volume. Cache HIT rows give a latency closer to a normal service.
- Cautions: latency for MISS requests is dominated by fetching content from other peers, not by code; the 5xx and 504 timeouts partly reflect network content, not release defects. Check the ratio of 5xx first. Do it with a streaming read (`tar -xjOf`, one pass), keeping only per-minute counts, so the 3.9 GB never sits unpacked.
- Not downloaded.

### 2. EClog, online store access logs (Harvard Dataverse)
- DOI: 10.7910/DVN/Z834IK (https://doi.org/10.7910/DVN/Z834IK). One 9.13 GB CSV and a one-day sample, `eclog_1day.csv` (11 Dec 2019). Fields: IpId, UserId, TimeStamp, HttpMethod, Uri, HttpVersion, ResponseCode, Bytes, Referrer, UserAgent. 35.2M requests, 30 Nov 2019 to 31 May 2020, covering the early COVID lockdown (a traffic-shift test).
- No response time. Needs `dataverse.harvard.edu` allowed. Exact file URLs unknown until the host is reachable: use the Dataverse API `https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/Z834IK`. Licence terms not read.

### 3. Zaker 2019 online shop logs (Harvard Dataverse)
- "Online Shopping Store - Web Server Logs" (zanbil.ir), about 3.5 GB of nginx logs, 22 to 26 Jan 2019, about 1.6M parsed entries. Persistent ID not found by search; look it up by title once Dataverse is reachable. Status code yes, latency probably not. Five days only, so weak for a minute-by-minute burst test. Ranked third mainly because there is nothing else with status codes that is open.

Runner-up for latency: Zenodo 10475644 (Alibaba microservice time and call-rate series, 30-second intervals, 180,000 rows, `dataset-mcr-mt-180000.csv` 33 MB, CC BY 4.0). It has no error field, but the CSV is small enough to test latency wander versus call rate.

## Sources checked
- Zenodo API searches ("access log", "web server logs", "API gateway logs", "CDN logs"): only the IPFS, LO2v2, and Indonesian-logs records were relevant; most results were unrelated.
- Records read through the Zenodo API: 7876622, 20001206, 10475644, 7687642.
- Alibaba clusterdata 2021 README (github.com/alibaba/clusterdata, `cluster-trace-microservices-v2021`): field list confirmed, no status column, no licence on the page.
- Web searches: Iranian e-commerce logs (found, Dataverse unreachable); Alibaba fields; IBM COS traces; Azure Functions 2021 trace fields; production RPC datasets (Meta Canopy, PetShop is lab); Wikimedia webrequest (not public); university web logs (found the campus IIS dataset, Seville 2017 and Charles University 2018 are too old or not modern).
- Not modern or excluded: University of Seville library logs (2017), Charles University student system (2018), Aristotle University search engine (2018), NASA-HTTP 1995.

## Hosts needed (to allow in the session network)
- `dataverse.harvard.edu` (connection refused): EClog (DOI 10.7910/DVN/Z834IK) and the Zaker 2019 logs; gives status codes of real shops.
- `iotta.snia.org`: IBM Cloud Object Storage traces (probably not worth it).
- `metrics.torproject.org`: Tor web server logs metadata (unknown value).
- `kaggle.com`: only if a specific Kaggle set is named.
- `pmc.ncbi.nlm.nih.gov` and `arxiv.org`/`ar5iv.labs.arxiv.org`: only to read the paper pointers for the campus IIS dataset and the IPFS workload paper (log counts).
- `github.com/ScienceofComputerProgramming/SCICO-D-23-00391` via `add_repo`: for the 80 MB sample of the IPFS log (raw download returned 403 for this session).
- `zenodo.org` is already reachable and is enough for the top candidate.

## Suggested next step
Stream-read the IPFS tar.bz2 from Zenodo once (3.9 GB, one pass, saving only per-minute totals: requests, 5xx, 4xx, median and mean log `request_time`, HIT share). That yields the Binomial-vs-observed variance of 5xx by volume and the window-to-window latency spread, with no further host approvals.
