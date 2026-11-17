# Data search 2026-11-17: staged rollouts of client software (Firefox, Ubuntu)

**Verdict: maybe, blocked.** Process facts found via web search only. No data could be fetched: crash-stats.mozilla.org, wiki.mozilla.org, hearsum.ca and product-details.mozilla.org are not on the allowlist (WebFetch: "getaddrinfo ENOTFOUND"; a direct curl to crash-stats was refused by the sandbox, so I did not retry it). Nothing saved under data/mozilla/.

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
