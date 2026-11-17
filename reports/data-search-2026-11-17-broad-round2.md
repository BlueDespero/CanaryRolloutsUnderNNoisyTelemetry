# Broad data search round 2, 2026-11-17

Read first: `reports/data-search-log.md` and report titles. Nothing already logged is repeated. Probes: web search (about 8 queries), Zenodo API via curl (worked, about 12 queries), Zenodo/GitHub metadata only. No downloads. Verdict in one line: **no new source of kind A or B; two minor kind-C/D-adjacent leads and one lab dataset. Any of them is only an EXTRA test.**

## Ranked table

| # | Candidate | Kind | Production? | Size | Licence | Host needed | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | Cloud Uptime Archive (Zenodo 14712442) | C (outage start/end/severity per service) | Operator-reported and user-reported outages, real; no telemetry, no change labels | files of 0.5-170 KB | MIT | zenodo.org (reachable) | Low value: outage frequency/duration by service only; cannot say which outages were release-caused |
| 2 | OpenRCA (github.com/microsoft/OpenRCA, MIT; ICLR 2025) | A/B (KPI time series, traces, logs with root-cause labels) | Described as real-system telemetry (telecom, bank, market); provenance not verified, secondhand | 64 GB, 80 GB disk advised | MIT code; data licence not seen | Data is on Google Drive (host not tried) | Probably not worth it: size, RCA labels not release labels, no canary/control split |
| 3 | Per-Endpoint Microservice Anomaly Dataset (Zenodo 24097673, Nov 2026) | A-like (15 s windows, server-side RED metrics per endpoint, fault labels) | Lab: Train-Ticket with fault injection, 26 runs | 23,244 window records (processed); raw zips 0.2-0.6 GB each | CC BY 4.0 | zenodo.org | Lab only; overlaps AnoMod/Eadro/RCAEval in role; a small processed file could give fault effect sizes at 15 s |
| 4 | CrUX (BigQuery, History API) | A-like (RUM latency histograms per origin) | Real, but monthly/weekly aggregates; no error rate, no versions | huge | CC BY-SA style (check) | BigQuery / chromeuxreport.googleapis.com (404 at root, key needed) | Not useful: too coarse, no errors |
| 5 | Cloudflare Radar, HTTP Archive (har.fyi) | A/C | Real, aggregates only | - | - | radar.cloudflare.com, har.fyi (proxy refused, needs hosts) | Not reached; internet-level traffic and page-weight stats, no deployments; low expected fit |
| 6 | Zenodo 14599141 Microservice Metrics Dataset | - | Code-quality metrics of open-source microservice repos | 0.8 MB | CC BY 4.0 | zenodo.org | Not useful (static code metrics) |
| 7 | Zenodo 24217071 (38,001 issue reports with fix commits and timestamps) | C (indirect) | Real open-source issue trackers | 56 MB | CC BY 4.0 | zenodo.org | Not useful: bugs, not rollouts |

## Top 3 details

1. **Cloud Uptime Archive**: https://zenodo.org/records/14712442 . One CSV per service/source (for example `Netflix_user_reported.csv`, `Facebook_user_reported.csv`, `atlassian_global-status_operator_reported.csv`) with columns start time, end time, severity 0-1. Use: how often and how long real outages last, user-perceived vs operator-reported (operators under-report). Cannot be tied to releases. Cheap to fetch (under 1 MB total per file).
2. **OpenRCA**: https://github.com/microsoft/OpenRCA (README fetched via raw.githubusercontent.com). Benchmark of KPI series, trace graphs and logs with human-verified root cause labels (per a search summary). Data via Google Drive link in the README (not tried). Only worth it if a later round needs real (non-injected) fault effect sizes; check provenance in the paper first.
3. **Per-Endpoint Microservice Anomaly Dataset**: https://zenodo.org/records/24097673 . Lab fault injection (HTTP delay, patch, kill pod) on Train-Ticket, 15 s windows, 40 columns (server RED, client side, fault label), CC BY 4.0. Marginal: same class as RCAEval/AnoMod already logged.

## Dead ends (add to the log)

- Web searches: Zenodo/ICSE-FSE-MSR artifacts with production change plus telemetry (only IBM Cloud 14062900, AnoMod, RCAEval returned, all logged); per-app-version crash/ANR open datasets (only vendor dashboards: Google Play Console, Amazon App Stability with 2% crash and 0.47% ANR thresholds, Embrace, New Relic, Dynatrace, bitdrift); Huawei/Alibaba/Tencent released change-event datasets (none; Alibaba clusterdata already logged; Event Center and WeData are products); feature-flag/experimentation guardrail data from LaunchDarkly, Datadog, Optimizely, Spotify Confidence (docs only, no data); Microsoft ExP, Netflix, LinkedIn public experiment data (none).
- Zenodo API queries returning nothing relevant: "canary rollout", "release regression production telemetry", "web service request logs 5xx", "online controlled experiments", "software update rollout telemetry crash".
- Datadog ARFBench (63 incidents, 142 series): blog only, no release seen. ORCA-bench (Traversal, 1,079 RCA tasks), Cloud-OpsBench (arXiv 2603.00468, synthetic digital twin): RCA benchmarks, not rollouts.
- WebFetch to zenodo.org fails (DNS); curl through the proxy works. radar.cloudflare.com and har.fyi were refused by the proxy (need hosts).
- CrUX: no error rates, monthly or 28-day aggregates only.

## Next steps

- Nothing here justifies a download for the fit/test split. If an extra test is wanted, the cheapest is Cloud Uptime Archive for outage-duration statistics (kind C), plus the earlier leads already logged (IBM Cloud 14062900 slices, GitLab canary issues).
- To close the remaining gap (production per-version telemetry), the only untried reachable-after-allowlisting routes are Ubuntu phased updates, Firefox crash-stats, and Cloudflare Radar; ask for the hosts radar.cloudflare.com and har.fyi if those categories are wanted.
