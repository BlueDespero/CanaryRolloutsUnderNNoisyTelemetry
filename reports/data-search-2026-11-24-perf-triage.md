# Data search 2026-11-24: public perf-alert triage outcomes

Goal: find public sources where automated performance or regression alerts are triaged by humans or a bot as real or noise, beyond Mozilla (Zenodo 15465568) and MongoDB (Zenodo 5138516).

Method: GitHub search API counts via `gh api search/issues` (counts only, no bulk download), run 2026-11-24. Counts are totals at that moment and will drift. Web pages were probed with `curl`; the proxy refused some hosts (see dead ends). Nothing was opened, contacted or committed.

## Leads, best first

### 1. dotnet/perf-autofiling-issues (Usable, with caveats)
- Link: github.com/dotnet/perf-autofiling-issues
- What is labelled: a bot files one issue per detected regression in the .NET benchmark runs (title "[Perf] Linux/x64: N Regression(s) on <date>"; body holds run metadata as JSON in an HTML comment: RunType, RegressionDate, IsRegression). Triage state is carried by labels:
  - `Noise`: the alert is judged noise. Unknown whether a bot or a triager applies it; the `bot-triaged` label appears on some issues, so at least part is automatic. Check before using as "human" truth.
  - `Look Again`: an unresolved state, not a verdict. Do not count it as real.
  - Closure: `not planned` vs `completed` (close reason). A `completed` close is not proof the regression was real.
- Counts (search API, 2026-11-24):
  - Regression issues (`label:perf-regression`): 28,786; of these 16,956 open, 11,830 closed.
  - Labelled `Noise`: 3,407 (11.8% of all regression issues). Among closed: 3,037 of 11,830 (25.7%).
  - Labelled `Look Again`: 2,129; overlap with `Noise` is 52.
  - Neither label: 23,302 (8,598 closed, 14,704 open).
  - Closed as `not planned`: 90 Noise, 99 non-Noise (so "not planned" is not the same as noise).
  - Earliest issue 2021-07-27; monthly creation runs weekly.
- Noise share as the measure: 11.8% of all alerts, or 25.7% of closed ones. Not an independent truth: the label is set by an unknown mix of bot and triagers, and most alerts are still open.
- Licence: not read (repo metadata returned 403 from this session). Public repo; the licence must be checked before reuse.
- Work for a full extraction: low. Paginate the search API (1,000-result cap per query, so split by date range), take labels, state, close reason, created and closed dates, and the run JSON from each body. About 30,000 issues at 100 per page is about 300 requests plus rate limits: roughly 1 to 2 hours. Metadata only, no run data.
- Limits for the paper: this is weekly benchmark noise (micro-benchmarks on shared CI machines), not production canaries. It gives per-alert noise rates and the labelled alert timing, which is comparable to our "real vs noise" question.

### 2. rust-lang/rust perf-regression pull requests (Candidate)
- Link: github.com/rust-lang/rust, labels `perf-regression` and `perf-regression-triaged`
- What is labelled: a PR gets `perf-regression` when the rustc perf bot reports a regression in its benchmarks; `perf-regression-triaged` when a triager has written up the result in a comment. Real vs noise is in the triage comment text, not in a label.
- Counts (search API, 2026-11-24): PRs labelled `perf-regression`: 3,750 (2,540 merged); of these 1,927 labelled `perf-regression-triaged` (1,858 with both labels, the rest differences in timing).
- Noise share: not computable from labels alone. Needs reading triage comments (free text) for each PR, which is a manual or LLM-assisted pass over about 2,000 threads.
- Licence: rust-lang repos are MIT/Apache-2.0. Confirm before reuse.
- Work for a full extraction: medium to high. Metadata is easy (search API). Classifying the real vs noise verdict needs comment reading, and the verdict wording is informal.
- Verdict: Candidate. Only worth doing if the classification can be done reliably on a sample of about 100 PRs.

### 3. rust-lang/rustc-perf triage reports (Candidate, not reachable here)
- Link: github.com/rust-lang/rustc-perf/tree/master/triage
- The triage folder would give weekly reports with each regression marked real or noise, which is the cleanest possible source. The GitHub tree page returned HTTP 403 through the proxy and the repo contents API returned "access not enabled for this session" (search API still works). Not read.
- Verdict: Candidate, blocked here. Needs the repo attached (add_repo) to read the folder. Not requested this session.

### 4. speed.python.org, LLVM compile-time tracker (Dead end here)
- Both hosts failed the proxy CONNECT (HTTP 403), so nothing was read. Their triage state is not known to be public in a labelled form anyway, so this is not a verdict on the data itself.

## Not checked this session
- Go perf dashboard (already logged as dead end 2026-11-24), PyPy speed center, V8/WebKit perf bots, Julia Nanosoldier reports, Kubernetes perf-tests / SIG Scalability flakes, academic triage datasets beyond Mozilla and MongoDB. These were on the candidate list but not opened, for time. They need a separate pass.

## Summary of verdicts
| Source | Verdict |
|---|---|
| dotnet/perf-autofiling-issues | Usable (caveat: Noise label origin unknown; metadata only) |
| rust-lang/rust perf-regression PRs | Candidate (needs comment reading) |
| rust-lang/rustc-perf triage folder | Candidate (blocked here) |
| speed.python.org, LLVM tracker | Dead end here (proxy refused) |

## Coordinator check (24 Nov)

The four .NET counts were re-run with the same search queries and match:
28,786 `perf-regression` issues, 11,830 closed, 3,407 `Noise`, 3,037 closed and
`Noise`. Not yet used: whether it becomes a real-data test is the user's
decision. If it does, the definitions (which issues count, what counts as
noise, open issues excluded or not) must be written down before any
extraction, as for T5 (D60).
