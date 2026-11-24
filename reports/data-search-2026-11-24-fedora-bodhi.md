# Data search 2026-11-24: Fedora Bodhi, updates submitted in 2025 (F41, F42, F43)

**Verdict: usable as a lower-bound cross-check, not as a calibration source for the 5% prior. Only 0.58% of 2025 updates (299 of 51,456) were unpushed, and about 1% received any negative karma. The human gate's "-1" is overridden most of the time (an estimated 85% of updates with a negative comment still went stable), but in a hand-read sample about 74% of those -1s describe a real defect, so most are not false alarms in the sense of the project.** Fedora packages are not services, karma is voluntary, and nothing here measures a bad release that nobody reported.

Access: bodhi.fedoraproject.org is reachable (HTTP 200, no auth). About 140 requests, at most 1.6 per second (0.6 s sleep), User-Agent canary-pomdp-research/1.0, about 55 MB downloaded in total. No usernames or emails were kept; only status, karma, dates, counts and negative-comment text (text read, not quoted or attributed). Data is in the scratchpad under bodhi/ (not committed).

## 1. Queries (exact)
Window Q = `submitted_since=2025-01-01&submitted_before=2026-01-01`, base `https://bodhi.fedoraproject.org/updates/`.
- Counts: `?releases=F4x&{Q}&rows_per_page=1` (total = all) and the same with `&status=stable|unpushed|obsolete|testing` (read `total`). `status=revoked` and `status=pending` are not valid or return nothing (revoked gives HTTP 400, pending gives 0), so they are reported as 0 / not available.
- Full unpushed set: `?releases=F4x&{Q}&status=unpushed&rows_per_page=100&page=1..2` (299 updates, fields status, karma, comments).
- Prevalence sample: `?releases=F4x&{Q}&rows_per_page=100&page=P` for 10 systematically spaced pages P per release (rule fixed beforehand: P = round((i+0.5)*N/10), i = 0..9, N = number of pages; default order is newest first), 1,000 updates per release, 3,000 in all. This is a cluster sample of the year, not a simple random sample, so the Wilson intervals are slightly too narrow.
- First-50 rule: `?releases=F42&{Q}&rows_per_page=100&page=1..89`, default order (newest first; the API accepts no negative-karma filter and I did not find a sort flag), keep the first 50 updates with net `karma` < 0. Reached 50 after scanning 8,900 F42 updates (date range 2025-03-11 to 2025-12-30). So "first 50 by date" means the 50 newest.

## 2. Counts by final status (2025 submissions)
| Release | all | stable | unpushed | obsolete | testing | unpushed / all | unpushed / (stable+unpushed) |
|---|---|---|---|---|---|---|---|
| F41 | 8,165 | 7,528 | 70 | 567 | 0 | 0.86% (0.68-1.08) | 0.92% (0.73-1.16) |
| F42 | 14,298 | 13,468 | 132 | 698 | 0 | 0.92% (0.78-1.09) | 0.97% (0.82-1.15) |
| F43 | 28,993 | 28,243 | 97 | 652 | 1 | 0.33% (0.27-0.41) | 0.34% (0.28-0.42) |
| All | 51,456 | 49,239 | 299 | 1,917 | 1 | 0.58% (0.52-0.65) | 0.60% (0.54-0.68) |

Obsolete (replaced by a newer build) is 3.73% (3.57-3.89) of all; it is not counted as bad. Brackets are Wilson 95%. F43's much larger count and lower unpushed rate are partly mass rebuilds and a release still being tested; F41 reached end of life in Dec 2025. The 2025 window means these numbers differ from the earlier all-time counts in data-search-2026-11-17-distro-updates.md.

## 3. Negative karma
Definition A: any comment with karma -1 (negative at some time). Definition B: final net karma below 0 (what the API's `karma` field and the first-50 rule use). A stable update that got one -1 and then three +1 counts for A only.

| Group | n | any -1 comment (A) | net karma < 0 (B) |
|---|---|---|---|
| Unpushed, all (full set) | 299 | 81 = 27.1% (22.4-32.4) | 65 = 21.7% (17.4-26.8) |
| Stable, sample | 2,851 | 27 = 0.95% (0.65-1.37) | 6 = 0.21% (0.10-0.46) |
| Obsolete, sample | 134 | 3 = 2.2% (0.8-6.4) | 1 = 0.7% (0.1-4.1) |
| Every status, sample | 3,000 | 36 = 1.20% (0.87-1.66) | 11 = 0.37% (0.20-0.66) |

Any karma at all (+1 or -1) on 18.2% of sampled updates (16.9-19.7); it varies strongly by release (F41 27%, F42 22%, F43 5%), so feedback is sparse and uneven.

Extrapolated to the population (stable count 49,239 times the sample rate; unpushed counts are exact):
| | stable with feedback | unpushed with feedback | share that still went stable |
|---|---|---|---|
| A: any -1 | about 466 (320-675) | 81 | 85% (80-89) |
| B: net < 0 | about 103 (49-226) | 65 | 61% (43-78) |

So the human gate "caught" (unpushed) between about 15% and 39% of negative-karma updates, and let the rest ship. Seen the other way, 27% of unpushed updates had a -1 at all; about 73% were withdrawn with no negative feedback (maintainer fixed a wrong build, superseded, test gating).

## 4. Sample of 50 negative-karma updates (first-50 rule, F42)
Status: 14 stable, 13 unpushed, 23 obsolete. I read each update's negative comments (usernames dropped) and classified the first -1 by what it says. My classification, single reader, so treat as indicative.

| Class | n | share (Wilson) | Examples of the pattern |
|---|---|---|---|
| Real problem (crash, install conflict, broken dependency, failing tests, regression) | 37 | 74% (60.4-84.1) | "crashes on start", "breaks lockscreen", "nothing provides ...", file conflict on upgrade |
| Packaging nitpick or process objection, no user-visible failure | 7 | 14% | wrong versioning, wrong icon name, hold auto-promotion until a dependency ships |
| Maintainer housekeeping -1 (marking own update as superseded after test failures) | 2 | 4% | |
| Unclear (empty text or bare link) | 4 | 8% | |

By final status: stable 14, of which 13 real (93%, 68.5-98.7) and 1 process; unpushed 13, of which 8 real (62%, 35.5-82.3); obsolete 23 (most were replaced by a fixed build). So a -1 on an update that still shipped was mostly a real defect: either shipped with a known problem, or the problem was small, or it was later fixed. Fedora's gate keeps "unpushed" for severe or confirmed problems and lets a fix-forward update replace the rest.

## 5. Regression follow-up for stable updates
Skipped. The API has no regression flag and no link between an update and the update that fixes it; counting would need free-text matching of notes or bug trackers across 49,239 updates, which is not cheap. (Ubuntu's `regression-update` tag in the 2026-11-17 report is the countable analogue.)

## 6. Caveats
- Karma is voluntary and sparse: 82% of updates had no feedback at all, so "no negative karma" is mostly "nobody looked".
- Unpushed is not "bad": about 73% of unpushed updates had no -1; some are superseded or withdrawn for process reasons. Obsolete hides replacement by fixed builds.
- A -1 is a human report, not a metric breach; many are on edge cases (one hardware model, one architecture).
- Autokarma (default +3 promotes, after 7 days in testing) means the human gate is mostly a timer, and a single -1 can be outvoted.
- Sample of pages is clustered, first-50 is the newest 50 of one release (F42, second half of 2025), classification by one reader.
- Fedora packages are distribution updates reaching users in two stages, not services with live error telemetry, and nobody here measured damage.

## 7. Mapping to the project
- Bad-update rate (prior): about 0.6% unpushed and about 1% with any -1; counting only updates with a real reported defect (about 0.74 x 1.2% = roughly 0.9% of all updates, rough) puts the human-noticed bad rate near 1%, far below 5%. It is a lower bound because silent faults go unreported. It supports "5% is generous" rather than contradicting it, and agrees with the Ubuntu SRU figure (0.3-0.6 per 100).
- Gate false-alarm rate: the human gate's negative signal does not behave as a hard stop. 85% (any -1) or 61% (net -1) of such updates still shipped; but this is not a false-alarm rate, because 74% of the -1s name a real defect. A false-alarm rate in the project's sense (alarm on a healthy release) from this data is at most the non-real share of -1s, about 26% (16-40%) of a population that is itself only about 1% of updates, so about 0.3% of updates. It cannot replace the Wikimedia, Zenodo and NASA false alarm rates used for telemetry gates (the T1 test); use it only as a qualitative example that human gates are sparse and ignorable.
