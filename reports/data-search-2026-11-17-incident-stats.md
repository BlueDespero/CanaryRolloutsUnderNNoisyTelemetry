# Production incident statistics for the prior and costs (search of 2026-11-17)

**Method and limits.** Web search worked. Direct page fetch worked only for the Microsoft Research page (Gandalf abstract); usenix.org, arxiv.org, sre.google, github.blog and slack.engineering do not resolve from this container. Most numbers below therefore come from search snippets that quote the primary source, and the quality column says so. Nothing here was read in the original paper unless stated. Numbers marked "unverified" must be checked in the source before they go in the paper. The model's assumptions are from `reports/Canary POMDP parameters and risks.md` (DORA elite 5% / high 20%, Meta "several hundred SEVs in 400K diffs", Teams 152 incidents with about 0.3 sev-0/1, SRE Workbook 20% defect, DORA elite recovery under 1 h) and are not repeated as new findings.

## Q1. Change failure rate (share of deployments that fail)

| Number | Context | Year | Source | Quality |
|---|---|---|---|---|
| **5.4% of deployments fail** | Meta's Conveyor, over 30,000 pipelines; 97% fully automated | 2023 | Grubic et al., OSDI '23, https://www.usenix.org/conference/osdi23/presentation/grubic | Primary (snippet; abstract-level) |
| 0.92% of finished deployments manually reverted or patched by developers | Same paper; read as "failures that health checks did not stop" | 2023 | same; a snippet reported it, a second search could not confirm it | Primary, unverified |
| Elite 5%; the 2024 medium cluster has a lower rate than the high cluster | DORA 2024 (high about 20%, medium about 10%, low about 40% as I recall; the snippets did not print these) | 2024 | https://services.google.com/fh/files/misc/2024_final_dora_report.pdf | Primary, tiers unverified |
| Elite 0-15%, others 16-30% (2021); low 46-60% (2019) | Older DORA definitions; tiers move every year | 2019, 2021 | https://dora.dev/publications/pdf/state-of-devops-2021.pdf | Secondary summaries |
| 2025 DORA reportedly dropped the four-tier classification | One redmonk-type summary | 2025 | https://redmonk.com/rstephens/2025/12/18/dora2025/ | Secondary, unverified |

## Q2. Severity mix of bad deploys

| Number | Context | Year | Source | Quality |
|---|---|---|---|---|
| About 40% of Teams incidents caused by code/config bugs; nearly 80% mitigated without a code or config fix; code fix 7.9%, config fix 13.2% | 152 high-severity Teams incidents | 2022 | Ghosh et al., SoCC '22, https://www.microsoft.com/en-us/research/wp-content/uploads/2022/09/3542929.3563482.pdf | Primary (snippet). Already cited for the 0.3 sev-0/1 share; these are new numbers |
| Meta SEV-causing diffs: code changes are "the plurality" of SEVs, config changes the next-largest class | Diff Risk Score post | 2025 | https://engineering.fb.com/2025/08/06/developer-tools/diff-risk-score-drs-ai-risk-aware-software-development-meta/ | Primary (snippet) |
| Gating the top 5% / 10% / 50% riskiest diffs would catch 18.7% / 27.9% / 84.6% of SEVs (baseline model) | Pre-merge risk prediction at Meta | 2024 | https://arxiv.org/pdf/2410.06351 | Primary (snippet). Shows bad releases are hard to spot beforehand |
| 70% of incidents with no monitors were tied to code changes | Teams study | 2022 | SoCC '22 as above | Primary (snippet), unverified wording |

I found no source giving a clean split "severe outage vs minor degradation among bad deploys" other than the Teams ratio already in the model.

## Q3. Detection (monitoring vs humans, time to detect, canary misses)

| Number | Context | Year | Source | Quality |
|---|---|---|---|---|
| **Gandalf: precision 92.4%, recall 100% (data plane); precision 94.87%, recall 99.84% (control plane).** 100% recall = no Sev0-2 outage caused by a bad rollout; 155 critical failures caught early in an 8-month window; two misses and two false alarms on control-plane rollouts | Azure safe deployment, in production over 18 months | 2020 | NSDI '20, https://www.microsoft.com/en-us/research/?p=594754 (abstract read directly); other numbers from a secondary summary | Primary (abstract), counts secondary |
| 17% of incidents lacked monitors or telemetry coverage, causing "significant detection delays"; time to detect code bugs and dependency failures is significantly higher than for other causes; for deployment errors detection took longer than mitigation | Teams | 2022 | SoCC '22 | Primary (snippet) |
| 14.3% of GenAI-cloud incidents are detected by humans and then reassigned | Microsoft GenAI services | 2025 | https://arxiv.org/pdf/2504.08865 | Primary (snippet); not canary specific |
| Slack target: automatic detect-and-remediate within 10 minutes | Deploy safety program | 2025 | https://slack.engineering/deploy-safety/ | Primary, via aggregators |
| A "73% of customer-facing incidents were change-triggered" claim | Slack | 2025 | same | **Unverified**: a re-search did not find 73% in any summary. Do not use |

No source gave the share of change incidents found by customers versus monitoring, nor a canary false-positive rate. Gandalf's precision (about 92-95%, so 5-8% of its alarms were false) is the only published false-alarm figure found. It is per alarm, not per healthy release.

## Q4. Mitigation, rollback time and error rate in real deploy outages

| Number | Context | Year | Source | Quality |
|---|---|---|---|---|
| **CORRECTED in round 2:** 29% is the share of *external fixes* that were rollbacks; rollback as a mitigation is 22.4% of all 152 Teams incidents (Fig. 2) | Teams | 2022 | SoCC '22 / talk summary https://asatarin.github.io/talks/2023-01-how-to-fight-incidents | Secondary |
| Rollback is 15.2% of mitigations in GenAI-cloud incidents | Microsoft | 2025 | https://arxiv.org/pdf/2504.08865 | Primary (snippet) |
| **Slack: customer impact hours fell about 90% (Feb-Apr 2024 peak to Jan 2025) after automatic rollbacks (Apr 2024)** | Deploy safety program | 2025 | https://slack.engineering/deploy-safety/ | Primary via aggregators (https://dev.to/techlogstack/slack-cut-deploy-related-customer-impact-by-90-in-eighteen-months-4h1e) |
| GitHub 2025: 13 Jan config/routing change, all Git operations unavailable about 50 min, reverted; 17 Jun routing policy to network devices, about 31 min, rolled back; 11 Aug UI-deploy config change, reverted; 17 Oct config change, mobile push down 70 min; 17 Nov misconfiguration, reverted; 15 Sep partial feature-flag deploy degraded Copilot | Availability reports | 2025 | https://github.blog/news-insights/company-news/github-availability-report-january-2025 and the monthly pages for June, August, September, November, December | Primary (snippet summaries) |

Durations of 30-70 minutes for config/deploy outages are consistent with the 60 minutes assumed. The snippets give no error rates, only "all Git operations unavailable" (a 100% failure for that service). Error rates of real outages stay at the SRE Workbook (20%) and Cloudflare 2019 (80%) values already cited.

## Q5. Canary practice numbers

| Number | Context | Year | Source | Quality |
|---|---|---|---|---|
| Kayenta needs at least 50 data points per metric for the statistics to be valid | Google/Waze canary lessons | 2018 | https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze | Primary (snippet) |
| Too many metrics gave too many false positives in a Spinnaker canary setup | LaunchDarkly blog | 2018 | https://launchdarkly.com/blog/performing-automated-canary-analysis-across-a-diverse-set-of-cloud-platforms-with-kayenta-and-spinnaker/ | Secondary, qualitative |
| Meta network-device rollouts halt automatically when over 5% of devices in a phase fail health checks | Phased rollout | 2024 | https://atscaleconference.com/?p=570247 | Primary (snippet) |
| Slack goal: catch problems before the change reaches 10% of the fleet | Deploy safety | 2025 | slack.engineering/deploy-safety | Via aggregators |

Typical stage lists (1/5/25/100) and bake times were not found with sources beyond Argo/Flagger/Kayenta docs already cited.

## Q6. GitHub monthly reports, deploy-caused incidents

Only the 2025 summaries above were reachable (7 of about 12 months named a config or deploy cause). I could not read the pages, so I cannot count incidents per month or total reported incidents, and "how it was caught" is not in the snippets. This question is left unfinished. Next step: allow github.blog and count by month.

## What this means for our parameters

| Parameter | Model | Finding | Verdict |
|---|---|---|---|
| P(bad) = 0.15 | between DORA 5% and 20% | Meta measured 5.4% of deployments failing, even with canary and health checks in place; DORA 2024 elite 5% | Confirms the range. **Meta suggests the prior sits at the low end** (about 5%). Keep 0.15 as main but make 0.05 a headline sweep point instead of "later" |
| Critical share (about 3 mild per critical) | q = 0.27 | Teams: roughly 8% of incidents needed a code fix and 13% a config fix; no new severity split found | No change; still low-evidence |
| 30% silent | 0.30 | Gandalf (recall 100% of Sev0-2) and Meta (0.92% manual reverts vs 5.4% failures) suggest the bulk of bad releases are caught by telemetry. Teams: 17% lacked monitors | Does not contradict, but nothing here supports 30% specifically. If the 0.92/5.4 reading is right, about 17% of failures were not stopped before finishing, so 17-30% is plausible. Keep, label as an assumption |
| Critical = 5% errors for 60 min | 0.05, 60 | GitHub 2025 config outages 31-70 min; DORA elite recovery under 1 h; Slack auto-rollback cut impact hours 90% | Duration confirms. For a system with automatic rollback, 10 minutes is the better "mitigated" value: add T_c = 10 min to the sweep |
| False rollback cost | 0.03 | No production number found | Unchanged |
| Canary false alarm rate | model's own | Gandalf: 5-8% of alarms false (precision 92-95%) | Cannot compare directly. Our false-alarm per window of 0.026-0.044 is the right order |

## Sources checked
Read: Gandalf abstract (microsoft.com/en-us/research/?p=594754). Snippets only: DORA 2019/2021/2024 pages and PDFs, Google SRE 70% outages-from-change line (secondary quotes only; the 75% variant has no primary source), Meta Conveyor and DRS, Meta "Making Deployments Safe" (arXiv 2608.20513, not read), Teams SoCC '22, Microsoft GenAI incidents, Slack deploy safety, Prime Video deployment-risk paper (arXiv 2607.06766; the 377 reports are known, the breakdown was not visible), GitHub availability reports 2025, Kayenta/Spinnaker blogs. Not reachable: usenix.org, arxiv.org, sre.google, github.blog, slack.engineering (hosts need allowing). Not found: Netflix, Google, Etsy, Shopify, LinkedIn, Uber published canary-failure or false-positive rates.


---
# Round 2 (2026-11-17): verification against the papers, gaps, IBM dataset

**Access.** arxiv.org and microsoft.com worked (via curl, then `pdftotext`; WebFetch still failed on arxiv). **usenix.org and www.usenix.org were still blocked (proxy 403) after a retry**, as were spiral.imperial.ac.uk, atscaleconference.com and blog.acolyer.org. So the Meta Conveyor (OSDI '23) and Gandalf (NSDI '20) papers could NOT be read in full. Papers read in full as text: Teams SoCC '22, GenAI incidents (arXiv 2504.08865), Meta DRS (2410.06351), Meta Service Health Checker (2608.20513), Prime Video (2607.06766), bank change incidents (2604.13462), IBM dataset (2411.09047). Local copies are in the scratchpad only.

## A. Verification of round 1 rows

| Round 1 claim | Status | Exact text and place |
|---|---|---|
| Conveyor: 5.4% of deployments fail | **Not verified** (usenix blocked). Two independent search summaries quote it; keep as "reported, unread" | OSDI '23, Grubic et al. |
| Conveyor: 0.92% manually reverted or patched | **Not verified**; one summary repeats it, the paper itself unread | same |
| Gandalf precision 92.4% / recall 100% (data plane), 94.87% / 99.84% (control plane) | **Verified from the abstract** (read in round 1, microsoft.com); the 155 and "two misses, two false alarms" counts remain secondary | NSDI '20 abstract |
| Teams: 17% lacked monitors or telemetry coverage | **Verified.** "Finding#7: ~17% of incidents either lacked monitors or telemetry coverage, both of which result in significant detection delays." Fig. 4 (detection failure, n=152): Not failed 52.0%, Unclear 11.8%, Monitor bug 10.5%, No monitors 8.6%, Telemetry coverage 8.6%, Cannot detect 4.6%, External effect 4.0% | SoCC '22 section 4, Fig. 4 |
| Teams: "about 40% caused by code/config bugs" | **Verified.** Fig. 1: Code bug 27.0%, Config bug 12.5% ("Finding#1: While 40% ...") | section 3.1 |
| Teams: nearly 80% mitigated without code/config fix; code fix 7.9%, config fix 13.2% | **Partly checked.** Rollback 22.4%, Infra change 21.1%, External fix 15.8% (Fig. 2). I did not re-read the 7.9% / 13.2% cells; drop them until checked | section 3.2, Fig. 2 |
| Teams: 29% rolled back | **Corrected.** 29% is "Among the external fixes, 29% of the cases, the partner team simply rolled back the recent changes". Rollback is 22.4% of all incidents. Within rollbacks: config change 24%, new build 41% (the rollback-of-code-change share was not read) | section 3.2 |
| Teams: 70% of no-monitor incidents are code bugs; 54% of poor-telemetry ones | **Verified.** "Finding#11: 70% of incidents with no monitors were root caused to code bugs"; "a significant 54% of incidents with poor telemetry coverage were also root caused to code bugs" | section 6 |
| Teams: 47% of config bugs mitigated by rollback vs 21% by a config fix | New, verified | section 6 |
| GenAI: rollback 15.2% of mitigations; 14.3% of human-detected incidents reassigned | **Verified** (Rollback 15.2%; the 14.3% is "GenAI incidents detected by humans that undergo reassignment"). New: humans detect 38.3% of GenAI incidents vs 13.7% of other Microsoft services; monitor false-alarm rate 11.0% (GenAI) vs 3.8% (other); 6.6% for human reports | arXiv 2504.08865, Table I, Fig. 4, section IV |
| DRS: 18.7% / 27.9% / 84.6% of SEVs at top 5/10/50% gated | **Verified** (abstract: "Our baseline regression model captures 18.7%, 27.9%, and 84.6%...") | arXiv 2410.06351 |
| Meta "5% network device halt rule" and "code changes are the plurality" | Not rechecked (blog/talk pages blocked) | |
| Slack 90% fewer impact hours; 73% claim | Slack blog unreadable (host blocked). 90% remains second-hand; the 73% is still unverified, do not use | |

## B. New numbers that fill the gaps

| Number | Meaning for us | Source (exact place) | Quality |
|---|---|---|---|
| **Fleet-wide health-check false-positive rate fell from 12.1% to 2.7% in one year.** Two engineers classified 500 random failures, confirming the rate "with a modest 0.5% underreporting bias" | Closest published figure to "canary false alarm rate": the share of health-check failures that were false positives, not per healthy release. Fits our per-window false alarms of 0.026-0.044 only loosely: that is per window, this is per alarm | Meta, "Making Deployments Safe at Meta: Health Checks for Continuous Change-Safety", arXiv 2608.20513, "Quantitative Impact" paragraph in the noise section | Primary, verified |
| Every code and config change at Meta passes SHC as a mandatory gate; production rollouts go through phases ("a small number of hosts first", e.g. a 1% canary, regional cohorts); a failure triggers automatic rollback | Confirms the staged-rollout structure and automatic rollback. No bake times or stage sizes given (Fig. 1 only has "Bake time" as a legend item) | same, sections II-III | Primary |
| About 5% of commits to production result in CoE-flagged (post-incident review) incidents; the labelled set has a 1:19 risky-to-safe ratio (149 vs 2,831 commits) | **Second direct per-change failure rate, close to Meta's 5.4%**. "approximately 5% of commits to production result in CoE-flagged incidents" | Prime Video, arXiv 2607.06766, dataset section | Primary, verified |
| About 2.4% (around 4k) of changes at a large bank identified as incident-inducing | A lower per-change rate in a regulated setting; release data only for 23.1% of changes | arXiv 2604.13462, section on data | Primary, verified |
| Google "roughly 70% of outages are due to changes in a live system" restated | Quoted by the bank paper; confirms the line, not a new measurement | arXiv 2604.13462 introduction | Secondary |
| Severity mix: none of these papers gives a clean "severe vs minor" share of bad deploys. Teams Fig. 1 gives root-cause shares for high-severity incidents only | Gap remains; keep q = 0.27 as an assumption | | |
| Share of change incidents found by customers vs monitors: Teams "Not failed" 52.0% means the monitor detected 52% of high-severity incidents without a detection failure; GenAI: humans 38.3%; other Microsoft services: humans 13.7% | Best available: 14-48% of incidents are found by humans, so monitoring misses a share of bad changes, and the silent share (0.30) is within that range | SoCC '22 Fig. 4; arXiv 2504.08865 Table I | Primary, verified, not restricted to deployments |

## C. IBM Cloud dataset (arXiv 2411.09047, Appendix B, Zenodo 14062900)

Telemetry of the IBM Cloud Console microservices, 4.5 months, about 3.2 x 10^9 requests (footnote 4), 39,365 five-minute intervals.

**Unpivoted file `unpivoted_data.parquet`: 413,241,248 rows, 9 columns:**
- `interval_start`: start of the 5-minute interval, Unix time. Intervals are aligned with astronomical time.
- `location`: 7 distinct values, the data centre ID (masked, e.g. datacenter1).
- `kind`: CLIENT or SERVER, "the communication type" (the caller side vs the receiving side of a call).
- `host`: 54 distinct host (component) IDs, masked (component5).
- `method`: 7 REST methods (GET, POST, ...).
- `statusCode`: 30 distinct HTTP response codes plus one non-HTTP code, **-1**. Table IV (pivoted columns): 2XX 52,288; 3XX 4,104; 4XX 32,680; 5XX 19,248; -1 (non-HTTP) 9,128. The paper does not define what a -1 means beyond "non-HTTP response status code".
- `endpoint`: 1001 distinct API endpoint IDs, masked.
- `aggregated_stats_name`: one of eight statistics of the **response time in ms**: minimum, maximum, median, average, count, standard deviation, skewness, kurtosis (Appendix A-B). `count` is the request count, used for the 3.2 x 10^9 total.
- `aggregated_stats_value`: the value of that statistic.

**Pivoted file `pivoted_data.parquet`:** 39,365 rows by 117,449 columns. Column name template: `{location}_{kind}_{host}_{method}_{statusCode}_{endpoint}_{aggregated_stats_name}`, example `datacenter1_CLIENT_component10_GET_200_endpoint865_count`. About 91% of cells are null (inactivity or low activity; e.g. a standard deviation needs at least two points). Raw data was filtered to roughly 200 records per minute per data centre, then aggregated; location, host and endpoint were masked.

**`anomaly_windows.csv`:** 25 anomalies. Columns: `number` (ID), `anomaly start`, `anomaly end` (ISO 8601), `anomaly source`: **1 = Issue Tracker, 2 = Instant Messenger, 3 = Test Log**. Counts: 3 Issue Tracker, 11 Test Log, 11 Instant Messenger (section III-D; the counts per code are therefore 1 = 3, 2 = 11, 3 = 11). Labelling: Issue Tracker = customer-impacting events with root-cause analysis; Test Log = alerts from failing synthetic UI tests or heartbeat loss, logged when failure thresholds were exceeded; Instant Messenger = IBM Ops chat, only incidents confirmed by Ops were kept. **Start time was set 20 minutes before the issue was reported** ("the typical delay between detection, initial triage, and the creation of a ticket"), end times come from recorded durations or human confirmation of resolution. Some anomalies persisted for hours on single data-centre instances after traffic was redirected to healthy instances, with little user impact.

**`location_downtime.csv`:** 93 events when a Console instance was removed from or added to rotation in a data centre. Columns `location` (data-centre ID), `downtime start`, `downtime end` (ISO 8601). A removal "does not always indicate an anomaly; it could be a planned event, such as routine hardware or software maintenance".

**Use for us:** the 25 anomaly windows are ops-labelled incidents, not labelled deployments, and 5XX is just 19,248 of 117k columns. It could give a real picture of 5XX counts over healthy time but not canary-vs-control.

## D. What changes in the parameter conclusions
- P(bad) = 0.15: two verified per-change rates (Prime Video about 5% of commits, bank 2.4% of changes) plus the unread Meta 5.4% all point to about 2-5%, below our 0.15. **Suggest making 0.05 the main prior or at least the headline sweep point.** These are rates of incident-causing changes, not of "any bad release", so 0.05-0.10 is the defensible range.
- Silent share 0.30: unchanged; humans found 14-48% of incidents, which brackets it.
- False alarms: Meta's 2.7% (after improvement; 12.1% before) of health-check failures is the only per-alarm figure; keep our per-window 0.026-0.044.
- Rollback is common (22.4% of Teams mitigations, 15.2% GenAI) and fast; mitigation-duration inputs remain the 60 min from round 1.
- Still open: Conveyor 5.4% / 0.92% and Gandalf details need usenix.org (blocked); GitHub per-month counts need github.blog; Slack needs slack.engineering.
