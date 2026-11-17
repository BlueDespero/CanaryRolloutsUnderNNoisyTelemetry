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
| About 29% of Teams incidents were mitigated by rolling back a recent change (unverified attribution); rollback incidents resolve quickly | Teams | 2022 | SoCC '22 / talk summary https://asatarin.github.io/talks/2023-01-how-to-fight-incidents | Secondary |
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
