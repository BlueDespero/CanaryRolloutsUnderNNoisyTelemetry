# Rubric and paper audit, 26 Nov 2026 (AA228 final paper, canary POMDP)

## Q1. Which rubric criteria are at risk, and what is missing, redundant or too much for 6 pages?

### Takeaway
The science is far ahead of the paper: the only large rubric risk is that the paper (about 4,000-4,500 words of the student's own prose) does not exist yet, so all ten 10-point criteria depend on writing, not on more experiments. Within that, the substantive risks are (a) too many post hoc real-data rows for 6 pages, (b) the skeleton lacks the per-1,000 table, a reproducibility note and a limitations scaffold, and (c) references are partly unverified (12 of 36 bib entries marked UNVERIFIED or "from memory").

### Cited Findings
(All repo-internal; paths relative to /home/user/CanaryRolloutsUnderNNoisyTelemetry.)
- The rubric as saved on 11 Nov: 20 points for submitting plus ten 10-point criteria; "limitations, assumptions, and future work" is explicitly inside Discussion and Conclusion; references must include "algorithms and software not developed in the scope of the project" — reports/Canary POMDP paper template.md (lines 3-26).
- paper/main.tex is structure only: 9 sections plus AI disclosure, with `\note{}` placeholders and a `\finaltrue` guard that fails the build on any leftover note. Figures wired in: model_diagram (wide), scorecard (wide), pareto_simple, margins_forest. Tables wired in: model, ladder, realdata. Optional, commented out: policy_map_row, k8s_regression — paper/main.tex.
- Generated but NOT in main.tex: per1000.tex, compute.tex, value_ceiling.pdf, belief_traces_vs_sprt.pdf — `ls paper/tables paper/figures`.
- No reproducibility statement and no appendix environment in main.tex (the template plans about 0.1 page for the former) — paper/main.tex; reports/Canary POMDP paper template.md line 497.
- paper/tables/realdata.tex has 17 rows (T1 x2, T2 x4, T6, T6 corrected, T6b, T7, T8, T3, T4, T5, Rust triage, .NET) — far too dense for one IEEE column at 6 pages.
- Page budget in the template: body 6.0 pages, with figures and tables about 1.6 pages, references about 0.5, disclosure 0.15 — template lines 84-99. It is unknown whether references and the disclosure count toward 6 pages (staff question, never answered in the repo).
- Bib: 36 entries, 12 lines flagged UNVERIFIED or "from memory" — paper/refs.bib. The 18 Nov report lists numbers read only from secondary copies (Google SRE "70% of outages are due to changes", DORA 5%, Li-Mao-Bojinov and Meta SHC details, POMCPOW) that must be checked before citing — reports/Improving the canary POMDP paper.md, "Numbers to verify before citing".
- Analysis labelling is in place: docs/analysis-registry.md marks every result pre-registered, planned or post hoc, with commit ids.
- T9 (Chromium) was not completed: 8 of 150 alerts passed (under 30 per class), reported descriptively, no paper row — docs/decisions.md line 598.

### Inferences
Risk by criterion (my judgement; points at stake out of 10):
- Writing Quality, Structure, Abstract, Problem, Approach (50 points): zero evidence exists until the draft exists. Biggest risk is jargon (B7, SPRT, CUSUM, "iter5r", D-numbers, "tuned alphabet") leaking into the prose; CLAUDE.md already requires each term be explained at first use.
- Clarity of Drawings (10): moderate. Figures print at 6.0-7.4 pt (figure_audit) but need greyscale and final-size check; two wide figures (model diagram, scorecard) consume about 0.8 page.
- Analysis and Results (10): strong content, risk is overload. The reader has 72 margins, 18 prices, 28 worlds and about 10 real-data tests. The paper needs one headline, one ladder, one real-data table.
- Quality of Discussion (10): well supported (many honest negatives) but depends on the student's framing; see Q2.
- References (10): at risk until the 12 flagged bib entries and the secondary-source numbers are verified, and until SARSOP (Kurniawati et al. 2008), the SARSOP_jll v0.96.1 build, Wikimedia/IBM/Mozilla/Rust/MongoDB data sources and Kayenta/Flagger/Argo docs are all cited (rubric wants software and data).
Too many / redundant for 6 pages:
- Real-data table: keep 5-6 rows in the main text (T1 Wikimedia calibration; T2 IBM headline plus one post hoc onset row; one pooled Mozilla/Rust perf row from D74 if it finishes; T4/T5 collapsed into one "alert noise share" row). Move the rest to an appendix or the repository.
- Figures: pareto_simple, margins_forest, scorecard overlap (all are "SARSOP vs rules"). Suggest keep scorecard + ladder table + forest; put Pareto in one sentence or cut. Drop value_ceiling as a figure and give the "95% vs 82% of attainable gain" as one sentence with the per-1,000 row.
- Add per1000.tex (it is the only place a practitioner sees "mild bugs shipped 0.5 vs 1.3 per 1,000, 26 vs 33 minutes to ship"), and it can replace the scorecard figure if space is tight.
- Compute table: one line in the reproducibility statement, not a table (solve 4-6 s for headline, 308 s for the IBM calibration; decision 20 microseconds).

### Gaps
- Could not verify whether references/disclosure count toward the 6 pages (course page unreachable, see Q3).

## Q2. Is the story coherent: simulation wins vs real data "no clear difference"? What framing do strong papers use?

### Takeaway
The story is coherent if framed as "a pre-registered, assumption-checked simulation study of a decision rule, with real data used to test the model's assumptions rather than to prove superiority". The repo already contains the honest ingredients; the framing must be consistent across abstract, results, discussion and conclusion.

### Cited Findings
- Headline: SARSOP beats the best tuned rule in both mains by +1.42 and +1.71 outage-min/100 releases; 67 of 72 margins survive Holm — results/iter5r_findings.md section 1-2; reports/peer-review-preemption.md item 14.
- Practical size: about 60% fewer mild bugs shipped, 7 minutes sooner, 95% of attainable gain vs 82% for tuned SPRT — peer-review-preemption.md "five that matter most" item 2.
- Real data: T1 error channel calibrated, latency channel not (flag-rate ratio 2.95 and 4.76); T2 IBM, no variant makes SARSOP better than most tuned rules (V1-V3 and operating curves); at equal false alarms the best SPRT catches more incidents; T6/T6b/T7/T8 all "no clear difference" with SARSOP flagging later — results/iter5r_findings.md sections 3, 6, 8.
- Only onset-aware SARSOP beat most rules on IBM (4/1/5 at fitted drift; Argo still better) — section 7. D74 runs onset-aware SARSOP on T6-T8 and a pooled analysis (scripts committed 42ab5b9, results pending/unverified by me).
- A lesson the data gave for free: the first registered Mozilla result (3.9%) was an artefact of feeding the model evidence it misreads; corrected 41.6% vs SPRT 39.0% — section 8. "A POMDP is only as good as its observation model."
- Smith's referee questions (quoted in the template) include "adequate discussion of why" and confidence intervals on stochastic simulation results — template line 26.

### Inferences
Framing suggestions (my synthesis; no web source verified, see Gaps):
1. Make the claim scoped and ranked: Claim A (in-model optimality, checked by bounds, value ceiling 95%) is strong; Claim B (robust to 28 wrong worlds, 24+ of 26 pre-registered wins/ties) is moderate; Claim C (works on real incidents) is NOT claimed. State in the abstract that real data is "consistent with ties, with no clear loss".
2. Lead real-data section with what it did establish: the model's error channel matches real data, the latency channel needs an offset (a measured model defect, with a fix that cuts Wikimedia false rollbacks 74% to 20%), and the real triage shares show automated alerts are often noise (27-67% GitLab, 55% MongoDB, 33% Rust). This motivates the method even where the method does not win.
3. Explain "why a tie": SARSOP's edge comes from belief tracking over a static-health model; real changes start mid-stream (onset), real regressions are often below noise (Rust about +1% vs 0.4-2.8% noise), and calibrated rules lose their false-alarm problem (V2). The paper should name the 2-3 tested causes and the one untested one.
4. Use "no clear difference" with the interval rule, not "tie", and report detection and false alarms together (units: % real regressions flagged, % noise alerts flagged).
5. State post hoc status once, via a single table or a footnote pointing at the registry; do not repeat in every row.
6. Conclude with a deployable takeaway: a 28-state policy distilled to a points table costs 0.6 vs 0.5 mild bugs shipped (per1000.tex), so the value is the model-based way to set thresholds, not the solver itself.

### Gaps
- No web-verified examples of how strong RL/decision-making papers frame sim-wins/real-ties results (web tools blocked, Q3). The framing above is my own judgement from the repo's results.

## Q3. What does the AA228 final project page currently say?

### Takeaway
Could not verify: aa228.stanford.edu and web.stanford.edu/class/aa228/reports/ are unreachable from this session (WebFetch: host not in allowed domains; curl: proxy CONNECT 403). Everything below is from the repo's 11 Nov verbatim copy.

### Cited Findings
- 4-6 page paper "in typical conference style with an abstract, introduction, etc."; AAAI, AIAA, NeurIPS, IEEE or other conference template; experiments "described in sufficient detail so that someone with a reasonable background in the area could reproduce your results"; biblatex, pgfplots, TikZ recommended; no font/margin rule; uploaded to Gradescope Fri 4 Dec 2026 5pm Pacific; 120-point rubric — reports/Canary POMDP paper template.md lines 3-9 (copy of 11 Nov).
- Syllabus requires an AI disclosure statement at the end of the paper; the course does not say whether references/appendix/disclosure count toward the limit — same file.
- Staff questions open: Does the disclosure count toward the limit? Is a tool-by-purpose table acceptable? Must figure text and captions be rewritten or disclosed? Does Gradescope ask to tag rubric pages? — template lines 50-56.

### Inferences
- The student should check Ed and the live page on 27-30 Nov for any change (the rubric may be edited), and plan the PDF so the body is at or under 6 pages including figures with references and disclosure placed after, with a version that still fits if they do count (about 6.7 pages total now planned, so cut 0.5 page of body as insurance).

### Gaps
- Live page contents, current Ed answers, past reports at web.stanford.edu/class/aa228/reports/ (not reachable); IEEE template guidance was not fetched.

## Q4. What would a classmate reviewer most criticise, and what is still Open or Partial?

### Takeaway
Of 23 pre-listed questions, 1 is Open (negative result on real data; 18 Kayenta-benchmark labelled test is now run as E2 but flawed), and about 8 are Partial. All can be closed by wording, one table, or one limitation paragraph; none needs new experiments.

### Cited Findings (statuses from reports/peer-review-preemption.md, 25 Nov, with later work noted)
- Open: item 1 SARSOP wins only in your own simulator (honest limitation). E1 onset and D74 are the only in-model responses.
- Partial: 2 (why it loses on IBM: warm-up diagnostic shows built-up confidence explains about two thirds, but SARSOP also detects less from the incident start, 23% vs 34-35%); 3 (IBM is not a canary: each data centre vs the other six); 5 (static health); 17 (T4/T5/Rust/.NET say nothing about the method); 19 (10% stage, now checked at 5/25% in E3: no change); 20 (reproducibility: per-1,000 and compute tables now exist, but not run_all-integrated); 21 (novelty hedge: reports/related-work-check-2026-11-26.md exists); 22 (figure legibility: audited, not greyscale-checked); 23 (page budget).
- Ready: 4 practical significance, 6 invented prices, 7 discretisation, 8 tuned alphabet fairness, 9 baseline tuning, 10 convergence, 11 QMDP/FIB, 12 circularity, 13 refit, 14 multiple comparisons, 15 flag rates, 16 T3 n=1.
- New since that file: Newer scripts not in run_all.py (fair_tests, onset_model, kayenta_benchmark, stage_robustness, perfherder_*, latency_only, nightly_crash_*, rust_perf_fetch, chromium_fetch, series_tests, reviewer_tables, figure_audit) — docs/handover.md, 26 Nov; the reproducibility claim "run_all reproduces everything" would be false unless these are added or listed as manual steps. E2 uses a flawed neutral-error mapping (section 7), so E2 should be at most one sentence.

### Inferences
Most likely reviewer criticisms, in order:
1. Circularity / simulator-only win (items 1, 12) and "real data mostly ties" (reviewers may read this as the paper's real conclusion). Need a direct sentence plus the Smith-style "why".
2. Small margin (+1.4 outage-min per 100 releases): needs per-1,000 practitioner units in the main text.
3. Too many post hoc analyses (item 3, 13): fix with one pointer to the registry; do not hide the iter5r refit.
4. Prices are made up (item 6): price sweep covers 18 prices, one sentence.
5. Reproducibility/compute (item 20): add 3-line statement.
6. Jargon and unreadable density (writing): reviewers may say "too many acronyms".

### Gaps
- Items 5, 17 and 21 depend on the student's wording; I have not read related-work-check-2026-11-26.md in detail.

## Q5. Which non-prose artifacts should be finalised, ranked by rubric points per hour?

### Takeaway
Items are ordered by estimated (points protected or gained) / hours. Estimates are mine, not measured.

### Inferences
| Rank | Artifact | Hours | Criteria (pts at stake) | Notes |
|---|---|---|---|---|
| 1 | Verify refs.bib: 12 flagged entries plus all secondary-source numbers; add software/data citations (SARSOP, SARSOP_jll v0.96.1, Flagger, Argo, Kayenta, datasets) | 2-3 | References (up to 10) | Cheap; the rubric names software and data |
| 2 | Add per1000.tex to main.tex as the practical-significance table; decide ladder vs per1000 merge | 0.5 | Analysis, Figures (3-5) | Answers reviewer item 4 |
| 3 | Cut the real-data table to 5-6 main rows plus appendix rows; one pooled row if D74 finishes | 1 | Figures, Analysis, Structure (4-6) | Biggest page saver |
| 4 | Reproducibility statement checklist: commands, seeds 1001/2002, SARSOP version/hash, data sources and fetch scripts, compute (4-6 s headline solves, 308 s IBM, about 1 h price sweep on 3 workers), and which scripts are manual vs run_all | 1 | Analysis (reproduce clause) (2-4) | Resolve the "not in run_all" list first |
| 5 | Figure pass: greyscale, 3.5-inch legibility, decide which of 8 figures survive (suggest 4-5), keep figure-internal text minimal or name it in the AI disclosure | 1.5 | Figures (3-5) | Course ruling on figure text is undefined |
| 6 | Analysis registry as appendix table or repo pointer; decide D74 and pooled row | 0.5 | Analysis, Discussion (2-3) | Already written |
| 7 | AI-disclosure facts table: tools, purposes, what the student wrote, audit trail (commit trailers, /export transcripts; note cleanupPeriodDays 30 days) | 0.5 | Course compliance (zero-risk) | Models named in main.tex note: Claude Opus 5.5 and Fable 5.2; this session reports itself as Sonnet 5.5, so the model list should be checked against commit trailers |
| 8 | Freeze checklist: /code-review, run_all --analysis-only clean, tag paper-freeze, regenerate paper/tables and figures, a numbers-consistency list (every paper number to its results file) | 3 | All (protect) | D59 |
| 9 | Overleaf compile test with `\finaltrue`, page count, references on pages 6-7 | 0.5 | Structure | Do this before 29 Nov |

Do not spend more experiment hours: next gains from new data are near zero in rubric terms, because the rubric grades communication and quantitative analysis already present. The one in-flight experiment, D74 (onset on real tests, pooled curves), is worth finishing only if it lands by Sat noon, as one row.

### Gaps
- Point-per-hour figures are my estimates; the rubric gives no weighting inside criteria.
- I did not run any script or compile the LaTeX; the page count is from the template's budget.
