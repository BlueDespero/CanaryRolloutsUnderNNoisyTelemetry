# How past AA228/CS238 final project papers present related work and what they cite

Scope and method (read this first):
- Corpus: every public final report I could download. That is all 103 PDFs under `https://web.stanford.edu/class/aa228/reports/<year>/final<N>.pdf` for Fall 2018 (40), Fall 2019 (41) and Fall 2020 (22). I found them by probing the URL pattern, because `aa228.stanford.edu` (the "old projects" index page) was blocked from this session. The counts match the earlier notes (about 42, 40 and 22 links on that page), so the set is nearly complete. I also read 3 Fall 2021 public reports from Google Drive whose links were in the earlier notes.
- Every PDF was converted with `pdftotext -layout`. I then read the related-work section and the full reference list by hand for the 22 papers in the evidence table. Corpus-wide counts (textbook, software, URLs) come from regular-expression scripts over all 103 texts. Treat them as lower bounds: two-column layouts and unusual headings defeat the scripts in about a quarter of papers.
- Provenance: every paper below is an AA228/CS238 final report, because it is hosted under the course's own `/class/aa228/reports/` path or linked from the course page. Fall 2021–2025 reports sit behind a Stanford login (earlier notes), so the evidence covers 2018–2021 only. I found **no** arXiv paper that states it came from an AA228/CS238 project (see Gaps).
- "Showcased" means only that a paper is in the public subset. The course page marks no best or award-winning projects (earlier notes: `research_notes/Canary rollout POMDP project plan/past_projects.md`, Q1).
- Earlier quality judgements come from the same notes. They rated the go-around paper (2020 #49) the best solo exemplar, and the GPS-spoofing paper (2019 #140) and the testing-resources paper (2018 #39) the closest analogues to this project.

## Evidence table: related work and reference mix in past AA228/CS238 papers

### Takeaway
Most public papers have a short, separate "Related Work" or "Literature Review" section of about 150–500 words, placed right after the introduction, with 4–15 references. Applied papers routinely mix peer-reviewed papers with government data, industry reports, news, websites and software. The course textbook usually appears in the methods section, not in related work.

### Cited Findings

Column key:
- RW = related-work section. "Separate" means it has its own heading. "In intro" means a subsection of the introduction, or no heading at all.
- Words are approximate counts from the extracted text. Two-column papers are rougher estimates.
- Reference types:
  - PR = peer-reviewed paper or conference paper (including arXiv preprints of research papers)
  - TB = course textbook
  - oTB = other textbook or book
  - SW = software, library or simulator
  - DS = dataset or data source
  - Web = websites, industry or commercial sources, news, blogs

| # | Paper (year) | Link | RW placement and heading | RW length | Refs | Breakdown | Where TB / SW are cited |
|---|---|---|---|---|---|---|---|
| 1 | Automating the Go-Around Decision with MDPs and Dynamic Policy Switching (2020, solo) | [final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf) | Separate: "II. Related Work and Preliminaries" | ~430 words of related work (2 paragraphs), then an MDP primer | 15 | 14 PR or symposium papers; 1 industry report (Flight Safety Foundation, used for motivation in the intro); 0 TB | No TB. The `mdptoolbox` package is a URL footnote in the methods section ("I modeled ... in Python using numpy and the mdptoolbox package"), not in the reference list |
| 2 | Applications of RL Methods to Efficient Allocation of Testing Resources (2018, 2 authors) | [final39](https://web.stanford.edu/class/aa228/reports/2018/final39.pdf) | In intro: subsection "1.2 Related Work" | ~280 words | 4 | 3 PR (software-testing stopping rules, Morton/Wheeler/Kochenderfer); 1 TB (DMU 2015) | TB in the methods subsection "3.3 FIB Solver": "we use a particle filter belief updater per [4]" |
| 3 | Optimization of Insulin Dosing in Diabetic Patients with POMDPs (2019) | [final133](https://web.stanford.edu/class/aa228/reports/2019/final133.pdf) | Separate: "2 Related Work", including a table of 450 PubMed articles by category | ~390 words | 7 | 3 PR (POMCP, DESPOT, CGM statistics); 1 arXiv (POMCPOW); 1 web-hosted review article; 1 web-hosted chapter PDF; 1 SW (simglucose GitHub) | No TB. The simulator is cited as a GitHub URL with an access date |
| 4 | Optimal Predictive Maintenance Scheduling of Aircraft (2019) | [final178](https://web.stanford.edu/class/aa228/reports/2019/final178.pdf) | Separate: "2. Literature Review" | ~3 paragraphs (two-column, roughly 350 words) | 9 | 3 PR (OR scheduling papers); 1 TB ("Decision Making Under Uncertainity [sic], Mykel Kochenderfer, Page 81,99"); 2 YouTube videos (Wendover Productions); 2 government data sources (BTS, EIA); 1 report on aircraft ageing costs | TB is cited only in methods figure captions: "The Forward Search Algorithm [6]", "Policy Iteration Algorithm [6]". The data sources are cited in the model section |
| 5 | GPS Spoofing Detection (2019) | [final140](https://web.stanford.edu/class/aa228/reports/2019/final140.pdf) | No related-work heading found; prior work [1]–[5] is cited before "III. Methodology" | — | 9 | 7 PR; 1 TB (DMU 2015); 1 SW (PythonRobotics, cited through its arXiv paper) | Both in "III. Methodology": "can be represented as a POMDP, as defined in Kochenderfer [6]"; "Parts of Atsushi Sakai's Python Robotics[7] toolkit was used" |
| 6 | Safe Autonomous Driving Through a Crosswalk (2020) | [final20](https://web.stanford.edu/class/aa228/reports/2020/final20.pdf) | Separate: "2 Related Work" | ~160 words | 6 | 6 PR or arXiv; 0 TB, SW or Web | — |
| 7 | Census Worker Allocation under Uncertainty (2020) | [final89](https://web.stanford.edu/class/aa228/reports/2020/final89.pdf) | Separate, but titled "2 Background"; it mixes domain context with one paper (Cai et al.) | ~200 words | 8 | 1 arXiv; 7 Web or government (2 U.S. Census Bureau pages, GAO, Census 2000 report, news and think-tank pieces) | No TB or SW in the reference list. Real census response data is used for fitting but not formally cited (only described) |
| 8 | Optimizing Online Advertising Strategies (2019) | [final76](https://web.stanford.edu/class/aa228/reports/2019/final76.pdf) | Separate: "2 Background and Related Work" | ~340 words | 11 | ~7 PR; ~4 Web or industry (eMarketer ad-spend figures, a CXL blog post "12 A/B Testing Mistakes", an article on real-time-bidding technology) | No TB. The related work explains industry mechanics (DSP, Ad Exchange, millisecond bids) and cites a web source [4] for them |
| 9 | Identifying Fraudulent Transactions in Mobile Payments (2018) | [final88](https://web.stanford.edu/class/aa228/reports/2018/final88.pdf) | Separate: "II. Literature Review" | several paragraphs (two-column; the script counted ~1,000 words but includes interleaved text) | 4 | 3 PR; 1 industry report (GSMA "State of the Industry Report on Mobile Money", used for market size) | — |
| 10 | Decision-Making in Unconventional Oil Well Drilling Operations (2019) | [final163](https://web.stanford.edu/class/aa228/reports/2019/final163.pdf) | Separate: "II. Literature Review" | ~460 words | 11 | 3 PR; 3 Stanford PhD theses; 2 industry-conference papers (SPE, OTC); 3 Web, industry or government (Wall Street Journal, an ENERCOM industry data deck, EIA cost report) | No TB. The related work discusses **industry practice** ("unconventional ... reservoirs are usually developed without the use of a reservoir model ... wells are placed in a equally spaced fashion") and industry failures (bankruptcies, citing WSJ) |
| 11 | Using POMDPs to Learn Language in a Spatial Reference Game (2018) | [final52](https://web.stanford.edu/class/aa228/reports/2018/final52.pdf) | Separate: "B. Related Work" inside the intro block | several paragraphs (two-column) | 11 | 9 PR or arXiv; 1 SW paper (POMDPs.jl, JMLR); 1 arXiv algorithm (POMCPOW) | SW in "B. Methods": "We use the POMDP implementations in POMDPs.jl [8]" |
| 12 | Winning Uno With Reinforcement Learning (2020) | [final79](https://web.stanford.edu/class/aa228/reports/2020/final79.pdf) | Separate: "4 Related Work", placed after the problem description | ~265 words | 15 | ~11 PR or arXiv; 1 thesis; 1 TB (*Algorithms for Decision Making*, cited as "GitHub" draft); 1 SW (TensorFlow); 1 commercial source (Mattel Uno instruction sheet) | TB in "5 Approach" (ε-greedy, SARSA updates). TensorFlow in Approach ("We used NumPy ... and TensorFlow"). Mattel in the game-rules section |
| 13 | Making Business Decisions with AI (2019) | [final59](https://web.stanford.edu/class/aa228/reports/2019/final59.pdf) | Separate: "II. Related Work" | ~170 words | 4 | 1 review paper; 1 oTB (*Quantitative Methods for Business Decisions*); 2 Web (Boundless Economics, Investopedia) | The **other textbook is cited inside related work**. The websites are cited in the model section |
| 14 | Learning Reward Functions for Optimal Highway Merging (2018) | [final101](https://web.stanford.edu/class/aa228/reports/2018/final101.pdf) | Separate: "2 Related Work" | ~170 words | 8 | 8 PR (several from Kochenderfer's group); 0 TB, SW or Web | — |
| 15 | UAV Autonomous Landing on a Moving Platform (2018) | [final24](https://web.stanford.edu/class/aa228/reports/2018/final24.pdf) | Separate: "2 Related Work" | ~290 words | 12 | 10 PR or arXiv (including the SARSOP and POMCPOW papers); 1 PhD thesis; 1 TB (DMU) | **TB cited in Intro and Related Work**: "we utilize MCTS[6] to be the solver". SARSOP is cited in related work as the offline alternative: "many offline methods have been developed to solve small and moderately sized POMDPs[7]" |
| 16 | Reinforcement Learning Based Quadcopter Controller (2019) | [final62](https://web.stanford.edu/class/aa228/reports/2019/final62.pdf) | Separate: "2 Related Work" | ~140 words | 14 | ~11 PR or arXiv; 1 SW (OpenAI Gym); 2 GitHub repos | The related work discusses **standard industry practice** ("Quadcopter controllers are usually implemented using ... PID controllers [10]"). Gym is cited in "3 Environment"; the GitHub repos in the Acknowledgement |
| 17 | Online Planning Methodologies in Settlers of Catan (2020) | [final31](https://web.stanford.edu/class/aa228/reports/2020/final31.pdf) | Separate: "2 Related Works" | ~6 paragraphs (roughly 400–500 words, my estimate) | 5 | 2 papers or reports; 3 SW (jSettlers simulator, PyCatan, own repo) | **Software discussed as prior work in related work**: "jSettlers agents are a bot implementation included with a Java Settlers of Catan simulator [3]. While there is no formal paper written about their exact implementation, via the code we may see that they make decisions using heuristics ...". PyCatan is in Approach; the repo in Conclusion |
| 18 | Online Planning Strategies in Battleship (Fall 2021) | [Drive](https://drive.google.com/file/d/1NpVNd6AbWBagX9Hu2ZGfb-E8TuUZFf3K/view) | Separate: "III. Related Work" | ~230 words | 7 | 6 PR or arXiv; 1 Web (a Codecademy forum post with game code) | No TB |
| 19 | Modeling Mafia as a POMDP (Fall 2021) | [Drive](https://drive.google.com/file/d/174bq_k7ELesqEkVLfs5EVEycaGgFD0PB/view) | In intro: "1.1 Prior Work" | ~70 words (1 paragraph) | 3 | 1 PR (AIIDE); 2 SW (BasicPOMCP.jl and QuickPOMDPs.jl, GitHub or doc URLs) | SW in intro/method: "using an existing Monte Carlo tree search algorithm (BasicPOMCP, Bas)" |
| 20 | Q-Learning and POMDP in the Presidents Card Game (Fall 2021) | [Drive](https://drive.google.com/file/d/1UoDQaBjlgdurQUpASIA95OicQFZd49Yx/view) | Separate: "Discussion of Prior Work" (named in its own roadmap) | not measured (two-column extraction garbled) | ~11 (highest in-text number is [11]) | Mix: classic papers (blackjack strategy 1956/1974, ICML 2014); several game-rule websites (Britannica, cardzmania, boardgamearena); GitHub repos | — |
| 21 | Dynamic Glucose Monitoring with POMDPs (2019) | [final151](https://web.stanford.edu/class/aa228/reports/2019/final151.pdf) | **None** | 0 | 1 | 1 conference abstract (Diabetes supplement) | — (earlier notes flag this as a weak point of an otherwise sound paper) |
| 22 | Enterprise Server Anomaly Detection System (2020, solo) | [final100](https://web.stanford.edu/class/aa228/reports/2020/final100.pdf) | **None** | 0 | ~5 | 1–2 papers; an Oracle blog, Data Science StackExchange and StackOverflow posts | — (earlier notes rate this the weakest paper and the nearest SRE domain) |

Corpus-wide counts (scripts over all 103 public 2018–2020 reports; lower bounds):
- About 75 of 103 papers have a references heading the script could find. Several of the other 28 do have references (for example #22) under headings the script missed.
- **At least 38 of 103 (≈37%) list the course textbook** in their references: DMU 2015 in 2018–2019, and the draft *Algorithms for Decision Making* from 2020 on. This undercounts; for example #4's misspelt "Uncertainity" entry is missed.
- At least 38 of 103 have a URL in the reference list. At least 27 have a reference to software or a library.
- POMDPs.jl is mentioned in 10 papers. Sutton & Barto appears in only 5.
- Where the textbook is cited in the text (from mapping each textbook reference number to the section heading above it):
  - **Methods, approach, model or solver sections (the large majority):** for example 2018 #7 "QMDP Bumper Method"; 2018 #28 "Solver"; 2018 #39 "FIB Solver"; 2018 #60 "Online Methods"; 2019 #111 "Learning Algorithm"; 2019 #114 "Solution Methods"; 2019 #116 "Policy Search Methods"; 2019 #140 "Methodology"; 2019 #41 "Q-Learning"; 2019 #69 "Approach"; 2019 #73 "Baseline Approach"; 2020 #117 "Theory"; 2020 #79 "Approach"; 2020 #98 "Approach".
  - **Introduction or background only:** 2018 #112, 2018 #113, 2018 #59, 2020 #87.
  - **Related work:** only 3 papers: 2018 #24, 2019 #60 (also Intro and Methods) and 2019 #9 (also an evaluation-metric section).
  - **In the reference list but never cited in the text:** 4 papers (2018 #135, #38, #84, #96).
  - Sources: [2018/final24](https://web.stanford.edu/class/aa228/reports/2018/final24.pdf), [2019/final60](https://web.stanford.edu/class/aa228/reports/2019/final60.pdf), [2019/final9](https://web.stanford.edu/class/aa228/reports/2019/final9.pdf), [2018/final7](https://web.stanford.edu/class/aa228/reports/2018/final7.pdf), [2018/final28](https://web.stanford.edu/class/aa228/reports/2018/final28.pdf), [2019/final114](https://web.stanford.edu/class/aa228/reports/2019/final114.pdf), [2020/final98](https://web.stanford.edu/class/aa228/reports/2020/final98.pdf), [2018/final96](https://web.stanford.edu/class/aa228/reports/2018/final96.pdf)
- Where software references are cited:
  - **Mostly methods, environment or implementation sections:**
    - POMDPs.jl in "Methods" or "Solution Methods" or "Problem Definition" ([2018/final149](https://web.stanford.edu/class/aa228/reports/2018/final149.pdf), [2018/final52](https://web.stanford.edu/class/aa228/reports/2018/final52.pdf), [2018/final59](https://web.stanford.edu/class/aa228/reports/2018/final59.pdf), [2019/final114](https://web.stanford.edu/class/aa228/reports/2019/final114.pdf)).
    - OpenAI Gym in "Environment" ([2019/final62](https://web.stanford.edu/class/aa228/reports/2019/final62.pdf)).
    - Keras in "Approach" ([2018/final169](https://web.stanford.edu/class/aa228/reports/2018/final169.pdf)).
    - scikit-learn in "Implementation" ([2019/final130](https://web.stanford.edu/class/aa228/reports/2019/final130.pdf)).
    - MDPtoolbox in "MDP Algorithm" ([2019/final2](https://web.stanford.edu/class/aa228/reports/2019/final2.pdf)).
  - **Related work, in 3 papers:**
    - jSettlers as a prior heuristic agent ([2020/final31](https://web.stanford.edu/class/aa228/reports/2020/final31.pdf)).
    - SARSOP as the offline-solver alternative ([2018/final24](https://web.stanford.edu/class/aa228/reports/2018/final24.pdf)).
    - An OpenAI Gym tutorial ([2019/final9](https://web.stanford.edu/class/aa228/reports/2019/final9.pdf)).
- Rubric context: the official rubric gives 10 of 120 points to "adequacy of references and prior work". It does not say how prior work should be presented. Source: [AA228 final project page](https://aa228.stanford.edu/final-project/), as recorded in the earlier notes (`research_notes/Canary rollout POMDP project plan/past_projects.md`, Q4). I could not re-fetch it, because aa228.stanford.edu is blocked in this session.

### Inferences
- The typical public AA228/CS238 paper:
  - has a short, separate related-work section (one to three paragraphs, ~150–450 words) right after the introduction;
  - groups prior work by approach and ends with one "unlike [x], we ..." sentence (for example #6, #14, #13);
  - has 4–15 references; around 6–12 is the norm.
- Strong applied papers (#1, #10, #4, #8) draw their motivation numbers from industry or government sources: Flight Safety Foundation, WSJ, EIA, BTS, eMarketer, GSMA. So non-academic sources are normal in these papers, mainly in the introduction or background, and sometimes in related work when the paper contrasts itself with current practice (#10, #8, #16).
- None of the papers reviewed uses SARSOP as its own solver. SARSOP appears only as a cited alternative (#15).
- The textbook appears in at least ~37% of papers. It is used as the reference for an algorithm at the point where that algorithm is introduced (methods), not as "prior work". Citing it in related work is unusual (3 of ~38) but it does happen.
- For the canary paper, this suggests:
  - the textbook is cited in the model or solver section;
  - SARSOP and progressive-delivery tools are cited where they are used or described;
  - industry tools (Flagger, Argo, Kayenta) can legitimately be discussed in related work as "current practice", the way #10 treats well-spacing practice, #16 treats PID controllers and #17 treats the jSettlers heuristic bot.

### Gaps
- Fall 2022–2025 reports are behind a Stanford login, and the aa228.stanford.edu index page was blocked from this session. So the sample stops at Fall 2021 (3 papers), and current-year norms are unverified.
- No graded scores or "best project" labels exist publicly. I cannot tell whether the textbook-citing papers scored higher.
- Word counts for two-column papers (#4, #9, #11, #20) are rough, because `pdftotext -layout` interleaves the columns.
- Reference counts for #20 and #22 come from in-text numbering and partly garbled extraction.

## Do highly rated or showcased past projects cite the course textbook, and where?

### Takeaway
About 37% of the public papers list the textbook. Of the papers the earlier notes rated strongest, the GPS-spoofing and testing-resources papers cite it; the go-around paper does not. When cited, it supports the formal definition or a specific algorithm (FIB, forward search, QMDP, MCTS, Q-learning) in the methods section, not related work.

### Cited Findings
- "GPS spoofing detection and mitigation can be represented as a POMDP, as defined in Kochenderfer [6]" (in III. Methodology) — [2019/final140](https://web.stanford.edu/class/aa228/reports/2019/final140.pdf)
- "To maintain our belief states we use a particle filter belief updater per [4]" ([4] = DMU 2015), in the FIB-solver subsection — [2018/final39](https://web.stanford.edu/class/aa228/reports/2018/final39.pdf)
- The best solo exemplar (go-around MDP) has 15 references and no textbook; its related work cites only papers — [2020/final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf)
- The textbook is cited with page numbers in algorithm figure captions ("Fig. 4: The Forward Search Algorithm [6]") — [2019/final178](https://web.stanford.edu/class/aa228/reports/2019/final178.pdf)
- The 2020-era papers cite the *Algorithms for Decision Making* draft. For example: "Mykel Kochenderfer, Tim Wheeler, and Kyle Wray. Algorithms for Decision Making. GitHub", cited in Approach — [2020/final79](https://web.stanford.edu/class/aa228/reports/2020/final79.pdf); also cited in [2020/final87](https://web.stanford.edu/class/aa228/reports/2020/final87.pdf) and [2020/final98](https://web.stanford.edu/class/aa228/reports/2020/final98.pdf)
- The textbook is cited in related work: "To alleviate the computational cost, we utilize MCTS[6] to be the solver" — [2018/final24](https://web.stanford.edu/class/aa228/reports/2018/final24.pdf)
- Corpus count: ≥38 of 103 public 2018–2020 papers list the textbook. Most in-text citations fall in methods, approach or solver sections; 3 in related work; 4 listed but never cited — script over all PDFs at `https://web.stanford.edu/class/aa228/reports/{2018,2019,2020}/` (see the table section for per-paper links)

### Inferences
- Citing the course textbook is normal and not penalised by example. The conventional place is where the model or solver is defined.
- A strong paper can also omit it (#1) if it cites the primary algorithm papers instead.

### Gaps
- No public scores exist, so "highly rated" rests on the earlier notes' qualitative judgement, not on staff grades.

## Do they cite software, tools or industry services, and in which section?

### Takeaway
Yes. About a quarter of papers cite software (POMDPs.jl, OpenAI Gym, TensorFlow, Keras, scikit-learn, simulators, GitHub repos), almost always in methods, environment or implementation sections, often as bare URLs or footnotes. Industry or commercial sources appear mainly in the introduction or background for motivation and data, and in related work only when the paper contrasts itself with current practice.

### Cited Findings
- Software cited in methods:
  - "We use the POMDP implementations in POMDPs.jl [8]" (B. Methods) — [2018/final52](https://web.stanford.edu/class/aa228/reports/2018/final52.pdf)
  - "We build our environment to be compatible with OpenAI gym API [1]" (3 Environment) — [2019/final62](https://web.stanford.edu/class/aa228/reports/2019/final62.pdf)
  - "We used NumPy for matrix representations and TensorFlow to train our neural network [1]" (Approach) — [2020/final79](https://web.stanford.edu/class/aa228/reports/2020/final79.pdf)
- Software as a footnote URL, not a reference: "I modeled the ... MDP formulations in Python using numpy and the mdptoolbox∗ package", with the footnote "https://pymdptoolbox.readthedocs.io/..." — [2020/final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf)
- A simulator cited by GitHub URL with an access date: "[Xie] Jinyu Xie. Simglucose v0.2.1 (2018) [Online]. URL: https://github.com/jxx123/simglucose. (accessed: 14.11.2019)" — [2019/final133](https://web.stanford.edu/class/aa228/reports/2019/final133.pdf)
- Julia packages cited as reference entries (BasicPOMCP.jl, QuickPOMDPs.jl) — [Fall 2021 Mafia](https://drive.google.com/file/d/174bq_k7ELesqEkVLfs5EVEycaGgFD0PB/view)
- Industry, commercial and government sources:
  - Flight Safety Foundation report for the go-around non-compliance figures (intro) — [2020/final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf)
  - YouTube (Wendover Productions), Bureau of Transportation Statistics and EIA data for model parameters — [2019/final178](https://web.stanford.edu/class/aa228/reports/2019/final178.pdf)
  - U.S. Census Bureau, GAO and news articles in "Background" — [2020/final89](https://web.stanford.edu/class/aa228/reports/2020/final89.pdf)
  - Mattel's Uno instruction sheet for the game rules — [2020/final79](https://web.stanford.edu/class/aa228/reports/2020/final79.pdf)
  - Investopedia and Boundless Economics for model concepts — [2019/final59](https://web.stanford.edu/class/aa228/reports/2019/final59.pdf)
  - eMarketer, a CXL A/B-testing blog post and a real-time-bidding technology article — [2019/final76](https://web.stanford.edu/class/aa228/reports/2019/final76.pdf)
- Weak sourcing in the weakest paper: blog, StackExchange and StackOverflow links as references — [2020/final100](https://web.stanford.edu/class/aa228/reports/2020/final100.pdf)

### Inferences
- In these papers, software is cited where it is used: model, solver and simulator sections.
- Commercial and industry sources are accepted when they supply facts: market size, incident rates, parameters, rules.
- Blog or Q&A sites used in place of method references go with the weakest work.

### Gaps
- I found no explicit course guidance on citation style for software. Practice varies: a formal entry, a GitHub URL or a footnote.

## Do any have a related-work section that discusses industry practice rather than only academic papers?

### Takeaway
Yes, a minority of the applied ones. The oil-drilling, ad-bidding, quadcopter and Catan papers each use related work partly to describe how practitioners or existing tools currently do the task, citing industry reports, news, web sources or a tool's code. The best solo exemplar (go-around) keeps related work purely academic and puts industry data in the introduction.

### Cited Findings
- **Oil drilling:**
  - Industry practice: "Unconventional or 'tight' reservoirs are usually developed without the use of a reservoir model. On the contrary, the wells are placed in a equally spaced fashion".
  - Industry failures: "several companies filed for bankruptcy as fields were developed using flawed EUR estimates [9]" ([9] = Wall Street Journal).
  - The references also include an ENERCOM industry data deck and an EIA report.
  - Source: [2019/final163](https://web.stanford.edu/class/aa228/reports/2019/final163.pdf)
- **Ad bidding:** the related work explains how real-time bidding works in industry ("a Demand-Side Platform (DSP) moderates the process of competing bids ... the Ad Exchange ... millisecond latency [4]"), citing a web article, before the academic bidding papers — [2019/final76](https://web.stanford.edu/class/aa228/reports/2019/final76.pdf)
- **Quadcopter:** the related work opens with standard engineering practice, "Quadcopter controllers are usually implemented using proportional–integral–derivative (PID) controllers [10]", and gives its strengths and limits before the RL papers — [2019/final62](https://web.stanford.edu/class/aa228/reports/2019/final62.pdf)
- **Catan:** the related work treats an existing open-source bot as prior art and reads its code because no paper exists: "jSettlers agents are a bot implementation included with a Java Settlers of Catan simulator [3]. While there is no formal paper written about their exact implementation, via the code we may see that they make decisions using heuristics manually-tuned ..." — [2020/final31](https://web.stanford.edu/class/aa228/reports/2020/final31.pdf)
- **Census:** the "Background" section describes Census Bureau operations (self-response, in-person follow-up) from government sources, then names one academic paper — [2020/final89](https://web.stanford.edu/class/aa228/reports/2020/final89.pdf)
- **Counter-example:**
  - The go-around paper's related work is entirely academic (neural nets, UAV control, time-varying MDPs, MDP-IPs).
  - Its industry source (Flight Safety Foundation) is used only in the introduction.
  - Source: [2020/final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf)
- **Counter-example:**
  - The testing-resources paper (closest software-engineering analogue) cites only academic stopping-rule papers in related work and names no CI or testing tools.
  - Source: [2018/final39](https://web.stanford.edu/class/aa228/reports/2018/final39.pdf)

### Inferences
- A related-work paragraph on industry practice has precedent in AA228 papers. The pattern that works:
  - describe what practitioners or tools do now, citing the tool, its documentation or an industry report;
  - say what that practice cannot do;
  - then turn to the academic literature.
- For the canary paper, a paragraph on Flagger, Argo Rollouts, Kayenta and SLO burn-rate alerting, with citations to their documentation, fits this precedent. The course textbook and SARSOP are better cited in the model and solver sections, where the course papers usually cite them.

### Gaps
- None of the public papers is in DevOps or release engineering. So there is no direct precedent for citing vendor documentation, such as Flagger or Argo docs, in an AA228 related-work section. The closest analogues are #10 (industry reports), #8 (web articles on ad-tech) and #17 (an open-source tool's code).
- No arXiv paper was found that states it was derived from an AA228/CS238 project. The arXiv API (export.arxiv.org) was unreachable from this session, and two web searches found only the course-hosted reports and some student GitHub repositories, which could not be opened (GitHub access was not enabled for them).
- The repositories found include "nicolewongbiz/cs238" (Mars-rover POMDP compared against SARSOP) and "aaravarora01/insider-trading-agent" (a Fall 2026 POMCPOW agent), both per search snippets. They may hold newer papers but could not be opened, so their provenance and content are unverified.
