# Data search, round 2: Rust and Chromium series with labels (2026-11-26)

Result in one line: Rust gives a working per-commit series API plus a free-text label for about 100 triaged PRs in 2025, so a labelled before/after test is possible but small and its "noise" is mostly a different kind of noise than telemetry noise. Chromium gives a public alerts API with a bug status and a timeseries API, which is a much larger labelled set, but "real" there only means "a bug was filed", and the invalid/ignored class is thin for 2025. LLVM LNT has no regressions stored. Go perf and Skia perf could not be reached.

Saved data (gitignored, about 6 MB): `data/perfsearch/rust_all/` (52 triage files with `@mentions` replaced by `@x`, plus `labels.csv`), `data/perfsearch/rust/cases/` (10 case series + `summary.json`), `data/perfsearch/chromium/` (alert CSVs without owner fields, 3 series). Scripts live in the session scratchpad, not in the repo.

## 1. Rust (perf.rust-lang.org)

### Working API calls (no login, JSON or MessagePack)

Source for the endpoint list: `site/src/server.rs` and `site/src/api.rs` in rustc-perf (read as text).

- Series for all benchmarks over a date range, JSON, about 300 KB per 6 days:
  `GET https://perf.rust-lang.org/perf/graphs?start=2025-08-08&end=2025-08-14&stat=instructions:u&kind=raw`
  Optional filters `benchmark=`, `profile=` (capitalised: Check, Debug, Opt, Doc), `scenario=` (URL-encode, e.g. `incr-patched%3A%20println`). Response: `commits` = list of (unix time, sha), `benchmarks[name][Profile][scenario].points` = one value per commit. `start`/`end` also accept commit shas. Other stats: `wall-time`, `cycles:u`, `max-rss`, and so on (`GET /perf/info` lists them). `kind=raw|percentfromfirst|percentrelative`.
- Per-PR comparison (which benchmarks moved, before and after value), body is MessagePack, not JSON (I wrote a 30-line decoder; `Accept: application/json` is ignored):
  `POST https://perf.rust-lang.org/perf/get` with JSON body `{"start":"<sha>","end":"<sha>","stat":"instructions:u"}`. `compile_comparisons[]` has benchmark, profile, scenario, `comparison.statistics=[before,after]`, `is_relevant`, `significance_threshold`.
- Triage text generator: `GET /perf/triage?start=<sha>` (only works while a later commit exists; the committed files are enough).

### Triage files

- The 2025 files are in two places: `triage/YYYY-MM-DD.md` up to 2025-06-09, then `triage/2025/YYYY-MM-DD.md` from 2025-06-17 (this is why the first search found only 22). Total 52 weekly files for 2025 (2025-01-07 to 2025-12-29), all fetched.
- Parsed 593 entries (587 distinct PRs), each with PR number, comparison start/end shas, primary-benchmark mean change and range, count, section (Regressions, Improvements, Mixed) and the verdict bullets. `labels.csv` holds this with a keyword label and the verbatim matching phrase. 206 entries are rollups.

### Label counts, 2025 (keyword classifier, not hand-checked)

| Class | Count | Verbatim examples |
|---|---|---|
| Improvements (not used) | 187 | |
| Regressions and Mixed in total | 406 | |
| noise | 33 (+2 "partly noise") | "Looks like noise.", "Noise produced by newly added benchmarks.", "The `syn` regression is noise. Already marked as triaged." |
| real, fixed or reverted or follow-up | 25 | "It was reverted in #145014", "Fixed by #136413", "A fix is in progress in #138292" |
| real, accepted | 56 | "The regressions on the check builds are real", "Small expected regression in libc", "deemed acceptable, as this fixes miscompilations" |
| no verdict text (only "Marked as triaged") | 290 | no information |
| flagged "Not marking as triaged yet" | 6 | still open |

Estimate: about 33 to 35 noise and about 80 real (25 fixed or reverted, 56 accepted-as-real) labelled cases for 2025, about 115 in total, or 28% of the 406 non-improvement entries. A better reading of the 290 unlabelled entries (many say "small, not worth investigating") would not add reliable labels. Caveats: the classifier also tags the reverting PR itself as "fixed" (a revert entry is not an independent case); 206 of 593 entries are rollups, so the noise label is attached to a bundle of PRs; "real" includes "expected, accepted", which is a real shift but not a rollback candidate. Strong labels (revert or fix by a named PR) are about 15 to 20. Hand review of the 115 is about 1 to 2 hours.

### Series check, 5 real and 5 noise

Top benchmark = the relevant benchmark with the largest comparison change. CV (pop. std / mean) over the 30 commits before the change; "step" = relative change at the changed commit; "after 5" = change 5 commits later relative to before (does it persist). Full numbers in `data/perfsearch/rust/cases/summary.json`.

| Label | PR | Benchmark (profile, scenario) | Metric | CV before | Step | After 5 commits | Reading |
|---|---|---|---|---|---|---|---|
| real | 136332 (fixed by 136413) | helloworld-tiny (opt, full) | instr | 0.11% | +46.6% | +46.6% | persists in this window; fix lands later |
| real | 143679 (reverted 145014) | ripgrep-14.1.1 (opt, incr-unchanged) | instr | 0.09% | +152% | 0.0% | reverted within 5 commits |
| real | 133858 | serde_derive (check, incr-patched) | instr | 0.04% | +21.0% | +21.1% | persists |
| real | 138267 (fix in progress) | deep-vector (check, full) | instr | 0.10% | +12.6% | +12.2% | persists |
| real | 146186 (reverted) | helloworld (check, full) | instr | 0.26% | +3.7% | +3.8% | persists |
| noise | 138023 | clap_derive-4.5.32 (opt, full) | instr | 0.87% | +3.0% | -0.1% | returns |
| noise | 140932 | clap_derive-4.5.32 (opt, full) | instr | 0.98% | +3.0% | +0.1% | returns |
| noise | 148305 | clap_derive-4.5.32 (opt, full) | instr | 0.96% | +3.1% | +0.1% | returns |
| noise | 143002 | clap_derive-4.5.32 (opt, full) | instr | 1.25% | +3.0% | +3.0% | did not return within 5 commits |
| noise | 141451 | nalgebra-new-solver (check, full) | instr | 17% | -56% | -56% | my top-benchmark pick was wrong (the flagged item was a +0.5% single benchmark); ignore |

The wall-time metric of the same benchmarks has CV 0.4% to 2.8% (instructions 0.04% to 0.3%): wall-time is the noisy telemetry, and a ripgrep case shows wall-time +93% step against +152% in instructions.

What this means for us: the Rust "noise" label is mostly a known bimodal benchmark (`clap_derive`, +3% jumps that flip back), not random scatter. Instruction counts are almost deterministic (CV of 0.1% before the change), so shifts of 12% to 150% are trivial to see; the hard cases are the 0.2% to 3% ones. Weakly matches a canary setting; the wall-time series is the closer analogue to noisy telemetry.

### Verdict and cost

A usable labelled before/after test, but small: about 15 to 20 strong real, about 33 noise (about 10 with a clean single-benchmark flag), 2025 only. Older triage files (2023 and 2024 are in the same directory layout) would roughly triple it; not tested here. Pull time: the 52 triage files took about 10 minutes at 1 request per second (most of it probing dates; the file list is now known). Per case: 1 `/get` plus 2 `/graphs` calls, about 5 seconds; for 120 cases about 10 to 15 minutes. A complete pull is under 1 hour plus hand review.

## 2. Chromium perf dashboard (chromeperf.appspot.com)

### What is public without login

- The website pages (`/alerts`, `/group_report`, `/`) redirect to a Google sign-in page. The JSON API does not:
- Alerts, with bug status: `POST https://chromeperf.appspot.com/api/alerts?<params>`. Parameters go in the query string; a JSON body is ignored. Works: `bug_id=-1`, `bug_id=-2`, `bug_id=<n>`, `min_timestamp=2025-01-01T00:00:00` and `max_timestamp=` (full ISO time only), `limit=1000` (max accepted seen; pages come back smaller), `cursor=<next_cursor>`, `is_improvement=false`. Response per alert: `bug_id`, `master`, `bot`, `testsuite`, `test`, `units`, `improvement`, `recovered`, `start_revision`, `end_revision`, `median_before_anomaly`, `median_after_anomaly`, `percent_changed`, `date`, `bisect_status`. No person fields in the fields I kept (I dropped everything else).
- Label meaning (chromeperf convention, confirmed by the query results): `bug_id` null = untriaged; `-1` = marked invalid; `-2` = marked ignore; positive = a bug was filed or associated.
- Series: `POST https://chromeperf.appspot.com/api/timeseries2?test_suite=media.desktop&measurement=<m>&bot=ChromiumPerf:<bot>&case=<case>&columns=revision,avg&min_revision=..&max_revision=..` returns `{"data":[[revision,avg],...]}`, about 250 points in a 6000-revision window. It returned 200 for 1 of 3 tried cases and 500 for the other 2 (probably wrong case/measurement spelling; not resolved). `/api/describe` returned empty lists for the bots I tried.
- `perf.skia.org` redirects to `skia-perf.luci.app`, and `perf.luci.app` (Chromium's new dashboard, which the alert links point to) both fail through the proxy (timeout or 000). They would need allowing to read Skia Perf's triage statuses.

### Label counts

- `bug_id=-1` (invalid): 22,435 alerts in total, all dated 2014 to 2020 (6,242 in 2014, 11,988 in 2015, then 300 to 1,100 per year, 319 in 2020). Nothing after 2020.
- `bug_id=-2` (ignored): more than 60,000 (the pull stopped at 60 pages); 2017 to 2019: 49,000; 2021: 616; 2022: 228; 2023: 895; 2024: 4,595; 2025: 33 in the pulled part; 2026: 131. Not all are in the pulled part (sorted order is not by date), so 2025 is a lower bound.
- 2025, month by month (each month cut off at 6 pages of 1,000, so lower bounds): Jan 681 (bug 390, ignored 14, untriaged 277), Feb 985 (bug 614, ignored 15, untriaged 356), Mar 1,086 (bug 644, ignored 1, untriaged 441), Apr 324 (bug 190, ignored 0, untriaged 134). About 70% of the untriaged alerts are improvements. Roughly 400 to 600 regression alerts per month are bound to a bug; only about 0 to 15 per month are ignored; invalid is zero.
- Estimated labelled count for 2025: about 5,000 to 7,000 bug-linked regressions (real) against only about 50 to 150 ignored (noise), plus a few thousand improvements and untriaged alerts. Years 2014 to 2020 have a large invalid class (22k), but its series likely no longer exist or are old; not tested.
- "Real" caveat: a positive `bug_id` only means a sheriff filed a bug; it does not say the regression was real or fixed. Bug status itself (WontFix, Fixed) is in the issue tracker, not reachable here.

### Sample (1 ignored alert)

Ignored alert from January 2025 (`time_to_audio_play_avg`, linux-perf): alert says +1,160%; the fetched series shows CV before 18%, and the median of the 30 points after the change is only +2.2% above the median before: a spike, not a shift. That is the pattern a noise label should have. The two bug-linked series calls failed with 500, so no real-vs-noise pair statistics exist for Chromium yet.

### Verdict and cost

Best data volume of everything found: thousands of labelled alerts and a series API, and the "ignored" class is genuine noise by sheriffs, but it is small for 2025 and the "real" class is "bug filed". A usable test would use 2024 (ignored 4,595) to 2026 for the noise class, which needs a fresh sampling (not sorted by date) with the month windows. Pull time: alert pages take 5 to 25 seconds each with date filters (about 40 seconds per 1,000 alerts); a full year of about 10,000 alerts is about 10 to 20 minutes of paging; 1,000 series calls (spelling fixed first) about 20 minutes. Total about 1 hour, plus about 1 to 2 hours to debug the timeseries parameters.

## 3. Others

- LLVM LNT (lnt.llvm.org): API is now v5 with an OpenAPI spec at `/api/openapi.json` and projects `llvm/test_suite`, `libcxx/microbenchmarks`. `GET /api/projects/llvm/suites/test_suite/regressions?state=...` returns an empty list for all five states (detected, confirmed, fixed, false_positive, not_to_be_fixed). Only two machines, registered 2026-11-03. No labels, series are young. Not usable.
- Go perf (perf.golang.org): home page 200, but `/search?...` timed out through the proxy. No public regression labels known; not pursued.
- speed.python.org: page loads, `/api/v1/benchmark/` is 404; no labels. Not pursued.
- Skia Perf: see above, blocked.

## Recommendation

1. Use Rust as the second test if a small, hand-reviewed set (about 15 strong real, about 30 noise) is enough; state the bimodal-benchmark nature of its noise, and use wall-time series as the telemetry (instruction counts are too clean).
2. Use Chromium if the test needs scale: pull ignored (`bug_id=-2`) and bug-linked alerts in date windows for 2024 to 2025, fix the timeseries parameters, and treat positive `bug_id` as "alert triaged to a bug", not as ground truth. Ask for `skia-perf.luci.app`/`perf.luci.app` to be allowed only if the invalid/ignored class turns out too thin.
3. Do not spend more time on LNT.
