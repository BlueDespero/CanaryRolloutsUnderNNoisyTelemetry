# Third brief for Gemini: feedback on round 2 and a narrower request (26 Nov 2026)

## Feedback on round 2

Your conclusion was right: no public source checks every box at scale. I verified your four
candidates live, without a login:

| Your candidate | What the live check found |
|---|---|
| C01 LLVM LNT | Wrong instance. Linaro runs on port 9094, and we can reach only port 443. The main server `lnt.llvm.org` (LNT v5, public API `/api/projects/{p}/suites/{s}/regressions`) has **28 regressions in total**: 23 `detected` (never triaged), 2 `confirmed`, 2 `fixed`, 1 `not_to_be_fixed`. |
| C02 WebKit perf | The API is public, but `/api/analysis-tasks` holds **2 tasks, from 2018**. |
| C03 Grambow et al. | The repository is real, but it has about 5 real regressions, and the "truth" is a second benchmark rather than a verdict or an outcome. |
| C04 Mooselab | The repository URL you gave did not resolve. Its labels come from a Mann-Whitney test with Cliff's delta, the same kind of test as the detectors, so using them as truth is circular. |

What went wrong in rounds 1 and 2:
- **"Public dashboard" was taken to mean "public labels".** In rounds 1 and 2 that
  assumption failed for Skia Perf, Bencher, CodSpeed and GitLab.
- **The labels existed, but the counts were never checked.** LNT and WebKit both have the
  right schema and almost no rows.
- **Labels made by a statistical test are not ground truth for us.** We are comparing
  statistical tests.

## Two changes for round 3

### 1. A second, easier class of data now counts

The aim is to build a set of real changes. Two tiers now count:

- **Tier A (as before):** for each change, a series with a real-or-noise label. Both
  classes are present.
- **Tier B (new):** confirmed real regressions only, with no noise class. A regression
  counts as confirmed if it was reverted or backed out, fixed with a linked fix, or
  bisected to a culprit by a human.
  - Each regression needs a public per-commit or per-build series of the measured metric:
    at least 15 calm points before the culprit and 10 after.
  - We need **at least 30 such regressions** in one project.
  - Why this helps: it measures how often each detector catches a real regression and how
    fast. It also measures false alarms on the calm points before each change. Only the
    "flagged a change that was fine" measure is missing.

Error or crash counts with a denominator (requests, sessions, reports) are worth more than
benchmark timings in either tier, because they match a canary's error rate.

### 2. Evidence rules

For every candidate, give:
- the exact URL for the labels and the exact URL for the series;
- for each URL, whether you actually fetched it, with the first 200 characters of the
  response, or "not fetched";
- the number of labelled changes in each class, counted from the data, not from a
  paper's abstract.

An empty answer is acceptable. One verified source is worth more than ten guesses.

## Targets to verify (hypotheses, not claims)

1. **Go.** Join `perf.golang.org` per-commit series with `golang/go` issues or commits that
   revert a CL "because of a performance regression", or that are labelled Performance
   and bisected to a CL. Are there 30 or more such cases since 2022 with a series around
   each?
2. **.NET.** `dotnet/perf-autofiling-issues`: does each auto-filed regression issue link
   to its raw data points or a public CSV/JSON (not just a PNG)? How many are closed as
   fixed or with a linked PR, and how many as "not planned"/noise?
3. **Lucene and Elasticsearch nightly benchmarks** (`benchmarks.mikemccandless.com`,
   Elastic's public nightly Rally charts). The nightly charts carry hand-written notes
   naming the change behind a regression. Can the series and the notes be downloaded, and
   how many regressions are noted? (Tier B.)
4. **More of Mozilla Perfherder.** We already used talos, browsertime, build_metrics,
   awsy, devtools and mozperftest on the desktop repositories. Which other frameworks or
   repositories (Android/Fenix, the JS shell, the `autoland` vs `mozilla-central`
   splits) have triaged alerts, and how many in each class?
5. **Other projects using Mozilla-style sheriffing or Perfherder-like tooling** with
   public, structured alert states: for example Servo, Firefox for iOS, Thunderbird
   perf, or any project running a Perfherder or Treeherder fork.
6. **Reverts as labels at scale.** Any public data set joining "commit reverted because
   of a performance or error regression" with a per-commit measured series: for example
   from an ICPE, MSR or ICSE paper on performance regressions. The package must be under
   100 MB, or have files that can be downloaded one by one.
7. **Error-rate series around releases:** any open-source service or app publishing
   per-release or per-day error or crash rates with a denominator (sessions, users,
   requests) **and** a record of releases that were halted, rolled back or hot-fixed.

## What we cannot use, whatever its quality

- Anything that needs a login, an API key or an OAuth flow.
- Hosts on a port other than 443.
- A single download over 100 MB (we can ask for an exception, so name the size), or data
  that is only reachable by cloning a large git repository.
- Fault-injection, testbed or synthetic data.
- Sources already checked: see the attached `datasets-checked.md` and the round-2
  "rejected" table.
