# AA228/CS238 Autumn 2026 final paper: format rules, submission, and how the rubric should shape each section

Research date: 2026-11-18. Scope: format and rubric only (no paper prose; course rule D7).

**Source provenance (read first).**
- The course site (aa228.stanford.edu), the Smith 1989 PDF host (www2.eecs.berkeley.edu), web.stanford.edu (past reports), web.archive.org and overleaf.com were **all blocked by this session's network proxy on 18 Nov** (CONNECT 403 / ENOTFOUND). Live re-reading was therefore impossible.
- The primary source is the verbatim copy of the course pages saved on 11 Nov: `research_notes/Canary rollout POMDP project plan/course_requirements.md` (abbreviated **CR** below; it quotes https://aa228.stanford.edu/final-project/ and https://aa228.stanford.edu/, both WordPress-modified 2026-10-22). Smith 1989 Section 4 quotes also come from CR §7, which read the PDF on 11 Nov.
- A web search on 18 Nov returned a snippet of the live Final Project page that still matches CR: "4-6 page paper ... typical conference style with an abstract, introduction, etc.", the AAAI/AIAA/NeurIPS/IEEE template list, "LaTeX versions look better, though Word is accepted", and the rubric lines on abstract, quantitative analysis and figures — [search result for aa228.stanford.edu/final-project](https://aa228.stanford.edu/final-project/). No evidence of a change since 11 Nov was found. Ed, Gradescope and Canvas (where any change would be announced) are behind login and were not checked. **Flag: the student should check Ed before drafting.**
- Do not confuse with **AA228V** (Validation of Safety-Critical Systems, a different course), whose final-project page says the report is worth 15% — [aa228v.stanford.edu/final-project](https://aa228v.stanford.edu/final-project/). Likewise AA222's "4-6 pages including references" rule is a different course — [aa222.stanford.edu/projects/final-project](https://aa222.stanford.edu/projects/final-project/). Neither applies here.

---

## Q1. Exact format and submission rules (template, page limit, fonts/columns, sections, abstract, author info, mechanics, solo vs group)

### Takeaway
The paper is a **4–6 page PDF in "typical conference style with an abstract, introduction, etc."**, using the AAAI, AIAA, NeurIPS or IEEE template, or "the template of another conference of your choice". It is submitted as a PDF on Gradescope by **Fri 4 Dec 2026, 5pm Pacific**, with a 72-hour penalty-free grace and then zero credit. The course sets **no** rules on fonts, margins, columns or abstract length, and does **not** say whether references, appendix or the AI disclosure count toward the 6 pages (staff question 6, still open). A solo author needs no contributions section.

### Cited Findings
**Spec, verbatim.** "Write a 4-6 page paper describing your research. It should follow the typical conference style with an abstract, introduction, etc. State the problem you are trying to solve, introduce your approach, and review the relevant literature. The experiments should be described in sufficient detail so that someone with a reasonable background in the area could reproduce your results. Show your results and discuss the conclusions that can be drawn. You can use the AAAI, AIAA, NeurIPS, or IEEE paper templates (the LaTeX version looks better, but Word will be accepted)—or you can use the template of another conference of your choice." — [Final Project, Option 1: Paper](https://aa228.stanford.edu/final-project/) via CR §2

**Templates the page links.** AAAI http://www.aaai.org/Publications/Author/author.php ; AIAA https://www.aiaa.org/techpresenterresources/ ; NeurIPS https://nips.cc/Conferences/2016/PaperInformation/StyleFiles (the 2016 page) ; IEEE http://www.ieee.org/conferences_events/conferences/publishing/templates.html — [Final Project](https://aa228.stanford.edu/final-project/) via CR §2

**Tooling advice.** "If you end up using LaTeX, we recommend using the biblatex package to manage references, pgfplots for plotting data, and tikz for drawing figures—but you are free to use whatever you want." — [Final Project](https://aa228.stanford.edu/final-project/) via CR §2

**No course-provided final-paper template.**
- The course offered only "an optional LaTeX template on Overleaf for your proposal write-up" (https://www.overleaf.com/read/ddwygbxkfzkv#3aab4c). The template's contents could not be read (login wall) — CR §2.

**What the student's proposal used.**
- The submitted proposal is single-column, 11 pt, with a small-caps running head "Decision Making Under Uncertainty" and an author block (name, email, "AA228/CS238, Stanford University").
- Its numbered sections are 1 Goal, 2 Decision Making, 3 Sources of Uncertainty, 4 Sketches of Solution (Optional), 5 AI disclosure policy, then References, with author–year citations.
- The page-2 running head reads "It's cool, I promise".
- Source: `docs/AA228_CS238_Project_Proposal___Cezary_Troska.pdf` pp. 1–2 (viewed 18 Nov).
- The status-update skeleton reuses that style: `\documentclass[twoside,11pt]{article}`, `\usepackage{jmlr2e}`, `\ShortHeadings{...}`. Its comment says to "copy your proposal's Overleaf preamble (jmlr2e.sty)" — `docs/status-update/status_update.tex` lines 12–21.
- jmlr2e is the *Journal of Machine Learning Research* style. The `\ShortHeadings` command sets its running heads — [JMLR formatting checklist](https://www.jmlr.org/beta/format/formatting-errors.html); [Overleaf JMLR template](https://www.overleaf.com/latex/templates/jmlr-template/zqvxjzpbgxvb).

**Page limit.**
- The page states "4-6 page" and nothing else.
- Whether references, appendices or the AI disclosure count is "not stated anywhere on the Autumn 2026 site" — CR §2 Gaps, §4 Gaps.
- It is logged as open staff question 6, with the default "References excluded; appendix allowed but not graded" — `docs/staff-questions.md` row 6. The "Answered" section reads "_None yet._" (same file).

**Practice in past papers (not a rule).**
- Publicly readable 2018–2020 AA228 reports run "5–9 pages including references".
- The best solo exemplar (Fall 2020, AIAA style) is 10 pp including a 2-page appendix: https://web.stanford.edu/class/aa228/reports/2020/final49.pdf
- A solo IEEE two-column paper is 6 pp: https://web.stanford.edu/class/aa228/reports/2018/final139.pdf
- Source: `research_notes/Canary rollout POMDP project plan/past_projects.md` Q2. Rules in those years may have differed.

**Required content elements.**
- The spec names an abstract, introduction, problem, approach, literature review, reproducible experiments, results and conclusions.
- The rubric adds "limitations, assumptions, and future work" and citations for "any algorithms and software not developed in the scope of the project" — CR §2–3.

**Group vs solo.**
- "If you are in a group, please include a section after the conclusions that explains how each group member contributed to the project."
- "all research projects will be graded with the same standard regardless of the number of people in the group" — CR §2, §4.

**Submission mechanics.**
- Required file: "Write-up — Must be in PDF format". No code, data or supplementary upload is listed.
- "Please have ONE group member submit your final report on Gradescope."
- Gradescope course link: https://www.gradescope.com/courses/1104743 — CR §1–2.

**Deadline.**
- The schedule sheet row reads "4-Dec, Due: Final Project". Its header reads "All assignments are due on Fridays at 5pm Pacific".
- The late policy reads "0% penalty for 72 hours (no questions asked) ... after which you receive 0 credit". That makes the grace end Mon 7 Dec, 5pm PST. This date is **derived**; the site does not print it — CR §1.

**Alternative format.** A video (MP4, "2-3 minutes for individuals") may replace the paper. The syllabus reads "20% Paper **or** Video" — CR §1–2.

**Related or other work.** "you must make the relationship to your other work clear in your proposal and final paper and describe how you have extended this research for this class". This is triggered by graduate research or another class project — CR §4.

**4-unit students.** "We encourage that the paper (or video) that is produced should be ready for submission to a peer-reviewed conference but this is not required." 4-unit students must spend "30 additional hours" — CR §3.

### Inferences
**The proposal's JMLR-style class is a journal template, not a conference one.**
- The spec allows "another conference of your choice", so jmlr2e is arguably outside the letter of the rule. It is probably tolerated, since the course accepted it for the proposal and nothing forbids it.
- Its single-column 11 pt layout also holds markedly less per page than a two-column template.
- The grading audit already found the project "has more results than 6 pages can hold" (`research_notes/Improving the canary POMDP paper/grading_and_gap_audit.md` Q1). That makes a **two-column template (IEEE conference or AAAI) the practical choice**.
- This is the student's decision. It should go in `docs/decisions.md`.

**Template specifics.** These come from general knowledge and were **not verified this session**; check them against each template's own instructions.
- IEEE conference: `\documentclass[conference]{IEEEtran}`, two columns, 10 pt, numeric `[1]` citations via IEEEtran.bst.
- AAAI: two columns, 10 pt Times. Its author kit forbids several packages (e.g. hyperref, geometry), which may clash with the course's biblatex suggestion.
- NeurIPS: single column, 10 pt. Its style file anonymises authors unless the `final` option is passed, so a submission without it shows "Submitted to" and no name.
- AIAA: single column.

**Page count.**
- Until staff answer question 6, the safe target is **main text, figures and tables within 6 pages**. References, the AI disclosure and any appendix would follow, and the main text should not need the appendix to be understood.
- If the student wants zero risk, fit references and the disclosure inside 6 pages too. With a two-column template this is feasible.

**Running head.** Remove or replace the running head "It's cool, I promise" (jmlr2e `\ShortHeadings`) — also flagged in `grading_and_gap_audit.md` Q3 housekeeping.

**Author block.**
- The course says nothing about anonymising the paper; only *reviews* must omit the reviewer's name.
- The proposal carried the student's name, so a named author block (name, email, "AA228/CS238, Stanford University") is consistent.
- Do not use NeurIPS's anonymous mode by accident.

**Solo author.** Omit the contributions section. A line stating that the project draws on the student's professional experience (proposal §1), with no employer code or data, would pre-empt the "relationship to other work" rule, though that rule is not strictly triggered (CR §4 Inferences).

### Gaps
- Whether references, appendix and AI disclosure count toward 4–6 pages (staff Q6; Ed not checked).
- Any font, margin or abstract-length rule: none exists on the site. Abstract length is set only by the chosen template's convention.
- Whether Gradescope asks the submitter to assign pages to rubric items (common on Gradescope; not verifiable without login).
- Whether any Ed or Canvas announcement changed the format or deadline after 11 Nov.
- Whether the student is enrolled for 3 or 4 units, which changes the "conference-ready" expectation.

---

## Q2. The grading rubric (all criteria, points) and what each means for each paper section

### Takeaway
The paper is marked out of **120 points, scaled to 20% of the course grade**:
- **20 points for submitting**;
- ten criteria worth **10 points each**.

Six of the ten criteria (60 points) concern communication: problem, approach, figures, structure, writing and abstract. Four (40 points) concern substance: justification, analysis, discussion with limitations, and references. **No criterion rewards novelty or beating a state of the art.** Each criterion maps onto one or two sections, giving the checklist below.

### Cited Findings
**The rubric, verbatim** — [Final Project, Grading](https://aa228.stanford.edu/final-project/) via CR §3:

| Criterion | Descriptor (verbatim) | Pts |
|---|---|---|
| Submitted | — | 20 |
| Problem Clearly Stated | "Succinct and clear problem description appropriate for other members of the course." | 10 |
| Approach Clearly Stated | "Succinct and clear approach description appropriate for other members of the course." | 10 |
| Appropriateness of Approach | "It is justified why the specific approach in question was chosen for the problem at hand." | 10 |
| Analysis and Results | "The approach described was quantitatively analyzed according to a set of clearly described metrics, and the results of this analysis presented as figures/tables/graphs/etc." | 10 |
| Clarity of Drawings, Graphs, Tables | "The drawings, graphs and tables included support the points that are made in the paper/presentation. Complex concepts that require diagrammatic or visual presentation are appropriately presented." | 10 |
| Quality of Discussion and Conclusion | "The conclusions follow logically from the presented results. Salient aspects of the experiments that were introduced earlier are included in the discussion. The conclusion also includes discussion of limitations, assumptions, and future work." | 10 |
| Adequacy of References and Discussion of Prior Work | "If the project is a follow-on from an ongoing larger research project, previous or closely related publications are summarized and cited in order to provide adequate background. If the project is new but closely related to existing research in literature, the relevant sources are cited and discussed. Finally, citations are provided for any algorithms and software not developed in the scope of the project." | 10 |
| Structure of Paper / Presentation | "The paper/presentation is divided into sections that make it easy to read/listen and follow." | 10 |
| Writing Quality / Presentation Quality | "Terms are properly defined and there is no unnecessary jargon. Sentences come to logical conclusions. The writing/speaking structure does not interfere with comprehension." | 10 |
| Abstract or Overview | "There is a reasonable abstract, overview or table of contents present in the paper/presentation. May be written or spoken." | 10 |
| **Total** | | **120** |

**Weight and history.**
- "The final report is worth 20% of your grade. The total score out of 120 points will ultimately be scaled to a score out of 20."
- The syllabus reads "Final project: 28% — 3% Proposal — 3% Status Update — 20% Paper or Video — 2% Peer Review".
- The limitations sentence is new since the 2024 rubric.
- Source: CR §3.
- The 18 Nov search snippet confirms the abstract, quantitative-analysis and figure descriptors are still live — [search result](https://aa228.stanford.edu/final-project/).

**Scope.** "describe an approach (existing or newly developed), apply the approach to a problem of interest ..., and analyze the performance of the approach according to a set of metrics." — CR §3

**Target reader.** "appropriate for other members of the course", i.e. a classmate who knows *Algorithms for Decision Making*, the official course text ("The textbook serves as the official lecture notes") — CR §3, §6.

### Inferences
- Each 10-point criterion is worth about 1.67% of the course grade (10/120 × 20%). The 20 "Submitted" points (about 3.3%) are banked by an on-time PDF — CR §3 Inferences.
- Because 60 of the 100 quality points are for communication, the remaining hours are worth more in definitions, figure choice and structure than in new experiments — `grading_and_gap_audit.md` Q1.
- **"Appropriate for other members of the course":**
  - define domain terms the textbook lacks (canary, stage, SLO, rollback, telemetry window, Flagger/Argo/Kayenta) at first use;
  - use the textbook's POMDP notation (S, A, O, T, O, R, b, alpha vectors) so readers recognise it.

#### Per-section checklist (rubric line → what the section must visibly contain)
Recommendations only, built from the rubric above plus project facts. Page shares are suggestions for a two-column 6-page body.

1. **Title + author block + Abstract** (Abstract or Overview, 10).
   - The abstract states the problem, the method (POMDP, SARSOP), the comparison (tuned industry rules), the headline result in **measurable units**, and the real-data caveat.
   - Make sure the abstract describes *this* paper (Smith: "Does the abstract describe the paper?", CR §7).
   - Fix the running head and keep the name and affiliation.
2. **Introduction** (Problem Clearly Stated, 10; Writing, 10).
   - A succinct decision problem: progress / hold / rollback at each stage, under noisy telemetry and a hidden release health.
   - Why it is a decision under uncertainty.
   - State the contribution claims **early** (Smith: "Does the author tell you (early in the paper) what he has accomplished?", CR §7).
   - A one-sentence reader map of the sections helps the Structure line.
3. **Related work** (Adequacy of References, 10).
   - Cite and *discuss* (not only list) the canary and sequential-test prior work: Lindon et al. KDD 2022; Uber mSPRT, Zhao et al. 2019; Pritchard et al. 2022; Kayenta/Spinnaker; Beyer et al. 2016.
   - Cite the POMDP background: Kurniawati et al. 2008; Ong et al. 2010; the textbook.
   - Hedge novelty ("to our knowledge"; staff Q17).
   - Source list in `grading_and_gap_audit.md` Q3 item 1 and `research_notes/Improving the canary POMDP paper/related_work_and_novelty.md`.
   - Smith asks: "Are distinctions between this and previous work given and are they specific?" (CR §7).
4. **Problem formulation / Model** (Approach Clearly Stated, 10; Clarity of Drawings, 10; reproducibility clause).
   - The full tuple: states (health × stage, plus terminals), actions, transitions, observation model and alphabet construction, reward in outage-minutes, γ.
   - A **parameter table** with a "measured / assumed + swept" column.
   - **One schematic diagram.** The rubric names "Complex concepts that require diagrammatic or visual presentation"; no model diagram existed as of the 18 Nov audit (`grading_and_gap_audit.md` Q3 item 1).
5. **Approach / Methods** (Approach Clearly Stated, 10; Appropriateness of Approach, 10; References, 10).
   - The solver (SARSOP, cited with algorithm, APPL and the SARSOP_jll v0.96.1 build; staff Q8) and the Bayes filter.
   - The baselines (each tuned rule cited to its real tool).
   - An explicit **"why a POMDP rather than a threshold rule, an SPRT, or QMDP"** paragraph. The rubric line is "It is justified why the specific approach ... was chosen".
   - The ablation ladder (QMDP/FIB, then belief threshold B7, then SARSOP with fixed and with tuned symbols, against SPRT) is the planned evidence (D57 in `docs/decisions.md`).
6. **Experimental setup** (Analysis and Results, "clearly described metrics", 10; reproducibility clause).
   - Define every metric before the results: % of bad releases shipped, % of healthy releases rolled back, minutes to ship, outage-minutes per 100 releases. Each needs units and a direction (higher or lower is better).
   - Give episode counts, seeds, the tune-on-seed-A / report-on-seed-B protocol, CI method and the pre-registration.
   - Smith asks: "If the simulation is stochastic, are confidence intervals on the results given?" (CR §7).
7. **Results** (Analysis and Results, 10; Clarity of Drawings, 10).
   - Show quantitative results as tables and figures, every number with a CI.
   - Every figure needs labelled axes and units, a legible font at column width, and a caption that says what point it supports. Smith asks: "Are the figures and tables well labeled? Are the figures legible?" (CR §7).
   - Each figure should be referenced and interpreted in the text, not left to speak for itself.
8. **Discussion** (Quality of Discussion and Conclusion, 10).
   - Explain *why* the results occur. Smith asks: "Is there an adequate discussion of 'why' these results were obtained?" (CR §7).
   - Bring back "salient aspects of the experiments introduced earlier": the real-data tests, the misspecified worlds, the price sweeps.
9. **Limitations, assumptions, future work** (part of Discussion/Conclusion, 10; explicitly graded since the post-2024 rubric).
   - State each assumption: static health, discretised telemetry, synthetic main evaluation, assumed prices, latency offset.
   - Give its evidence and its consequence.
   - Smith asks: "What are the assumptions? How realistic are they? If they aren't realistic, does it matter? How sensitive are the results to the assumptions?" (CR §7).
10. **Conclusion** (Discussion/Conclusion, 10). Only claims that "follow logically from the presented results". No new results here.
11. **AI disclosure** (required by the syllabus; see Q3). Place it at the end.
12. **References** (Adequacy of References, 10).
    - Include software and datasets: SARSOP binary, Python libraries if material, Wikimedia, IBM, Firefox, GitLab, Zenodo, NASA data.
    - The rubric says "citations are provided for any algorithms and software not developed in the scope of the project".
13. **Whole paper** (Structure, 10; Writing, 10).
    - Numbered sections in conventional order.
    - Use one unit system and one headline scenario throughout (`grading_and_gap_audit.md` Q3 item 3).
    - Avoid internal labels (D-numbers, "iter5", "B6") unless defined.

### Gaps
- No graded exemplars or score distributions are published, so how strictly each line is applied is unknown — CR §5, §7.
- The proposal "expectations and suggestions" Drive document (login) is the likeliest place for extra guidance; it was never read — CR §3 Gaps.
- Any status-update feedback from staff (Gradescope) is not visible from here and could re-weight priorities.

---

## Q3. Required AI-use disclosure: placement, content, page-limit status

### Takeaway
The syllabus requires "an AI disclosure statement at the end of your written report, identifying any AI tools used and the purpose for which each was used". Nothing more is specified: no format, no length, no word on whether it counts toward the page limit. This project's disclosure should list each tool or model and each purpose: research, code and tests, experiments, figures, tables, critique. It should state that the prose is the student's own. Place it after the Conclusion. The proposal's own §5 bullet list is a precedent the course has already accepted.

### Cited Findings
- **Requirement, verbatim.** "Projects should also include an AI disclosure statement at the end of your written report, identifying any AI tools used and the purpose for which each was used because this practice will ensure you are holding yourself accountable in your AI usage and learning the course material. Students uncertain whether a particular use falls within course policy should ask a TA." — [Home, LLM Usage Policy](https://aa228.stanford.edu/) via CR §2, §4
- **Final-project AI policy, verbatim.** "You may use AI tools to generate, revise, and debug code, and you may incorporate AI-generated code directly without retyping it. You must review and test the code you use, understand the underlying methods, and be able to explain how your implementation works. Your choices of methods, evaluation of results, and conclusions must reflect your own understanding and judgment. You remain responsible for the accuracy of your code. We still expect your written work (e.g., proposal, status update, and final report/slides) to be in your own words." — [Final Project](https://aa228.stanford.edu/final-project/) via CR §4
- **Format and page-limit status.**
  - No format, length or page-limit treatment is specified — CR §4 Gaps.
  - Staff question 7 is open with the default "Short table + a statement that the prose is the student's own" — `docs/staff-questions.md` row 7.
  - Staff question 9 (keeping Project 3 code separate; "say so in the disclosure") is also open — same file, row 9.
- **Precedent.** The proposal's "5. AI disclosure policy" section is a bullet list of uses (finding sources, checking the representation, "Grammatical corrections and LaTeX syntax assistance"), placed before References — `docs/AA228_CS238_Project_Proposal___Cezary_Troska.pdf` p. 2.
- **Facts for this project** (to be written up by the student):
  - Claude Code (Anthropic; Claude Fable 5.2 and Claude Opus 5.5) was used for literature and source research, writing and reviewing the Python code and tests, running experiments and producing figures.
  - Every AI-assisted commit carries a Co-Authored-By trailer.
  - Source: `docs/status-update-kit.md` "AI-use facts for the disclosure line".
  - CLAUDE.md adds that transcripts are exported per iteration as an audit trail.

### Inferences
- **Placement.** Put it after the Conclusion. Before or after References is permissible, since both are "at the end". Make it a numbered or unnumbered section titled e.g. "AI Disclosure".
- **Content checklist:**
  - (a) each tool and model by name;
  - (b) each purpose, mapped to deliverable parts: code/tests, solver wrapper, experiments, data search, figures, tables (including any captions or table text Claude drafted), critique and rubric checks, LaTeX help;
  - (c) what the student did: reviewed and understood the code, made the modelling and evaluation decisions, wrote all prose;
  - (d) an audit-trail pointer (commit trailers, exported transcripts);
  - (e) optionally, that no Project 3 code was shared (staff Q9).
- **Captions are prose.** In the status update, Claude drafted the table caption (D45). For the paper, the student should write or rewrite all captions, or disclose explicitly that table and figure text was AI-generated. Rewriting is the safer route under "written work ... in your own words".
- **Page count.** Until staff Q6/Q7 are answered, keep the disclosure short (a 3–6 row table or a short list) so it fits inside 6 pages if needed.

### Gaps
- Whether the disclosure counts toward the page limit, and whether a table format is acceptable (staff Q6, Q7 unanswered).
- Whether staff expect the disclosure to name specific model versions (good practice; not required by the text).

---

## Q4. Code/reproducibility expectations and appendices

### Takeaway
No code upload is collected, but the spec requires that experiments be described "in sufficient detail so that someone with a reasonable background in the area could reproduce your results". The model, every parameter, the solver settings and the evaluation protocol must therefore be **in the paper**. A repository link is neither required nor forbidden; past papers included GitHub links. Appendices are not mentioned anywhere: treat one as allowed but possibly unread.

### Cited Findings
- **Reproducibility clause.** "The experiments should be described in sufficient detail so that someone with a reasonable background in the area could reproduce your results." — [Final Project](https://aa228.stanford.edu/final-project/) via CR §2
- **What is submitted.** The only required file is the PDF write-up. There is "No statement on whether a code repository link is expected or allowed in the paper" — CR §2 Gaps.
- **Libraries.** Any language and libraries are allowed: "you may use any libraries or software available to you" — CR §4. They must be cited (rubric References line, Q2).
- **Product or tool framing** (not this project's framing). Such projects "should include a demonstration ... and, if applicable, provide access to the product/tool (e.g., through an online link ...)" — CR §2.
- **Past practice.**
  - Two public past papers put code on GitHub (P9 Fall 2018, P10 Fall 2020).
  - P8 (best solo exemplar) put all matrices in a 2-page appendix.
  - P11 put fitted distributions in an appendix figure.
  - Source: `past_projects.md` Q2.
- **Appendix status.** Not covered by the course; staff Q6 default "appendix allowed but not graded" — `docs/staff-questions.md`.
- **AI policy.** The student must "be able to explain how your implementation works" — CR §4.
- **SARSOP binary.** It is a prebuilt SARSOP_jll v0.96.1 binary with a mixed Apache-2.0 / zlib / GPL-2.0 licence, run as a subprocess and kept out of the repo — `CLAUDE.md` "Language and stack". The citation default is "Kurniawati et al. 2008 + APPL + SARSOP_jll v0.96.1" — `docs/staff-questions.md` row 8.

### Inferences
- **Reproducibility checklist for the body** (a table is fine):
  - state and action sets; transition rule; observation likelihoods with fitted parameters and their data source; alphabet construction and tuning; reward values in outage-minutes; γ;
  - SARSOP settings (timeout, convergence gap reached);
  - baseline definitions and tuning grids;
  - episode counts per health state, seeds, the tuning/reporting split, the CI method (paired, common random numbers), and the pre-registration commit.
- **A repository link** strengthens reproducibility and the "conference-ready" aim. Only include it if the repo is (or will be) public. Make sure the SARSOP binary and gitignored data stay out (licence) and that no personal data is exposed. This is the user's decision.
- **Main text vs appendix.** Write the main text to stand alone. Use any appendix only for the full matrices or parameter grids and extra figures. Do not put anything a rubric line depends on (metrics, the main result, limitations) only in the appendix.

### Gaps
- Whether an appendix beyond 6 pages is read or penalised (staff Q6).
- Whether the repository is intended to be public. Not stated in the repo docs read.

---

## Q5. How peer reviewers will judge the paper (Smith 1989 §4)

### Takeaway
Two randomly assigned classmates will review the paper. They must answer the seven Section 4 questions of Smith's "The Task of the Referee". Peer reviews are graded for the *reviewer* (2% of the grade), and nothing says they affect the author's grade. Still, they show what readers will probe: a clear goal stated early, valid method, correct execution with confidence intervals, conclusions that follow, assumptions and their sensitivity, simulation realism, and legible figures.

### Cited Findings
- **Reviewing instructions, verbatim.** "you will be randomly assigned two student papers (or videos) to peer review ... Each of your reviews should be 1 page. You will be graded according to the quality and constructiveness of your review. Your reviews will be provided anonymously to the authors". Also: "you will need to answer the questions listed in Section 4 of Smith's article". Due Fri 11 Dec 5pm, worth 2% — [Final Project, Peer Review](https://aa228.stanford.edu/final-project/) via CR §1, §7
- **Smith 1989 §4 headings, verbatim and in order:**
  1. "What is the author trying to do?"
  2. "Is the goal of this paper significant?"
  3. "Is the method of approach valid?"
  4. "Is the actual execution of the research correct?"
  5. "Are the correct conclusions being drawn from the results?"
  6. "Is the presentation satisfactory?"
  7. "What did you learn?"

  Source: [Smith 1989, CSD-89-511, pp. 3–5](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf) via CR §7, read 11 Nov. The Berkeley host was unreachable on 18 Nov. The same question list appears in derived teaching decks found on 18 Nov — [Paderborn reviewing slides](https://en.cs.uni-paderborn.de/fileadmin-eim/informatik/fg/hpc/teaching/SS2018/Seminar-HPC-FPGA/04-Reviewing.pdf); [Berkeley tech-report record](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/6154.html).
- **Sub-questions relevant here, verbatim (CR §7):**
  - "What is the problem being considered? Is it clearly stated?"
  - "Does the author tell you (early in the paper) what he has accomplished?"
  - "Is the author aware of related and previous work, both recent and old? ... Are distinctions between this and previous work given and are they specific?"
  - "What are the assumptions? How realistic are they? If they aren't realistic, does it matter? How sensitive are the results to the assumptions?"
  - "E.g. data is available, but the author is using a random number driven simulation, with unrealistic parameters."
  - "Is the simulation methodology described in sufficient detail to convince the reader that the results are valid? If the simulation is stochastic, are confidence intervals on the results given?"
  - "did he simulate the original system or a plausible model of it, or did he simulate his approximate mathematical model of the system?"
  - "Is there an adequate discussion of 'why' these results were obtained?"
  - "Does the abstract describe the paper? Does the introduction adequately explain the problem and the framework for the research? Are the figures and tables well labeled? Are the figures legible?"
- **Smith §9 advice to authors.** "ask yourself: how will this paper do when refereed according to the criteria given here?" — CR §7

### Inferences
Map each Smith question to a place in the paper where a reviewer can find the answer in one look:
- **Q1 (goal).** A contributions list in the Introduction.
- **Q2 (significance).** Motivation with the cost of bad releases and false rollbacks in operational units.
- **Q3 (method valid).** The POMDP justification and baseline tuning protocol, which must be fair: rules tuned on a separate seed, and "oracle tuning" reported.
- **Q4 (execution correct).**
  - CIs everywhere; solver convergence (SARSOP bound gap); paired CRN.
  - The **misspecification worlds** directly answer "did he simulate his approximate mathematical model of the system?". Make that link explicit.
  - The calibration from public data answers "random number driven simulation with unrealistic parameters".
- **Q5 (conclusions).** Claims scoped to "under a calibrated model, robust across pre-registered wrong worlds". Report the real-data ties honestly (D6 realism rule; `grading_and_gap_audit.md` Q3 item 9).
- **Q6 (presentation).** Legible figures at column width; defined terms.
- **Q7 (what did you learn).** One or two crisp takeaways, e.g. why QMDP never ships. A reviewer should be able to restate them.

### Gaps
- Past peer-review examples (SharePoint, Stanford login) were not read — CR §5.
- Whether peer-review content is shared with graders or influences the author's grade: not stated.

---

## Q6. The "own prose" rule and what it means for a paper template

### Takeaway
The course requires written work, explicitly including the "final report", to be "in your own words". The project's rule D7 restates it: AI may write code; the paper's text must be the student's, and Claude supplies only facts, tables, figures and critique. A LaTeX template for the paper may therefore contain only structure: preamble, section headings, comments with word or page budgets, keyword-only `\note{}` placeholders, figure and table environments, and the bibliography. It must contain **no drafted sentences**, including abstract text, captions written as prose, or disclosure wording.

### Cited Findings
- "We still expect your written work (e.g., proposal, status update, and final report/slides) to be in your own words." — [Final Project](https://aa228.stanford.edu/final-project/); [Home, LLM Usage Policy](https://aa228.stanford.edu/) via CR §2, §4
- "Your choices of methods, evaluation of results, and conclusions must reflect your own understanding and judgment." — same source, CR §4
- **D7** reads: "AI may write code. The status update, paper and peer reviews must be the student's own text; Claude supplies facts, tables, figures and critique only." — `docs/decisions.md` lines 109–111. `CLAUDE.md` "Course rules" says the same.
- **Established pattern.** The status-update skeleton uses grey `\newcommand{\note}[1]{{\color{gray}\itshape [#1]}}` placeholders, each holding "Keywords only; write your own sentences" with a word budget. Its header reads "Grey \note{...} text is raw material: replace each with your own words" — `docs/status-update/status_update.tex` lines 1–20, 37–45. For that document the user limited Claude to "keyword notes and the numbers table" (D45, `docs/decisions.md` lines 338–339).

### Inferences
**Template rules that follow:**
- (a) keep `\note{}` placeholders keyword-only, with facts, numbers and file pointers;
- (b) add a compile-time guard, e.g. a `\note` that renders red or a final-mode switch that errors if any `\note` remains, so no placeholder is submitted;
- (c) leave captions as `\note{}` keywords for the student to word;
- (d) tables of numbers and generated figures are acceptable as Claude output, but the AI disclosure must say so (Q3);
- (e) the `.bib` file is fine to generate (citations are data, not prose), but verify each entry.

**Critique is allowed.** Claude can check the student's draft against the Q2 checklist and the Smith questions, and flag issues with references to rubric lines, without rewriting sentences.

### Gaps
- The course does not define where "own words" ends for captions, table headers and bibliography entries. The conservative reading above is an inference; asking a TA resolves it (the syllabus itself invites this: "Students uncertain whether a particular use falls within course policy should ask a TA").
