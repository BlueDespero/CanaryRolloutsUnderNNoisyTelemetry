# Wikimedia train-stats: trains, rollbacks and blockers per year (2026-11-24)

## Source
- Local copy `data/wikimedia/train.db` (62.8 MB, fetched 13 Nov), opened read-only with sqlite3. It is the `data/train.db` of the public repo `gitlab.wikimedia.org/repos/releng/train-stats` (reachable, HTTP 200).
- **Coverage ends in November 2023.** The newest train is 1.42.0-wmf.4 (start 2023-11-07). The upstream repo's last commit is 2023-11-11 and it has no newer database, so **2024, 2025 and 2026 cannot be counted from this source**. Of the four requested years only 2023 exists, and only through 7 Nov (43 trains). The table below adds 2016-2022 for context.
- The `train-stats.toolforge.org` front end did not connect from here (no response).

## Schema (tables and columns that matter)
- `train(id, version, conductor, patches, rollbacks, rollbacks_time, group0_delay_days, group1_delay_days, group2_delay_days, total_time, start_time, group1, group2)`: 330 rows, one per weekly train. The conductor column holds a person's name; it was not read or kept.
- `blocker(id, train_id, blocked, unblocked, blocker, unblocker, removed, resolved, task, url, status, group_blocked, group_unblocked)`: 1,386 blocker tasks, linked to trains. `group_blocked` is -1 (raised before group0), 0, 1 or 2.
- Other tables (`patch`, `file`, `bug`, `bug_*`) are patch and bug metadata and not used.

## What marks a rollback
Rollbacks are recorded directly but only as per-train aggregates. From the upstream `trainstats.py`:
- `train.rollbacks` counts commits to `wikiversions.json` that move at least one wiki from this train's version to an **older** version, at any group. A train has a rollback when `rollbacks > 0`.
- `train.rollbacks_time` is the total seconds this version was rolled back before being rolled forward again. It is not the time from reaching a group to the rollback.
- **Not recorded:** which group was rolled back, and the time from a group's start to the rollback. Group start times are not stored either, only day delays.
- Group proxy: `blocker.group_blocked` (the group in progress when a blocker task was raised) on trains with a rollback. Limit: blockers are Phabricator tasks, so they include non-reverting issues and pre-train blockers (group -1), and they do not say which group was reverted.
- Time proxy: none usable. Median first blocker on rollback trains is before the train start, because blockers are often carried over.

## Per-year counts (trains by `start_time`, UTC; Wilson 95% interval)
| Year | Trains | With rollback | Share (95% CI) | With blocker | Share (95% CI) | Both |
|---|---|---|---|---|---|---|
| 2016 | 37 | 17 | 45.9% (31.0-61.6) | 33 | 89.2% (75.3-95.7) | 16 |
| 2017 | 36 | 19 | 52.8% (37.0-68.0) | 31 | 86.1% (71.3-93.9) | 18 |
| 2018 | 40 | 20 | 50.0% (35.2-64.8) | 36 | 90.0% (76.9-96.0) | 19 |
| 2019 | 42 | 18 | 42.9% (29.1-57.8) | 38 | 90.5% (77.9-96.2) | 18 |
| 2020 | 42 | 25 | 59.5% (44.5-73.0) | 39 | 92.9% (81.0-97.5) | 25 |
| 2021 | 42 | 28 | 66.7% (51.6-79.0) | 42 | 100% (91.6-100) | 28 |
| 2022 | 48 | 19 | 39.6% (27.0-53.7) | 47 | 97.9% (89.1-99.6) | 19 |
| 2023 (to 7 Nov) | 43 | 17 | 39.5% (26.4-54.4) | 39 | 90.7% (78.4-96.3) | 16 |
| 2024 | n/a | n/a | n/a | n/a | n/a | n/a |
| 2025 | n/a | n/a | n/a | n/a | n/a | n/a |
| 2026 | n/a | n/a | n/a | n/a | n/a | n/a |
| All | 330 | 163 | 49.4% (44.0-54.8) | 305 | 92.4% (89.1-94.8) | 159 |

Rollback events: 98 trains with 1, 40 with 2, 17 with 3, 8 with 4 or more.

## Group split (proxy: group when a blocker was raised)
- Rollback trains (163), first blocker's group: before group0 (-1) 112, group0 30, group1 16, group2 1 (4 trains have no blocker).
- All blockers on rollback trains (871): -1 294, group0 234, group1 247, group2 96. All 1,386 blockers: -1 520, group0 329, group1 397, group2 140.
- Direct rollback-by-group counts are not in the database.

## Caveats
- A train counts as "rolled back" if any wiki was reverted to an older version, including partial and brief reverts that restore service quickly or reflect a blocker found before wide exposure. It is closer to "a deploy needed a revert action" than to "a bad release reached users".
- Blocker share is above 90% in nearly every year, so blockers are routine process markers, not a bad-release signal.
- Trains are weekly deploys of about 300 patches each, not single releases, so the unit differs from the project's one-release POMDP.
- Counts are per train, not per group, so the denominator for a group-level rate is also missing.

## Verdict on the 5% prior
Not comparable and not usable as a direct estimate: any-revert shares of 40-67% per train (2022-2023: about 40%) are an order of magnitude above 5%, but they count partial, quickly caught reverts of a 300-patch bundle. The data say rollbacks in this pipeline are common and mostly come with an existing blocker. Nothing here covers 2024-2026. Earlier reports (`reports/data-search-2026-11-14-bad-releases.md`, `reports/data-search-2026-11-16-round1.md`) hold the narrower 2025-26 bad-deploy list.

## Coordinator check (24 Nov)

Per-year trains and trains with rollbacks > 0, recounted from the local
train.db (read-only): 2016 17/37, 2017 19/36, 2018 20/40, 2019 18/42,
2020 25/42, 2021 28/42, 2022 19/48, 2023 17/43. This matches the report.
Over 2016-2023, 163 of 330 trains (49%) had at least one rollback.
