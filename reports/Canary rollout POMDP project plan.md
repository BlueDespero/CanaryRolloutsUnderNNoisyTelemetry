# Ship a threshold-beating canary POMDP in 23 days

> **Status 13 Nov 2026.** Iterations 0–2 are done, ahead of this schedule; iteration 3 follows `docs/plans/iteration-3.md`. Dropped since this report: AR(1) evaluation noise (the data shows lag-1 autocorrelation about 0.12), latent-onset faults (no data support; user decision), the per-stage grid-VI bound (FIB plus SARSOP's certified gap suffice). Every decision is logged in `docs/decisions.md`.

The project is feasible solo in the time left, but the order of work matters: the first graded deadline is the **1-page status update on Friday 13 November 2026 at 5pm Pacific, two days from today**. The **4-6 page paper is due Friday 4 December (23 days)** and **two 1-page peer reviews are due Friday 11 December (30 days)** ([AA228 schedule sheet](https://docs.google.com/spreadsheets/d/1ZvG0SdesUP1hs7TOZUa2ctn9lcbQE4sKsYcXoWXrJxI/edit?usp=sharing)). The paper is marked on a published 120-point rubric. Six of its ten quality criteria reward clarity, and none rewards novelty ([AA228 Final Project](https://aa228.stanford.edu/final-project/)). That means a small, well-justified model with an honest evaluation beats an ambitious but half-evaluated one. The method needs only Part IV of *Algorithms for Decision Making* (chapters 19-21, plus chapter 14 for evaluation), and the problem has a structure that makes it unusually tractable. The release's health never changes and the stage is fully observed, so the belief lives on a 3-point simplex per stage. That is small enough to solve with near-certified optimality. No public dataset contains real canary telemetry. The defensible route is to build the observation model from request exposure: Binomial or Negative-Binomial error counts and log-normal latency, with healthy noise fitted from public fault-injection data and fault effects set from a stated grid with sensitivity analysis. The strongest comparison is not against naive thresholds, which any Bayesian policy beats. It is against tuned versions of what Flagger, Argo, Kayenta and a sequential probability ratio test actually do. The project is implemented in **Python** (the student's choice). The model is explicit NumPy arrays. The prebuilt Windows SARSOP binary is the main solver. The Bayes filter, QMDP and FIB are written directly from the textbook, as baselines and bounds. Claude Code helps most with the simulator, tests, experiment harness and figures. Under the course's AI policy, the paper's prose must stay in the student's own words.

## The binding deadline is this Friday, not December 4

### Four graded pieces remain, and grace periods are contingency only

The final project is **28% of the course grade**: 3% proposal, 3% status update, 20% paper or video, and 2% peer review ([AA228 home, Grading](https://aa228.stanford.edu/)). The Final Project page still says the proposal is "worth 5%". That is carry-over from Fall 2025's 5/5/20/5 split; the syllabus figures add up to 28 and are the operative ones. Every assignment gets a **no-questions-asked 72-hour penalty-free window, after which credit is zero**, and there is no bank of late days ([AA228 home, Late Policy](https://aa228.stanford.edu/)). The Project 3 page applies the window as Friday 5pm to Monday 5pm ([Project 3](https://aa228.stanford.edu/project-3/)). No poster, demo, code upload or live presentation is required. The only required files are PDFs (or an MP4 if the video option is chosen).

| Deliverable | Due (5pm Pacific) | Days from 11 Nov | Derived grace end | Weight |
|---|---|---|---|---|
| Proposal | Fri 23 Oct | done | — | 3% |
| **Status update (1 page, PDF)** | **Fri 13 Nov** | **2** | Mon 16 Nov | 3% |
| Project 3 "POMDPs" (separate assignment, competes for time) | Fri 20 Nov | 9 | Mon 23 Nov | 10% |
| **Final paper (4-6 pages, PDF) or 2-3 min video** | **Fri 4 Dec** | **23** | Mon 7 Dec | 20% |
| **Peer review (2 × 1 page, anonymous)** | **Fri 11 Dec** | **30** | Mon 14 Dec | 2% |

The status update has no template or rubric. Its whole specification is to "re-introduce the problem, outline what you have been able to accomplish, and provide a revised timeline to completion", with an open invitation to say "what you would like feedback on" ([AA228 Final Project](https://aa228.stanford.edu/final-project/)). It is also the last point at which the topic may change. Two practical points follow. First, it is the cheapest channel for getting staff to answer open questions in grading comments: whether references count toward the 4-6 pages, and whether a calibrated synthetic simulator is acceptable evidence. Second, a working toy model by Friday turns "what you have accomplished" from a plan into a result. The schedule has no lectures or deadlines between 20 November and 1 December (Thanksgiving week), which makes that week the largest uninterrupted block of project time.

### The paper format and rubric reward clarity over ambition

The paper must be "4-6 page[s]... typical conference style with an abstract, introduction, etc." in an AAAI, AIAA, NeurIPS, IEEE or other conference template. LaTeX is preferred and biblatex, pgfplots and tikz are recommended. Experiments must be described "in sufficient detail so that someone with a reasonable background in the area could reproduce your results" ([AA228 Final Project](https://aa228.stanford.edu/final-project/)). Since no code is collected, the paper itself must give the full tuple, every parameter value, the solver settings and the evaluation protocol. The site does not say whether references or appendices count toward the page limit, which is why that question belongs in the status update. Two-column templates (IEEE, AAAI) fit far more per page than the single-column JMLR-style layout the proposal used. The proposal's page-2 running head, "It's cool, I promise", should not carry into the final paper.

| Criterion (verbatim headings) | Points | What it means for this project |
|---|---|---|
| Submitted | 20 | One-sixth of the grade is banked by submitting on time |
| Problem Clearly Stated | 10 | Define canary, stage, SLO and error budget for a classmate who knows the textbook but not SRE |
| Approach Clearly Stated | 10 | Tuple in tables; solver named and cited |
| Appropriateness of Approach | 10 | Argue why a POMDP rather than an MDP or a threshold rule |
| Analysis and Results | 10 | "Clearly described metrics", results in figures and tables |
| Clarity of Drawings, Graphs, Tables | 10 | Belief-simplex policy maps, Pareto plot, results table |
| Quality of Discussion and Conclusion | 10 | Must include "limitations, assumptions, and future work" |
| Adequacy of References and Prior Work | 10 | Cite every algorithm and software package not written by you |
| Structure | 10 | Conventional sectioning |
| Writing Quality | 10 | "Terms are properly defined and there is no unnecessary jargon" |
| Abstract or Overview | 10 | A real abstract |

Source: [AA228 Final Project, Grading](https://aa228.stanford.edu/final-project/). Peer reviewers are told to answer the questions in Section 4 of Alan Jay Smith's "The Task of the Referee". Those questions make a ready pre-submission checklist. Several hit this project directly: "data is available, but the author is using a random number driven simulation, with unrealistic parameters"; "If the simulation is stochastic, are confidence intervals on the results given?"; and "did he simulate the original system or a plausible model of it, or did he simulate his approximate mathematical model of the system?" ([Smith 1989](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf)). The plan below answers each one by design: calibration plus sensitivity sweeps, mean ± 1.96 SE everywhere, and evaluation in a simulator richer than the planning model. Students taking 4 units are expected to spend "30 additional hours" and aim for a conference-ready paper; the grade breakdown is the same for 3 and 4 units ([AA228 home, Units](https://aa228.stanford.edu/)).

### The AI policy permits AI-written code but not AI-written prose

For the final project specifically: "You may use AI tools to generate, revise, and debug code, and you may incorporate AI-generated code directly without retyping it. You must review and test the code you use, understand the underlying methods, and be able to explain how your implementation works... We still expect your written work (e.g., proposal, status update, and final report/slides) to be in your own words." The report must end with "an AI disclosure statement... identifying any AI tools used and the purpose for which each was used" ([AA228 home, LLM Usage Policy](https://aa228.stanford.edu/)). This is stricter for Projects 0-3, where "All code for the course must be typed by hand". Project 3 is due 20 November and covers the same chapters, so code from the final project must not be pasted into Project 3. Any solver library used has to be cited, and the student must be able to explain the algorithm it implements ([AA228 Final Project](https://aa228.stanford.edu/final-project/)).

### Past projects set a modest bar, and the strong ones share a recipe

Full past papers are public only for Fall 2018-2021 ([AA228 old projects](https://aa228.stanford.edu/old-projects/)). Fall 2023-2025 are titles only, with the files behind Stanford login, which the student can open. No title in eleven years of the catalogue concerns software deployment or canary rollout, so the topic is new within the course. The nearest analogues fall into two groups. The first is the software-testing POMDP "Applications of RL Methods to Efficient Allocation of Testing Resources" ([2018 final39](https://web.stanford.edu/class/aa228/reports/2018/final39.pdf)): Poisson fault generation, three heuristic baselines, a parameter-sweep harness. The second is the monitoring/alerting POMDP "Dynamic Glucose Monitoring with POMDPs" ([2019 final151](https://web.stanford.edu/class/aa228/reports/2019/final151.pdf)): FIB plus lookahead, Always/Never baselines, an asymmetric miss-cost table, and a roughly 10% cost reduction. The best solo exemplar is the go-around paper ([2020 final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf)). It is a continue-versus-abort decision, structurally identical to progress-versus-rollback: a 9-state MDP, value iteration, 500 simulations against fixed-policy baselines, every matrix in an appendix, and an explicit admission that transition likelihoods were "exaggerated for simulation purposes". Fall 2025 titles worth opening with Stanford login are "ARGo – Agent Runtime Governor: A Bayesian Monitoring and Risk-Aware Gating Controller for LLM Agents" and the methane-leak monitoring POMDP, both close in spirit.

The weak papers fail on exactly the rubric lines. The same-domain "Enterprise Server Anomaly Detection System" has no decision model, no baseline and no metric; its authors concede they "haven't provided quantitative methodology" ([2020 final100](https://web.stanford.edu/class/aa228/reports/2020/final100.pdf)). The insulin POMDP's solvers all hit the ceiling reward, so the comparison collapsed to runtime ([2019 final133](https://web.stanford.edu/class/aa228/reports/2019/final133.pdf)). The Roomba paper used only 10 seeds, and its tuned score fell from 1.0 to 0.5 out of sample ([2018 final183](https://web.stanford.edu/class/aa228/reports/2018/final183.pdf)). The testing-resource paper set its key cost ratio with "nothing really special about making defects cost 10x" and never swept it. For the canary project, the bar implied by this sample has seven parts:

- the tuple in tables, with every number tied to a source or marked "assumed; see sensitivity";
- an offline solver plus cheaper POMDP baselines (QMDP, FIB);
- industry-style threshold baselines that are tuned, not strawmen;
- at least 1,000-2,000 episodes per policy with standard errors;
- at least two metrics, one of them a safety metric;
- one sensitivity sweep and one belief/policy visualisation;
- an honest limitations section.

Scenarios must be designed so that methods do not tie: subtle regressions, high noise, and low early-stage traffic.

## Four textbook chapters carry the method, and one exercise is the template

*Algorithms for Decision Making* (AFDM) is "the official lecture notes" ([AA228 home](https://aa228.stanford.edu/)). The 2015 *Decision Making Under Uncertainty* (DMU15) is not mentioned anywhere on the current site. Use AFDM notation and chapter references, since graders and peer reviewers know that book. In the local copy, the PDF page number is the printed page plus 22 ([AFDM, docs/dm.pdf](../docs/dm.pdf)).

| Need | AFDM section (printed pages) | Key content to use |
|---|---|---|
| Belief update | §19.1-19.2 (pp. 379-384), Alg. 19.2, Ex. 19.9 | Eq. 19.7, b′(s′) ∝ O(o\|a,s′) Σ T(s′\|s,a) b(s); never assign zero observation probability |
| Belief MDP, alpha vectors, lookahead | §20.1-20.5 (pp. 407-420), Alg. 20.5, 20.8 | Eq. 20.12 PWLC value; exact VI only for tiny alphabets |
| **Structural template** | **Exercise 20.5 (pp. 424-425)**, Ex. 6.4-6.5, §6.6 VOI | Static hidden disease, repeatable noisy tests, terminating actions, absorbing terminal state |
| Offline solvers and bounds | §21.1 QMDP, §21.2 FIB, §21.3 BAWS/blind, §21.4-21.5 PBVI/Perseus, §21.6 sawtooth, §21.8 heuristic search (HSVI, the idea SARSOP builds on), §21.9 triangulated grid VI | Upper bounds (QMDP, FIB, sawtooth, grid) vs lower bounds (PBVI family) bracket U* |
| Online alternatives | §22.1-22.5 (pp. 453-459) | Forward search, sparse sampling, POMCP for undiscretised telemetry |
| Heuristics as controllers | §23.1 (pp. 471-475), eq. 23.1 | Exact evaluation of a threshold rule as a finite-state controller |
| Evaluation | Ch. 14: §14.1 SE and CI, §14.2 importance sampling, §14.3 robustness, §14.4 trade analysis | Example 14.1/14.5 compares an optimised policy with a **threshold heuristic** on a Pareto curve |
| Observation-model fitting | §2.2 discretisation, §3.2 naive Bayes, §4.1-4.2 MLE/Bayesian, Ex. 19.4 Poisson-Gamma | Conditional independence of errors and latency given (health, stage) |
| Utility design | §6.1-6.4 | Utility unique up to positive affine transform |

Lectures on chapters 20, 21 and 22 fall on 10, 12 and 17 November ([AA228 schedule sheet](https://docs.google.com/spreadsheets/d/1ZvG0SdesUP1hs7TOZUa2ctn9lcbQE4sKsYcXoWXrJxI/edit?usp=sharing)). The course flags §§19.3-19.5, 19.7, 20.6, 21.6, 21.8, 21.9, 22.6 and 22.7 as "advanced topics not on quizzes", but nothing excludes them from project use. The sawtooth and triangulated methods (§21.6, §21.9) are the most useful of these. The 3 December "Policy Validation" lecture comes one day before the deadline, so chapter 14 has to be read independently, early.

The structural observation that shapes the whole project is this. With hidden health h ∈ {healthy, regression, critical} fixed for the episode and stage c observed and deterministic, eq. 19.7 collapses to **b′(h) ∝ O(o | h, c′) · b(h)**. The belief is a running product of likelihoods, a sum of two log-likelihood ratios in log-odds form. It lives on a 2-simplex per stage. By AFDM eq. 21.17, a triangulated grid has (m+2)(m+1)/2 points per stage: 231 at m = 20, or about 1,400 for six stages. Triangulating the flat 21-state simplex would need about 30 million points at m = 10 ([AFDM §21.9](../docs/dm.pdf)). Running grid value iteration from an upper bound and PBVI on the same points gives a two-sided bracket on the optimal value without any heuristic search. That bracket is strong evidence of solver quality for the "Appropriateness of Approach" line.

The book also predicts how each method will behave, and those predictions are useful paper content. QMDP "is equivalent to assuming that there will be full observability after taking the first step" and can "poorly approximate the value of information-gathering actions" ([AFDM §21.1, pp. 427-429](../docs/dm.pdf)). For a static hidden state that means QMDP should essentially never choose **hold**, which makes it a clean "no value of information" baseline. The 2018 Roomba paper explained its own QMDP failure in exactly these terms. The crying-baby example warns that an information-gathering action can be optimal at finite horizons yet absent at infinite horizon, so whether "hold" appears depends on the discount factor ([AFDM App. F.7, Fig. 20.3](../docs/dm.pdf)). Neither textbook covers SPRT, optimal stopping, constrained MDPs or CVaR. Those must be cited from outside sources.

DMU15 is superseded for algorithms, but two passages earn a citation ([DMU15](https://web.stanford.edu/group/sisl/public/dmu.pdf)). §3.1.6 (pp. 61-63) justifies an additively decomposed reward normalised so the worst outcome is −1. Applied here, a critical bug reaching 100% costs −1, and delay, exposure and false-rollback costs are scaled against it. Chapter 10 (ACAS X, pp. 249-273) is the canonical precedent for three of this project's choices. It solved offline and applied the result to a belief at run time (QMDP-style, eq. 10.5). It tuned a few cost weights against several simulated metrics. And it evaluated in a simulation richer than the planning model, which AFDM §14.3 states as a principle: "our evaluation model can be as complex as we can justify".

## Industry sources fix the stage set, the costs and seven credible baselines

### The SRE literature supplies the problem's physics

Three statements from Google anchor the model. The first is "roughly 70% of outages are due to changes in a live system" ([SRE book, Introduction](https://sre.google/sre-book/introduction/)); binary and configuration pushes cause 37% and 31% of outage triggers respectively ([SRE Workbook, Appendix C](https://sre.google/workbook/postmortem-analysis/)). The second is that impact "is directly proportional to the amount of traffic exposed to defects": a release failing 20% of requests on a 5% canary yields a 1% overall error rate ([SRE Workbook, Canarying Releases](https://sre.google/workbook/canarying-releases/)). The third is that canary versus a simultaneous control beats before/after comparison, because "time is one of the biggest sources of change in observed metrics", and a few SLI metrics (HTTP status codes, latency) beat many. That chapter gives no recommended percentages or durations, so the proposal's stages {1, 5, 10, 25, 50, 100} need other support. Documented practice provides it:

- Kayenta's "for example 1%" canary ([Google Cloud blog](https://cloud.google.com/blog/products/gcp/introducing-kayenta-an-open-automated-canary-analysis-tool-from-google-and-netflix));
- Uber's 1/5/20/50/100 ramp ([arXiv:1905.10493](https://arxiv.org/abs/1905.10493));
- Flagger's `[1, 2, 10, 80]` step weights ([Flagger](https://docs.flagger.app/usage/deployment-strategies));
- Amazon's one-box serving "at most ten percent" of requests ([Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments)).

Time scales vary by three orders of magnitude, from Flagger's 1-minute interval to Amazon's hour-plus bakes, so the paper must state that "one step = one analysis interval" (for example 5 minutes).

For the prior and costs, DORA's change-failure-rate tiers are the closest public proxy for P(release not healthy). A secondary report of the 2024 clusters gives Elite 5%, High 20%, Medium 10% and Low 40% ([Octopus summary](https://octopus.com/blog/2024-devops-performance-clusters); verify against [dora.dev](https://dora.dev/guides/dora-metrics-four-keys/) before citing). Wikimedia's public train-stats database is a heavier-tailed anchor: **49.4% of 330 weekly trains (about 339 patches each) needed at least one rollback**, and in-rollout blockers surfaced 38% / 46% / 16% at groups 0/1/2. That spread is real evidence that faults appear progressively with exposure ([Wikimedia train-stats](https://gitlab.wikimedia.org/repos/releng/train-stats)). A defensible prior grid is P(regression) ∈ {0.05, 0.10, 0.20} × P(critical) ∈ {0.01, 0.02, 0.05}, reported as a sensitivity sweep. The regression-to-critical split is not published anywhere and must be labelled an assumption. For costs, 54% of operators say their last significant outage cost over $100,000 and 20% over $1 million ([Uptime Institute 2025](https://intelligence.uptimeinstitute.com/resource/annual-outage-analysis-2025)). Postmortems show 25-40 minutes from detection to mitigation even with kill switches ([Cloudflare 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/); [Google Cloud June 2025](https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW)). That supports cost ratios of 10:1 to 1000:1 between "critical bug reaches 100%" and "one step of delay", with residual exposure charged even after a rollback. Expressing per-step cost in error-budget minutes (a 99.9% SLO over 30 days allows 43.2 minutes) makes the reward legible to practitioners ([SRE book ch. 3](https://sre.google/sre-book/embracing-risk/)).

### Tuned versions of real tool logic are the credible comparison

No production tool keeps a belief over release health or plans ahead. In these tools, "hold" means only "check failed but the counter is not exhausted" or "inconclusive, wait for a human". The baselines below map one-to-one onto documented decision rules. Beating only B0 and B1 would be a weak result.

| ID | Baseline (source) | Rule adapted to the project's stages |
|---|---|---|
| B0 | Fixed schedule ([CodeDeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html), [Argo pause steps](https://argo-rollouts.readthedocs.io/en/stable/features/canary/)) | Progress every k steps, never roll back |
| B1 | Threshold plus failed-check counter ([Flagger](https://docs.flagger.app/usage/how-it-works)) | Success ≥ 99% and latency ≤ limit → progress; else hold and count; roll back at threshold (default 10; try 2 and 5) |
| B2 | Success condition, failure limit, inconclusive hold ([Argo Analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)) | Success ratio ≥ 0.95 → progress after n clean checks; more than 3 failures → roll back |
| B3 | Alarm plus bake time with minimum sample ([Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments)) | Fixed bake per stage, longer early; any alarm → roll back |
| B4 | Kayenta Mann-Whitney score ([Spinnaker judge](https://spinnaker.io/docs/guides/user/canary/judge/)) | 98% CI with 0.25 tolerance; score < 75 → roll back, ≥ 95 → progress, else hold |
| B5 | SLO burn rate ([SRE Workbook ch. 5](https://sre.google/workbook/alerting-on-slos/)) | Roll back above burn 14.4, hold between 1 and 14.4, progress below 1 (windows rescaled) |
| B6 | SPRT / mSPRT ([Uber, arXiv:1905.10493](https://arxiv.org/abs/1905.10493); [Netflix, arXiv:2205.14762](https://arxiv.org/abs/2205.14762)) | Wald boundaries with α = 0.05, β = 0.2; upper → roll back, lower → progress and restart |
| B7 | Myopic belief threshold (own construction) | Exact Bayes filter; roll back when P(bad) > θ, otherwise progress |

Each baseline should be grid-tuned on the same simulator, and both the documented defaults and the best-tuned version should be reported. Otherwise the comparison can be dismissed as beating a strawman. B7 is the most informative ablation: it separates the value of *belief tracking* from the value of *lookahead*.

One caveat must appear in the paper, because a sharp reviewer will raise it. With static health and i.i.d. observations within a stage, each stage is a sequential hypothesis test, and SPRT is optimal for two simple hypotheses. The POMDP can therefore beat a well-tuned B6 only through four things: cross-stage planning, where "progress" is a costlier but more informative test; the three-way hidden state; asymmetric costs; and stage-dependent observation quality. A latent-onset variant, where a bad release becomes manifest only after a delay or above a load level, is the minimal extension that makes "hold" (bake) valuable in its own right. It mirrors why Amazon and Azure bake ([Microsoft Learn SDP](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices)).

Related work is thin, which helps the motivation section. The closest formal work is Pritchard et al.'s MDP/Q-learning treatment of staged rollout, which does not model hidden health ([arXiv:2204.02189](https://arxiv.org/abs/2204.02189)). Uber's mSPRT with risk-based ramping adapts the schedule only myopically ([arXiv:1905.10493](https://arxiv.org/abs/1905.10493)). Google's Canary Analysis Service deliberately returns PASS/FAIL with no confidence score, the opposite design choice to a belief state ([CAS, ACM Queue 2018](https://sre.google/static/pdf/canary_analysis.pdf)). Gandalf, at Azure, reports 92.4% precision and 100% recall on stop decisions ([NSDI 2020](https://www.usenix.org/conference/nsdi20/presentation/li)). Smallwood and Sondik's machine-maintenance POMDP is the classical structural ancestor ([Operations Research 1973](https://econpapers.repec.org/RePEc:inm:oropre:v:21:y:1973:i:5:p:1071-1088)). No POMDP formulation of canary progress/hold/rollback turned up, but the search was shallow. A targeted Google Scholar check is needed before writing "to our knowledge, the first".

The paper's metrics should use the vocabulary SREs and the cited papers already use, reported per true health state. That means:

- false-rollback rate, P(rollback | healthy);
- escape rate, P(reach 100% | regression) and P(reach 100% | critical);
- detection delay and the stage reached before rollback (blast radius);
- time to 100% for healthy releases;
- error-budget minutes burned;
- mean discounted return ± 1.96 SE.

This mirrors Uber's table of false-positive rate, power, time to detection and time to full rollout ([arXiv:1905.10493](https://arxiv.org/abs/1905.10493)).

## No public canary dataset exists, so calibrate in pieces and disclose it

### Use fault-injection data for effect sizes and production traces for noise

No public dataset pairs canary-versus-control telemetry with labelled bad releases. The usable pieces are these:

- **RCAEval** (MIT licence, about 3.4 GB on Hugging Face): 735 fault cases on Online Boutique, Sock Shop and Train Ticket, with 1-second CPU, memory, latency and error series and injection timestamps. Its RE3 suite has 90 code-level faults (wrong parameters, missing calls, wrong return values, missing exception handlers), the closest public analogue to a bad release ([RCAEval paper](https://arxiv.org/html/2412.17015v5); [GitHub](https://github.com/phamquiluan/RCAEval)).
- **Zenodo record 13305663** (CC BY 4.0): a 31 MB Online Boutique artifact that has already been inspected and loads cleanly, ideal for a first prototype ([Zenodo 13305663](https://zenodo.org/records/13305663)).
- **Nezha** (MIT): adds `return` and `exception` faults that should produce error signals ([IntelligentDDS/Nezha](https://github.com/IntelligentDDS/Nezha)).
- **WorldCup98**: the only large, freely redistributable source with per-request HTTP status codes (1.35 billion requests), useful for baseline 5xx over-dispersion and diurnal shape. It has no latency field ([ITA WorldCup98](https://ita.ee.lbl.gov/html/contrib/WorldCup.html)).
- **Alibaba v2022** and **Azure Functions 2021**: healthy latency level and shape ([Alibaba](https://github.com/alibaba/clusterdata/blob/master/cluster-trace-microservices-v2022/README.md); [Azure](https://github.com/Azure/AzurePublicDataset)).

Inspecting the Zenodo artifact revealed four traps. First, healthy per-second `frontend_error` is zero in at least 99.7% of seconds. Second, latency series have lag-1 autocorrelation of 0.98-0.997, so consecutive 1-second samples are not independent. Third, healthy baselines shift several-fold between runs. Fourth, CPU-stress faults moved entry-service latency by only about 1%, so resource faults are poor proxies for software regressions. Aggregate to 1-5 minute windows, and take fault effect sizes from the code-level faults or from a stated grid.

### Build the observation model from request exposure, not hand-tuned stage noise

The proposal's Poisson errors and log-normal latency are reasonable first-order choices once two corrections are made. For errors, condition on request volume: with canary share s and R requests per window, n_c = sR and errors ~ Binomial(n_c, p_h) ≈ Poisson(n_c p_h). Real counts are bursty, so fit a Negative-Binomial (Poisson-Gamma) or Beta-Binomial variant and check Pearson χ²/df ([Rodríguez, GLM notes](https://grodri.github.io/glms/notes/c4a.pdf)). The Wikimedia rollback counts themselves have a dispersion ratio of about 1.4. For latency, log-normal fits many service-time studies ([Mielke, arXiv cs/0404035](https://ar5iv.arxiv.org/html/cs/0404035)), but microservice tails are often multimodal ([CNSM 2023](https://dl.ifip.org/db/conf/cnsm/cnsm2023/1570931820.pdf)). The agent sees window statistics, and p99 is very noisy at small n. By the sample-quantile variance formula ([Wikipedia: Quantile](https://en.wikipedia.org/wiki/Quantile)), a log-normal with a 100 ms median and σ_log = 0.5 has a p99 standard error of about 19% at 100 requests. Use median or mean log-latency instead.

Exposure delivers the proposal's "fault signal amplified at higher canary percentages" for free. The canary-versus-control z-statistic for an error-rate change grows like √(s(1−s)R) and peaks at 50%. A fleet-wide aggregate grows linearly in s, which is the dilution Google and Amazon describe ([SRE Workbook](https://sre.google/workbook/canarying-releases/)). A worked example makes this concrete. Take R = 10⁵ requests per window, healthy p = 0.1%, regression 0.5% and critical 5%. A 1% canary then expects 1, 5 and 50 errors. The rule "alarm at ≥ 5" catches the regression only about 56% of the time per window. At 5% the expected counts are 5, 25 and 250, and the classes separate cleanly. This one example explains to a classmate why a belief that accumulates evidence across windows and stages should beat a per-window threshold.

For the offline solvers, discretise **sufficient statistics, not raw metrics**. Likelihood-ratio quantisers are optimal for a broad class of detection problems ([Tsitsiklis 1993](https://dspace.mit.edu/handle/1721.1/3163?show=full)), and observations inducing the same decision can be merged losslessly ([Hoey & Poupart, IJCAI 2005](https://mlanthology.org/ijcai/2005/hoey2005ijcai-solving)). A practical alphabet has three parts:

- the error z or LLR in three bins (normal |z| < 2, elevated 2-4, severe > 4);
- the latency shift in three bins, giving 9 symbols;
- a "no data / too few requests" symbol, important at the 1% stage, with Kayenta's Nodata label as precedent.

Compute O(o | h, c) by Monte Carlo from the generative model and floor every bin at a small positive mass, because AFDM warns against zero-probability observations ([AFDM Ex. 19.9](../docs/dm.pdf)). Report the mutual information I(H; O | c) for 2-5 bins against a fine reference, and choose the smallest alphabet that keeps most of it. That turns "how many bins?" from an arbitrary choice into a measured one.

Confounders belong in the **evaluation** simulator, as deliberate model misspecification, rather than in the planning model:

- a shared diurnal and AR(1) load factor across canary and control (differencing largely removes it);
- a background-incident bit that inflates errors in both arms;
- latent or load-dependent fault onset;
- autocorrelated windows that violate the POMDP's conditional-independence assumption.

This is the §14.3 robustness experiment, and it directly answers Smith's question about simulating "his approximate mathematical model". The postmortem record supports including intermittent manifestation: Cloudflare's November 2025 outage alternated between failing and recovering, and engineers "wrongly suspected" a DDoS attack ([Cloudflare 2025](https://blog.cloudflare.com/18-november-2025-outage/)). Trigger-dependent dormant faults should be scoped out explicitly. Google Cloud's June 2025 fault was "never exercised during this rollout" ([Google Cloud incident](https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW)).

## Python with prebuilt SARSOP as the main solver and hand-written baselines

> **Decision update (12 Nov 2026).** After review, SARSOP (the prebuilt Windows binary below) is the **main** solver, not just a cross-check. Only the Bayes filter, QMDP, FIB and the best-action-worst-state (BAWS) bound are hand-written, because no Windows-installable Python package provides them and they are analysed baselines. Own PBVI and exact value iteration are dropped. `pomdp-toolkit` is a fallback cross-check. The text below records the research that led there. The approved implementation plan for iterations 0–1 supersedes the solver list in it, and [Canary POMDP parameters and risks](Canary%20POMDP%20parameters%20and%20risks.md) supersedes the iteration 1 parameter values.

The student chose Python over Julia. Follow-up research checked whether Python's POMDP tooling can be made to work on this Windows machine ([notes](../research_notes/Python%20POMDP%20solvers%20on%20Windows/)). It shaped the stack below.

**Python itself.** Use `uv`, which is already installed, to manage Python 3.12 and the project environment: `uv python install 3.12`, `uv init`, then `uv add numpy scipy pandas matplotlib mpltern pytest`. This needs no compiler and no admin rights. mpltern draws the ternary belief-simplex maps ([PyPI mpltern](https://pypi.org/project/mpltern/)). Windows long paths are disabled on this machine, so keep `UV_CACHE_DIR` short if a build fails with a path over 260 characters.

**Model and solvers: own NumPy code following AFDM.** The model is three arrays: T[s,a,s′], O[a,s′,o] and R[s,a]. At 21 states, 3 actions and about 10 observation symbols, every textbook offline method is a short vectorised function:
- exact value iteration with pruning, for small alphabets (Alg. 20.8);
- QMDP and FIB (§21.1-21.2);
- PBVI/Perseus (§21.4-21.5);
- the per-stage triangulated grid upper bound (§21.9).

Writing them is in the spirit of the course, which expects the student to "understand the underlying methods". It also removes every dependency risk. No maintained Python library that installs on Windows covers this solver set: a scan of PyPI, conda-forge and GitHub found only stale, Linux-only or online-planner-only packages. A 135-line NumPy prototype (Bayes filter, QMDP, FIB, the best-action-worst-state lower bound, PBVI, and exact value iteration with SciPy linear-program pruning) reproduced the published Tiger value of 1.933 at γ = 0.75 in 0.06 s. The full project core with tests is estimated at 800-1,500 lines. Three lessons from that prototype:
- **Exploit the observed stage.** Generic exact value iteration over all 21 states did not finish horizon 3 in about 7 minutes. Run exact value iteration and the grid bound per stage over the 3 health states only.
- **Seed PBVI's belief set widely.** With too small a belief set, PBVI stalled at the lower-bound value, which is the coverage problem AFDM warns about.
- **Validate on known problems.** Check each solver on crying baby and Tiger first. Then check that lower bound ≤ PBVI ≤ FIB ≤ QMDP at b₀ and that Monte Carlo returns agree with the computed values.

For independent cross-checks without writing more code, two more tools are available. `pomdp-toolkit` 0.0.4 (PyPI, May 2026, MIT) is a pure-Python wheel with a `.pomdp` parser, Perseus and HSVI. It has no docs and its GitHub repo is gone, so pin it as a dev-only dependency. The CRAN R packages `pomdp` and `pomdpSolve` ship Windows binaries with exact incremental pruning and grid solvers, but they need R installed.

**SARSOP cross-check: the prebuilt Windows binary, no Julia needed.** No PyPI or conda package bundles SARSOP. However, the Windows `pomdpsol.exe` that Julia's SARSOP_jll ships can be downloaded directly from the official [JuliaBinaryWrappers release](https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl/releases) (`SARSOP.v0.96.1.x86_64-w64-mingw32-cxx11.tar.gz`, sha256 matches `Artifacts.toml`). It needs three runtime DLLs from the CompilerSupportLibraries_jll Windows tarball: `libstdc++-6.dll`, `libgcc_s_seh-1.dll` and `libwinpthread-1.dll`. With these it solved Tiger on this machine in about 0.02 s, with bounds 19.3711/19.3721 matching the known value. Three caveats apply:
- It accepts only **`.pomdpx`** input. Its `.pomdp` parser crashes because of a bug in the JuliaPOMDP fork it is built from. Use the `cxx11` build, write numeric tables (not `uniform`), and parse the XML `.policy` output with `xml.etree`.
- SARSOP is GPL-2.0. Calling it as a separate program does not make the project's own code GPL (an interpretation, not legal advice). Keep the binary outside the repository, or gitignore it.
- It has been tested on Tiger only, not yet on the 21-state model.

If the `.pomdpx` route gives trouble, the CRAN R package `sarsop`'s Windows zip contains a separate 2016 MSVC build that should read `.pomdp`, but it is untested.

**pomdp_py is optional, and only in WSL.** pomdp_py 1.3.5.1 (March 2024) still has only Linux x86_64 wheels for Python 3.8-3.12. There is no conda package and no Windows fork. On native Windows, `uv pip install pomdp-py` fails with "Microsoft Visual C++ 14.0 or greater is required", and neither a venv nor conda changes that. The only native fix is a 7-10 GB MSVC Build Tools install. In WSL2 Ubuntu with Python 3.12, the wheel installed in seconds and its Tiger planner ran ([PyPI pomdp-py](https://pypi.org/pypi/pomdp-py/json)). It is needed only for the optional POMCP stretch on undiscretised observations, and a POMCP-style search from AFDM ch. 22 is an alternative.

**Citations and paper.** Cite SARSOP ([Kurniawati et al., RSS 2008](https://www.comp.nus.edu.sg/~leews/publications/rss08.pdf)), AFDM for each hand-written algorithm, and pomdp_py (Zheng & Tellex, 2020) if it is used. There is no LaTeX on this machine, so write the paper on Overleaf.

**Pitfalls, each with its fix:**
- **Zero-probability observations.** A Bayes update whose posterior sums to zero divides by zero. Floor every observation bin at a small positive mass ([AFDM Ex. 19.9](../docs/dm.pdf)).
- **Terminal states.** Model RolledBack and 100% as absorbing, zero-reward states. Write them as self-loops in the `.pomdpx` file, which is what SARSOP expects.
- **Episodes that never end.** "Hold" can self-loop forever, so use γ ≈ 0.95-0.99 and a `max_steps` cap in every simulator.
- **Solver budgets.** Run SARSOP with an explicit `--precision` (e.g. 1e-4) and a time limit, and report the final bound gap. Run PBVI to convergence, not a fixed small number of iterations.
- **Reproducibility.** Use `numpy.random.Generator` with explicit seeds, and share seeds across policies (common random numbers).
- **Paths with spaces.** Pass paths as list arguments to `subprocess`, never as a shell string, and keep SARSOP temp files out of folders with spaces in their names.

## Six iterations fit the 23 days remaining

The schedule below fits the real calendar. It front-loads a working toy for Friday, protects Project 3 week, spends Thanksgiving week on the experiments that carry the grade, and freezes code on 29 November so writing gets five clear days. Every iteration ends in a committed, tested artifact, so a slip in a late iteration still leaves a submittable paper.

| Iteration | Dates | Goal | Deliverable / exit criterion |
|---|---|---|---|
| **0. Status-update spike** | Wed 11 – Fri 13 Nov | Toolchain plus toy model plus status update | `uv` Python environment committed; 2-health × binary-observation toy solved by exact VI (Alg. 20.8) and QMDP; 1-page PDF on Gradescope by **Fri 5pm** |
| **1. Minimal full model** | Sat 14 – Tue 17 Nov | 21-state POMDP end to end | pytest checks for stochastic T/O pass; QMDP, FIB and PBVI policies, cross-checked against SARSOP; first table vs B0/B1 over 1,000 seeded episodes |
| **2. Calibration and discretisation** (light, Project 3 due 20 Nov) | Wed 18 – Sun 22 Nov | Defensible observation model | Parameter table marking measured vs assumed values; LLR/z 3×3 + no-data alphabet; I(H;O) plot |
| **3. Baselines, evaluation, robustness** | Mon 23 – Sun 29 Nov (Thanksgiving week) | All results that carry the grade | B0-B7 tuned; metrics table ± SE; Pareto plot; robustness sweeps; belief-simplex maps; **code freeze Sun 29 Nov** |
| **4. Paper draft** | Mon 30 Nov – Wed 2 Dec | Full 4-6 page draft in own words | Every rubric line and Smith §4 question checked; AI disclosure written |
| **5. Polish and submit** | Thu 3 – Fri 4 Dec | Submission | PDF on Gradescope by **Fri 4 Dec, 5pm** (grace to Mon 7 Dec held in reserve) |
| **6. Peer reviews** | Sat 5 – Fri 11 Dec | Two anonymous 1-page reviews | Answer Smith §4 questions; submit by **Fri 11 Dec, 5pm** |

**Iteration 0 (now to Friday).** Set up Python 3.12 with `uv` (numpy, scipy, matplotlib, pytest). Commit `pyproject.toml`, `uv.lock` and `.python-version`. Build the smallest possible version: healthy versus bad, one stage or two, a binary "elevated errors" observation. Solve it with exact value iteration and QMDP, and plot the belief threshold. This mirrors the textbook ladder of working first on a crying-baby-sized problem. The status update, written by hand, should do four things. Re-state the problem, with the tuple now sharpened to static health, deterministic stage and absorbing terminals. Report the toy result. Give the revised timeline above. Ask three questions: whether references and appendices count toward 6 pages, whether a calibrated synthetic simulator is acceptable given that no public canary data exists, and whether the proposed baseline suite is sufficient. End it with an AI disclosure line.

**Iteration 1 (minimal working model).** Implement S = {healthy, regression, critical} × {1, 5, 10, 25, 50, 100, RolledBack}, A = {progress, hold, rollback}, and a coarse observation alphabet generated through n_c = sR from Binomial errors and log-normal latency using placeholder parameters. Use an additive reward normalised so that a critical bug at 100% costs −1 (DMU15 §3.1.6), with per-step exposure cost proportional to stage × severity, a small delay cost, a rollback cost and absorbing terminals. Solve with the hand-written QMDP, FIB and PBVI, export the model to `.pomdpx` and solve it with the prebuilt SARSOP (report its bound gap), and run exact value iteration with pruning on a 3-4 symbol version as an exact reference. Write pytest tests for:

- row-stochastic T and O;
- the belief moving toward "regression" after high-error observations;
- terminal behaviour;
- the SARSOP value at b₀ being at least each heuristic's Monte Carlo mean within its CI.

These are the "check to run" that makes AI-generated code trustworthy. Run 1,000+ episodes per policy with common random numbers (shared seeds), against B0 and B1.

**Iteration 2 (calibration, kept light around Project 3).** Download the Zenodo 13305663 Online Boutique archive (31 MB) and, if time allows, RCAEval RE2/RE3 for Online Boutique. Aggregate to 1-5 minute windows. Fit healthy error rate and over-dispersion (Poisson vs Negative-Binomial by AIC/BIC) and log-latency μ, σ and AR(1) by MLE. Set regression and critical effects from code-level faults where they show a signal, otherwise from the grid: errors ×2-×10 for regression and 5-50% for critical; latency +5-30% for regression and +50-300% for critical. Replace raw-metric bins with z/LLR bins and compute I(H;O | c). Start the paper's "Problem formulation" and "Related work" sections now, in your own words, while the model is fresh.

**Iteration 3 (the results).** Implement B2-B7 and grid-tune each on the simulator. Build the richer evaluation simulator: continuous observations, a shared AR(1) load factor, background incidents, and an optional latent-onset fault. Then produce the core outputs:

- a metrics table of 2,000+ episodes per policy, split by true health state;
- a Pareto plot of time-to-100% against error-budget burned, with the POMDP swept over reward weights and each baseline over its thresholds (AFDM Example 14.5 style);
- robustness curves for prior, effect size, noise and autocorrelation misspecification (§14.3);
- per-stage ternary policy maps;
- the per-stage grid-VI upper bound against the PBVI/SARSOP lower bound at b₀.

Use importance sampling or per-health-state conditioning so rare critical cases have enough samples (§14.2). An optional stretch is a POMCP-style tree search (AFDM ch. 22, or pomdp_py inside WSL) on the undiscretised model, to measure what discretisation cost. Freeze code and regenerate every figure from one script on 29 November.

**Iterations 4-6.** Draft in a conference template on Overleaf: abstract, introduction with SRE statistics, related work, formulation with tuple tables, method, experiments, results, discussion (limitations, assumptions, future work), references and AI disclosure. Put full matrices in an appendix if staff confirm appendices are outside the limit. Self-review against the rubric table and Smith §4 before submitting. For peer reviews, answer Smith's seven questions, be constructive, and leave your name off.

## Claude Code speeds up the code and the bookkeeping, not the prose

The authoritative command list is the "All commands" table at [code.claude.com/docs/en/commands](https://code.claude.com/docs/en/commands). Custom and bundled skills are documented at [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills), and a machine-readable index of about 230 pages is at [code.claude.com/docs/llms.txt](https://code.claude.com/docs/llms.txt). Old `docs.claude.com/.../claude-code` and `docs.anthropic.com` URLs now redirect there. Other useful pages are [best practices](https://code.claude.com/docs/en/best-practices), [VS Code extension](https://code.claude.com/docs/en/vs-code), [hooks guide](https://code.claude.com/docs/en/hooks-guide), [memory](https://code.claude.com/docs/en/memory), [plan mode](https://code.claude.com/docs/en/permission-modes#analyze-before-you-edit-with-plan-mode), [checkpointing](https://code.claude.com/docs/en/checkpointing), [sessions](https://code.claude.com/docs/en/sessions) and the [changelog](https://code.claude.com/docs/en/changelog). Some names have changed: `/vim`, `/pr-comments` and `/ultraplan` were removed, `/cost` is an alias of `/usage`, `/review` and `/ultrareview` are aliases of `/code-review`, and `/agents` no longer opens an interactive manager. The VS Code panel offers only "a subset" of commands and no `!` shell shortcut; run `claude` in the integrated terminal for anything missing, then `claude --resume` to continue the same conversation ([VS Code docs](https://code.claude.com/docs/en/vs-code#vs-code-extension-vs-claude-code-cli)).

| Phase | Commands and skills | How to use them here |
|---|---|---|
| Set-up (It. 0) | `/init`, `/memory`, `/permissions`, `/fewer-permission-prompts`, `/update-config`, `/doctor` | Keep CLAUDE.md under 200 lines, holding only what Claude can't infer: the pytest command, the experiment and figure commands, the seed convention, and "paper prose is written by the student" ([best practices](https://code.claude.com/docs/en/best-practices#keep-claude-md-short)) |
| Planning each iteration | `/plan` (or the Plan mode indicator), `plansDirectory` setting; `anthropic-skills:grill-me` / `mattpocock-skills:grilling` | One plan-mode session per iteration, with plans committed to the repo; grill the reward and observation design before coding |
| Implementation | `/goal <condition>`, `mattpocock-skills:tdd`, `mattpocock-skills:prototype`, `/btw`, `/diff` | "All pytest tests pass, or stop after 20 turns"; prototype the observation-binning choice before committing to it |
| Testing and debugging | Stop hook via `/hooks` or `/update-config`, `/rewind`, `mattpocock-skills:diagnosing-bugs`, `/debug` | A Stop hook that runs the fast tests is the deterministic guard ([hooks guide](https://code.claude.com/docs/en/hooks-guide)); hooks need Windows-compatible commands |
| Review (end of each iteration) | `/code-review` (`medium` or `high`), then `/simplify` | Work on a branch per iteration so the review has a meaningful diff ([local review](https://code.claude.com/docs/en/code-review-local)); skip `ultra`/`max` as unnecessary cost |
| Experiments | Background Bash / Run in background, `/tasks`, `/loop 15m` | Background tasks die when Claude Code exits, so launch multi-hour sweeps in a separate terminal and checkpoint results to disk ([interactive mode](https://code.claude.com/docs/en/interactive-mode#background-bash-commands)) |
| Literature | `/deep-research`, `mattpocock-skills:research`, `anthropic-skills:pdf` | Targeted Scholar-style check of the novelty claim; read AFDM/DMU15 page ranges |
| Figures | `/dataviz`, `anthropic-skills:xlsx` for tables | Colour-blind-safe Pareto and ternary plots |
| Session hygiene | `/clear`, `/compact`, `/context`, `/rename`, `/resume`, `/usage` | `/clear` between iterations; name sessions `iter-N-...` |
| AI-disclosure audit trail | `/export`, default `Co-Authored-By` commit trailer, `cleanupPeriodDays`, `/insights` | Transcripts are deleted after 30 days by default, so `/export` each iteration into the repo ([sessions](https://code.claude.com/docs/en/sessions#where-transcripts-are-stored); [attribution](https://code.claude.com/docs/en/settings-reference#attribution)) |

The `mattpocock-skills:*` entries are a third-party plugin from [github.com/mattpocock/skills](https://github.com/mattpocock/skills), distributed through Anthropic's official marketplace but not written by Anthropic. The `anthropic-skills:*` entries are synced from the claude.ai account. The workflow the docs endorse for each iteration runs like this ([best practices](https://code.claude.com/docs/en/best-practices)):

1. Start a fresh session and plan in plan mode.
2. Implement against a runnable check.
3. Ask for evidence, meaning the command Claude ran and its output.
4. Review in a context that didn't write the code.
5. Commit.
6. Run `/clear` before the next iteration.

The docs also caution that "A reviewer that's asked to find problems will always find *something*", so not every finding needs fixing.

The course policy draws a line Claude Code should be configured to respect. Code, tests, data wrangling, plotting scripts, LaTeX table generation and checklists are fair game. The prose of the status update, paper and peer reviews must be the student's own, and Claude's role there is limited to critique. Recording "who wrote what" as the project goes, with exported transcripts plus commit trailers, makes the final disclosure statement factual rather than reconstructed.

## Conclusion

The project's main intellectual risk is not solver difficulty: a 21-state POMDP with a static hidden state is small enough to bracket its optimal value tightly. The risk is a comparison that proves nothing. A Bayesian policy will beat a fixed schedule and a naive counter, and a careful reader knows that a tuned SPRT is near-optimal within a single stage. The result worth reporting is where the POMDP's advantage comes from: belief tracking (versus B7), cross-stage lookahead (versus B6), the value of "hold" under latent faults, and how much of that edge survives a misspecified world. Framing the paper around that decomposition turns the rubric's "Appropriateness of Approach" and "Discussion" lines from boilerplate into findings.

The calendar dictates the rest. Two days to a status update makes a toy result plus targeted questions to staff the highest-return use of this week. Project 3 week should be calibration, not coding sprints, and Thanksgiving week is where the grade is earned. Three things remain genuinely unknown and should be resolved early rather than assumed: whether references count toward the page limit, whether RCAEval's code-level faults actually move frontend error counts, and whether any 2023-2025 AA228 paper (readable with Stanford login) already used SARSOP on a similar monitoring problem.
