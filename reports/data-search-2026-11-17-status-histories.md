# Status-page histories (GitHub, Atlassian) and the VOID, 2026-11-17

Dedupe: checked `data-search-log.md`, `-incident-corpora.md`, `-incident-stats.md`; none covered these three sources. Previously known GitHub numbers (deploy outages 31-70 min in the 2025 availability reports) are blog snippets; this is the first count over the full status feed.

## Access

| Source | Result |
|---|---|
| githubstatus.com | `/api/v2/incidents.json` returns only the latest 50 and ignores `?page`. `/history.json?page=N` returns 3 months per page with name, impact, a text summary and a "start - end UTC" stamp. 14 pages = Jun 2023 to Nov 2026, 698 incidents. About 20 requests. |
| status.atlassian.com | Same API works, but this page lists only 25 incidents (mostly maintenance, impact none) from Jun 2022 to Apr 2025 (pages 1-20). Product pages (jira, confluence) live on other hosts: needs host `jira-software.status.atlassian.com` etc. |
| thevoid.community | **Needs host `www.thevoid.community`**: the bare domain answers 301 to `www`, which the proxy refuses (403). Not read. Fields and download format therefore unknown. |

Files: `data/incidents/github/incidents.csv` (698 rows), `data/incidents/atlassian/incidents.csv` (25 rows), raw `h*.json` beside them (untrusted, read with `python3 -I`; gitignored). Script: scratchpad `search_status/classify.py`.

## Rubric (written before counting; first match wins, on title plus summary text, lower-cased)

1. **change**: deploy*, rollout, rolled out, release(d/s), roll back / rollback, revert*, config(uration) change/update/push, configuration, feature flag, code change, software change, migration, schema change, "a change".
2. **third_party**: upstream, third-party, model provider, external provider, vendor, cloud provider.
3. **capacity**: capacity, load, traffic spike, saturat*, resource exhaust*, memory, cpu, throttl*, rate limit*, overload*.
4. **infra**: hardware, network, datacenter, disk, power, fiber, dns, certificate, storage, database, replica*, failover.
5. **unknown**: none of the above.
- Detection: "auto" if the text says detected/identified/alerted/paged by automated monitoring or alerts; "customer" if it cites customer or user reports; else "unstated".
- Rollback mentioned: roll back / rollback / revert.
- Duration = end minus start of the status stamp (UTC); incidents without an end are dropped from durations.
- Sensitivity (declared after seeing the first result, because "release", "configuration", "a change" are loose): a strict change rubric of deploy*, rolled out, rollback, revert*, config change/update, feature flag, code/software change, migration.

## GitHub (698 incidents, 7 Jun 2023 to 16 Nov 2026)

| Number | Value |
|---|---|
| Impact levels | minor 510, major 117, critical 40, none 23, maintenance 8 |
| Cause class (loose rubric) | change 320 (45.8%), unknown 170, capacity 105, third_party 62, infra 41 |
| Change share, strict rubric | 283 of 698 (40.5%) |
| Change share by impact | minor 43%, major 57%, critical 55% |
| Median duration, change (n=296) | 77 min (mean 155) |
| Median duration, other (n=369) | 66 min (mean 145); unknown 54, capacity 81, third_party 74, infra 66 |
| Median by impact | minor 66, major 72.5, critical 94 min |
| Stated impact window ("between HH:MM and HH:MM"), strict change n=37 / other n=48 | median 88 vs 105 min; quartiles 43-222 vs 51-228 |
| Detection stated | auto 72 (10.3%), customer 5 (0.7%), unstated 621; among change incidents auto 41 of 320 |
| Mentions rollback or revert | 149 (21.3%), all of them in change-class by construction; a stated rollback time appears in only 4 |

## Atlassian (25 incidents)

Too few and wrong kind (18 impact none, 5 maintenance): 1 change, 21 unknown, 2 capacity, 1 infra; median 172 min; no detection stated. Not usable for parameters.

## Caveats

- Status pages show only customer-visible incidents, so the share of changes among all internal incidents is unknown and probably higher; the share among visible ones is a ceiling on what canaries could ever catch but also a floor for customer impact.
- The keyword rubric counts any mention (a fix "released", a rollback as remedy for a non-deploy cause), so change share is an upper bound (45.8% loose) with 40.5% strict; the two bracket the truth within about 5 points. A classifier on text would not separate "caused by" from "fixed by".
- Duration includes detection, mitigation and recovery; the status stamp can run beyond the user-visible outage. Short incidents are probably under-reported.
- Detection is stated in only 11% of texts and mostly in the 2025-26 postmortem style; the denominator is biased towards incidents GitHub chose to explain.

## What it means for our parameters

- Prior of a change-caused bad release: about 40-46% of GitHub's customer-visible incidents involve a deploy or config change. This does not give P(bad | release), which needs the release count; combined with change failure about 5% (Meta, DORA, already logged) it is consistent. Use the 40-46% for the share of outage-minutes that a perfect canary could attack.
- Outage duration: the median change-caused incident lasts 77 min (stated window 88), mean 155, quartiles roughly 45-220 min, versus our 60-minute outage-cost assumption. 60 is below the median and far below the mean; a heavy tail, so a sweep of the cost at 60, 90 and 150 minutes is justified. Critical incidents are longer (94 min).
- Detection: where stated, automated monitoring dominates (72 vs 5), but only about 10% of texts say anything; it supports "telemetry detects, but late" only weakly.
- Rollback: 21% mention one, almost none give timing, so rollback time cannot be calibrated here (the Wikimedia SAL data is better).
- VOID is still open: needs host `www.thevoid.community`.

## Check by Claude (2026-11-17)
Recomputed from `data/incidents/github/incidents.csv`: 698 incidents; change-caused 320 (45.8%), unknown 170, capacity 105, third party 62, infrastructure 41. Median duration of change-caused incidents measured as `resolved` minus `created` (status-page times): **68 min** (n = 320). The 77 min above uses the incident's stated start and end, which can begin before the status page opened. Both are above our 60 minutes, as the report says.
