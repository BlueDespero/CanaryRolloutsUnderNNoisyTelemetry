# Data search 2026-11-17: Linux distro update channels (Ubuntu SRU, Fedora Bodhi)

**Verdict: two new countable per-update bad rates, both far below 5%: Ubuntu about 0.4-0.6 regressions per 100 SRU publications (2020-2026); Fedora about 0.4-0.6% of updates unpushed, of which only about 0.14% carry negative karma. They measure "bad update that humans noticed and labelled", not "bad release", so they are lower bounds, not evidence against 5%.**

Dedupe: read reports/data-search-log.md (both were open leads, lines 118-119) and round 3 (Ubuntu halts only; no overlap). Requests: about 70 to api.launchpad.net, about 20 to bodhi.fedoraproject.org, all >=1.1 s apart, User-Agent canary-pomdp-research/1.0. No names or emails kept.

## 1. Ubuntu SRUs (method fixed before counting)
- Numerator: distinct Launchpad bugs with a bug task tagged `regression-update` (Ubuntu's mark for "a regression that reached -updates"), by the bug task's `date_created`, earliest task per bug. Query: `GET https://api.launchpad.net/devel/ubuntu?ws.op=searchTasks&tags=regression-update&ws.size=150&status=New&status=Incomplete&status=Opinion&status=Confirmed&status=Triaged&status=In Progress&status=Fix Committed&status=Fix Released&status=Won't Fix&status=Expired&status=Deferred` followed through `next_collection_link` (Invalid excluded; the default status filter alone returned only 318 tasks, so statuses were listed explicitly). 2300 tasks, 2121 bugs. Two variants: "all" (any status except Invalid) and "confirmed-ish" (bug has a task in Fix Released, Fix Committed, Confirmed, Triaged or In Progress; this drops Expired, 893 tasks, which are auto-expired unconfirmed reports).
- Denominator: source publications to the Updates pocket, `GET .../ubuntu/+archive/primary?ws.op=getPublishedSources&pocket=Updates&created_since_date=YYYY-01-01&ws.show=total_size`; a year's count is the difference of consecutive cumulative counts. One publication = one source package version published to -updates in one series (a package SRU'd to 3 series counts 3).
- Tasks are filed against the source package ("linux (Ubuntu)"), with no series field, so per-series rates are not possible from this query. Per-series denominators are saved anyway.

| Year | regression-update bugs, all | confirmed-ish | Updates-pocket publications (all series) | per 100, all | per 100, confirmed-ish |
|---|---|---|---|---|---|
| 2020 | 62 | 48 | 5,562 | 1.11 | 0.86 |
| 2021 | 67 | 40 | 7,186 | 0.93 | 0.56 |
| 2022 | 36 | 30 | 8,645 | 0.42 | 0.35 |
| 2023 | 52 | 36 | 10,545 | 0.49 | 0.34 |
| 2024 | 48 | 39 | 18,102 | 0.27 | 0.22 |
| 2025 | 47 | 36 | 10,153 | 0.46 | 0.35 |
| 2026 (to 17 Nov) | 96 | 54 | 9,792 | 0.98 | 0.55 |
| **2020-2026** | **408** | **283** | **69,985** | **0.58 (Wilson 95%: 0.53-0.64)** | **0.40 (0.36-0.45)** |

Series denominators (Updates publications per year, from cumulative counts): focal 1605/3059/3712/2883/2614/877 (2020-2025); jammy 1929 (2022), 4325, 4264, 3049; noble 9642 (2024, inflated by the 64-bit time_t transition), 4133 (2025); bionic 2075/1817/1883/881.

Caveats:
- Under-tagging: the tag is applied by hand by SRU/QA volunteers; regressions never tagged are missed. The rate is a floor.
- Late tagging: a bug is dated when filed, which can be weeks after the update; late 2026 bugs may still be filed, but 2026 is already the second-highest year.
- Denominator is inflated and noisy: security uploads are also copied into -updates, mass events (2024 time_t, kernel respins) add publications, and the same package in several series counts several times. Kernel (`linux-*`) tasks are a large share of the numerator (29 of 96 tasks in 2026).
- One bug can cover several uploads and one upload several bugs. The unit is "publication", not "release decision", and Ubuntu already phases updates (halts, round 3), so these updates are partly filtered.
- Old publications may be purged, so 2020-2021 denominators could be slightly low (rate high).

## 2. Fedora Bodhi
Rubric (written before counting). Per release, from `https://bodhi.fedoraproject.org/updates/?releases=F41&status=<s>&rows_per_page=1` (`total` field), for status stable, unpushed, obsolete. Resolved updates = stable + unpushed (obsolete = superseded by a newer build, not judged bad, left out). Bad = unpushed. Bad with feedback = unpushed with at least one negative-karma comment (comments fetched, only karma and counts kept). The API exposes no regression flag; no comment text was classified.

| Release | stable | unpushed | obsolete (not used) | unpushed share of resolved | unpushed with a negative comment | share |
|---|---|---|---|---|---|---|
| F41 | 27,830 | 151 | 3,907 | 0.54% | 39 (karma<0: 33) | 0.14% |
| F42 | 26,798 | 153 | 1,097 | 0.57% | 39 (29) | 0.14% |
| F43 (still running, 235 in testing) | 36,179 | 157 | 1,274 | 0.43% | 49 (40) | 0.13% |

Roughly 75% of unpushed updates have no negative comment: they were withdrawn by the maintainer (wrong build, superseded, tests failed). Counts are about 150 per release, so the binomial uncertainty is about +-0.04 percentage points on the 0.5% rates and about +-0.03 on the 0.14%.

Caveats: unpushed is not always "bad" (maintainer housekeeping); karma is human feedback, not telemetry; many bad updates are quietly obsoleted by a fixed successor (3-4k obsolete in F41) and are not counted, so the true share withdrawn for problems is higher than 0.5% but not measurable here; updates that reached stable and were bad later are invisible. Fedora also gates on karma and 7 days in testing, so these are post-gate rates.

## What it means for our 5% prior
Both channels give 0.1-1% per update, 5-40 times lower than 5%. They are not contradictory: they count updates after a testing gate (Fedora: 7 days / karma; Ubuntu: -proposed plus phasing), only bugs people tagged or unpushed, and per package version, not per release. Honest reading: a lower bound of roughly 0.5% for "obviously bad and reported", with the 2-5% incident rates from Prime Video, a bank and DORA still the better anchor for 5%. Useful for a prior sweep (0.5%, 2%, 5%) rather than as a replacement.

## Files
- data/distro_updates/launchpad/regression_update_tasks.json (bug id, created date, status, target package; 2300 rows)
- data/distro_updates/launchpad/sru_cumulative_counts.json
- data/distro_updates/bodhi/unpushed.json (461 unpushed updates: alias, status, karma, type, date, builds, comment counts)
- Scripts: /tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/search_distros/lp.py and bodhi.py
