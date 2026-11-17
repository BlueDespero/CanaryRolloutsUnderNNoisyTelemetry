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
