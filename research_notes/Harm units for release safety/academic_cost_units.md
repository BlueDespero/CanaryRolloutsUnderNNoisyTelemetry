# Harm and cost units for bad releases: academic survey

Research limits: only a handful of hosts were reachable (arxiv.org/abs pages, web search). Full-text PDFs (USENIX Gandalf, arXiv PDFs, ar5iv) could not be read, so exact formulas from papers are mostly NOT verified. Anything not quoted below is in Gaps. Domains that failed to resolve: www.usenix.org, ar5iv.labs.arxiv.org, ar5iv.arxiv.org (would need allowing in the session network settings). The arXiv PDF 1905.10493 downloaded as binary and was unreadable.

## 1. What do deployment-safety papers call and measure the cost of a bad release?

### Takeaway
No source found defines a single established "harm unit". Each paper picks its own: customer-VM downtime/blast radius (Gandalf), a pre-set budget of cumulative treatment effect (Li et al. 2023), time-to-deliver versus downtime as two competing objectives (Pritchard 2022). "Exposure" (share of users x time) is the common underlying idea, but I found no paper that defines it as a formula.

### Cited Findings
- Gandalf (Li et al., NSDI 2020, Microsoft Azure) is an end-to-end analytics service that assesses rollout impact and stops bad rollouts; the paper reports 92.4% precision / 100% recall (data plane) and 94.9% / 99.8% (control plane), and says it limits "the blast radius of customer VM downtime" caused by unsafe rollouts, moving Azure toward its 99.999% availability objective. The cost is therefore expressed as customer VM downtime / blast radius, not a normalised score. [USENIX](https://www.usenix.org/conference/nsdi20/presentation/li); summary via [Azure blog](https://azure.microsoft.com/blog/advancing-safe-deployment-with-aiops-introducing-gandalf/) and [Acolyer](https://blog.acolyer.org/2020/02/28/microsoft-gandalf/)
- Gandalf deployment policy: rollout does not continue to the next region without a green-light decision (a gate, not a reward). Claim that it halved deployment time is from a secondary summary only. [Azure blog](https://azure.microsoft.com/blog/advancing-safe-deployment-with-aiops-introducing-gandalf/)
- Zhao, Liu, Deb (Uber), "Safely and Quickly Deploying New Features with a Staged Rollout Framework Using Sequential Test and Adaptive Experimental Design", arXiv:1905.10493, 2019 (no journal ref on arXiv; the Uber blog lists ICCIA 2018, so the "KDD 2019" attribution in the task is NOT confirmed). Monitoring uses an SPRT variant; ramp-up has time-based, power-based and Bayesian risk-based schedules. [arXiv](https://arxiv.org/abs/1905.10493); [Uber blog](https://www.uber.com/blog/research/safely-and-quickly-deploying-new-features-with-a-staged-rollout-framework-using-sequential-test-and-adaptive-experimental-design)
- Pritchard, Nagaraju, Fiondella, "Automating Staged Rollout with Reinforcement Learning", arXiv 2022 (no peer-reviewed venue listed). Multi-objective RL balancing time to deliver features against downtime from latent defects; two separate objectives, no explicit reward formula seen on the abstract page. [arXiv](https://arxiv.org/abs/2204.02189)
- Li, Mao, Bojinov, "Balancing Risk and Reward: An Automated Phased Release Strategy", arXiv:2305.09626, May 2023. Constrained batched bandit: the cost is a pre-specified experimental budget on the cumulative (unobserved) treatment effect; goal is to keep the probability of depleting the budget low while maximising ramp-up speed; slow launches of good features carry an opportunity cost. So harm is "cumulative treatment effect summed over exposed units" with a budget, and risk is a probability of ruin, not a reward. [arXiv](https://arxiv.org/abs/2305.09626)
- Lindon, Sanden, Shirikian (Netflix), "Rapid Regression Detection in Software Deployments through Sequential Testing", KDD 2022, arXiv:2205.14762. Anytime-valid sequential tests of stochastic order / equality in distribution, controlling false-detection rate; argues mean differences are too narrow a definition of regression. No harm unit; the cost is framed as detection speed under a false-detection constraint. [arXiv](https://arxiv.org/abs/2205.14762)
- "Safe Velocity: A Practical Guide to Software Deployment at Scale using Controlled Rollout" (Microsoft, ICSE-SEIP) exists and is the likeliest place for exposure-style definitions, but I did not read it. [MSR page](https://www.microsoft.com/en-us/research/publication/safe-velocity-a-practical-guide-to-software-deployment-at-scale-using-controlled-rollout/)
- Short-lived high-volume multi-armed A/B testing (arXiv:2312.15356) targets cumulative regret directly and notes prior controlled-rollout work focuses on estimator bias/variance rather than regret (search-result summary, not read). [arXiv](https://arxiv.org/pdf/2312.15356)

### Inferences
- The closest established quantities are "blast radius / customer downtime" (practice) and "cumulative treatment effect against a budget" (Li 2023). The project's outage-minutes (traffic share x excess error rate x time, normalised to full outage) is the same family: exposure-weighted degradation, in time units. It can be cited as a "downtime-equivalent" unit, consistent with Pritchard's "downtime" objective and Gandalf's VM-downtime, rather than as a literature-standard normalisation.
- Two-objective framing (speed versus downtime, Pritchard) supports reporting harm and delay on separate axes with a price sweep, as the project already does (Pareto plot).

### Gaps
- Exact formulas for risk-based ramp-up (Zhao), Gandalf's impact metric, Safe Velocity exposure definitions, Li 2023 cost function: PDFs not readable here.
- Meta SEV studies, Google Kayenta/CAS, LinkedIn, Netflix Kayenta scoring, "SafeDeploy": not searched/verified. Kayenta's score is a 0-100 judge-based pass/fail, from memory only, unsourced here.

## 2. Latency versus error regressions

### Takeaway
Nothing verified. Lindon et al. treat metrics as distributions (richer than the mean), which suggests per-metric tests rather than a merged unit.

### Cited Findings
- Lindon et al. argue means are too narrow; tests cover stochastic order and distributional equality, applied per metric. [arXiv](https://arxiv.org/abs/2205.14762)

### Inferences
- Defensible approach for the project: keep latency as a detection signal, and put only error-based (failed-request) harm in the reward, stating latency harm is excluded or converted by an explicit assumption.

### Gaps
- No source found that converts latency regressions into error-equivalent harm. Not found in this search.

## 3. Reward scaling in MDP/POMDP operations papers

### Takeaway
Operations POMDPs typically use money (expected lifetime cost), not normalised-to-worst = -1. I found no source for the "worst outcome = -1" convention.

### Cited Findings
- Morato, Papakonstantinou, Andriotis, Nielsen, Rigo, "Optimal Inspection and Maintenance Planning for Deteriorating Structural Components through Dynamic Bayesian Networks and Markov Decision Processes", Structural Safety 94, 2022, DOI 10.1016/j.strusafe.2021.102140. POMDP minimises total expected lifetime cost; DBN-derived dynamics. Reward values and any normalisation were not seen. [arXiv 2009.04547](https://arxiv.org/abs/2009.04547v1)

### Inferences
- Because rewards in such papers are in currency, the project's "outage-minutes" is a physical unit, which avoids arbitrary dollars; convert to a price per outage-minute and per waiting minute, and vary it, as done in the price sweeps.

### Gaps
- Reward tables, autoscaling MDPs, incident-response POMDPs: not retrieved.

## 4. Quickest change detection cost structure

### Takeaway
The standard Bayesian (Shiryaev) cost is delay cost c per unit time plus the false-alarm probability, which is the established normalisation: one price ratio, with false alarm worth 1.

### Cited Findings
- Shiryaev's Bayes risk is the false-alarm probability plus c times expected positive delay, c > 0: R = P(tau < change) + c E[(tau - change)^+] (stated in a search-result description of arXiv:2606.23962; Gapeev and Shiryaev, arXiv:1010.3430, describe the same with delay penalty applied only after the change). Under a geometric prior the optimal rule thresholds the posterior no-change probability. [arXiv 1010.3430](https://ar5iv.labs.arxiv.org/html/1010.3430); [Ford et al. 1903.03283](https://arxiv.org/pdf/1903.03283v1)
- Alternative constrained forms: minimise average detection delay subject to a false-alarm bound (Veeravalli and Banerjee, "Quickest Change Detection", arXiv:1210.5552); Lorden's minimax form is the non-Bayesian counterpart. [arXiv](https://arxiv.org/abs/1210.5552); [PMC5514354](https://pmc.ncbi.nlm.nih.gov/articles/PMC5514354)

### Inferences
- Mapping: false rollback = false alarm (cost 1), exposure-weighted bad-release minutes = delay (cost c per minute). Choosing the unit of false alarm (loss of a healthy release's value) as 1 and expressing harm as c x outage-minutes matches Shiryaev; the project's "critical bug 60 min = -1" is equivalent up to a rescale of c.
- Caveat: Shiryaev's cost is per unit of delay with a fixed rate of harm; the project's harm rate depends on traffic share, so delay is exposure-weighted (a weighted-delay extension).

### Gaps
- Exact equation text with section numbers not read (pages fetched only as abstracts; formula taken from search snippets, treat as unverified wording).
