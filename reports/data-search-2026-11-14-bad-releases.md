# Bad-release search, 2026-11-14

## Network result
- `sal.toolforge.org`, `phabricator.wikimedia.org`, `wikitech.wikimedia.org`: DNS fails from this session (WebFetch ENOTFOUND). Not retried, no workarounds.
- `www.mediawiki.org`: no connection (curl code 000).
- `grafana.wikimedia.org`: reachable (HTTP 200).
- Consequence: no deploy or revert timestamps could be read, only web-search snippets. No candidate has a verified UTC time, so no bad-release Grafana query was made.

## Candidates (from search snippets only, times not verified)
| Deploy time UTC | Revert time UTC | What happened | Source URL | Affected service | Grafana checked? | Effect seen |
|---|---|---|---|---|---|---|
| late Oct 2025 (1.46.0-wmf.2 train, exact time unknown) | unknown | group1 rolled back wmf.2 to wmf.1: WikiLambda LanguageFallback mode type mismatch broke wikifunctions.org views (T409876) | https://phabricator.wikimedia.org/T408272 | wikifunctions view (probably mw-web) | No | n/a (outside needed range check, time unknown) |
| 2026-02-04 (1.46.0-wmf.14 train, time unknown) | 2026-02-04 (time unknown) | rolled back to group0 because of an OAuth issue on metawiki; group2 moved to wmf.14 next day | https://phabricator.wikimedia.org/T413805 | metawiki OAuth (likely mw-web/mw-api-ext) | No | n/a |
| Jan 2026 (1.46.0-wmf.12) | none (not rolled back) | ruwiki TypeError raised as blocker; deployer judged no rollback | https://phabricator.wikimedia.org/T413803 | ruwiki | No | no revert, weak |
| Jun 2026 (1.47.0-wmf.5) | none stated | train blocked at testwikis by T427935, block planned at group1 | https://phabricator.wikimedia.org/T423914 | unknown | No | n/a |
| Aug 2026 (1.47.0-wmf.15) | none stated | tentative blocker T426102, backwards-incompatible DB table rename | https://phabricator.wikimedia.org/T430834 | DB schema | No | n/a |
| 2025-12-23 | n/a | "Increase of wiki errors", 3h13m; cause not stated (third-party mirror) | https://pingoru.io/providers/wikimedia/outage-history | Reading and Editing | No | cause unknown |
| 2026-04-02 | n/a | edit errors, about 3 h; cause not stated (mirror) | https://feedbagel.com/post/wikimedia-system-status-report-no-incidents-april-3-9-2026-edit-errors-reported- | editing | No | cause unknown |

Only 2 of 7 are confirmed rollbacks; none has a time precise enough to query. Needs SAL / Phabricator / wikitech to be allowed.

## Sources checked
| Source | URL | Date checked | Kind | Access | Verdict |
|---|---|---|---|---|---|
| Wikitech incidents 2026 | wikitech.wikimedia.org/wiki/Incidents/2026 | 2026-11-14 | 2 | blocked by network | Not read |
| Phabricator train tasks T408272, T413803, T413805, T423914, T430834 | phabricator.wikimedia.org | 2026-11-14 | 2 | blocked; search snippets only | Rollback facts, no times |
| SAL day page | sal.toolforge.org/production?d=2026-08-20 | 2026-11-14 | 2 | blocked by network | Not read |
| mediawiki.org RelEng essential work | www.mediawiki.org | 2026-11-14 | 2 | not reachable | Not read |
| Pingoru / isdown / feedbagel Wikimedia status mirrors | pingoru.io, isdown.app, feedbagel.com | 2026-11-14 | 2 | search snippets only | Incident dates, no cause |
| Grafana (healthy weeks) | grafana.wikimedia.org | 2026-11-14 | 1, 3 | anonymous, 16 requests | Used |

## Files saved (gitignored)
- `data/wikimedia/week_c.csv`: 2026-09-09 to 2026-09-16, 2017 rows, 12 NaN cells, canary median 107,515 requests/window. No known incident (not verified against SAL).
- `data/wikimedia/week_d.csv`: 2026-03-11 to 2026-03-18, 2017 rows, 19 NaN cells, canary median 96,968 requests/window. No known incident (not verified; chosen away from the 4 Feb rollback and the 2 Apr edit errors).
- Grafana requests used: 16 of 40.
