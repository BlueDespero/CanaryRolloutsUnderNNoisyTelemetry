# Questions and decisions to raise with AA228/CS238 staff in the status update (due Fri 13 Nov 2026, 5pm PT)

Research dates: 2026-11-11 to 2026-11-12. Sources: the live course site (fetched 2026-11-11), earlier notes in this repo (`research_notes/Canary rollout POMDP project plan/course_requirements.md`, `past_projects.md`, `reports/Canary rollout POMDP project plan.md`, and the iteration plan `C:\Users\cezar\.claude\plans\ticklish-waddling-hopper.md`), and primary papers. Anything marked **[Inference]** is my judgement, not a sourced fact. The research was cut short by a usage limit: web.archive.org could not be fetched in this session, and two searches (Wray's multi-objective POMDP work and Corso et al.'s validation survey) failed. Those items are listed under Gaps.

Note on the deliverable: the student writes the status-update prose. These notes provide the content (candidate questions, options and defaults) and do not draft submittable text.

---

## 1. What do the course pages say about the status update, and which rules leave open questions?

### Takeaway
The status update has no template and no rubric. Its whole spec is to re-introduce the problem, report progress, give a revised timeline and (optionally) say "what you would like feedback on". It is worth 3% of the course grade. Several rules that matter for this project are unspecified on the site and can only be settled by staff:
- whether references and appendices count toward 4-6 pages;
- whether evaluation in a simulator alone is acceptable;
- the format of the AI disclosure;
- how to cite a prebuilt external solver binary.

### Cited Findings
- Status-update spec, verbatim: "You will provide a 1-page status update partway into the quarter. Please re-introduce the problem, outline what you have been able to accomplish, and provide a revised timeline to completion. We do not have a template for the status update, so feel free to update us on what feels the most relevant and/or what you would like feedback on." One PDF goes to Gradescope. — [AA228 Final Project](https://aa228.stanford.edu/final-project/) (re-fetched 2026-11-11)
- Weight: "Final project: 28% — 3% Proposal — 3% Status Update — 20% Paper or Video — 2% Peer Review". The Final Project page still says the proposal is "worth 5%", which looks like carry-over from Fall 2025. — [AA228 home](https://aa228.stanford.edu/); [course_requirements.md §3](../Canary%20rollout%20POMDP%20project%20plan/course_requirements.md)
- Topic changes are allowed only up to this point: "you are free to change your project between the proposal and the Final Project Status Update." — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- On proposals, staff wrote "the more details you include the more feedback we can provide". This signals that feedback scales with specificity. — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- Paper: "Write a 4-6 page paper". The page says nothing about appendices or whether references count. — [AA228 Final Project](https://aa228.stanford.edu/final-project/) (re-checked 2026-11-11: "The page does not mention ... appendices")
- Data: the page says nothing about real versus simulated or synthetic data (re-checked 2026-11-11). The scope statement is "describe an approach ..., apply the approach to a problem of interest ..., and analyze the performance of the approach according to a set of metrics." — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- Software: "Your final project may be done in any programming language, and you may use any libraries or software available to you." The rubric requires that "citations are provided for any algorithms and software not developed in the scope of the project." — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- Julia is a teaching choice, not a requirement: "Although this course is language agnostic, we will use Julia to demonstrate various algorithms." — [AA228 Julia page](https://aa228.stanford.edu/julia/)
- AI, final project: AI-generated code may be used directly, but "You must review and test the code you use, understand the underlying methods, and be able to explain how your implementation works... We still expect your written work (e.g., proposal, status update, and final report/slides) to be in your own words." Disclosure: "Projects should also include an AI disclosure statement at the end of your written report, identifying any AI tools used and the purpose for which each was used ... Students uncertain whether a particular use falls within course policy should ask a TA." No format or length is given. — [AA228 home, LLM Usage Policy](https://aa228.stanford.edu/); [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- The programming projects (Projects 0-3) are stricter: "All code for the course must be typed by hand". Project 3 ("POMDPs", due Fri 20 Nov) covers ch. 19-22. — [AA228 home](https://aa228.stanford.edu/); [course_requirements.md §1, §4](../Canary%20rollout%20POMDP%20project%20plan/course_requirements.md)
- Overlap: the topic "may be related to your graduate research or another class project (so long as permission is granted by the instructor of your other class); however, you must make the relationship to your other work clear". — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- Video option: "Submit a video (2-3 minutes for individuals, 3-5 minutes for groups)", with the same content expectations as the paper. — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- Four-unit students: "expected to spend 30 additional hours on the project component and will be graded according to this expectation". — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- Questions go through Ed, "Messages can be restricted to the course staff and may also be sent anonymously." — [AA228 Contact](https://aa228.stanford.edu/contact/)
- Older versions (from the earlier Wayback research, not re-fetched today):
  - Fall 2025 used a 5/5/20/5 split.
  - The 2024-08-03 rubric lacked the "limitations, assumptions, and future work" sentence.
  - The final-project AI paragraph was added between 2026-09-28 and 2026-10-22.
  - None of these versions gives page-limit or appendix rules.
  - Source: [course_requirements.md §3-4](../Canary%20rollout%20POMDP%20project%20plan/course_requirements.md), citing e.g. [Wayback 2024-08-03](https://web.archive.org/web/20240803075701/https://aa228.stanford.edu/final-project/)

### Inferences
- [Inference] A sentence such as "I would like feedback on X" is explicitly invited, so a short, concrete question list is in-spec, not padding. With 1 page, it should take about 25-35% of the page. The rest goes to the problem restatement, results so far (the toy figure and the Tiger/SARSOP check) and a timeline table.
- [Inference] Policy questions (page limits, AI disclosure format, licensing) get faster and more authoritative answers as a private Ed post than in grading comments. Grading comments may arrive after the student has needed the answer. Recommend asking them on Ed **now** and keeping the status update for modelling and evaluation questions, where staff judgement is what adds value. At most one line in the status update should cover logistics.
- [Inference] Because the topic is frozen at this point, any staff suggestion to re-scope (e.g. "drop SARSOP comparisons, focus on X") is cheapest to act on now. That makes scope and framing questions high priority.

### Gaps
- Ed, Gradescope and Canvas are behind login. Pinned threads may already answer the page-limit, appendix and AI-disclosure questions, so the student should search Ed before asking.
- The proposal "expectations and suggestions" Google doc is login-gated and unread.
- web.archive.org could not be fetched in this session, so older status-update wording was not re-verified.
- Any staff feedback the student received on the proposal is not available to me. If staff commented on the proposal, those comments should be answered explicitly in the status update.

---

## 2. Modelling decisions on which POMDP experts usually have strong views

### Takeaway
The highest-value modelling questions are those where the "right" choice depends on taste and community norms that SISL staff know well:
- **discounting vs. undiscounted stopping;**
- **scalar reward vs. constrained POMDP vs. Pareto;**
- **static vs. latent-onset hidden state;**
- **discretised offline vs. continuous online;**
- **exploiting mixed observability.**

The Kochenderfer group has published directly on two of these: CPOMDP online planning and POMCPOW. Its new validation book covers the evaluation question.

### Cited Findings
- **Constrained POMDPs (SISL).** "Online Planning for Constrained POMDPs with Continuous Spaces through Dual Ascent", Jamgochian, Corso and Kochenderfer, ICAPS 2023, vol. 33, pp. 198-202, arXiv:2212.12154.
  - It extends MCTS with dual ascent, after Lee et al. 2018 for discrete spaces, giving constrained versions of POMCP-DPW, POMCPOW and PFT-DPW.
  - It compares against "unconstrained continuous online solvers that fold cost constraints into rewards" and points out the limits of that approach's default exploration scheme.
  - Follow-on work: Stocco, Chundi, Jamgochian and Kochenderfer (2024) use recursive dual ascent with history-dependent dual variables (arXiv:2403.17358).
  - Sources: [ICAPS](https://ojs.aaai.org/index.php/ICAPS/article/view/27195); [arXiv](https://arxiv.org/abs/2212.12154v1); [arXiv 2403.17358 summary](https://arxiv.deeppaper.ai/papers/2403.17358v1?locale=en)
- **Continuous observations (SISL).** Sunberg and Kochenderfer, "Online Algorithms for POMDPs with Continuous State, Action, and Observation Spaces", ICAPS 2018, 28(1):259-263.
  - It shows that double progressive widening alone makes beliefs in the search tree collapse to a single particle, which gives a suboptimal policy regardless of computation time.
  - POMCPOW and PFT-DPW fix this by weighting particles with the observation model.
  - Sources: [ICAPS](https://ojs.aaai.org/index.php/ICAPS/article/view/13882); [arXiv 1709.06196](https://arxiv.org/abs/1709.06196v4)
- **Mixed observability.** Ong, Png, Hsu and Lee, "Planning under Uncertainty for Robotic Tasks with Mixed Observability", IJRR 29(8):1053-1068, 2010 (RSS 2009 conference version).
  - MOMDPs factor the state into fully and partially observed parts.
  - The algorithm is "many times faster than a leading point-based POMDP algorithm" on standard test problems.
  - Sources: [DBLP](https://dblp.uni-trier.de/rec/journals/ijrr/OngPHL10.html); [author PDF](https://www.comp.nus.edu.sg/~leews/publications/tro09momdp.pdf)
- **SARSOP and MOMDP.** The APPL/SARSOP README says the solver uses "the factored MOMDP representation". The release notes say "The main POMDP solver now uses the SARSOP algorithm with the MOMDP representation" and add "support for the new factored .pomdpx file format". — [AdaCompNUS/sarsop](https://github.com/AdaCompNUS/sarsop)
- SARSOP citation: Kurniawati, Hsu and Lee, "SARSOP: Efficient point-based POMDP planning by approximating optimally reachable belief spaces", RSS 2008. — [AdaCompNUS/sarsop](https://github.com/AdaCompNUS/sarsop)
- **SPRT optimality.**
  - Wald-Wolfowitz: among tests with the same error bounds, the SPRT minimises expected sample size under both hypotheses ([TU Berlin FSI ch. 4.1](https://commit-web.commit.tu-berlin.de/en/book/fsi/chapter/ch04/section/s01)).
  - A Bayesian sequential test reduces to an optimal stopping problem whose optimal rule is again an SPRT ([Smith, CCRMA, Bayesian Sequential Analysis](https://ccrma.stanford.edu/%7Ejos/bayes/Bayesian_Sequential_Analysis.html)).
  - A DP-based Bayesian sensor-selection problem is shown to correspond to SPRT ([Katewa & Gupta, ACC 2012](https://cps.iisc.ac.in/faculty/vaibhav/Papers/2012ACCSequentialDetection.pdf)).
  - The project plan already notes that the POMDP can beat a tuned SPRT only through cross-stage planning, three-way health, asymmetric costs and stage-dependent observation quality. — [project plan report](../../reports/Canary%20rollout%20POMDP%20project%20plan.md)
- **Discount and information gathering.** AFDM's crying-baby discussion warns that an information-gathering action can be optimal at finite horizons but absent at infinite horizon. Whether "hold" appears therefore depends on γ. — [project plan report, citing AFDM App. F.7 / Fig. 20.3](../../reports/Canary%20rollout%20POMDP%20project%20plan.md)
- **QMDP.** It assumes full observability after one step, so it should essentially never choose "hold" (AFDM §21.1). The 2018 Roomba project's QMDP failed for the same reason. — [project plan report](../../reports/Canary%20rollout%20POMDP%20project%20plan.md); [2018 final183](https://web.stanford.edu/class/aa228/reports/2018/final183.pdf)
- **Evaluation model.** AFDM §14.3: "our evaluation model can be as complex as we can justify". DMU15 ch. 10 (ACAS X) solved offline, tuned cost weights against several metrics, and evaluated in a richer simulator. — [project plan report](../../reports/Canary%20rollout%20POMDP%20project%20plan.md)
- **Validation book.** *Algorithms for Validation* by Kochenderfer, Katz, Corso and Moss (MIT Press, 442 pp.) covers falsification, failure-probability estimation, reachability, explainability and runtime monitoring. Retailers disagree on the release date (eBook 10 Nov 2026 vs. hardback 1 Dec 2026). — [Penguin Random House](https://penguinrandomhouse.com/books/830494/algorithms-for-validation-by-mykel-j-kochenderfer-sydney-m-katz-anthony-l-corso-and-robert-j-moss); [Booktopia](https://www.booktopia.com.au/algorithms-for-validation-mykel-j-kochenderfer/ebook/9780262056038.html); [Penguin AU](https://www.penguin.com.au/books/algorithms-for-validation-9780262056014)
- **Information-gathering POMDPs (SISL).** Moss, Yin, Al-Husseini, Belliveau, Caers and Kochenderfer, "Partial Observation Inversion and Batched Belief-State Planning for Information Gathering POMDPs" (TMLR, 2026; only the bib record was seen). Dressel and Kochenderfer, "Efficient Decision-Theoretic Target Localization" (ICAPS), notes that standard solvers need state-action rewards, which is awkward for information gathering. — [TMLR bib](https://www.jmlr.org/tmlr/papers/bib/K7MPwAV1AT.bib); [ICAPS PDF](https://ojs.aaai.org/index.php/ICAPS/article/download/13832/13681)

### Inferences
- [Inference] The project's stage variable is fully observed, so it is a textbook MOMDP. If the `.pomdpx` writer marks the stage variable as fully observable (pomdpx has a per-state-variable full-observability flag; check the exact attribute name in the pomdpx spec), SARSOP will exploit it. That is a cheap, citable "appropriateness" point. Asking staff whether to present the model as an MOMDP or a plain POMDP is a good, low-cost framing question.
- [Inference] A scalar reward with an exposure-weighted severity cost is the default. A Kochenderfer-group reviewer may prefer either (a) a CPOMDP with a hard escape-probability constraint (their ICAPS 2023 line) or (b) a Pareto sweep over the reward weight (AFDM Ex. 14.5 trade analysis). Option (b) needs no new solver and is already in the plan. Staff can say whether (b) is enough or whether a CPOMDP is expected.
- [Inference] Static health makes "hold" valuable only through extra samples at the same exposure. If SARSOP never holds in Iteration 1, latent-onset faults (a dynamic hidden state) are the fallback. That changes T and the novelty story, so it is worth flagging early.

### Gaps
- I could not verify Wray et al.'s multi-objective/lexicographic POMDP work (the search failed on the usage limit). Kyle Wray co-authored the textbook. Look it up before citing it.
- I did not reach the SISL publications page or Google Scholar for a full list. Candidates to verify: Corso et al., "A survey of algorithms for black-box safety validation of cyber-physical systems" (JAIR 2021); Moss et al., BetaZero.
- I found no paper that formulates canary rollout as a POMDP. That negative result rests on earlier shallow searches.

---

## 3. Evaluation and reporting decisions

### Takeaway
Staff input is most useful on four calls:
- (a) whether evaluating in a calibrated synthetic simulator, plus a richer misspecified simulator, is acceptable evidence when no public canary dataset exists;
- (b) which baselines a POMDP audience finds convincing, given SPRT's optimality;
- (c) how many episodes, which statistics and which variance reduction to use for rare critical cases;
- (d) whether a trace-driven evaluation (replaying RCAEval or Zenodo fault traces) is expected or would be a nice-to-have.

### Cited Findings
- Smith §4, the peer-reviewer checklist, asks:
  - whether "data is available, but the author is using a random number driven simulation, with unrealistic parameters";
  - "If the simulation is stochastic, are confidence intervals on the results given?";
  - "did he simulate the original system or a plausible model of it, or did he simulate his approximate mathematical model of the system?";
  - "How sensitive are the results to the assumptions?"
  - Source: [Smith 1989, CSD-89-511](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf)
- Weaknesses in past projects:
  - Solvers tying at the ceiling ([2019 final133](https://web.stanford.edu/class/aa228/reports/2019/final133.pdf)).
  - Only 10 seeds, with in-sample tuning inflation from 1.0 to 0.5 ([2018 final183](https://web.stanford.edu/class/aa228/reports/2018/final183.pdf)).
  - An arbitrary unswept cost ratio, "nothing really special about making defects cost 10x" ([2018 final39](https://web.stanford.edu/class/aa228/reports/2018/final39.pdf)).
  - No decision model or metric ([2020 final100](https://web.stanford.edu/class/aa228/reports/2020/final100.pdf)).
  - One reference and no related work ([2019 final151](https://web.stanford.edu/class/aa228/reports/2019/final151.pdf)).
  - Summary in [past_projects.md Q5](../Canary%20rollout%20POMDP%20project%20plan/past_projects.md).
- Rubric: "quantitatively analyzed according to a set of clearly described metrics", and conclusions must include "limitations, assumptions, and future work". — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- No public dataset pairs canary-vs-control telemetry with labelled bad releases. Calibration comes from RCAEval, Zenodo 13305663 and WorldCup98. — [project plan report](../../reports/Canary%20rollout%20POMDP%20project%20plan.md)
- Current plan defaults:
  - 1,000 episodes per policy in Iteration 1 and 2,000+ in Iteration 3;
  - common random numbers;
  - mean ± 1.96 SE, split by true health;
  - importance sampling or per-health conditioning (AFDM §14.2);
  - per-stage ternary maps;
  - a Pareto plot.
  - Sources: [iteration plan](file:///C:/Users/cezar/.claude/plans/ticklish-waddling-hopper.md); [project plan report](../../reports/Canary%20rollout%20POMDP%20project%20plan.md)

### Inferences
- [Inference] Episodes conditioned on health are a cleaner answer than importance sampling. Simulate an equal number of episodes per true health state and reweight by the prior. This is exact stratification and easy to explain. Staff may still have a preference, which makes it a good quick yes/no question.
- [Inference] A trace-driven evaluation is probably not expected (the course has no data requirement), but staff may value one small replay experiment over a third baseline. Ask them to rank these.

### Gaps
- No staff statement on accepting synthetic evaluation was found. This is the core reason to ask.

---

## 4. Practical and policy questions

### Takeaway
SARSOP's licence is **mixed**: Apache-2.0, zlib and GPL v2. Earlier notes simply called it "GPL-2.0". Running it as a subprocess, without redistributing it, raises no course-policy issue, because the course allows "any libraries or software". It needs a citation for both the algorithm and the software. Python is explicitly fine. The textbook's code is CC-licensed (the PDF is CC-BY-NC-ND). Porting its algorithms is citing AFDM, not copying.

### Cited Findings
- APPL licence file: code based on early ZMDP is "released under Apache License 2.0"; the TinyXML-based POMDPX parser is "released under zlib License"; "The rest of APPL is released under GNU General Public License V2." — [SARSOP license file](https://raw.githubusercontent.com/AdaCompNUS/sarsop/master/license/License)
- "any libraries or software available to you"; cite all software not developed in the project. — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- "The PDF is shared under a Creative Commons CC-BY-NC-ND license." — [algorithmsbook.com](https://algorithmsbook.com/decisionmaking/)
- Python is allowed: "this course is language agnostic". — [AA228 Julia page](https://aa228.stanford.edu/julia/)
- Project 3 requires hand-typed code. Final-project code (AI-assisted) must therefore not be pasted into Project 3, even though both cover POMDPs (ch. 19-22). — [AA228 home](https://aa228.stanford.edu/)

### Inferences
- [Inference] Licensing is not a real course risk. Do not spend a staff question on it. Just cite SARSOP (RSS 2008), the APPL software and the JuliaBinaryWrappers build in the paper.
- [Inference] The Project 3 overlap is a real integrity risk only if code crosses over. Asking staff whether the student may reuse *understanding and results*, never code, is optional. One sentence in the AI disclosure can pre-empt it.
- [Inference] Paper vs. video: a 2-3 minute video cannot carry the tuple tables, the baselines and the robustness evaluation. Choose the paper. No staff question is needed.

### Gaps
- Exact pomdpx attribute names for fully observed variables were not re-verified (the APPL docs were not fetched).

---

## 5. The candidate question list (prioritised), with defaults and impact

Priority key: **A** = put it in the status update (needs POMDP judgement); **B** = ask on Ed or at office hours (logistics or quick yes/no); **C** = decide yourself, mention only if space allows. Every "why staff" entry is an [Inference] about where SISL expertise exceeds the student's.

| # | Pri | Decision at stake | Options | Why staff input helps | Student default | How the answer changes the project |
|---|---|---|---|---|---|---|
| 1 | **A** | **How to show the POMDP is worth it against a tuned SPRT and threshold suite** (the core claim) | (a) beat tuned B0-B7 on reward and escape rate; (b) attribute the gains via ablations (B7 belief-only vs. the POMDP's lookahead); (c) reframe as "the POMDP recovers SPRT within a stage and adds cross-stage planning" | Staff know which comparisons POMDP reviewers find convincing, and whether "matches SPRT within a stage" counts as a result or a failure | (a)+(b): tune all baselines on the same simulator, report defaults and best-tuned versions, and decompose the gain | Which baselines to drop if time is short (e.g. B3/B4), and whether the discussion frames ties as findings |
| 2 | **A** | **Is a calibrated synthetic simulator acceptable evidence**, plus a richer misspecified evaluation simulator, given that no public canary data exists? | (a) synthetic + sensitivity sweeps; (b) also a richer evaluation simulator (AR(1) load, background incidents, latent onset); (c) also a trace-driven replay of RCAEval/Zenodo faults | Staff (ACAS X lineage, *Algorithms for Validation*) have firm norms on evaluation-model fidelity | (a)+(b); (c) as a stretch | Whether Iteration 2 calibration and a trace replay must be core rather than optional; how much paper space limitations take |
| 3 | **A** | **Safety vs. velocity: scalar reward, constrained POMDP, or Pareto sweep** | (a) scalar, normalised so a critical bug at 100% = −1; (b) Pareto sweep over the severity/delay weight (AFDM Ex. 14.5); (c) CPOMDP with a cap on P(escape) (Jamgochian et al. 2023) | SISL publishes on CPOMDPs and can say whether a Pareto sweep is a fair stand-in | (a) for the headline, (b) for the trade-off figure | Whether a CPOMDP solver (new work, online-only in their line) is expected; the reward section's framing |
| 4 | **A** | **Static hidden health vs. latent-onset (dynamic) faults** | (a) static (current), where "hold" is just resampling; (b) latent onset in the planning model; (c) latent onset only in the evaluation simulator | Staff can judge whether static health makes the problem too close to a stopping problem to be an interesting POMDP | (a) in planning, (c) in evaluation; switch to (b) if SARSOP never holds | T changes, the state grows (onset phase), and the novelty narrative changes; best decided before Iteration 1 ends (about 17 Nov) |
| 5 | **A** | **Discounted infinite horizon vs. undiscounted finite-horizon stopping** | (a) γ = 0.95-0.99 with absorbing terminals; (b) γ = 1 with a step cap and a per-step delay cost; (c) report both | Experts know that γ changes whether information gathering (hold) is optimal (crying-baby effect) and how reviewers read γ as a modelling choice vs. a solver convenience | (a) γ = 0.95, plus a delay cost; sensitivity on γ | Whether results must be re-run across γ, and how the paper justifies γ |
| 6 | **A/B** | **Discretised alphabet for offline solvers vs. online solvers on continuous telemetry** | (a) LLR/z bins (3×3 + no-data) and SARSOP; (b) also POMCPOW on continuous observations to measure discretisation loss; (c) online only | POMCPOW is Sunberg & Kochenderfer's own; staff can say whether a discretisation-loss experiment is expected or optional | (a); (b) as a stretch with a measured I(H;O) bin choice | Whether WSL/pomdp_py or a hand-written POMCPOW enters the schedule |
| 7 | **B** | **Present the model as an MOMDP** (stage fully observed) and exploit it in SARSOP's factored pomdpx and in the per-stage grid bound | (a) plain 21-state POMDP; (b) MOMDP framing with a citation to Ong et al. 2010 | A quick check that the framing is correct and valued | (b) if the pomdpx flag works | A small change to the writer; strengthens "Appropriateness of Approach" |
| 8 | **B** | **Episode count, statistics and rare events** | 1,000-2,000 per policy with CRN; ± 1.96 SE; per-health stratification vs. importance sampling; paired tests between policies | Staff may want paired differences (CRN makes them tight) or a specific test | Stratify by health, paired-difference CIs, 2,000+ episodes | Figure and table design; compute budget |
| 9 | **B** | **Do references and appendices count toward the 4-6 pages?** | — | Only staff can answer | Assume references are excluded and appendices allowed but not graded | Whether full T/O/R matrices go in an appendix or are compressed |
| 10 | **B** | **AI disclosure: format and level of detail** (code generated with Claude Code, literature search, critique of prose) | short paragraph vs. table of tools × purposes | Course policy owner | A short table with tool, purpose and the parts it touched, plus a statement that the prose is the student's own | Small; avoids an integrity question |
| 11 | **B** | **Citing a prebuilt SARSOP binary run as a subprocess** (mixed Apache/zlib/GPL-v2 licence) | cite the algorithm only vs. the algorithm, the APPL software and the build | Confirms the rubric's "cite software" expectation | Cite Kurniawati et al. 2008, APPL/AdaCompNUS, and the SARSOP_jll build | None, beyond the references |
| 12 | **B** | **How deep the hand-written solvers should go** (QMDP/FIB only, or also PBVI and the grid upper bound) versus relying on SARSOP | (a) SARSOP + QMDP/FIB; (b) also own PBVI and grid upper bound for a two-sided bracket | Staff can say whether implementation depth is valued or whether analysis is what counts | (a), adding the grid bound if time allows | Frees about a day for evaluation if staff say analysis matters more |
| 13 | **C** | Three-way health vs. binary healthy/bad | 3 vs. 2 states | Mild | 3 (this is where the POMDP can beat a 2-hypothesis SPRT) | — |
| 14 | **C** | Observation independence across windows (latency lag-1 autocorrelation 0.98+) | assume i.i.d. windows vs. AR(1) in evaluation only | Mild | i.i.d. in planning, AR(1) in evaluation | Robustness figure |
| 15 | **C** | Prior and cost calibration (DORA, Wikimedia, outage-cost ratios) | fixed values vs. sweep grid | Staff can't add much beyond "sweep it" | Sweep the prior grid and cost ratio 10:1-1000:1 | — |
| 16 | **C** | Novelty claim ("first POMDP for canary rollout") | claim vs. hedge | Staff may know related SISL or industry work | Hedge ("to our knowledge"), after a Scholar check | Related-work wording |
| 17 | **B (optional)** | Project 3 overlap: may insights and results from Project 3 inform the final project? (no code crosses over) | — | Policy | Keep the code strictly separate and say so in the disclosure | None |

### Recommended top 4 for the 1-page update
1. **#1 Convincing comparison against a tuned SPRT and threshold suite.** This is the core claim, where staff expertise matters most.
2. **#4 combined with #5: static vs. latent-onset health, and the discount/horizon choice.** Both decide whether "hold" has value at all. Ask them as one question tied to the toy result ("QMDP never holds; SARSOP holds in a band at γ = ...").
3. **#2 Synthetic plus misspecified-simulator evaluation acceptability, and whether a trace replay is expected.**
4. **#3 Scalar reward with a Pareto sweep vs. a CPOMDP.**

Send #9-#11 to Ed this week as a single private post, not in the update. #6 (POMCPOW) is a good fifth question if space allows.

### How to phrase requests so they get useful answers
- Ask **closed, decision-shaped questions with a stated default**: "I plan X because Y; would you instead recommend Z?". Staff can answer that with one line, and silence means the default stands. Avoid open questions such as "any feedback on my model?". Supporting signal: staff wrote "the more details you include the more feedback we can provide" ([AA228 Final Project](https://aa228.stanford.edu/final-project/)). The rest is [Inference].
- **Anchor each question to evidence already produced.** Use the toy figure, the Tiger check, or a stated early-warning result, e.g. "QMDP never holds; SARSOP holds for P(bad) ∈ [a, b]".
- **State the deadline that makes the answer actionable.** For example, "I will commit to the static-health model on 17 Nov unless advised otherwise." This also shows the revised timeline.
- **Number the questions and keep each to 2-3 lines.** Put them in a final "Feedback requested" block so graders can reply by number.
- **Name the trade-off and what will be cut**, e.g. "If a trace replay is expected, I will drop the Kayenta baseline." This lets staff advise on priorities, not just add work.
- **Keep it in the student's own words**, as required. These notes give the content; the wording is the student's.

---

## 6. Weaknesses reviewers flag most, which a staff question can pre-empt

### Takeaway
Past-project weaknesses and Smith's §4 questions converge on five risks:
- unrealistic synthetic parameters;
- no confidence intervals;
- evaluating only on the planning model;
- methods tying or baselines being strawmen;
- arbitrary unswept reward weights.

Questions #1-#3 above pre-empt the first four. The plan's sensitivity sweeps handle the fifth.

### Cited Findings
- Smith §4 questions on assumptions, simulation realism, confidence intervals and the "simulated his approximate mathematical model" issue. — [Smith 1989](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf)
- Peer reviewers must answer Smith §4. — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- Past-project failure modes (ties, too few seeds, arbitrary cost ratios, no related work). — [past_projects.md Q5](../Canary%20rollout%20POMDP%20project%20plan/past_projects.md)

### Inferences
- [Inference] Telling staff how each Smith risk will be handled (one line each) is itself useful status-update content. It lets staff point out any risk the student has not covered.

### Gaps
- No graded examples or staff commentary on common pitfalls are public. Past peer-review examples are on a login-gated SharePoint.
