# Gemini's second report: four candidates checked live (26 Nov 2026)

Input: Gemini's "Second Search Report", which answered `reports/gemini-search-brief-2.md`.
It found 4 candidates and listed 26 sources it rejected. I checked the 4 candidates
with real requests (curl, no login). **None is usable** as a labelled before/after test.

| Candidate | What the live check found | Verdict |
|---|---|---|
| C01 LLVM LNT (Gemini pointed at the Linaro instance on port 9094) | The proxy can reach only port 443, so `toolchain.linaro.org:9094` can't be reached at all, and no permission changes that. Instead I checked `lnt.llvm.org`, which runs the rebuilt LNT v5 with a public API (`/api/projects/{p}/suites/{s}/regressions`). The whole server has **28 regressions**, all in libc++ microbenchmarks: 23 `detected` (untriaged), 2 `confirmed`, 2 `fixed`, 1 `not_to_be_fixed`. The other suites have none. | Far too few triaged cases. |
| C02 WebKit perf (`perf.webkit.org`) | The host was allowed on 26 Nov with your approval. `/api/analysis-tasks` is public, but it holds only **2 tasks**, from 2018 (one labelled "regression", one unlabelled). | Dead. |
| C03 Grambow et al., benchmarkStrategy (IEEE TCC 2022) | The repository is real and MIT-licensed (README read). Its "truth" is whether an application benchmark detected a change, which is a second benchmark, not a human or outcome label. It covers 70 + 110 commits with about 5 real application regressions. The full package sits on depositonce.tu-berlin.de, which is not allowed. | Too few positives, and the labels come from another measurement. |
| C04 Mooselab, Java method-level performance evolution (arXiv 2508.07084) | The paper exists. The repository Gemini named did not resolve (404 on raw.githubusercontent for the `main` and `master` branches). As described, the labels come from a Mann-Whitney test with Cliff's delta on before/after pairs. That is the same kind of statistical test as the detectors, so using it as ground truth would be circular, and there is no series around each change. | Fails criteria 2 and 3. |

Gemini's own conclusion matches ours: no public source has all four properties
(a known change point, a noisy series, real-or-noise labels, and access without login)
at a scale of 30 or more cases per class. Its 26 rejected sources are recorded in its
report and need no recheck.

Its report has three small gaps:
- the table for research packages (its avenue 2) is missing;
- the LNT claim pointed at the wrong instance;
- the WebKit API is public but nearly empty.
