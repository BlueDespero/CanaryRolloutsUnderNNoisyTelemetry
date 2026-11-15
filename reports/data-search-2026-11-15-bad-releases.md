# Bad-release search with exact times, 2026-11-15

Follows `data-search-2026-11-14-bad-releases.md` (blocked then; sal.toolforge.org, phabricator.wikimedia.org, wikitech.wikimedia.org are reachable now). All times UTC. Deployer names omitted.

## How the times were read
- SAL (`sal.toolforge.org/production?q=...&d=...`, HTML, 1.1 s between requests) lists every "rebuilt and synchronized wikiversions files: groupN to <version>" entry. The entry time is when that scap step finished (SAL logs it at completion; on 2026-10-07 the Phabricator log shows the train step started 08:04:08 and finished 08:29:12, duration 25m 04s).
- A train rollback shows as a lower group name for the same version (e.g. "group1 to X" followed by "group0 to X", which puts group1 back on the previous version). 14 such pairs were found between 2025-10-30 and 2026-10-07 (table 1); the cause was read from the Phabricator train task of each.
- Grafana retention: data from 2025-11-12 was returned, so the window starts there.

## Table 1. Bad releases found (train promoted to group1, then rolled back)
group1 deploy = SAL wikiversions entry for group1; revert = SAL wikiversions entry for group0 (group1 back on the previous version).

| Deploy UTC | Revert UTC | What broke (per Phabricator/SAL) | Source URLs | Canary affected? | File saved |
|---|---|---|---|---|---|
| 2025-10-30 18:06 (group2, wmf.25) | 18:18 | high rate of "PHP Deprecated: Asking for a replica..." errors; SAL rollback note 18:09:52 | phabricator.wikimedia.org/T405681 | see below | no (not fetched; edge of Grafana retention) |
| 2025-11-12 10:49 (group1, 1.46.0-wmf.2) | 11:17 | WikiLambda LanguageFallback type mismatch; wikifunctions.org rendered an exception on nearly every page (T409876). Rollback note 11:41 | phabricator.wikimedia.org/T408272 | see below | `data/wikimedia/bad_20251112_wikilambda.csv` |
| 2026-01-07 19:22 (1.46.0-wmf.10) | 19:41 | 630,829 new deprecation warnings; rollback note 19:34:48 | phabricator.wikimedia.org/T408280 | see below | no (warnings, not errors) |
| 2026-01-21 09:09 (1.46.0-wmf.12) | 18:11 | video transcodes failing (DBTransactionError, T415169); 9 h exposure | phabricator.wikimedia.org/T413803 | see below | no (not a web symptom) |
| 2026-02-04 09:37 (1.46.0-wmf.14) | 10:36 (note 10:29:25) | OAuth issue on metawiki, JWT "Key cannot be empty" in /w/rest.php (T416456) | phabricator.wikimedia.org/T413805 ; sal.toolforge.org/production?d=2026-02-04 | see below | `bad_20260204_oauth.csv` |
| 2026-02-11 09:11 (1.46.0-wmf.15) | 09:50 | cause not read | phabricator.wikimedia.org/T413806 | not checked | no |
| 2026-04-15 18:15 (1.46.0-wmf.24) | 18:50 (note 18:43:21) | steady "Term with languageCode en not found" errors; missing wikilambda table | phabricator.wikimedia.org/T420482 | see below | `bad_20260415_term.csv` |
| 2026-07-01 08:36 (1.47.0-wmf.9) | 08:54 (note 08:47:55) | PreconditionException (Title not a proper page), many exceptions on wikidata.org only (T430778) | phabricator.wikimedia.org/T423918 | see below | `bad_20260701_wikidata.csv` |
| 2026-07-29 18:17 (1.47.0-wmf.13) | 19:19 (note 19:11:24) | OAuth logging-context validation errors (T433457) | phabricator.wikimedia.org/T430832 | see below | no |
| 2026-08-12 19:23 (1.47.0-wmf.15) | 19:55 | cause not read | phabricator.wikimedia.org/T430834 | not checked | no |
| 2026-08-26 08:12 (1.47.0-wmf.17) | 08:30 (note 08:20:59) | Special:EntityUsage broken on Wikibase client wikis (T436060) | phabricator.wikimedia.org/T430836 | see below | no |
| 2026-09-16 08:14 and 11:24 (1.47.0-wmf.20) | 08:24 and 12:01 | cause not read; two rollbacks | phabricator.wikimedia.org/T430839 | not checked | no |
| 2026-09-30 18:24 (1.47.0-wmf.22) | 18:40 | cause not read | phabricator.wikimedia.org/T438218 | not checked | no |
| 2026-10-07 08:04:08 start, 08:29:12 end (1.47.0-wmf.23) | scap rollback 08:20:34 (k8s done 08:29:12); wikiversions back to group0 11:21:05 | Wikibase "Call to a member function getEntityId() on null" (T440429), WikiLambda TypeError (T440432), Wikifunctions function pages blank (T440446); Logstash checker counted 368 errors in 20 s (threshold 150) at 08:19:41 | phabricator.wikimedia.org/T438219 ; sal.toolforge.org/production?d=2026-10-07 | yes, see below | `bad_20261007_entityid.csv` |

The "late Oct 2025 wmf.2 to wmf.1" candidate (T408272) is the 2025-11-12 row; the earlier report had the month wrong. The 2026-02-04 candidate is confirmed with times.

## Table 2. Did the bad code run on the mw-web canary? (what the sources say)
- 2026-10-07 (T438219 log, Phabricator comment): the rollback lists the k8s stages "production" (2792 pods), "canaries" (64 pods) and "testservers" (16 pods), each reported "rolled-back". So the train deploy touched the canaries stage, 64 of 2856 pods (2.2 %). The check ran in "production-check-commands" against Logstash.
- 2025-11-12 (T408272 comment): "canary check output while rolling back" with "Logstash checker Counted 81 error(s) in the last 20 seconds. The threshold is 10."
- Other events: SAL and Phabricator give no canary-specific statement. The train promotion for group1 changes which MediaWiki version serves group1 wikis; no source says what share of group1 traffic the canary pods carry.
- The "canary" label in Grafana (`ingress_https_canary`) is the 1.2 % pod set used in `scripts/wikimedia_canary.py`; no source ties it to the scap "canaries" stage by name.

## Table 3. Canary vs main, before / during / after (5-minute windows)
"before" = from 2 h before the deploy entry, "during" = deploy entry to revert entry, "after" = revert entry to 2 h after. 5xx rate = sum of 5xx / sum of requests. Latency ratio = canary mean latency / main mean latency (sum of lat_sum / sum of lat_cnt). Canary requests per window: 52 k to 135 k.

| Event (file) | Phase | Windows | Canary 5xx rate | Main 5xx rate | Canary 5xx count | Latency ratio c/m |
|---|---|---|---|---|---|---|
| 2025-11-12 wikilambda | before | 24 | 0.0002 % | 0.0002 % | 5 | 1.034 |
| | during | 6 | 0.0000 % | 0.0003 % | 0 | 1.034 |
| | after | 23 | 0.0011 % | 0.0008 % | 26 | 1.051 |
| 2026-02-04 oauth | before | 25 | 0.0018 % | 0.0016 % | 37 | 0.960 |
| | during | 11 | 0.0013 % | 0.0004 % | 13 | 0.978 |
| | after | 24 | 0.0013 % | 0.0009 % | 30 | 1.001 |
| 2026-04-15 term | before | 24 | 0.0006 % | 0.0007 % | 12 | 1.052 |
| | during | 7 | 0.0003 % | 0.0004 % | 2 | 1.033 |
| | after | 24 | 0.0005 % | 0.0005 % | 11 | 1.046 |
| 2026-07-01 wikidata | before | 23 | 0.0008 % | 0.0009 % | 22 | 0.991 |
| | during | 3 | 0.0000 % | 0.0001 % | 0 | 1.116 |
| | after | 23 | 0.0005 % | 0.0004 % | 12 | 0.949 |
| 2026-10-07 entityid (during = 08:04 to 11:21) | before | 25 | 0.0020 % | 0.0029 % | 25 | 1.146 |
| | during | 39 | 0.0015 % | 0.0017 % | 31 | 1.135 |
| | after | 24 | 0.0021 % | 0.0023 % | 27 | 1.152 |
| 2026-10-07, narrower: during = 08:04 to 08:29 (train step) | during | 5 | 0.0017 % | 0.0009 % | 5 | 1.215 |
| | outside | 58 | 0.0017 % | 0.0020 % | 53 | 1.131 |

NaN windows dropped: 1 to 3 per file. Files have 52 to 89 rows.

Reading of the numbers:
- Canary 5xx counts during the bad phase are 0 to 31 over 3 to 39 windows, the same size as the before and after counts (5xx rates are about 0.001 %, one 5xx per 100 k requests). The largest canary/main ratio during (2026-02-04, 2.99) rests on 13 canary 5xx against a before-phase canary rate of 0.0018 %; the before phase itself has canary rate 1.09 times main.
- Latency ratio during stays within 0.03 of its before value in 4 of 5 events; exceptions are 2026-07-01 (1.116 vs 0.991 before, 3 windows) and the 2026-10-07 08:04 to 08:29 slice (1.215 vs 1.146 before, 5 windows).
- In none of the five events does the canary's 5xx rate or latency ratio separate from main outside the before/after spread.

## Table 4. Sources checked
| Source | URL | Checked | Kind (1-4) | Access | Verdict |
|---|---|---|---|---|---|
| SAL, wikiversions entries Oct 2025 to Nov 2026 | sal.toolforge.org/production?q="synchronized wikiversions files"&d=2026-11-14 | 2026-11-15 | 2 | public HTML, 200 | Used: 14 rollbacks with times |
| SAL day pages 2026-02-04/05, 2026-10-06/07/08, 2026-01-27 | sal.toolforge.org/production?d=YYYY-MM-DD | 2026-11-15 | 2 | public HTML, 200 | Used: deploy and revert entries |
| SAL search "Revert", "rollback", "Rolling back", "blocker" | sal.toolforge.org/production?q=... | 2026-11-15 | 2 | public HTML | Used: backport reverts (many), scap rollbacks |
| Phabricator T438219 | phabricator.wikimedia.org/T438219 | 2026-11-15 | 2 | public HTML | Used: full scap log with canary stages |
| Phabricator T413805 | phabricator.wikimedia.org/T413805 | 2026-11-15 | 2 | public HTML | Used: rollback note 10:29:25, OAuth cause |
| Phabricator T405681, T408272, T408280, T413803, T413806, T420482, T423918, T430832, T430834, T430836, T430839, T438218 | phabricator.wikimedia.org/T... | 2026-11-15 | 2 | public HTML | Used: causes and rollback notes (T413806, T430834, T430839, T438218 gave no cause) |
| Wikitech Incidents/2026 | wikitech.wikimedia.org/wiki/Incidents/2026 | 2026-11-15 | 2 | HTTP 404, page has no text | Nothing |
| Wikitech MediaWiki API, pages with prefix Incidents/2026 | wikitech.wikimedia.org/w/api.php?list=allpages | 2026-11-15 | 2 | public JSON | Three pages: 2026-02-23 ml-serve, 2026-05-13 wdqs, 2026-10-21 PHP security update; none read in full, none named as an mw-web deployment by title |
| Wikitech Incidents/2026-10-21 PHP security update | wikitech.wikimedia.org (action=raw) | 2026-11-15 | 2 | public | Empty template, draft status; not usable |
| Grafana Thanos query_range, mw-web envoy canary vs main | grafana.wikimedia.org/api/datasources/proxy/uid/000000026/api/v1/query_range | 2026-11-15 | 1, 3 | anonymous, 20 requests (4 metrics x 5 events) | Used: 5 CSV files |

## Files saved (gitignored, `data/wikimedia/`)
`bad_20251112_wikilambda.csv`, `bad_20260204_oauth.csv`, `bad_20260415_term.csv`, `bad_20260701_wikidata.csv`, `bad_20261007_entityid.csv`. Columns as `week_a.csv`. Grafana requests used: 20 of 40.

## Not fetched, with times ready (table 1)
2025-10-30, 2026-01-07, 2026-01-21, 2026-07-29, 2026-08-26 and the four unread-cause rollbacks (each 4 requests per event).
