# Data search 2026-11-24: mobile staged rollouts and halted releases

**Verdict: no usable records.** No public record with per-stage rollout percentages and per-stage crash or error numbers was found. Bugzilla and GitHub search returned only feature-flag (Nimbus) rollouts, planning issues, and proposals. Play Store and App Store rollout data are not public. Nothing was downloaded, nothing was commented on, and no one was contacted.

## Usable records

None. The table is empty by design; it is kept so the next round can add rows.

| App | Version | Stages | Numbers | Outcome | Link |
|---|---|---|---|---|---|
| (none) | | | | | |

## Leads checked (best first)

1. **Firefox desktop and Android dot releases (Mozilla channel meetings).** Already logged on 2026-11-17 with event lists (151.0.1, 140.0.1, 153.0.1, 108 paused). Those are the best leads, but the per-stage crash numbers sit in Socorro (crash-stats) and the meeting notes, not in Bugzilla. Not re-fetched here. Bugzilla REST search (`quicksearch` and `summary=` for rollout, halt, staged, paused, Play Store, percent rollout, stop rollout) returned no halt bugs for Firefox for Android, Firefox for iOS, Focus or Thunderbird. The Firefox for Android hits for "rollout" are Nimbus experiment bugs (for example bug 1912755, a microsurvey), which are not app-store rollouts.
2. **Nextcloud Android, issue 12065 (2023-10-18), "Incremental rollouts of stable app updates to gplay".** A proposal for staged Play rollouts with no data. Not a record.
3. **Ubuntu phased updates.** Covered by the 2026-11-17 round-3 note (about 8 distinct halts). Not repeated here.

## Repositories checked (GitHub search via gh; issue counts are search totals)

| Repo | Query | Hits | Usable? |
|---|---|---|---|
| signalapp/Signal-Android | rollout, halt, staged | 50, 11, 15 | No: all are general bugs |
| element-hq/element-android | rollout, halt, staged | 6, 2, 0 | No |
| wikimedia/apps-android-wikipedia | rollout, halt, staged | 0, 0, 0 | No |
| duckduckgo/Android | rollout, halt, staged | 27, 1, 6 | No: daily status posts |
| bitwarden/android | rollout, halt, staged | 13, 7, 5 | No: general bugs |
| tuskyapp/Tusky | rollout, halt, staged | 0, 2, 1 | No |
| organicmaps/organicmaps | rollout, halt, staged | 10, 4, 5 | No: release tracking only |
| home-assistant/android | rollout, halt, staged | 2, 1, 0 | No |
| nextcloud/android | rollout, halt, staged | 5, 6, 2 | Only #12065 (proposal) |
| mozilla-mobile/fenix | rollout, halt, staged | 64, 7, 9 | No: Nimbus and general bugs |
| mastodon/mastodon | rollout, halt, staged | 6, 20, 10 | No |
| thunderbird/thunderbird-android | rollout, halt, staged | 8, 5, 2 | No |
| brave/brave-android-browser | all | error 422 (repo not searchable) | Not checked |

Repo-level reads (`gh api repos/.../issues/N`) are refused for these repos ("GitHub access to this repository is not enabled for this session"). The search API still returns the title and body, which was used for the one proposal read above. No add_repo call was made, since the search results gave what was needed.

## Generic GitHub queries (is:issue)

"halted rollout" (226 hits), "paused rollout" (1243), "halt the rollout" (435), "staged rollout" crash (1596), "rollout percentage" crash (225), "rollout was halted" (29), "phased rollout" crash (685), "rollout to 100%" crash (337), "crash-free users" rollout halted (2), "halted the rollout" (150), "rollout halted" crash (46), "stopped the rollout" crash (179), "rolled back" "staged rollout" crash (181), "Play Console" halted rollout (50), "rollout to 20%" crash (78), "Crashlytics" rollout halted (9). Almost all hits are infrastructure (Argo Rollouts, Kubernetes), personal or demo project plans, or unrelated repos. A few hits are checklists that describe Play 10/50/100% steps (for example shubham-bansal-jswone/plates-and-bars #931), not data.

## Why this source family is weak

- Google Play and the App Store do not publish rollout percentages, halts or per-stage crash numbers. Play blocks on this host (HTTP 403).
- Open-source app teams usually halt a staged rollout in the Play Console without filing an issue, so a public record with numbers is rare.
- Where a halt is public, it is usually a release-channel note, not a per-stage metric table.

## Next steps

1. Use the Firefox crash-stats route already logged (SuperSearch per version, with the 2026-11-17 event list) for the best-supported check. It needs a denominator, which Mozilla does not publish per version.
2. Do not spend more rounds on GitHub or Bugzilla search for halts; both returned nothing usable.
