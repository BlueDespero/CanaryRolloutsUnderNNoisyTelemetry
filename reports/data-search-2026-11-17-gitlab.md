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


---
# Round 2 (gitlab.com and handbook.gitlab.com now reachable)

## Canary design and gates (handbook, release docs)
Sources: https://handbook.gitlab.com/handbook/engineering/infrastructure-platforms/environments/canary-stage/ and https://gitlab.com/gitlab-org/release/docs/-/raw/master/general/deploy/auto-deploy.md and .../auto-promote.md
- Traffic share: 5% of main-stage traffic goes to canary by default (cookie `gitlab_canary` overrides); the baseline is 4.7% via HAProxy weights, varying with zones, time of day and which groups use it. Internal GitLab groups are forced onto canary. Canary covers web, API, git over HTTPS, websockets, registry, pages, shell, Gitaly/Praefect (partly); NOT Sidekiq, Redis, Postgres (shared with main, so database/migration bugs hit both).
- Pipeline: auto-deploy package is built hourly; goes staging canary, QA smoke tests on staging, production canary, then a **5-minute baking period ("baking_time" job, "canary checks")**, then promotion to production: manual by a release manager, or automatic if AUTO_PROMOTE is on. Hard conditions to reach production canary: staging QA smoke tests pass, and no change-lock window.
- The exact Apdex/error thresholds for promotion were NOT found in public docs (the runbooks search API needs a login; `deployment-health` runbook path 404). Related public signal: the metric `gitlab_deployment_health:service{env="gprd",stage="cny"}` (seen in issue 3035) and SLO burn-rate alerts titled "Bad canary? The cny stage of the web service has an error-ratio exceeding..." (issues 1682, 1547). Rollback = drain canary with chatops (`/chatops gitlab run canary --disable --production`; the handbook says disabling is disruptive and normally starts with declaring an incident), then a revert or package rollback.

## Events (full machine-readable table: data/gitlab/bad_canary_events.csv, 25 rows)
Of 198 canary-titled issues on the tracker (2019-09 to 2026-10, list via API `?search=canary&in=title`), I read 34 descriptions. Key finding: **most canary alerts are not bad deploys.** Of 25 rows, 12 were change-caused (software, config, release tooling); 13 were abusive traffic, one IP probing, saturation, transients or false alarms. Many other issues are staging/QA/migration pipeline failures that block a deploy before users see it (not read).
Change-caused (iid): 1269, 2203, 3440, 4291, 6372, 6736, 7284, 21535, 21873, 22008, 22299, 22777. Others (not caused by a release): 2488, 2889, 1682, 2037, 2340, 3035, 4644, 5527, 8781, 8327, 17071, 19145, 18289. URL pattern: https://gitlab.com/gitlab-com/gl-infra/production/-/issues/N
Signals: SLO burn-rate alert (error ratio or Apdex) or page in most; humans in some; so detection is a threshold alert plus a human declaring.
Timings where recorded: alert to declared 3-50 min; declared to drain 2-12 min; drain after impact start 7-30 min; revert/rollback 25-70 min after drain. These are slow compared with a 5-minute window decision, because a human drains.

## Numbers attached to issues
Only screenshots (image attachments, e.g. issue 3035 has 3 graphs of canary error burn); no tables of canary vs main error ratio or Apdex. Quantitative values in text: 3440 (canary API Puma error ratio 0.01% to 1.5-2.0%); 3035 (6-hour burn rate failing SLO); 22008 (3.7% error over the past hour); 6372 (~5% of web traffic hit, 5,511 unique IPs). Images under gitlab.com/uploads were not downloaded.

## Updated verdict and next steps
Verdict: useful for labelled events and operational facts (5% share, 5-min bake, drain delays, many false alarms), still not for time series. Next: (1) read the ~100 remaining canary-titled issues for more change-caused events (use page=2 of the listing; JSON per issue); (2) download the 3035-style screenshots only if image reading is wanted; (3) look for the release-tools "canary checks" code for the actual promotion thresholds (gitlab.com/gitlab-org/release-tools, needs unauthenticated raw file URLs, search API is login-gated).
Requests used: about 50 to gitlab.com, 2 to handbook.gitlab.com.
