# .NET perf-alert noise share: definitions (D65, post hoc)

Written on 24 Nov 2026 before any per-year count was taken. Only the all-years totals
from the search on the same day were known (reports/data-search-2026-11-24-perf-triage.md:
28,786 regression issues, 11,830 closed, 3,407 labelled Noise, of which 3,037 closed).
The row is post hoc: it was chosen after the 24 Nov data search.

## Source

`dotnet/perf-autofiling-issues` on GitHub. A bot files one issue per detected benchmark
regression (label `perf-regression`). People, or possibly a bot, add the labels `Noise`
or `Look Again` and close issues. The counts come from the GitHub search API
(`total_count` of issue searches); no issue bodies are downloaded.

## Unit and classes

- **Unit:** an issue with label `perf-regression` created in a calendar year 2023, 2024 or 2025
  (UTC, by `created:`), in state closed at query time.
- **Noise:** closed and labelled `Noise`.
- **Real:** closed, without `Noise` and without `Look Again`.
- **Excluded, reported:** closed with `Look Again` but without `Noise` (unresolved); open issues.

## Measure

- Noise share = Noise / (Noise + Real), per year and pooled over 2023–2025, with a Wilson 95%
  interval.
- The interval assumes independent issues. One benchmark run can file many issues, so it
  is too narrow; this is stated beside it. The issue data cannot support a cluster
  bootstrap without downloading the issues.

## Queries (base `repo:dotnet/perf-autofiling-issues is:issue label:perf-regression created:YYYY-01-01..YYYY-12-31`)

| Class | Added to the base |
|---|---|
| All | (nothing) |
| Closed | `is:closed` |
| Noise | `is:closed label:Noise` |
| Look Again, not Noise | `is:closed label:"Look Again" -label:Noise` |
| Real | `is:closed -label:Noise -label:"Look Again"` |
| Open | `is:open` |

Check: Noise + Look-Again-not-Noise + Real = Closed for each year.

## Caveats fixed in advance

- These are micro-benchmarks on shared CI machines, not canary traffic. The row is
  evidence on how often automated regression alarms are noise, not a test of a policy.
- Who sets `Noise` (a person or a bot) cannot be checked from here: the repository's
  timeline API is not reachable from this session. The share may partly reflect an
  automatic rule.
- A closed issue without `Noise` is not proof of a real regression; it may have been
  closed for other reasons. The share is therefore a lower bound on noise.
