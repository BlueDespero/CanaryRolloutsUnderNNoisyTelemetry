# Mozilla perf-alert bugs filed in 2025: how they were resolved

Checked 2026-11-24. Question: of Mozilla performance-alert bugs (Bugzilla keyword `perf-alert`, a sheriff filed the bug because the alert looked real), how many ended as noise, as "real but accepted", and as "real and fixed"? This is the second stage, after a bug exists. The first stage (18.1% of triaged alert groups were noise, Zenodo 15465568) is in `data-search-log.md`.

## Queries (Bugzilla REST, anonymous, count_only, at most 2 requests/s)

Base (BASE): `https://bugzilla.mozilla.org/rest/bug?keywords=perf-alert&keywords_type=allwords&f1=creation_ts&o1=greaterthaneq&v1=2025-01-01&f2=creation_ts&o2=lessthan&v2=2026-01-01&count_only=1`

Each count is BASE plus `&resolution=<R>` for R in FIXED, INVALID, WONTFIX, WORKSFORME, DUPLICATE, INCOMPLETE, and `---` (open). A union of EXPIRED, MOVED, INACTIVE, SUPPORT returned 0. Samples: the same URL with `include_fields=id,resolution,summary&limit=0` instead of `count_only`, then `https://bugzilla.mozilla.org/rest/bug/<id>/comment` per sampled bug (last comment only; author names dropped, none kept). A simple `creation_time=` parameter was not used because it has no end bound; the f1/f2 form gives a 2025 window.

## Counts (bugs created 2025-01-01 to 2025-12-31)

| Resolution | Bugs | Share of all 930 | Share of 907 resolved |
|---|---|---|---|
| FIXED | 450 | 48.4% | 49.6% |
| WONTFIX | 324 | 34.8% | 35.7% |
| INVALID | 69 | 7.4% | 7.6% |
| WORKSFORME | 18 | 1.9% | 2.0% |
| DUPLICATE | 43 | 4.6% | 4.7% |
| INCOMPLETE | 3 | 0.3% | 0.3% |
| Open (`---`) | 23 | 2.5% | n/a |
| Total | 930 | | 907 |

Check: 450+324+69+18+43+3+23 = 930, equal to the unrestricted total (930). Nothing is missing.

## Shares (Wilson 95% intervals)

| Quantity | Estimate | 95% CI |
|---|---|---|
| Noise-like, strict mapping: INVALID + WORKSFORME (87) / 907 resolved | 9.6% | 7.8-11.7% |
| Same, excluding 46 duplicates/incomplete (87/861) | 10.1% | 8.3-12.3% |
| Upper mapping: plus the ~12% of WONTFIX that the sample shows were noise-like (about 39 bugs) / 907 | 13.8% | 11.7-16.2% |
| Loose upper bound: plus 20% of WONTFIX / 907 | 16.6% | 14.4-19.2% |
| Real and fixed: FIXED / 907 | 49.6% | 46.4-52.9% |
| Real and fixed, of 861 non-duplicate | 52.3% | 48.9-55.6% |
| Real, accepted: WONTFIX / 907 | 35.7% | 32.7-38.9% |
| Real, accepted, of 861 | 37.6% | 34.5-40.9% |
| Duplicate / 907 | 4.7% | 3.5-6.3% |

Sample-based sub-estimates (hand-read, my judgement): of 30 INVALID/WORKSFORME bugs (sampled from all 87, seed 1), about 9 (30%, CI 17-48%) were clearly "noisy graph, no regression" or "values returned to baseline". The rest were mostly process closures (see below). Of 30 WONTFIX, about 4 (13%, CI 5-30%) were noise-like. So a tighter noise estimate is roughly (87 x 0.30 + 324 x 0.13) / 907, about 8%, with the 9.6% to 13.8% range as the bracket I would quote.

## What the sampled comments show

INVALID/WORKSFORME (30 of 87 read): "INVALID" does not mean noise only.
- Noise or no real regression (about 9): "graph appears quite noisy", "values seem so random, ignore", "numbers are similar or lower", "this measurement is noise", "returned to values as before".
- Alert or bug was wrong or administrative (about 12): malformed summary, duplicate filing, telemetry-alert tracking bugs closed INVALID, bugs closed because the alert was misattributed to a different change after retriggers, closed while "still under investigation", needinfo clean-up.
- Real change, no product impact (WORKSFORME, about 4): "valid change detected but the product was not impacted", reverted shortly after, size trade-off.
- Too short to classify (about 5): "Resolving as invalid", "Thank you".
So INVALID+WORKSFORME is an upper bound for pure noise within the group, but it is the best cheap proxy for "the alert did not mean a regression".

WONTFIX (30 of 324 read): mostly "real but accepted".
- Real, accepted trade-off (about 22): "known regression we decided to take", "expected with this change", "improvements outweigh the minor regression", installer size growth for features, "accept as new baseline", "regression is so small".
- Noise-like or not the cause (about 4): "numbers back at pre-regression levels", "nothing suggests this change is responsible", "mixed effect, not an overall regression", measurement change.
- Unclear (about 4): one-word thanks.
So WONTFIX is mapped to real-accepted, with an error rate of about 10-15%.

## Caveats

- Second-stage share only. These bugs exist because a sheriff already judged the alert worth a bug; alerts judged noise earlier never got one. The alert-level noise share is larger (18.1% of triaged groups in the 2023-24 dataset; see log).
- The resolution field is a workflow label, not ground truth. INVALID is used for administrative closures, WONTFIX for small or accepted regressions, and FIXED can include bugs resolved by a back-out. A "real" regression may be too small to matter.
- Mapping is from my reading of 60 comments (30 of 87 INVALID/WORKSFORME, 30 of 324 WONTFIX); classification is judgement, intervals on sample shares are wide (about +/-15 points).
- Last comment only; some closing comments are one word and do not reveal the reason. Summary titles were also used.
- 23 open bugs excluded; late resolutions would shift counts slightly. Bugs created in 2025 are still being triaged in Nov 2026 only to a small degree.
- CI performance alerts (Perfherder on Firefox builds) are not production canary telemetry (kind 2 evidence, not kind 1 or 3).
- Bug reports were fetched with author names dropped; none are named here.

## Verdict

Useful as a cross-check, not as a model input. Among filed 2025 perf-alert bugs, about 10% (strict) to 14% (generous) were noise-like, 50% were fixed, 36% were real but accepted. Together with the alert-level 18.1%, it supports the story that a large share of alerts is noise, but most alerts that survive human triage are real. Not a canary-health label (no deployment or telemetry link).
