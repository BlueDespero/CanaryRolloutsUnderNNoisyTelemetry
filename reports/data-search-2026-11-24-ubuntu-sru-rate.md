# Ubuntu SRU regression rate by year (2023-2025), 2026-11-24

**Verdict: 0.27-0.55 regression-update bugs per 100 SRU publications (0.33-0.45 pooled, Wilson 95%). That is about 10 times below the project's 5% prior. It is a floor, because tagging is manual and incomplete, so it neither supports nor refutes 5%; it supports a prior sweep starting at about 0.5%.**

This re-checks and extends the 2026-11-17 distro-updates report (same method, extended with distinct packages and a live re-query of the denominator). Requests: 5 to api.launchpad.net, 1 to phased-updates.ubuntu.com, all well under 2/s. No personal data used.

## Exact queries
- Denominator (live, 24 Nov): `GET https://api.launchpad.net/devel/ubuntu/+archive/primary?ws.op=getPublishedSources&pocket=Updates&created_since_date=YYYY-01-01&ws.show=total_size`. Cumulative counts: since 2023-01-01 = 49,043; since 2025-01-01 = 20,395; since 2026-01-01 = 10,241. A year's count is the difference of consecutive cumulative counts (earlier saved cumulative table in data/distro_updates/launchpad/sru_cumulative_counts.json agrees; every figure is offset by the 2026 publications made since 17 Nov, 449, so yearly differences are unchanged).
- What is counted: source package publications (one source package version published to the Updates pocket of one series). The same package SRU'd to three series counts three. Binary publications are not counted. The Updates pocket also receives copies of security uploads, so security updates are in the denominator.
- Numerator: bug tasks tagged `regression-update` on the Ubuntu distribution, all statuses except Invalid, grouped by task `date_created`. The saved file data/distro_updates/launchpad/regression_update_tasks.json holds the 2,300 tasks (bug id, date, status, target package), fetched with `.../ubuntu?ws.op=searchTasks&tags=regression-update&ws.size=150&status=<each status>` and followed through `next_collection_link`.
- Live count check: `searchTasks&tags=regression-update&created_since=2025-01-01T00:00:00Z&created_before=2026-01-01T00:00:00Z&ws.show=total_size` returned 18 with the default status filter only (open statuses). With all statuses the saved data gives 58 tasks, so a default query hugely undercounts (Fix Released and Expired are hidden). Always list statuses explicitly.

## Counts and rates (per 100 SRU publications, Wilson 95% interval)
| Year | SRU publications | Tasks | Distinct bugs | Distinct source packages | of which not kernel (`linux*`) | Bugs per 100 | Packages per 100 |
|---|---|---|---|---|---|---|---|
| 2023 | 10,545 | 76 | 54 | 58 | 51 | 0.51 (0.39-0.67) | 0.55 (0.43-0.71) |
| 2024 | 18,102 | 61 | 49 | 41 | 35 | 0.27 (0.20-0.36) | 0.23 (0.17-0.31) |
| 2025 | 10,153 | 58 | 49 | 41 | 35 | 0.48 (0.37-0.64) | 0.40 (0.30-0.55) |
| 2023-25 | 38,800 | 195 | 149 | 114 (distinct across years) | n/a | 0.38 (0.33-0.45) | 0.29 (0.24-0.35) |

Notes on the table: a "distinct package" is a target source package with at least one tagged bug that year, so the packages column is the closest proxy for "distinct bad updates" (a package can appear in several years, hence 114 is not the sum). Bug counts differ by 1-2 from the 17 Nov table (52/48/47) because here a bug counts in every year in which any of its tasks was created; the earlier table used each bug's earliest task. 2024 has a low rate partly because the denominator is inflated by the 64-bit time_t transition (noble publications 2024 about 9,600 per the earlier report). Using noble-adjusted denominators would raise 2024 toward 0.4-0.5.

## Phased-update halts
Not re-derived here. The earlier work (data/ubuntu_halts, reports/data-search-2026-11-17-leads3.md) found only about 10 dated phased-update halts in total, so the link "regression-update bug leads to halt" cannot be counted per year: at most about 10 halts against 149 bugs (2023-25), well under 10%. Most tagged regressions are caught or reported after phasing has finished or by hand. phased-updates.ubuntu.com answered HTTP 200 from the root, but no per-update halt history API was used.

## Caveats
- Tagging is manual (SRU team, QA volunteers). Untagged regressions are missed, so every rate is a lower bound. Auto-expired, unconfirmed reports are included (the confirmed-ish variant is about 30% lower, from the 17 Nov report).
- Bugs are dated when filed, which can be weeks after the update; one bad update can have several bugs and one bug can cover several packages.
- The unit is a package update in one series, not a service release. Updates are already filtered by -proposed testing and phasing, so this is a post-gate rate.
- Denominator includes security copies and mass events (time_t 2024, kernel respins), which lower the rate. Kernel tasks are 13-25 per year of the tasks.
- Tasks have no series field, so per-series rates are not available.

## Verdict on the 5% prior
Per-update observed bad rate is about 0.3-0.5%, with plausible true values, allowing for several-fold under-tagging, of perhaps 1-3% at most. 5% is therefore on the high side for a well-gated distro update channel, though not excluded for an unscreened release. Keep 5% as the base case (anchored by incident-rate sources) and run the prior sweep at 0.5%, 2% and 5%, citing this as the low anchor.
