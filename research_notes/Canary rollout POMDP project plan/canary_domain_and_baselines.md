# Canary rollout domain knowledge, tool decision rules, baselines and related literature

Research date: 2026-11-11. Source-quality labels used below: **[P]** primary (official docs, the paper itself, the vendor's own postmortem), **[S]** secondary (summary, press, vendor blog about someone else's data). "Fetched" means the page was read during this research; anything not confirmed against a source is in a Gaps list, not in Cited Findings. Tool documentation was read in November 2026 and reflects current versions; book and paper dates are given so older material can be judged.

## 1. What do the Google SRE book and SRE Workbook say about canary process design?

### Takeaway
Google's guidance is qualitative on size and duration (no recommended percentage or bake time) but explicit on three modelling-relevant points: user impact is proportional to canary traffic share times failure rate; canary vs. simultaneous control beats before/after; and a few SLI-style metrics beat many. The error budget is the formal bridge between release velocity and reliability, and the Workbook's multi-window burn-rate table gives ready-made numeric thresholds.

### Cited Findings

**SRE book (Beyer et al., 2016)**
- "SRE has found that roughly 70% of outages are due to changes in a live system." The three automation practices listed are progressive rollouts, quickly and accurately detecting problems, and rolling back safely. [P] — [SRE book, Introduction](https://sre.google/sre-book/introduction/)
- "The error budget is one minus the availability target"; "100% is the wrong reliability target for basically everything." [P] — [SRE book, Introduction](https://sre.google/sre-book/introduction/)
- Motivation for Error Budgets: product development is "largely evaluated on product velocity" while SRE is "evaluated based upon reliability of a service"; canary duration and size is listed as one of the typical tensions ("How long do we wait, and how big is the canary?"). Decisions should not "be driven by politics, fear, or hope"; "Hope is not a strategy." [P] — [SRE book ch. 3, Embracing Risk](https://sre.google/sre-book/embracing-risk/)
- Error-budget control loop: "As long as the uptime measured is above the SLO... new releases can be pushed"; if the budget is spent, "releases are temporarily halted"; subtler controls include "slowing down releases or rolling them back when the SLO-violation error budget is close to being used up." [P] — [SRE book ch. 3](https://sre.google/sre-book/embracing-risk/)
- Numbers in the chapter: 99.99% availability allows 52.56 minutes of downtime per year; 2.5M requests/day at 99.99% allows 250 errors/day; a 0.0002% failure against a 0.001% quarterly budget spends 20% of the budget; the availability target is "both a minimum and a maximum." [P] — [SRE book ch. 3](https://sre.google/sre-book/embracing-risk/)
- Cost/benefit example: moving from 99.9% to 99.99% is worth 0.09% of revenue, i.e. $900 on $1M; the extra nine is justified only if it costs less than that. [P] — [SRE book ch. 3](https://sre.google/sre-book/embracing-risk/)

**SRE Workbook, "Canarying Releases" (2018)**
- Definition: "We define canarying as a partial and time-limited deployment of a change in a service and its evaluation"; it is "effectively an A/B testing process" with a canary and a control population. [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- Worked example: a bad release fails 20% of requests; with a 5% canary "we serve 20% errors for 5% of traffic, resulting in a 1% overall error rate." Stated principle: "impact on the budget is directly proportional to the amount of traffic exposed to defects." [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- No recommended percentage or duration is given. Duration is tied to release cadence ("If you deploy continuously (for example, 20 times in a day), your canary duration must be significantly shorter"); the only illustrative duration is a 30-minute canary. Performance defects often appear only under heavy load, so time of day matters. [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- Metrics: "Select the top few metrics to use in canary evaluations (perhaps no more than a dozen)"; start from SLIs; HTTP return codes and latency are the best signals for a frontend; CPU is weaker and noisier; metrics must be attributable to the canary. [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- Before/after is called risky: "Because time is one of the biggest sources of change in observed metrics, it is difficult to assess degradation of performance with before/after evaluation." Side-by-side canary vs. control is preferred, and absolute measures (SLOs) should be used alongside the relative comparison. [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- Concurrency: "We strongly advise running only one canary deployment at a time"; overlapping canaries increase "the risk of signal contamination." [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- Gradual canaries: use clear signals (crashes, request failures) in a small first stage and less direct metrics in a larger later stage. The goal is to "detect bad release candidates with high confidence, and identify good releases without false positives." [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)

**SRE Workbook, "Alerting on SLOs" (2018)**
- Recommended starting parameters (Table 5-8, 99.9% SLO, 30-day budget): page at burn rate 14.4 over 1 h (short window 5 min), which is 2% of the budget; page at burn rate 6 over 6 h (short window 30 min), 5% of budget; ticket at burn rate 1 over 3 days (short window 6 h), 10% of budget. [P] — [SRE Workbook ch. 5](https://sre.google/workbook/alerting-on-slos/)
- Example rule: `(rate1h > 14.4*0.001 and rate5m > 14.4*0.001) or (rate6h > 6*0.001 and rate30m > 6*0.001)` pages. [P] — [SRE Workbook ch. 5](https://sre.google/workbook/alerting-on-slos/)
- Alert quality is judged on precision ("proportion of events detected that were significant"), recall ("proportion of significant events detected"), detection time and reset time. [P] — [SRE Workbook ch. 5](https://sre.google/workbook/alerting-on-slos/)

**SRE Workbook, Appendix C (postmortem analysis, 2010–2017)**
- Top outage triggers: binary push 37%, configuration push 31%, user behaviour change 9%, processing pipeline 6%, service provider change 5%, performance decay 5%, capacity management 5%, hardware 2%. [P] — [SRE Workbook, Appendix C](https://sre.google/workbook/postmortem-analysis/)

**Google Canary Analysis Service (Davidovič and Beyer, ACM Queue Jan–Feb 2018; CACM 61(5), 2018)**
- CAS "evaluates hundreds of thousands of production changes every day at Google." It is a passive observer; the rollout tool sets up the canary, asks for a verdict, and rolls forward or back. [P] — [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf)
- CAS answers "Is the canary meaningfully worse?" by A/B comparison to a control population and "is not trying to establish absolute health." The verdict is PASS, FAIL or NONE (infrastructure unavailable); it deliberately returns no confidence score or p-value. If any check in any trial fails, the evaluation fails. [P] — [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf)
- "In practice, at least five minutes of data are required." Tests include Student's t-test (e.g. significance 0.05, null "metric didn't increase by more than 5 percent") and heuristics that mimic a human comparing two graphs. [P] — [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf)
- Lessons: "Good health metrics are surprisingly rare"; suitable metrics "are stable when healthy, and they drastically change when unhealthy"; SLO-tied metrics are best, and CAS scales service-wide SLOs to the canary size; "Even if a canary of a single component misbehaves in the extreme, its impact on a service's overall SLO can be small." [P] — [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf)
- Known issues: purely relative comparisons behave "extremely poorly if the provided time series value is typically zero"; users have "disregarded a canary failure and pushed a broken release"; before/after and simultaneous tests behave very differently. Impact was estimated by near-miss analysis: CAS "has likely prevented hundreds of postmortem-worthy outages." [P] — [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf)

### Inferences
- The Workbook's proportionality statement directly justifies a per-step cost of the form `cost ∝ canary_fraction × fault_severity` and an observation signal whose service-level strength grows with stage. The proposal's "fault signal amplified at higher canary percentages" matches Google's own framing.
- Burn-rate arithmetic is consistent: budget consumed = burn rate × window / SLO period, e.g. 14.4 × 1 h / 720 h = 2%, 6 × 6 / 720 = 5%, 1 × 72 / 720 = 10%.
- 37% + 31% = 68% of Google outage triggers were pushes, consistent with the "roughly 70%" line in the SRE book.
- Citing the Workbook's Canarying chapter and CAS would strengthen the proposal more than the "Motivation for Error Budgets" section alone, which only names the canary size/duration tension.

### Gaps
- The SRE book chapters "Release Engineering" and "Service Level Objectives" and the Workbook chapter "Implementing SLOs" were not fetched; no claims are made from them.
- Google publishes no canonical stage percentages or bake times in these sources.

## 2. How do major tools decide promote / hold / rollback, in implementable detail?

### Takeaway
Tools split into three families: time-only schedules (CodeDeploy canary/linear, Argo pause steps), per-interval static thresholds with a failure counter (Flagger, Argo AnalysisTemplates, CloudWatch-alarm rollback), and statistical canary-vs-baseline judges (Kayenta, Google CAS, LaunchDarkly, Netflix sequential tests). None of them maintains a belief over release health or plans ahead; "hold" exists only as "check failed but counter not yet exhausted" or "inconclusive, wait for a human."

### Cited Findings

**Kayenta / Spinnaker Automated Canary Analysis (Netflix and Google, open-sourced April 2018)**
- Canary receives "a small subset of production traffic, for example 1%"; the baseline is "a newly deployed instance that has the same code and configuration as production"; "Typically three instances are created each for baseline and canary." The judge "returns an aggregate score from 0 to 100." Netflix expected "thousands of canary judgments per day." [P] — [Google Cloud blog, Introducing Kayenta (2018)](https://cloud.google.com/blog/products/gcp/introducing-kayenta-an-open-automated-canary-analysis-tool-from-google-and-netflix)
- NetflixACAJudge steps: (1) NaN handling (`remove` by default, or `replace` with 0); (2) optional outlier removal using Tukey fences with `outlierFactor` 3.0, widened to the 1st/99th percentiles; (3) per-metric Mann-Whitney U test with hard-coded 98% confidence and tolerance 0.25 × |Hodges-Lehmann estimate|; a metric is High or Low when the confidence interval lies entirely outside the tolerance band and direction permits, otherwise Pass. [P] — [Spinnaker docs, How canary judgment works](https://spinnaker.io/docs/guides/user/canary/judge/)
- Scoring: group score = Pass count / (Pass + High + Low + NodataFail) × 100; summary score = weighted average of group scores. Automatic score 0 if a `critical` metric fails or if 50% or more of metrics have no data. Score ≥ pass threshold is Pass, ≥ marginal threshold is Marginal, otherwise Fail (inclusive). [P] — [Spinnaker docs, How canary judgment works](https://spinnaker.io/docs/guides/user/canary/judge/)
- Recommended starting values: marginal 75, pass 95, lifetime 3 hours, interval 60 minutes (3 runs), no warm-up; each metric needs at least 50 time-series points per run; below marginal the canary fails immediately, and the final run must reach the pass threshold. Compare against a fresh baseline, never against production. Use latency, errors and saturation. [P] — [Spinnaker docs, canary best practices](https://spinnaker.io/docs/guides/user/canary/best-practices/)

**Argo Rollouts**
- Canary strategy is an ordered list of steps. Docs example: `setWeight: 10`, `pause: {duration: 1h}`, `setWeight: 20`, `pause: {}`; a pause without duration waits indefinitely for manual `promote`. [P] — [Argo Rollouts, Canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/)
- Background-analysis example: weights 20 → 40 → 60 → 80 with 10-minute pauses; metric `interval: 5m`, `successCondition: result[0] >= 0.95`, `failureLimit: 3`; analysis starts at step 2. [P] — [Argo Rollouts, Analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)
- `failureLimit` defaults to 0 (no failed measurement tolerated; -1 disables). `consecutiveSuccessLimit` (v1.8+) defaults to 0 (disabled). Outcomes: Successful continues; Failed aborts and sets canary weight to zero; Inconclusive pauses the rollout until a human resumes or aborts. [P] — [Argo Rollouts, Analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)

**Flagger (drives Istio, Linkerd, App Mesh, NGINX and others)**
- Analysis fields: `interval` (default 60s), `threshold` ("max number of failed metric checks before rollback"), `maxWeight`, `stepWeight`, or an explicit `stepWeights` list. Podinfo example: interval 1m, threshold 10, maxWeight 50, stepWeight 5. [P] — [Flagger, How it works](https://docs.flagger.app/usage/how-it-works)
- Built-in checks in the example: `request-success-rate` with `thresholdRange.min: 99` and `request-duration` with `thresholdRange.max: 500`, both over 1m. [P] — [Flagger, How it works](https://docs.flagger.app/usage/how-it-works)
- Timing: minimum time to promote = `interval × (maxWeight / stepWeight)`; time to rollback = `interval × threshold`. With interval 1m, maxWeight 50, stepWeight 2 a clean run takes 25 minutes. Non-linear example: `stepWeights: [1, 2, 10, 80]`. [P] — [Flagger, Deployment strategies](https://docs.flagger.app/usage/deployment-strategies)
- Loop: each interval, check metrics; on failure "halt advancement" and increment the failed-checks counter; when the counter reaches the threshold, route all traffic to primary, scale canary to zero, mark failed. Blue/green variant: `iterations: 10`, `threshold: 2`. [P] — [Flagger, Deployment strategies](https://docs.flagger.app/usage/deployment-strategies)

**AWS CodeDeploy**
- Predefined Lambda configs: Canary10Percent5Minutes / 10Minutes / 15Minutes / 30Minutes (10% first, remaining 90% after the wait); Linear10PercentEvery1Minute / 2 / 3 / 10 Minutes; AllAtOnce. ECS: ECSCanary10Percent5Minutes, ECSCanary10Percent15Minutes, ECSLinear10PercentEvery1Minutes, ECSLinear10PercentEvery3Minutes, ECSAllAtOnce. EC2: OneAtATime (default), HalfAtATime, AllAtOnce. [P] — [CodeDeploy deployment configurations](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html)
- Automatic rollback fires "when a deployment fails or when a monitoring threshold you specify is met"; a rollback is a new deployment of the last known good revision. [P] — [CodeDeploy rollback docs](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html)

**Amazon internal practice (Clare Liguori, Builders' Library, 2020)**
- One-box stage: "the one box serves at most ten percent of overall requests." Rolling batches replace "at most 33 percent of the service's boxes in that Region." [P] — [Automating safe, hands-off deployments](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments)
- Bake time: "at least one hour after each one-box stage", "at least 12 hours after the first regional wave", "at least two to four hours after each of the rest of the regional waves"; bake also waits for a minimum number of data points (example: at least 100 requests to an API). A change reaches all Regions "in about four or five business days." [P] — [Automating safe, hands-off deployments](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments)
- Waves grow: one low-traffic Region, one high-traffic Region, then 3 Regions, up to 12, then the rest. Rollback triggers are high-severity alarms on fault rate, P50/P90/P99 latency, CPU, memory, disk, log errors and health checks; one-box stages have their own scoped alarms because a small traffic share may not trip the service-wide alarm. [P] — [Automating safe, hands-off deployments](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments)

**Microsoft / Azure**
- Azure Safe Deployment Practices phases: integration, canary regions, pilot, then broad rollout by region pair and one availability zone at a time; mandatory bake times between stages (durations not published); rollout continues "only as long as no negative signals surface"; exceptions for emergencies are "very rare." [P] — [Azure blog, Advancing safe deployment practices (Feb 2020)](https://azure.microsoft.com/en-us/blog/advancing-safe-deployment-practices/)
- Azure DevOps tier model: Tier 0 internal users, Tier 1 small data centre, Tier 2 medium/large data centre with public accounts, Tier 3 large internal accounts and Europe, Tier 4 everyone. "In general, a 24-hour day should be enough time for most scenarios to expose latent bugs", and it should include a peak-usage period. [P] — [Microsoft Learn, Safe deployment practices (2022, updated 2026)](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices)

**Google Cloud Deploy**
- Canary phases are user-defined percentages plus a final `stable` phase (e.g. 25, 50, 75 produce `canary-25`, `canary-50`, `canary-75`, `stable`). Advancing is manual unless an automation rule or an `analysis` stanza is attached. No default percentages or waits are documented. [P] — [Cloud Deploy canary strategy](https://docs.cloud.google.com/deploy/docs/deployment-strategies/canary)

**LaunchDarkly guarded rollouts (feature-flag level)**
- Traffic to the new variation is increased over a default or custom schedule; no single step may exceed 50%. A regression is "a statistically significant negative impact on a monitored metric", detected by sequential testing on the absolute difference between variations; LaunchDarkly switched to frequentist sequential testing in January 2026 (previously a Bayesian model). Automatic rollback is optional per metric; sample-ratio mismatch or too few contexts also trigger rollback. [P] — [LaunchDarkly, Creating guarded rollouts](https://launchdarkly.com/docs/home/releases/creating-guarded-rollouts); [Managing guarded rollouts](https://launchdarkly.com/docs/home/releases/managing-guarded-rollouts); [Regression detection](https://launchdarkly.com/docs/home/releases/regression-detection)

**Meta Configerator / Gatekeeper (Tang et al., SOSP 2015)**
- Config canary runs in phases, e.g. 20 servers, then a full cluster of thousands; each phase has target servers, health metrics and pass/fail predicates (example: click-through rate not more than x% lower than servers on the old config); the canary takes about 10 minutes. Gatekeeper example ramp: employees 1% → 10% → 100%, then 5% of one region, then global 1% → 10% → 100%. [S] — [the morning paper summary of "Holistic Configuration Management at Facebook"](https://blog.acolyer.org/2015/10/16/holistic-configuration-management-at-facebook/)

**Uber staged rollout (Zhao, Liu, Deb, 2019)**
- Template ramp of 1%, 5%, 20%, 50%, 100% over five daily stages, with control groups of equal size to the treatment group. [P] — [arXiv:1905.10493](https://arxiv.org/abs/1905.10493)

**Cloudflare**
- Software releases pass through DOG (employees only), PIG (a small subset of non-paying customer traffic), three Canary PoPs, then global; the process "can take hours or days to complete." [P] — [Cloudflare, outage of July 2, 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/)

### Inferences
- The proposal's stage set {1, 5, 10, 25, 50, 100} is close to documented practice: Kayenta's 1% example, Uber's 1/5/20/50/100, Flagger's `[1, 2, 10, 80]`, Amazon's "at most ten percent" one-box, CodeDeploy's 10% canary, Argo's 10/20 and 20/40/60/80 examples.
- Real time scales differ by three orders of magnitude: 1-minute intervals (Flagger, CodeDeploy), 5–60 minute analysis intervals (Argo, Kayenta), and 1–24 hour bakes (Amazon, Azure). A simulation step should be stated explicitly, e.g. "one step = one analysis interval of 1–5 minutes."
- With three metrics in one Kayenta group, the score can only be 0, 33, 67 or 100, so a single High/Low metric (67 < 75) fails the canary under default thresholds.
- Google CAS's refusal to return a confidence score is the opposite design choice to a POMDP belief state; that contrast is a useful framing for the write-up.

### Gaps
- The Netflix Tech Blog post on Kayenta (2018) returned HTTP 403 and was not read; Kayenta details come from Spinnaker docs and the Google Cloud launch post.
- Flagger docs fetched do not state whether the failed-checks counter resets after a successful check (cumulative vs. consecutive), nor what happens when a metric returns no data. Check the Flagger source or FAQ before describing the baseline as "k consecutive failures."
- Argo docs fetched do not state whether the run fails when failures reach `failureLimit` or exceed it; my recollection is "exceed", but this was not confirmed. `inconclusiveLimit` and `consecutiveErrorLimit` were not documented on the page read.
- Istio and Linkerd traffic-shifting docs were not fetched (they provide the weight mechanism; Flagger/Argo provide the decision rule). Azure bake durations between SDP phases are unpublished. LaunchDarkly's default stage schedule was not found. The original Configerator paper was not read directly.

## 3. Which static threshold heuristics are the most defensible baselines?

### Takeaway
Seven baselines map one-to-one onto documented tools and cover the range from "no analysis" to sequential statistics: fixed-time promotion, Flagger-style threshold with failure counter, Argo-style success condition with failure limit and inconclusive hold, alarm-plus-bake (Amazon), Kayenta-style Mann-Whitney score, SLO burn-rate rule, and SPRT/mSPRT. Beating only the first two would be a weak result; the Kayenta-style and sequential-test baselines are the credible bar.

### Cited Findings
Parameters below are the documented values; adaptations to the project's stage set are in Inferences.

- **B0 Fixed-schedule promotion (time-only).** CodeDeploy `Canary10Percent5Minutes` (10%, wait 5 minutes, then 100%) and `Linear10PercentEvery1Minute`; Argo `setWeight`/`pause{duration}` steps without analysis. — [CodeDeploy configs](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html); [Argo Rollouts canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/)
- **B1 Static threshold with failed-check counter (Flagger).** Every `interval` (1m): if success rate ≥ 99% and request duration ≤ 500, advance by `stepWeight`; otherwise do not advance and increment the counter; rollback when the counter reaches `threshold` (10 in the canary example, 2 in the blue/green example). — [Flagger how it works](https://docs.flagger.app/usage/how-it-works); [Flagger deployment strategies](https://docs.flagger.app/usage/deployment-strategies)
- **B2 Success condition with failure limit and inconclusive hold (Argo).** Measure every 5m; success if `result >= 0.95`; abort after the `failureLimit` (3 in the example, 0 by default) is violated; Inconclusive pauses the rollout. — [Argo Rollouts analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)
- **B3 Alarm plus bake time with minimum sample (Amazon).** Promote only after a fixed bake (≥ 1 hour for one-box) during which no high-severity alarm on fault rate, latency percentiles or CPU fired and a minimum request count (e.g. 100) was observed; any alarm triggers rollback. — [Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments)
- **B4 Statistical canary-vs-baseline score (Kayenta).** Per metric, Mann-Whitney U at 98% confidence with tolerance 0.25; score = percentage of Pass metrics; fail below 75, pass at 95 or above on the final run; 3 runs of 60 minutes, at least 50 points per metric. — [Spinnaker judge](https://spinnaker.io/docs/guides/user/canary/judge/); [Spinnaker best practices](https://spinnaker.io/docs/guides/user/canary/best-practices/)
- **B5 SLO burn-rate rule.** Act when burn rate > 14.4 on both 1 h and 5 min windows, or > 6 on both 6 h and 30 min windows; burn rate 1 over 3 days is ticket-level. — [SRE Workbook ch. 5](https://sre.google/workbook/alerting-on-slos/)
- **B6 Sequential test (SPRT / mSPRT).** Wald's SPRT: accumulate log-likelihood ratio S; continue while a < S < b with a ≈ log(β/(1−α)), b ≈ log((1−β)/α). [S] — [Wikipedia, Sequential probability ratio test (citing Wald 1945)](https://en.wikipedia.org/wiki/Sequential_probability_ratio_test). Uber's staged rollout uses an mSPRT with a normal mixing prior at the 95% level and compares time-based, power-based and risk-based ramp schedules. [P] — [arXiv:1905.10493](https://arxiv.org/abs/1905.10493). Netflix uses anytime-valid tests with sequential p-value thresholds of 0.01–0.05. [P] — [Lindon et al., arXiv:2205.14762](https://arxiv.org/abs/2205.14762)
- Why naive repeated testing is not a fair baseline: testing after every observation at α = 0.05 on identical distributions gave 64/100 false positives for Kolmogorov-Smirnov and 57/100 for Mann-Whitney, against 0 for the sequential test. [P] — [Lindon et al., arXiv:2205.14762](https://arxiv.org/html/2205.14762v2)

### Inferences
Suggested concrete instantiations on the project's stages {1, 5, 10, 25, 50, 100} with one step = one analysis interval. These are my adaptations, not published configurations.
- **B0**: progress every k steps (k ∈ {1, 5}); never roll back. Lower bound on safety, upper bound on speed.
- **B1**: canary error rate ≤ 1% and latency ≤ fixed limit → progress; else hold and count; rollback at 10 failed checks (also try 2 and 5). Because the threshold is absolute and stage-independent, it should be weak at 1% where the sample is small.
- **B2**: success ratio ≥ 0.95 → progress after n clean measurements; more than 3 failures → rollback; anything else → hold.
- **B3**: hold for a fixed bake of T steps per stage, longer at early stages (Amazon bakes early waves longer); rollback on any alarm; require a minimum request count before a stage can pass.
- **B4**: keep a sliding window of canary and baseline samples per metric, run Mann-Whitney, map score < 75 → rollback, score ≥ 95 → progress, in between → hold.
- **B5**: compute burn rate from canary-attributable errors against the service SLO, scaled by canary share; rollback above 14.4, hold between 1 and 14.4, progress below 1. Rescale windows to simulation steps.
- **B6**: SPRT of healthy vs. regression error rates with α = 0.05, β = 0.2; upper boundary → rollback, lower boundary → progress to next stage and restart the test.
- A reasonable non-industry reference point is a myopic belief-threshold policy (exact Bayes filter, rollback when P(bad) exceeds a tuned threshold); it separates the value of belief tracking from the value of lookahead. B6 is close to this already, since an SPRT statistic is a monotone function of the posterior odds.
- Fairness: tune each baseline's parameters on the same simulator (grid search over thresholds and bake times) and report the best-tuned version as well as the documented defaults; otherwise the comparison can be dismissed as beating a strawman.

### Gaps
- No public source gives measured false-rollback or missed-regression rates for Flagger, Argo or Kayenta defaults, so there is no external benchmark for baseline performance.
- Whether Flagger's counter is cumulative or consecutive is unconfirmed (see section 2 Gaps).

## 4. How are change-induced incidents characterised quantitatively (priors, detection and recovery times, costs)?

### Takeaway
Roughly two-thirds to 70% of outages are change-triggered (Google), and DORA puts the share of deployments needing immediate remediation at about 5% for elite teams and up to 40% for low performers; those give a defensible prior of 5–20% for "not healthy." Published downtime costs span $100k to $1M+ per significant outage, with tail events in the billions, which supports a reward function in which progressing a critical bug to 100% dwarfs delay costs by several orders of magnitude.

### Cited Findings
- "Roughly 70% of outages are due to changes in a live system." [P] — [SRE book, Introduction (2016)](https://sre.google/sre-book/introduction/)
- Binary push 37% and configuration push 31% of outage triggers across thousands of Google postmortems, 2010–2017. [P] — [SRE Workbook, Appendix C](https://sre.google/workbook/postmortem-analysis/)
- At Azure, apart from small but common hardware failures, change is the primary cause of service reliability issues. [P] — [Azure blog (2020)](https://azure.microsoft.com/en-us/blog/advancing-safe-deployment-practices/)
- DORA definitions (page updated January 2026): change fail rate is the share of deployments needing immediate intervention such as a rollback or hotfix; failed deployment recovery time is the time to recover from such a deployment; deployment rework rate is the share of deployments that are unplanned and caused by a production incident. [P] — [DORA, software delivery metrics](https://dora.dev/guides/dora-metrics-four-keys/)
- DORA 2024 clusters as reported by a secondary source: Elite 5% change failure rate, recovery under an hour; High 20%, under a day; Medium 10%, under a day; Low 40%, one week to one month. The medium cluster having a lower failure rate than the high cluster is a noted anomaly; elite is under 20% of organisations. [S] — [Octopus, 2024 DevOps performance clusters](https://octopus.com/blog/2024-devops-performance-clusters); primary report (too large to fetch): [2024 DORA report PDF](https://services.google.com/fh/files/misc/2024_final_dora_report.pdf)
- DORA 2025 was renamed "State of AI-assisted Software Development", dropped the low/medium/high/elite clusters in favour of archetypes, and reports AI adoption associated with increased delivery instability. [S] — [RedMonk review of DORA 2025](https://redmonk.com/rstephens/2025/12/18/dora2025/)
- Gandalf at Azure, over 18+ months: 92.4% precision and 100% recall on data-plane rollouts, 94.9% precision and 99.8% recall on control-plane rollouts in deciding whether to stop a rollout. [P] — [Li et al., NSDI 2020](https://www.usenix.org/conference/nsdi20/presentation/li)
- Detection and mitigation times from postmortems: Cloudflare July 2019, first page 3 minutes after deploy, global kill at 25 minutes, 27 minutes of outage; Google Cloud June 2025, root cause within 10 minutes, rollback complete within 40 minutes, up to about 2 h 40 min in the worst region; Cloudflare November 2025, first automated detection about 11 minutes after onset, main impact resolved after about 3 hours; CrowdStrike July 2024, bad content live from 04:09 to 05:27 UTC (78 minutes). [P] — [Cloudflare 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/); [Google Cloud incident ow5i3PPK96RduMcb1SsW](https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW); [Cloudflare Nov 2025](https://blog.cloudflare.com/18-november-2025-outage/); [CrowdStrike preliminary PIR](https://www.crowdstrike.com/en-us/blog/falcon-content-update-preliminary-post-incident-report/)
- Netflix canary case studies: a PlayDelay regression flagged after about 65 seconds and a drop in successful play starts after about 11 seconds with sequential tests; the authors estimate more than 30 minutes for a fixed-sample approach. [P] — [Lindon et al., KDD 2022](https://arxiv.org/html/2205.14762v2)
- Cost of outages: 54% of respondents said their most recent significant outage cost more than $100,000 and 20% more than $1 million (2025 report); 57% and one in five in the 2026 report. [S, press coverage of the report] — [Uptime Institute Annual Outage Analysis 2025](https://intelligence.uptimeinstitute.com/resource/annual-outage-analysis-2025); [Uptime 2026 press release](https://www.businesswire.com/news/home/20260513289344/en/Uptime-Announces-Annual-Outage-Analysis-Report-2026)
- CrowdStrike July 2024: about 8.5 million Windows devices affected (Microsoft figure, via press); Parametrix estimated $5.4 billion direct loss for Fortune 500 companies excluding Microsoft, with only 10–20% insured. [S] — [Cybersecurity Dive](https://www.cybersecuritydive.com/news/crowdstrike-cost-fortune-500-losses-cyber-insurance/722396/); [SecurityWeek](https://www.securityweek.com/97-of-devices-disrupted-by-crowdstrike-restored-as-insurer-estimates-billions-in-losses/)
- Google uses "a $10M postmortem" as its illustrative unit when valuing canary-analysis features. [P] — [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf)
- Error-budget scale: 99.99% availability is 52.56 minutes per year. [P] — [SRE book ch. 3](https://sre.google/sre-book/embracing-risk/)

### Inferences
- Prior over hidden health: DORA change failure rate is the closest public proxy for P(release is not healthy). A prior of P(healthy) ≈ 0.80–0.95 covers elite to high performers; 0.60 represents a low performer. Sensitivity analysis over this range is more defensible than a single value.
- The split between "regression" and "critical bug" is not published anywhere I found. A defensible assumption is that most bad releases are regressions and a small minority are critical (e.g. 4:1), stated as an assumption and varied.
- A 99.9% SLO over 30 days gives 43.2 minutes of full-outage budget (0.001 × 43,200 min). Expressing penalties in "error-budget minutes" makes the reward function legible to SREs: one step at stage c with failure fraction f burns c × f × step_length minutes.
- Asymmetry for reward design: a false rollback costs one redeploy cycle plus engineer time (DORA elite lead time is under a day), while a missed critical bug at 100% costs minutes to hours of outage (25–190 minutes in the postmortems above). Ratios of 10:1 to 1000:1 between "promoted critical bug" and "one step of delay" are consistent with these figures.
- Recovery is not instantaneous: postmortems show 25–40 minutes from detection to mitigation even with kill switches, so rollback from a high stage should still incur several steps of exposure cost.

### Gaps
- Exact DORA 2023 tier values (I recall Elite 5%, High 10%, Medium 15%, Low 64%) were not confirmed against the primary report; the 2024 values come from a secondary source because the primary PDF exceeded the fetch size limit. Verify both at dora.dev before citing.
- DORA 2025 does not publish tier thresholds; no per-archetype change failure rates were retrieved.
- ITIC's "over $300,000 per hour for 90% of enterprises" figure appeared only in secondary search summaries and was not traced to ITIC; treat as unverified. The widely quoted Gartner "$5,600 per minute" figure was not searched and is dated (2014).
- No public data gives the distribution of fault severity conditional on a bad release, the fraction of bad releases caught at each canary stage, or false-rollback rates in production.

## 5. What do published postmortems imply about hidden-state dynamics and observation noise?

### Takeaway
The large public incidents were mostly not failures of canary judgement but of canary coverage: the change bypassed staging (Cloudflare 2019, CrowdStrike 2024), was dormant until triggered by later data (Google Cloud 2025), or manifested intermittently (Cloudflare 2025). For the model this means health is plausibly static per release, but its manifestation can be load-, time- or trigger-dependent, and telemetry can be ambiguous enough that experts misattribute it.

### Cited Findings
- **Cloudflare, 2 July 2019.** A WAF rule with a catastrophically backtracking regex was deployed globally in one step because "The SOP for a rule change specifically allows it to be pushed globally"; CPU went to nearly 100% worldwide within minutes; an engineer reported "we had lost 80% of our traffic"; outage 27 minutes. Remediation: staged rollouts for rules "in the same manner used for other software at Cloudflare." [P] — [Cloudflare postmortem](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/)
- **CrowdStrike, 19 July 2024.** Rapid Response Content (configuration, not code) was released to all hosts at once after "a bug in the Content Validator" let a bad template instance pass; sensor code by contrast goes through staged rollout. Commitment: "Implement a staggered deployment strategy for Rapid Response Content", starting with a canary. [P] — [CrowdStrike preliminary PIR](https://www.crowdstrike.com/en-us/blog/falcon-content-update-preliminary-post-incident-report/); full RCA: [Channel File 291 RCA summary PDF](https://crowdstrike.com/wp-content/uploads/2024/08/Executive-Summary_Root-Cause-Analysis_Channel-File-291.pdf)
- **Google Cloud, 12 June 2025.** A Service Control change shipped on 29 May through region-by-region rollout, but "the code path that failed was never exercised during this rollout due to needing a policy change that would trigger the code"; two weeks later a policy with blank fields "was replicated globally within seconds" and crashed the binary in every region. The change "did not have appropriate error handling nor was it feature flag protected." [P] — [Google Cloud incident report](https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW)
- **Cloudflare, 18 November 2025.** A database permission change doubled a Bot Management feature file that is regenerated every five minutes and pushed to all machines; because the generating cluster was being updated gradually, each cycle produced either a good or a bad file, so the network alternated between failing and recovering until "every ClickHouse node was generating the bad configuration file." The team "wrongly suspected" a hyper-scale DDoS attack; a coincidental status-page outage reinforced that belief. [P] — [Cloudflare postmortem](https://blog.cloudflare.com/18-november-2025-outage/)
- **Meta, 4 October 2021.** A routine maintenance command disconnected the backbone; "a bug in that audit tool prevented it from properly stopping the command"; loss of DNS "broke many of the internal tools we'd normally use to investigate and resolve outages." Not a canary failure; relevant as an example of safety checks failing and of rollback being slower than assumed. [P] — [Meta engineering, outage details](https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/)
- Weak signal at low percentage: Amazon notes a one-box may not trip the service-wide alarm and needs alarms scoped to the box; Google notes a badly misbehaving single-component canary can have a small effect on the service SLO. [P] — [Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments); [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf)
- Slow or load-dependent manifestation: "Some issues may take hours or longer to start showing symptoms"; bake time should include a peak-usage period. Azure bake times exist to expose a change to the full range of load. [P] — [Microsoft Learn SDP](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices); [Azure blog](https://azure.microsoft.com/en-us/blog/advancing-safe-deployment-practices/)
- Operators override automation: Google reports incidents where users "disregarded a canary failure and pushed a broken release." [P] — [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf)

### Inferences
- Three fault-manifestation types are supported by evidence and are easy to simulate: (a) immediate and proportional to traffic share (Cloudflare 2019 CPU exhaustion); (b) latent, appearing after a delay or only at peak load (Azure bake-time rationale, Workbook time-of-day remark); (c) trigger-dependent and dormant through the whole rollout (Google 2025). Type (c) is undetectable by any canary policy and should be acknowledged as out of scope rather than modelled.
- Intermittent manifestation (Cloudflare 2025) argues for a noisy, non-deterministic emission even in the "critical" state, i.e. some steps look healthy.
- Misattribution to an external cause (DDoS) is direct evidence that confounders belong in the observation model, not only Gaussian noise.
- The two biggest incidents came from skipping staged rollout for "configuration" changes. An honest limitation statement: the POMDP optimises decisions within a canary process and says nothing about changes that bypass it.

### Gaps
- No public postmortem was found that documents a canary that ran, saw a weak signal at 1–5%, and promoted anyway with numbers attached; the "signal too weak at low percentage" case is supported by practitioner statements (Amazon, Google CAS) rather than a quantified incident.
- No quantified public example of a slow-burn regression such as a memory leak passing canary was retrieved.

## 6. What academic or industrial research formalises rollout decisions, and how does this project differ?

### Takeaway
I found MDP/RL treatments of staged rollout and a strong sequential-testing literature, but no published POMDP formulation of the canary progress/hold/rollback decision with hidden release health; the closest works either ignore partial observability (Pritchard et al.) or treat detection as a stopping test without planning over stages (Uber, Netflix). That absence is based on a handful of searches, so it should be claimed as "to our knowledge."

### Cited Findings

**Closest: sequential decision models of rollout**
- Pritchard, Nagaraju, Fiondella (2022), "Automating Staged Rollout with Reinforcement Learning", arXiv:2204.02189. Non-stationary MDP with states Dev, intermediate rollout stages and Ops; actions are stage-transition timings; reward is a weighted sum of delivery time and downtime (downtime per failure = exposed fraction × MTTR); Q-learning with UCB; evaluated on the SYS1 defect dataset (136 defects); results described as preliminary. Hidden defects are not formalised as partial observability. [P] — [arXiv:2204.02189](https://arxiv.org/abs/2204.02189)
- Zhao, Liu, Deb (Uber, 2019), "Safely and Quickly Deploying New Features with a Staged Rollout Framework Using Sequential Test and Adaptive Experimental Design", arXiv:1905.10493. mSPRT monitoring plus time-, power- and risk-based ramp schedules; the risk-based rule bounds P(N_trt·δ ≤ −C | data) ≤ R with R = 0.1 and caps exposure at 50%. Simulation results (200 runs): false positive rate 0.01–0.04, power 0.975–0.985, mean time to detection 52–63 h, mean time to full rollout 47–61 h. Future work names reinforcement learning over an MDP. [P] — [arXiv:1905.10493](https://arxiv.org/abs/1905.10493)
- "Autonomous Continuous Delivery Pipelines: Leveraging Reinforcement Learning for Adaptive Canary Deployments in Large-Scale Microservices" (ResearchGate listing): MDP with PPO and SLO-based reward, claims 35% fewer SLO violations than static-threshold canaries in simulation. Authors, venue and peer-review status could not be verified (page returned 403); treat as low-confidence. [S] — [ResearchGate](https://www.researchgate.net/publication/412843433_Autonomous_Continuous_Delivery_Pipelines_Leveraging_Reinforcement_Learning_for_Adaptive_Canary_Deployments_in_Large-Scale_Microservices)
- "Retrain, Alert, or Rollback? A Three-Response Decision Framework for Production ML Under Concept Drift" (arXiv:2611.02251, November 2026): a policy choosing continue/retrain/alert/rollback for ML models under drift, with a two-stage canary gate. Known only from a search snippet; adjacent (ML model drift, not service rollout). [S] — [arXiv:2611.02251](https://arxiv.org/html/2611.02251)

**Statistical canary analysis and sequential testing**
- Davidovič and Beyer (2018), "Canary Analysis Service", ACM Queue 16(1) / CACM 61(5):54–62. Centralised PASS/FAIL judge with auto-configured tests; no sequential decision model. [P] — [PDF](https://sre.google/static/pdf/canary_analysis.pdf); [ACM Queue](https://queue.acm.org/detail.cfm?id=3194655)
- Lindon, Sanden, Shirikian (Netflix, KDD 2022), "Rapid Regression Detection in Software Deployments through Sequential Testing". Anytime-valid tests of stochastic order and equality in distribution built on confidence sequences; continuous monitoring with controlled false-detection probability; assumes stationary inter-event times and suggests a sequential multinomial test under time-inhomogeneity. [P] — [arXiv:2205.14762](https://arxiv.org/abs/2205.14762)
- Johari, Koomen, Pekelis, Walsh (2022), "Always Valid Inference: Continuous Monitoring of A/B Tests", Operations Research 70(3):1806–1821. Always-valid p-values via mSPRT; deployed at Optimizely. [P] — [arXiv:1512.04922](https://arxiv.org/abs/1512.04922)
- Tarvo et al. (ISSTA 2015), "CanaryAdvisor: a statistical-based tool for canary testing (demo)". Statistical comparison of canary and baseline; the abort decision is left to a human. [S] — [DOI 10.1145/2771783.2784770 via Unpaywall](https://unpaywall.org/10.1145%2F2771783.2784770)

**Industrial deployment-safety systems**
- Li et al. (NSDI 2020), "Gandalf: An Intelligent, End-To-End Analytics Service for Safe Deployment in Large-Scale Cloud Infrastructure". Correlates fault signals with concurrent rollouts (spatial and temporal), ranks the likely culprit and makes a go/no-go decision. [P] — [USENIX NSDI '20](https://www.usenix.org/conference/nsdi20/presentation/li)
- Tang et al. (SOSP 2015), "Holistic Configuration Management at Facebook". Config canary phases with pass/fail predicates. [S] — [the morning paper summary](https://blog.acolyer.org/2015/10/16/holistic-configuration-management-at-facebook/)
- Savor et al. (ICSE Companion 2016), "Continuous Deployment at Facebook and OANDA", pp. 21–30. Empirical description of continuous deployment practice. [P] — [paper PDF](https://www.eecg.toronto.edu/~stumm/Papers/Savor-ICSE16.pdf)
- Schermann, Schöni, Leitner, Gall (Middleware 2016), "Bifrost: Supporting Continuous Deployment with Automated Enactment of Multi-Phase Live Testing Strategies". Title and venue confirmed only; contents not read. [S] — [slides by the group](https://speakerdeck.com/xleitix/practices-and-obstacles-to-conducting-experiments-in-production)

**Structural analogues**
- Monahan (1982), "A Survey of Partially Observable Markov Decision Processes: Theory, Models, and Algorithms", Management Science 28(1):1–16; covers quality control, machine maintenance and optimal stopping. [P] — [RePEc record](https://econpapers.repec.org/RePEc:inm:ormnsc:v:28:y:1982:i:1:p:1-16)
- Smallwood and Sondik (1973), "The Optimal Control of Partially Observable Markov Processes over a Finite Horizon", Operations Research 21(5):1071–1088; illustrated with a machine-maintenance example. [P] — [RePEc record](https://econpapers.repec.org/RePEc:inm:oropre:v:21:y:1973:i:5:p:1071-1088)
- van Oosterom, Maillart, Kharoufeh (2017), "Optimal maintenance policies for a safety-critical system and its deteriorating sensor", Naval Research Logistics: the optimal policy is a threshold on the probability of the out-of-control state. [S, search snippet] — [DOI 10.1002/nav.21763](https://zendy.io/title/10.1002/nav.21763)
- Quickest change detection: Shiryaev's Bayesian procedure when a prior on the change point exists, CUSUM otherwise; the trade-off is detection delay vs. false-alarm rate. — [Veeravalli and Banerjee, Quickest Change Detection, arXiv:1210.5552](https://arxiv.org/abs/1210.5552); [Xie, Zou, Xie, Veeravalli (2021), arXiv:2104.04186](https://arxiv.org/abs/2104.04186)

### Inferences
- Positioning statement supported by the above: prior work either (i) tests for a regression at a fixed exposure and leaves the stage schedule fixed or heuristic (Kayenta, CAS, Netflix), (ii) adapts the schedule with myopic risk bounds (Uber), or (iii) learns stage timing without modelling hidden health (Pritchard et al.). The project's contribution is to couple belief over hidden health with the exposure decision, where the action also controls information gain (higher stage, stronger signal, higher cost).
- The explore/exploit structure is the same as in POMDP inspection/maintenance: "progress" is a costly, more informative inspection. Threshold-in-belief structure results from that literature suggest checking whether the solved policy is a set of stage-dependent belief thresholds; if so, it is directly comparable to, and explainable as, a tuned SPRT.
- With static hidden health and i.i.d. observations per stage, the problem per stage reduces to sequential hypothesis testing, for which SPRT is optimal for two simple hypotheses. The POMDP can therefore only beat a well-tuned SPRT baseline through cross-stage planning, three-way state, asymmetric costs or stage-dependent observation quality. The report should say this explicitly to avoid over-claiming.
- Uber's Table III/IV format (false positive rate, power, time to detection, time to full rollout) is a ready template for the results table.

### Gaps
- No POMDP formulation of canary rollout was found, but the search was limited (two web searches, no Google Scholar or ACM DL access). A targeted Scholar search for "partially observable" with "canary" / "staged rollout" / "progressive delivery" is still needed before claiming novelty.
- No paper applying CUSUM/Shiryaev specifically to release monitoring was found. No bandit-based progressive delivery paper was retrieved. Meta's Kraken (load testing) and LinkedIn/Uber automated-rollback papers were not searched in depth.
- A ResearchGate item titled "Application of Observability Data to Improve Automated Software Testing Decisions" reportedly uses a POMDP for defect prioritisation with a canary mode; only a search snippet was seen: [ResearchGate](https://www.researchgate.net/publication/415363685_Application_of_Observability_Data_to_Improve_Automated_Software_Testing_Decisions).
- The Netflix blog post "Sequential A/B testing keeps the world streaming" returned 403; the KDD paper was used instead.

## 7. How should the hidden state, its dynamics and the stage-dependent cost be modelled realistically?

### Takeaway
A static per-release health state is the standard implicit assumption and is defensible; realism comes from the observation and cost models: impact and service-level signal scale linearly with canary share, sample size (hence statistical power) scales with canary traffic, and confounders (time-of-day, concurrent rollouts, unrelated faults) add correlated noise that side-by-side control comparison only partly removes.

### Cited Findings
- Impact scales linearly with exposure: "impact on the budget is directly proportional to the amount of traffic exposed to defects" (20% failures × 5% canary = 1% overall). [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- Downtime modelled as exposed fraction × MTTR per failure in the only MDP paper found. [P] — [Pritchard et al., arXiv:2204.02189](https://arxiv.org/abs/2204.02189)
- Signal dilution at small stages: service-wide alarms may not fire for a one-box, so Amazon adds box-scoped metrics; Google scales SLOs to canary size. [P] — [Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments); [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf)
- Sample-size requirements: at least 50 points per metric per Kayenta run; at least 5 minutes of data for CAS; e.g. at least 100 requests before an Amazon bake completes; LaunchDarkly rolls back if a minimum number of contexts is not reached. [P] — [Spinnaker best practices](https://spinnaker.io/docs/guides/user/canary/best-practices/); [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf); [Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments); [LaunchDarkly](https://launchdarkly.com/docs/home/releases/creating-guarded-rollouts)
- mSPRT sample size scales as variance / δ², so smaller effects or smaller samples need proportionally longer observation. [P] — [Zhao et al., arXiv:1905.10493](https://arxiv.org/abs/1905.10493)
- Time as confounder: "time is one of the biggest sources of change in observed metrics"; performance defects often appear only under heavy load. [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- Concurrent changes: one canary at a time is advised because of "signal contamination"; Amazon's team-wide alarms roll back all of a team's in-flight deployments in a Region; Gandalf exists to attribute fault signals among many simultaneous rollouts. [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/); [Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments); [Gandalf NSDI '20](https://www.usenix.org/conference/nsdi20/presentation/li)
- Unequal canary/control sizes can produce Simpson's paradox; Uber uses equal-sized control groups. Kayenta requires a same-size, same-age baseline rather than comparing to production. [P] — [Zhao et al., arXiv:1905.10493](https://arxiv.org/abs/1905.10493); [Spinnaker best practices](https://spinnaker.io/docs/guides/user/canary/best-practices/)
- Metric quality: good health metrics "are stable when healthy, and they drastically change when unhealthy"; CPU is noisier than error codes and latency; relative comparisons break when the baseline value is typically zero. [P] — [CAS article PDF](https://sre.google/static/pdf/canary_analysis.pdf); [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- Latent manifestation: issues can take hours to show; 24 hours including a peak period is suggested. [P] — [Microsoft Learn SDP](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices)
- Rollback is not free or instantaneous: CodeDeploy rollback is a new deployment; Amazon uses faster 33% batches for rollback; Argo returns traffic immediately only if the stable set is kept at full scale. [P] — [CodeDeploy rollback](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html); [Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments); [Argo Rollouts canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/)

### Inferences
- **Hidden state**: keep h ∈ {healthy, regression, critical} fixed for the episode (the artefact does not change during a rollout). Dynamics then sit only in stage c. This makes the problem a "static-parameter" POMDP, i.e. Bayesian sequential testing with controlled exposure.
- **Optional realism extension**: a latent-fault variant in which a bad release manifests only after a random delay or above a load level. This can be expressed as h ∈ {healthy, bad-dormant, bad-active} with a one-way dormant → active transition whose probability rises with stage or elapsed time. It is the minimal way to make "hold" (bake) valuable in its own right, which matches why industry bakes.
- **Observation model**: two defensible options. (a) Service-level telemetry: mean shift proportional to c × severity plus noise independent of c, which gives the "amplified at higher stage" property directly. (b) Canary-vs-control telemetry: mean shift equal to severity regardless of c, but noise variance proportional to 1/(c × traffic), since the canary sample grows with c. Both make higher stages more informative; (b) is closer to how Kayenta/CAS actually measure. Stating which is used matters for credibility.
- **Confounders as noise structure**: add a small probability of an unrelated incident (hardware fault, dependency degradation, parallel rollout) that raises errors in both canary and control; a diurnal load factor that scales latency and CPU; and heavier-tailed noise on CPU than on 5xx. With side-by-side comparison, common-mode confounders largely cancel, so their realistic effect is to inflate variance and occasionally produce false alarms rather than bias.
- **Per-step cost**: cost_t = c × severity(h) × step_length (error-budget minutes or failed requests), plus a small per-step delay cost while c < 100%, plus a fixed rollback cost; a terminal reward for reaching 100% healthy; and a large terminal penalty for reaching 100% with a critical bug, including several steps of residual exposure for detection and rollback.
- **Stage semantics**: tools only move forward or abort; none steps back down a stage. Keeping actions as {progress, hold, rollback} with rollback absorbing matches practice.

### Gaps
- No public dataset gives per-stage telemetry distributions for healthy vs. bad releases; emission parameters will have to be assumed and justified by sensitivity analysis.
- No source quantifies how often unrelated incidents coincide with a canary, so the confounder rate is a free parameter.
- Whether real faults are typically proportional to traffic share or all-or-nothing per host was not quantified in any source read.

## 8. What vocabulary and metrics should the evaluation report for SRE credibility?

### Takeaway
Report detection quality in the terms SREs and the cited papers already use (precision/recall or false-rollback and missed-regression rates, detection delay), delivery speed (time to full rollout for healthy releases), and user impact in error-budget units; add DORA's change failure rate and recovery time as the bridge to industry benchmarks.

### Cited Findings
- Alerting quality dimensions: precision, recall, detection time, reset time. [P] — [SRE Workbook ch. 5](https://sre.google/workbook/alerting-on-slos/)
- Gandalf reports precision and recall of stop decisions (92.4% / 100% data plane; 94.9% / 99.8% control plane). [P] — [NSDI '20](https://www.usenix.org/conference/nsdi20/presentation/li)
- Uber reports, per ramp policy: A/A false positive rate, A/B power, average time to detection, average time to full rollout, and frequency of exceeding the loss tolerance. [P] — [arXiv:1905.10493](https://arxiv.org/abs/1905.10493)
- Netflix reports false-detection probability under continuous monitoring and time to detection in seconds. [P] — [arXiv:2205.14762](https://arxiv.org/html/2205.14762v2)
- Pritchard et al. report the Pareto front of delivery time vs. downtime. [P] — [arXiv:2204.02189](https://arxiv.org/abs/2204.02189)
- DORA terms: change fail rate, failed deployment recovery time, deployment rework rate, change lead time, deployment frequency. [P] — [DORA metrics guide](https://dora.dev/guides/dora-metrics-four-keys/)
- Error-budget consumption as the unit of user impact; burn rate as budget consumed relative to the SLO period. [P] — [SRE book ch. 3](https://sre.google/sre-book/embracing-risk/); [SRE Workbook ch. 5](https://sre.google/workbook/alerting-on-slos/)
- Canary goal statement: "detect bad release candidates with high confidence, and identify good releases without false positives." [P] — [SRE Workbook ch. 16](https://sre.google/workbook/canarying-releases/)
- Practitioner terms for exposure control: "blast radius", "bake time", "one-box", "waves", "progressive exposure", "rings/tiers". [P] — [Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments); [Microsoft Learn SDP](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices)

### Inferences
Recommended evaluation table, one row per policy, split by true health state:
- **False rollback rate**: P(rollback | healthy). Equivalent to 1 − precision of rollback decisions once the prior is applied.
- **Missed-regression / escape rate**: P(reach 100% | regression) and P(reach 100% | critical), reported separately; the complement is recall.
- **Detection delay**: steps from rollout start to rollback for bad releases, and the stage at which rollback happened (maximum blast radius reached).
- **Time to full rollout**: steps to 100% for healthy releases (median and 95th percentile), the velocity cost of caution.
- **User impact**: cumulative c × severity × time, expressed as error-budget minutes or percentage of a 30-day 99.9% budget burned per release, plus peak exposure percentage.
- **SLO violation rate**: fraction of episodes exceeding a fixed per-release budget.
- **Mean discounted return**, with confidence intervals over many seeds, as the DMU-course metric.
- A speed-vs-safety Pareto plot (time to full rollout against impact) with each baseline swept over its parameters shows whether the POMDP policy dominates or merely sits at a different operating point; this is the most persuasive single figure for practitioners.
- Report robustness to model mis-specification: evaluate the policy on a simulator whose prior, severity or noise differs from the one it was solved for, since practitioners will ask what happens when the model is wrong.

### Gaps
- There is no standard industry benchmark suite or dataset for canary decision policies, so results cannot be compared with published numbers beyond the qualitative ranges above.
- "User-impact-minutes" is not a term defined in the sources read; "error budget burned" and "blast radius" are the sourced equivalents.
