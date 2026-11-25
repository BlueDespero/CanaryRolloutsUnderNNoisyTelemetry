# Mozilla public data: how many more labelled bad changes exist? (searched 25 Nov 2026)

Scope: a new, separate test; the existing Perfherder test (talos + browsertime, autoland, 77 real regressions) is unchanged. All numbers come from live API calls on 25 Nov 2026 (1 request/s per host, no people fields saved). Raw samples are in `data/mozextra/` (gitignored): `counts.csv`, `frameworks.json`, `repos_raw.json`, `series_*.json`, `sig_*.json`, `crash_*.json`, `bz_*.json`.

## 1. Perfherder alert summaries by framework, repository and triage status

Method: `/api/performance/alertsummary/?framework=<id>&repository=<id>&status=<s>&limit=1`, read `count`. Queried 11 frameworks x 6 repositories (autoland 77, mozilla-central 1, mozilla-beta 6, try 4, mozilla-release 7, firefox-dev 148) x statuses 8, 7, 3 (198 queries). Only non-zero rows are shown; every framework/repo pair not listed returned 0 for all three statuses. Firefox-android, fxrecord, telemetry, mozharness, platform_microbench and vcs had no labelled summaries anywhere.

"Real" = backed out (8) + fixed (7). "Noise" = invalid (3).

| framework (id) | repository | backed out (8) | fixed (7) | real (8+7) | invalid (3) |
|--|--|--|--|--|--|
| talos (1) | autoland | 6 | 20 | 26 | 247 |
| browsertime (13) | autoland | 17 | 41 | 58 | 477 |
| **already used (talos+browsertime)** | | 23 | 61 | **84** | 724 |
| build_metrics (2) | autoland | 8 | 5 | 13 | 98 |
| build_metrics (2) | mozilla-beta | 0 | 0 | 0 | 7 |
| build_metrics (2) | mozilla-release | 0 | 0 | 0 | 2 |
| devtools (12) | autoland | 7 | 8 | 15 | 118 |
| devtools (12) | mozilla-beta | 0 | 0 | 0 | 4 |
| mozperftest (15) | autoland | 1 | 8 | 9 | 43 |
| awsy (4) | autoland | 0 | 4 | 4 | 2 |
| js-bench (11) | autoland | 0 | 0 | 0 | 1 |
| **new frameworks total** | | 16 | 25 | **41** | 275 |

Findings:
- Extra real cases from other Perfherder frameworks: **about 41** (build_metrics 13, devtools 15, mozperftest 9, awsy 4). That is roughly half of what we already have, with the same labelling process and the same API, but a mix of metric types.
- The talos+browsertime row gives 84 here versus 77 in our test; the 7 difference is presumably our own filters or deduplication (not checked here).
- mozilla-central, try, mozilla-release and firefox-dev have zero labelled summaries in every framework (alerts are generated on autoland; beta only has a few invalid ones). Other repositories add nothing.
- Invalid (noise) labels are plentiful (275 new), so false-alarm tests would be well powered even though the real class is small.

## 2. Noise character of awsy and build_metrics

Fetched `/api/project/autoland/performance/data/?signature_id=<id>&start_date=2026-09-25&end_date=2026-11-25` (the API returns at most 500 points per series for these; the series files keep only timestamp, value, signature id).

| series | what it measures | points | mean | CV (sd/mean) | adjacent-push robust sd / mean |
|--|--|--|--|--|--|
| awsy 5650359, "Resident Memory", linux2404 shippable | resident set size of the browser after the AWSY test (open many tabs, then close), in bytes | 500 | 1.34 GB | 1.4% | 1.6% |
| awsy 5650372, "Explicit Memory, After tabs open" | heap memory the browser itself allocated, at the "after tabs open" checkpoint | 500 | 3.49 GB | 2.6% | 0.7% |
| build_metrics 1921097, "installer size", linux64 shippable | size of the installer in bytes | 4332 | 100.5 MB | 0.84% | 0.48% |
| build_metrics 1921096, "compiler_metrics, num_static_constructors", linux64 shippable | count of static constructors in the build | 4368 | 147.7 | 0.8% | 0 (only 4 distinct values: 146-149) |

Noise character:
- awsy: continuous, roughly 1-3% run-to-run variation, one value per push. The explicit-memory series visibly alternates between two levels (about 3.15 GB and 3.53 GB, e.g. first values 3.15, 3.53, 3.17, 3.54), so it is bimodal or mixes two job types; plain Gaussian noise is a poor model. Resident memory looks closer to unimodal with a 1.4% sd. Both are strictly positive and fairly heavy-ended. There are only 4 real and 2 invalid labelled summaries, so awsy is not useful as a labelled test.
- build_metrics: two very different kinds. Counts such as static constructors are discrete and almost constant (a step is a clean level shift, noise near zero). Installer size should be deterministic for a given source, yet the series shows 4318 distinct values in 4332 points with a 0.8% spread. I did not establish why (possibly several build variants or configurations share one signature; unchecked). Treat installer size as low-noise, step-like, with some unexplained scatter. The 4300+ points in two months show that builds run per push, so these series are dense.
- build_metrics is the better of the two: 13 real and 98 invalid labels, and a clean step-change shape.

## 3. Crash data with real bad versions

APIs checked (all returned data without credentials; no API key needed for these queries):
- crash-stats SuperSearch works, including per-build per-day counts in one call: `/api/SuperSearch/?product=Firefox&release_channel=nightly&_aggs.build_id=_histogram.date&_results_number=0&date=>=2026-11-18`. It returns, for each build id (a timestamp such as 20261122093227, one per Nightly), crash counts per UTC day. Adding `signature==<sig>` restricts to one crash signature (tested with `pages_decommit`; saved in `crash_sig_sample.json`). Samples: `crash_nested.json`, `crash_hist_sample.json`.
- product-details.mozilla.org gives release dates and the current channel versions (`firefox_history_major_releases.json`, `firefox_versions.json`; Nightly is 163.0a1). It lists releases, not Nightly builds.
- data.firefox.com is up (a dashboard page returned) but I found no machine-readable crash-per-build series there.
- Missing: there is no denominator. SuperSearch gives raw crash-report counts, not crashes per usage. Nightly crashes on a build id peak at a few hundred to a few thousand per day (the biggest recent Nightly build had 2,153 over 4 days, 1,734 on one day) and then decay as users update. Per-build counts are therefore confounded by how many users run that build on that day. A usable rate needs an active-user count per build, which I did not find in a public API (the `/api/ADI/` service does not exist). That is the main limit.

Labelled bad builds in Bugzilla (resolution FIXED, no individual names saved):
| search | bugs |
|--|--|
| summary contains "crash spike" | 47 (all dates), only about 6 since 2020 and some are not about builds |
| summary contains "spike in crashes" | 20 |
| summary contains "respin" | 55 in Firefox/Core/Toolkit/Release Engineering, mostly 2007-2019 build-system tickets, only 31 in release components; not a usable label |
| keywords `topcrash` | 2,260 (all dates) |
| keywords `topcrash` + `regression` | 1,065 (all dates); **157 created since 1 Jan 2024** (43 in 2024, 51 in 2025, 63 in 2026 to date) |
| of those 157: has a `regressed_by` bug | 147; all 157 carry a crash signature |

So the realistic label source is `topcrash` + `regression` bugs with `regressed_by` and a crash signature, about 50-60 per year. Each gives: a signature, the bug that introduced it (the cause), and a fix. Per-build per-day counts for that signature are retrievable with the call above. Not directly available: the first bad Nightly build id. It must be derived from the regressing bug's landing date, matched against Nightly build ids (a mapping step I did not build). The label is also noisy: a bug marked a "regression" often means a slow-burn signature, not a sudden spike on a specific build; many Nightly crash volumes are small (tens per day per build).

Estimate for Nightly cases: roughly 150 candidate bugs since 2024 (about 2.9 years), perhaps a third to a half usable once the first bad build is identified and the signature has enough volume, so on the order of **50-70 labelled Nightly cases** (my estimate, not measured), versus the 9 releases in T3. Negatives (good builds) are plentiful: every other Nightly without a matching signature, though unlabelled crash noise is mixed in. Caveat: the bad build is labelled by cause bug, not by "a rollout was halted", so these are real regressions, not real rollback decisions.

Rolled-back or respun Nightly/release builds are rare and not searchable by a consistent field; the 31 release-component "respin" bugs are mostly old process tickets.

## 4. Recommendation (ranked by extra labelled real cases per effort)

1. **Nightly crash regressions from Bugzilla `topcrash`+`regression`+`regressed_by` plus crash-stats per-build daily counts.** About 50-70 real cases (estimate), roughly 7x T3, with a signature and cause for each. It matches the course story (a build is bad, telemetry arrives per build over days, the decision is roll back or not). Cost: build the bug-to-first-bad-build mapping and handle the missing usage denominator (use crash counts relative to the previous builds or the same day's other builds). Highest value but the most work.
2. **Other Perfherder frameworks (build_metrics, devtools, mozperftest, awsy) on autoland.** About 41 real and 275 noise cases, same API and labelling as the existing test, nearly zero new infrastructure. Best effort-to-gain; build_metrics (13 real, 98 invalid, step-like) and devtools (15 real, 118 invalid) are the most useful. It is a new test, not an extension, because the metric types differ.
3. **Other repositories** (mozilla-central, try, beta, release): 0 real labelled cases; skip.
4. **Respun/"crash spike" bug searches:** a handful of recent cases (about 6 since 2020); too few and too heterogeneous.

If only one is done: option 2 for speed (about 41 cases in a day), option 1 for statistical gain (larger and closer to the rollout problem) if there is time for the mapping.
