# Canary-only phase of bad MediaWiki releases, 2026-11-16 (round 1)

Follows `data-search-2026-11-15-bad-releases.md` (its table 1 gave 14 train rollbacks; the 5-minute canary-vs-main check over the whole deploy-to-revert period compared the bad version with itself). All times UTC. Deployers are not named.

## Verdict in one paragraph
Goal reached partly. The minutes in which the bad code ran on the canary pods only CAN be read from public data, for 13 of the 15 rollback deploys (2 not found), and I fetched canary-vs-main numbers at 1-minute resolution for all 13. The canary-only phase lasts 1 to 3 minutes, and in the first 1 to 2 of them the canary pods are being replaced, so they serve almost no traffic (0.1k to 27k requests in total, 130.6k over the 13 events, with zero 5xx). No monitored metric on the canary separates from main in that phase. The bad code is visible only later, fleet-wide, in the MediaWiki "exception" error count (2026-10-07) and in 5xx on both canary and main (2026-09-16), i.e. after main already runs the bad version.

## How the canary-only minutes were found (new method)
- Jargon: a "pod" is one container instance serving requests; "mw-web" is the MediaWiki web fleet (about 1600 to 1700 main pods, 22 canary pods = 11 in each of two datacentres); "image" is the packaged code and config a pod runs; "SAL" is the Wikimedia admin log.
- SAL only logs when a scap step finishes (no stage times), and the Phabricator train tasks show stage times only in a rollback excerpt (T438219: testservers, canaries, production stages listed; the production check at 08:19:21 counted 368 errors in 20 s, threshold 150). The scap lines for the canary stage itself are not on the task.
- What works: the kube-state metric `kube_pod_container_info{namespace="mw-web", container="mediawiki-canary-app"|"mediawiki-main-app"}` carries the image tag (e.g. `2026-10-07-081009-publish-83`, the tag is the build time). Counting pods per image tag at 30 s steps shows when the canary pods and the main pods switched to the bad image. Each deploy (train step, backport, rollback) builds its own image, so the tags also give the rollback times.
- Query: `count by (container,image) (kube_pod_container_info{namespace="mw-web",container=~"mediawiki-(main|canary)-app"})`, datasource uid 000000026, step=30.
- Telemetry: the same envoy metrics as before, per minute: `sum by (release) (increase(<metric>{kubernetes_namespace="mw-web", envoy_http_conn_manager_prefix=~"ingress_https_(main|canary)"}[2m]))/2`, step=60. The 2-minute window is needed because the scrape interval leaves gaps with `[1m]`; each value is the average per-minute count over the trailing 2 minutes (so a spike is smeared over 2 points). 1 minute is the finest usable resolution.
- Bad image = the image rolled out in the minutes before the SAL "group1 to X" entry; rollback image = the next image built at the revert. The canary-only phase = from the first canary pod on the bad image to the first main pod on it (main "new" = at least 35 pods).

## Table 1. Events, canary-only minutes and numbers
5xx rate is per 100,000 requests, canary/main. "base" = 25 min to 1 min before the canary got the bad image; "both" = from 2 min after main started, until the canary got the rollback image. Latency ratio = canary mean latency / main mean latency (sum of latency / requests; 3-metric files lack the request-time count, which is 0.99 of requests in the 10-07 file). Source of times for every row: SAL wikiversions entry (see 15 Nov report table 1) plus the image counts in `bad_<date>_images_30s.csv`.

| Event (train task) | Canary on bad image | Main on bad image | Canary-only min | Canary requests / 5xx in canary-only | Canary req per min, base | 5xx base c/m | 5xx both c/m | Lat ratio base | Lat ratio canary-only | Lat ratio both |
|---|---|---|---|---|---|---|---|---|---|---|
| 2025-10-30 (T405681) | 18:03:00 | 18:04:30 | 1.5 | 6.2k / 0 | 14.2k | 0.29/0.41 | 0.00/0.13 | 1.03 | 1.25 | 0.98 |
| 2025-11-12 (T408272) | 10:46:00 | 10:47:30 | 1.5 | 15.8k / 0 | 22.5k | 0.00/0.22 | 0.00/0.19 | 1.08 | 1.05 | 1.04 |
| 2026-01-07 (T408280) | 19:19:00 | 19:20:30 | 1.5 | 10.1k / 0 | 15.0k | 1.32/1.60 | 0.00/0.19 | 1.00 | 0.99 | 0.98 |
| 2026-01-21 (T413803) | 09:06:30 | 09:08:00 | 1.5 | 1.2k / 0 | 14.7k | 2.27/2.24 | 0.89/1.16 | 1.02 | 1.24 | 1.02 |
| 2026-02-04 (T413805) | 09:34:30 | 09:36:00 | 1.5 | 0.1k / 0 | 17.0k | 1.72/1.44 | 0.98/0.29 | 0.98 | 1.08 | 0.99 |
| 2026-02-11 (T413806) | 09:08:00 | 09:09:30 | 1.5 | 7.3k / 0 | 17.2k | 0.00/0.83 | 0.14/0.25 | 0.95 | 0.90 | 1.08 |
| 2026-04-15 (T420482) | 18:12:30 | 18:13:30 | 1.0 | 3.8k / 0 | 17.9k | 1.16/0.61 | 0.29/0.27 | 1.02 | 1.13 | 1.03 |
| 2026-07-01 (T423918) | 08:31:30 | 08:34:30 | 3.0 | 26.8k / 0 | 21.9k | 0.00/0.74 | 0.00/0.10 | 1.03 | 0.91 | 1.11 |
| 2026-07-29 (T430832) | 18:14:00 | 18:15:30 | 1.5 | 22.4k / 0 | 22.4k | 0.37/0.36 | 0.29/0.20 | 0.99 | 1.06 | 1.12 |
| 2026-08-12 (T430834) | 19:19:30 | 19:21:00 | 1.5 | 8.9k / 0 | 19.2k | 0.00/0.32 | 0.31/0.38 | 0.89 | 0.82 | 0.89 |
| 2026-08-26 (T430836) | 08:09:30 | 08:10:30 | 1.0 | 1.1k / 0 | 22.6k | 0.00/0.33 | 0.00/0.14 | 0.98 | 0.92 | 0.95 |
| 2026-09-16 second (T430839) | 11:19:30 | 11:22:30 | 3.0 | 26.5k / 0 | 23.1k | 0.80/0.79 | 6.72/5.52 | 1.56 | 0.95 | 1.40 |
| 2026-10-07 (T438219) | 08:15:30 | 08:16:30 | 1.0 | 0.4k / 0 | 10.5k | 1.78/1.88 | 0.77/0.54 | 1.24 | 1.29 | 1.10 |
| 2026-09-16 first (08:14 to 08:24) | not found | | | | | | | | | |
| 2026-09-30 (T438218) | not found | | | | | | | | | |

For 2026-09-16 first and 2026-09-30 no image change appears at the group1 deploy time (the only new image in the window is the rollback image), so the bad code's own rollout happened outside my windows or without a new image; unresolved (the SAL day-page "d=date time" form did not narrow results, so I could not list scap entries for those hours).

Reading:
- Canary-only phase is 1.0 to 3.0 minutes (median 1.5). The canary pod swap takes about 1 minute (10-07: canary requests 10.2k at 08:14, 9.2k at 08:15, 0.4k at 08:16, 3.3k at 08:17, 9.5k at 08:18), so the canary sees real traffic with the bad code for only 0 to 2 minutes before main follows. Total canary requests in the canary-only minutes: 130.6k, 0 5xx.
- Baseline canary 5xx is 0 to 2.3 per 100k (about 0.3 per minute per 15k requests), so even a doubled error rate would give 0 to 1 extra 5xx in the canary-only minutes. Nothing separates.
- Latency ratios in the canary-only minutes (0.82 to 1.29) overlap the base ratios (0.89 to 1.56); pod replacement (cold caches) moves the canary mean latency, not the bad code.
- In 12 of 13 events the 5xx rate and latency stay in the base range in the "both" phase too; these bugs were PHP warnings or exceptions on specific wikis, not 5xx.
- The exception: 2026-09-16 second (11:19 deploy). 5xx per 100k rises from 0.8 to 6.7 on the canary and from 0.8 to 5.5 on main (main 5xx per minute 1-4 before, 11.7 at 11:27, 23 at 11:28, 40 to 76 later; canary 1 to 4 per minute from 11:25). Fleet exception count rises from 4 to 12 per minute before to 101 at 11:27 and 140 to 170 after 11:30. So here the canary could have separated, but only from about 11:25, i.e. after main began (11:22:30) and after the 3-minute canary-only phase had ended; in the canary-only phase the 5xx count was 0 on 26.5k requests (expected about 1 at the later bad rate).
- 2026-10-07 fleet exception count (`log_mediawiki_servergroup_level_channel_doc_count{channel="exception",level="ERROR",servergroup="kube-mw-web"}`, per minute, whole mw-web fleet, not split by canary): baseline 19 +/- 8 (08:05 to 08:14), 30 and 25 at 08:15 and 08:16 (canary-only), 42 at 08:17, 72 at 08:18, 317 at 08:19, peak 767 at 08:22, back to 32 at 08:26. A canary-only exception filter would expect about 1.4 % of 767 = 11 per minute, but the canary had almost no traffic in 08:16 to 08:17.

## Table 2. Sources checked this round
| Source | URL | Verdict |
|---|---|---|
| Phabricator T438219 (full), T408272, T408280, T413806, T430834, T430839, T438218, T405681, T413803, T430832, T430836, T413805, T420482, T423918 | phabricator.wikimedia.org/T... | Stage times only in T438219 (rollback excerpt) and T408272 (canary check output "Counted 81 error(s) in the last 20 seconds. The threshold is 10." at 11:09:36, a spike on the OLD wmf.1, so the check is fleet-wide Logstash, not per canary). Causes read: T413806 LiquidThreads TypeError and a missing WikimediaEvents class; T430834 missing Wikibase class (T434712); T430839 VisualEditor interface not found, OutputPage TypeError, REST ModuleManager TypeError (T438218 gave no cause) |
| SAL day pages and "q=wikiversions" search | sal.toolforge.org/production?d=2026-10-07, ?q=wikiversions&d=2026-09-17 | Used for group1/group0 times (2026-09-16 pairs confirmed: 08:14/08:24 and 11:24/12:01). No stage-level or scap-start entries; "d" accepts a date only |
| Grafana dashboard search (mediawiki-errors, train, deploy, canary, exception) | grafana.wikimedia.org/api/search | "MediaWiki Deployment Health" (uid c4453121-20d0-4703-b311-13ef259e2423), "MediaWiki Exceptions Alerts" (uid 000000438), "mw-pretrain" (uid blxhtkb) found |
| Dashboard JSON of Deployment Health | /api/dashboards/uid/c4453121-... | Splits envoy 5xx, p50/p75/p99 latency, php-fpm and Apache workers by `release` (main, canary, next, ...) and `deployment` (mw-web, ...). Same data family as already used; no version label |
| Dashboard JSON of MediaWiki Exceptions Alerts | /api/dashboards/uid/000000438 | Exception and fatal counters (`log_mediawiki_servergroup_level_channel_doc_count`, `logstash_mediawiki_events_total`, `mediawiki_fatal_errors_total`) are labelled by servergroup only (kube-mw-web, kube-mw-api-ext, ...), none by canary, version or wiki group; `logstash_mediawiki_events_total` returned no series |
| kube_pod_container_info | Thanos query | New: image tag per pod, separates canary and main pods and gives rollout times |
| Logstash exception count per servergroup | Thanos query | Used for 2026-10-07 and 2026-09-16 (whole fleet) |

## Files saved (gitignored, `data/wikimedia/`)
- `bad_<YYYYMMDD>_images_30s.csv` for 20251030, 20251112, 20260107, 20260121, 20260204, 20260211, 20260415, 20260701, 20260729, 20260812, 20260826, 20260916, 20261007, 20260930. Columns: `unix` (UTC seconds), `container` (`mediawiki-canary-app` or `mediawiki-main-app`), `image_tag`, `pods` (count of pods on that image). The 0916 file covers 07:30 to 12:30 (both rollbacks), 20260930 covers 17:40 to 19:00 (no bad-image rollout found).
- `bad_<YYYYMMDD>_canarystage_1min.csv` for the 13 events in table 1 (the 0916 file is the second rollback, 10:55 to 11:55). Columns: `unix`, `req_<release>`, `err5_<release>`, `lat_sum_<release>` (milliseconds summed over requests), plus `lat_cnt_<release>` in the 20261007 file only; release = canary or main; each value = average per-minute count over the trailing 2 minutes. Windows: 60 to 90 minutes around the canary-only phase (20261007: 07:30 to 09:00).
- `bad_20261007_logstash_errors_1min.csv`, `bad_20260916_logstash_errors_1min.csv`: `unix`, `ERROR_kube-mw-web` = exception-channel ERROR log docs per minute, whole mw-web fleet.
- The older 5-minute `bad_2025...` / `bad_2026...` files from 15 Nov are untouched (the 20261007 canarystage file is new, not a replacement).

## Requests used
Grafana about 75 of 80 (6 dashboard searches, 2 dashboard JSONs, 5 probes, 14 image-count queries, 13 x 3 or 4 telemetry queries, 3 error-count queries; one early 4-metric query was redone with a 2-minute window), all at least 1.2 s apart, User-Agent canary-pomdp-research/1.0. Phabricator 14 pages, SAL about 5, no other hosts. Helper scripts: `/tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/search/` (fetch.py, an.py, tl.py).

## Next leads, ranked
1. The signal exists only at fleet level and after main starts; for the project, model the canary-only phase as what it is: 1 to 3 minutes, 22 pods (1.4 % of pods), traffic about 10 to 25k requests per minute once warm, near zero in the first minute of the swap. Use these measured numbers (and the 5xx base rate 0 to 2 per 100k) as simulator parameters; no further search is needed for that.
2. Per-pod canary data: `by (pod)` envoy 5xx and latency for the 22 canary pods (one query per metric) would give per-pod noise, which is the real observation unit for a canary decision; also the rollout-time series of the 2026-09-16 second event (the only one with a real 5xx effect) at per-pod level.
3. Find the stage times of the 2026-09-16 first and 2026-09-30 events (try the scap job log in the T430839 and T438218 comments, or SAL pages by hour) and check whether they were config-only deploys with no image rollout.
4. A canary-only Logstash view (per host group) is not public in the Prometheus data; if the Logstash/OpenSearch dashboards (logstash.wikimedia.org, needs host) allow anonymous reads, the canary exception rate during the canary stage could be read. Needs host logstash.wikimedia.org.
5. Backport deploys (SAL "Started/Finished scap sync-world", about 10 to 11 minutes each, testservers then canaries then production) follow the same canary-first pattern and are far more numerous; reverted backports (SAL "Revert", "rollback") would add events with the same method.
