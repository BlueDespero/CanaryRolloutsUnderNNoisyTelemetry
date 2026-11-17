# Data search 2026-11-17: GitLab.com canary

Verdict: **maybe, for labelled bad-canary events only. No telemetry is reachable.**

## What GitLab's canary is
- A separate "cny" (canary) stage of servers in production. Requests with the cookie `gitlab_canary=true` (opt-in via a handbook switch) and some configured paths go there. Another source says about 5% of web traffic (a third-party mirror, unverified; the incident 6372 below says "up to 5% of web traffic"). No official share found.
- Order: staging canary deploy, QA smoke tests, production canary, then production. Canary metrics carry `stage=cny`.
- Gate thresholds (Apdex, error ratio) and dwell time were NOT found in the pages I could read. Release docs: https://gitlab.com/gitlab-org/release/docs/-/raw/master/general/deploy/canary.md
- Rollback is mostly manual: an on-call engineer drains the canary with `/chatops gitlab run canary --disable --gprd` (drain, wait 60 s, maintenance), then a revert MR or package rollback follows.

## What is reachable
- dashboards.gitlab.net: no DNS here (host not allowed). Earlier log: GitLab says its metrics need a company login anyway, so likely not anonymous. Telemetry (query 2 and 4 of the task): **not obtained**.
- handbook.gitlab.com: not allowed. Needs host handbook.gitlab.com (canary-stage page, gate details).
- gitlab.com **works through WebFetch** (not curl): the public v4 API, e.g. `https://gitlab.com/api/v4/projects/gitlab-com%2Fgl-infra%2Fproduction/issues?search=canary&in=title&per_page=100&state=all` and `.../issues/<iid>` (description has timelines). Results were truncated (855k chars; page with offset 100000 continues).

## Bad-event table (UTC; all from the production issue tracker, https://gitlab.com/gitlab-com/gl-infra/production/-/issues/N)
| Date | Issue | Timeline | Cause |
|---|---|---|---|
| 2020-05-29 | 2203 | canary deploy 08:19, declared 09:07, drained 09:19, revert merged ~00:44 next day | Rails upgrade changed CSRF token format |
| 2022-02-17 | 6372 | errors ~10:15, declared 10:23, drained 10:30, mitigated 10:37; ~5% of web traffic hit, 13 min | code read new column on stale cache, no feature flag |
| 2022-03-31 | 6736 | 50x from 07:53, paged 07:54, declared 08:03, canary drained 08:05 (back 08:25), pipeline stopped 08:15 | chart bump changed port names, load balancer reconfig |
| 2022-06-20 | 7284 | new Gitaly package 16:51, CPU climb 16:53, declared 17:27, drained 17:33, rollback 18:09, recovered 18:56 | Gitaly change burning CPU |
| 2021-11-22 | 5952 | declared 13:52, mitigated 17:31; deploy rollback "in progress"; canary undrained next day 16:13 | saturation (ties to deploy unclear) |
| 2026-05-06 | 22008 | created 18:37; canary error rate 3.7%; forced drain, config reverted (no times) | config routed canary away from NGINX |
| 2026-06-11 | 22299 | assets not loading on canary; retried pipeline (no times) | token failure skipped assets job |
| 2026-08-24 | 22777 | KAS deploy failing; rolled back, done 21:59 | not read in full |

Other canary-titled 2026 incidents (not read; many are pipeline/migration failures on canary, i.e. deploy blocked before users were hit): 23284 (2026-10-19), 23123, 22902, 22710, 22662, 22636, 22548, 21955, 21873 (2026-04-23, JS bundle missing in canary). Also older leads seen only as titles: 5541, 5032, 2072, 2576, 17602. So the count is about 8 detailed + ~14 leads, near the 10-30 target if the leads are read.

## Numbers fetched
None for canary vs main (no telemetry access). Only timings above: detection-to-drain about 2-14 min in the cases with times (6372: 7; 6736: 2 after declaring; 7284: 6; 2203: 12).

## Sources checked
- docs.gitlab.com canary deployments: Kubernetes Auto Deploy feature, NOT GitLab.com's canary; irrelevant.
- runbooks `docs/uncategorized/canary.md`: stub only.
- gitlab.com API issues: useful.
- dashboards.gitlab.net, handbook.gitlab.com, awskws.duckdns.org (mirror of GitLab blog): blocked.

## Hosts needed
- dashboards.gitlab.net: `/api/search`, `/api/datasources` (only if anonymous access exists; likely login-gated).
- handbook.gitlab.com: canary stage page and deployment gates (also about.gitlab.com/blog "continuously deploying the largest GitLab instance").
- Direct gitlab.com (for curl/scripted pagination; WebFetch already works).

## Files saved
None (data/gitlab/ empty: no telemetry).

## Next steps (ranked)
1. Read the remaining canary-titled issues with WebFetch (with `&offset`/page=2) and the 2026 ones for timelines; get 10-30 rows.
2. Allow dashboards.gitlab.net and test anonymous access once.
3. Allow handbook.gitlab.com for the gate thresholds and dwell time.
4. Use the labelled events only as detection-latency/cause evidence; Wikimedia stays the source of telemetry.
