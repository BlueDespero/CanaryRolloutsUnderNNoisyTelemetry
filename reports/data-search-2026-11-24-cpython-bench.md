# Faster CPython benchmark results as a regression-vs-noise dataset (checked 2026-11-24)

Verdict: **Usable** for kind 2 (a documented, dated regression whose before/after shift can be measured against run-to-run noise) and for the noise side of kind 1. Not usable for "a flagged slowdown that turned out to be noise" as a labelled set: there is only one narrative anecdote and two A/A pairs.

## Sources and access
- `faster-cpython/benchmarking-public` (GitHub): raw.githubusercontent.com works for README, RESULTS.md, `results/<dir>/*.json` and `*.md` (all HTTP 200). The repo API (`gh api repos/...`) and github.com HTML pages (tree, issues) return 403 here, so directory listings come only from `RESULTS.md` (1.9 MB, links to every result). `faster-cpython/benchmarking` (the older repo): raw README 404, not readable. `faster-cpython/ideas` README reads fine.
- GitHub search API (the query must contain `is:issue`) works for `python/cpython` and `faster-cpython/ideas`; issue bodies come back in the search result.
- Licence: no LICENSE, LICENSE.md, LICENSE.txt or COPYING at the repo root (404) and none named in the README. Public data, terms unstated; cite as "published by the Faster CPython team in a public repository" and do not copy the JSON into our repo.

## Layout
- `RESULTS.md` indexes 265 result directories from 2021-10-05 to 2025-11-01 (latest entry; I could not see whether newer results exist). One table per machine: linux x86_64 (`linux`, `pythonperf2`), linux aarch64 (`arminc`), windows amd64 and x86 (`pythonperf1`), darwin arm64, each also with clang variants. Row: date, fork/ref, hash plus flags (JIT, NOGIL, TAILCALL, PYTHON_UOPS), ratio vs 3.10.4 / 3.12.0 / 3.13.0 / base.
- Directory `results/bm-<date>-<version>-<hash>[-FLAG]/` holds per machine `<name>.json` (raw pyperformance, about 1.3-1.5 MB), `...-vs-<ref>.md` tables and `.svg` plots (about 5,500 md and 6,200 svg files are linked from the index).
- Cadence on the main linux x86_64 machine: a run of upstream main about every 7 days (plus JIT and NOGIL variants of the same commit) and many branch runs (about 150 rows from January to March 2025).

## What one result file holds
pyperformance JSON with 96-103 benchmarks. Per benchmark: 21 runs (one calibration run plus 20 worker processes), each with 10 timed values (about 200 values), unit seconds. Metadata: commit id, fork, branch, merge base, commit date, hostname, CPU config, ASLR. So process-to-process noise is available per benchmark per commit.

## (a) Same-code repeated measurements
- Within one file: for `python_startup_no_site` the SD of the 200 values is 0.006-0.008 ms on a 7.1 ms mean (0.1 %). That is far below the commit-to-commit scatter below, so it understates the noise a rollout monitor would face.
- Across commits on the same machine: for 10 main runs (2025-01-18 to 2025-03-03) the between-run SD of `python_startup_no_site` is 0.79 % of the mean. Over 92 benchmarks the median between-run CV is 1.15 %, p90 2.3 %, max 3.6 %. This includes real small code changes, so it is an upper bound on pure noise.
- True same-code pairs (A/A): two branches of a team member named `aa-test-2025` (4844db8, run 2025-01-21) and `aa-test-2025-2` (8ffb2c1, run 2025-01-23) share merge base f18b226, which main also has a result for (2025-01-21). The branch names say A/A; I did not diff the code. Same host (`pyperf`) and CPU config. Per-benchmark change vs f18b226 over 96 benchmarks: first pair geo-mean -0.18 %, SD of per-benchmark change 1.03 %, 22 benchmarks beyond 1 %, 7 beyond 2 %, none beyond 5 %. Second pair geo-mean +0.27 %, SD 1.62 %, 16 beyond 2 %, 2 beyond 5 % (max +6.7 %). So single-benchmark moves of 5-7 % occur from noise alone.
- `faster-cpython/ideas` issue 551 ("Benchmark noise", 2023-02-08, open): two runs of identical code on consecutive days disagree. Issue 688 (2024-06, open) questions the summary statistics. These are the team's own statements that noise limits detection.

## (b) Documented regressions
`repo:python/cpython is:issue label:performance regression in:title` returns 76 issues (2021-11 to 2026-11). Most are library or free-threading regressions found with users' own timings, not with this dataset. Candidates tied to this repo's results:
- cpython #132952 (2025-04-25, closed): the team's weekly plot showed a step in `python_startup_no_site` between main runs b3c18bf (2025-03-03) and a3990df (2025-03-08); bisected to commit c6dd2348ca (introduced by #127648). Both runs are in the repo. Used below.
- cpython #121263 (2024-07-02, closed): the stackrefs change (#118450) gave a 7-11 % overall slowdown on Windows only, up to 25 % on some benchmarks, linking `results/bm-20240627-3.14.0a0-22b0de2`; Linux and macOS changed "beneath the noise threshold". Not fetched; a good second example (visible on one platform, absent on others).
- Others mention pyperformance but have no dated result link: #142267 (argparse, 3.14 vs 3.13, about 4x on bm_subparsers; compares releases), #144650, #161125, #123540.

## Worked example: cpython #132952
Machine `pyperf`, linux x86_64, non-JIT main builds, benchmark `python_startup_no_site`, mean of all 200 values per run. 12 files, 17 MB downloaded.

| run | commit | mean (ms) |
|---|---|---|
| 2025-01-18 | 61b35f7 | 7.019 |
| 2025-01-25 | 3f2cfd0 | 7.052 |
| 2025-02-01 | cf4c4ec | 7.094 |
| 2025-02-08 | 29f8a67 | 7.020 |
| 2025-02-14 | 1775091 | 7.030 |
| 2025-02-16 | 359c7dd | 7.020 |
| 2025-02-22 | 5ec4bf8 | 7.041 |
| 2025-02-26 | 9e474a9 | 7.163 |
| 2025-03-01 | c9932a9 | 7.144 |
| 2025-03-03 | b3c18bf | 7.124 |
| 2025-03-08 | a3990df | 8.199 |
| 2025-03-15 | e82c2ca | 8.181 |

- Before period (10 runs, 2025-01-18 to 2025-03-03): mean 7.071 ms, run-to-run SD 0.056 ms (0.79 %).
- After (2 runs): mean 8.190 ms. Shift +1.12 ms = +15.8 %, which is 20 SD of the before-period run-to-run SD. Against the within-run SD (0.007 ms) it would be about 160 SD, so the between-run SD is the honest yardstick.
- The issue quotes 0.98 to 0.85 for the same step (a ratio plot); the raw times show the step as slower, matching the title. The direction mismatch is probably the plot's axis; not checked.
- Contrast: over the 92 benchmarks with complete data, the same before/after comparison puts only 2 beyond 3 SD (this one, and `dulwich_log` at -10.0 %, z -6.9), so most benchmarks show nothing. The 02-22 to 02-26 step in this benchmark (+1.7 %, about 2 SD) is a smaller shift of the same kind and is not documented as a regression; real small change or noise, unknown.
- 13.7 % of 864 consecutive-run steps (all benchmarks, before period) exceeded 2 SD of their own series, which shows how often a 2-SD alarm would fire on ordinary variation.

## (c) Flagged slowdown that was noise
No labelled set. Evidence found: the A/A pairs above and issue 551. `failures.md` lists failing benchmarks, not false alarms. A false-alarm label would have to be built by us; not attempted.

## Suitability for the project
- Fits kind 2: a real 15.8 % step, large against measured noise. It is an easy case (20 SD), so it mainly calibrates noise and detection delay, not the hard near-threshold case.
- Limits: a tiny startup benchmark (7 ms) on one dedicated machine at weekly cadence; this is benchmark-machine noise, not production-traffic noise. Few before-points; the before SD mixes noise with small real changes. Licence unstated. The index stops at 2025-11-01.
- Possible next step: fetch the 2024-06-27 Windows run (#121263) against the previous Windows main run, for a regression visible on one platform only.

Scratch data (not committed): `/tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/cpython/` (wk/, aa/, RESULTS.md, reg.json).

## Coordinator check (24 Nov)

The means of `python_startup_no_site` were recomputed from the 12 weekly
result files (200 values each): 7.02 to 7.16 ms from 18 Jan to 3 Mar 2025,
then 8.20 and 8.18 ms on 8 and 15 Mar 2025. The step matches this report.
The repository has no licence file. Citing and summarising the numbers is
fine; the raw files must not be redistributed in this repo (data/ stays
gitignored).
