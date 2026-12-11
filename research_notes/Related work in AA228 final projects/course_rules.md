# What the AA228/CS238 course rules say about related work and citations (Autumn 2026)

Research date: 2026-12-07.

**Source provenance (read first).**
- **The live course site could not be read today.** aa228.stanford.edu, aa228v.stanford.edu, the IEEE Author Center (journals.ieeeauthorcenter.ieee.org), CTAN mirrors and the Penn State library guide all failed through this session's network proxy (curl: CONNECT 403; WebFetch: ENOTFOUND).
- The **Autumn 2026 wording** therefore comes from the verbatim copy saved from the live raw HTML on **2026-11-11**. It is in `research_notes/Canary rollout POMDP project plan/course_requirements.md`, abbreviated **CR** below. The page's WordPress "modified" stamp was 2026-10-22.
- The 18 Nov format note (`research_notes/Canary POMDP paper template/course_format_and_rubric.md`, abbreviated **CFR**) found a search snippet of the live page that still matched CR. Today's searches returned the same page (https://aa228.stanford.edu/?p=320) but not its full text.
- **One older, undated AA228 page was read live today:** https://web.stanford.edu/class/aa228/projects/final/. It has no year. Its deadlines (paper 9 Dec, peer review 11 Dec) and its 5%/20%/5% weights point to a pre-2024 offering. It is marked **[OLDER]** wherever it is quoted.
- The IEEEtran class and its BibTeX style were read from the local TeX Live install: `/usr/share/texlive/texmf-dist/bibtex/bst/ieeetran/IEEEtran.bst`, version 1.14 (2015/08/26).
- Ed, Gradescope and Canvas are behind a login and were not checked. Staff may have clarified page limits or references there.

---

## Q1. Do the official final-project page, rubric or template mention related work, prior work, literature, references, citations or a bibliography? Is a related-work section required, and how is it graded?

### Takeaway
- **A literature review is required, but a section titled "Related Work" is not.** The spec tells you to "review the relevant literature".
- **References and prior work are one of ten graded criteria:** 10 of the 100 quality points, or 10 of 120 counting the 20 points for submitting.
- **The rubric asks for three things:**
  - cite the relevant sources;
  - *discuss* them, not just list them;
  - cite "any algorithms and software not developed in the scope of the project".
- **The course names no section order and no minimum number of references.**

### Cited Findings
- **Spec, verbatim (Autumn 2026):** "Write a 4-6 page paper describing your research. It should follow the typical conference style with an abstract, introduction, etc. State the problem you are trying to solve, introduce your approach, and review the relevant literature. The experiments should be described in sufficient detail so that someone with a reasonable background in the area could reproduce your results. Show your results and discuss the conclusions that can be drawn." — [Final Project, Option 1: Paper](https://aa228.stanford.edu/final-project/) via CR §2 (saved 11 Nov).
- **Rubric row, verbatim (Autumn 2026), 10 points:** "Adequacy of References and Discussion of Prior Work — If the project is a follow-on from an ongoing larger research project, previous or closely related publications are summarized and cited in order to provide adequate background. If the project is new but closely related to existing research in literature, the relevant sources are cited and discussed. Finally, citations are provided for any algorithms and software not developed in the scope of the project." — [Final Project, Grading](https://aa228.stanford.edu/final-project/) via CR §3.
- **Rubric structure (Autumn 2026):**
  - 20 points for "Submitted";
  - ten criteria at 10 points each: Problem, Approach, Appropriateness of Approach, Analysis and Results, Drawings/Graphs/Tables, Discussion and Conclusion, References and Prior Work, Structure, Writing, Abstract;
  - 120 points in total, scaled to 20% of the course grade.
  - Source: [Final Project, Grading](https://aa228.stanford.edu/final-project/) via CR §3.
- **Two other rubric lines touch literature:**
  - "Appropriateness of Approach": "It is justified why the specific approach in question was chosen for the problem at hand."
  - "Writing Quality": "Terms are properly defined and there is no unnecessary jargon."
  - Source: same rubric, CR §3.
- **Relationship to other work, verbatim (Autumn 2026):** "Your topic may be related to your graduate research or another class project (so long as permission is granted by the instructor of your other class); however, you must make the relationship to your other work clear in your proposal and final paper and describe how you have extended this research for this class." — [Final Project](https://aa228.stanford.edu/final-project/) via CR §4.
- **Past projects:** "You are welcome to refer to past project titles." — [Final Project](https://aa228.stanford.edu/final-project/) via CR.
- **The conference-readiness bar is encouraged, not required:** "We encourage that the paper (or video) that is produced should be ready for submission to a peer-reviewed conference but this is not required." — [Final Project, Grading](https://aa228.stanford.edu/final-project/) via CR §3.
- **[OLDER] wording, read live today:**
  - "State what the problem you are trying to solve, introduce your approach, and review the relevant literature."
  - "Please reference any prior work that you plan to build upon."
  - "The paper that is produced should be ready for submission to a peer-reviewed conference." This is mandatory wording; the 2026 page softens it to "encourage".
  - The older rubric listed "Adequacy of references and discussion of prior work" among eight criteria, together with "Significance of contribution". The 2026 rubric drops "Significance of contribution".
  - Source: [older AA228 final-project page, undated](https://web.stanford.edu/class/aa228/projects/final/).
- **Peer reviewers will check related work.** Reviewers must answer the questions in Section 4 of Smith (1989), "The Task of the Referee". One of those questions is "Are distinctions between this and previous work given and are they specific?" — [Final Project, Peer Review](https://aa228.stanford.edu/final-project/) via CR §7 and CFR Q5.
- **What past papers did (practice, not a rule).**
  - The stronger 2018–2020 AA228 papers follow "Abstract, Introduction with motivation statistics, Related Work, Problem Formulation ...".
  - The weak markers seen were "thin or non-scholarly references" and "missing related work".
  - One example: P2 (2019) has "a single reference and no related-work section, despite a sound method". Another: P7 (2020) cites references that "include blogs and StackOverflow".
  - Source: `research_notes/Canary rollout POMDP project plan/past_projects.md` lines 312, 359–367, citing [final151 (2019)](https://web.stanford.edu/class/aa228/reports/2019/final151.pdf) and [final100 (2020)](https://web.stanford.edu/class/aa228/reports/2020/final100.pdf).
- **The sibling courses grade the same criterion.**
  - AA228V and AA229 list "adequacy of references and discussion of prior work" in their rubrics.
  - A search summary says the AA228V row is worth 1 point on its scale. This was not verified, because aa228v.stanford.edu was blocked.
  - Source: [AA228V final project](https://aa228v.stanford.edu/final-project/) and [AA229](https://aa229.stanford.edu/?p=26), search results only.
  - These are different courses and do not bind AA228.

### Inferences
- **A titled section is not mandatory, but it is the safe choice.**
  - "Review the relevant literature" plus a 10-point rubric row means a review must exist somewhere.
  - A dedicated "Related Work" section is the conventional way to satisfy both that row and "Structure of Paper".
  - The student's current draft has one, placed after "Discussion and Limitations" (`/home/user/pomdp-canary-paper/main.tex` line 214). The course does not fix where it goes.
- **"Cited and discussed" means each group of related work should say how this project differs.**
  - Smith's question adds the same test, and peer reviewers must ask it.
  - A bare list of citations probably earns only part of the 10 points. This is an inference; no partial-credit scale is published.
- **The "follow-on" clause probably does not apply.** The project is not part of an ongoing research project. The "new but closely related to existing research" clause applies instead.
- **The "relationship to your other work" clause concerns other classes and graduate research.**
  - It does not obviously cover professional experience.
  - The draft names the student's employer as future work (main.tex line 209). That is disclosure, not a prior-work obligation.

### Gaps
- No published partial-credit scale for the References row: what 5 of 10 versus 10 of 10 looks like.
- No minimum or maximum number of references, and no rule on how recent sources must be.
- Ed clarifications (if any) not checked.

---

## Q2. Which paper template is required, and does the template include a related-work section or example citations (books, websites, software)?

### Takeaway
- **No template is required.** Any of AAAI, AIAA, NeurIPS or IEEE is allowed, or "another conference of your choice".
- **The course provides no final-paper template.** Its only Overleaf template was optional and for the proposal.
- **The course's only citation-tooling advice is a recommendation to use biblatex.**
- **This project chose IEEE two-column** (D59). It is built with `\documentclass[conference]{IEEEtran}` and `\bibliographystyle{IEEEtran}`, which is BibTeX, not biblatex.
- **The IEEEtran conference template has no "Related Work" section.** Its example reference list was not verified this session.

### Cited Findings
- **Templates, verbatim (Autumn 2026):** "You can use the AAAI, AIAA, NeurIPS, or IEEE paper templates (the LaTeX version looks better, but Word will be accepted)—or you can use the template of another conference of your choice." — [Final Project](https://aa228.stanford.edu/final-project/) via CR §2.
- **Template links on the page:**
  - AAAI: http://www.aaai.org/Publications/Author/author.php
  - AIAA: https://www.aiaa.org/techpresenterresources/
  - NeurIPS: https://nips.cc/Conferences/2016/PaperInformation/StyleFiles
  - IEEE: http://www.ieee.org/conferences_events/conferences/publishing/templates.html
  - Source: [Final Project](https://aa228.stanford.edu/final-project/) via CR §2.
- **Citation tooling, verbatim (Autumn 2026):** "If you end up using LaTeX, we recommend using the biblatex package to manage references, pgfplots for plotting data, and tikz for drawing figures—but you are free to use whatever you want." — [Final Project](https://aa228.stanford.edu/final-project/) via CR §2.
  - [OLDER] wording: "I like using the biblatex package to manage references" — [older page](https://web.stanford.edu/class/aa228/projects/final/).
- **The only course template is for the proposal:** "an optional LaTeX template on Overleaf for your proposal write-up". Its contents could not be read (Overleaf login). — CR §2, CFR Q1.
- **Project decision.** D59 (2026-11-24) chose "IEEE two-column", and the proposal's jmlr2e style was dropped — `docs/decisions.md` lines 73 and 487.
- **What the paper uses now:**
  - `\documentclass[conference]{IEEEtran}` (main.tex line 16);
  - `\bibliographystyle{IEEEtran}` and `\bibliography{refs}` (lines 222–223);
  - `refs.bib` holds 55 entries: 16 @article, 12 @inproceedings, 3 @book, 24 @misc.
- **What IEEEtran.bst does (verified from the local file, v1.14):**
  - Header: "BibTeX Bibliography Style file for IEEE Journals and Conferences (unsorted)" and "This is a numerical citation style". References are numbered [1], [2], ... in order of first citation.
  - Entry types it defines: `book`, `manual`, `misc`, `techreport` and `electronic`. The types `online`, `webpage` and `www` are aliases of `electronic`.
  - It has **no `software` or `dataset` type**, so code and data go in `@misc`, `@manual` or `@electronic`.
  - The URL prefix is "[Online]. Available:" (`default.name.url.prefix`).
  - Its field list has `url`, `howpublished`, `note`, `organization` and `edition`, but **no `urldate` field**. An access date must go in `note`, e.g. `note = {Accessed: Nov. 20, 2026}`.
  - Source: `/usr/share/texlive/texmf-dist/bibtex/bst/ieeetran/IEEEtran.bst` header, ENTRY block, lines 140 and 1958–2384.

### Inferences
- **biblatex is a recommendation, not a rule.** "You are free to use whatever you want", so BibTeX with IEEEtran.bst is fine.
- **Neither the course nor IEEEtran's style file asks for a related-work section.** A section titled "Related Work" (or "Background and Related Work") is a convention of the chosen conference style, not a course or template requirement.
- **The IEEE templates link points to the generic IEEE conference template.** From general knowledge (not verified this session), its sample references are generic journal and conference examples. It does not model software or dataset citations.

### Gaps
- The IEEEtran `bare_conf.tex` sample and the IEEE Author Center template could not be fetched, so their exact example references were not quoted.
- The optional Overleaf proposal template's contents are unknown (login wall).

---

## Q3. What kinds of sources may or should be cited (peer-reviewed only, or also textbooks, software, tools, websites, datasets, commercial services)? How does IEEE style cite them?

### Takeaway
- **The course limits source types nowhere.**
- **The rubric requires citing software and algorithms you did not develop.**
  - This covers SARSOP and its build, and named industry tools such as Flagger and Argo Rollouts when their logic is reproduced as baselines.
  - It also covers libraries where they are material to the work.
- **The course says nothing explicit about datasets or websites.**
  - Citing datasets follows from the reproducibility clause and from ordinary practice.
- **The scholarly core should stay peer-reviewed.**
  - Past papers that relied on blogs or StackOverflow were among the weak ones.
  - That is practice, not a rule.

### Cited Findings
- **Software and algorithms, verbatim:** "Finally, citations are provided for any algorithms and software not developed in the scope of the project." — [Final Project, Grading](https://aa228.stanford.edu/final-project/) via CR §3.
- **Libraries are allowed:** "you may use any libraries or software available to you". — CR §4 (Autumn 2026 page).
- **Reproducibility, verbatim:** "The experiments should be described in sufficient detail so that someone with a reasonable background in the area could reproduce your results." — [Final Project](https://aa228.stanford.edu/final-project/) via CR §2.
- **Product or tool projects** should "provide access to the product/tool (e.g., through an online link or a locally hosted HTML page)". — CR §2. This is not this project's framing, but it shows that links are acceptable.
- **The words "dataset", "website", "peer-reviewed source" and "textbook" are not used in any reference rule** in the saved Autumn 2026 page (CR, whole document).
  - "Peer-reviewed" appears only in the conference-readiness sentence quoted in Q1.
- **The project's open staff question on citing the SARSOP binary:** "Cite the algorithm only; or the algorithm + APPL + the build". The default is "Kurniawati et al. 2008 + APPL + SARSOP_jll v0.96.1". It is unanswered — `docs/staff-questions.md` row 8. The draft follows that default with `\cite{kurniawati2008sarsop,sarsopjll}` (main.tex line 111).
- **How IEEE style cites software and data (library guides, which point to the official IEEE Reference Guide):**
  - Penn State's guide says IEEE follows the FORCE11 software citation principles. A software entry lists the author, title, repository date, version or year, publisher, accessed date, medium and a persistent identifier or URL — [PSU IEEE quick guide](https://guides.libraries.psu.edu/ieeequickguide/datasets) (search summary; the page itself was blocked).
  - Murdoch's guide gives two dataset forms: with a DOI, the entry ends with the DOI; without one, it ends "[Online]. Available: URL" — [Murdoch IEEE: datasets](https://libguides.murdoch.edu.au/IEEE/dataset) (search summary).
  - The guides differ on whether an access date is required — [JCU IEEE: software](https://libguides.jcu.edu.au/IEEE/software), [UWA IEEE examples](https://guides.library.uwa.edu.au/IEEE/Examples), [Melbourne Re:cite IEEE](https://library.unimelb.edu.au/recite/referencing-styles/ieee) (search summaries).
- **Past practice:** papers whose "references include blogs and StackOverflow" and papers with "thin or non-scholarly references" are among the weak examples — `past_projects.md` lines 359–364.

### Inferences
- **Who must be cited.**
  - Any baseline described as "corresponding to Flagger's approach" or "Argo Rollouts' approach" reproduces outside tool logic, so the tool should be cited. The draft already does this (main.tex lines 122–123).
  - The same holds for Kayenta, the SLO burn-rate rule (Beyer et al., SRE book), SPRT (Wald), CUSUM (Page) and GLR (Siegmund).
- **Websites and vendor documentation** are legitimate citations for what a tool does. Peer-reviewed sources should carry the scientific claims (novelty, methods, statistics).
- **Commercial services** fall under "software not developed in the scope of the project" once their behaviour is reproduced or their data is used. Examples: IBM Cloud incident data, and cloud tools such as AWS CodeDeploy alarms.
- **Datasets.** Wikimedia, Mozilla Perfherder, Rust perf, IBM, Zenodo and the RCAEval benchmark should each be cited (with DOI where one exists) to meet the reproducibility clause. The rubric does not name datasets explicitly.
- **AI tools.** These are covered by the separate AI-disclosure statement, not the reference list. The course does not ask for AI tools to be cited as references (see Gaps).

### Gaps
- The official IEEE Reference Guide (IEEE Author Center PDF) could not be fetched. The exact templates for software, datasets and websites are known here only from university library summaries, which differ in details.
- Whether course staff expect AI tools (Claude) to appear in the reference list as well as in the disclosure: not stated anywhere.
- Staff question 8 (how to cite the SARSOP binary) is unanswered.

---

## Q4. Does the 4–6 page limit include references?

### Takeaway
- **The Autumn 2026 AA228 page does not say.** It reads "4-6 page paper" and nothing more.
- Sibling Stanford courses differ: AA222 counts references, and an unverified snippet suggests AA228V excludes them.
- The project's working assumption (D59) is the conservative one: **6 pages including references**.

### Cited Findings
- **The Autumn 2026 wording is only "Write a 4-6 page paper describing your research."** Whether references, appendices or the AI disclosure count is "not stated anywhere on the Autumn 2026 site" — CR §2 Gaps, §4 Gaps.
- **[OLDER] wording is the same:** "Write a 4-6 page paper describing your research." — [older page](https://web.stanford.edu/class/aa228/projects/final/).
- **Sibling courses, which do not bind AA228:**
  - AA222 states "4-6 pages including references" — [AA222 final project](https://aa222.stanford.edu/projects/final-project/), via CFR (18 Nov).
  - A search summary today attributed "a 4-6 page (not including references) paper" to an AA228-family page, most likely AA228V — [AA228V final project](https://aa228v.stanford.edu/final-project/) (unverified; the host was blocked).
- **Project status:**
  - Staff question 6 ("Do references and appendices count toward the 4–6 pages?") is still open, default "References excluded; appendix allowed but not graded" — `docs/staff-questions.md` row 6.
  - D59 then chose "no Ed post (6 pages incl. references assumed)" — `docs/decisions.md` line 73.
- **Past practice:** publicly readable 2018–2020 AA228 papers run "5–9 pages including references" — `past_projects.md` Q2, CFR Q1.

### Inferences
- **Treat references as counting.** That is the reading no grader can fault, and it matches D59. With IEEEtran two-column, 55 references take about 0.75 to 1 page (an estimate, not measured). That pressure is real for a 6-page paper.
- **Page budget versus the rubric.** If space is tight, trimming the reference list is safer than trimming the discussion of the most closely related sources. The rubric rewards "cited and discussed", not the count.

### Gaps
- No staff answer. Ed was not checked, and the student chose not to post (D59).

---

## Q5. Is there anything on citing the course textbook *Algorithms for Decision Making* (Kochenderfer, Wheeler, Wray 2022)?

### Takeaway
- **Nothing in the final-project rules mentions citing the textbook,** for or against.
- Citing it is ordinary practice when the paper uses its definitions or algorithms. The draft does so.
- Under the rubric's "algorithms ... not developed in the scope of the project" clause, a citation is expected for the textbook methods the paper uses: QMDP, exact value iteration, Monte Carlo policy evaluation and the POMDP objective.

### Cited Findings
- **No textbook rule appears** in the saved Autumn 2026 Final Project page or syllabus (CR, whole document). The syllabus mentions the book only as course material.
- **The rubric clause that applies:** "citations are provided for any algorithms and software not developed in the scope of the project" — [Final Project, Grading](https://aa228.stanford.edu/final-project/) via CR §3.
- **The project's bib entry:** `@book{kochenderfer2022afdm, author = {Kochenderfer, Mykel J. and Wheeler, Tim A. and Wray, Kyle H.}, title = {Algorithms for Decision Making}, publisher = {MIT Press}, year = {2022}}` — `/home/user/pomdp-canary-paper/refs.bib` lines 104–108.
- **The draft cites it at five places:**
  - the POMDP objective (line 77);
  - exact value iteration and QMDP (line 115);
  - Monte Carlo policy evaluation (line 133);
  - online planners (line 211).
  - Source: main.tex.
- **Project rule.** Every review checks terms against `docs/dm.pdf` (cited `kochenderfer2022afdm`) and `docs/dmu.pdf`. Methods the book does not contain (Tiger, SPRT, CUSUM, GLR) must not be attributed to it — `CLAUDE.md`, "Paper section packs and reviews".

### Inferences
- **Cite the 2022 MIT Press edition.** The free PDF at algorithmsbook.com is the same book; a `url` field is optional.
- **Where a method has an original source, cite that as well.** SARSOP has Kurniawati 2008. POMDPs in general have Kaelbling et al. 1998, already cited. QMDP has Littman, Cassandra and Kaelbling 1995 (general knowledge; check whether it is in refs.bib). Citing only the textbook is acceptable but thinner for the References row.
- **The proposal cited only one source** (Beyer et al. 2016, SRE book; proposal p. 2). It was graded with no recorded comment on references, so it offers no signal about the textbook.
- **The paper might also cite *Decision Making Under Uncertainty*** (Kochenderfer 2015, `docs/dmu.pdf`), if the student draws on it. Nothing requires it.

### Gaps
- No staff statement on whether citing the course's own textbook is expected, sufficient or redundant.
- Whether refs.bib holds an original QMDP citation was not checked here (outside this note's scope).
