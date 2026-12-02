# Public Flagger and Argo Rollouts configurations, 2026-11-24

Question: what canary settings do practitioners actually write in public configuration files, and how do they compare with the tools' documented defaults and with the rules in `src/canary/static_policies.py`?

## Method

1. **Code search.** GitHub code search through `gh api search/code`, three pages of 100 each:
   - Flagger: `"kind: Canary" "flagger.app" thresholdRange language:YAML` (1,460 hits in total).
   - Argo Rollouts: `"kind: Rollout" setWeight pause language:YAML`, pages 1-3, and `"kind: AnalysisTemplate" successCondition failureLimit language:YAML` (pages 1-2).
   - Waited 10 seconds between search calls. Code search was allowed for these public repositories.
2. **Sample.** The first 40 distinct repositories in each result list, after excluding the tools' own repositories (`fluxcd/flagger`, `argoproj/*`). Flagger had 162 distinct repositories in the 300 hits and Argo 342 in the 500 hits, so the sample is the first 40 of each, not a random draw.
3. **Download.** The 80 matching files were read from `raw.githubusercontent.com` with curl (all HTTP 200). Only the file text was read; nothing was cloned, starred, forked or contacted.
4. **Parsing.** A YAML parser (PyYAML) read each file. Helm templates (`{{ ... }}`) were counted separately, because their values are placeholders. CRD schema files were excluded from the configuration counts.
5. **Documented defaults.** Read from the Flagger repository (`docs/gitbook/usage/how-it-works.md` and `artifacts/flagger/crd.yaml`) and the Argo Rollouts repository (`docs/getting-started.md` and `docs/features/analysis.md`), through raw GitHub. Two Argo paths returned 404 (`docs/features/canary.md`, the Flagger podinfo example), so those are not used. `gh api` access to `argoproj/argo-rollouts` returned 403 (repository not attached to the session), and raw curl was used instead.
6. **Copied-tutorial test (heuristic).** A Flagger file counts as a tutorial copy when its threshold, maxWeight and stepWeight are 5 / 50 / 10, which is the values in the widely copied podinfo tutorial (this is a proxy, because the podinfo file itself was not retrievable). An Argo file counts as a copy when its steps are exactly the Argo getting-started example (20, pause, 40, 10 s, 60, 10 s, 80, 10 s). Both tests are strict, so they undercount near-copies.

Units: Flagger intervals are converted to seconds. Argo pause durations are seconds when written as integers (Argo's convention), otherwise as Go durations.

## Sample

Config files in the sample: 23 literal Flagger Canary objects and 37 literal Argo Rollout objects, plus 6 AnalysisTemplate files (10 template objects). The rest are Helm templates (5 Flagger, 2 Argo), CRD schema files (5 Flagger), and files with no matching resource (7 Flagger, 1 Argo).

## Configurations

The per-file tables are at the end of this report (also in `reports/data-search-2026-11-24-canary-configs-tables.md`).


## Distribution summary

**Flagger (23 literal Canary objects)**

| Setting | Practitioner values |
|---|---|
| `analysis.interval` | 1m in 9 of 23 (39%); 10-30 s in 12 (52%); 45 s in 2 |
| `analysis.threshold` (failed checks before rollback) | median 5; 5 in 11 (48%), 10 in 7 (30%), 1-3 in 5 |
| `maxWeight` (where set, 19 files) | 50 in 17; 15, 80 once each |
| `stepWeight` (where set, 19 files) | 10 in 11; 5 in 7; 20 once |
| request-success-rate minimum | 99 in 17 of 19 success-rate metric entries (89%); 95 in 2 |
| latency or duration maximum | 500 in 14 of 18 latency or duration metric entries (78%); 0.5 (ratio) in 2; 0.01, 2000 once each |
| Metric window (`interval` on a metric) | 1m most common; 30 s, 10 s and 2 m in the rest |
| Webhooks (acceptance or load tests) | present in 15 of 23 |
| Copied-tutorial share (5 / 50 / 10) | 8 of 23 (35%); exact docs example (threshold 10, 50, 5, success 99 at 1m): 0 of 23 |

**Argo Rollouts (37 literal Rollouts)**

| Setting | Practitioner values |
|---|---|
| First `setWeight` | 20 in 21 (57%); 10 in 8 (22%); 30, 25, 5, 40 in the rest |
| Number of weight steps | 4 in 15 (41%); 3 in 11 (30%); 5 or more in 6; 1 or 2 in 5 |
| Pauses | median total timed pause 1.5 min; range 0 to 30 min; 14 of 37 (38%) have at least one indefinite pause (manual promotion) |
| Analysis step inside the rollout | 4 of 37 (11%) |
| Ends at 100% | 11 of 37 (30%) |
| AnalysisTemplate interval | 1m in 6 of 10 templates; 10 s, 30 s, 2 m in the rest |
| `failureLimit` | 3 in 7 of 10 templates; 2 and 1 in the rest |
| `successCondition` | 10 templates, 9 distinct conditions. Seven are upper caps on an error or latency value (e.g. `result < 0.05`, `result < 500`); three are success floors (`result >= 0.95` once, `result[0] >= 0.8` once, one templated) |
| Copied getting-started example | 1 of 37 (3%) by the strict test |

## Documented defaults and project defaults

| Setting | Documented (Flagger / Argo) | Practitioner median or mode | Project (`static_policies.py`) |
|---|---|---|---|
| Flagger interval | default 60 s (`how-it-works.md`) | 1 m (mode); 10-30 s in half | not modelled per check (one decision per window) |
| Flagger threshold | no default in the CRD or the page read; example 10 | 5 (median); 10 in 30% | `FlaggerStatic.threshold = 10` (matches the docs example) |
| Flagger maxWeight / stepWeight | no default stated; example 50 / 5 | 50 / 10 (mode) | not modelled (static gate does not use steps) |
| Flagger success minimum | example 99% at 1m | 99% in 74% of all literal configs | `min_success = 0.99` (matches the mode) |
| Flagger latency | example max 500 ms (absolute p99) | 500 ms in 61% | `max_latency_ratio = 1.5` of the healthy baseline (assumption; not in ms) |
| Argo first step | getting-started 20% | 20% in 57% | not modelled (no step schedule) |
| Argo AnalysisTemplate | analysis doc example: success `result >= 0.95`, `failureLimit: 3`, interval 5m | interval 1 m; failureLimit 3; success thresholds vary (1 of 10 uses 0.95) | `ArgoStatic.min_success = 0.95`, `failure_limit = 3` (matches the documented example, not the typical one) |

Note on the documented-default column: the Flagger how-it-works page gives example values, not stated defaults, for threshold, maxWeight and stepWeight. Only the interval has a stated default (60 s). The Argo analysis page gives example values; a `failureLimit` default was not found in the sections read.

## Verdict

1. **No single practitioner default.** The public files agree on a few values (success floor at 99%, latency cap at 500 ms, 20% or 10% first step, 3 failures allowed in Argo) and disagree on the rest. The most common Flagger threshold is 5, not the 10 that the project's static gate uses (and that the Flagger example uses).
2. **Copied tutorials are common but not dominant.** 35% of literal Flagger configs match the 5 / 50 / 10 tutorial values; the exact Argo getting-started copy is 3%. Most files are near-copies or small edits of tutorials, so the tutorial values are the practical "default".
3. **Project comparison.** The project's `FlaggerStatic` uses the documented example threshold (10) and a 99% success floor. The 99% floor is the practitioners' mode; the threshold is twice the practitioners' median. A "practitioner median" row (threshold 5) would test whether the documented-example threshold is the right baseline. `ArgoStatic` uses the documented example (0.95 and failureLimit 3). In practice, success thresholds vary a lot, and 0.95 is rare (1 of 10 templates). This does not change the project's conclusions by itself, but it means the Argo baseline is the documented example and is not typical of public configs.
4. **Limits.** The sample is the first 40 search results per tool, not a random draw. Most public repos are tutorials, workshops or demos, so the distributions describe what gets published, not what production teams run. Production configs are usually private. The copied-tutorial share is a lower bound from the strict tests. These are static files: they show intended settings, not the results of those settings.

**Recommendation (for the student to decide):** keep the documented-example rules as the "documented default" rows, and add one "practitioner median" row per tool (Flagger threshold 5 with 99% and 500 ms; Argo first step 20% and failureLimit 3) so the paper can report both. This is an option to weigh, not a change made here.

## Files

- Report (this file): `reports/data-search-2026-11-24-canary-configs.md`
- Per-file tables: `reports/data-search-2026-11-24-canary-configs-tables.md`
- Search log: `reports/data-search-log.md` (rows appended)
- Project code read only: `src/canary/static_policies.py`, `docs/decisions.md` (D29, D40, D48-D49 are the ones that touch defaults)
### Flagger (40 sampled files)

| # | Repository | Interval | threshold | maxWeight | stepWeight | Metrics (min / max, interval) | Note |
|---|---|---|---|---|---|---|---|
| F02 | (public repository) | 15s | 10 | not set | not set | error-rate (max 1, 30s); latency (max 500, 30s) |  |
| F04 | (public repository) | 1m | 2 | 80 | 20 | request-success-rate (min 95, 1m) |  |
| F05 | (public repository) | 1m | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 1m); error-rate (max 0.5, 1m) | tutorial-like (5/50/10) |
| F06 | (public repository) | 1m | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 30s); api-response-time (max 0.5, 1m) | tutorial-like (5/50/10) |
| F07 | (public repository) | 45s | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) | tutorial-like (5/50/10) |
| F09 | (public repository) | 10s | 10 | 50 | 5 | request-success-rate (min 99, 1m) |  |
| F11 | (public repository) | 10s | 3 | 50 | 5 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) |  |
| F12 | (public repository) | 1m | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 1m) | tutorial-like (5/50/10) |
| F13 | (public repository) | 30s | 10 | 50 | 10 | success-rate (min 95, default); latency (max 0.5, default) |  |
| F14 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F15 | (public repository) | 1m | 5 | 50 | 10 | success-rate (min 99, 1m); latency (max 500, 1m) | tutorial-like (5/50/10) |
| F17 | (public repository) | 20s | 10 | 50 | 10 | latency (max 0.5, 10s) |  |
| F18 | (public repository) | 15s | 5 | not set | not set | request-success-rate (min 99, 1m); request-duration (max 500, 30s) |  |
| F19 | (public repository) | 20s | 1 | not set | not set | none |  |
| F22 | (public repository) | 1m | 1 | 15 | 5 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) |  |
| F23 | (public repository) | 10s | 10 | 50 | 5 | request-success-rate (min 99, 1m) |  |
| F24 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F25 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F27 | (public repository) | 1m | 5 | not set | not set | success-rate (min 99, 2m); latency-p99 (max 2000, 2m) |  |
| F28 | (public repository) | 10s | 10 | 50 | 5 | request-success-rate (min 99, 1m); request-duration (max 500, 30s); podinfo-prometheus (max 1, 1m) |  |
| F29 | (public repository) | 1m | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 1m) | tutorial-like (5/50/10) |
| F31 | (public repository) | 15s | 2 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 1m) |  |
| F32 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F34 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F35 | (public repository) | 1m | 5 | 50 | 10 | latency-p95 (max 0.01, 1m) | tutorial-like (5/50/10) |
| F36 | (public repository) | 10s | 10 | 50 | 5 | request-success-rate (min 99, 1m) |  |
| F38 | (public repository) | 45s | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) | tutorial-like (5/50/10) |
| F40 | (public repository) | 30s | 5 | 50 | 5 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) |  |

Counts: literal Canary 23, Helm template 5, other (CRD schema or no Canary) 12.

### Argo Rollouts (40 sampled files)

| # | Repository | First setWeight | Weight steps | Pauses (timed total, indefinite) | AnalysisTemplate (interval, count, failureLimit, successCondition) | Note |
|---|---|---|---|---|---|---|
| A01 | (public repository) | 20 | 20, 40, 60, 80 | 1.5 min, 1 indefinite | - |  |
| A03 | (public repository) | - | - | - | - | Helm template or other, not a literal Rollout |
| A04 | (public repository) | 10 | 10, 25, 50, 75, 100 | 30.0 min | 1m, 5, 3, `result < 0.01` |  |
| A05 | (public repository) | 20 | 20, 40, 60, 80 | 4.0 min | - |  |
| A06 | (public repository) | 20 | 20, 50, 80 | 0.2 min, 2 indefinite | - |  |
| A07 | (public repository) | 20 | 20, 60, 100 | 7.0 min | - |  |
| A08 | (public repository) | 30 | 30, 60, 100 | 0.0 min, 3 indefinite | - |  |
| A09 | (public repository) | 5 | 5, 20, 40, 60, 80 | 0.8 min | - |  |
| A10 | (public repository) | 30 | 30, 60, 100 | 0.0 min, 3 indefinite | - |  |
| A11 | (public repository) | 10 | 10, 20, 40, 60, 80 | 12.0 min | 1m, None, 3, `result >= 0.95` |  |
| A12 | (public repository) | 20 | 20, 40, 60, 80 | 1.3 min, 1 indefinite | - |  |
| A13 | (public repository) | 10 | 10 | 0.5 min | 10s, None, 2, `result[0] < 0.05` |  |
| A14 | (public repository) | 20 | 20, 40, 60, 80 | 2.0 min | - |  |
| A15 | (public repository) | 20 | 20, 40, 60, 80 | 4.0 min | - |  |
| A16 | (public repository) | - | - | - | - | Helm template or other, not a literal Rollout |
| A17 | (public repository) | 20 | 20, 40, 60, 80 | 0.5 min, 1 indefinite | - | getting-started copy |
| A18 | (public repository) | 20 | 20, 40, 60, 80 | 0.7 min | - |  |
| A19 | (public repository) | 20 | 20 | 0.0 min | - |  |
| A20 | (public repository) | 30 | 30, 60, 100 | 1.2 min | - |  |
| A21 | (public repository) | 20 | 20, 40, 60, 80 | 1.5 min, 1 indefinite | - |  |
| A22 | (public repository) | 20 | 20 | 0.0 min, 1 indefinite | - |  |
| A23 | (public repository) | 40 | 40, 60, 80 | 0.3 min, 1 indefinite | - |  |
| A24 | (public repository) | 20 | 20, 40, 60, 80 | 3.0 min | - |  |
| A25 | (public repository) | 10 | 10, 25, 50, 100 | 10.0 min | - |  |
| A26 | (public repository) | 20 | 20, 50, 100 | 10.0 min | 30s, 20, 3, `result[0] <= 0` |  |
| A27 | (public repository) | 20 | 20 | 0.0 min, 1 indefinite | - |  |
| A28 | (public repository) | 20 | 20, 40, 60, 80 | 1.3 min | - |  |
| A29 | (public repository) | 20 | 20, 40, 60, 80 | 0.7 min | - |  |
| A30 | (public repository) | 10 | 10, 20, 30, 40, 60, 80 | 1.7 min, 1 indefinite | - |  |
| A31 | (public repository) | 10 | 10, 30, 50 | 3.0 min | 10s, None, 3, `result[0] >= 0.8` |  |
| A32 | (public repository) | 20 | 20, 40, 60, 80, 100 | 4.0 min | 1m, None, 1, `result < 0.05` |  |
| A33 | (public repository) | 25 | 25, 50, 100 | 0.0 min, 2 indefinite | - |  |
| A34 | (public repository) | 20 | 20, 40, 60, 80 | 0.7 min | - |  |
| A35 | (public repository) | 10 | 10, 20, 30, 40, 60, 80 | 1.7 min, 1 indefinite | - |  |
| A36 | (public repository) | 5 | 5, 25, 50, 100 | 11.0 min | - |  |
| A37 | (public repository) | 20 | 20, 50 | 0.2 min, 1 indefinite | - |  |
| A38 | (public repository) | 10 | 10, 20, 60, 80 | 1.7 min | - |  |
| A39 | (public repository) | 20 | 20, 50, 100 | 4.0 min | - |  |
| A40 | (public repository) | 25 | 25, 50, 75 | 4.0 min | - |  |

## Coordinator note (24 Nov)

Repository names were replaced by "(public repository)" in the tables,
because many owners are personal accounts and reports never name people.
The row IDs (F02, A05, ...) stay, so the sample can be traced through the
search queries if it ever has to be redone.
