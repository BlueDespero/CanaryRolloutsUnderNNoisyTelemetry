# How strong short applied POMDP / decision-making papers are structured and written: conventions and a section template for the 4–6 page AA228/CS238 canary paper (research notes, 18 Nov 2026)

Scope and method. These notes combine the repository's earlier course research with new reading.
- Earlier course research: `research_notes/Canary rollout POMDP project plan/past_projects.md` (14 public AA228 papers read in full), `course_requirements.md` (the rubric, quoted verbatim on 11 Nov), `textbook_methods.md` (a page map of *Algorithms for Decision Making*, "AFDM"), and `research_notes/Improving the canary POMDP paper/*.md` (the 18 Nov audit and the presentation notes).
- New reading: Peyton Jones's slides, read in full as a PDF from microsoft.com; three arXiv papers read in full (Sunberg & Kochenderfer, ICAPS 2018; Julian, Kochenderfer & Owen, ACAS Xu; Kurniawati's POMDP-robotics review); Agarwal et al.'s "statistical precipice" paper, read in full; and search snippets for sources I could not fetch.

**Hosts that were blocked from this session.** I could not read these pages directly; claims from them come from search snippets and are marked "(snippet)":
- journals.plos.org, pmc.ncbi.nlm.nih.gov, ebi.ac.uk (Europe PMC), biorxiv.org, hal.inria.fr and stat.cmu.edu (the *Ten Simple Rules* papers);
- cs.stanford.edu and infolab.stanford.edu (Widom);
- www2.eecs.berkeley.edu (Smith; the verbatim quotes come from the earlier repo note);
- aa228.stanford.edu (the rubric; the 11 Nov verbatim copy is used);
- roboticsproceedings.org (the SARSOP paper);
- export.arxiv.org (arxiv.org itself worked).

The textbook PDF `docs/dm.pdf` is not on this machine. AFDM page references come from `textbook_methods.md`.

These are recommendations about structure and conventions only. Per `CLAUDE.md` ("Course rules"), the paper's prose must be the student's own, so nothing below is draft text.

---

## Q1. Typical section order and page budget for short applied POMDP/MDP papers and the best AA228 papers

### Takeaway
Short applied decision-making papers all follow the same arc: problem → model → method → experiments → discussion. The usual order is Intro (with contributions), Problem/Formulation, Approach (solver plus baselines), Experiments/Results, Related work (early or late), Conclusion/Limitations. Peyton Jones's budget, scaled to 6 pages, gives roughly 0.5 pages of intro, 0.5 of problem, 1 of "idea", 2.5–3 of details/results, 0.5 of related work and 0.25 of conclusions. Readable AA228 papers run 5–9 pages including references. The strongest give the full tuple with numbers, compare against baselines, and have one results table plus 2–5 plots.

### Cited Findings
- **Course specification (verbatim):**
  - "Write a 4-6 page paper ... typical conference style with an abstract, introduction, etc. State the problem ..., introduce your approach, and review the relevant literature. The experiments should be described in sufficient detail so that someone with a reasonable background in the area could reproduce your results. Show your results and discuss the conclusions that can be drawn."
  - The rubric has 10 criteria of 10 points each, plus 20 for submitting. Separate criteria cover Problem, Approach, Appropriateness of Approach, Analysis and Results, Drawings/Graphs/Tables, Discussion and Conclusion (now explicitly "limitations, assumptions, and future work"), References, Structure, Writing Quality and Abstract.
  - Source: [AA228 Final Project](https://aa228.stanford.edu/final-project/), via `research_notes/Improving the canary POMDP paper/grading_and_gap_audit.md` Q1 and `research_notes/Canary rollout POMDP project plan/course_requirements.md`.
- Six of the ten quality criteria (60 of 100 points) concern communication, not substance. — `research_notes/Improving the canary POMDP paper/grading_and_gap_audit.md` Q1 (inference from the rubric)
- Whether references and appendices count toward the 6 pages is an open staff question (Q6). The default assumption is that references are excluded and an appendix is allowed but not graded. — `docs/staff-questions.md` row 6
- **Peyton Jones's conference-paper structure and budget (verbatim from the slides):**
  - "Title (1000 readers) • Abstract (4 sentences, 100 readers) • Introduction (1 page, 100 readers) • The problem (1 page, 10 readers) • My idea (2 pages, 10 readers) • The details (5 pages, 3 readers) • Related work (1-2 pages, 10 readers) • Conclusions and further work (0.5 pages)".
  - Narrative flow: "Here is a problem • It's an interesting problem • It's an unsolved problem • Here is my idea • My idea works (details, data) • Here's how my idea compares to other people's approaches".
  - Source: [Peyton Jones, "How to write a great research paper" (slides PDF)](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/07/How-to-write-a-great-research-paper.pdf)
- **Sunberg & Kochenderfer (ICAPS 2018, a Kochenderfer-group POMDP paper), section order:**
  - 1 Introduction, ending in a "This paper proceeds as follows" roadmap;
  - 2 Prior Work, placed early;
  - 3 Background (POMDPs, MCTS);
  - 4 Algorithms (with theory);
  - 5 Experiments, one subsection per domain (Laser Tag, Light Dark, Sub Hunt, Van Der Pol Tag), with a single "Table 1: Experimental Results";
  - Conclusion.

  The arXiv version is 13 pages including appendices. — [arXiv:1709.06196](https://arxiv.org/abs/1709.06196) (read in full)
- **Julian, Kochenderfer & Owen (ACAS Xu policy compression, a Kochenderfer-group applied paper), section order:**
  - I Introduction, which already states the headline result ("reduces the required memory by a factor of 1000 ... improves the performance ... on most performance metrics");
  - II Score Table (the existing MDP-derived policy);
  - III Baseline Table Regression Methods;
  - IV–VI Method and its refinements;
  - VII Results;
  - VIII Conclusions.

  13 pages, journal length. — [arXiv:1810.04240](https://arxiv.org/abs/1810.04240) (read in full)
- **Kurniawati's POMDP-and-robotics review, structure:** 1 Introduction; 2 The Problem and POMDP Formulation; 3 Solvers; 4 Applying POMDPs to Physical Robots (4.1 Software, 4.2 Implementation Tips, 4.3 Some Notes on the POMDP Models); 5 Discussion; 6 Conclusion. — [arXiv:2107.07599](https://arxiv.org/abs/2107.07599) (read in full)
- **Venue page limits.**
  - AAAI-26 main track: 7 content pages plus 2 pages only for acknowledgements, ethics and references.
  - IAAI (deployed applications) track: 8 pages. "Emerging Applications" track: 6 pages.
  - Source: [AAAI-26 submission instructions](https://aaai.org/conference/aaai/aaai-26/submission-instructions/) and [IAAI-26 call](https://aaai.org/conference/aaai/aaai-26/iaai-26-call/) (snippet)
  - So 6 pages is an AAAI "emerging application" length paper, and the AA228 4–6 pages sits just under a full AAAI paper.
- **Past AA228 papers (public 2018–2020 sample):**
  - Typical length is 5–9 pages including references.
  - The better papers define the full tuple with numbers, compare one or more course solvers against simple baselines in simulation, and report a results table plus 2–5 plots. Weaker papers skip baselines and quantitative evaluation.
  - Source: `research_notes/Canary rollout POMDP project plan/past_projects.md` Q2
- **The best solo exemplar, P8 (go-around decision, MDP).** It is 10 pages including a 2-page appendix, and it is the closest structural analogue (continue vs abort under risk). It has:
  - a strong motivation section with cited statistics;
  - all transition and reward matrices in an appendix;
  - policies shown as state→action tables;
  - 500 simulations per procedure with common starting states;
  - outcome breakdowns in domain units (crashes, go-around rates);
  - 6 figures, 4 tables and about 15 references.

  Source: [final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf), via `past_projects.md` P8
- P2 (glucose monitoring POMDP, 5 pages) is a compact template: an asymmetric cost table, Always/Never baselines, 1 table and 1 figure. But it has only 1 reference and no related-work section. — [final151](https://web.stanford.edu/class/aa228/reports/2019/final151.pdf), via `past_projects.md` P2

### Inferences
**Recommended section template for 6 pages.** The template assumes a two-column (AAAI or IEEE) layout, with references, the AI disclosure and any appendix outside the 6 pages until staff answer Q6. Page figures are budgets, not targets.

| # | Section | Budget (pages) | Must contain | Rubric line it serves |
|---|---|---|---|---|
| 0 | Title + abstract | 0.2 | A title naming the decision and the method. An abstract of about 150–200 words that tells the whole story, including 2–3 headline numbers in operational units (see Q5). | Abstract |
| 1 | Introduction | 0.6–0.75 | One concrete motivating example (a release that looks fine at 1% and breaks at 50%). Why it is hard: noisy telemetry, small samples at low stages, asymmetric costs. Why naive rules fail. A **bulleted contributions list**, each item forward-referencing a section or figure. One short positioning paragraph. | Problem Clearly Stated |
| 2 | Problem and POMDP formulation | 0.9–1.0 | A model diagram (`figures/paper/iter5/model_diagram.pdf`), a tuple table (Q2), the reward/harm table, and the main parameter values with their sources. | Problem; Approach |
| 3 | Approach: solver, validation and baselines | 0.6–0.75 | Why SARSOP and why a POMDP at all (QMDP/FIB failure, B7 ablation). The validation evidence (Tiger, bounds gap). The baseline suite and how each was tuned (Q3). | Approach; Appropriateness |
| 4 | Experimental protocol and calibration | 0.4 | Data and the pre-registered fit/test split; simulator; seeds (tuning vs evaluation); common random numbers; metrics; the statistical procedure in one paragraph. | Analysis (metrics "clearly described"); reproducibility sentence of the spec |
| 5 | Results | 1.75–2.0 | One headline table, the Pareto figure, one "why" figure (policy maps or belief traces), and one robustness figure (forest plot of margins). Per-health-state breakdown. | Analysis and Results; Drawings |
| 6 | Real-data tests, limitations and threats to validity | 0.4–0.5 | The four real-data tests, including neutral or negative results, and threats to validity (Q4). | Discussion (limitations, assumptions) |
| 7 | Related work | 0.3–0.4 | Canary/progressive-delivery tools, sequential testing (SPRT, CUSUM), POMDP applications and solvers. Cite all software. | References/Prior Work |
| 8 | Conclusion and future work | 0.2–0.25 | The answer to the question posed, the limits of that answer, and 2–3 concrete next steps (for example mid-rollout onset, online planning). | Discussion and Conclusion |
| — | After the references | — | The AI-use disclosure (required "at the end of your written report"), the reproducibility statement (repo, commit, commands), and an optional appendix (full parameter table, extra figures). | Course policy; reproducibility |

- Proportions come from Peyton Jones's budget (intro ≈ 9% of the paper, problem ≈ 9%, idea ≈ 18%, details/results ≈ 45%, related work ≈ 9–17%, conclusions ≈ 4.5%), scaled to 6 pages. The results share is pushed up because the rubric weights "Analysis and Results" and "Clarity of Drawings, Graphs, Tables" separately.
- Related-work placement is a free choice, and both orders appear in strong papers. Sunberg puts it second; Peyton Jones argues for near the end. For this paper, "near the end" fits better: the reader must first understand canary rollouts before a comparison with Kayenta and SPRT makes sense. The introduction should still carry a two- or three-sentence positioning so that the "review the relevant literature" requirement and Smith's "Is the author aware of related ... work?" are met early.
- The material does not fit in 6 pages. Iteration 3–4 numbers, the price sweep, T3, the tuning-seed spread and the full parameter table belong in one sentence each, a forest plot, or the appendix (consistent with `grading_and_gap_audit.md` Q4).

### Gaps
- No official Kochenderfer/SISL writing guide was found. A student page, "Duncan's Elements of Style", says it is "largely inspired by the feedback and style guidelines of Mykel Kochenderfer". I did not fetch it (search snippet only). — [simplygeometry.pages.dev](https://simplygeometry.pages.dev/writing/duncans-elements-of-style/)
- I could not check the ICAPS 2026 or IJCAI 2026 page limits (no search result). I did not read a short ACAS X conference paper (for example a DASC paper). The ACAS Xu paper used here is journal-length.
- The 2023–2025 AA228 papers are behind Stanford login (`past_projects.md` Q1), so "best recent paper" evidence stops at 2020.
- Whether references count toward the 6 pages is unresolved (`docs/staff-questions.md` Q6).

---

## Q2. How to present a POMDP formulation compactly (tuple table, parameter table with sources, AFDM notation)

### Takeaway
State the model once, compactly: a diagram, a single tuple table using AFDM notation (𝒮, 𝒜, 𝒪, T(s′|s,a), O(o|a,s′), R(s,a), γ), a reward/cost table in domain units, and a parameter table where every number has a source (data fit, documentation or assumption). Strong past papers and Kochenderfer-group papers put full matrices in an appendix, and they say plainly which numbers are invented and which are fitted.

### Cited Findings
- **AFDM notation.**
  - The POMDP data structure (Algorithm 19.1, p. 381) has fields γ, 𝒮, 𝒜, 𝒪 (observation space), T, R, O (observation function) and TRO (a generative sampler).
  - The observation model is written O(o | a, s′).
  - The belief update is eq. (19.7): b′(s′) ∝ O(o | a, s′) Σ_s T(s′ | s, a) b(s).
  - The belief-MDP reward is eq. (20.1): R(b, a) = Σ_s R(s, a) b(s).
  - Source: `research_notes/Canary rollout POMDP project plan/textbook_methods.md` §1 (citing `docs/dm.pdf` pp. 381–384, 407–408)
- The repo's arrays follow the same convention: `T[a,s,s']`, `O[a,s',o]`, `R[s,a]`. — `CLAUDE.md`, "Code map" (`src/canary/pomdp.py`)
- AFDM modelling advice worth citing when justifying observation noise: "it is generally advisable to use simplified models with more diffuse distributions to help prevent overconfidence" (§19.2, p. 383). It also advises avoiding zero-probability observations (Ex. 19.9, p. 400). — `textbook_methods.md` §1
- **Kurniawati on modelling.**
  - A POMDP model "consist[s] of six components. The state, action, and observation spaces are generally easy to define. However, the transition, observation, and reward functions are indeed harder to define".
  - These can come from "a relatively conservative estimate, learn[ed] from data, or a combination of both".
  - Setting rewards "to reflect desirability of being in a state, rather than as heuristics" makes them easier to set.
  - Policies from "very rough" models learned from little data reached a 100% success rate, against 35% without uncertainty reasoning.
  - Source: [Kurniawati, arXiv:2107.07599 §4.3](https://arxiv.org/abs/2107.07599)
- Kurniawati also answers the common reviewer worry about the Markov assumption: "the POMDP policy actually accounts for the entire history because a POMDP policy maps beliefs to actions, and beliefs are sufficient statistics of the entire history". — [arXiv:2107.07599 §4.3](https://arxiv.org/abs/2107.07599)
- **Sunberg & Kochenderfer describe each test domain in one paragraph,** with inline formal pieces (state type, action set, reward values, observation distribution such as "normally distributed with standard deviation σ = |s − 10|"). They mark each domain's state/action/observation spaces as continuous or discrete with a "(D, D, C)" code in the results-table header. — [arXiv:1709.06196 §5, Table 1](https://arxiv.org/abs/1709.06196)
- **Julian et al. present the decision model through its geometry figure** ("Fig. 1. Geometry for ACAS Xu horizontal logic table") and its state variables, then the metrics. — [arXiv:1810.04240 §II](https://arxiv.org/abs/1810.04240)
- **Past AA228 papers.**
  - P8 put every transition and reward matrix in a 2-page appendix and said openly that "transition likelihoods are exaggerated for simulation purposes".
  - P4 justified its transition probabilities verbally.
  - P1 admitted its 10× cost factor was arbitrary.
  - Source: `past_projects.md` P1, P4, P8
- Rubric "Writing Quality": "Terms are properly defined and there is no unnecessary jargon." — `course_requirements.md`
- Open staff question 10: whether to present the model as a mixed-observability POMDP (MOMDP), since the stage is fully observed. — `docs/staff-questions.md` row 10

### Inferences
- **Tuple table.** Use one row per element (𝒮, 𝒜, 𝒪, T, O, R, γ / horizon) and three columns: symbol, definition for this problem, and size or value. For example, 𝒮 = health × stage. The code builds |HEALTH| × (number of live stages + 2) states (`n_stages` and `state_names` in `src/canary/models/canary.py`). With 4 health states and the 5 live stages 1/5/10/25/50%, plus 100% and RolledBack, that is 4 × 7 = 28. The "21 states" in `CLAUDE.md` dates from the 3-health model, so take the final count from the model actually used.
  - State once that health is static and stage is fully observed, and say why that matters: the belief is a point on a 3-simplex per stage, which is what makes the policy maps possible.
  - If the MOMDP framing is used, a single sentence and a citation to Ong et al. suffice.
- **Notation.** Use AFDM's T(s′ | s, a), O(o | a, s′) and R(s, a) exactly. Graders know them from lecture, and the code arrays already match. Write the belief update as AFDM eq. (19.7) and cite it, rather than re-deriving it.
- **Parameter table with sources.** Give each parameter a "source" column with three kinds of entry: fitted (dataset + fit/test split), documented (tool docs or SRE literature), and assumed (with the sensitivity sweep that covers it). This answers Smith's "What are the assumptions? How realistic are they? ... How sensitive are the results to the assumptions?" in one table. The full table can go in the appendix if space is short; keep the 5–8 parameters that drive results in the body.
- **Rewards in domain units.** Express the reward and harm terms in user-facing units (outage-minutes, D48). Say what the harm weight trades off, as P2's cost table does. Mark priced terms (for example the cost of a false rollback) as assumptions with the sweep that varies them.
- **Observation alphabet.** Explain the discretisation (likelihood-ratio/z-statistic symbols, tuned alphabet, D35) in one or two sentences plus a pointer to the appendix. It is a design choice graders will ask about.

### Gaps
- `docs/dm.pdf` is absent here, so I could not check the exact AFDM typography: for example whether the book writes O(o | a, s′) with a calligraphic O for the space and plain O for the function. Check against the book before typesetting.
- I did not find a published short applied POMDP paper that uses a single "tuple table". This convention comes from course practice and P8-style appendices, not from a cited exemplar.

---

## Q3. How to present solver choice and validation, baselines and the experimental protocol

### Takeaway
Applied POMDP papers justify the solver by the problem's structure and then show it worked: a known benchmark reproduced, bounds or a convergence gap, and a failure of simpler approximations that explains why the full solver is needed. Baselines must be credible versions of what practitioners use, tuned on separate data. The protocol paragraph names the number of runs, the seeds, the paired design and what the ± means. That is what Smith's referee questions and the course's reproducibility sentence check.

### Cited Findings
- **Sunberg & Kochenderfer explain why approximate solvers fail with a mechanism.** Collapsed particle beliefs make "the solutions obtained resemble QMDP policies, and there is no incentive for information gathering". The Light Dark figure caption names that behaviour ("POMCPDPW displays QMDP-like behavior: it is unable to localize well enough..."). — [arXiv:1709.06196 §1, Fig. 3](https://arxiv.org/abs/1709.06196)
- **P5 (AA228 2018) explained QMDP's failure the same way:** it "assumes that all uncertainty regarding the state will disappear in the next time step". It also ran an out-of-sample check on 10 new seeds after tuning and acknowledged the overfitting. — `past_projects.md` P5
- **Julian et al. compare against "baseline table regression methods"** before their method, and evaluate everything with "standard safety and operational performance metrics ... calculated by simulating millions of encounters". They also say what simulation cannot show: "simulations are not enough to guarantee the network will behave correctly in all possible states", which points to formal verification as future work. — [arXiv:1810.04240 §I, §VII](https://arxiv.org/abs/1810.04240)
- **Smith's referee questions that classmates must answer (verbatim):**
  - "Is the simulation methodology described in sufficient detail to convince the reader that the results are valid? If the simulation is stochastic, are confidence intervals on the results given?"
  - "did he simulate the original system or a plausible model of it, or did he simulate his approximate mathematical model of the system?"
  - "data is available, but the author is using a random number driven simulation, with unrealistic parameters."
  - Source: [Smith 1989 §4](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf), via `course_requirements.md` (host blocked this session)
- The rubric's "Adequacy of References" requires "citations ... for any algorithms and software not developed in the scope of the project". Staff question 8 proposes citing Kurniawati et al. 2008, APPL and SARSOP_jll v0.96.1. — `course_requirements.md`; `docs/staff-questions.md` row 8
- **AFDM ch. 14 (Policy Validation)** has sections 14.1 Performance Metric Evaluation, 14.2 Rare Event Simulation, 14.3 Robustness Analysis and 14.4 Trade Analysis. The project already maps onto 14.1–14.4: paired intervals, stratification by health, 28 wrong-model worlds, price sweeps and the Pareto plot. — `grading_and_gap_audit.md` Q1, citing [AFDM ch. 14 (snippet)](https://users.aalto.fi/~ltuuri/apu/decisions/files/chapter-14.pdf)
- **Validation evidence the repo already has:**
  - Tiger reproduced (1.933 at γ = 0.75, 19.371 at 0.95);
  - SARSOP gap < 0.05%;
  - 1,500 evaluation releases per health state on a separate seed from 200 tuning releases;
  - oracle tuning changes nothing (+1.40 vs +1.43).
  - Source: `CLAUDE.md` "Code map"; `grading_and_gap_audit.md` Q4 (citing `results/iter5/tables.md`)
- **Agarwal et al. on interval reporting** (Table 1, Remark in §3):
  - recommend "Interval estimates via stratified bootstrap confidence intervals" over point estimates;
  - "when CIs overlap, properly accounting for uncertainty entails computing CIs for score differences";
  - "we recommend using confidence intervals for measuring the uncertainty in results and showing effect sizes ... we emphasize using statistical thinking but avoid statistical significance tests (e.g., p-value < 0.05) because of their dichotomous nature".
  - Source: [Agarwal et al., NeurIPS 2021, arXiv:2108.13264](https://arxiv.org/abs/2108.13264) (read in full)

### Inferences
- **Solver paragraph (Approach section).** Make three moves.
  1. Why offline point-based: the model is tiny, so a near-exact offline policy is possible and checkable.
  2. Why SARSOP specifically: a standard, cited solver with upper and lower bounds.
  3. How we know it worked: Tiger reproduced, final relative gap, alphabet tuning on the tuning seed only.

  Then give the "why not simpler" evidence in the Sunberg/P5 style: QMDP over-holds because it assumes the state is revealed next step, FIB fails, and the B7 belief-only ablation is a rung of the ablation ladder. This is the strongest material for the "Appropriateness of Approach" rubric line. The mechanism must be stated, not only the numbers.
- **Baselines paragraph.**
  - A compact table: tool → its real decision rule → tuned parameters → tuning target. It covers Flagger, Argo, CodeDeploy, SLO burn rate, Kayenta-style, SPRT, CUSUM and the belief threshold.
  - Say that each rule's documented default is reported alongside its tuned version. The defaults show the practitioner status quo; the tuned versions show the fairest possible comparison.
  - Say that tuning used one seed and reporting a disjoint seed (as P5 learned the hard way).
  - Say that "oracle tuning" (tuning on the evaluation seed) changes nothing. Define the term at first use, per `CLAUDE.md` "How to write for the user".
- **Protocol paragraph (one paragraph, numbered facts):**
  - the evaluation releases per health state;
  - common random numbers across policies, with the reason: paired differences cancel shared noise, so smaller gaps are detectable;
  - 95% paired confidence intervals on differences, which is exactly Agarwal et al.'s "CIs for score differences";
  - the Holm correction for the family of comparisons, and TOST for "no worse than" claims, each with one plain-words gloss. TOST is "two one-sided tests", a check that a difference sits inside a pre-set equivalence margin;
  - the pre-registration of the fit/test split and the test worlds.

  Lead with effect sizes and intervals. Treat Holm/TOST as supporting statements, not the headline, since Agarwal et al. warn against dichotomous significance.
- **Answer Smith's "approximate model" question explicitly.** The misspecification worlds and the real-data tests are exactly where a policy is judged in a world it was not solved in. Give that its own sentence in the protocol, not only in results.
- **Reproducibility statement** (after the conclusion or in a footnote): the repo URL, the commit hash or tag, the one-line commands that regenerate every table and figure (`make_figures.py`, `run_iter2.py` etc. under `CANARY_CALIBRATION=iter5`), the SARSOP binary version, and the runtime. The course spec asks that "someone with a reasonable background ... could reproduce your results".

### Gaps
- I could not open the SARSOP paper (roboticsproceedings.org blocked), so I could not check how Kurniawati, Hsu & Lee report bounds, gaps and timing in their tables.
- I found no AAAI/ICAPS applied-POMDP paper that uses Holm or TOST. These are borrowed from clinical/psychology statistics practice, so a one-line gloss and a citation are needed.

---

## Q4. How to report results: headline table, captions, intervals, units, per-state breakdowns, negative results, limitations, threats to validity, reproducibility

### Takeaway
Use one results table in operational units, with every number carrying an interval and its meaning stated. Captions should state the takeaway first and then explain how to read the figure. Break results down by the true hidden state. Report neutral and negative real-data results plainly, with the reason they happened. End with explicit limitations and threats to validity. Kochenderfer-group papers report safety and operational metrics as probabilities from many simulated encounters, and they explain behaviour with policy plots.

### Cited Findings
- **Julian et al. evaluate with operational probabilities rather than a reward score:** "1) P(NMAC): the probability of a near mid-air collision 2) P(Alert) ... 3) P(Reversal) ... 4) Relative Runtime". They summarise these in a single "Table I" and use "policy plots" to compare the original and the compressed policy across the state space (Figs. 10–14). — [arXiv:1810.04240 §IV–VII](https://arxiv.org/abs/1810.04240)
- **Sunberg & Kochenderfer report one table:** "Table 1: Experimental Results", mean reward from 1000 simulations per solver per domain, as "value ± value". The table and caption text I read define the (D/C) codes and the superscript D but do not say whether ± is a standard error or a CI. That is a common omission worth avoiding. — [arXiv:1709.06196 Table 1](https://arxiv.org/abs/1709.06196)
- **Their Fig. 3 caption leads with the behaviour, not the axes:** "POMCPOW travels to the light region and accurately localizes before moving to the goal. POMCPDPW displays QMDP-like behavior". — [arXiv:1709.06196 Fig. 3](https://arxiv.org/abs/1709.06196)
- **Agarwal et al.:** point estimates "obscure" uncertainty. They report interval estimates, use performance profiles (score distributions) when the per-task picture matters, and caution that "lack of statistically significant results does not demonstrate the absence of effect". — [arXiv:2108.13264](https://arxiv.org/abs/2108.13264)
- **Rougier, Droettboom & Bourne, "Ten Simple Rules for Better Figures" (PLOS Comput Biol 2014).** Rule 1 is "Know Your Audience", rule 2 "Identify Your Message", rule 3 "Adapt your figure to the support medium". The other rules cover not trusting software defaults, using colour effectively, not misleading the reader, avoiding chartjunk, and "message trumps beauty". — [lecture slides summarising the paper (snippet)](https://nhat-le.github.io/files/Peer_lecture_120817.pdf); [Nature news on the paper (snippet)](https://www.nature.com/articles/nature.2014.15999.pdf); the paper is [PMC4161295](https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295) (host blocked)
- An earlier repo note records Rougier et al. as recommending captions "that explain how to read the figure". — `research_notes/Improving the canary POMDP paper/practitioner_value_and_presentation.md` §3 (I could not re-verify this; source host blocked)
- **Rubric, "Clarity of Drawings, Graphs, Tables":** "The drawings, graphs and tables included support the points that are made in the paper ... Complex concepts that require diagrammatic or visual presentation are appropriately presented." — `course_requirements.md`
- **Rubric, "Quality of Discussion and Conclusion":** "The conclusions follow logically from the presented results ... The conclusion also includes discussion of limitations, assumptions, and future work" (the last sentence is new since 2024). — `grading_and_gap_audit.md` Q1
- **Smith on why and assumptions:** "Is there an adequate discussion of 'why' these results were obtained?" and "Are the figures and tables well labeled? Are the figures legible?" — [Smith 1989 §4](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf) via `course_requirements.md`
- **Honest negative results in past AA228 papers:** P9 reported that base MCTS "performed poorly"; P7 admitted it had no quantitative evaluation (the cautionary case); P6's evaluation could not discriminate between solvers, so the authors fell back on runtime. — `past_projects.md` P6, P7, P9
- **Peyton Jones:** "Acknowledge weaknesses in your approach", and "Giving credit to others does not diminish the credit you get from your paper". — [Peyton Jones slides](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/07/How-to-write-a-great-research-paper.pdf)
- **Julian et al. close Results with a scoped limitation:** "simulations are not enough to guarantee the network will behave correctly in all possible states". — [arXiv:1810.04240 §VII](https://arxiv.org/abs/1810.04240)
- The strongest per-page figures in this project, and suggested merges, are already analysed: Pareto, policy maps or belief traces, a single forest plot of all margins, and the real-vs-simulated false-alarm figure as the honest limitation. — `grading_and_gap_audit.md` Q4; `practitioner_value_and_presentation.md` §3–4

### Inferences
- **Headline table.**
  - Rows: SARSOP (tuned alphabet), SARSOP with the fixed 9 symbols, QMDP, FIB, the B7 belief threshold, and the best tuned rule plus each tool's documented default.
  - Columns in operational units: % of bad releases shipped (split into mild, critical and silent), % of healthy releases wrongly rolled back, minutes to ship a healthy release, and outage-minutes per 100 releases. Optionally add the paired difference to SARSOP with a 95% CI.
  - Say in the caption what ± is, how many releases, which seed, and that intervals are paired.
  - Use this table instead of a bare reward score. `CLAUDE.md` "How to write for the user" asks for exactly these units, and Julian et al.'s P(NMAC)/P(Alert) style is the Kochenderfer-group precedent.
- **Per-health-state breakdown.** Have the table, or a small companion panel, split results by the true hidden health. Averages over a 5% bad-release prior hide what happens to the rare critical bugs. This matches AFDM §14.2 (rare-event stratification) and the plan's evaluation rule.
- **Captions.** The first sentence is the takeaway (Sunberg Fig. 3 style). The second explains how to read the figure (axes, colours, what a point is). The third gives the n and what the interval means. Each figure should support exactly one claim from the contributions list (Peyton Jones: "the paper substantiates the claims you have made").
- **Figure set for 6 pages, at most 4–5 in the body:**
  1. a model/rollout diagram;
  2. the Pareto speed-vs-harm plot, one panel in the body;
  3. the policy maps (selected stages) or belief traces, to explain why;
  4. a forest plot of SARSOP-minus-best-rule margins across sweeps, prices and misspecification worlds;
  5. optionally, real vs simulated false alarms (T1).

  Put the rest in the appendix.
- **Negative and neutral real-data results.** Give each of T1–T4 one row in a small table: what was tested, the pre-registered pass criterion, the outcome (pass, fail or inconclusive), and the likely reason. The reason for the IBM result, for example, is the mid-rollout onset the model omits (see `method_extensions.md`). Pre-registration makes a failed test credible rather than embarrassing. Agarwal et al.'s point that "no significant difference" is not "no effect" applies to inconclusive tests.
- **Limitations and threats to validity.** Use a short labelled list:
  - internal (simulator = model family; tuning-seed overfitting, addressed by the seed split and oracle tuning);
  - construct (outage-minutes as harm; the priced costs);
  - external (public datasets ≠ any single company's telemetry; static health within a rollout).

  Each item names what was done about it and what is left. This covers the rubric's "limitations, assumptions" sentence and Smith's "How sensitive are the results to the assumptions?".
- **The "why" discussion.** Results should not stop at "SARSOP wins". One paragraph should tie the win to a mechanism visible in a figure: holding at low stages where telemetry is uninformative, stepping up to buy information, and rolling back once belief crosses a stage-dependent line. Smith asks for this explicitly, and Sunberg's paper models it.

### Gaps
- I could not fetch the full Rougier et al. text to quote the caption rule verbatim. The rule list above is partly from secondary summaries.
- I found no published guidance specific to presenting pre-registered negative results in CS/AI decision-making papers. The advice above is extrapolated from general sources.

---

## Q5. What the writing-advice sources say about abstracts, introductions (contribution bullets), related-work placement and conclusions

### Takeaway
The sources agree:
- one central idea or contribution;
- an abstract that tells the whole story (Peyton Jones: 4 sentences);
- a short introduction that states the problem with a concrete example, says why it is hard and unsolved, and lists refutable contributions as bullets that forward-reference the evidence (no "the rest of this paper is organised as" paragraph);
- related work placed where it does not get between the reader and the idea;
- context-content-conclusion structure at every scale;
- a conclusion that says how the gap was filled, its limits, and what comes next.

### Cited Findings
- **Peyton Jones (verbatim, slides):**
  - One idea: "Your paper should have just one 'ping': one clear, sharp idea"; "Make certain that the reader is in no doubt what the idea is. Be 100% explicit".
  - Introduction: "The introduction (1 page): Describe the problem • State your contributions ...and that is all"; "Use an example to introduce the problem"; and the "Molehills not mountains" example contrasting generic importance claims with a concrete buggy-program example.
  - Contributions: "Write the list of contributions first • The list of contributions drives the entire paper: the paper substantiates the claims you have made"; "Do not leave the reader to guess what your contributions are! Bulleted list of contributions"; "Contributions should be refutable" (example: "We prove that the type system is sound ... (Section 4)" rather than "We study its properties").
  - Evidence: "Check each claim in the introduction, identify the evidence, and forward-reference it from the claim"; "'Evidence' can be: analysis and comparison, theorems, measurements, case studies".
  - No roadmap paragraph: "Not: 'The rest of this paper is structured as follows...' Instead, use forward references from the narrative in the introduction."
  - Related work: "Related work: later". If it comes first, "the reader knows nothing about the problem yet; so your (highly compressed) description of various technical tradeoffs is absolutely incomprehensible", and "describing alternative approaches gets between the reader and your idea". Also "Be generous to the competition".
  - Intuition first: "Conveying the intuition is primary, not secondary"; "Introduce the problem, and your idea, using EXAMPLES and only then present the general case"; "Do not recapitulate your personal journey of discovery ... choose the most direct route to the idea."
  - Style: active voice ("We ran 34 tests", not "34 tests were run") and simple, direct language.
  - Source for all of the above: [Peyton Jones slides PDF](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/07/How-to-write-a-great-research-paper.pdf) (read in full)
- **Widom, "Tips for Writing Technical Papers" (2006):**
  - "The Introduction is crucially important. By the time a referee has finished the Introduction, they've probably made an initial decision about whether to accept or reject the paper."
  - The introduction should answer: "What is the problem? Why is it interesting and important? Why is it hard? (E.g., why do naive approaches fail?) Why hasn't it been solved before? (Or, what's wrong with previous proposed solutions? How does mine differ?) What are the key components of my approach and results? Also include any specific limitations." It then gives a summary of contributions.
  - A clear new technical contribution should be articulated by about a quarter of the way through the paper.
  - Sources: [Widom, cs.stanford.edu (snippet)](https://cs.stanford.edu/people/widom/paper-writing.html); [Univ. of Houston COSC 6321 assignment quoting the questions (snippet)](https://www2.cs.uh.edu/~gnawali/courses/cosc6321-s25/hw4.html)
  - Caution: one search summary says the "five paragraphs" framing is a teaching adaptation and was not seen on the Stanford page. I could not fetch the page to settle this (host blocked).
- **Mensh & Kording, "Ten simple rules for structuring papers" (PLOS Comput Biol 2017, doi:10.1371/journal.pcbi.1005619):**
  - The first four rules apply to every part of a paper. The next four cover the goals of each main part. The final two cover process.
  - Rule 3 is the context-content-conclusion (C-C-C) scheme, applied at paper scale (intro = context, results = content, discussion = conclusion) and at paragraph scale (topic sentence, new content, closing takeaway).
  - Summaries say the introduction should "highlight the gap" and how the paper fills it, the abstract should run context (gap) → content (method) → conclusion (how results move the field), and the discussion should explain how the results filled the gap identified in the introduction.
  - Sources: [PMC5619685 (snippet)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5619685/); [Bohrium summary (snippet)](https://www.bohrium.com/paper-details/ten-simple-rules-for-structuring-papers/813096078399242241-10111); [lab slides (snippet)](https://Jihyuncindyhur.github.io/event/2021-1108-mensh-2021/110821_labpresentation_JH.pdf). Full text not fetched (PLOS, PMC and bioRxiv blocked).
- **Smith, "The Task of the Referee" §4 (the peer-review checklist the course uses):** its headings are "What is the author trying to do?"; "Is the goal of this paper significant?"; "Is the method of approach valid?"; "Is the actual execution of the research correct?"; "Are the correct conclusions being drawn from the results?"; "Is the presentation satisfactory?"; "What did you learn?". Sub-questions include "Does the author tell you (early in the paper) what he has accomplished?" and "Does the abstract describe the paper?". — [Smith 1989](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf), verbatim via `course_requirements.md` (host blocked this session)
- **Smith's advice to authors:** "ask yourself: how will this paper do when refereed according to the criteria given here?" — [Smith 1989 §9](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf) via `course_requirements.md`
- **Kochenderfer-group practice on the introduction.** Julian et al. state the headline quantitative result inside the introduction (a 1000× memory reduction and better performance on most metrics). Sunberg & Kochenderfer use a "This paper proceeds as follows" roadmap, so the no-roadmap rule is Peyton Jones's preference, not a universal convention. — [arXiv:1810.04240](https://arxiv.org/abs/1810.04240); [arXiv:1709.06196](https://arxiv.org/abs/1709.06196)
- Rubric, "Abstract or Overview": "There is a reasonable abstract, overview or table of contents present in the paper." — `course_requirements.md`

### Inferences (per-section conventions to check the student's own draft against)
- **Abstract** (rubric criterion; Smith "Does the abstract describe the paper?"). Four moves, one or two sentences each: context and stakes, the gap/why existing rules fall short, the approach (POMDP + SARSOP + calibrated simulator + pre-registered tests), and the result with 2–3 numbers in operational units plus the main caveat. No citations, no undefined acronyms. "SARSOP" and "POMDP" each need a gloss or must be clear from context.
- **Introduction.**
  - Open with one concrete release scenario rather than a generic "deployments are risky" claim (Peyton Jones's molehills/mountains example).
  - Answer Widom's questions in order. "Why do naive approaches fail" is where fixed thresholds and their false-alarm vs missed-bug trade-off go.
  - State the main result early (Julian et al. style) so the reader knows by the end of page 1 what was accomplished.
  - End with 3–5 refutable contribution bullets, each forward-referencing a section, table or figure. Examples of the *kind* of bullet: the formulation, the calibration with pre-registration, the comparison against tuned industry rules, the "why" analysis (ablation/policy maps), the real-data tests including failures.
  - Omit a "rest of the paper" paragraph if the bullets already forward-reference everything. It saves 3–4 lines.
- **Related work.** Short (0.3–0.4 pages), placed before the conclusion. Group it by idea, not paper by paper: (a) progressive-delivery tools and their decision rules; (b) sequential change detection (SPRT, CUSUM, quickest detection); (c) POMDP applications to monitoring, alerting and safety decisions (for example ACAS X) and the solvers used (SARSOP, QMDP, FIB). End each group with how this work differs. Be generous to the tools (Peyton Jones).
- **Results paragraphs.** Use C-C-C at paragraph scale: a topic sentence that states the claim, then the numbers with intervals from the table or figure, then a closing sentence that says what it means for the contribution bullet it supports (Mensh & Kording rule 3).
- **Conclusion.** It is not a repeat of the abstract. Say which question was answered and how firmly, name the boundary of the claim (simulator calibrated on public data; static health), and give 2–3 concrete next steps (mid-rollout onset hazard, online planning over raw telemetry, a production pilot). The rubric now requires "limitations, assumptions, and future work" in the conclusion even if a separate limitations section exists, so at least a one-sentence pointer belongs there.
- **Whole-paper check before submission.** Run Smith's seven §4 headings and Peyton Jones's "check each claim ... identify the evidence" pass over the draft. Peer reviewers will apply exactly these.

### Gaps
- I could not fetch the full text of Mensh & Kording or Rougier et al. Unverified recollection (not a finding; check it against PMC5619685 before relying on it): the Mensh & Kording rule titles may include "Focus your paper on a central contribution, which you communicate in the title", "Write for flesh-and-blood human beings who do not know your work", "Tell a complete story in the abstract", "Communicate why the paper matters in the introduction", "Deliver results as a sequence of statements, supported by figures, that connect logically to support the central contribution", and "Discuss how the gap was filled, the limitations of the interpretation, and the relevance to the field". A targeted search did not confirm these exact phrasings.
- Similarly, my recollection that Rougier et al.'s rule 4 is "Captions are not optional" was not confirmed by search.
- I found no Kochenderfer-authored writing guide. The only lead is the student-written "Duncan's Elements of Style" page (snippet only, see Q1 Gaps).
- I did not read Widom's page directly, so its exact advice on related-work placement and conclusions is unverified.
