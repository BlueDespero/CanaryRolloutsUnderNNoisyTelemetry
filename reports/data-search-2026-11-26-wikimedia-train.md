# Wikimedia weekly train as a real staged rollout: what can be assembled (2026-11-26)

Samples are in `data/wmtrain/` (gitignored, 0.8 MB). All requests were polite (1 per second per host, `-A canary-course-project`). No person's name is saved; the SAL parser dropped the nick column and Phabricator comments have @mentions masked.

## Verdict (short)

- **Timestamps and labels: yes, for about 3.5 years.** From SAL alone (no login) we get the time of every group0, group1 and group2 promotion and of rollbacks, for 166 trains from June 2023 to 24 Nov 2026. 34 of them (20%) show a rollback; in 28 the rollback was from group1, in 6 from group2. Phabricator train tasks give a written reason for many of them.
- **Telemetry per group: only one usable metric, and only from late Sep 2025.** Prometheus has real-user browser timings (Navigation Timing) split by `mw_group` (group1, group2, other). There is no per-group or per-version server 5xx or exception rate. Backend errors (Envoy 5xx) only split by canary vs main fleet, not by wiki group or version.
- **Real staged-rollout test: not with this telemetry.** In the worked example the rollback was caused by an exception storm on one wiki, and the browser timings do not move at all. Use it as a labelled schedule and prior (how often a real staged rollout stalls, how long the stages last) and for a "healthy window" noise check, not as an outcome-labelled test of the telemetry-to-decision link.

## 1. Promotion and rollback times (SAL)

SAL (`sal.toolforge.org`) is the Elasticsearch-backed server admin log. The documented search is a web form; there is no JSON API (`/api/...` returns 404). The HTML result page is parseable.

- Call: `https://sal.toolforge.org/production?q=wikiversions&p=<page, 0-based>&d=<YYYY-MM-DD, on or before>`; 50 rows per page, about 20 pages (1,000 rows) are served per query, so I used `d` to walk back. Page 20 of `q=wikiversions&d=2026-12-31` ends in Aug 2021. Total index hits for "wikiversions": 3,228 (2012 to now).
- The deploy message is `rebuilt and synchronized wikiversions files: group1 to 1.47.0-wmf.9 refs T423918`. It gives the group, the version, the UTC minute and the train's Phabricator task (the `refs T...` link is a separate HTML node; keep it).
- Saved: `sal_wikiversions_2021-2026.csv` (950 rows: date, time_utc, sal_id, msg), `trains_from_sal.json` (166 trains since June 2023: first event, every event with its group, inferred rollbacks), `trains_2025-09_2026-11.json` (the 54 trains inside the telemetry window, with the Phabricator task id).
- Search `"rolling back"` also hits generic scap `Rolling back deployment` lines for service deploys. Those are not train rollbacks (many are services); do not use them.

### How a rollback shows up (important, and non-obvious)

Since about 2023 a train rollback is not logged as "Revert ...". The rollback of group1 appears as a **new `group0 to V` sync after a `group1 to V` sync for the same version V** (the config commit puts group1 back on the previous version). So the rule I used: a lower-group sync after a higher-group sync of the same version = rollback of the higher group(s). Checked on one case (below) and on 7 Phabricator comments that say "Rolled back group1 ...". Limits: the rule can also fire when a deployer re-syncs for another reason, and it cannot see a rollback that was reverted within the same minute. Repeated syncs of the same group (`0012`, `01112`) were not counted. 2021-2022 trains use "Revert ..." messages and older-version syncs (about 25 events found); the earlier train-stats database already covers 2016 to Nov 2023.

### Counts (trains with a group0 event; June 2023 to 24 Nov 2026)

| Year | Trains | With a rollback | Share |
|---|---|---|---|
| 2023 (from June) | 25 | 5 | 20% |
| 2024 | 50 | 8 | 16% |
| 2025 | 48 | 9 | 19% |
| 2026 (to 24 Nov) | 43 | 12 | 28% |
| Total | 166 | 34 | 20.5% |

Of the 34: rolled back from group1 28, from group2 6. Inside the window where telemetry exists (from late Sep 2025): 54 trains, 14 with a rollback (the 14 are listed in `trains_2025-09_2026-11.json`; task ids T405681, T408272, T408280, T413803, T413805, T413806, T420482, T423918, T430832, T430834, T430836, T430839, T438218, T438219). Compare the earlier 2016-2023 train-stats figure of 40-67% "any revert", which counted partial single-wiki reverts of a 300-patch bundle; the 20% here is rollbacks of a whole group and is therefore not comparable with it either.

## 2. Labels and reasons (Phabricator)

- Public task pages work with curl: `https://phabricator.wikimedia.org/T423918` (about 250 KB each). Conduit (`/api/maniphest.search`) answers `ERR-INVALID-SESSION`, so it needs a token; not tried further.
- Each train has one task, "1.xx.0-wmf.N deployment blockers", and its SAL lines carry `refs T<id>`. Bug blockers are subtasks; the task page also logs every `Mentioned in SAL` line and the deployer's comments, with timestamps.
- I read the 14 in-window rollback trains (`rollback_reasons_phab.json`, comments filtered for roll back/revert/blocker, names masked). Explicit reason text exists for about half (e.g. wmf.2 group1 rolled back for a WikiLambda type error; wmf.9 group1 rolled back for an exception storm on wikidata.org; wmf.15 rolled back "out of an abundance of caution", an error that was explicitly "very far from catastrophic"; wmf.23 "rolled back immediately on group1 because of high error rate"). For 6 of 14 the filter found nothing, so some inferred rollbacks may be re-syncs; verify by hand before treating the label as clean.
- Severity is not recorded as a field, only prose. So "bad release" here means "a deployer judged it worth rolling back", not a measured outage.
- Pages not reachable: `versions.toolforge.org` (proxy 403), `wikitech.wikimedia.org/w/api.php` (HTTP 429 at once). `gitlab.wikimedia.org/repos/releng/train-stats` last commit is 2023-11-11 (no newer database). `toolforge-repos/train-blockers` is a web app (PHP), not a dataset.

## 3. Telemetry per group or version (Grafana)

Datasource uid `000000026` (Thanos), all anonymous: `https://grafana.wikimedia.org/api/datasources/proxy/uid/000000026/api/v1/query_range`.

| Candidate | Result |
|---|---|
| Envoy mw-web 5xx, `release` canary/main | Fleet split only (no wiki group, no MediaWiki version). Retention about 13 months. See `reports/wikimedia-feasibility.md`. |
| Dashboard "MediaWiki Deployment Health" (uid `c4453121-20d0-4703-b311-13ef259e2423`) | Filters on `deployment`, `release` (main/canary/migration/next), not on version. |
| Dashboard "MediaWiki Exceptions Alerts" (uid `000000438`) | Logstash counts `log_mediawiki_servergroup_level_channel_doc_count`; label `servergroup` is the k8s deployment (`kube-mw-api-ext`, ...), not the wiki group. |
| Series with `mw_group` label | **`webperf_navigationtiming_*`, `webperf_navigationtimingdelta_*`, `webperf_painttiming_*`, `webperf_longtask_*`, `webperf_cumulativelayoutshift_*`**, plus recording rules `geocontinent_uafamily_mwskin_mwgroup:webperf_...:rate5m`. Values of `mw_group`: `group1`, `group2`, `other`, `parsoid_idwiki`, `parsoid_itwiki`, `parsoid_nlwiki`. No `group0` series appeared (test wikis are probably in `other`). |
| Labels `wiki`, `version`, `wikiId`, `wiki_id` | Only on unrelated metrics (Wikibase dispatch, linked-artifacts fetch, Kubernetes components). No error-rate or latency metric by MediaWiki version found. |

What the webperf metric is: sampled real-user browser timings (counts and sums, summable), so mean time-to-first-byte (`responsestart`) and load time (`loadeventend`) per group per window. It carries no error count.

Retention (checked per day, 1 h steps): data present from 2025-09-25 (first day with data; nothing on 2025-09-20 or 2025-09-15, either retention or the series start), not before; same on thanos-downsample-5m (`P1B4DE8CFE4C343FA`) and -1h (`PA7DE9A562EF40E24`). So **about 14 months of per-group timings, covering the 54 trains listed above and 14 rollbacks**, not the 2023-2025 rollbacks.

Resolution and sample size (5-minute windows, 1 July 2026): the data are sampled page loads, about 460 per window for group2 and 17 to 60 for group1 in the early morning hours (more at midday). Counts are therefore small at group1 and large at group2.

Query that produced the saved file:
```
sum by (mw_group) (increase(webperf_navigationtiming_responsestart_seconds_count[5m]))   # n
sum by (mw_group) (increase(webperf_navigationtiming_responsestart_seconds_sum[5m]))     # sum of seconds
```
(`start`, `end`, `step=300`; same with `loadeventend`.)

## 4. Worked example: train 1.47.0-wmf.9 (task T423918), group1 rolled back on 1 July 2026

Timeline from SAL (UTC): group0 30 Jun 09:38; group1 1 Jul 08:36; rollback (`group0 to V` sync) 1 Jul 08:54 (18 minutes later); group1 again 1 Jul 18:27; group2 2 Jul 08:40. The Phabricator comment gives the reason: "Rolling back wmf.9 from group1 to group0 due to T430778 ... PreconditionException ... creating a large amount of exceptions on wikidata.org only", and later "proceeded to group1 after two fixes, error rate much much lower ... another rollback not justified".

Mean browser time-to-first-byte by group (`example_1.47.0-wmf.9_webperf_5m.csv` has the 5-minute series for TTFB and load time, 30 Jun 06:00 to 2 Jul 14:00; n = sampled page loads):

| Window | group1 mean TTFB (n) | group2 mean TTFB (n) |
|---|---|---|
| 30 Jun 06:00 to 09:38 (group0 only on V) | 522 ms (750) | 382 ms (20,255) |
| 30 Jun 10:00 to 1 Jul 08:36 | 496 ms (4,596) | 426 ms (164,430) |
| 1 Jul 08:36 to 08:54 (group1 on V) | 476 ms (59) | 393 ms (1,344) |
| 1 Jul 08:54 to 18:27 (rolled back) | 509 ms (2,040) | 431 ms (70,447) |
| 1 Jul 18:27 to 2 Jul 08:40 (group1 again) | 537 ms (2,844) | 330 ms (98,698) |

The 18-minute bad window has only 59 group1 samples and no visible change in mean TTFB. The harm (exceptions on one wiki) is not in browser timings, and group2 moves about as much as group1 from window to window for unrelated reasons (traffic mix by hour). I did not find a public per-group server-error series that would have shown it. The rollback decision in the real log was driven by logs and error counts that are not exposed here.

## 5. What a real-data test could be, and cost

1. **Label and schedule test (feasible now).** 166 trains with stage promotion times and a rollback label, 20% prior, rollback stage (group1 28, group2 6), time from promotion to rollback (in the wmf.9 case 18 minutes; other cases are in `trains_from_sal.json`), time between stages (groups 0 to 1 about a day, 1 to 2 about a day). This supports the prior P(bad), the stage-duration assumptions and, cleanly, the claim that real staged rollouts do get rolled back at the early stage (group0 and group1 cover 28 of 34 rollbacks).
2. **Healthy-train timing noise (feasible, 14 months).** Per-group RUM latency windows for about 40 non-rollback trains: how much mean TTFB differs between group1 and group2 in a window, as an extra check on tau.
3. **Replay of the 14 rollbacks through our policies (weak).** Only if the browser metric responded to the fault. In the one case checked it did not, so a replay would test the policy on noise. A weak, honest use: report how many of the 14 rollbacks show any group1-vs-group2 timing shift beyond the healthy-train spread (a detection-rate check, needs a pre-registered threshold).
4. **Not possible from public data:** per-group 5xx or exception rates, per-version metrics before 2025-09-25, and Logstash event counts split by wiki group.

## 6. Cautions

- A "rollback" is a deployer decision on a 300-patch bundle, often on a log or a single wiki, not a measured user-facing outage.
- The rollback inference rule is heuristic (6 of 14 in-window cases have no stated reason found by my filter); verify before it is a reported label, and pre-register any threshold before looking at timings.
- The wikiversions-log parse is by group order; wikis moved individually (single-wiki pins, `labswiki`, `testwikis`) are ignored.
- SAL page text was fetched only for `q=wikiversions`; other SAL queries were used for exploration only and not saved.

## Files in `data/wmtrain/`

`sal_wikiversions_2021-2026.csv`, `trains_from_sal.json`, `trains_2025-09_2026-11.json`, `rollback_reasons_phab.json`, `example_1.47.0-wmf.9_webperf_5m.csv`, `ex_navigationtiming_*.json` (raw query results behind the example), `dash_*.json` (two dashboard definitions).
