# Industry units for measuring user harm from bad releases and incidents

Researched 2026-12-03. Pages were read through a summarising fetch tool, so quotes are as returned by that tool; re-check wording against the live page before quoting in the paper. Several SLA pages (Google Compute/Storage, AWS Compute) could not be fetched directly; those findings come from search summaries (flagged).

## Error budgets, SLO burn, good/bad events, latency as bad events

### Takeaway
The standard Google SRE unit is the request-count "bad event": harm = number (or fraction) of failed or too-slow requests, expressed as a share of an error budget (100% minus SLO). It is traffic-weighted, covers partial degradation naturally, and has a built-in time-free dimension. The natural unit for the project is "% of the 4-week error budget consumed" or equivalently "bad requests".

### Cited Findings
- SLI = ratio of good events to total events: "the number of good events divided by the total number of events." — [SRE Workbook, Implementing SLOs](https://sre.google/workbook/implementing-slos/)
- "the SLO is a target percentage and the error budget is 100% minus the SLO." Worked example: a 99.9% SLO over 3 million requests in four weeks gives a budget of 3,000 errors; "If a single outage is responsible for 1,500 errors, that error costs 50% of the error budget." — [Implementing SLOs](https://sre.google/workbook/implementing-slos/)
- Latency SLIs are request-based: "the proportion of requests that are faster than defined thresholds"; a slow request is a bad event; "it is better to count the slow requests than to approximate them with a histogram." Example latency SLOs: 90% of requests < 100 ms and 99% < 400 ms. — [Implementing SLOs](https://sre.google/workbook/implementing-slos/); also two-threshold example "90% of requests < 400 ms", "99% < 850 ms" in [SLO document template](https://sre.google/workbook/slo-document/)
- A time-flavoured SLI also appears: "good user minutes" / total user minutes. — [Implementing SLOs](https://sre.google/workbook/implementing-slos/) (the page gives no definition of what makes a user minute good)
- Error budget in counts: 99.9% SLO over 1,000,000 requests = 1,000 errors; 97% over 1,000,000 = 30,000 errors. — [SRE Workbook, Error budget policy](https://sre.google/workbook/error-budget-policy/) and [SLO document](https://sre.google/workbook/slo-document/)
- Google defines availability request-based, not time-based: "a time-based metric for availability is usually not meaningful" for globally distributed services; 2.5M requests/day at 99.99% "can serve up to 250 errors". A problem failing 0.0002% of quarterly queries spends 20% of a 99.999% budget. — [SRE book, Embracing Risk](https://sre.google/sre-book/embracing-risk/)
- Burn rate: "how fast, relative to the SLO, the service consumes the error budget"; "a constant 0.1% error rate uses exactly all of the error budget: a burn rate of 1" for a 99.9% SLO. Burn rate 2 exhausts the budget in half the period (15 days of 30). — [SRE Workbook, Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
- Recommended alert tiers: 2% of budget in 1 h (burn 14.4, page); 5% in 6 h (burn 6, page); 10% in 3 days (burn 1, ticket). Goal: notify on "an event that consumes a large fraction of the error budget." Budget consumed at alert time = burn rate x window / period. — [Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
- Low-traffic caveat: one failed request giving a 10% hourly error rate "consumed 13.9% of the 30-day error budget". — [Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
- Canarying: "impact on the budget is directly proportional to the amount of traffic exposed to defects"; a 20% error bug at full rollout vs a 5% canary exposes only 5% of traffic (about 1% overall error rate). Canaries use SLIs (failures, latency) as metrics. — [SRE Workbook, Canarying Releases](https://sre.google/workbook/canarying-releases/)
- Policy thresholds expressed as budget share: a single incident consuming more than 20% of the 4-week budget requires a postmortem; a single outage class >20% over a quarter gets a P0 planning item; exhausted budget halts releases. — [Error budget policy](https://sre.google/workbook/error-budget-policy/)

### Inferences
- Harm of a canary episode in this unit = sum over time of (traffic share on bad version x fraction of those requests bad) = bad requests; normalise by a reference period's request volume to get "% of 4-week budget". This maps directly onto the project's exposure-proportional model, and the critical bug (5% failing, all users, 60 min) is just one point in the same scale.
- A mild bug (+0.2 pp errors, +5% latency) counts as bad requests only for the extra errors and for requests pushed past a latency threshold; the latency part needs a threshold choice (assumption to state).
- The existing "2.94 full-outage minutes" equals bad requests / requests per minute; it can be restated as "fraction of one hour's traffic" = a budget-share unit. Relation to the error budget depends on the assumed SLO and period (not given in the sources).

### Gaps
- Exact Google SLO text defining "bad minute" for time-based SLIs was not found; the SRE sources do not define it.

## Request-based vs time-based availability; cloud SLA downtime definitions

### Takeaway
Cloud SLAs are threshold-based and credit-oriented: a minute (Google) or 5-minute interval (AWS) counts as downtime depending on an error-rate threshold; AWS instead averages the error rate across 5-minute intervals, i.e. a fractional-outage unit. "Outage" in SLA language is therefore "error rate above X% for a minute", not 0% availability.

### Cited Findings (all from search summaries; verify against live SLAs)
- Google Cloud SLAs generally define Downtime as an Error Rate above a set percentage, with a minimum consecutive duration: Compute Engine, one minute (a Downtime Period is one or more consecutive minutes of Downtime; partial minutes or intermittent downtime under one minute are not counted); Cloud Run, more than 1% Error Rate; Spanner, more than 5% error rate and at least 5 minutes with a minimum of 60 requests/min; Gemini for Google Cloud, 10%; Cloud Observability APIs, 10 minutes. Monthly Uptime Percentage = (total minutes in month minus Downtime minutes) / total minutes. Cloud Run Error Rate = valid requests returning 5XX from infrastructure failure / total valid requests, with a minimum of 100 valid requests. — [Cloud Run SLA](https://cloud.google.com/run/sla?authuser=1), [Spanner SLA](https://cloud.google.com/spanner/sla?hl=de), [Compute SLA](https://cloud.google.com/compute/sla?authuser=5), [Observability SLA](https://cloud.google.com/stackdriver/sla-20200428?hl=de) (as summarised by search; not directly verified)
- AWS (S3, CloudWatch, CloudFront): Error Rate = server errors (500/503, InternalError, ServiceUnavailable) / total requests in each 5-minute interval; Monthly Uptime Percentage = 100% minus the average of the 5-minute Error Rates across the billing month; intervals with no requests count as 0% error (S3) or 100% available. — [Amazon S3 SLA](https://aws.amazon.com/s3/sla/), [CloudWatch SLA](https://aws.amazon.com/cloudwatch/sla), [CloudFront SLA](https://aws.amazon.com/cloudfront/sla/) (via search summary)
- Azure: Downtime is accumulated minutes in which the resource is unavailable; Uptime % = (Maximum Available Minutes minus Downtime) / Maximum Available Minutes; some services count a minute as down only when all connection attempts in that minute fail (Virtual Network Manager: "A minute is considered unavailable if all attempts to connect ... within the minute are unsuccessful"); App Service counts a minute unavailable when there is no connectivity. Wording differs by service. — [Azure App Service SLA mirror](https://azure.cn/en-us/support/sla/app-service), [Virtual Network Manager SLA mirror](https://www.azure.cn/en-us/support/sla/virtual-network-manager/index.html) (azure.cn mirrors; not the global pages)
- Contrast with Google's internal view: time-based availability "usually not meaningful" for global services. — [SRE book](https://sre.google/sre-book/embracing-risk/)

### Inferences
- Three different "unavailability" conventions exist: (a) all requests fail for the minute (Azure VNM, strictest), (b) error rate > threshold (Google, 1-10%), (c) fractional error rate averaged in 5-minute buckets (AWS). A reviewer will accept "outage-minute equivalent = error rate x minutes" only if framed as the AWS-style fractional unit; the Google style would treat a 0.3% error bug as zero downtime.
- The project's mild bug (0.3% errors vs 0.1% baseline) would not trip any SLA downtime threshold; the critical bug (5%) would trip Google/Cloud Run (1%) and Spanner (5%, borderline) thresholds. SLA units therefore are too coarse for mild-bug harm; error-budget units are the better fit.

### Gaps
- Exact current SLA text with dates could not be fetched (cloud.google.com/compute/sla and storage/sla returned truncated pages; aws.amazon.com is blocked in this session's network). Service credit tiers were not obtained.

## Customer-impact minutes, status-page categories, incident impact metrics

### Takeaway
Industry incident tooling measures harm mostly as elapsed duration of customer impact plus a categorical severity; weighting by fraction of users or requests is not standardised. Atlassian's categories are qualitative.

### Cited Findings
- Atlassian Statuspage component statuses: Operational, Under Maintenance, Degraded Performance (works but slow or minorly impacted, e.g. traffic spike), Partial Outage (part of customer base affected, rest served normally), Major Outage (completely unavailable). Degraded Performance is not counted as an outage on the uptime history (per Atlassian community staff answer). — [What is a component?](https://support.atlassian.com/statuspage/docs/what-is-a-component), [Top-level status calculations](https://support.atlassian.com/statuspage/docs/top-level-status-and-incident-impact-calculations), [community thread](https://community.atlassian.com/t5/Statuspage-questions/Component-status-quot-Degraded-performance-quot-is-not-marked/qaq-p/2590668)
- Datadog Incident Management defines "Customer Impact Duration" as the duration during which customers were impacted, based on the impacts defined on the incident; "Time to Detect" runs from earliest customer impact to detection. — [Datadog incident analytics](https://docs.datadoghq.com/monitors/incident_management/analytics) (via search summary)
- GitLab's time-to-restore runs from when customer impact began to when it was mitigated. — [GitLab incident metrics](https://handbook.gitlab.com/handbook/engineering/infrastructure-platforms/incident-management/metrics/) (via search summary)
- A search for "customer impact minutes" / "user-minutes of impact" found no source defining those exact terms; the closest are duration-only metrics that are not multiplied by affected users.

### Inferences
- Statuspage's "Partial Outage" is defined by fraction of customers, not fraction of requests; "Degraded Performance" is not downtime. Together these categories mirror the project's states (critical, mild) but give no numeric weights, so they cannot serve as the unit, only as vocabulary.

### Gaps
- Not found/checked: Microsoft "customer minutes"/TTM definitions, PagerDuty and incident.io impact metrics, Slack/Meta SEV level definitions, Cloudflare/GitHub availability report units, SREcon talks. The searches I ran did not surface them within the tool budget.

## Weighting of partial degradation and latency

### Takeaway
The only quantitative, widely documented weighting is request-fraction x duration (Google error budget; AWS 5-minute average error rate). Latency is converted to harm by labelling requests slower than a threshold as bad.

### Cited Findings
- Error-budget consumption is proportional to the fraction of traffic exposed to the defect times its error rate. — [Canarying Releases](https://sre.google/workbook/canarying-releases/)
- Slow requests are bad events via thresholds, usually two tiers (e.g. 90% under 100 ms, 99% under 400 ms). — [Implementing SLOs](https://sre.google/workbook/implementing-slos/)
- AWS averages the per-5-minute error fraction across the month, so a 5% error period of 60 min contributes 0.05 x 60 minutes of equivalent downtime. — [Amazon S3 SLA](https://aws.amazon.com/s3/sla/) (inference on the arithmetic; the SLA only gives the averaging formula)

### Inferences
- "Full-outage-equivalent minutes" = sum of (fraction of requests failing) x minutes is a recognisable construction (AWS-style fractional downtime), but it should be called "equivalent downtime minutes (AWS-style)" rather than "outage" to avoid the ambiguity raised; the error-budget share is the more standard unit.

### Gaps
- No source found giving a standard way to weight a latency degradation against an error (e.g. "+5% median latency" is below any threshold in the SLO examples and would count as zero bad requests unless a threshold is set).

## Conversion to dollars or engineer time

### Takeaway
Google gives only a simple revenue-proportional rule; no established per-user-minute or per-failed-request dollar standard was found.

### Cited Findings
- Revenue-proportional: with $1M revenue and equal value per request, raising availability from 99.9% to 99.99% is worth $1M x 0.0009 = $900; improvement worth doing if cost is below this. — [SRE book, Embracing Risk](https://sre.google/sre-book/embracing-risk/)
- Error budget policy gives no dollar or minute conversion. — [Error budget policy](https://sre.google/workbook/error-budget-policy/)

### Inferences
- A failed request's cost = revenue per request is the only sourced conversion; engineer-time costs (postmortem when >20% of budget) are procedural triggers, not conversions.

### Gaps
- No established source for engineer-hours per incident or cost per user-minute was found in this pass (e.g. Gartner/ITIC downtime-cost figures were not searched).
