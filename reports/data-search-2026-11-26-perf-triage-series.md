# Data search: public performance series with triage labels (2026-11-26)

Result: this session could not reach any performance dashboard. The session's egress proxy allows only raw.githubusercontent.com, treeherder.mozilla.org and a few package hosts. Everything below marked "blocked" was tested and returned HTTP 403 or a failed DNS lookup. For these hosts the session network settings must allow them before a retry (perf.rust-lang.org first). No series, noise levels or shift sizes could be measured. Only the Rust triage text files were obtained.

## Ranked table

| Rank | Source | Series API? | Labels? | Labelled real / noise | Reachable here? |
|---|---|---|---|---|---|
| 1 | Rust perf.rust-lang.org + rustc-perf triage/*.md | Yes per search results and the triage README (`/perf/triage?start=`; `/perf/get`, `/perf/graphs` not verified) | Yes, free text in weekly logs | 2025: 128 flagged, 36 noise (already counted); the 22 files fetched are a partial sample | Triage text: yes. API: BLOCKED |
| 2 | .NET dotnet/perf-autofiling-issues | Unknown (README only points to dotnet/performance) | Yes (labels Noise, Look Again, per the brief; not verified) | not counted | raw.githubusercontent yes; github.com and api.github.com BLOCKED (403, "repository not enabled for this session") |
| 3 | Chromium chromeperf (chromeperf.appspot.com) | Expected yes, not verified | Expected (bug links) | not counted | BLOCKED |
| 4 | Skia Perf (perf.skia.org) | Expected yes (open source in skia buildbot) | Expected (triage in UI) | not counted | BLOCKED |
| 5 | LLVM LNT (lnt.llvm.org) | Expected yes (`/api/db_default/v4/nts/...`) | Probably none public | not counted | BLOCKED |
| 6 | Go perf (perf.golang.org), CPython speed.python.org, PyPy speed.pypy.org, WebKit perf.webkit.org, arewefastyet.com | Not verified | Not verified | not counted | all BLOCKED |
| 7 | Dart/Flutter, JetBrains, GraalVM | Not tested | Not tested | not counted | not tested (no search time left after the blocking) |

Mozilla Perfherder (treeherder.mozilla.org) is reachable (HTTP 200) but is the source you already used.

## Rust

- Triage logs live at `https://raw.githubusercontent.com/rust-lang/rustc-perf/master/triage/YYYY-MM-DD.md` (flat directory, not per-year; `triage/2025/...` gives 404). `triage/README.md` documents the workflow.
- Fetched 22 of the 2025 weekly files, about 270 KB, into `data/perfsearch/rust/` (names of triagers replaced by `@x`). Many other dates were missed because the weekly file is not always on the Tuesday I guessed; the directory listing was not reachable (api.github.com blocked), so a full set needs the listing.
- Content per file: summary table of mean and range of the percent change and a count of affected benchmarks, per PR a comparison link with start and end commits, and a free-text verdict, e.g. "looks like noise", "marked as triaged", "likely to be fixed or reverted". So each file gives the label and the size of the shift as a percent (mean and range), but NOT the per-commit series.
- Rough keyword count in the 22 files (list items only): noise 12, fix 8, revert 3, real 3, marked as triaged 39. This is a crude text count, not a verified label table.
- Series: the comparison links point to perf.rust-lang.org, which is blocked. Without it, no coefficient of variation or points per day can be computed. Rust's collector runs per merged PR (bors), on the order of dozens of commits per day.
- Labels are per PR and per benchmark in prose, so a parser must be written and checked by hand.

## .NET

- Only `https://raw.githubusercontent.com/dotnet/perf-autofiling-issues/main/README.md` was fetched (472 bytes): "a landing spot for issues automatically filed by the performance infrastructure team", pointing to github.com/dotnet/performance. Issue bodies and labels need github.com or the API, both blocked, so whether the issues contain series values or links is unanswered.

## Other hosts

All of lnt.llvm.org, perf.golang.org, speed.python.org, speed.pypy.org, chromeperf.appspot.com, perf.skia.org, perf.webkit.org, arewefastyet.com, perf.rust-lang.org, data.perf.rust-lang.org, web.archive.org and benchmarks.python.org failed the connection through the proxy (HTTP 403 on CONNECT, or no DNS). Nothing is known about them from this session beyond the names; public-API claims above are expectations from general knowledge, not checks.

## What to do next

1. Allow perf.rust-lang.org (and ideally api.github.com for rust-lang/rustc-perf and dotnet/perf-autofiling-issues) in the session network settings and rerun.
2. With the Rust API open: for each triaged PR take the benchmark series around the commit from `/perf/graphs`, compute the pre-change CV and the shift, split by label.
3. Alternatively, run the same fetches from the student's own machine, which has normal internet.
