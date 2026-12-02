# Data search, 25 Nov 2026: newly unblocked hosts

Method: curl from Bash plus one WebSearch pass. Findings are incomplete: about 20 requests, time-limited.
Access notes: api.osf.io and files.osf.io / files.de-1.osf.io returned HTTP 403 from the proxy (not allowed). The legacy endpoint https://osf.io/api/v1/project/64jsb/ worked. The search tool surfaced some pages I could not fetch by curl (blog.mozilla.org, cacm.acm.org returned empty); those items are marked "search snippet only".

## Summary

| Number | What it measures | Source | Quality |
|---|---|---|---|
| Nothing numeric | Healthy canary steady offset | Google SRE Workbook ch. 16 | Qualitative only |
| 1.5% of alerts "invalid" (104 of 6,777); 3.3% if "reassigned" alerts are excluded | Share of automated perf alerts triaged as invalid, Firefox Talos framework, 1 Sep to 25 Nov 2026 | Treeherder API, my own tally | Measured, but status-code mapping from memory; see below |
| 93 invalid of 1,371 alerts (about 7%) in a 6-month window; 3% in another month | Invalid Perfherder alerts | Mozilla performance-sheriff newsletter 2021 | Measured, search snippet only |
| "well over 75% of our outages were triggered by bad deployments" | Share of outages caused by deployments | techblog.cloudkitchens.com/p/deployment-confidence-in-era-of-ai | Anecdote (company blog), not a rollback rate |
| No rollback/canary-catch share found at github.blog, blog.cloudflare.com, engineering.fb.com | | | Nothing found |
| ASOS dataset: CC-BY 4.0, 4.5 MB total, schema of daily arm summaries | Noise scale possible | osf.io/64jsb | Metadata verified, files NOT downloaded (host blocked) |

## 1. Healthy canary offset (Google SRE Workbook)
URL: https://sre.google/workbook/canarying-releases/ (HTTP 200, full text read). No measured number for a healthy canary's steady offset. Relevant quotes (all guidelines, not statistics):
- "Ultimately, the canary process demonstrates value when canaries detect bad release candidates with high confidence, and identify good releases without false positives."
- "If the idea of acceptable behavior is overly strict, we will get lots of false positives; that is, we will think a canary deployment is bad, even though it isn't."
- "an increase in resource usage doesn't necessarily impact a service and may result in a flaky or noisy canary process." (about CPU metrics)
- "if we perform a release on Monday, we may be comparing behavior during a business day to behavior during a weekend, introducing a large amount of noise." (before/after comparison; an argument for concurrent control)
- Worked example, illustrative only: defect returning 20% errors, canary population 5%, overall 1% error rate; canary duration 30 minutes. "But what if a request takes 10% longer, or the system requires 10% more memory?" is posed as a question, no answer given.
I did not find a Google canary-analysis page with offsets. The CACM "Canary Analysis Service" article (https://cacm.acm.org/practice/canary-analysis-service) appeared in search but could not be fetched, so unread.

## 2. False-alarm share of automated regression alerts
a) Treeherder (measured by me). Query: https://treeherder.mozilla.org/api/performance/alertsummary/?framework=1&page=N&limit=100, pages 1-4 (page 5 failed), alert summaries created 2026-09-01 to 2026-11-25. Alert-level status counts: 0: 37, 2: 3,582, 3: 104, 4: 2,936, 5: 118; total 6,777. If status 3 = invalid, 4 = acknowledged, 2 = reassigned, 5 = confirming (my recollection of the Treeherder enum, not verified here), then invalid = 1.5% of all alerts, 3.3% of alerts not reassigned. Caveat: "reassigned" alerts are merged into another summary, so true noise could be higher; also sheriffs may not mark all noise invalid, so this is a lower bound on false alarms. Raw script: scratchpad tally.py (not committed).
b) Mozilla newsletter via search snippet (https://blog.mozilla.org/performance/2021/05/26/performance-sheriff-newsletter-april-2021/): 93 invalid out of 1,371 alerts over six months (just under 7%); another month 3%. Not verified by fetch.
c) Mozilla bug 1437895 (search snippet): historical analysis, 56 invalid alerts at or below 5% change, 320 invalid in total; alert default threshold 2%, 5% for Dromaeo (https://wiki.mozilla.org/Performance_sheriffing/Alert_FAQ).
d) Chromium: docs/speed directory is reachable (https://chromium.googlesource.com/chromium/src/+/main/docs/speed/). Only qualitative text found in addressing_performance_regressions.md ("The change attributed to your CL seems well within the noise"). No share. Skia Perf docs: nothing numeric found.
e) Treeherder intermittent-failure rates were not searched.

## 3. Rollback / canary-catch share at a named company
Nothing found on github.blog, blog.cloudflare.com or engineering.fb.com in a search of about 6 requests (github.blog engineering index and Cloudflare post-mortem tag reachable, not mined). Only anecdote: CloudKitchens blog, "well over 75% of our outages were triggered by bad deployments". A DEV Community post claims an 80% rollback cut; unverified personal account, do not cite.

## 4. ASOS Digital Experiments Dataset
- Page: https://osf.io/64jsb/ ("ASOS Digital Experiments Dataset", created 2021-08-27, modified 2023-06-12). Licence: CC-BY 4.0. Storage usage reported by OSF: 4.5 MB, stored in Germany-Frankfurt (waterbutler host files.de-1.osf.io, blocked).
- Description: "A novel dataset that can support the end-to-end design and running of Online Controlled Experiments (OCE) with adaptive stopping."
- Schema (from the project wiki, via https://osf.io/api/v1/project/64jsb/): per row experiment_id, variant_id (treatment; control stats are in the same row), metric_id (1 to 4), time_since_start (days, e.g. 12.5), count_c, mean_c, variance_c, count_t, mean_t, variance_t. Metric 1 binary, metrics 2 and 3 counts, metric 4 non-negative real; 2-4 right-skewed.
- Suitability: yes in principle. Each row is a checkpoint with counts, means and variances of both arms, so the standard error of the arm difference and its drift over time can be computed per experiment, giving a noise scale for a z-statistic (how a null-ish arm difference wanders). Caveat: these are product A/B tests with real treatment effects, not canary releases, and no ground truth labels "bad".
- Download: not possible; file listing and download hosts return 403, so no files in data/asos/ (directory not created). The 4.5 MB total is under the 100 MB limit, so it could be fetched once files.de-1.osf.io or api.osf.io is allowed.
