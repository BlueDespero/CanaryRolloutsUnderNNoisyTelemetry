# Second brief for Gemini: what we need, what failed, where to look (26 Nov 2026)

Feedback on the 22 sources you suggested, and a sharper request for a second search.

## What we need, exactly

A data set qualifies only if it has **all four** of these:

1. **A known change point.** A deploy, commit, build or release, with its time or its
   position in the series.
2. **A noisy measured series around it.** Values per window, commit or build: an error
   count with its total (requests, reports), or a latency or benchmark time. It needs at
   least about 15 points before the change and 10 after.
3. **A label per change saying real regression or not.** A human triage verdict (fixed,
   backed out, accepted, "invalid", "ignored", "false alarm"), or an outcome such as a
   rollback. The "not real" class matters as much as the "real" one: we need cases where
   an alarm or a change turned out to be noise.
4. **Public access without a login.** It is downloadable or available through an API.
   A single download must be under 100 MB, unless an API serves it in parts.

Scale: ideally **at least 30 cases per class** (real and not real).

Best of all would be a **canary against baseline** comparison: the new version and the
old one running side by side, with the decision that was taken.

## What worked (find more like these)

- **Mozilla Perfherder:** public API, per-push performance series, and alerts triaged as
  backed out or fixed (real) against invalid (noise). Hundreds of cases.
- **Rust compiler perf (perf.rust-lang.org):** public series per commit, with weekly
  triage reports saying whether each flagged regression was real, fixed or noise.
- **MongoDB change-point data:** published series with triaged change points.

## What failed, and why (avoid these patterns)

| Your lead | Why it failed |
|---|---|
| Skia Perf (AndroidX, ANGLE, WebRTC, Emscripten) | The triage labels need a Google login. Every public regression reads "untriaged". ANGLE needs a login for everything. |
| Bencher | Only one public project. Its alert statuses (active, dismissed, silenced) are not real-vs-noise labels. |
| Chromium chromeperf | Labels exist (bug filed vs ignored), but only 8 "ignored" alerts had a usable series. |
| ChronoGraph, AIClusterKPI, DejaVu | Infrastructure faults or incidents, not changes or releases. ChronoGraph is also 1.79 GB. |
| openQA, Hydra, LKFT, KernelCI, FreeBSD CI, autopkgtest, syzbot | Pass/fail outcomes, not a noisy measured series. |
| Thunderbird crash-stats | Keeps only about 6 months of reports, which leaves too few cases. |
| Nanosoldier, LKP, GHC | Labels exist only in prose, or need a clone of a large repository. |
| OpenBenchmarking, PerformanceEvolution | No labels, or one data point per release. |

General lessons:
- A dashboard being public does not mean its triage is public. Please check that the
  labels themselves can be read without logging in.
- Incident and fault data sets lack the "change that turned out fine" class, so they
  can't test false alarms.

## Where to look next (please verify each before suggesting it)

1. **Performance dashboards with public, structured triage states**, like Perfherder.
   Check whether these expose per-regression states (for example fixed, ignored, not to
   be fixed, false positive) through an unauthenticated API:
   - LLVM LNT (lnt.llvm.org);
   - Apache Arrow Conbench;
   - CodSpeed public projects;
   - PyPy or CPython speed centres (speed.pypy.org, speed.python.org);
   - Go perf (perf.golang.org);
   - the WebKit and V8 perf bots;
   - Dart, Flutter or JetBrains public benchmarks.
2. **Benchmark-regression data sets from research papers**, such as change-point or
   performance-regression studies at ICPE, MSR, ICSE or FSE. The replication package
   must include per-commit series and a ground-truth label of real vs not real.
3. **Release-health data with rollbacks:** any public record of mobile or web releases
   that were halted or rolled back, alongside crash-free or error rates per release
   version over time. Examples include open-source apps with public Sentry or Play
   Console statistics, and Wikimedia deployment metrics around train rollbacks.
4. **Progressive-delivery runs from open-source operators:** public Prometheus or Grafana
   snapshots from Flagger or Argo Rollouts canaries, together with their promote or abort
   outcome.

## What to report for each lead

- the URL of the **labels** and the URL of the **series**, each confirmed to work without
  a login;
- the label names and roughly how many cases each class has;
- the licence and the download size;
- one example case: the change id, its label, and the number of points before and after
  the change.

Please skip anything already in the "What failed" table or in our earlier list
(`datasets-checked.md`).
