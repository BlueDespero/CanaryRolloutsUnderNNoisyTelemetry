# Public revert rates at large open-source projects (2026-11-24)

Purpose: the POMDP prior assumes about 5% of releases are bad. A revert (a later change that undoes an earlier one) is a cheap public proxy. This note records how often large, service-like projects revert changes, and which published revert or change-failure figures exist.

## Method

- Counts via the GitHub search API (`gh api search/issues`), 2025-01-01 to 2025-12-31, merged pull requests only.
- "Merged" = `is:pr is:merged`. "Revert" = `revert in:title`. The title match is a substring match, so it also catches titles that say "reverting", "revert ... to X" or "revert" mid-sentence.
- Spot-check: the 5 newest revert-title hits per project, read by title only (no authors, no bodies). Done for 10 projects, 50 titles.
- mozilla/gecko-dev has no PRs (it is a mirror), so it is skipped. gitlab is not on GitHub, so it is skipped.
- Nothing was downloaded, nothing was commented on, no tokens were requested.

## Project table

| Project | Merged PRs 2025 | Title has "revert" | Share |
|---|---:|---:|---:|
| kubernetes/kubernetes | 3,000 | 33 | 1.10% |
| grafana/grafana | 11,013 | 93 | 0.84% |
| prometheus/prometheus | 1,010 | 5 | 0.50% |
| envoyproxy/envoy | 2,748 | 39 | 1.42% |
| hashicorp/terraform | 1,074 | 6 | 0.56% |
| mastodon/mastodon | 2,388 | 11 | 0.46% |
| home-assistant/core | 12,760 | 64 | 0.50% |
| cockroachdb/cockroach | 9,400 | 52 | 0.55% |
| elastic/elasticsearch | 14,245 | 141 | 0.99% |
| apache/airflow | 8,859 | 70 | 0.79% |
| **Pooled (10 projects)** | **66,497** | **514** | **0.77%** |

Median of the ten project shares: 0.68%. Range 0.46% to 1.42%.

Checks on the counts:
- Kubernetes: the single 2025 query returned exactly 3,000, which looks like a cap. Splitting by month gave twelve counts (140 to 444, each well under 1,000) that sum to exactly 3,000. So the monthly split agrees with the single query, but the coincidence is worth re-running before the number goes in the paper.
- The `gh` token in this session is reported invalid, so the searches ran unauthenticated, with stricter rate limits. The numbers are real search totals, but a re-run with a valid token should match.

Spot-check of 50 titles (5 per project, newest first):
- 47 are reverts of a specific earlier change or release (e.g. `Revert "..."`, `Revert ... (#NNNN)`, `Backport of Revert ...`).
- 3 are not reverts. They are cockroachdb titles that merely contain the word: "import: do not revert data if cancel called after success", "restore: fix retry revert stuck in reverting", "sql: add random schema test for revert".
- So about 6% of title hits are false positives in this sample. Adjusted pooled share is roughly 0.73%. The sample is small (5 per project) and the title alone cannot show what was undone.
- Some hits revert release or CI changes (grafana "Release: ...+security-01", envoy "github/ci: Revert action ..."). These are reverts, but not product changes.

## Published figures

| Figure | What it measures | Source | Notes |
|---|---|---|---|
| At most 5% of commits reverted (proprietary projects); about 1% (open-source projects); reverted commits persist 1 to 35 days | Share of commits later reverted, in two Sony Mobile projects and four open-source projects | Shimagaki et al., "Why are Commits Being Reverted?: A Comparative Study of Industrial and Open Source Projects", ICSME 2016 (https://swag.uwaterloo.ca/publications/why-are-commits-being-reverted-a-comparative-study-of-industrial-and-open-source-projects.html) | Figures taken from search-result summaries; the full PDF was not opened this session, so treat as secondhand until checked. Old (2016) and not a service fleet. |
| Change failure rate, about 5% for elite performers | Share of deployments that cause a failure needing immediate action (rollback, hotfix) | DORA State of DevOps reports (already logged in `reports/data-search-log.md`) | Survey-based, not telemetry. Already logged; not repeated here. |
| Meta change-caused incidents about 5% | Logged earlier from snippets (Meta, Conveyor, OSDI 2023) | Already logged | Not re-read this session. |

What was not found:
- No Google or Meta paper with a revert rate. Searches returned a Meta code-improvement paper (arXiv 2504.12517), which does not report reverts.
- No arXiv paper with a company-level change-failure or rollback percentage at a service fleet. A SANER 2016 study of botched releases at a large e-commerce site (Noureddine et al.) has rollback causes but no clean rate in the search snippet.
- Vendor definitions of change-failure rate differ (some count git reverts, some pipeline rollbacks, some hotfixes). Numbers from different sources should not be compared directly.

## Caveats

1. A revert is per change, not per release. A release bundles many changes, so P(bad release) is higher than the per-change rate. If each change is reverted with probability p, and a release holds n independent changes, the chance that at least one is reverted is 1 - (1 - p)^n. At p = 0.8%: n = 10 gives about 8%; n = 25 gives about 18%; n = 50 gives about 33%. This is an upper-bound style illustration, not an estimate of bad releases.
2. Reverts also undo harmless changes (feature removals, reverts for policy or licence reasons, reverts of other reverts). So a revert rate overstates bad releases. Shimagaki et al. found many reverts were caused by missed external requirements, not defects.
3. Reverts in OSS are often fixed within hours or days, and some bad changes are fixed forward without a revert. So reverts undercount bad changes.
4. Title search is a proxy for "revert", not a verified count. About 6% false positives in the sample.
5. Open-source projects with public CI are not production service fleets. Their change size and release cadence differ from a staged canary.

## Verdict on the 5% prior

The public revert rate is about 0.5% to 1.4% of changes (pooled 0.77%) at large open-source projects. That is per change, not per release. Two readings:

- Per change, 5% would be far above what these projects revert. But reverts are not bad releases.
- Per release, a release of 10 to 50 changes at 0.8% per change gives roughly 8% to 33% of releases containing at least one reverted change. This is consistent with a 5% "bad release" prior only if most reverts are real defects and releases are small. Most reverts are not defects, so the true bad-release rate is probably at or below the revert-based figure.

Overall: the data do not contradict a 5% prior for bad releases. They suggest 5% is a reasonable middle value, not a measured one. The paper should say that the prior rests on DORA-style change-failure rates (about 5%) and that revert data are consistent with it, with the caveats above. A sensitivity run at 2% and 10% would be defensible.
