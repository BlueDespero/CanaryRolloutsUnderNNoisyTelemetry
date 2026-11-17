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

---
# Round 3: all canary issues, counted (gitlab.com v4 API, about 15 more requests)

Full table: `data/gitlab/canary_issues_classified.csv` (640 rows: iid, date, title, severity, RootCause label, kind, cause class, how it was classified, signal, drained?, alert-to-drain minutes, URL). Listing: `.../gl-infra%2Fproduction/issues?search=canary` and `search=cny`, `in=title`, paginated, then title filtered by regex "canar|cny": **640 issues, 2019-09 to 2026-10**.

## Rubric (fixed, applied by a script; read it as a rough, auditable first pass)
Kind: **planned_change** (a labelled change request or "[C2]/[GPRD]" style title: not an alert); **deploy_pipeline_failure** (title mentions QA, smoke, E2E, migration, deploy, pipeline, k8s, readiness, chatops: blocks a deploy before or without users seeing it); **user_facing_alert** (everything else: error ratio, Apdex, latency, 500s, assets, features broken on canary).
Cause: **change** (RootCause label Software-Change, Config-Change, Feature-Flag, Release-Compatibility, DB-Migration, Known-Software-Issue; or a deploy-pipeline failure; or a description naming a revert, rollback or deploy), **external** (Malicious-Traffic, Naive-Traffic, External-Dependency, or DDoS/abuse words), **capacity** (Saturation label or CPU/saturation title), **transient** (Flaky-Test label or "false alarm, transient, short, dip, spike, intermittent"), **unknown**.
Signal: from title: Apdex, error ratio, other SLO, QA tests, pipeline, otherwise human report. Drained: the description mentions draining or disabling canary (a floor: many descriptions have no timeline). Alert-to-drain minutes: first page/alert/declared time to first drain time in the description timeline, where both exist.
Basis counts: **258 classified by RootCause label, 66 by description text, 316 by title only** (those are weakest; the "unknown" bucket is largest there).

## Per year, user_facing_alert only (355 issues)
| Year | Alerts | Change-caused | External | Capacity | Transient | Unknown | Drain mentioned | Median alert-to-drain (n) |
|---|---|---|---|---|---|---|---|---|
| 2019 (Sep-Dec) | 12 | 2 (17%) | 0 | 0 | 3 | 7 | 2 (17%) | 6 min (1) |
| 2020 | 68 | 11 (16%) | 2 | 5 | 7 | 43 | 8 (12%) | 20 min (3) |
| 2021 | 46 | 16 (35%) | 5 | 12 | 0 | 13 | 6 (13%) | 61 min (2) |
| 2022 | 46 | 22 (48%) | 5 | 3 | 0 | 16 | 1 (2%) | 12 min (1) |
| 2023 | 40 | 19 (48%) | 7 | 7 | 1 | 6 | 2 (5%) | none |
| 2024 | 27 | 14 (52%) | 5 | 0 | 0 | 8 | 1 (4%) | none |
| 2025 | 60 | 17 (28%) | 4 | 4 | 14 | 21 | 2 (3%) | none |
| 2026 (to Oct) | 56 | 16 (29%) | 4 | 1 | 7 | 28 | 2 (4%) | none |
| All | 355 | 117 (33%) | 32 (9%) | 32 (9%) | 32 (9%) | 142 (40%) | 24 (7%) | 7 values total |
Also: 195 deploy-pipeline failures (mostly QA smoke tests, migrations, k8s deploys on staging-canary or production-canary; about 80% change-related, i.e. bad packages caught before or at canary) and 90 planned changes (capacity, routing). Totals by year for all kinds: 2019 27, 2020 80, 2021 60, 2022 107, 2023 87, 2024 57, 2025 111, 2026 104 (counts are of the title-filtered set).

How to read it: roughly a third of user-facing canary alerts have a change cause, so about two thirds are not bad releases (traffic, saturation, transients, unknown). The unknown bucket (40%) is mostly short issues with no root-cause label, so the true change share is probably between 33% and about 55%. Median times are not usable: only 7 issues have both times parseable; individually they range 6 to 61 min (consistent with round 2: drains are manual and slow). Severity: severity::3 is the mode (200 of 395 labelled).

## Promotion-gate code (gitlab.com/gitlab-org/release-tools, public raw files)
- Production status checks: https://gitlab.com/gitlab-org/release-tools/-/raw/master/lib/release_tools/promotion/production_status.rb : `ALL_CHECKS = active_incidents, change_requests, gitlab_deployment_health, orchestrator_status`, and the promotion check passes only if every check is "fine" (`checks.all?(&:fine?)`).
- Health query: https://gitlab.com/gitlab-org/release-tools/-/raw/master/lib/release_tools/prometheus/service_health.rb : `last_over_time(gitlab_deployment_health:service{env="gprd", type=~"api|git|web|sidekiq|kas"}[5m])`; value 1 = ok, 0 = trouble, per stage (`cny`/`main`) and type. The check (https://gitlab.com/gitlab-org/release-tools/-/raw/master/lib/release_tools/promotion/checks/gitlab_deployment_health.rb) is fine only if at least one series is ok and **every** service is ok. So the gate is a boolean per service, not a number in this code.
- Canary-up check (canary not drained): https://gitlab.com/gitlab-org/release-tools/-/raw/master/lib/release_tools/promotion/checks/canary_up.rb : HAProxy backend `canary_.*` status UP averaged over nodes; THRESHOLD = 0.5 (down when fewer than half the nodes see it UP).
- NOT found: the numeric Apdex and error-ratio thresholds inside `gitlab_deployment_health:service` itself. It is a Prometheus/Mimir recording rule in gitlab-com/runbooks (jsonnet); I could not locate the file without the search API (login-gated) and did not guess further. Issue 3035 (2020) calls it the 6-hour burn-rate based deployment health. Next step: browse gitlab.com/gitlab-com/runbooks/-/tree/master/libsonnet/recording-rules (it exists) for a "deployment-health" rule file.
- Baking time: 5-minute `baking_time` job (auto-promote doc, round 2).

## Request budget
About 66 requests to gitlab.com in total across rounds 1 to 3 (slightly above the ~60 guideline, all paced at least 1 s apart); no further requests needed for this task.
