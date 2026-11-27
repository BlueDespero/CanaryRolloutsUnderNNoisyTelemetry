# Strong points of the canary-rollout POMDP paper, and how to present the weak ones

Notes for the student: points, evidence and framing advice only, no paper prose (course rule, D7). Repo evidence is cited by file path (all under /home/user/CanaryRolloutsUnderNNoisyTelemetry). Numbers are copied as they appear in the files. Public web sources were thin: the aa228.stanford.edu page itself could not be fetched (host not allowed in this session), so the rubric text comes from the project's own verbatim copy plus a search snippet.

## What do AA228/CS238 graders and reviewers of applied decision-making papers reward?

### Takeaway
The course rubric is 120 points: 20 for submitting plus ten 10-point criteria, six of them about clarity and communication, four about substance (approach appropriateness, analysis, discussion with limitations, references). It has no novelty or beat-the-state-of-the-art criterion, so the strongest points must be made visible and legible, and the limitations section is itself graded.

### Cited Findings
- Rubric categories and weighting: final project 28% of grade, paper/video 20%; older course page lists significance, structure, writing, appropriateness of approach, clarity of figures and tables, abstract, discussion and conclusions, references. — [AA228 final project page (via search)](https://aa228.stanford.edu/final-project/)
- Verbatim Autumn 2026 rubric: "quantitatively analyzed according to a set of clearly described metrics ... presented as figures/tables/graphs"; "The conclusion also includes discussion of limitations, assumptions, and future work"; citations required "for any algorithms and software not developed in the scope of the project". — `research_notes/Canary rollout POMDP project plan/course_requirements.md` lines 103-151 (copy of the course page)
- The project's own earlier review concluded: 60 of 100 quality points are clarity; "No criterion rewards novelty, problem difficulty, or beating a state of the art"; the rubric does not literally require baselines. — same file, line 150-151; `reports/Improving the canary POMDP paper.md`
- Classmate peer reviewers are pointed to Alan Jay Smith's "The Task of the Referee". — `course_requirements.md` line 295; likely questions are listed in `reports/peer-review-preemption.md` (main one: "SARSOP wins only in your own simulator; on real incidents simple rules do as well or better"; second: "the margin is small").
- A NeurIPS review of a POMDP paper asked for standard benchmarks and comparison against SARSOP, and questioned benefit outside a narrow setting. — [NeurIPS 2020 review](https://proceedings.neurips.cc/paper_files/paper/2020/file/7f2be1b45d278ac18804b79207a24c53-Review.html) (one review, one paper; weak evidence for a general pattern)
- Practitioner write-ups of Kayenta report false positives on spiky or sparse metrics and unreliable results when comparing a new canary cluster to a long-lived production one; no peer-reviewed limitation study was found. — [LaunchDarkly](https://launchdarkly.com/blog/performing-automated-canary-analysis-across-a-diverse-set-of-cloud-platforms-with-kayenta-and-spinnaker/), [Netflix tech blog](https://netflixtechblog.com/automated-canary-analysis-at-netflix-with-kayenta-3260bc7acc69)

### Inferences
- Because "Analysis and Results", "Clarity of Drawings, Graphs, Tables" and "Discussion ... limitations" are 30 points, one lead figure per strength plus an honest limitations block earns more than extra experiments.
- The generic reviewer criticisms (synthetic-only, untuned baselines, no real data, overclaiming, no ablation, non-reproducible) are my synthesis from the project's own reviewer-preemption file and the single NeurIPS review above, not from a survey of reviews.

### Gaps
- I found no public source that states these criticisms as a documented pattern for applied POMDP or canary-analysis papers; search returned only adjacent matches.
- The current rubric page and the "expectations and suggestions" proposal document could not be read directly (network block; the Drive document is behind login).

## Ranked strong points, with evidence, why it is valued, and how to show it

### Takeaway
Rank 1-3 are the ones to lead with: a tuned-baseline simulation win that is statistically controlled, a mechanism explanation (ablation ladder with value ceiling), and an unusually auditable process (pre-registration with commit ids, registry, reproducibility manifest). Real-data results are a mixed, honestly labelled section, not a headline.

### Cited Findings (ranked)

**1. Simulation win over tuned industry rules, calibrated to public production data, controlled for multiplicity.**
- Evidence: +1.42 ± 0.10 outage-min/100 over the tuned SPRT at fitted drift 0.0344, +1.71 ± 0.10 at 2x; 69 wins / 2 ties / 1 loss of 72 margins; 67 wins survive Holm; smallest z among main scenarios 14.5; mild bugs shipped 1.9% (1.3-2.8) vs 5.2% (4.2-6.4) for tuned SPRT, healthy rolled back 0.0% (0.0-0.3) vs 0.2%; minutes to ship 26 vs 33. Pre-registered iter5 gives the same headline (+1.43 ± 0.11). Tuning seeds 1001, 3101, 4201, 5301 give +1.42 to +1.94. — `results/iter5r_findings.md` sections 1-2; `results/iter5r/stats.md` sections 1, 3; `paper/CLAIMS.md` row P
- Why valued: addresses "untuned baselines" and "multiple comparisons"; baselines are Flagger/Argo/CodeDeploy/SLO burn/Kayenta-style, SPRT, CUSUM, belief threshold, each tuned on a separate seed and judged on another, with common random numbers (`paper/REPRODUCE.md` section 1).
- Show: margins forest plot (`figures/paper/iter5r/margins_forest.pdf`, drawn from `stats_margins.csv`), loss drawn as filled black square. One line: "69 of 72 margins are wins, 67 after Holm."
- Pre-empt "1.4 is small": per-1,000 table (`paper/tables/per1000.tex`): about 60% fewer mild bugs shipped and 7 minutes sooner (`reports/peer-review-preemption.md`; `reports/Canary POMDP paper final improvements.md` flags per1000 was not yet wired in).

**2. Ablation ladder and value ceiling show where the gain comes from.**
- Evidence (share of attainable gain, fitted drift): belief threshold (exact belief, no lookahead) 71%; CUSUM and tuned SPRT 82%; SARSOP on default 9 symbols 91%; SARSOP on tuned symbols 95%. QMDP and FIB never ship (100% healthy never shipped; +125.04 behind). Points table distillation within +0.03 (0.08 at 2x). — `results/iter5r/stats.md` section 0; `paper/tables/ladder.tex`; `paper/CLAIMS.md` S1-S2
- Why valued: answers "no ablation" and "why a POMDP" (rubric "Appropriateness of Approach"); the QMDP/FIB failure is a mechanistic finding (assuming the state is revealed makes waiting look free).
- Show: one ladder bar chart (`paper/figures/value_ceiling.pdf`); one line: "Lookahead over the belief, not belief tracking alone, buys the last 13-24 points of the attainable gain."

**3. Auditability: pre-registration with commit ids, an analysis registry, honest status labels.**
- Evidence: `docs/analysis-registry.md` labels every result Pre-registered / Planned / Post hoc with commit ids and times, e.g. iter5 noise fit plan 0ecb7f8 (17 Nov 12:39) before the fit 6e212d6 (12:42); wrong-model worlds d24f43d before first results f0b2f9e; T5 MongoDB 228e918 (09:25) before run 9b4d08d (09:27); T6h held out 0a90cdb. The post hoc headline refit (iter5r, D58) is declared and iter5 kept as robustness. `paper/CLAIMS.md` ranks claims by status.
- Why valued: very unusual for a course project; answers "garden of forking paths" (many post hoc analyses are visible and labelled rather than hidden).
- Show: one compact table or timeline strip (registry rows reduced to Result / status / commit). One line: "Every result carries its status; headline refit changed the margin from +1.43 to +1.42."

**4. Reproducibility and repeatability.**
- Evidence: pinned SARSOP binary sha256, `uv.lock`, Tiger check (19.371 at gamma 0.95), seeds listed, tag `paper-freeze`, `results/iter5r/solution_manifest.csv` with SHA-256 of 712 cached policies (601 stopped at target gap, 111 at time limit) and `solution_manifest.py --check`; `paper/NUMBERS.md` traces every quoted number to a file. — `paper/REPRODUCE.md`, `paper/NUMBERS.md`
- Why valued: answers "non-reproducible"; candid about live APIs drifting (Perfherder serves ~15 months) and time-limited solves being machine-dependent.
- Show: one-line reproducibility box in the paper plus a footnote on the manifest.

**5. Robustness to wrong models (misspecification worlds).**
- Evidence: 26 of 28 wrong-model margins are wins (14 worlds at two drifts); one inconclusive tie (+0.56 ± 0.47 at 2x, healthy errors 0.15%); one loss, canary steadily 5.3% slower: -3.66 (95% -4.61 to -2.71), against Flagger's documented default (B1 k=1 N=10, ships 7.9% of mild bugs). Offset-aware 56-state model turns it into +2.39 ± 0.07 and costs 0.12 when there is no offset. — `results/iter5r_findings.md` sections 2, 5 (D61); `paper/CLAIMS.md` S3
- Why valued: a named, explained failure with a tested remedy is more credible than uniform wins. Note the loss world and the fix are post hoc.
- Show: same forest plot, loss highlighted; one line "one loss, explained, and removed by modelling the offset."

**6. Real data used for calibration and as a held-out test, with failed predictions reported.**
- Evidence: noise fitted from public data (Zenodo, NASA-HTTP, Wikimedia, IBM quiet days); T1 real/simulated healthy flag rate for errors 1.13 (1.01-1.25) and 0.98 (0.86-1.11), but latency 2.95 and 4.76 times (model under-predicts real latency flags); T6h held-out Mozilla 2023-24 with a prediction written beforehand: onset SARSOP detects more than tuned SPRT, "Confirmed" (+19.3 [+11.4, +28.4]) while the secondary wrong-flag condition "not met (+13.8)". First T6 pre-registered result was an artefact of feeding SARSOP evidence its model misreads (D71, written down first) and is reported as such. — `results/iter5r_findings.md` sections 3, 8, 10; `paper/CLAIMS.md` S4
- Why valued: answers "no real data" and "overclaiming"; reporting unmet predictions signals integrity.
- Show: `realdata_forest.pdf` (pooled T6-T8 plus T6h plus IBM) with the "no clear difference" zone shaded.

**7. Statistical care: Holm, TOST equivalence, Wilson and cluster-bootstrap intervals, cross-fitting.**
- Evidence: TOST (+/-0.5) calls sweep error_cv=0 at 2x "tie; equivalent" (+0.15 ± 0.15) vs the 0.15% errors tie "inconclusive"; Wilson intervals on all main percentages; IBM cluster bootstrap over incidents; cross-fitting showed matched-budget selection lowers detection (CUSUM by 5.2 points, SPRT and GLR 4.3, static SARSOP 2.6). — `results/iter5r/stats.md` section 2; `results/iter5r_findings.md` section 10
- Why valued: differentiates "no difference" from "underpowered".
- Show: a single footnote-style line; do not give it its own figure.

**8. Conservative, project-defined decision rule applied uniformly to real data.**
- Evidence: D68 "better" requires one measure's 95% interval to exclude zero with the other no worse at the point estimate; selection caveat noted (grids: CUSUM 240, SPRT 31, SARSOP 4, which works against SARSOP). The rule is the project's own, not a standard, and uncorrected for multiplicity (descriptive). — `results/iter5r_findings.md` sections 6, 10; `reports/Canary POMDP paper final improvements.md` line 37
- Why valued: shows verdicts were not tuned to favour SARSOP; but state the rule once and call it descriptive.

**9. Injected-regression result (post hoc, favourable by construction).**
- Evidence: on real calm Mozilla series (537), at the 10% false-alarm budget, 5% slowdowns detected 57.2% (offset+onset belief, 9.9% false alarms) vs CUSUM 10.6% (9.5%) and GLR 11.4% (9.3%); +46.6 [+41.7, +51.2] vs CUSUM. The injected step matches the onset model's own assumption; strict D68 rule still says "no clear difference" because false alarms are 0.4-0.6 points higher. — `results/iter5r_findings.md` section 11 #4; `paper/CLAIMS.md` E8
- Why valued: separates "wrong noise model" from "wrong bug shape". Present only as exploratory with the caveat in the same sentence.
- Show: single detection-vs-slowdown-size curve at fixed false-alarm share.

**10. Explained structural findings that are useful beyond SARSOP.**
- Evidence: SARSOP's operating point is insensitive to cost and prior (static 41-44% detected, 9-12% wrong flags for P(bad) 0.01-0.4; price sweep over 333-fold range 41-43%); a threshold on its belief is a usable dial (Mozilla 10% wrong flags: static P(bad) 45.2% vs GLR 33.9%, +11.3 [+3.5, +19.1]); symbols cost ranking power (AUC raw minus symbols +0.050 [+0.014, +0.089] on held-out T6h). — `paper/CLAIMS.md` E3, E5, E7
- Why valued: honest diagnosis ("a POMDP is only as good as its observation model", D71 finding).

### Inferences
- Items 1-4 are the differentiators versus typical course projects; the earlier review in `reports/Improving the canary POMDP paper.md` also judged the evaluation already "past the strongest public past papers" (not independently verified here).
- Strong points 6, 9 and 10 are post hoc or partly so; they gain credibility only when each carries its status label.
- The injected-regression result is the largest "headline-sounding" number (+46 points) but is favourable by construction and failed the strict rule; I would not lead with it.

### Gaps
- I could not confirm from public sources that pre-registration is rare in AA228 projects; the claim "unusual for a course project" is from the project's own past-projects review (`research_notes/.../past_projects.md`, not re-read in full here) and my judgement.

## Weak points a reviewer will notice, and how to frame them honestly

### Takeaway
The real-data picture is "no clear difference" against the best tuned rules, with a trade-off pattern (SARSOP alarms less and detects less on IBM; detects more but flags more noise on Mozilla). State this once, early in the results, and put the explanation (observation model and symbol alphabet) next to it, so it reads as a diagnosis, not a retreat.

### Cited Findings
- **W1. No real-data win over best tuned rule.** `paper/CLAIMS.md` "Not claimed": no real test shows SARSOP better than the best tuned rule on both measures. IBM T2: SARSOP 8.0% detected, 1.35 false alarms/100 calm windows vs best rule at no more false alarms 7.4%, 0.46. With every rule re-tuned to IBM's quiet data (V2): SARSOP 4.6%, 0.81; re-tuned CUSUM (9.7%; 0.60), CodeDeploy (11.4%; 0.61), SLO burn rate (6.3%; 0.06) are better. At equal false alarms (budget 1), best SPRT 12.0%, 0.71 vs SARSOP 5.1%, 0.70. Pooled T6-T8 onset: +13.0 [8.2, 17.8] detection but +3.2 [0.8, 5.8] wrong flags, verdict "no clear difference". Framing: say "limit is the observation model" with its tests (AUC, raw filter, fine alphabet), keep T2 as the primary pre-registered real-data result. — `results/iter5r_findings.md` sections 3, 6, 9, 10
- **W2. Many post hoc analyses (D68-D76), no multiplicity correction on real-data verdicts.** Registry marks them; only T1, T2, T3, T4, T5, T6h are pre-registered. Framing: report the registry table, call real-data verdicts descriptive and uncorrected, and let CLAIMS.md ranking decide what is in the abstract. — `docs/analysis-registry.md`; `reports/Canary POMDP paper final improvements.md` line 37
- **W3. Headline calibration is itself post hoc (iter5r).** Framing: iter5 (pre-registered) gives the same headline (+1.43 vs +1.42); show both in one two-column row. — `results/iter5r_findings.md` section 1
- **W4. Symbol alphabet limits.** Raw-number filter over-confident on real calm series (IBM false alarms x2-3; injection +3.0 to +8.2 points); fine alphabet helps on IBM (12-level onset 11.4%, 0.74) but latency-only solves end at 3-9% gaps; GLR on raw values ranks real regressions best pooled (AUC 0.695 vs onset P(bad) 0.655). Framing: limitation of the observation model, not of POMDP framing; future work continuous-observation model. — `results/iter5r_findings.md` sections 10, 11
- **W5. The one simulation loss and T1 latency mismatch** (real healthy windows flag 2.95-4.76 times as often as simulated): same root cause, the steady canary offset. Present together with the offset-aware fix (+2.39 ± 0.07; Wikimedia false rollbacks 18 of 89 vs 66 of 89 at fitted drift) and note the fix did not change IBM (V3 = V2). — `results/iter5r_findings.md` sections 3, 5, 6
- **W6. Unconverged solves and machine-dependent time-limited solves.** 111 of 712 cached solves stopped at their time limit; offset model gaps 1.9e-3 and 2.3e-3; some onset 2x solves 4.3e-2 to 5.5e-2 ("deserve more caution"); 2x offset+onset rows "weak and not interpreted". Framing: list in an appendix with gaps. — `paper/REPRODUCE.md`; `results/iter5r_findings.md` sections 5, 9, 11
- **W7. Small real-data samples.** T7 has 13 cases per class; T9 not completed (only 8 ignored alerts remain) and reported as such; T3 Firefox labels questioned (four "good" releases were held at 25%); T6 labels from Perfherder alerts; Rust labels from a keyword classifier. Framing: report counts beside every row; call T3 exploratory. — `results/iter5r_findings.md` sections 3, 8
- **W8. Small absolute margin and favourable-by-design tests.** Handled by per-1,000 table; injection test and E2 Kayenta benchmark (synthetic, flawed neutral-error mapping, "says little in either version") are labelled. — `results/iter5r_findings.md` sections 7, 8, 11
- **W9. Simulator is the author's own model.** Mitigations present: calibration from public data (T1 ratios for errors near 1), 28 wrong-model worlds, Kayenta judge benchmark regenerated from published generator (160 scenarios), but that benchmark is weak evidence (SARSOP 23% detected at fitted drift, 0% at 2x). — `results/iter5r_findings.md` section 7
- Selection caveat helps SARSOP's critics only mildly: matched-budget grids favour large families, so real-data comparisons are conservative to SARSOP; cross-fitting confirms. — `results/iter5r_findings.md` section 10

### Inferences
- The most damaging pattern is W1 combined with W2; it is best neutralised by the structure "pre-registered result first, post hoc next, each with status", which `paper/CLAIMS.md` already encodes.
- Do not let post hoc positive results (raw filter "SARSOP better", dial, injection) appear in the abstract; they failed to replicate on T6h or are favourable by construction (E6, E8).
- Present failures (loss world, T1 latency, T6 first result, W1) in one limitations block with named cause, because the rubric explicitly grades "limitations, assumptions, and future work".

### Gaps
- No public source found that quantifies how reviewers react to post hoc real-data analysis in applied decision papers; advice here is judgement.

## One-sentence takeaways for a skimming reviewer (to be worded by the student)

### Takeaway
Seven message candidates, each backed by one number and one figure. These are takeaway points, not paper text.

### Cited Findings
1. In a simulator calibrated to public production data, the POMDP policy beats every tuned industry rule: +1.42 ± 0.10 outage-min/100, 69 of 72 margins, 67 after Holm. (`results/iter5r/stats.md`)
2. The gain comes from planning over the belief: 71% (belief threshold) to 82% (SPRT) to 95% (SARSOP) of the attainable gain; QMDP and FIB never ship. (`stats.md` section 0)
3. Process is auditable: pre-registered tests carry commit ids, post hoc work is labelled, and every cached policy has a SHA-256. (`docs/analysis-registry.md`, `solution_manifest.csv`)
4. It survives most wrong models (26 of 28 margins), with one explained loss that an offset-aware model removes (+2.39 ± 0.07). (`misspec_table.csv`, `offset_model.csv`)
5. On real data it does not beat the best tuned rule; the limit is the observation model (symbols), and a held-out test shows the onset model detects +19.3 [+11.4, +28.4] points more at +9.4 more wrong flags. (`heldout_t6h_*`)
6. Several predictions failed and are reported: T6's first result, T1 latency (2.95 and 4.76 times), the offset+onset fix on Mozilla (+6.2 [+2.8, +9.7] wrong flags). (`results/iter5r_findings.md`)
7. Practical consequence: a POMDP is only as good as its observation model, and a threshold on its belief is a usable operating dial where cost and prior are not. (`paper/CLAIMS.md` E3, E7)

### Inferences
- A skimming reviewer needs 1 and 2 in the abstract, 5 as the honest limit, and 3 as the differentiator; 4, 6 and 7 can sit in contribution bullets or the discussion.

### Gaps
- Final choice of what goes in the abstract depends on the 4-6 page limit, IEEE two-column layout and the main-text figure budget (6 figures planned in `paper/NUMBERS.md`); that trade-off is the student's.
