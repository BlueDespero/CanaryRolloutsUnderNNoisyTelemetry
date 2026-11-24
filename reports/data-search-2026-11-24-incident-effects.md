# GitLab.com incidents: stated error and latency effects of changes (search of 2026-11-24)

**Question.** Do public incident descriptions give before/after numbers (error rate, 5xx share, Apdex, latency) for change-caused incidents, and can they test the model's fault multiples: 3x error rate for a "mild" bad release, 50x for a "critical" one (from a 0.1% baseline), and the +5% / +100% latency values?

**Verdict in one line.** No usable before/after multiple was found. The descriptions state incident-time error levels (7% to 20% of requests failing in severe cases) but almost never the pre-incident baseline, so 3x and 50x cannot be checked. The data neither confirms nor refutes the values.

## Method

- **Source:** `gitlab.com/gitlab-com/gl-infra/production` issues, public API, anonymous.
- **Sample:** the 60 most recent issues for each of `RootCause::Software-Change`, `RootCause::Config-Change` and `RootCause::Feature-Flag` (3 requests, `order_by=created_at&sort=desc&state=all`). The three label sets do not overlap, so 180 unique issues (created 2021 to 2026; 54 in 2024, 48 in 2025, 38 in 2026).
- **Fields read:** the description only (no comments, no attachments). The list endpoint returns it, so no per-issue requests were needed.
- **Extraction:** every description line with a metric keyword (error, 5xx/500/503, Apdex, latency, response time) and a number was read by hand. Template link lines were dropped. Only numbers were recorded; no names, usernames or quotes are kept here.
- **Rate limit:** 3 requests, 1.2 s apart. No sign-up, comment or contact.
- **Scratch files:** `/tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/gitlab_effects/` (raw JSON, extracted lines). Nothing committed.

## Counts

| Item | Count (of 180) |
|---|---|
| Issues with a before **and** after number for a metric | 0 |
| Issues with a computable error-rate multiple (after / before) | 0 |
| Issues with a latency before/after or a latency increase | 0 (no latency numbers in any description; one issue mentions latency without a figure) |
| Issues with a single stated metric level during the incident (no baseline) | 9 |
| Issues whose text mentions canary or the `cny` stage (word match; includes template text, so an upper bound) | 58 |
| Canary-mentioning issues with a usable before/after pair | 0 |

Severity labels of the 180: severity::3 = 118, severity::2 = 35, severity::4 = 23, severity::1 = 3, none = 1.

## Table of extracted numbers

Only issues with a stated metric level are listed. "n/s" = not stated.

| Issue | Severity | Metric | Before | During / after | Multiple | Canary mentioned |
|---|---|---|---|---|---|---|
| 22335 | 3 | Sidekiq job error rate (one shard) | n/s | above 7% during incident; "near zero" after revert | not computable (no baseline, after is qualitative) | no |
| 23280 | 2 | Service error rate (rails_request SLI) | n/s | 10.99% in `cny`, spread to main | not computable | yes (`cny` stage) |
| 21022 | 3 | Web load balancer 5xx rate, `cny` stage | n/s | 0.157% over the past hour | not computable (if the baseline were 0.1%, about 1.6x; assumed, not stated) | yes (`cny` stage) |
| 16366 | 1 | Share of requests failing with HTTP 500 | n/s | about 10% | not computable | no |
| 18904 | 2 | Share of merge request updates failing | n/s | 15% to 20% | not computable | no |
| 6832 | 3 | Share of git upload-pack requests failing (feature flag) | n/s | about 8% | not computable | no |
| 21408 | 3 | Apdex, Postgres primary SQL transactions | n/s | 97.77% | not computable | yes (word present) |
| 19222 | 4 | Share of log noise (not a measured error rate) | n/s | 1% to 11% | not computable | yes (word present) |
| 20100 | 4 | Blackbox probe availability (dev environment) | n/s | below 74% | not computable | no |

Other numbers found but not usable as effect sizes: share of users affected ("less than 5% of all users", "less than 1%"), incident durations (18 to 45 minutes), a rollout schedule (10%, 25%, 50%, 100%) with no metric attached.

## Distribution summary

- **Error-rate multiples:** none computable (n = 0).
- **Latency increases:** none (n = 0).
- **Canary subset:** 0 usable pairs. The two canary-stage error levels (10.99% and 0.157%) have no stated baseline.
- **What the levels say:** severe incidents report 7% to 20% of requests failing (16366, 18904, 6832, 23280, 22335). Small canary-stage incidents report about 0.16%.

## Verdict on the model's values

- **3x error rate (mild) and 50x (critical), from 0.1%:** not testable here. The stated incident levels are consistent with the severe end, since 50 times 0.1% is 5%, and the severe incidents above reported 7% to 20%. That is weak support for a large multiple, not a measured one, because no pre-incident rate is given. The 3x value has no support from this source. A 0.157% canary-stage reading would be about 1.6x if the baseline were 0.1%, but the baseline is not stated, so this is not evidence.
- **+5% and +100% latency:** no latency figures in any of the 180 descriptions, so no evidence either way. Keep them as labelled assumptions.
- **Recommendation:** keep 3x, 50x, +5% and +100% as explicit assumptions in the paper. Cite this source only for the statement that severe production incidents reach error levels of several percent to about 20%. Do not cite it for any multiple.

## Limits

- Descriptions are written after the fact and often omit the pre-incident rate. The sample is the 60 most recent per label, not a random sample; it is biased toward 2024 to 2026.
- The canary word match includes template text, so the canary counts are an upper bound.
- Incident text is for user-visible errors, not per-release telemetry, so the numbers are not directly comparable with the model's per-window observations.
