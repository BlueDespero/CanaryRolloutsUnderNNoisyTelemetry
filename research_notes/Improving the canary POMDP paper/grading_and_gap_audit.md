# What the AA228/CS238 final paper rewards, and where the canary POMDP project falls short (audit of 18 Nov 2026)

Scope and method. I re-read the repository's own course research (`research_notes/Canary rollout POMDP project plan/course_requirements.md`, fetched verbatim from the course site on 11 Nov, and `past_projects.md`, which read 14 public past papers in full), the plan, the proposal PDF, `docs/handover.md`, `docs/decisions.md` (index), `docs/staff-questions.md`, the findings for iterations 3, 4 and 5, `results/iter5/tables.md`, `results/iter5/costs_table.csv`, and the iteration 5 paper figures. Web checks were limited: this cloud session cannot reach aa228.stanford.edu, aa229.stanford.edu, users.aalto.fi or web.archive.org (DNS blocked; to fetch them, those hosts must be allowed in the session's network settings). For the course site I rely on the verbatim quotes saved on 11 Nov, plus web-search snippets that confirm them. Repository files are cited by relative path. Everything below is a recommendation, checklist or piece of evidence. None of it is paper prose (course rule, D7).

---

## Q1. What do the rubric and course guidance reward, and are there awards?

### Takeaway
The paper is graded on a fixed 120-point rubric: 20 points for submitting and ten criteria of 10 points each. Six of the ten criteria (60 of 100 quality points) concern clarity and communication. Four concern substance: justification of the approach, quantitative analysis, discussion and limitations, and references. No criterion rewards novelty, difficulty or beating the state of the art. AA228 publishes no "best project" award. Its sister course AA229/CS239 does have a best-paper award decided by peer and staff reviews. The two extra checklists that matter are the reproducibility sentence in the paper spec and Smith's referee questions, which classmates will apply.

### Cited Findings
- Paper spec, verbatim: "Write a 4-6 page paper ... typical conference style with an abstract, introduction, etc. State the problem ..., introduce your approach, and review the relevant literature. The experiments should be described in sufficient detail so that someone with a reasonable background in the area could reproduce your results. Show your results and discuss the conclusions that can be drawn." The only required file is the PDF; no code upload is collected — [AA228 Final Project](https://aa228.stanford.edu/final-project/) (quoted in `research_notes/Canary rollout POMDP project plan/course_requirements.md` §2, fetched 2026-11-11)
- Rubric, 120 points scaled to 20% of the course grade. Submitted: 20. The following are 10 each:
  - Problem Clearly Stated ("appropriate for other members of the course");
  - Approach Clearly Stated;
  - Appropriateness of Approach ("It is justified why the specific approach in question was chosen for the problem at hand");
  - Analysis and Results ("quantitatively analyzed according to a set of clearly described metrics ... presented as figures/tables/graphs");
  - Clarity of Drawings, Graphs, Tables ("Complex concepts that require diagrammatic or visual presentation are appropriately presented");
  - Quality of Discussion and Conclusion ("conclusions follow logically from the presented results ... includes discussion of limitations, assumptions, and future work");
  - Adequacy of References and Prior Work ("citations are provided for any algorithms and software not developed in the scope of the project");
  - Structure; Writing Quality ("Terms are properly defined and there is no unnecessary jargon");
  - Abstract.

  Source: [AA228 Final Project](https://aa228.stanford.edu/final-project/), via `course_requirements.md` §3. A 2026 web-search snippet of the same page confirms the "Appropriateness of Approach" wording and the 20-point "Submitted" line — [search result for aa228.stanford.edu/?p=320](https://aa228.stanford.edu/?p=320)
- The sentence on "limitations, assumptions, and future work" is new since the 2024 rubric — [Wayback 2024-08-03](https://web.archive.org/web/20240803075701/https://aa228.stanford.edu/final-project/) vs the current page (`course_requirements.md` §3)
- "We encourage that the paper ... should be ready for submission to a peer-reviewed conference but this is not required." 4-unit students are expected to spend 30 extra hours and "will be graded according to this expectation." All projects are graded "to the same standard regardless of the number of people in the group" — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- An AI disclosure statement is required "at the end of your written report, identifying any AI tools used and the purpose for which each was used". Written work must be "in your own words" — [AA228 home, LLM policy](https://aa228.stanford.edu/)
- Peer reviewers must answer Section 4 of Smith's "The Task of the Referee". The relevant questions:
  - "What are the assumptions? How realistic are they? ... How sensitive are the results to the assumptions?"
  - "data is available, but the author is using a random number driven simulation, with unrealistic parameters"
  - "If the simulation is stochastic, are confidence intervals on the results given?"
  - "did he simulate the original system ... or his approximate mathematical model of the system?"
  - "Is there an adequate discussion of 'why' these results were obtained?"

  Source: [Smith 1989, §4](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf), via `course_requirements.md` §7
- The old-projects page carries no award or "best project" marker. Only 2018–2021 public reports can be read without a login — [AA228 old projects](https://aa228.stanford.edu/old-projects/) (`past_projects.md` Q1)
- AA229/CS239, the follow-on course, says: "An award will be given to the best paper as determined by the peer reviews and the reviews of the course staff." Projects that build on an AA228/CS238 project must explain how they extend it — [AA229 course page (search snippet)](https://aa229.stanford.edu/?p=26). A 2026 search found no AA228-specific award.
- Course "Major Themes", useful framing: "The computational techniques discussed in class can lead to superior decisions that are sometimes counterintuitive"; "Successful application of these principles depends on the choice of representation and approximation" — [AA228 home](https://aa228.stanford.edu/)
- The textbook's validation chapter (ch. 14, Policy Validation) has these sections: 14.1 Performance Metric Evaluation, 14.2 Rare Event Simulation, 14.3 Robustness Analysis, 14.4 Trade Analysis, plus adversarial analysis ("most likely failure trajectory"). It opens by saying that before deployment it is desirable "to validate in simulation that the behavior of the resulting policy is consistent with what is actually desired" — [Algorithms for Decision Making, ch. 14 (search snippet of a hosted copy)](https://users.aalto.fi/~ltuuri/apu/decisions/files/chapter-14.pdf)

### Inferences
- Because 60% of the quality points are for communication, the marginal hour from now to 4 Dec is worth much more in writing, figure selection and definitions than in new experiments. The project already has more results than 6 pages can hold.
- The "Appropriateness of Approach" line is where this project can score unusually well. It has direct evidence that a full POMDP solver is needed: QMDP and FIB fail, and B7 is the belief-only ablation (see Q3, item 2).
- An AA229 continuation, with its best-paper award, is a realistic later outlet. The AA229 page asks for an explicit extension, so the "future work" list should be concrete. One example is learning the per-release latency offset.
- Against ch. 14 the project already covers:
  - 14.1: paired 95% intervals, 1,500 releases per health state;
  - 14.2: stratification by health state, so rare criticals are sampled;
  - 14.3: 28 pre-registered or labelled wrong-model worlds;
  - 14.4: price sweeps and the Pareto plot.

  It has no adversarial or failure search. That should be named as future work, not attempted.

### Gaps
- I could not open the proposal "expectations and suggestions" Drive document, Ed posts, or graded examples (all behind login). The student should check Ed for (a) whether references or appendices count toward the 6 pages (staff question 6) and (b) any reply to the status update.
- I did not re-verify the live rubric this session, because the course host is blocked. The 11 Nov verbatim copy is used.
- No grade data exists for any past paper, so "strong" and "weak" below are judgements.

---

## Q2. What do strong past papers do that average ones don't?

### Takeaway
In the public 2018–2020 sample, the stronger papers share six habits:
- they give the full tuple with numbers (often as tables, with matrices in an appendix);
- they justify the solver choice by problem size;
- they compare against simple and heuristic baselines over hundreds of Monte Carlo runs, with a table plus 2–5 plots;
- they report a safety metric beside reward;
- they include one sensitivity sweep and a belief or policy visualisation;
- they state limitations honestly.

Weak papers lack a solved decision model, a quantitative baseline or enough trials, or they tie at the ceiling.

### Cited Findings
- The strongest solo paper in the sample (final49, go-around MDP) used a 9-state MDP, value iteration, 500 simulations, fixed-policy baselines, and a crash-vs-go-around safety breakdown — [final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf) (`past_projects.md` Q4, Q6)
- Ways strong papers present the formulation:
  - explicit state, transition and reward tables with each probability justified ([final140](https://web.stanford.edu/class/aa228/reports/2019/final140.pdf));
  - generative equations plus a bulleted list of assumptions, and state-space size arguments for the solver choice ([final39](https://web.stanford.edu/class/aa228/reports/2018/final39.pdf)).
- Result formats that recur:
  - outcome breakdowns;
  - reward against heuristics across a swept parameter grid;
  - runtime tables;
  - belief-update plots ([final116](https://web.stanford.edu/class/aa228/reports/2019/final116.pdf));
  - out-of-sample evaluation after tuning ([final183](https://web.stanford.edu/class/aa228/reports/2018/final183.pdf)).
- Weak patterns:
  - no model or baseline, blog references ([final100](https://web.stanford.edu/class/aa228/reports/2020/final100.pdf));
  - all solvers tie at the ideal reward ([final133](https://web.stanford.edu/class/aa228/reports/2019/final133.pdf));
  - 10 seeds and tuning on the test set ([final183](https://web.stanford.edu/class/aa228/reports/2018/final183.pdf));
  - a single reference ([final151](https://web.stanford.edu/class/aa228/reports/2019/final151.pdf));
  - an arbitrary, unswept reward weight ([final39](https://web.stanford.edu/class/aa228/reports/2018/final39.pdf)).
- None of the 14 papers read used SARSOP or another point-based offline solver. Offline solving appeared only as FIB and QMDP — `past_projects.md` Q2 Gaps
- The planning research's picture of a "top of sample" canary paper:
  - a one-page tuple in tables, every number cited or marked "assumed; see sensitivity";
  - SARSOP plus QMDP/FIB;
  - tuned industry baselines;
  - mean ± SE over ≥ 500–1000 rollouts with operational metrics;
  - one sensitivity sweep and a belief or policy plot;
  - honest misspecification limits.

  Source: `past_projects.md` Q4 Inferences

### Inferences
- The project already exceeds that recipe on almost every axis:
  - tuned baselines including SPRT;
  - common random numbers and a separate tuning seed;
  - oracle tuning;
  - 28 wrong-model worlds;
  - a pre-registered refit;
  - four real-data tests.

  The risk has flipped. The danger is no longer thin evaluation but a 6-page paper so dense that the clarity criteria (60 points) suffer. Final49's strength was a small model told cleanly.
- What separates a "conference-ready" paper from a good course paper here is three things: one clear claim, one decomposition of where the gain comes from, and an honest real-data section. The project has the material for all three.

### Gaps
- 2023–2025 papers (login-gated) were not read, so the bar may have risen. The student can open the Fall 2024 and 2025 folders and skim two or three POMDP papers, for example "Descent through Doubt" or the methane-leak POMDP, to calibrate length and figure density.

---

## Q3. Where is the project weakest against the rubric, and what can be fixed by about 1 Dec versus framed honestly?

### Takeaway
The biggest gaps are not experimental. There is no paper draft, bibliography or model diagram yet, and the paper has 16 days. The headline has moved between iterations (P(bad) 15% → 5%). The strongest "why a POMDP" evidence (QMDP and FIB hold forever; B7 isolates belief from planning) is buried in older findings. The substantive scientific weaknesses are three:
- real-data tests show no advantage for SARSOP;
- the latency channel is miscalibrated because of a steady 6–8% canary offset the model lacks;
- health is static within a rollout.

The first and third should be framed honestly. The second has one small, optional fix.

### Cited Findings (repository evidence)
- **State of writing:**
  - no `.bib` file exists (`find . -name "*.bib"` returned nothing);
  - the only LaTeX is `docs/status-update/status_update.tex`;
  - the plan reserves Mon 30 Nov – Wed 2 Dec for the draft and Thu 3 – Fri 4 Dec for polish (`reports/Canary rollout POMDP project plan.md`, "Six iterations" table);
  - the iteration 5 freeze (step 6) is "Not started" (`docs/handover.md` §5).
- **Headline numbers (iteration 5, P(bad) 5%):**
  - SARSOP minus the best tuned rule (SPRT) is +1.43 ± 0.21 and +1.69 ± 0.20 outage-minutes per 100 releases;
  - 26 minutes to ship a healthy release, against 32–33 for SPRT;
  - mild bugs shipped: 1.7–2.0% against 6.2–11.2%;
  - harm is 4.6 against a silent-bug floor of 4.4;
  - SARSOP wins 22/24 sweep scenarios (2 ties), 24/26 pre-registered wrong-model worlds (2 ties, 0 losses) and 18/18 prices.

  Source: `results/iter5_findings.md` §1–3, 8
- **Size of the margin:** the margin is about half of iteration 3's (+3.00 and +3.67 at P(bad) 15%). "Harm differences are now small (tenths of an outage-minute per 100 releases): ... most of SARSOP's advantage is speed and fewer wrong rollbacks, not harm" — `results/iter5_findings.md` §1, §9
- **Real data:**
  - T1: the error channel is calibrated (ratio 0.9). The latency channel is not: the healthy canary is 6.0% and 7.7% slower than main on held-out weeks C and D, and the fixed-label flags fire 10–14× as often as simulated at drift 0.0373.
  - T2, IBM: SARSOP ties the best rule at an equal false-alarm rate (6.9–7.4% detected); every policy detects little. In the post-hoc variant, SARSOP detects 12–20% against 56–75% for B1 and Kayenta's default.
  - T3, Firefox: no policy separates the bad release.
  - T4, GitLab: 27–67% of real canary alerts are false, against 0–21% of simulated rollbacks for tuned policies.

  Source: `results/iter5_findings.md` §4–7
- **Static health hurts on real incidents:** "after calm windows SARSOP's belief is confident the release is healthy and it reacts slowly to a failure that starts later" (D55). D16 ruled out delayed-onset faults. Staff question 2 raised this — `results/iter5_findings.md` §5; `docs/decisions.md` D16, D55; `docs/staff-questions.md` #2
- **QMDP and FIB evidence:**
  - In the iteration 5 main scenarios, QMDP and FIB have healthy-release return −0.1999, with 99.9% of healthy episodes truncated after about 1,995 holds. They never ship. SARSOP's return is +0.2396 — `results/iter5/costs_table.csv`, rows `main,,QMDP` / `FIB`.
  - Iteration 2 explains why: "they assume the health is revealed after one step, and a quiet window never fully clears a release" — `results/iter2_findings.md` finding 7.
  - QMDP and FIB do not appear in `results/iter5/tables.md` or `results/iter5_findings.md`.
- **The B7 ablation:** B7 (belief threshold) touches SARSOP's Pareto curve only by rolling back 7% of healthy releases (SARSOP: 0–0.1%). "most of the lead over industry rules comes from using the belief at all. SARSOP's planning ... adds the rest" — `results/iter5_findings.md` §9; `results/iter4_findings.md` §2 point 2
- **Solver certification:** SARSOP bounds are [0.2113, 0.2114] (converged) at the main scenario. The "non-monotone policy: 3 switches on a ray" check fails and is accepted as a near-tie (D21) — `results/iter5/tables.md` §1. The plan's per-stage grid-VI upper bound was dropped (D3); SARSOP's own upper bound plays that role.
- **Policy maps:** these are 3-corner simplices (healthy, mild, critical). Silent is held at its prior ratio to healthy (`scripts/make_figures.py` lines 428–429). At the 50% stage the healthy corner is drawn as "hold", and at 25% the progress region is a narrow band (`figures/paper/iter5/policy_maps.png`). A reader will ask why.
- **Proposal promises:**
  - "compute optimal policies with regard to each objective (speed, safety, resilience)": speed vs harm is delivered by the Pareto plot; "resilience" is never defined.
  - Telemetry was to include "resource utilization": only errors and latency are modelled.
  - Poisson for 5xx: replaced by Binomial with rate wobble (D18).
  - Three health states: now four, with silent added (D17).
  - "fit probability distributions" to public data: delivered (iteration 5 refit).
  - "outperforming standard static threshold heuristics" in "a credible simulation": delivered in simulation.
  - The page-2 running head "It's cool, I promise" must not carry over.

  Source: `docs/AA228_CS238_Project_Proposal___Cezary_Troska.pdf` pp. 1–2
- **Open staff questions bearing on the paper:** #3 (synthetic evaluation acceptable?), #6 (page limit and references), #7 (AI disclosure format), #8 (how to cite the SARSOP binary), #17 (novelty hedge), #20 (tuned alphabet = tuning to the test?), #21 (offset in the model?). "Answered: None yet" — `docs/staff-questions.md`
- **Related work available:**
  - Netflix's anytime-valid sequential canary tests (Lindon, Sanden, Shirikian, KDD 2022) — [arXiv:2205.14762](https://arxiv.org/abs/2205.14762);
  - staged rollout as an MDP with Q-learning, with no hidden health — [Pritchard et al., arXiv:2204.02189](https://arxiv.org/abs/2204.02189);
  - Uber's mSPRT staged rollout — [arXiv:1905.10493](https://arxiv.org/abs/1905.10493);
  - a search on 18 Nov found no published POMDP for canary progress/hold/rollback. The nearest is a POMDP for recovery control in replicated systems — [arXiv:2607.11187](https://arxiv.org/pdf/2607.11187).
  - The positioning sentence is in `research_notes/Canary rollout POMDP project plan/canary_domain_and_baselines.md` line 241.
- **Minor inconsistency:** the `belief_traces` docstring in `scripts/make_figures.py` (line 473) still says the prior is 15%. The rendered iteration 5 figure correctly shows 5%.

### Prioritised gap list (P0 = highest rubric leverage per hour)

Each item gives the rubric line, the evidence, then **Fix** (by about 1 Dec) or **Frame** (state honestly; don't try to fix).

**P0. Must do (cheap, high leverage)**

1. **No draft, no bibliography, no model diagram.**
   - Rubric lines: Structure, Writing, Abstract, References, "Complex concepts ... diagrammatic".
   - **Fix (student):** start the Formulation and Related-work sections now rather than on 30 Nov. Build the `.bib` from the sources already in the research notes:
     - Kurniawati et al. 2008 (SARSOP) and APPL; Ong et al. 2010 (MOMDP);
     - Wald (SPRT); Lindon et al. 2022; Zhao et al. 2019 (Uber); Pritchard et al. 2022;
     - Kayenta and Spinnaker docs; Google's canary analysis article (Davidovic & Beyer); Beyer et al. 2016 (SRE book);
     - the textbook; the datasets (Wikimedia, IBM, Firefox, GitLab).
   - Add one schematic figure: stages 1→100% with progress/hold/rollback arrows, hidden health, and telemetry windows. The student can draw it in TikZ, or Claude can generate it as a figure script.
   - None exists in `figures/paper/`, and the rubric names diagrams explicitly.
2. **Make the "why a POMDP" argument explicit (Appropriateness of Approach).**
   - The evidence exists but is not in the iteration 5 tables.
   - **Fix (code, about 1–2 h):**
     - add QMDP and FIB rows to the main table, from `costs_table.csv`: they never ship;
     - add one compact ablation row set: B7 (belief, no lookahead) → SARSOP with fixed 9 symbols → SARSOP with tuned symbols, against SPRT (the best rule within a stage).
   - That ladder answers staff question #1 and Smith's "why were these results obtained".
   - It also shows the course theme "representation and approximation matter": QMDP's one-step-reveal assumption fails exactly because silent bugs mean a quiet window never clears a release.
3. **Pick one headline and one unit system.**
   - Use iteration 5 (P(bad) 5%, pre-registered refit) as the headline. Present iterations 3–4 (15%) as one robustness row ("the margin doubles when bad releases are 3× as common").
   - Define the outage-minute unit once.
   - Lead with operational metrics, as CLAUDE.md asks: 26 vs 33 minutes, 2% vs 6–11% mild bugs shipped, ~0% vs 0.2% healthy rolled back. "+1.43 outage-min per 100 releases" alone reads as tiny.
   - Show the +7 to +14 margin over the documented defaults beside it, since that is the practitioner-relevant comparison.
4. **Put the full tuple and every parameter in the paper (reproducibility clause).**
   - Include S, A, T, O and R, the alphabet construction (p-value bins, 16 tuned symbols), γ, and the episode and seed protocol.
   - Use a parameter table with a "measured / assumed + swept" column, as D5 requires. P1 in the past-paper sample lost credibility over an unswept weight; this project has the 18-price sweep, so say so.
   - If staff confirm appendices are outside the limit, the matrices can go there (staff question 6, still open).
5. **Explain the odd-looking policy structure before a reader flags it as a bug.**
   - The policy maps show holding at the healthy corner at 50% and a narrow progress band at 25%. The "non-monotone" flag fails in both mains.
   - **Fix (about 1 h of checking):** confirm with SARSOP's action values that these are near-ties or unreachable beliefs. One candidate reason is the silent share held at prior and its harm at 100%.
   - Then either mask unreachable belief regions or add one explanatory caption clause. An unexplained policy figure costs points on Clarity and on "conclusions follow".

**P1. Worth doing if time allows (moderate cost)**

6. **Real-data intervals are too narrow** (windows treated as independent; `iter5_findings.md` caveats).
   - **Fix (a few hours):** a moving-block bootstrap for the T1 and T2 rates.
   - This removes a caveat a referee would otherwise pounce on ("confidence intervals"; Smith §4).
7. **Latency offset (T1 failure; staff question #21).**
   - **Optional fix (1–2 days plus compute, moderate risk):** add an unknown per-release latency offset, for example {0, +6%}, to the main model, only for the two main scenarios. Rerun T1.
   - To keep it honest, test on a fresh, not-yet-used Wikimedia week (the about 8 polite requests in the handover), and label it post hoc.
   - If it slips past 28 Nov, drop it and **frame** it. The misspecification run already scores a "canary 5.3% slower" world (a tie at 0.0373, a win at 0.0746), which is the right evidence to cite.
8. **Trim the real-data section to what supports conclusions.**
   - T1 (calibrated errors, miscalibrated latency) and T4 (GitLab false-alarm share) are informative.
   - T2 is an honest tie, worth one sentence and one number.
   - T3 (Firefox) is uninformative by design: one clause or cut.
   - Present all four as pre-registered tests of the *model's realism*, not as a second leaderboard.

**P2. Frame, don't fix (beyond 1 Dec or out of scope)**

9. **No real-data advantage for SARSOP.**
   - **Frame:** the claim is "optimal under a calibrated model, robust across 26 pre-registered wrong worlds". Real data shows where the model is wrong: the latency offset, larger cross-data-centre noise, and onset after calm.
   - This is exactly the "limitations, assumptions" content the rubric now grades. The pre-registration (commit 0ecb7f8 before the fit) is rare in course projects and should be stated, because it makes the negative results credible rather than embarrassing.
10. **Static health within a rollout (D16, D55).**
    - **Frame:** this is a modelling choice supported by fault-injection data. The IBM post-hoc replay shows its cost: a slow reaction to onset after calm windows. A latent-onset health transition is the natural future-work extension (also a candidate AA229 extension).
11. **Synthetic evaluation (staff question #3).**
    - **Frame:** no public canary dataset with labelled bad releases exists (data-search logs, D44, D51). The simulator's noise is fitted with a held-out split, and the error channel passes.
12. **Silent bugs set a harm floor that no policy beats** (4.4 of 4.6 outage-min).
    - **Frame:** this is a strength of the analysis (identifiability). Keep the Pareto annotation (D50).
13. **Prices are assumed** (value of shipping 0.25, in-flight cost).
    - **Frame:** SARSOP wins at all 18 prices. Name the smallest margin (cheap mild bugs, +0.33 to +0.37).
14. **Proposal items not delivered.**
    - **Frame:** define "resilience" as harm in outage-minutes, or drop the word. Say that resource utilisation was left out because the public sources give only errors and latency. Note that three health states became four (silent), and why.
15. **Tuned observation alphabet** (staff question #20: tuning the discretisation might look like tuning to the test).
    - **Frame:** it is tuned on a separate seed like every baseline's threshold, with the fixed 9-symbol SARSOP reported beside it. That SARSOP still beats every rule (+0.44 to +0.70 below tuned SARSOP; SPRT is +1.43 to +1.69 below).
16. **No online solver (POMCP) on continuous telemetry, no adversarial search** (ch. 14).
    - **Frame:** future work. Do not start.

**Housekeeping (about 30 min):**
- the AI disclosure at the end must cover heavy AI use for code, data search and figures, and state that the prose is the student's own (D7; staff question 7);
- cite the SARSOP_jll v0.96.1 build (staff question 8);
- hedge novelty as "to our knowledge" (staff question 17);
- remove the template running head;
- fix the stale 15% docstring;
- check Ed and Gradescope for any status-update feedback before drafting.

### Inferences
- With about 16 days left, Project 3 due 20 Nov and Thanksgiving week, the realistic budget is items 1–6 plus housekeeping. Item 7 is the only experiment worth considering, and only with a hard stop of about 28 Nov.
- The two clearest risks to the grade:
  - (a) a reader concludes "the gain is tiny and vanishes on real data". Counter it with operational units and the ablation ladder.
  - (b) unexplained figure oddities (item 5).

### Gaps
- Whether staff answered any status-update questions is unknown; they would change items 4, 9 and 11.
- I did not verify the cause of the 50%-stage "hold at healthy" region. It is flagged as a check, not as a bug.

---

## Q4. What is most impressive per page, and which results and figures are strongest?

### Takeaway
For a 4–6 page paper, the highest value per page comes from:
- (1) a half-page formulation with one schematic;
- (2) one main table in operational units, including the documented defaults, the tuned rules, QMDP/FIB and the ablation ladder;
- (3) the Pareto plot ("no rule setting is both faster and less harmful");
- (4) the policy maps or belief traces, to show why;
- (5) one robustness figure (misspecification regret or sweep margins);
- (6) the real-vs-simulated false-alarm figure as the honest limitation.

Iteration 3–4 numbers, T3 and the price table fit in one sentence each, or in an appendix.

### Cited Findings
- **Pareto plot** (`figures/paper/iter5/pareto.png`): 450 rule settings per drift, 7 defaults, and SARSOP at 15 harm weights; "no rule setting is both faster and less harmful". It directly answers "better, or just a different taste?" — `results/iter5_findings.md` §9
- **Policy maps** (`figures/paper/iter5/policy_maps.png`): per-stage action regions on the belief simplex for both drifts. The course explicitly rewards a "belief or policy visualisation" (`past_projects.md` Q4).
- **Belief traces** (`figures/paper/iter5/belief_traces_drift_0.0373.png`): 20 healthy releases all ship; 20 mild-bug releases are all rolled back within about 10–55 minutes; the floor from silent bugs is visible. Easy to read for a non-specialist.
- **Robustness:**
  - `figures/paper/iter5/misspec_regret.png`: 24/26 pre-registered worlds won, 0 lost;
  - `sweep_margins.png`: 22/24 won, 2 ties;
  - `cost_margins.png`: 18/18.

  Source: `results/iter5_findings.md` §2, 3, 8
- **Realism check:** `figures/paper/iter5/real_false_alarms.png` (T1) — `results/iter5_findings.md` §4
- **Rigour that costs one sentence:**
  - common random numbers with paired 95% intervals;
  - 1,500 evaluation releases per health state on a separate seed from 200 tuning releases;
  - oracle tuning changes nothing (+1.40 vs +1.43);
  - SARSOP gap < 0.05%;
  - Tiger reproduced (19.371).

  Source: `results/iter5/tables.md` §1–2; `CLAUDE.md`; `results/iter3_findings.md` "Setup"

### Inferences
- **Figure legibility:** the Pareto figure is two panels with many annotations and a wide legend. In a two-column template it will be hard to read. Consider:
  - one panel (drift 0.0373) in the body, the other in the appendix;
  - a zoom inset on the SARSOP cluster, which is a small blob at 25–29 minutes.

  Likewise, show the policy maps for one drift only, or only stages 1/10/25/50.
- Merge the sweep, price and misspecification margins into one forest plot of "SARSOP minus best rule ± CI" across all 70 conditions, coloured by test type. That saves about half a page and makes the "never loses" claim in one glance.
- `information_by_stage.png` (why higher stages are more informative) is a good supporting figure for "why holding and stepping up are an information decision", if space allows.
- What a grader is likely to find most impressive, in order:
  1. the Pareto dominance;
  2. the QMDP/FIB failure plus the B7 ablation (deep course content: why point-based planning matters when information gathering matters);
  3. the pre-registered realism tests with honest negative results;
  4. the policy maps.

  The multiple real datasets impress less per page than one well-explained calibration result.

### Gaps
- I did not inspect `misspec_regret.png`, `sweep_margins.png`, `cost_margins.png` or `information_by_stage.png` visually in this session. Their legibility at column width is unchecked.
- The page budget depends on the template (two-column IEEE or AAAI holds much more than NeurIPS) and on staff question 6.
