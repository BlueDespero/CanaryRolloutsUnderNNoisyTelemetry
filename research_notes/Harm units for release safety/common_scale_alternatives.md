# Common cost scales for canary release decisions (harm, waiting, false alarms, latency)

Search budget note: about 11 tool calls. Several claims below come from search summaries, not from reading the full pages; those are flagged. Calculations were done in Python (math.erf, statistics.NormalDist).

## Candidate units (a)-(f): definitions, conversions, credibility

### Takeaway
The most defensible single unit for an SRE reviewer is **bad requests** (failed requests plus slow requests over a threshold), optionally reported as a **fraction of a monthly error budget** (same quantity divided by a constant). Waiting and false alarms need an explicit exchange rate into it, which can be derived from dollars (engineer hours, cost of delay) or from the value of a shipped release. No unit avoids at least one judgment-based exchange rate. The cleanest framing is to keep harm in bad requests, state the exchange rates as a small table, and sweep them.

### Cited Findings
- Google's SRE material defines the error budget as the complement of the target: a 97% goal over 1,000,000 requests leaves 30,000 allowed errors. So "bad requests" is the native SRE currency. — [SRE Workbook, example SLO document](https://sre.google/workbook/slo-document)
- Google recommends expressing latency SLOs as "share of requests faster than a threshold" (e.g. 99% under 3000 ms), not as a mean or an exact percentile; counting requests under a threshold is easy at scale. Slow requests therefore count as "bad" in the same ratio as errors. — [Google Cloud blog, Building good SLOs](https://cloud.google.com/blog/products/gcp/building-good-slos-cre-life-lessons/)
- Burn rate is how fast the service consumes the error budget relative to the SLO; burn rate 1 on a 99.9% SLO exhausts the budget in 30 days. Policies are written as "page after 1% of the quarterly budget is spent in 4 hours" or "freeze releases after a third of the budget is spent". Budgets are thus the SRE way to price harm. — [SRE Workbook, Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/); [Google Cloud blog](https://cloud.google.com/blog/products/gcp/building-good-slos-cre-life-lessons/)
- The Workbook's Canarying Releases chapter frames the canary decision as a balance of release velocity against reliability, with metric selection and evaluation. — [SRE Workbook ch.16](https://sre.google/workbook/canarying-releases/)
- Dollar downtime figures: the widely quoted "$5,600 per minute" is traced to Gartner (reported 2011 by eWeek, described by Atlassian as a 2014 study); a Ponemon 2016 figure near $9,000/min is also cited. Critique: weakly sourced, second-hand citation chains, self-reported surveys, averages poorly transferable to one firm; use own revenue per hour of the affected service instead. — [Atlassian, cost of downtime](https://www.atlassian.com/incident-management/kpis/cost-of-downtime); [Atera critique](https://www.atera.com/blog/cost-of-it-downtime/) (as summarised by search tool; I did not read these pages in full)
- ITIC reports hourly cost of downtime per enterprise (web survey of 1,000+ firms, excludes litigation and penalties). — [ITIC 2024 Part 2 (Calyptix mirror)](https://calyptix.com/wp-content/uploads/ITIC-2024-Hourly-Cost-of-Downtime-Survey-Results-Part-2.pdf) (summary only)
- Uptime Institute: 57% of 2025 survey respondents say their most recent major outage cost more than $100,000, and one in five more than $1 million; full reports are paywalled. Self-reported, per-incident, not per-minute. — [Uptime Annual Outage Analysis 2026](https://intelligence.uptimeinstitute.com/resource/annual-outage-analysis-2026); [2025](https://intelligence.uptimeinstitute.com/resource/annual-outage-analysis-2025)
- DORA: lead time for changes = time from commit to running in production; change failure rate = share of deployments needing a fix or rollback; fourth metric is time to restore (or "failed deployment recovery time"). These are the standard measured quantities for "waiting" and "false/true failure". — [Dynatrace on DORA four keys](https://www.dynatrace.com/knowledge-base/doras-four-keys/); [Atlassian DORA](https://www.atlassian.com/devops/frameworks/dora-metrics)

### Calculations on the project's numbers (service 100 rps, 5-minute window)
- Requests per window = 100 x 300 = 30,000. Full-outage minute = 6,000 requests.
- Current unit: 1 = 2.94 full-outage minutes = 17,640 bad requests.
- Monthly budget at 99.9% over 30 days: 100 x 2,592,000 s = 259.2 M requests; budget = 259,200 bad requests = 43.2 full-outage minutes. So 1 current unit = 17,640 / 259,200 = 6.8% of a monthly 99.9% budget.
- Critical bug (5% errors, 4.9 pp excess) at 50% share for one window: 30,000 x 0.5 x 0.049 = 735 bad requests = 0.28% of the monthly budget = 0.042 current units. At 100% for one window: 1,470 = 0.57% of budget.
- Healthy ship reward +0.25 = 4,410 bad-request equivalents = 1.7% of a monthly budget = 0.735 full-outage minutes.
- Engineer attention -0.001 per window = 17.6 bad requests. If it stands for one fully loaded engineer at about $100/h for 5 minutes (about $8.3), then 0.001 units = $8.3, 1 unit = about $8,300, 1 full-outage minute = 8.3 / 0.00294 = about $2,800. That is the same order as the quoted $5,600/min Gartner figure (inference; the $100/h rate is my assumption, not sourced).

### Per-candidate summary (each: definition; mild vs critical; latency; waiting and wrong rollback; credibility)
- (a) **Bad requests.** Count failed requests plus requests slower than a threshold. Mild: 0.2 pp excess errors x requests exposed; critical: 4.9 pp. Latency: add the slow-request fraction (next section). Waiting and false rollback are not natively in this unit; convert via an exchange rate (e.g. one delayed healthy release = X bad requests, as the +0.25 above = 4,410). Credibility: high; it is the SLI numerator in SRE practice. Con: counts every request equal, ignores that an outage's cost is nonlinear in duration.
- (b) **Fraction of monthly error budget.** Same as (a) divided by 259,200 for a 99.9%/30-day SLO. Credibility: highest with SRE reviewers; budgets and burn rate are the language of release gating. Mild bug at 50% for one window = 0.2% x 15,000 = 30 bad requests = 0.012% of budget; critical = 0.28%. Con: depends on SLO choice (99.9 vs 99.99 changes the scale 10x), and a reviewer will ask why a release may spend, say, 6.8% of budget. Good as a reporting layer, not as the primary definition.
- (c) **User-minutes / request-minutes affected.** Equivalent to (a) with a time dimension; "full-outage minutes" (current unit) is this with partial degradation scaled by error fraction. Its drawback is the one the team found: 5% errors for 1 minute is "0.05 outage minutes", which is a convention (error fraction = outage fraction), not a measured quantity, and the "2.94" scale is arbitrary. Keep only as a derived, readable label (e.g. "full-outage-equivalent minutes") with an explicit definition: bad requests / (rps x 60).
- (d) **Dollars.** Harm = bad requests x revenue per request (or minutes x $/min); waiting = cost of delay ($/day for the feature) plus engineer cost; false rollback = lost shipping time plus rework. Credibility: low to medium: published $/min figures are survey averages with weak provenance (see above), and for a class project there is no firm to calibrate to. Use as a sensitivity sweep or a "what the exchange rate implies" sanity check, not as the base unit.
- (e) **Engineer-hours.** Natural for waiting (attention per window, rollback and re-release effort, incident response hours). Harm must be converted via incident handling cost, which understates user harm. Credibility: good for process costs, weak for user harm. Useful as the unit of the cheap terms.
- (f) **Dimensionless, value of one healthy release shipped on time = 1.** Everything is a multiple of it: harm of a critical outage = N, wrong rollback = r, waiting = w per window. Credibility: fine for decision theory (only ratios matter), but reviewers cannot check the numbers against reality and it hides the exchange rates. Best combined with a table that states each term in bad requests or minutes.

### Inferences
- Choosing (a) as primary and (b) as reporting layer makes harm checkable against real SLO practice; waiting and false-alarm costs become the only free exchange rates, and they can be expressed as a price in bad requests per delayed 5-minute window.
- The current constants imply "1 minute of full outage = about $2,800" under a plausible engineer-attention reading; this is a defensible magnitude relative to the cited $5,600/min and could be presented as a consistency check, with the explicit caveat that the sources are weak.

### Gaps
- Did not retrieve the primary Gartner, ITIC and Ponemon documents; figures come from secondary summaries.
- Not verified: whether the SRE Workbook text uses the phrase "bad requests" for latency (the Google Cloud blog supports the threshold-ratio framing).

## Latency SLOs: what is a "bad" request, and +5% / +100% under log-normal

### Takeaway
In SLO practice a slow request is bad if it exceeds a fixed threshold; Apdex splits into satisfied (<= T), tolerating (T to 4T) and frustrated (> 4T or an error). With log-normal latency (sigma = 1) and a threshold at the healthy p99, a +5% median shift adds about 0.14 percentage points of bad requests and a +100% shift adds about 4.1 points, so latency doubling is roughly as harmful per request as the 5% error bug.

### Cited Findings
- Latency SLI = fraction of requests faster than a threshold; Google advises against targeting mean latency. — [Google Cloud blog](https://cloud.google.com/blog/products/gcp/building-good-slos-cre-life-lessons/)
- Apdex: Satisfied <= T; Tolerating > T and <= 4T; Frustrated > 4T (New Relic also counts server errors as frustrated). Score = (satisfied + tolerating/2) / total. — [New Relic Apdex docs](https://docs.newrelic.com/docs/apm/new-relic-apm/apdex/apdex-measure-user-satisfaction/) (I did not read the Apdex Alliance's own specification)

### Calculation (shown)
Log-normal latency L = m * exp(sigma Z), sigma = 1. A median shift by factor f moves ln L by ln f. Threshold at healthy quantile q: z_q = Phi^-1(q). Fraction over threshold after the shift = 1 - Phi(z_q - ln f). Assumes the shift is a pure scale change with sigma unchanged, and that the "+5% latency" means the median (and then the mean) rises 5%.

| Threshold (healthy quantile) | z_q | Baseline bad | +5% (ln 1.05 = 0.0488) | +100% (ln 2 = 0.6931) |
|---|---|---|---|---|
| p95 | 1.6449 | 5.00% | 5.52% (excess 0.52 pp) | 17.06% (excess 12.06 pp) |
| p99 | 2.3263 | 1.00% | 1.138% (excess 0.14 pp) | 5.12% (excess 4.12 pp) |
| p99.9 | 3.0902 | 0.10% | 0.118% (excess 0.018 pp) | 0.826% (excess 0.73 pp) |

Apdex with T = healthy p95 (sigma = 1): healthy satisfied 95.0%, tolerating 4.9%, score 0.974; +5%: 0.972; +100%: satisfied 82.9%, tolerating 16.1%, score 0.910. So Apdex drops 0.003 for +5% and 0.064 for +100%.

### Folding into bad requests
Per-request bad probability = P(error) + (1 - P(error)) x P(slow). Using the p99 threshold, extra bad fraction (over healthy): mild +0.14 pp slow plus 0.2 pp errors = 0.34 pp; critical 4.9 pp errors + about 4.1 pp slow = about 9 pp. Latency matters little for the mild bug and roughly doubles the harm of the critical one. If the slow fraction is excluded (as now), critical harm is understated by about half at p99, and by about 2.5x at p95.

### Inferences
- The threshold choice moves the answer a lot (excess for +100% is 12 pp at p95, 0.7 pp at p99.9); the SRE-defensible choice is the SLO's own latency threshold, which for a service that meets "99% under T" is the healthy p99 (an assumption about the service).
- The healthy baseline fraction (1%) is not harm caused by the release; only the excess counts.

### Gaps
- No source found for a canonical threshold-to-percentile rule; healthy p99 is a modelling choice.
- Real latency is heavier tailed than log-normal with sigma = 1 in many services; not checked here.

## Multi-objective and constrained formulations

### Takeaway
Yes: a constrained POMDP (minimise delay or cost subject to a harm bound) or a Pareto frontier over (speed, harm) removes the need for one exchange rate between harm and time, at the price of a bound or a frontier to justify. A Lagrange multiplier recovers the scalar problem, so the frontier is the same family of policies as a sweep over the exchange rate, which is what the project's Pareto sweep already does.

### Cited Findings
- Isom, Meyn and Braatz (AAAI 2008) give piecewise-linear dynamic programming for constrained POMDPs; their example is quickest change detection, minimising detection delay under a false-alarm constraint, which is structurally the canary problem. Pruning needs a mixed-integer LP instead of an LP. — [AAAI 2008 paper](https://cdn.aaai.org/AAAI/2008/AAAI08-046.pdf)
- Undurti and How (ICRA 2010, pp. 3966-3973) propose an online constrained-POMDP algorithm guaranteeing constraint feasibility, tested on an example. — [MIT DSpace record](https://dspace.mit.edu/handle/1721.1/65564)
- Jamgochian, Corso, Kochenderfer give online planning for constrained POMDPs with continuous spaces via dual ascent (Lagrangian). — [arXiv 2212.12154](https://arxiv.org/pdf/2212.12154)
- Altman, Constrained Markov Decision Processes (1999): minimise one cost subject to bounds on others, Lagrangian approach and dual LP; optimal policies may need to be randomized. — [publisher listing](https://www.routledge.com/Constrained-Markov-Decision-Processes/Altman/p/book/9781315140223); [Altman 1998 paper](https://econpapers.repec.org/RePEc:spr:mathme:v:48:y:1998:i:3:p:387-417)

### Inferences
- A constrained version fits the canary problem: "minimise expected minutes to ship subject to expected harm <= B bad requests per release (or <= x% of a monthly budget)". B can come from an SLO budget policy, which gives it SRE credibility. Sweeping B gives the Pareto plot already planned.
- Randomised optimal policies in CMDPs would be an awkward result for a deployable gate; the Lagrangian sweep with deterministic policies is a simpler practical substitute (inference).

### Gaps
- Did not find a published canary or release-gating POMDP that uses a constrained formulation; no direct precedent located.
- The Undurti and How and Isom papers were not read beyond abstracts and summaries.

## Cost of delay as the basis for waiting cost

### Takeaway
Waiting should be priced as cost of delay (value lost per unit time a feature is not live), which is in $/time and is integrated over the delay; DORA lead time gives the measured quantity. For a class project the per-window waiting cost is best derived from the value of shipping a healthy release spread over a typical lead time, then swept.

### Cited Findings
- Cost of delay has units $/time; delay cost is its integral over the delay. Reinertsen (Principles of Product Development Flow, 2009) calls it a key to evaluating queues, batch size and variability; secondary sources say usually delay cost rises about linearly with queue size, and that managers' intuitive estimates can differ by 50:1. — [Wikipedia, Cost of delay](https://wikipedia.com/wiki/Cost_of_delay); [Scrum.org summary](https://www.scrum.org/node/106834) (secondary; not checked against the book)
- DORA lead time for changes is the commit-to-production time; it is the measured waiting that a canary's holds and rollbacks lengthen. — [Dynatrace](https://www.dynatrace.com/knowledge-base/doras-four-keys/)

### Inferences
- Simple derivation: if shipping a healthy release is worth V (e.g. 0.25 units = 4,410 bad-request equivalents) and the feature's value accrues over a horizon of H windows, cost of delay per window is about V / H. With H = 1 week of 5-minute windows (2,016), V/H = 2.2 bad-request equivalents per window; the project's 0.001/window (17.6 bad requests) is about 8 times larger, which corresponds to H of about 250 windows (about 21 hours) of value, i.e. it treats a release as worth only about a day of delay. This is a way to check the current number, using my own assumption of H.
- A rollback that is wrong costs the delay until re-release plus re-deploy effort, which can be expressed in the same windows (e.g. -0.03 = 30 windows = 2.5 hours of cost of delay at 0.001/window); this equivalence is arithmetic, not a sourced estimate.

### Gaps
- No empirical source found for the typical cost of delay of a single service release; Reinertsen's value is organisation-specific.
- Reinertsen's book itself not accessed.
