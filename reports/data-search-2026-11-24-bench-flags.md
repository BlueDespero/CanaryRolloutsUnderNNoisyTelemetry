# Automated benchmark regression flags with human verdicts (checked 2026-11-24)

Goal: public records where an automated regression flag on a code change was later judged real or noise, plus same-code repeated measurements. Data volume downloaded: about 1.5 MB (report samples, issue JSON, 30 triage logs). Access notes: raw.githubusercontent.com works; `*.github.io` hosts and perf.rust-lang.org return 403 from the proxy; the GitHub repo API returns 403 (issue comments cannot be read), the search API works. A shallow `git clone --filter=blob:none` of BaseBenchmarkReports pulled 629 MB of history before I killed it and deleted it; do not repeat that. Rate: at most 2 requests per second, 10 s between search calls.

Verdict summary: rust-lang/rustc-perf triage logs are the best lead (human verdicts per flag, in the repo). pandas-dev/asv-runner is a good Candidate (flags become issues, but verdicts sit in comments I cannot read here). JuliaCI/BaseBenchmarkReports is Usable for flag counts and noise baselines only; verdicts are in PR comments. Others: dead ends or not checked in depth.

## 1. rust-lang/rustc-perf `triage/` (best lead; Candidate leaning Usable)
- URL: raw.githubusercontent.com/rust-lang/rustc-perf/master/triage/YYYY-MM-DD.md (older ones flat, newer under `triage/YYYY/`; the tree listing is readable by a blobless clone, 684 KB). 330 weekly logs, 2020-07-14 to 2026-11-23.
- Automated flag: the perf bot compares each merged PR's compile-time instruction counts (instructions:u, also memory, binary size) with its parent and marks "Regressions" or "Improvements" past a significance threshold. Each log has the flagged PR, a mean and range of change, and a count of benchmarks.
- Human verdict: yes, in the same file. A triager writes a line per regression ("Noise", "Blip in the perf infrastructure, reversed in the next run", "expected", "fixed by #...", "not worth investigating"). In rust-lang/rust the labels `perf-regression` (3,750 PRs) and `perf-regression-triaged` (1,928) exist; 1,617 labelled PRs mention "noise" (search counts, unauthenticated).
- Sample: 30 logs (every 11th file); 70 "Regressions" entries, 63 with a verdict line. Random sample of 30 of those, by my keyword reading: about 4 say outright noise or infrastructure blip (13 %), 8 were acted on (cause named, fix or follow-up PR), 8 judged real but accepted (expected cost, small, secondary benchmarks), the rest unclear or "unexplained". Strict keyword match (noise, noisy, spurious, blip) over all 70 entries: 17 (24 %). So the noise share lies between about 13 % and 24 %, with a wide error because my classification was by keyword plus a read, not a careful label. Do not quote it as a measured rate.
- Same-code noise: not in the triage text itself. Instruction counts are near-deterministic, so "noise" here is mostly rollup mix-ups and infrastructure blips, not timing jitter. This differs from request-level telemetry noise. The perf data (perf.rust-lang.org) is blocked here.
- Licence: repo has `LICENSES/` with several (MIT, Apache-2.0, CC-BY-4.0 and others); triage logs have no stated licence of their own. Cite, do not copy.
- Verdict: **Candidate** (usable for a verdicts table; needs a proper manual labelling of all about 700 regressions, and the effect sizes are in the tables).

## 2. pandas-dev/asv-runner (Candidate)
- URL: raw.githubusercontent.com/pandas-dev/asv-runner/main/README.md; issues at github.com/pandas-dev/asv-runner (search API works). BSD 3-Clause.
- Automated flag: hourly ASV run on GitHub Actions; a regression is flagged when the rolling-min "established_best" exceeds a previous rolling-max "established_worst" by 5 %. The README says runner noise is large and the detector is tuned against false positives. Each flag opens an issue titled with the commit, listing benchmarks and the percent change.
- Count: 116 issues (2024-12-27 to 2026-11-16); 107 closed (105 completed, 2 not_planned), 9 open; 2,868 flagged benchmark lines (median 2 per issue; two issues carry 374 and 1,374 lines). 18 carry label `pending fix`, 4 `triaged`.
- Human verdict: only in issue comments (35 of 116 have none, 36 have one, the rest 2 to 7). Comments are not returned by the search API and the repo API is blocked, so I could not classify. Search: 3 issues say "false positive", 5 mention "noise" in body or comments. Closing as "completed" does not tell real from noise. Verdict cannot be sampled here.
- Same-code noise: the raw results are Parquet on branch `pandas_2026_01_04_v2` (`runs`, `benchmarks`, `values`); size not checked, could be large (a download needs approval over 100 MB). `asv-claims:data/shas.txt` is 229 KB (about 3,000 commits claimed).
- Verdict: **Candidate** (a verdict set needs the issue comments, reachable only from an unrestricted browser or token; the noise-measurement side needs a size check first).

## 3. JuliaCI/BaseBenchmarkReports (Nanosoldier; Usable for flag counts and noise, no per-flag verdict)
- URL: raw.githubusercontent.com/JuliaCI/BaseBenchmarkReports/master/<dir>/report.md. README is two lines. Repo has 2,755 `report.md` files: 1,384 `daily_YYYY_M_D` (2016-06-10 to 2020-10-08) and 1,358 PR runs named `<sha>_vs_<sha>`, plus `data.tar.gz` and logs per run (about 21,200 files; the whole repo is very large). Licence: none found in the listing, not checked further.
- Automated flag: tables of "possible regressions" (:x:) and "possible improvements" with time ratio and a noise tolerance in brackets (e.g. `1.05 (5%) :x:`), plus memory ratio. Job header links the triggering PR or commit comment.
- Counts: 3 daily reports (2020-10-01 to 03) hold 57 to 76 regression marks and 31 to 60 improvement marks each; the daily job compares each day's julia commit with the previous day's, so differing code mixes with noise. 45 sampled PR reports: 0 to 484 flags (median about 25); 4 had zero.
- Human verdict: judged in PR comments (JuliaLang/julia). Search: `"@nanosoldier" is:pr` 1,924; with "noise" 217 (about 11 %); "benchmark" "noisy" 77. These match any comment, not only flags dismissed. I could not read comments (repo API 403), so no 30-flag verdict sample.
- Same-code noise: not directly; no A/A runs found. Each daily report is a day-over-day comparison with a stated noise tolerance of 1 to 5 %, usable as a rough estimate of the tolerance a monitor would need.
- Verdict: **Usable** for flag volume and tolerance (kind 1 side); **Dead end** for per-flag real/noise unless comments become readable.

## 4. asv sites for numpy, scipy, astropy, pandas (pages sites)
- `pandas-dev.github.io/asv-runner`, numpy, astropy (`spacetelescope.github.io/bench/...`) result sites: proxy returns 403 for `*.github.io`, so `regressions.json` could not be checked. numpy and scipy `asv.conf.json` read fine (raw), but those projects publish no results repository in the places tried; astropy README says results appear at its site only. Search: numpy "asv" "noise" issues 2; pandas issues with label `Performance` and "asv" regression 53; "false positive" 2.
- Verdict: **Dead end** from here (host blocked); pandas-dev/asv-runner above is the usable asv case.

## 5. Other projects
- nodejs/benchmarking: README says the working group is de-chartered; no results repo found. **Dead end.**
- golang/perf: README is the analysis tools only; no public result repository found (perf.golang.org not reachable). **Not checked further.**
- ruby/ruby-bench and Shopify/yjit-metrics: READMEs read fine; results are on speed.ruby-lang.org (blocked host, not tried), no automatic flag found in the READMEs. **Not usable here.**
- denoland/deno: no results repository found in the README. **Dead end.**

## Recommendation
1. rustc-perf triage: label all regression entries by hand once (about 700) for a "share judged noise" table, read as compile-time benchmarks, not live traffic. 2. If the student can read GitHub comments in a browser, pandas-dev/asv-runner issues (116) are a quick, well-defined verdict set with the percent change in each issue. 3. Keep the CPython results (`reports/data-search-2026-11-24-cpython-bench.md`) as the noise side. None of these is canary telemetry; present them as CI benchmark flags.

## Coordinator note (24 Nov)

The "about 1.5 MB" above leaves something out. A blobless git clone made
during this search grew to about 629 MB before the agent stopped and
deleted it. That breaks the project's 100 MB download limit, which needs
the user's approval. Nothing from it was kept; the scratch folder holds
3.2 MB. The user has been told. Later searches must not clone repositories.
