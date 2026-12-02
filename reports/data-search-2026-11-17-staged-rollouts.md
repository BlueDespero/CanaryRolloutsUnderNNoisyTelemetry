# Data search 2026-11-17: staged rollouts of client software (Firefox, Ubuntu)

**Round 2 update (hosts now allowed): verdict useful for Firefox, thin for Ubuntu. See the Round 2 section at the end; it supersedes the claims below marked snippet-only.**

**Round 1 verdict: maybe, blocked.** Process facts found via web search only. No data could be fetched: crash-stats.mozilla.org, wiki.mozilla.org, hearsum.ca and product-details.mozilla.org are not on the allowlist (WebFetch: "getaddrinfo ENOTFOUND"; a direct curl to crash-stats was refused by the sandbox, so I did not retry it). Nothing saved under data/mozilla/.

## 1. How Firefox staged rollout works (search snippets only; the pages themselves were not opened)
- Desktop release: update offered to 25% of update requests for about 24 h, then evaluated, then 100% (about 48 h total) if no blocker. Source: Mozilla channel meeting notes, wiki.mozilla.org/Firefox/Channels/Meetings/2022-10-18; older release-day checklist (RelManArchive/Release_Days); Ben Hearsum, hearsum.ca/posts/streamlining-throttled-rollout-of-firefox-releases/ (describes the manual version: set rate 25%, wait, adjust; later streamlined, details not read).
- Dot releases (unplanned fixes) also go out at 25% for general users, with 100% for users already on the broken version. Examples: 151.0.1 (meeting 2026-05-21, "top crash and an incident fix", raise to 100% once stable); 140.0.1 (meeting 2025-06-26, "bump to 100% tomorrow pending stability").
- Android: Google Play staged rollout starting at 10%, to 100% after 48 h with no critical issues. iOS 149.1: phased rollout from 2026-03-29 (meeting 2026-03-26).
- Metrics watched: crash incidence (release channel quoted as 1.04% on 2026-05-21), top-crash lists (Socorro), incident bugs. Decision by release management (a release manager) in the weekly channel meeting. Stage count is small (25% then 100%), so it is a coarse canary: 2 stages, not 6.
- Evidence of a pause: meeting 2022-10-20 says the 108 release was "paused yesterday" for a bug. Meetings in 2020 say crash patterns "shouldn't stand in the way of full rollout" (healthy comparisons).

## 2. Public queryability (unverified, host blocked)
- Socorro SuperSearch: crash-stats.mozilla.org/api/SuperSearch/ (docs: /documentation/supersearch/api/). Anonymous JSON, facets by version, date histogram. I could not confirm `_histogram.date` syntax, current anonymous rate limits, or date-range limits (a 2016 bug suggests range limits around a year). An old bug 858247 added a rate limiter. Query to try once allowed: `?product=Firefox&version=151.0.1&_histogram.date=version&_results_number=0&date=>=2026-05-21`.
- Usage denominator (usage hours, ADI): not found public in Socorro; Mozilla telemetry dashboards (Mission Control, see the log) status unknown. Without denominator, only crash counts and the share between versions are usable, which is weak for a rate.

## 3. Candidate events (from search results; dates are meeting dates, not verified against the pages)
| Version | Date | Type | Link |
|---|---|---|---|
| 151.0.1 | 2026-05-21 | Bad: dot release at 25%, top crash + incident | wiki.mozilla.org/Firefox/Channels/Meetings/2026-05-21 |
| 140.0.1 | 2025-06 | Bad: dot release at 25%, startup crash (DLL injection), two 140.0 incidents | .../Meetings/2025-06-26 |
| 140.0.2 | 2025-06/07 | Bad: Windows startup crash fix | chipp.in news item |
| 153.0.1 | 2026-07-28 | Bad: Windows startup crash after incomplete update | firefox.com/firefox/153.0.1/releasenotes/ |
| 152 (Raptor Lake crash loop) | 2026-06 | Bad (partly hardware), fix coming | piunikaweb.com/2026/06/18/ |
| 108 | 2022-10 | Paused for a bug | .../Meetings/2022-10-20 |
| 2020 releases (Jan-Mar) | 2020 | Good: crashes "very sane", full rollout | .../Meetings/2020-01-14, 2020-02-13, 2020-03-12 |
Only 4-6 events, well under the 10-30 target. Real list would come from product-details.mozilla.org (release dates; dot releases = x.y.1) cross-checked with Bugzilla; host blocked. No fetched numbers.

## 4. Lead 2: Ubuntu phased updates (more promising structurally)
- Process: SRU updates roll out gradually via Phased-Update-Percentage; errors.ubuntu.com error tracker auto-halts (sets 0%) on a spike of crash reports for the new version or a wholly new crash; manual halts by developers. Sources: ubuntu.com/project/docs/SRU/howto/phasing/, wiki.ubuntu.com/ErrorTracker/PhasedUpdates, documentation.ubuntu.com/project/maintainers/AA/aa-phasing-sru-updates/.
- Public status: phased-updates.ubuntu.com (generated 2026-10-07) and ubuntu-archive-team.ubuntu.com/phased-updates.html list each package's phasing percentage and halts. Halt example: focal update-manager, Sept 2024 (lists.ubuntu.com/archives/ubuntu-release/2024-September/006253.html). Possible labelled bad/good dataset (halted vs completed) with rollout percentage over time. Not fetched: hosts blocked.

## Sources checked
| Source | Verdict |
|---|---|
| crash-stats.mozilla.org SuperSearch (already in log) | Needs host; unfetched |
| wiki.mozilla.org channel meetings | Useful via search snippets; needs host to read |
| hearsum.ca throttle post | Needs host |
| bugzilla 858247, 1280214 (snippets) | Rate limit / range limit background only |
| Ubuntu phasing docs and reports | Useful; needs hosts |

## Hosts needed
- crash-stats.mozilla.org: SuperSearch per-version daily/hourly crash counts.
- product-details.mozilla.org: release dates JSON (firefox.json, firefox_history_*.json).
- wiki.mozilla.org: channel meeting notes (rollout and halt records).
- bugzilla.mozilla.org: dot-release and incident bugs.
- phased-updates.ubuntu.com, ubuntu-archive-team.ubuntu.com, lists.ubuntu.com, errors.ubuntu.com: Ubuntu phasing and halts.

## Files saved
None.

## Next steps (ranked)
1. Allow crash-stats.mozilla.org + product-details.mozilla.org; pull daily crash counts by version for 151.0/151.0.1, 140.0/140.0.1/140.0.2, 153.0/153.0.1 and good majors; check anonymous limits.
2. Allow wiki.mozilla.org; scrape the 2025-2026 channel meetings for rollout and halt statements to build a 10-30 event list.
3. Allow the Ubuntu hosts; scrape phased-updates report for halted vs completed packages.
4. Accept the limitation: 2-stage rollout and no usage denominator make Firefox a weak fit for the 6-stage POMDP; its value is crash-spike effect sizes and good/bad labels.


## Round 2 (2026-11-17, hosts allowed): what is now verified

### Firefox, verified against wiki.mozilla.org channel-meeting pages (fetched, 15 pages) and product-details
- Process confirmed in the notes: dot releases go "live @ 25% general rollout and 100% for users on the broken version", then "bumping to 100% pending stability". Planned releases go to 25%, then 100%. iOS uses phased rollout starting at 03:00 UTC on a stated date. Each weekly meeting records "release crash incidence" (percent of users with a crash, about 1.0-1.3%) with weekly change in percentage points: this is the public stability number.
- Verified bad or held events (meeting date, quote):
  | Event | Date | Note |
  |---|---|---|
  | 140.0 | 2025-06-26 | "rollout never bumped to 100% and remained throttled at 0%"; 140.0.1 unplanned at 25% (crash from third-party DLL injection) |
  | 151.0 | 2026-05-21 | "remained throttled at 0%"; 151.0.1 unplanned at 25%, "top crash and an incident fix" |
  | 152.0.3 | 2026-06-25 | unplanned release at 25% (100% for users on 152.0.x) |
  | 152 beta b1 | 2026-05-21 | beta rollout halted for a crash-reporter incident (beta, not release) |
  | 147.0.2 | 2026-01-22 | unplanned dot release at 100% |
  | 153.0.1 | 2026-07-30 meeting | Android-only dot release planned "for a top crash" |
  Also from product-details (unplanned-looking quick dots, no meeting read): 138.0.1, 139.0.1, 142.0.1, 143.0.1, 144.0.2, 145.0.1, 146.0.1, 147.0.1, 148.0.2, 149.0.2, 150.0.1, 152.0.1 within 1-3 days of the major. These are not all crash-caused; snippet or list-level only. Total verified halted/unplanned: about 6; list-level candidates: about 12. Reaching 10+ is met only counting unverified candidates.
- Good comparison (meeting says no unplanned driver): 146.1 era (2025-12-18 "no driver for an unplanned dot release"), 150 (2026-04-30), 148.0.2 era (2026-03-12 "no dot release on the radar"), 154 (2026-08-13).
- Bugzilla not queried (time); recommended next.

### Socorro SuperSearch: works anonymously
- Query used (about 30 requests, 2 s apart, no key): `https://crash-stats.mozilla.org/api/SuperSearch/?product=Firefox&release_channel=release&version=151.0.1&date=>=2026-05-21&date=<2026-05-31&_histogram.date=process_type&_histogram_interval.date=1h&_results_number=0`. Returns hourly counts split by process type. No rate-limit error seen.
- Retention limit: only data since about 2026-04-20 is returned (versions 140-149 return 0 hits; 150.0 returns 0 because it shipped 04-21 before the window start). So 140.0 (a held release) cannot be fetched.
- Counts are sampled (Socorro keeps a fraction of release crashes), so they are relative, not absolute. Process type "browser" came back 0 in all rows; only "content" and totals are meaningful (field naming probably "parent"; not checked).
- Denominator: none public in Socorro. Only the weekly "crash incidence %" in meeting notes (per channel, not per version).
- Saved (data/mozilla/, gitignored), hourly crashes for 10 days after release, columns hour_utc, crashes_all, crashes_browser, crashes_content:
  bad-ish: crashes_151.0.csv (24.9k total, throttled 0% then 151.0.1), crashes_152.0.csv (33.2k), crashes_151.0.1.csv (75k, 25% rollout), crashes_152.0.1.csv (100k), crashes_153.0.1.csv (91k);
  comparison: crashes_153.0, 154.0, 155.0, 156.0, 157.0, 158.0, 159.0 (89k-115k each).
  Empty fetches removed. Note: a release's crash curve mostly shows ramp of adoption (update share), not a clean rate; use ratio to other versions the same hour for the health signal.

### Ubuntu phased updates: thin
- phased-updates.ubuntu.com is a live snapshot only (generated 2026-11-16 16:26 UTC): 17 packages in progress, 1 halted (drkonqi 6.6.6-0ubuntu0.1 on resolute, "0% of users (was 10%)", error bucket 08d19e, 102 days). Columns: update percentage, rate increase, errors, days. Percentages seen 20-70% after 3-6 days, which implies about 10 percentage points per day (inferred, docs not read). The page says phasing stops on an increased crash rate or an error seen only with the new version.
- No history on this host, so 20+ halted and 20+ completed cannot be collected from it. The archive-team history page (ubuntu-archive-team.ubuntu.com/phased-updates.html, an older dated snapshot) and lists.ubuntu.com "Package Phasing Stopped" mails are on other hosts. Needs hosts: ubuntu-archive-team.ubuntu.com, lists.ubuntu.com (halt mails by month), ubuntu.com (phasing docs for the exact threshold).
- errors.ubuntu.com API: `/api/1.0/average-crashes/?package=snapd&format=json&limit=360` works (daily crash rate per Ubuntu release, not per version); saved data/ubuntu/average_crashes_snapd.json and average_crashes_lintian.json. Other endpoints (most-common-problems, drkonqi average) returned HTTP 500. No per-version over-time counts found.
- Halt threshold: not found on approved hosts.

### Updated next steps
1. Allow lists.ubuntu.com + ubuntu-archive-team.ubuntu.com; scrape months of halt mails and dated phased-updates snapshots for 20+ halted/completed.
2. Bugzilla (approved, not yet used): verify causes for 140.0.1, 151.0.1, 152.0.3 and find more throttled-at-0% events by searching channel-meeting pages 2025-2026 for "throttled @ 0%".
3. Re-fetch Socorro with a ratio-to-neighbouring-version view, and repeat monthly since retention seems about 7 months.
