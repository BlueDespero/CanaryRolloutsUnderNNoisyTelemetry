# Build the canary paper on IEEE two-column bones

> **Superseded on 30 Nov 2026 by `paper/SECTION-PLAN.md`.** This 18 Nov plan uses the old calibration (drift 0.0373) and an older figure set. Keep it only for its notes on the course rubric, the template choice and writing habits.

The course asks only for a **4–6 page PDF in "typical conference style with an abstract, introduction, etc."**, in the AAAI, AIAA, NeurIPS or IEEE template, uploaded to Gradescope by **Fri 4 Dec 2026, 5pm Pacific**. It is graded on a **120-point rubric**: 20 points for submitting plus ten criteria of 10 points each, and six of those ten are about communication ([AA228 Final Project page, 11 Nov verbatim copy](https://aa228.stanford.edu/final-project/)). For this project the best fit is a **two-column IEEE conference layout (`IEEEtran`, `conference` option)** with ten numbered sections. The body runs to 6.0 pages: about 1.0 page of formulation, 1.7 pages of simulation results, and 0.45 pages each for the real-data tests and for limitations. The references, the required AI-use disclosure, a short reproducibility statement and an appendix come after it, until course staff say whether those count toward the limit (open staff question 6). The skeleton below gives the body five figures and three tables, all from files already committed under `figures/paper/iter5/` and `results/iter5/`. Iteration 5 is the single headline: P(bad) 5% (the prior chance a release is bad), refitted noise, and two co-equal "main" scenarios at latency drift 0.0373 and 0.0746. Iterations 3–4 appear as one robustness row. Every bullet below is a note or a fact, not a sentence for the paper. The course requires the paper's prose to be the student's own (decision D7), so this report drafts no abstract, caption or disclosure text. Four results are post hoc and must be labelled in the paper: the "canary slower" worlds, the IBM from-start replay, every 18 Nov (D57) analysis, and the ±0.5 equivalence margin. Several related-work numbers rest on sources this project could not read in full; both lists are at the end.

## The course fixes the length, the rubric and the own-words rule, and little else

The final-project page asks for "a 4-6 page paper ... typical conference style with an abstract, introduction, etc.", with experiments "described in sufficient detail so that someone with a reasonable background in the area could reproduce your results". It allows the AAAI, AIAA, NeurIPS or IEEE templates "or ... the template of another conference of your choice" and recommends biblatex, pgfplots and TikZ ([Final Project](https://aa228.stanford.edu/final-project/)). It sets **no** font, margin, column or abstract-length rule. It does **not** say whether references, an appendix or the AI disclosure count toward the 6 pages. The syllabus requires "an AI disclosure statement at the end of your written report, identifying any AI tools used and the purpose for which each was used" ([AA228 home, LLM policy](https://aa228.stanford.edu/)). The final-project policy adds that written work, including the "final report", must be "in your own words". The paper is worth **20% of the course grade**. A solo author needs no contributions section; only groups are asked for one. The only required upload is the PDF, so the model, the parameters and the protocol must all be in the paper itself.

A caveat on sources: the course site was blocked from this session on 18 Nov. Everything above comes from the verbatim copy saved on 11 Nov, plus an 18 Nov search snippet that still matches it. Ed and Gradescope announcements were not checked.

The rubric decides where pages go. Each criterion below is worth 10 points; the third column names the sections that earn it.

| Rubric criterion (10 pts each) | What the grader looks for (verbatim key phrase) | Sections that earn it |
|---|---|---|
| Problem Clearly Stated | "Succinct and clear problem description appropriate for other members of the course" | Abstract, §1, §2 |
| Approach Clearly Stated | "Succinct and clear approach description" | §2, §3 |
| Appropriateness of Approach | "It is justified why the specific approach ... was chosen" | §3 (why a POMDP), §5.2 (ablation ladder) |
| Analysis and Results | "quantitatively analyzed according to a set of clearly described metrics ... presented as figures/tables/graphs" | §4 (metrics), §5, §6 |
| Clarity of Drawings, Graphs, Tables | "support the points that are made ... Complex concepts that require diagrammatic or visual presentation are appropriately presented" | Fig. 1–5, Tables 1–3 |
| Quality of Discussion and Conclusion | "conclusions follow logically ... includes discussion of limitations, assumptions, and future work" | §6, §7, §9 |
| Adequacy of References and Prior Work | "relevant sources are cited and discussed ... citations ... for any algorithms and software not developed in the scope of the project" | §1, §3, §8, References |
| Structure of Paper | "divided into sections that make it easy to read ... and follow" | Whole paper |
| Writing Quality | "Terms are properly defined and there is no unnecessary jargon" | Whole paper |
| Abstract or Overview | "There is a reasonable abstract" | Abstract |

The "limitations, assumptions, and future work" clause is new since the 2024 rubric. That makes the project's honest real-data results gradable content rather than an embarrassment. Two classmates will also review the paper using the seven questions in §4 of Smith's "The Task of the Referee". Three of them matter most here: "If the simulation is stochastic, are confidence intervals on the results given?", "did he simulate ... his approximate mathematical model of the system?" and "Is there an adequate discussion of 'why' these results were obtained?" ([Smith 1989](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf); quoted from the 11 Nov copy, host blocked on 18 Nov). The reader the rubric names is a classmate who knows the textbook (*Algorithms for Decision Making*, "AFDM") but not canary rollouts. So canary, stage, rollback, telemetry window, SLO, Flagger, Argo and Kayenta each need a one-clause definition at first use, and the POMDP should be written in AFDM notation.

The own-words rule shapes the template. A LaTeX skeleton may hold only structure: the preamble, section headings, figure and table environments, the bibliography, and keyword-only grey `\note{}` placeholders like those in `docs/status-update/status_update.tex`. Add a compile guard so that no `\note` survives into the submitted PDF. Captions are prose, so the student writes them. The generated figures also carry Claude-written text: panel titles, the forest plot's "67 of 72" heading, the Pareto annotations. The student should either move that text into their own captions or name it in the AI disclosure. Whether captions and figure text count as "own words" is undefined by the course; asking a TA settles it.

## Two-column IEEE fits the material; AAAI is the runner-up

Three facts settle the choice:
- **The project has more results than six pages can hold.** The 18 Nov grading audit found this, and a two-column 10 pt layout carries much more per page than a single-column one.
- **The proposal used `jmlr2e`.** That is a single-column, 11 pt *journal* style, arguably outside the "conference" wording of the spec, and it would cost roughly a third of the usable space.
- **The course's template list includes IEEE and AAAI.** Both are two-column. They differ in the points below.

| Option | Layout | Fit for this paper | Risks (from general knowledge, **not verified this session**) |
|---|---|---|---|
| **IEEE conference (`\documentclass[conference]{IEEEtran}`)**, recommended | 2 columns, 10 pt, numeric `[1]` citations | Numeric citations save space in a reference-heavy related-work section. The class takes ordinary packages (biblatex via `biblatex-ieee`, hyperref, booktabs). Full-width `figure*` suits the wide model diagram, scorecard and policy-map row. A past solo AA228 paper used it at 6 pp ([final139](https://web.stanford.edu/class/aa228/reports/2018/final139.pdf)) | `figure*` floats only to the top of a page; check that the 3.4-inch figures stay legible at the ~3.5-inch column width |
| AAAI | 2 columns, 10 pt Times, author–year citations | The same density. 6 pages is the AAAI "Emerging Applications" length ([IAAI-26 call, snippet](https://aaai.org/conference/aaai/aaai-26/iaai-26-call/)) | The author kit forbids several packages (e.g. hyperref, geometry), which may clash with the course's biblatex advice. Author–year citations take more line space |
| `jmlr2e` (the proposal's style) | 1 column, 11 pt | Continuity with the proposal | About a third less space; a journal, not a conference, style; carries the running head "It's cool, I promise", which must go |
| NeurIPS / AIAA | 1 column | — | NeurIPS anonymises authors unless the `final` option is set |

Switching from the proposal's style is the student's decision, so it belongs in `docs/decisions.md` as a new entry. Before drafting, the student should check Ed for the open format questions below. The first four change the page plan.

| # | Open question for Ed or a TA | Default until answered | Source |
|---|---|---|---|
| 1 | Do the references count toward the 6 pages? | Excluded (staff Q6 default); body within 6 pages | `docs/staff-questions.md` row 6 |
| 2 | Is an appendix allowed, and is it read or graded? | Allowed but not graded; the body must stand alone | staff Q6 |
| 3 | Does the AI disclosure count toward the limit? | Kept short (a 3–6 row table) so it fits either way | staff Q7 |
| 4 | Is a template outside the four named ones (e.g. `jmlr2e`) acceptable, and is two-column fine? | IEEE two-column, which is on the list | spec wording |
| 5 | Is a tool × purpose table acceptable as the disclosure? Must figure text, table text and captions produced by AI be disclosed, or rewritten? | A table plus a statement that the prose is the student's own; the student writes every caption | staff Q7; D45 precedent |
| 6 | How to cite a prebuilt SARSOP binary run as a subprocess | Kurniawati et al. 2008 + APPL + SARSOP_jll v0.96.1 | staff Q8 |
| 7 | Should the disclosure say Project 3 code was kept separate? | Yes, one line | staff Q9 |
| 8 | Is a public repository link expected or welcome? | Optional; the user decides whether the repo goes public | spec silent |
| 9 | Does Gradescope ask the submitter to tag pages to rubric items? | Unknown; leave 5 minutes at submission | not visible without login |
| 10 | Any change to the format or deadline since 11 Nov, and any feedback on the status update | None known | Ed not checked |
| 11 | Does a 4-unit enrolment raise the bar ("ready for submission to a peer-reviewed conference")? | Write to conference standard anyway | spec |

## Strong applied POMDP papers share six habits this skeleton enforces

Writing advice and the strongest short decision-making papers converge on a handful of moves.

**State the contribution early, as refutable claims that point to their evidence.** Peyton Jones advises: "Write the list of contributions first", "Contributions should be refutable", "check each claim in the introduction, identify the evidence, and forward-reference it from the claim". He prefers forward references over a "rest of this paper" roadmap ([Peyton Jones slides](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/07/How-to-write-a-great-research-paper.pdf)). Kochenderfer-group papers state the headline number inside the introduction ([Julian, Kochenderfer & Owen, arXiv:1810.04240](https://arxiv.org/abs/1810.04240)). They also sometimes keep a short roadmap ([Sunberg & Kochenderfer, arXiv:1709.06196](https://arxiv.org/abs/1709.06196)), so dropping the roadmap is a space choice, not a rule.

**Give the model once, compactly, in the textbook's notation.** That means a diagram, one tuple table (𝒮, 𝒜, 𝒪, T(s′|s,a), O(o|a,s′), R(s,a), γ) and a parameter table whose "source" column says *fitted*, *documented* or *assumed and swept*. That one table answers Smith's "What are the assumptions? How realistic are they? ... How sensitive are the results to the assumptions?". Kurniawati's review observes that transition, observation and reward functions "are indeed harder to define" than the spaces, and can come from "a relatively conservative estimate, learn[ed] from data, or a combination of both" ([arXiv:2107.07599](https://arxiv.org/abs/2107.07599)). The best solo past AA228 paper put every matrix in a 2-page appendix ([final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf)).

**Justify the solver by naming the mechanism behind simpler methods' failure, not just their numbers.** Sunberg and Kochenderfer explain that collapsed beliefs make solutions "resemble QMDP policies, and there is no incentive for information gathering" ([arXiv:1709.06196](https://arxiv.org/abs/1709.06196)). This project has a direct parallel. QMDP and FIB never ship a release, because they assume the hidden state is revealed after one step, so waiting looks free. And because silent bugs exist, no quiet window ever fully clears a release.

**Report effect sizes with intervals on the differences, in operational units, split by the true state.** Agarwal et al. recommend interval estimates and "CIs for score differences" over significance tests ([NeurIPS 2021, arXiv:2108.13264](https://arxiv.org/abs/2108.13264)). Julian et al. report P(NMAC), P(Alert) and P(Reversal), not a reward score. Here that means % of bad releases shipped, % of healthy releases wrongly rolled back, minutes to ship, and outage-minutes, with the reward margin second.

**Lead each caption with the takeaway, then how to read the figure, then n and what the interval means.** Sunberg's Fig. 3 caption names the behaviour first. Rougier et al.'s rules are "know your audience" and "identify your message" ([Ten Simple Rules for Better Figures, PMC4161295](https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295); host blocked, rule list from secondary summaries).

**Report negative results plainly, with their reason, and close with a scoped limitation.** Julian et al. end their results with "simulations are not enough to guarantee the network will behave correctly in all possible states". Agarwal et al. warn that "lack of statistically significant results does not demonstrate the absence of effect", which is the right frame for the tied and inconclusive real-data tests.

Four writing rules span the whole paper:
- **One unit system:** outage-minutes per 100 releases, abbreviated "outage-min/100" after first use, with 1 score unit = 294 outage-min/100.
- **One headline scenario:** iteration 5.
- **No internal labels unless defined:** D-numbers, "iter5", "B6" and "Q21" stay out of the paper. Use rule names such as "tuned SPRT" instead.
- **Context–content–conclusion paragraphs:** a claim, then numbers with intervals, then what the result means for a contribution bullet ([Mensh & Kording, PLOS Comput Biol 2017](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5619685/); snippet only).

## A ten-section skeleton spends 1.7 of 6 pages on simulation results

The page budgets assume IEEE two-column, with references, disclosure, reproducibility statement and appendix after the body. Figures and tables take about 1.6 pages of the 6. Paths are relative to the repository root; use the `.pdf` version of each figure (vector) in LaTeX.

| # | Section | Pages | Rubric lines served | Figures / tables |
|---|---|---|---|---|
| 0 | Title, author block, abstract | 0.25 | Abstract; Problem | — |
| 1 | Introduction | 0.6 | Problem; Writing; Structure; References (positioning) | — |
| 2 | Problem and POMDP formulation | 1.0 | Problem; Approach; Drawings; reproducibility clause | Fig. 1 model diagram; Table 1 tuple + key parameters |
| 3 | Approach: solver, validation, baselines | 0.6 | Approach; Appropriateness; References | (baseline list inline or compact table) |
| 4 | Calibration and experimental protocol | 0.45 | Analysis ("clearly described metrics"); reproducibility | — |
| 5 | Results in simulation | 1.7 | Analysis and Results; Drawings; Appropriateness | Fig. 2 scorecard; Table 2 ablation ladder; Fig. 3 Pareto; Fig. 4 forest; optional Fig. 5 policy maps + points table |
| 6 | Real-data tests | 0.45 | Analysis; Discussion ("salient aspects") | Table 3 T1–T4 |
| 7 | Discussion and limitations | 0.45 | Discussion and Conclusion (limitations, assumptions) | — |
| 8 | Related work | 0.35 | Adequacy of References and Prior Work | — |
| 9 | Conclusion and future work | 0.15 | Discussion and Conclusion (future work) | — |
| — | References | ~0.5 | References (software and data too) | — |
| — | AI-use disclosure | ~0.15 | Course policy | small table |
| — | Reproducibility statement | ~0.1 | Reproducibility clause | — |
| — | Appendix A–F | as needed | none directly (staff Q6) | full tables, extra figures |

Related work goes late here, following Peyton Jones: a reader must understand canary rollouts before a comparison with Kayenta and SPRT means anything. A two- or three-line positioning in §1 still meets "review the relevant literature" early. Moving §8 to §2, as Sunberg does, is equally acceptable and costs nothing.

### 0. Title, author block and abstract (0.25 pp; Abstract or Overview, Problem Clearly Stated)

- **Title:** name the decision (progress/hold/rollback in a staged canary rollout), the uncertainty (noisy telemetry, hidden release health) and the method (POMDP). The status-update title "Canary Rollouts under Noisy Telemetry" is the student's own and can be reused or extended. Avoid "first" and other novelty words.
- **Author block:** name, email, "AA228/CS238, Stanford University", as in the proposal. Delete the `jmlr2e` running head "It's cool, I promise". Do not switch on any anonymous mode.
- **Abstract:** about 150–200 words in four moves (context and stakes → gap → approach → result plus caveat). No citations and no undefined acronyms; gloss "POMDP" and "SARSOP" or make them clear from context. Check it against Smith's "Does the abstract describe the paper?".
- **Move 1, context and stakes (facts to choose from):**
  - production change-failure rates of about 2–5% of deploys (D54: Prime Video about 5%, a bank 2.4%, Meta 5.4%; DORA elite ≤5% is **from a secondary source, verify**);
  - canary false alarms: 27–67% of 355 user-facing GitLab.com canary alerts (2019–2026) not caused by a change (`results/iter5_findings.md` §7).
- **Move 2, the gap:**
  - industry gates are static thresholds;
  - documented defaults ship 86–100% of mild bugs, and the SPRT and Kayenta defaults roll back 4–18% of healthy releases (`results/iter5/tables.md` §1, `results/iter5/stats.md` §3).
- **Move 3, the approach:**
  - a 28-state POMDP: 4 hidden health states (healthy, mild bug, critical bug, silent bug) × 7 stages (1, 5, 10, 25, 50%, shipped, rolled back);
  - solved offline with SARSOP;
  - compared with tuned versions of 8 industry rule families, 450 settings per drift;
  - noise refit on held-out public production telemetry, pre-registered (commit `0ecb7f8`, made before fit commit `6e212d6`).
- **Move 4, the result (pick 2–3 numbers, not all):**
  - margin over the best tuned rule (tuned SPRT, the sequential probability ratio test): **+1.43 ± 0.21 and +1.69 ± 0.20 outage-min/100** at the two mains;
  - healthy release ships in 26 min vs 33 / 32 min;
  - mild bugs shipped 1.7% / 2.0% vs 6.2% / 11.2%;
  - 67 of 72 margins are wins, 5 ties, 0 losses;
  - SARSOP captures 95% / 94% of the attainable gain vs 81% / 78% for SPRT.
- **Move 4, the caveat (required: the real-data tie belongs in the abstract):**
  - T1: on held-out Wikimedia weeks the error channel is calibrated but the latency channel is not (a steady 6–8% canary slowdown);
  - T2: a tie with the best rule on 25 IBM incidents at an equal or lower false-alarm rate.
- Qualify every simulation number as "in a simulator calibrated to production noise", or an equivalent the student words.

### 1. Introduction (0.6 pp; Problem Clearly Stated, Writing Quality, Structure, References)

- **Open with one concrete release** (Peyton Jones's "use an example"). Suggested facts **(this report's arithmetic from model parameters)**:
  - at the 1% stage the canary sees 300 requests per 5-minute window;
  - a healthy release then expects about 0.3 errors per window (0.1%), a mild bug about 0.9 (0.3%);
  - raw evidence per window is 0.60 nats at 1% and 3.31 nats at 50% (15,000 requests), about 5× (`results/iter5/evidence_per_window.csv`, drift 0.0373). A nat is the natural-log unit of evidence.
- **Define domain terms** in one clause each: canary rollout, stage, rollback, telemetry window, SLO (service-level objective), Flagger, Argo Rollouts, AWS CodeDeploy, Kayenta.
- **Explain why the problem is hard (Widom's questions):**
  - tiny samples at low stages;
  - noise: latency drift τ and error-rate wobble s;
  - asymmetric costs: a critical bug at 100% = 2.94 full-outage minutes; a false rollback costs 0.03 plus the forgone 0.25;
  - silent bugs: 30% of bad releases, invisible to metrics by construction.
- **Explain why naive rules fail:**
  - documented defaults ship most mild bugs;
  - tuned rules end up at the strictest settings offered (D29);
  - a threshold cannot trade information gained against exposure risk.
- **Explain why the problem is unsolved:**
  - no published POMDP formulation of the canary progress/hold/rollback decision was found; hedge "to our knowledge" (Google Scholar, ACM DL and IEEE Xplore were not searched directly; staff Q17);
  - two- or three-line positioning against sequential tests (Netflix, Optimizely) and ramp schedules (Uber, Li–Mao–Bojinov). Detail goes in §8.
- **State the headline result here**, Julian et al. style: the margin and one practitioner unit.
- **Contributions: 3–5 refutable bullets, each forward-referencing its evidence.** Suggested topics; the student words them:
  1. formulation as a mixed-observability POMDP with a silent-bug state, rewards in outage-minutes (§2, Fig. 1, Table 1);
  2. calibration on public production telemetry with a pre-registered fit/test split and tests (§4);
  3. comparison with tuned, documented-default and oracle-tuned industry rules in practitioner units (§5, Fig. 2–4);
  4. the "why" analysis: ablation ladder, value ceiling, distilled points table (§5.2, §5.5, Table 2);
  5. pre-registered real-data assumption checks, including the negative results (§6, Table 3).
- Skip the "rest of this paper" paragraph if the bullets already forward-reference everything; that saves 3–4 lines.

### 2. Problem and POMDP formulation (1.0 pp; Problem, Approach, Drawings, reproducibility clause)

- **Fig. 1:** `figures/paper/iter5/model_diagram.pdf`, full-width `figure*`.
  - **Caption keywords:** takeaway = one rollout as a stage chain with hidden health. How to read it: blue = progress, grey loop = hold one 5-min window, orange = rollback from any stage. Pipeline: window → symbols → belief → policy. "read here" = where each rule family gets its input.
  - The caption must say that the 4-level symbols are SARSOP's tuned alphabet and that the baselines read 3 levels or raw telemetry.
- **Table 1, tuple in AFDM notation** (AFDM Alg. 19.1; belief update eq. 19.7). One row each for 𝒮, 𝒜, 𝒪, T, O, R, γ; columns = symbol, meaning, size or value (`src/canary/models/canary.py`, `src/canary/models/observation.py`):
  - **𝒮** = health × stage. **|𝒮| = 4 × 7 = 28.** CLAUDE.md and older notes say 21; that count predates the silent state (D17).
  - **𝒜** = {progress, hold, rollback}. Progress from 50% completes the release; shipped and rolled back are absorbing, with zero reward.
  - **T:** deterministic in stage; health is static within a rollout (D8, D16; RCAEval faults are visible within 22–35 s).
  - **O(o | a, s′):** the window just served at the stage after the action. The first decision uses the prior alone, so a blind progress from 1% is allowed.
  - **𝒪:** 17 symbols at the mains (16 tuned + 1 terminal); 10 with the default alphabet.
  - **γ** = 0.995 (D9).
- **Mixed observability:** the stage is fully observed, so the belief is a point on a 3-simplex per stage. Cite Ong et al. 2010 (MOMDP) in one line (staff Q10).
- **Observation model (one compact paragraph or table rows):**
  - requests per window: n = round(share × 30,000), i.e. 300 / 1,500 / 3,000 / 7,500 / 15,000;
  - errors: k ~ Binomial(n, p_h·e^ε), ε ~ N(−s²/2, s²); p_h = 0.1% healthy, 0.3% mild, 5% critical, 0.1% silent; **s = 0.4628 (fitted)**;
  - latency: mean log-latency shift x ~ N(δ_h + η, σ²/n), σ_log = 1.0, δ_h = ln(1 + {0, 0.05, 1.0, 0}), η ~ N(0, τ²); **τ = 0.0373 (fitted) and 0.0746 (2×), co-equal mains**;
  - windows independent given health (D20; Zenodo lag-1 autocorrelation about 0.12).
- **Symbols:**
  - per channel normal / elevated / severe;
  - flag at one-sided p ≤ 0.0228 (z = 2), exact Binomial for errors; "severe" at or above the midpoint effect;
  - tuned alphabet adds "slight" at p ≤ 0.3, giving 16 symbols;
  - observation floor 1e-3 caps one window's log-likelihood ratio at about 7 (D10, D35, D47);
  - mention the AFDM advice against zero-probability observations (Ex. 19.9) as the reason for the floor.
- **Reward and harm (one small table in outage units, D9, D48):**
  - cost unit: critical excess error 0.049 × 60 min mitigation = 2.94 full-outage minutes = 1 reward unit;
  - shipping a healthy release +0.25; shipping a bad release −1 (mild, critical and silent alike);
  - false rollback −0.03 (effective 0.28 with the forgone +0.25);
  - time cost 0.001 per step;
  - in-flight cost 0.005 per step a bad release stays deployed (D15, D24);
  - per-window harm = excess error × share × 5 min.
  - State that **latency degradation is not charged as harm**: a modelling choice.
- **Prior:** P(bad) 5% (D54), silent 30% of bad, so (healthy, mild, critical, silent) = (0.95, 0.0257, 0.0093, 0.015). The mild:critical ratio comes from the Teams severity split.
- **Parameter table (body: 6–8 drivers; full table in Appendix A).** Source column = fitted / documented / assumed + swept:
  - τ, s: fitted, Wikimedia weeks A+B;
  - P(bad) 5%: documented production rates; 15% robustness row;
  - silent share 30%: RCAEval RE3 21 of 30 faults invisible; incident studies 14–45%; swept 0 / 0.7;
  - in-flight cost: assumed, swept 0 / 0.02;
  - healthy completion value +0.25: **no published source** (staff Q13), bounded ≥ 0.18 by revealed preference, swept 0.05–1;
  - false rollback 0.03: 2–4 engineer-hours at an assumed $75–150/h;
  - R = 30,000 requests per window: assumed mid-size service;
  - stages: bracketed by Apple's, Uber's and Slack's schedules.
- **For every modelling choice, give the *why* in a clause** (writing rubric; CLAUDE.md user preference). Decision IDs stay in the student's notes, not the paper.

### 3. Approach: solver, validation and baselines (0.6 pp; Approach Clearly Stated, Appropriateness, References)

- **Belief tracking:** exact Bayes filter, AFDM eq. 19.7; cite rather than derive.
- **Solver choice, three moves:**
  1. Why offline point-based: the model is tiny, so a near-exact offline policy is possible and checkable.
  2. Why SARSOP: a standard solver that maintains upper and lower bounds and samples only reachable beliefs. Cite Kurniawati, Hsu & Lee, RSS 2008, plus APPL and the SARSOP_jll v0.96.1 build (staff Q8).
  3. How we know it worked:
     - Tiger reproduced: 1.933 at γ = 0.75, 19.371 at γ = 0.95;
     - main-scenario bounds [0.2113, 0.2114] and [0.2108, 0.2109], gap < 0.05%;
     - settings: precision 1e-4, then a relative gap of 1e-3; 300 s limit;
     - unconverged runs are still evaluated and their gap reported, which can only make SARSOP look worse (D27). Only 2 sweep scenarios are unconverged (error wobble s = 0.93).
- **Alphabet tuning:**
  - 5 candidate alphabets per scenario (default 9; 2 "slight level" with 16 symbols; 2 "moved line" with 9), shortlisted by mutual information I(H;O);
  - each solved, and the one with the best return on the tuning seed kept;
  - the mains chose flag levels (0.3, 0.0228);
  - frame it as the same tuning the rules receive (staff Q20 asks whether this is fair);
  - a wider search (D43) added nothing (D47).
- **Why a POMDP and not a threshold, SPRT or QMDP (the Appropriateness line).** Point to the ladder in §5.2 and name the mechanism:
  - QMDP and FIB (fast informed bound) assume the health is revealed after one step, so waiting looks free;
  - silent bugs mean no quiet window clears a release, so 99.9% of healthy releases are held until the 2,000-step cap;
  - report them as "**never ships**", not as "+124.96"; that number is an artefact of the step cap;
  - B7, the belief threshold, isolates belief tracking without lookahead.
- **Baselines (compact table: tool → its real decision rule → tuned parameters → grid):**
  - B0 fixed bake schedule;
  - B1 Flagger-style failure counter (k passes, N failures);
  - Flagger static gate; Argo static (failureLimit); CodeDeploy alarm; SLO burn rate; Kayenta-style score;
  - B6 SPRT: "bad" = the prior-weighted mix of mild and critical (D32); default α 0.05, β 0.2; grid α 1e-5…0.2 × β 0.05…0.95;
  - B7 belief threshold θ 0.02…0.95;
  - B8 CUSUM (Page 1954): an SPRT that resets at zero and forgets calm windows; 240 settings; **added 18 Nov after the iteration 5 results (D57), not pre-registered**.
  - Each rule appears as its documented default and its tuned version: 450 settings per drift over 8 families, tuned on the tuning seed to maximise expected return.
  - Information each rule reads: the static gates read raw window telemetry; B1, Kayenta, SPRT and B7 read the default 9 symbols; only SARSOP reads the tuned alphabet.
- **Define "oracle tuning" at first use:** the rules re-tuned on the evaluation seed, which is deliberately unfair to SARSOP. Result in §5.4.
- **Scope note:** the POMDP adapts the dwell time per stage, not the step size. Inside the simulator, a Wald SPRT with known alternatives is at least as strong as mSPRT.

### 4. Calibration and experimental protocol (0.45 pp; Analysis and Results "clearly described metrics", reproducibility clause)

- **Fit/test split, pre-registered** (commit `0ecb7f8` before fit commit `6e212d6`, 17 Nov; `docs/plans/iteration-5-preregistration.md`):
  - Wikimedia weeks A+B (29 Oct – 12 Nov 2026): fit only;
  - week C (9–16 Sep 2026) and week D (11–18 Mar 2026): test only;
  - IBM quiet days 2024-01-24 and 2024-01-28: fit; 25 IBM incidents: test;
  - IPFS gateway logs (7–21 Mar 2022): sweep range only;
  - only intentionally public data (D26).
- **Disclose the pre-registration's own caveats:** summary statistics for weeks A/B were already known, and weeks C/D had been used in iteration 4's false-alarm check.
- **Estimators:**
  - τ = detrended SD of canary-minus-main log latency, minus the sampling part;
  - s = method of moments on a Poisson-lognormal.
- **Fit table** (`results/iter5_findings.md` §0; can go to the appendix):

  | Source | Windows | τ | s |
  |---|---|---|---|
  | Wikimedia A | 1,884 | 0.048 | 0.45 |
  | Wikimedia B | 1,883 | 0.021 | 0.47 |
  | IBM (median of 7 data centres) | 576 each | 0.34 | 0.64 |
  | IPFS | 4,196 | ≤ 0.36 | 0.64 |

  - Sensitivity: τ = 0.034 using adjacent windows only (D56, **post hoc**); 0.0373 kept as pre-registered.
- **Simulation protocol:**
  - tuning seed 1001, evaluation seed 2002;
  - 200 tuning and 1,500 evaluation releases per health state;
  - overall figures weighted by the prior;
  - common random numbers: telemetry keyed by (seed, health, episode, stage, visit), so paired differences cancel shared noise;
  - policies judged on raw simulated telemetry, never on symbols sampled from SARSOP's own table (D11);
  - 2,000-step cap per episode.
- **Metrics: define each, with unit and direction (lower is better for all):**
  - % of healthy releases wrongly rolled back;
  - % of mild / critical / silent bugs shipped to 100%;
  - minutes until a healthy release ships, a wrong rollback counting as a retry (D49);
  - harm in outage-min/100: excess errors × share × 5 min per window, plus the completion cost at 100% and 5 residual minutes on a rollback (D48);
  - margin = SARSOP minus the best tuned rule in outage-min/100 (1 score unit = 294).
- **Statistics:**
  - 95% paired intervals under common random numbers;
  - Wilson intervals for proportions;
  - Holm correction over all 72 margins (family-wise error 5%);
  - TOST (two one-sided tests: does a difference lie inside ±0.5 outage-min/100?) for ties;
  - moving-block bootstrap for T1 (12-window blocks, 2,000 resamples) and cluster bootstrap by incident for T2.
  - **All of these were added on 18 Nov after the results (D57), and the ±0.5 TOST margin was chosen at analysis time:** label them post hoc.
  - Lead with effect sizes; treat Holm and TOST as support (Agarwal et al.).
- **Scenario families:**
  - 24 one-knob sweep scenarios: drift {0, 0.0746, 0.3358}; wobble s {0, 0.6372, 0.9255}; silent share {0, 0.7}; in-flight {0, 0.02}; requests {10,000, 100,000}; P(bad) {0.15};
  - 28 wrong-model worlds: 26 pre-registered + **2 post hoc**;
  - 18 prices;
  - Pareto: 450 rule settings + 7 documented defaults + SARSOP at 15 harm weights (0.25–8).
- **Smith's "approximate model" question:** the wrong-model worlds and real-data tests judge each policy in a world it was not solved in. Give this its own line in the protocol.

### 5. Results in simulation (1.7 pp; Analysis and Results, Clarity of Drawings, Appropriateness)

Write each subsection as claim → numbers with intervals → what it shows for a contribution bullet.

**5.1 Headline scorecard (about 0.4 pp).**
- **Fig. 2:** `figures/paper/iter5/scorecard.pdf`, full width.
  - Four panels: healthy releases wrongly rolled back; mild bugs shipped; minutes to ship a healthy release; harm. Rows: SARSOP, SARSOP as a points table, tuned SPRT, tuned CUSUM, tuned B7, best tool default.
  - **Caption keywords:** 1,500 releases per health; Wilson 95% intervals; minutes have no bar because the interval is narrower than the dot.
  - The "best tool default" row is the measured drift's best default (B1 Flagger-style counter) shown at both drifts. At drift 0.0746 the CodeDeploy alarm default is slightly better: +7.34 vs B1's +7.51.
- **Main numbers** (`results/iter5_findings.md` §1; `results/iter5/stats.md` §3), drift 0.0373 / 0.0746:
  - healthy rolled back: SARSOP 0.1% (0.0–0.4) / 0.0% (0.0–0.3) vs SPRT 0.2%;
  - mild bugs shipped: SARSOP 1.7% (1.1–2.4) / 2.0% (1.4–2.8) vs SPRT 6.2% (5.1–7.5) / 11.2% (9.7–12.9);
  - critical bugs shipped: 0% for all tuned policies;
  - minutes to ship: 26 / 26 vs 33 / 32;
  - harm: 4.6 / 4.6 vs 4.9 / 5.3 outage-min/100.
- **State the margin:** +1.43 ± 0.21 / +1.69 ± 0.20 outage-min/100 vs tuned SPRT. The smallest z among the mains is 13.3.
- **Margins over the best documented default:** +7.11 ± 0.16 (Flagger fail-count N = 10, drift 0.0373) and +7.34 ± 0.14 (CodeDeploy alarm, drift 0.0746). Defaults ship 86–100% of mild bugs; the SPRT and Kayenta defaults roll back 4–18% of healthy releases.
- **Interpretation keywords:** most of the lead is speed and fewer wrong rollbacks; harm differs only by tenths of an outage-minute.
- **Harm floor:** silent bugs are 1.5% of releases, giving 4.4 outage-min/100 that no monitor can see; SARSOP's 4.6 is within 0.2 of it.
- **Per-health breakdown:** critical 0% shipped for all tuned policies; silent bugs invisible by construction.

**5.2 Why a POMDP: ablation ladder and value ceiling (about 0.35 pp).**
- **Table 2:** ablation ladder from `results/iter5/stats.md` §0 (values at 0.0373, [0.0746] in brackets). Columns: share of attainable gain | behind SARSOP | mild shipped | minutes | harm.
  - QMDP / FIB: never ships (99.9% of healthy releases held to the cap);
  - B7 belief threshold: 70% [69%] | +2.62 [+2.69] | 36.0% [37.2%] | 25 | 7.2 [7.3];
  - CUSUM tuned: 80% [78%] | +1.53 [+1.66] | 11.4% [11.6%] | 31 [32] | 5.3;
  - SPRT tuned: 81% [78%] | +1.43 [+1.69] | 6.2% [11.2%] | 33 [32] | 4.9 [5.3];
  - SARSOP, default 9 symbols: 91% [88%] | +0.44 [+0.69] | 5.3% [8.7%] | 27 | 4.9 [5.2];
  - SARSOP, tuned symbols: 95% [94%] | 0 | 1.7% [2.0%] | 26 | 4.6.
  - **The ladder and value ceiling are post hoc analyses of committed results (D57).**
- **Define the value ceiling** (`results/iter5/value_ceiling.csv`):
  - 0% = the best plan that ignores telemetry ("blind", 0.17702; the best open-loop plan with the stage observed, not AFDM's single-action blind bound);
  - 100% = an oracle told about every visible bug (0.21295);
  - full information 0.22807; the gap from the oracle to full information is the 4.4 outage-min/100 of silent bugs.
- **State the ceiling result:** SARSOP 95% / 94% of the attainable gain vs SPRT 81% / 78%. Only **0.55 / 0.62 outage-min/100** remain for any better solver or continuous observations (this answers staff Q5 without an online solver).
- **Mechanism keywords:**
  - B7: using the belief at all gives most of the lead over industry rules;
  - lookahead adds the rest;
  - tuned vs fixed symbols adds +0.44 ± 0.12 / +0.70 ± 0.14;
  - evidence kept per window (KL divergence, mild vs healthy, `results/iter5/evidence_per_window.csv`): tuned 76–83%, default 9 symbols 36–60%;
  - CUSUM is level with SPRT (beaten by +1.53 ± 0.22 / +1.66 ± 0.20), so forgetting old calm windows does not help in the static-health simulator.
- **Optional:** `figures/paper/iter5/value_ceiling.pdf`. It duplicates Table 2's first column, so put it in the appendix if space is short.

**5.3 No trade-off escape: speed versus harm (about 0.3 pp).**
- **Fig. 3:** `figures/paper/iter5/pareto_simple.pdf`, column width, drift 0.0373 only; both drifts in `figures/paper/iter5/pareto.pdf` (appendix).
  - **Caption keywords:** dot = one rule setting; 450 settings, 228 off the plot; line = best rules; dashed = silent-bug harm floor; arrow = better.
- **Facts** (`results/iter5_findings.md` §9; `results/iter5/pareto_points.csv`):
  - no rule setting is both faster and less harmful than any SARSOP point;
  - SARSOP spans 25–27 min at 4.5–4.7 outage-min/100 (0.0373) and 26–29 min at 4.5–4.8 (0.0746);
  - the closest rule, B7 θ 0.1, reaches about 26 min at 4.96 / 4.84 only by rolling back 7% of healthy releases;
  - SPRT at the main prices: 33 min for 4.9–5.3.
- **Required caveat (D50, staff Q22):** points below the silent floor, such as the Kayenta default, get there only by rolling back 18% of healthy releases. This is an accounting asymmetry: a wrongly rolled-back silent bug is never retried on the harm axis.

**5.4 Robustness (about 0.35 pp).**
- **Fig. 4:** `figures/paper/iter5/margins_forest.pdf`, column width.
  - **Caption keywords:** each point = SARSOP minus the best tuned rule with a 95% paired interval; colour = main drift; grey = drift-sweep points shared by both mains; hollow = tie; squares = post-hoc worlds.
  - The 72 margins include 2 post-hoc worlds and 2 CUSUM margins added on 18 Nov.
- **Counts:** 67 wins, 5 ties, 0 losses of 72; all 67 wins survive Holm (`results/iter5/stats.md` §1).
- **Sweep (24):**
  - 22 wins, 2 ties: error wobble 0 at +0.15 ± 0.15 and +0.14 ± 0.15, both TOST-equivalent within ±0.5;
  - drift 0 is a near-tie win, +0.13 ± 0.05;
  - largest margins: s 0.64 → +2.32 / +2.67; s 0.93 → +3.31 / +3.20 (unconverged at 300 s); P(bad) 15% → +2.29 / +3.33;
  - IBM-sized drift 0.3358 → +1.58 ± 0.20;
  - the best rule is SPRT in 18 scenarios, B7 in 5, Flagger static in 1.
- **Wrong model (pre-registered 26):**
  - 24 wins, 2 ties: stronger regression +0.22 ± 0.22 (equivalent); healthy errors 0.15% at 0.0746, +0.39 ± 0.96 (inconclusive);
  - SARSOP's largest regrets: wrong healthy baseline 4.2 / 1.9 (best rule 0.9 / 0.5); clean-planning reverse 2.4 / 0.7; weaker regression 1.8 / 1.5.
- **Wrong model (post hoc 2, label them):** "canary 5.3% slower for every release": −0.61 ± 0.78 at 0.0373 (tie, inconclusive) and +1.52 ± 0.20 at 0.0746. Keep them out of the pre-registered count. Regret 3.4.
- **Prices (18):**
  - all wins, all converged (gap ≤ 0.05%);
  - smallest margin, a cheap mild bug (0.1×): +0.37 ± 0.14 / +0.33 ± 0.10, where B7 ships 52–62% of mild bugs and SARSOP 4–8%;
  - largest, a valuable ship (1.0): +3.34 ± 0.64 / +3.41 ± 0.63;
  - the false-rollback price barely matters.
- **Tuning fairness:**
  - oracle tuning: SARSOP still wins, +1.40 ± 0.13 / +1.60 ± 0.22;
  - three more tuning seeds (3101, 4201, 5301): +1.43 to +1.73 / +1.60 to +1.96, best rule always an SPRT (**post hoc, D57**).
- **One robustness row, iterations 3–4 at P(bad) 15%:** mains +3.00 ± 0.39 / +3.67 ± 0.38; 26 of 28 wrong-model worlds; all 18 prices (`results/iter5_findings.md` §10).

**5.5 What the policy does, as a practitioner table (about 0.3 pp; include if space allows, else appendix).**
- **Fig. 5:** `figures/paper/iter5/policy_map_row.pdf`, full width, drift 0.0373.
  - **Caption keywords:** how to read a simplex (each corner = certainty of that health); silent bugs held at their prior share of the healthy-looking mass;
  - progress from 50% (shipping, which is final) only while P(mild) < 0.33% / 0.38%, too small to see (`results/iter5/policy_structure.csv`).
- **Structure facts:**
  - the rollback region is consistent with convexity at every stage (midpoint test 100%; cite Lovejoy 1987 and Krishnamurthy 2016 ch. 12, **structural results unverified**);
  - hold and progress regions are not convex;
  - near-ties cover 1–13% of each stage's grid;
  - "never holds at 10%" is true only on reached beliefs: over the whole grid, hold covers 40% / 57% of the 10% simplex.
- **Compact points table** (`results/iter5_findings.md` §11; `results/iter5/distilled_log.txt`):
  - agreement with SARSOP: 99.3% / 98.1% (0.0373, exact / additive rounded) and 99.1% / 97.4% (0.0746);
  - keeps 97–101% of the lead over SPRT.
  - Per-stage thresholds at 0.0373, exact points (progress at or below p, roll back at or above r):
    - 1%: p 0.00, r ∞ (progresses blindly);
    - 5%: p 3.69, r 6.41;
    - 10%: p 5.97, r 6.20;
    - 25%: p 1.04, r 5.68;
    - 50%: p −3.34, r 5.05.
  - Precedent: VIPER (Bastani et al., NeurIPS 2018). **The distillation is post hoc (D57).**
- **Optional "why" figure (appendix):** `figures/paper/iter5/belief_traces_vs_sprt.pdf`. Its titles give **medians of 20** releases (25 vs 30 / 35 min), not the table's means over 1,500 (26 vs 33). Say so, and state the drift (0.0373) in the caption.

### 6. Real-data tests as assumption checks (0.45 pp; Analysis and Results, Discussion "salient aspects")

- **Table 3:** one row per test. Columns: assumption tested | pre-registered criterion | result | meaning. Replace `figures/paper/iter5/real_false_alarms.png` with this table: the figure shows only the fixed-label "any flag" rate and hides the key error-vs-latency split.
- **T1, Wikimedia held-out weeks C and D** (criterion: real/simulated ratio in [1/3, 3]; `results/iter5/tables.md` §4):
  - error channel calibrated: 18% vs 21% and 17% vs 18%, ratio 0.9;
  - latency channel: 64% vs 30% and 53% vs 30% pass; 97% vs 30% and 89% vs 30% fail;
  - the week-D ratio of 3.02 sits on the line: block-bootstrap interval 2.92–3.11;
  - cause: the healthy canary ran steadily slower than main, with detrended SD 0.064 / 0.025; the model has only zero-mean drift;
  - static gates fire on 0–1.0% of real windows vs 0% simulated.
  - **Pick one convention for the slowdown and state it:** mean log difference 0.059 / 0.077 (the findings' "6.0% / 7.7%") or ratio 6.1% / 8.0%. The post-hoc world's "5.3%" is a ratio.
  - Keep week naming consistent: C = Sep, D = Mar. The pre-registration lists them reversed and the old figure uses month names.
- **T2, 25 IBM Cloud Console incidents × 7 data centres = 175 runs** (window 90 min before to 30 min after; fixed 10% stage; policies tuned only in simulation):
  - SARSOP detects 6.9% (3.4–10.9) / 7.4% (4.0–11.4) at 1.27 / 0.68 false alarms per 100 calm windows;
  - the best rule at an equal or lower false-alarm rate is the Flagger static default: 7.4% at 0.46. **Tie**;
  - SARSOP's median delay 88.5 / 49 min;
  - the most sensitive rules detect 15–23% at 1.6–5.6 false alarms per 100 calm windows (a false alarm in 26–59% of runs; the tuned Argo static gate: 22.9% at 1.56).
- **T2, post hoc, label it (D55):** replay from the incident's start, descriptive only:
  - SARSOP 20% / 12% (median delay 43 / 29 min) vs B1 56–59%, Kayenta default 75%, CUSUM and SPRT 35% / 20%;
  - cluster bootstrap: the from-start gap to SPRT/CUSUM is real (8–15 points); in the pre-registered window it is within noise;
  - **CUSUM on IBM is post hoc (D57):** forgetting does not help, so the tie is not attributed to static health.
  - Likely causes (**not tested**): fleet-wide incidents show no canary-vs-rest difference; IBM's healthy noise is about 10× the main drift (τ 0.34 vs 0.037).
- **T3, Firefox 151.0** (exploratory, no pass/fail; `results/iter5/firefox_replay.csv`):
  - SARSOP never flags 151.0 and flags 1 of 8 good releases; tuned SPRT/B7 flag it at hour 6 and 2 of 8 good releases;
  - 151.0 had 1.16× the median crash count in its first 24 h, vs 1.80 and 1.62 for good releases 152.0 and 157.0;
  - undecidable without usage numbers. One clause, or cut.
- **T4, GitLab** (descriptive, not like for like; `results/iter5/gitlab_false_alarms.csv`):
  - real: 27–67% of 355 alerts not caused by a change;
  - simulated share of rollbacks that hit healthy releases: SARSOP 1.8% / 0%, SPRT 5.4% / 5.6%, B7 13% / 15%, Flagger static 21%, CodeDeploy/SLO 61–62%, SPRT default 49% / 64%, Kayenta default 83% / 82%.
- **Framing keywords:** the pre-registered tests locate one specific broken assumption, the healthy baseline (latency offset), rather than producing a second leaderboard.

### 7. Discussion and limitations (0.45 pp; Quality of Discussion and Conclusion)

- **"Why" paragraph (Smith):** tie the win to a mechanism visible in Fig. 5 or the traces:
  - progress blindly from 1%, where windows carry little evidence (0.60 nats);
  - hold and roll back where evidence grows (3.31 nats at 50%);
  - SPRT needs more windows per stage; the student should check D55 for how SPRT's sum resets.
- **Limitations as threats to validity, each with evidence and what was done:**
  - **Internal:**
    - the simulator is the model family; addressed by 28 wrong-model worlds and oracle tuning;
    - tuning-seed overfitting; addressed by the seed split and 3 extra seeds;
    - 2 unconverged scenarios at s = 0.93.
  - **Construct:**
    - harm counts only excess errors, not latency;
    - priced terms are assumptions: the margin is +0.33 to +0.37 for cheap mild bugs and +3.34 to +3.41 for valuable ships; without the in-flight cost (iteration 2) the gain was much smaller (staff Q19); the completion value has no source (staff Q13);
    - harm below the silent floor is an accounting asymmetry (D50).
  - **External:**
    - static health: no delayed onset (D16); after calm windows the belief reacts slowly (D55); CUSUM shows this is not the cause on IBM;
    - steady latency offset in 3 of 4 Wikimedia weeks, which the model lacks (staff Q21);
    - fragile to a wrong healthy baseline: regret 4.2 vs the best rule's 0.9;
    - IBM and IPFS are not release canaries;
    - Wikimedia windows assumed healthy; 14 timed Wikimedia rollbacks showed no canary signal;
    - real-data intervals treat windows as independent, and the block bootstrap roughly doubles them;
    - the discretised observations lose 17–24% of per-window evidence, but the ceiling bounds the possible gain at 0.55–0.62.
- **Optional industry framing:** compare against a fresh same-age baseline to avoid the offset ([Google Cloud blog, Google and Waze](https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze); **flagged "verify before citing", host was blocked**).
- **Staff questions that map onto discussion points:** Q1 (POMDP vs SPRT), Q2 (static vs onset), Q3 (synthetic evidence), Q4 (scalar vs Pareto), Q5 (discretisation), Q19–Q22. None answered yet.

### 8. Related work (0.35 pp; Adequacy of References and Prior Work)

- **Group by idea, not paper by paper; end each group with a specific difference** (Smith: "Are distinctions ... specific?"). Be generous to the tools.
- **Sequential tests:**
  - Netflix anytime-valid canary tests (Lindon et al., KDD 2022, [arXiv:2205.14762](https://arxiv.org/abs/2205.14762));
  - Optimizely mSPRT (Johari et al., [arXiv:1512.04922](https://arxiv.org/abs/1512.04922));
  - Wald SPRT; CUSUM (Page 1954).
  - Difference: no frequentist guarantee here, so the false-rollback rate is reported empirically (0–0.1%).
- **Adaptive ramp schedules:**
  - Uber staged rollout (Zhao et al. 2019, [arXiv:1905.10493](https://arxiv.org/abs/1905.10493));
  - Li, Mao & Bojinov, NeurIPS 2023, a Bayesian constrained batched bandit (**details unverified**).
  - Difference: detection and ramping form one plan; discrete failure modes including silent; an explicit rollback; expected cost rather than a probability budget.
- **Production safety systems:** Meta SHC (ISSRE 2026, [arXiv:2608.20513](https://arxiv.org/html/2608.20513v1); **full text not read; cite no number from it**); Gandalf (NSDI '20); Aegis. Threshold-and-attribution pipelines.
- **CI regression change-point detection:** MongoDB E-Divisive (Daly et al., ICPE 2020).
- **The one MDP of staged rollout:** Pritchard et al., [arXiv:2204.02189](https://arxiv.org/abs/2204.02189) (preprint), Q-learning with no hidden health. Difference: hidden health, offline-planned.
- **POMDP framings and solvers:**
  - stopping-time POMDP with a controlled sensor, and quickest change detection (Krishnamurthy 2016 ch. 12–13, **structural results from summaries**);
  - inspection/maintenance POMDPs where point-based solvers beat tuned heuristics (Morato et al., [arXiv:2009.04547](https://arxiv.org/abs/2009.04547));
  - Bayesian dose-finding (Müller et al. 2006);
  - SARSOP (Kurniawati et al. 2008); MOMDP (Ong et al. 2010); QMDP and FIB via AFDM; AFDM itself.
- **No `.bib` exists yet:** generating one is acceptable (citations are data), but verify every entry.

### 9. Conclusion and future work (0.15 pp; Discussion and Conclusion)

- **Restate, with no new numbers:**
  - the answer: wins in simulation across 72 comparisons, mostly by speed and fewer wrong rollbacks;
  - 94–95% of the attainable gain;
  - the policy fits a two-thresholds-per-stage points table.
- **The boundary:**
  - simulator calibrated on public data;
  - the healthy baseline is the weak point on real data (T1 latency, T4);
  - no advantage on real incidents (T2).
- **2–3 concrete next steps:**
  - a per-release latency-offset state (staff Q21, D37, D52);
  - an onset hazard (reopens D16);
  - an online solver (its gain is capped at 0.55–0.62);
  - human reports of silent bugs (D31, open);
  - robust POMDPs and adversarial failure search (AFDM §14.5).
- **Include at least a one-clause pointer to the limitations,** since the rubric grades them inside "Conclusion".

### After the body: references, AI disclosure, reproducibility, appendix

- **References (about 0.5 pp, numeric IEEE style):**
  - algorithms: SARSOP, MOMDP, QMDP/FIB via AFDM, SPRT, CUSUM, TOST (Schuirmann 1987), Holm;
  - software: SARSOP_jll v0.96.1 + APPL; Python/NumPy/matplotlib/mpltern if material;
  - data: Wikimedia Grafana (MediaWiki canary, about 1.2% of traffic), IBM Cloud Console incidents, IPFS gateway logs, Mozilla crash counts, GitLab canary issues, RCAEval, and Zenodo/NASA if the iteration 3 false-alarm data is mentioned;
  - the tool docs behind each baseline (Flagger, Argo Rollouts, CodeDeploy, Google SRE workbook burn rate, Kayenta/Spinnaker).
- **AI-use disclosure (about 0.15 pp, after the conclusion; content checklist only, the student writes it):**
  - (a) tools and models by name: Claude Code (Anthropic), Claude Fable 5.2 and Claude Opus 5.5 (`docs/status-update-kit.md`);
  - (b) purposes mapped to deliverables: literature and data search; Python code and tests; SARSOP wrapper; experiments; figures, including their in-figure titles and annotations; tables; critique against the rubric; LaTeX help if used;
  - (c) what the student did: reviewed and understood all code, made the modelling and evaluation decisions (the decisions log records "Who"), and wrote all prose and captions;
  - (d) audit trail: `Co-Authored-By` commit trailers, transcripts exported per iteration;
  - (e) Project 3 code kept separate (staff Q9).
  - Format: a tool × purpose table (staff Q7 default).
- **Reproducibility statement (about 0.1 pp; footnote or after the disclosure):**
  - repository URL only if the user makes it public, and without the SARSOP binary or `data/`;
  - the `paper-freeze` tag (due Sun 29 Nov, D57);
  - environment: Python 3.12 via `uv` / `uv.lock`;
  - commands: `scripts/fit_noise.py`; `run_iter2.py --name iter5/sweep`, `run_iter3.py`, `run_iter4.py costs|pareto` and `make_figures.py` under `CANARY_CALIBRATION=iter5`; `real_false_alarms.py`, `ibm_incidents.py`, `firefox_replay.py`, `gitlab_false_alarms.py --results results/iter5`;
  - seeds as in §4; about 12 hours of computing for the full rerun.
- **Appendix (not relied on by any rubric line):**
  - A: full parameter table with sources and confidence levels;
  - B: pre-registration summary and the post-hoc list;
  - C: full main-scenario table with every baseline, default and oracle-tuned row (`results/iter5/tables.md` §1);
  - D: sweep, wrong-model and price tables (`results/iter5/tables.md` §2–3);
  - E: IBM full table (`results/iter5/stats.md` §4) and per-symbol points (`results/iter5/distilled_tables.csv`);
  - F: extra figures: `pareto.pdf` (both drifts), `value_ceiling.pdf`, `belief_traces_vs_sprt.pdf`, `information_by_stage.pdf`.
  - Retire `sweep_margins`, `misspec_regret` and `cost_margins`; the forest plot supersedes them.

## Four figures are fixed; eleven smaller defects remain

After the 18 Nov fix commit (`9159847`), the four problems the content inventory flagged are resolved:
- **margins_forest:** sweep points are coloured by their own main; drift-sweep points are grey.
- **value_ceiling and scorecard:** both use the measured drift's best default (B1 Flagger) at both drifts.
- **policy_map_row:** states its drift and how silent bugs are drawn.
- **model_diagram:** the action arrow points at a stage, not the rollback rail.

Viewing the regenerated PNGs on 18 Nov turned up the remaining issues below. None changes a number; each needs either a small plotting fix or a caption clause.

| Figure | Remaining issue | Fix or caption duty |
|---|---|---|
| `model_diagram` | The "100%: shipped" text touches its box edge. The "action" label floats mid-figure, away from the arrow it names. The wide aspect (about 2.8:1) needs full width | Nudge the label and box text; use `figure*`. The caption says the 4-level symbols are SARSOP's and the baselines read 3 levels or raw metrics |
| `scorecard` | The minutes panel has no intervals (by design); the other panels' intervals hide behind the markers. The 0.0746 "best default" is B1, not that drift's actual best (CodeDeploy, +7.34 vs +7.51). Lower-case "flagger" | Caption states both facts; optionally capitalise the label |
| `value_ceiling` | Bar-end percentage labels overlap the error bars. Top labels crowd the dashed 100% line. The B1 bar at 0.0746 now reads 23%, where older notes quote 25% (the CodeDeploy default) | Offset the labels, or use Table 2 in the body and send this figure to the appendix |
| `margins_forest` | The legend sits on top of the "one knob changed" points. Square markers (post-hoc worlds) are not in the legend. The heading's "67 of 72" counts 2 post-hoc worlds and 2 CUSUM margins without saying so | Move the legend outside; add a square entry; caption names the 4 non-pre-registered margins |
| `pareto_simple` | The "harm from silent bugs alone" label overlaps the frontier line. Drift 0.0373 only | Nudge the label; the caption carries the D50 caveat and points to `pareto.pdf` for both drifts |
| `policy_map_row` | Shipping from 50% (only below P(mild) 0.33%) is invisible, so the healthy corner reads "hold". 10% shows a large hold region, unlike the "never holds at 10%" wording | Caption clause for each; "on reached beliefs" wording in the text |
| `belief_traces_vs_sprt` | Titles report medians of 20 releases (25 vs 30 / 35 min), not the tables' means (26 vs 33). No drift stated | Caption states median, n = 20 and drift 0.0373 |
| `real_false_alarms` | Fixed labels only; month names, not weeks C/D; omits the error-vs-latency split | Replace with Table 3 |
| `pareto` | The legend lists "SARSOP plus a blind coin-flip rollback", which is not visibly drawn | Drop the entry or draw it; appendix only |
| `information_by_stage` | Plots mutual information in bits, while the text quotes KL retention (76–83%): two different measures | Name the measure in the caption, or quote the matching numbers; appendix only |
| All generated figures | In-figure titles and annotations were written by Claude | Move the text into student-written captions, or name it in the AI disclosure |

## Label four post-hoc results and verify eight outside claims

Pre-registration (commit `0ecb7f8`, before fit commit `6e212d6`) is what makes the null real-data results credible, so every result added after the data or the results were seen must be labelled in the paper.

| Result | Status | Where it appears |
|---|---|---|
| Fit of τ and s, fit/test split, mains (τ, 2τ, s), sweep rule, 26 wrong-model worlds, T1 criterion [1/3, 3], T2 metric and comparison, T3 exploratory, T4 descriptive | **Pre-registered** | §4, §5.4, §6 |
| P(bad) 5% as the main (the user chose it against Claude's recommendation of 15%); the alphabet-tuning protocol (D35, D47); the in-flight cost (D15) | Fixed before the iteration 5 runs, after earlier iterations' results | §2, §3 |
| "Canary 5.3% slower for every release" worlds (D37): −0.61 ± 0.78 tie and +1.52 ± 0.20 | **Post hoc** | §5.4, Fig. 4 squares |
| T2 replay from the incident's start (D55) | **Post hoc, descriptive** | §6 |
| τ = 0.034 adjacent-window sensitivity; T2/T3 alarm-dating fix and rerun (D56) | **Post hoc** (SARSOP's T2 numbers unchanged) | §4, §6 |
| D57 analyses: value ceiling, ablation ladder, Holm/TOST/Wilson/block and cluster bootstrap, CUSUM (simulation and IBM), points table, extra tuning seeds, policy-structure check | **Added 18 Nov after the results, not pre-registered.** `stats_margins.csv` marks the CUSUM simulation margins `post_hoc=False`; still say "added after the main results" | §3, §4, §5.2, §5.4, §5.5, §6 |
| TOST margin ±0.5 outage-min/100 | **Chosen at analysis time** (justified as the oracle headroom) | §4, §5.4 |

The following claims rest on sources read only as snippets or secondary copies. Verify each before citing, or drop it:
- the AA228 rubric and spec themselves: the 11 Nov copy, host blocked on 18 Nov;
- Smith 1989 quotes: the 11 Nov copy;
- DORA's "elite ≤5%" change-failure rate and Google SRE's "70% of outages are due to changes": secondary sources;
- every quantitative detail of Li–Mao–Bojinov and Meta SHC;
- Krishnamurthy's structural (convexity and threshold) results and Lovejoy 1987: summaries;
- the Google/Waze same-age-baseline advice, Gandalf's "stop innocent rollouts", and Google's "50 time-series points" rule: blocked hosts;
- Rougier et al. and Mensh & Kording rule wording: secondary summaries;
- the IEEEtran and AAAI template details above, including AAAI's forbidden packages: general knowledge, not verified this session;
- AFDM page and equation numbers (Alg. 19.1 p. 381, eq. 19.7, eq. 14.4, Ex. 19.9): taken from `textbook_methods.md`; check them against `docs/dm.pdf` before typesetting.

Several internal inconsistencies also need one consistent wording in the paper:
- **state count:** 28, not 21;
- **symbol count:** 17 with the tuned alphabet, not "~10";
- **slowdown percentages:** log difference vs ratio;
- **week order:** C = Sep, D = Mar;
- **QMDP:** "never ships", not "+124.96";
- **"never holds at 10%":** true on reached beliefs only;
- **freeze date:** Sun 29 Nov (D57), not CLAUDE.md's 30 Nov;
- **D19 (τ = 0.10):** still marked "Active" though superseded by D34 and D54.

## Conclusion

The template's main lesson is that this paper's risk is crowding, not thin evidence. A two-column layout and a single iteration 5 headline buy the space. Two things then do most for the 60 communication points: a 1.7-page results section that answers "why a POMDP" with the ladder and the value ceiling rather than a bare margin, and a real-data table that presents the latency offset as a located, pre-registered failure. The value ceiling changes what the abstract can honestly claim. SARSOP leaves at most 0.55–0.62 outage-min/100 on the table, against roughly four times as much for the best tuned rule. So a small headline margin reads as near-complete capture rather than a marginal win.

The decisions still open belong to the student, not to the template:
- confirm the page-limit treatment on Ed before cutting anything to the appendix;
- record the template switch from `jmlr2e` as a decision;
- decide whether captions and in-figure text will be rewritten or disclosed.

Once those are settled, a LaTeX skeleton with keyword-only `\note{}` placeholders and a compile guard can be generated from this section list without crossing the own-words line.
