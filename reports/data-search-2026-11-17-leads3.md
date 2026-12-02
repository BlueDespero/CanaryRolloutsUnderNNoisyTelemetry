# Leads round 3b, 2026-11-17: Wikimedia 06-02 outage, other reverts, Ubuntu halts, Firefox usage

Extra TEST data only (never fit data). All times UTC. No names of people.

## Verdict
1. The 2026-06-02 16:18 outage was NOT a deploy. SAL has no deploy or config sync between 16:10 (end of the hCaptcha revert) and 18:19 other than database pool changes. The timing matches a database replica being re-pooled in section s2 (a canary-free, non-release event). Cause is probable, not confirmed (no incident page exists).
2. The 10 other reverted backports (#19-#28): the bad change was never a scap backport. Every SAL phrase search of the original title returns only the revert, so they shipped with the weekly train (their canary phase is a train event).
3. Ubuntu before 2022-06: 35 more monthly ubuntu-release archives read; only 2 halted packages found (both long-stuck). Total stays about 10 dated halts, not 20+. Launchpad and ubuntu-devel give nothing.
4. Firefox usage per version: not obtainable on reachable hosts; see URLs below.

## Lead 1. 2026-06-02 16:18 fleet outage
Per-minute data (bp_20260602_canarystage_1min.csv, mw-web): main 5xx per minute (of about 800k requests) and mean latency (ms), canary 5xx.
| Minute | main 5xx | canary 5xx | latency main / canary ms |
|---|---|---|---|
| 16:17 | 0 | 0 | 185 / 185 |
| 16:18 | 1 | 0 | 349 / 326 |
| 16:19 | 61,376 | 0 | 2405 / 2346 |
| 16:21 | 192,470 (22%) | 0 | 3245 / 3612 |
| 16:23 | 2 | 0 | 748 / 870 |
| 16:27 | 89,810 | 5,801 | 3498 / 3540 |
| 16:29 | 166,533 | 1,828 | 3767 / 4343 |
| 16:31 | 44,591 | 5 | 2689 / 2062 |
| 16:36 | 4 | 0 | 328 / 769 (canary latency still high, 16:32-16:40) |
Two waves (16:18-16:22, 16:26-16:31), pods did not change image (only image 2026-06-02-150303 plus the revert image at 16:06 on canary; no new image after).

What SAL (sal.toolforge.org/production?d=2026-06-02, 4 pages) shows 15:55-16:40:
| Time | Event |
|---|---|
| 15:58 | dbctl: depool db1197 (T426633, maintenance), section s2 |
| 16:03-16:10 | revert backport of hCaptcha (T403829), finished 16:10 |
| 16:05:27 | dbctl repool db1197 at load 30 (paste P93590) |
| 16:15:35 | repool load 30 to 75 (P93591) |
| 16:25:43 | repool 75 to 225 (P93593) |
| 16:35:51 | repool 225 to 300 (P93594) |
| 16:36 | depool of another s2 replica (db1229) |
Outage waves start 3 min after the 75 step and 1 min after the 225 step. Candidate cause: cold replica serving s2 reads, slowing requests fleet-wide. No incident report: wikitech has only 7 Incidents/2026 pages (2026-02-23 ml-serve, 05-13 wdqs, 10-21 PHP security update); T426633 is login-gated. Not release-caused; no canary stage. Use as a fleet-wide latency/5xx incident, where canary showed 0 5xx in wave 1 (a canary blind spot, different traffic mix) and 3 to 10 percent of main's rate in wave 2.
Saved: data/wikitech/P93589,P93590,P93591,P93593,P93594 (.txt raw), T426633.html (login page, useless), ps_2026_06.json.

## Lead 2. Reverts #19-#28
SAL phrase search (page 0, fewer than 50 hits each) of the original change title:
| # | Original change | Result | Revert (SAL) | Likely train |
|---|---|---|---|---|
| 19 | lcobucci/jwt 4.3.0 (T416456) | only the revert | 2026-02-05 00:30 | wmf.14 |
| 20 | WebAuthn serialize (T417022) | only revert | 2026-02-10 17:47 | wmf.15 |
| 21 | Language namespace (T415619) | revert bundled | 2026-01-27 23:38 | wmf.13 |
| 22 | DivisionByZero bitrate (T415169) | only revert | 2026-01-22 09:10 | wmf.12 (jobs, not web) |
| 23 | OutputPageBeforeHTML (T409367) | only revert | 2025-11-06 09:24 | 1.46 wmf.1/2 |
| 24 | ApiEditPage (T426751) | only revert | 2026-05-20 12:17 | 1.47 wmf.3 |
| 25 | LockManager (T434596) | only revert | 2026-08-12 14:33 | 1.47 wmf.14/15 |
| 26 | REST lexemes (T434712) | only revert | 2026-08-13 08:47 | train (already a round 1 train bad release) |
| 27 | Parsoid temp section (T419721) | only revert | 2026-03-11 20:10 | wmf.18-20 |
| 28 | Parsoid thumbnail sizing (T417828) | only revert | 2026-02-18 21:49 | wmf.16 |
(#18 virtual domains, T435305: only the two reverts, 2026-08-19 11:20 and 16:06.)
So no new backport canary events. These are train releases; #19 and #20 plausibly coincide with the already fetched trains 20260204 and 20260211 (not verified: needs the train group times per wmf version). Next step: map each wmf version to SAL wikiversions times and the pod image, 4 Grafana queries per event (about 40, budget available).

## Lead 3. Ubuntu halts before 2022-06
Read ubuntu-release monthly .txt.gz for 2019-07 to 2022-05 (34 files, data/ubuntu_halts2/rel/). Only halt evidence:
| Package | Version | Release | Date | Note |
|---|---|---|---|---|
| unity-control-center | 15.04.0+16.04.20171130-0ubuntu1 | xenial | listed 2021-05-19 as not phasing (halted since about 2018) | fully phased by override 2021-06-07 |
| nautilus | 1:3.26.4-0~ubuntu18.04.5 | bionic | same thread | same override |
The rest of the "phas" hits are policy threads (point releases and partial phasing, 2021-02 and 2021-05/06). The auto-mail is not archived, so halts are not listed. ubuntu-devel 2024-September has 0 "phasing" mentions where ubuntu-release has halts; ubuntu-sru-bugs is 404. Launchpad API full-text searches ("phasing stopped", "Phased-Update-Percentage", tag regression-update) return noise; the phased-updater code opens no bugs (its own TODO). One hit: bug 1687623 (2017, linux-4.4.0-77.98 phased update in -updates only). Total reachable: about 10 dated halts. Needs host: git.launchpad.net (override CSV) or errors.ubuntu.com.

## Lead 4. Firefox usage per version (web search only; host blocked, not bypassed)
- Public Data Report: https://data.firefox.com/ (dashboards under /dashboard/user-activity, /dashboard/usage-behavior, /dashboard/hardware). It gives weekly aggregate active users by OS and country, and a "latest version" uptake series; the 2018 launch descriptions say it shows how long users take to move to the latest version. I could not confirm per-version daily counts for 151.0-159.0; the web search found no such table. Fields to look for: weekly date, share of users on the latest release, per-OS MAU.
- Better candidate: Mission Control API https://missioncontrol.telemetry.mozilla.org/api/v1/aggregates/ (per version crash rate per usage hour) and its source data. Liveness unverified.
- Decision for the user: allow data.firefox.com and missioncontrol.telemetry.mozilla.org; low expected value for per-version adoption.

## Requests used
SAL 4 pages (day) ; wikitech API 4 (2 rate-limited 429-style: stop using it); Phabricator 9 pages/pastes; lists.ubuntu.com 38; Launchpad API 12 (several timeouts); Grafana 0; web search 1. All at least 1.2 s apart, User-Agent canary-pomdp-research/1.0.
Scripts: /tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/search_leads3/day.py.

## Firefox usage (appended 2026-11-17 after hosts were allowed)
Verdict: neither host gives per-version daily usage. missioncontrol.telemetry.mozilla.org returns 301 to mozilla.cloud.looker.com/dashboards/918 (Looker, blocked: 403; the old /api/v1/aggregates/ API is gone). data.firefox.com gives only WEEKLY worldwide desktop aggregates, no per-version series; the only version-related field is the share of clients on the latest version.
Calls (static JSON, found by reading the site's JS; 10 requests): `https://data.firefox.com/datasets/desktop/user-activity/index.json` (lists metrics and 300 weekly dates, latest 2026-11-09), then `https://data.firefox.com/datasets/desktop/user-activity/Worldwide/<metric>/index.json` with metric = `pct_latest_version` (unit %, "running the latest version or greater, for that week"), `MAU` (clients active in 28 days, desktop AND mobile), `avg_daily_usage(hours)` (hours per day per client), also `avg_intensity`, `pct_new_user`. Other regions: replace Worldwide by a country name. Saved: data/mozilla_usage/ua_*.json, firefox_usage_weekly.csv (week_start, measure, value, unit), index and JS files.
Proxy for usage on the newest version, per day: MAU x pct_latest(week of that day)/100 x avg hours (million client-hours per day). Weaknesses: MAU includes mobile (so the denominator is too large by an unknown, roughly constant factor), weeks are coarse, and pct_latest drops when the NEXT release ships (so days after the next release, marked in bold below in effect, are invalid: 154.0 from d6, 155.0 from d6, 156.0 onward d6, etc. show 100x jumps). Crashes = crashes_all from data/mozilla/crashes_<v>.csv summed per UTC day (hours with no row count 0); d0 = release day (partial day).
Crashes per day d0..d9, and crashes per million proxy client-hours (use only the first 5 to 6 days):
| Version | release | crashes d0..d9 | pct_latest of week d0 / d9 | crashes per million hours d0..d9 (proxy) |
| 151.0 | 2026-05-19 | 1275 6960 8012 3384 1254 886 1138 922 601 467 | 44.1 / 65.4 | 2.54 13.86 15.96 6.74 2.50 1.76 1.54 1.25 0.82 0.63 |
| 152.0 | 2026-06-16 | 2085 9459 10863 4115 1528 1040 1577 1084 805 625 | 43.4 / 65.7 | 4.10 18.60 21.36 8.09 3.00 2.05 2.06 1.41 1.05 0.81 |
| 153.0 | 2026-07-21 | 1314 6789 8935 10246 8593 8890 13057 13815 10418 7080 | 41.3 / 61.9 | 2.77 14.33 18.85 21.62 18.13 18.76 18.50 19.58 14.76 10.03 |
| 154.0 | 2026-08-18 | 955 6114 9658 12313 10453 10316 15226 14052 10609 5784 | 46.1 / 5.3 | 1.82 11.68 18.45 23.52 19.97 19.71 250.97 231.62 174.87 95.34 |
| 155.0 | 2026-09-01 | 854 5275 8467 8844 3089 1699 2435 1708 1059 777 | 40.0 / 4.6 | 1.91 11.77 18.90 19.74 6.90 3.79 47.42 33.26 20.62 15.13 |
| 156.0 | 2026-09-15 | 900 5813 9543 12865 11255 11867 15786 15447 11436 5961 | 47.2 / 9.4 | 1.69 10.89 17.87 24.09 21.08 22.23 144.59 141.49 104.75 54.60 |
| 157.0 | 2026-09-29 | 2753 10095 13324 14146 11743 11629 17172 16637 11793 6176 | 45.7 / 4.8 | 5.18 18.99 25.06 26.61 22.09 21.87 304.49 295.01 209.11 109.51 |
| 158.0 | 2026-10-13 | 1178 7130 12096 13543 11476 12073 16589 16389 10670 5712 | 48.4 / 8.0 | 2.07 12.53 21.25 23.79 20.16 21.21 176.11 173.99 113.27 60.64 |
| 159.0 | 2026-10-27 | 1085 5949 10024 12491 11177 11334 16409 16651 12382 6922 | 49.5 / 4.4 | 1.87 10.27 17.31 21.57 19.30 19.57 320.30 325.02 241.69 135.11 |
Reading: for 151.0 (first row) the rate climbs from 2.5 on d0 to about 16 per million hours on d2 as users adopt the update, then falls to 0.6 by d9; the rise and fall mostly follows how many crashes are reported against how fast the weekly pct_latest changes, so the proxy is not a clean rate. 153.0 stays at 14 to 22 for 9 days (the next release is 14 days later, no flip), 152.0 and 151.0 decay, which matches their crash counts. Conclusion: usable only as a weekly adoption share, not as a per-version denominator; a per-version denominator would need the Looker dashboard (mozilla.cloud.looker.com/dashboards/918, needs that host and probably login).
Requests: data.firefox.com 10, missioncontrol 2. Script: scratchpad/search_leads3/ff.py.
