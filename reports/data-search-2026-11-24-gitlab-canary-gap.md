# GitLab canary vs main: is a healthy gap documented? (search of 2026-11-24)

**Question.** Wikimedia shows a healthy canary's latency sitting 6-8% from the main fleet. Does GitLab.com's public infrastructure tracker give a second source on how far a healthy canary (stage `cny`) differs from main, and what share of traffic canary takes?

**Method.** Anonymous gitlab.com API, group `gitlab-com/gl-infra`, `search=` over titles and descriptions, `scope=all`, `per_page=100`, newest first, at most 1 request per second. No token, no names, no quotes with usernames. Raw pages are in the session scratchpad (`gitlab_cny/`), not in the repo. Nothing committed.

## 1. Queries and hit counts (x-total header)

| Query | Hits | Note |
|---|---|---|
| canary apdex | 1,057 | page 1 read (100) |
| cny apdex | 1,684 | page 1 read (100) |
| canary latency higher | 20 | all read |
| canary vs main | not obtained | HTTP 500 on 4 tries (search timeout on the server) |
| canary error ratio baseline | not obtained | HTTP 500 on 4 tries |
| canary weight | not obtained | HTTP 500 on 4 tries |
| canary traffic percentage | 39 | all read |

I did not work around the 500s. Distinct issues returned: 243.

**Fixed sample (first 60 distinct, query order, newest first).** All 60 came from the first query. Most are automated on-call handover issues that repeat the same open alert text every 8 hours, so the sample holds only about 4 distinct substantive threads. Because that sample is nearly empty of numbers, I also scanned the other 183 returned issues (marked "extra" below). The extra scan is a keyword pass, not a read of every issue.

## 2. Canary-vs-main numbers under normal operation

No issue in the sample or the extra scan gives a matched canary and main value for Apdex, error ratio or p50/p95 latency. Every number below is a canary value alone, or a canary value against an SLO target, not against main.

| Issue | Metric | Canary | Main | Gap | Normal? |
|---|---|---|---|---|---|
| production #22606 (also infra #4627, from the same incident) | workhorse Apdex, web service, cny, 6 h | about 98.8% | not stated (SLO target 99.8% for the whole service) | 1.0 point below the shared SLO target, not below main | Treated as noise: severity 4, "no confirmed user impact", "shallow, self-resolving"; the fix proposed was a separate cny SLO so canary can be tuned alone |
| production #22959 (repeated in about 15 on-call handover issues, Sep 2026) | workhorse Apdex, web, cny | 98.49% | not stated | n/a | Open S4 alert, cause linked to reduced effective capacity in cny, not a release |
| on-call handover, 18 Oct 2026 | cny stage Apdex (service not clear) | 99.39% | not stated | n/a | Open alert |
| production #23565 (change request, Nov 2026) | Gitaly `write_ops` Apdex, canary | "deficit", no figure | not stated | n/a | Called a known canary write-family Apdex deficit, tracked since mid-Oct; cause is slow ref deletes, not noise |
| production #22944 (Oct 2026) | SSH login edge tail (about 10 s) | canary baseline | about 14x worse in the main fleet during the rollout (0.053% of connections) | ratio, not a percent gap | Incident-like, not normal |

Reading: the closest thing to a "normal" canary gap is #22606 and its follow-up. It shows that canary Apdex runs about one point under the SLO for hours and staff call it noise, because the canary carries little traffic and has fewer pods (capacity churn, local CPU hotspots). It gives no main value, so no gap in percent can be computed. The project also decided to decouple the canary alert threshold from main, which is itself evidence that a healthy canary and main differ enough to make a shared threshold page on noise.

## 3. Canary traffic shares documented

| Issue (date) | Service | Canary share |
|---|---|---|
| infra #3191 (Dec 2020) | web | about 8% of traffic, raised to 10%; set by request-path routing plus a cookie, so canary is not a random slice |
| infra #12118 (Dec 2020) | web | proposal to take a flat 1-5% random slice, or 10-20% if path routing is kept |
| production #2655 (Sep 2020) | git https | each of 3 canary nodes starts at 10% of a main node's traffic, rising to 50%; canary about 5% of total |
| production #2511 (Aug 2020) | registry | canary takes 1%, then 5%, of requests (main about 2,000 req/s, so canary 20 then 100 req/s); pods raised from 2 to 5 |
| production #5924, #5939, #5955 (Nov 2021) | GitLab Pages | starts at 0.6%, then HAProxy weight gives about 10% |
| production #22944 (Oct 2026) | SSH (gitlab-shell) | canary Service routing tested on about 20% of canary SSH only |

So GitLab's canary stage is a fixed slice of roughly 1-10% (web about 8-10%), widened over time, not the 1/5/10/25/50/100 ladder of the model. Web canary traffic is selected by path and cookie, which makes its request mix differ from main by design.

## 4. Verdict

**A healthy canary-main gap of a few percent is not documented in this source.** What is documented: (a) canary Apdex sometimes sits about 1 point under the service SLO with staff calling it noise (#22606, #22959), (b) the team decoupled canary alerting from main for that reason (infra #4627), (c) canary traffic shares of about 1-10%. No issue pairs canary and main error ratio or latency under normal operation. The Apdex figures cannot confirm or contradict Wikimedia's 6-8% latency offset.

Caveats: the full-text search is fuzzy (matches words anywhere), three queries failed with HTTP 500, and the sample was dominated by repeating handover text. The numbers that would answer the question sit in the private metrics dashboards (logged earlier as not public) and in screenshots or links not readable here. Most useful for the model: canary traffic shares (about 8-10% for web) and the qualitative point that a canary alert threshold shared with main produces noise pages.
