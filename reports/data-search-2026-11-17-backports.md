# Reverted Wikimedia backports and their canary phase, 2026-11-17

Extra TEST data for the project (found after the 19 Nov fit/test split); never fit data. All times UTC. Deployers are not named ("a deployer").

## Verdict in one paragraph
I found 28 reverted backports or reverts of backported changes (table 1; 12 with both the bad deploy and the revert found as scap sync-world entries). Ten were fetched at 1-minute resolution (canary vs main envoy requests, 5xx, latency, from 30 min before the deploy). Only 6 of the 10 deploys produced a new pod image of their own (so the bad code really ran on canary pods); in 4 the bad backport left no image (aborted at the testservers, failed sync, or config-only), so no canary phase exists. For the 6 real ones the canary-only phase was 1.0 to 1.5 min (4 events), 4.5 min (one) and 11 min (one, a sync aborted and restarted). In NONE did the canary separate from main in 5xx during the canary-only phase: 0 canary 5xx in 5 of 6 events (total 60k to 220k canary requests; one event had 1 5xx on 6.8k requests, a single count). One event (2026-03-03) shows a canary latency rise of 1.3 to 1.6 times main for 3 minutes (00:19 to 00:21), but it starts after main began and the same canary-only spikes appear without bad code (also on the revert image at 01:01 and in other events' base periods), so it is not a clean signal. The one clearly bad backport (swift via envoy, 2026-04-08) raised 5xx on the whole fleet (main 0.15 to 3.5 per 100k, peaks 17 per 100k) starting 20 minutes after the deploy and growing for 30 minutes; the canary rose too but only to 6 per 100k at most, i.e. the canary did not lead main. Verdict: no real bad backport showed on the canary during its canary-only phase; when a bad change shows, it is slow (10 to 30 min) and fleet-wide.

## Method
- Jargon: a "backport" is a small change deployed on its own with scap sync-world (testservers, then canaries, then all production, about 10 to 20 min); "canary pods" = 22 of about 704 mw-web pods; image = pod code version, tag = build time.
- SAL search `q=Revert` pages 0 to 10 (`sal.toolforge.org/production?q=Revert&p=N`) lists "Started/Finished scap sync-world: Backport for [[gerrit:N|title]]" entries (about 195 revert deploys 2025-11 to 2026-11). The reverted change's original deploy was found by SAL phrase search of the original title (quote the phrase: `q="title"`; unquoted multi-word queries return everything). Gerrit was not needed (titles and ids appear in SAL).
- Causes: Phabricator tasks named in SAL titles (15 + 5 task pages).
- Canary-only phase, same method as round 1: `kube_pod_container_info` per image tag at 30 s steps (canary first on bad image to first time main has about 35 pods or more on it). Telemetry: `sum by (release)(increase(<envoy metric>[2m])/2)`, step 60 s, 3 metrics (requests, 5xx, latency sum). Windows: 30 min before the deploy to 60 to 90 min after (to the revert).
- Missing 5xx values in a minute mean the 5xx series did not exist (zero 5xx) and are counted as 0.

## Table 1. Reverted backports (28)
"Bad deploy" = SAL Started time of the backport that shipped the change; "revert" = SAL Started time of the revert backport. n/f = bad deploy not found as a backport (probably shipped with the weekly train); fetched = telemetry fetched.
| # | Bad deploy | Revert | Change and cause (task) | On mw-web? | Fetched |
|---|---|---|---|---|---|
| 1 | 2026-04-08 20:58 | 21:57 | Use envoy for swift inside MediaWiki; Commons upload failures "backend-fail-internal" and swift 503s (T328872) | yes (media access) | yes, own image |
| 2 | 2026-04-09 16:41 | 16:57 | same change re-applied, reverted again (T328872) | yes | yes, own image |
| 3 | 2026-04-09 17:36 | 18:50 | same, third attempt (T328872) | yes | yes, own image |
| 4 | 2026-04-13 17:23 | n/a | same, fifth attempt (revert^6); not followed | yes | no |
| 5 | 2026-02-10 11:48 | 12:44 | IPReputation switch to OpenSearch backend; IPoid timeouts logged as errors (T416164) | yes | yes, own image |
| 6 | 2026-02-11 12:31 | 2026-02-12 14:02 | IPReputation re-applied, reverted next day (T416164) | yes | no |
| 7 | 2025-11-19 15:22 | 15:39 | rdbms groups removal; sync-world FAILED ("Section DEFAULT has no hosts", T405087), so it never reached production | would be | no (failed) |
| 8 | 2025-11-20 15:19 | 15:35 | same re-applied; no image of its own | yes | yes, NO image |
| 9 | 2026-06-04 14:39 | 14:59 | read from new file tables on Commons (T416548); first sync aborted at the testservers 14:43, restarted 14:52 | yes | yes, own image, canary-only 11 min |
| 10 | 2026-04-13 18:40 | 19:00 | NewFilesPager query order; read query time exceeded 5 s (T422946) | yes (Special page) | yes, NO image |
| 11 | 2026-03-03 00:08 | 00:51 | ImageListPager new file schema; unknown column errors on Special:ListFiles (T418327) | yes | yes, own image |
| 12 | 2026-06-02 15:49 | 16:03 | hCaptcha self-hosted JS on group0 (T403829) | yes (JS config) | yes, NO distinct image |
| 13 | 2026-06-03 08:41 | 08:55 | same, re-applied (revert^2 / ^3) | yes | yes, NO image for 08:41 |
| 14 | 2026-06-03 08:55 | 09:07 | same (revert^3 / ^4) | yes | (in file 20260603) |
| 15 | 2026-02-26 22:08 | 2026-02-27 14:27 | JWT session cookie for bot passwords; log noise "wrong subject" only (T415007) | yes | no (16 h later) |
| 16 | 2026-03-03 22:40 | 2026-03-04 14:19 | same, attempt 2 (T418999) | yes | no |
| 17 | 2026-05-01 19:51 | 05-15 / 05-18 | wgTrackMediaRequestProvenance on wikis (T414338, T425580) | yes | no (weeks later) |
| 18 | n/f (train) | 2026-08-19 11:20 | Echo virtual domains; DBQueryError "Table itwiki.echo_push_provider doesn't exist" (T435305) | yes (API) | no |
| 19 | n/f | 2026-02-05 00:30 | lcobucci/jwt 4.1.5 to 4.3.0; "Key cannot be empty" on oauth2 REST (T416456) | yes | no |
| 20 | n/f | 2026-02-10 17:47 and 18:50 | WebAuthn library changes; LogicException PhpDocExtractor missing (T417022) | yes | no |
| 21 | n/f | 2026-01-27 23:38 | Language namespace of dependency classes; PHP deprecation on dynamic property (T415619) | yes | no |
| 22 | n/f | 2026-01-22 09:10 | DivisionByZero bitrate fix; transcode job DBTransactionError (T415169) | jobs, not web | no |
| 23 | n/f | 2025-11-06 09:24 | OutputPageBeforeHTML for Gadgets; gadgets not loaded on wikitext edit (T409367) | yes | no |
| 24 | n/f | 2026-05-20 12:17 | ApiEditPage request in main context; FancyCaptcha loop in VisualEditor (T426751) | yes | no |
| 25 | n/f | 2026-08-12 14:33 | LockManager instead of getScopedLockAndFlush; lock timeouts Error 1205 (T434596) | yes | no |
| 26 | n/f | 2026-08-13 08:47 | REST lexemes endpoint (T434712); also a train bad release | yes | no |
| 27 | n/f | 2026-03-11 20:10 | Parsoid temp section fix; 78k MobileFrontend client errors in 7 days (T419721) | yes | no |
| 28 | n/f | 2026-02-18 21:49 | Parsoid CSS/JS thumbnail sizing; oversized images (T417828) | yes | no |

Other revert deploys listed by SAL but not examined (no cause read): 2026-09-28 HtmlToContentTransform, 2026-08-26 wbc_entity_usage joins, 2026-09-08/09 licence URL filter, 2026-03-24/25 semantic search, 2026-04-14 and 2026-03-16 thumbnail/JS changes, more hCaptcha and cirrus A/B reverts; about 150 more "Revert" entries are logo and config reverts of little interest.

## Table 2. Canary-only phase and numbers for the fetched events
5xx per 100k requests, canary / main. base = 25 to 1 min before the canary got the bad image; "both" = from 2 min after main began until the revert image reached the canary (or the window end). Latency ratio = canary mean latency / main.
| Event | Bad image: canary / main | Canary-only min | Canary-only canary req / 5xx | 5xx base c/m | 5xx both c/m | Lat ratio base / canary-only / both |
|---|---|---|---|---|---|---|
| 04-08 swift | 21:01:30 / 21:03:00 | 1.5 | 0.8k / 0 | 0.00/0.15 | 2.55/3.52 | 1.05 / 1.77 (pod swap) / 1.07 |
| 04-09a swift | 16:46:00 / 16:47:00 | 1.0 | 0.8k / 0 | 1.35/0.92 | 0.00/0.13 | 1.03 / 1.08 / 1.00 |
| 04-09b swift | 17:40:00 / 17:41:00 | 1.0 | 6.8k / 1 | 0.29/0.33 | 1.46/0.94 | 1.04 / 1.04 / 1.03 |
| 02-10 IPRep | 11:54:30 / 11:56:00 | 1.5 | 2.3k / 0 | 4.59/4.19 | 0.92/1.16 | 0.94 / 0.85 / 1.03 |
| 06-04 file tables | 14:44:30 / 14:55:30 | 11.0 | 217.5k / 0 | 0.00/0.19 | 0.79/0.00 (5 min) | 1.14 / 0.90 / 1.10 |
| 03-03 ImageList | 00:12:00 / 00:16:30 | 4.5 | 45.6k / 0 | 0.00/0.20 | 0.57/0.44 | 0.94 / 0.83 / 1.04 |
| 04-13 NewFiles | no image for 18:40 (only the revert image 19:01) | none | - | - | - | - |
| 06-02 hCaptcha | no image for 15:49 (images at 15:13, 15:40, 16:03) | unresolved | - | - | - | - |
| 06-03 hCaptcha | no image for 08:41 | unresolved | - | - | - | - |
| 11-20 rdbms | no image for 15:19 (only the revert image 15:35) | none | - | - | - | - |

Details:
- 2026-06-04 (file tables on Commons): the first sync aborted after the testservers, but the canary pods had already switched to the bad image at 14:44:30 and stayed on it for 11 minutes alone with 22k requests/min each minute: 0 5xx, latency ratio 0.90, so this bad change (never seen as an outage) showed nothing on the canary either; main got it 14:55:30 and the revert reached the canary 15:03:30.
- 2026-03-03 (ImageListPager): canary latency ratio 1.63, 1.42, 1.35 at 00:19, 00:20, 00:21 (mean 588 and 525 ms vs main 360 to 370), 5xx 0. Starts 2.5 min after main began; main latency did not move. The same canary spikes outside [0.7, 1.3] occur in event 03-03 at 01:01 and 01:02 on the revert image, in 06-04 at 14:13 to 14:31 before the bad deploy (ratios 1.3 to 1.5), and in 06-02 at 16:32 to 16:41 (ratios up to 2.6, during an unrelated incident). Over all minutes with at least 8k canary requests the ratio's 5th/median/95th percentile are about 0.84 to 1.01 / 0.93 to 1.08 / 0.97 to 1.32 by event, so a 1.4 to 1.6 spike is rare but not diagnostic.
- 2026-04-08 swift (the clear bad change): 5xx on main rose from 0.15 to 1 to 2 per 100k at 21:21 (about 18 min after canary start), 3 to 5 at 21:30 to 21:45, 17 per 100k at 21:52 (88 per minute on 520k requests) and stayed 5 to 9 until the end of the window at 22:00 (the revert deploy started 21:57). Canary 5xx: 0 to 2 per minute (about 6 per 100k), also rising from 21:21 but lower than main. Latency unchanged (ratio 1.05 to 1.07). So the signal is a slow ramp (swift failures), detectable only about 20 minutes after the canary stage, far longer than the 1.5-minute canary-only phase.
- 2026-06-02 (hCaptcha): a real fleet outage appears at 16:18 to 16:31 (main 5xx 8,800 to 22,000 per 100k, latency 2 to 3.7 s on both canary and main; canary 5xx only 0 until 16:27 then 1,700 to 5,800 per minute). It began 15 min after the revert deploy at 16:03 (revert image on canary 16:06:30), so it is probably unrelated to the hCaptcha change; cause not identified (SAL day pages for that hour did not parse with my queries). Interesting side fact: from 16:19 to 16:22 main had 5xx but the canary had none, a canary-vs-main difference in an outage, in the wrong direction for detection. Treat as an incident example, not a bad-release example.
- Windows were cut at 18:40 for 04-09b although the revert started 18:50, so its "both" phase is the 28 min before 18:10 on the same image.

## Files saved (gitignored, `data/wikimedia/backports/`)
- `bp_<tag>_images_30s.csv` and `bp_<tag>_canarystage_1min.csv` for tags 20260408, 20260409a, 20260409b, 20260210, 20260604, 20260413, 20260303, 20260602, 20251120, 20260603; same columns as round 1 (`unix`, `req_/err5_/lat_sum_` x `canary`/`main`; no latency count).
- `T*.html/.txt` Phabricator tasks: T435305 T405087 T415619 T416456 T417022 T419927 T416164 T434596 T419721 T409367 T415169 T426751 T415007 T418999 T417828 T416548 T422946 T418327 T403829 T328872.
- Scripts: `/tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/search_backports/` (pages.py, orig.py, ph.py, fetch.py, runall.sh, img.py, an.py) and `revert_rows.json` (SAL revert rows).

## Requests used
Grafana 40 of 100 (10 events x 4 queries), all >= 1.2 s apart, User-Agent canary-pomdp-research/1.0. SAL about 45 pages (11 revert pages, about 25 phrase searches, 4 day pages), Phabricator 20 pages. No other host; Gerrit not needed.

## Next leads
1. The clear bad-change shape is a slow fleet ramp (swift, 04-08): use it as a test case for a "slow-onset regression" (5xx from 0.15 to 3.5 per 100k over 30 minutes, canary 2.5 per 100k), not a step change.
2. Other reverted backports with web-facing errors whose original deploy was a backport but could not be matched by title: #19 to #28 (find the bad deploy via the task's SAL excerpt, as I did for T405087 and T328872); each would give another event at 4 queries.
3. 2026-06-02 16:18 incident (5xx up to 22 percent for about 13 min): find its cause in SAL by hour or a Phabricator incident report (wikitech incident documents, host wikitech.wikimedia.org); useful as a real fleet outage with canary telemetry, even if not release-caused.
4. The 04-09b window should be extended to 18:50 and the 04-13 / 06-02 / 06-03 events checked for config-only deploys (no image change; canary then sees the bad config at the same time as main).

## Check by Claude (2026-11-17)
Spot-checked `data/wikimedia/backports/bp_20260408_canarystage_1min.csv` (5xx per 100k requests, every 6th minute): fleet 5xx rises from about 0-0.6 before 21:16 to 3-17 by 21:34-21:58. The canary rises with it but is **not consistently lower than main**: for example 12.7 vs 5.3 at 21:40 and 11.7 vs 16.9 at 21:52, with zero-count minutes in between (the canary serves about 1% of traffic, so its per-minute counts are a handful of errors). Read the 04-08 event as "the canary moved with the fleet, noisily", not "the canary stayed below main".
