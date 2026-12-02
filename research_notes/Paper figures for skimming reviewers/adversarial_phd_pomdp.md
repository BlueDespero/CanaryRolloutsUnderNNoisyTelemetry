# Adversarial skim by a POMDP PhD reviewer (AAAI/ICAPS/IJCAI style)

Role-play notes for the student: critique only, no paper prose. Figures read first (before any text file), then checked against `paper/CLAIMS.md`, `results/iter5r/stats.md` and `strong_points.md`. Figure folder: `figures/paper/iter5r/`.

## 1. Figure-by-figure (glance only)

### overview.png (a: share bars; b: Mozilla frontier)
- (a) Message: SARSOP reaches 95% of the attainable gain, tuned SPRT/CUSUM 82%, belief threshold 71%. (b) Message: on real Mozilla alerts SARSOP sits at one cluster (about 42% detected at 9-12% noise flags; the orange onset model at about 58% / 15%).
- Question: (a) "Attainable gain" is relative to two Monte Carlo anchors, an open-loop no-telemetry plan (0) and an oracle "told about every visible bug" (100). Neither is the POMDP optimum, so 95% is not a fraction of V*. Does "visible" exclude silent bugs, i.e. does the ceiling drop the hard part? The share is a ratio of reward differences, so it moves with the reward weights. (b) The grey "every setting" staircase is an envelope over hundreds of rule settings chosen on the test data, against four SARSOP points. Even so the grey frontier is above SARSOP from about 11.5% noise onwards (62-68% detected). Panel (b) quietly shows SARSOP is inside the simple-rule frontier.
- Ambiguous: bars have tiny error bars with no stated unit of replication (episodes, not independent worlds). The grey rule family is not named (it is the GLR on raw values, which appears only in later figures). Panel (b) is titled "post hoc" while the held-out pre-registered test is elsewhere. The bar chart and the real-data scatter use different "tuned" meanings (tuned on simulated seed A vs envelope on the data). SARSOP's bar includes selection over 5 observation alphabets on the tuning seed (D35); baselines do not get that, so only the 91% bar is like-for-like.
- Earns space: (a) yes, but it duplicates value_ceiling.png, so use one. (b) is the more honest picture; keep it only if it shows the held-out set. Replace (a) with returns against solver bounds (see section 4).

### key_results.png (table)
- Message: SARSOP wins in simulation and wrong-model worlds, ties/trades off on real data, wins on injection.
- Question: the table mixes three units (outage-min/100, share of cases, percentage-point rates) and four kinds of "best rule". "2 worlds" in the first row are two noise levels of one simulator, not two worlds. The IBM row's "best tuned rule" 7.4%/0.46 is Flagger's untuned default (per stats.md), not a tuned rule. 8.0% detected means 92% of incidents are missed by everything. That is a floor effect: the benchmark may carry almost no signal.
- Ambiguous: only the first row has an interval. "Verdict" colouring puts the post hoc injection row in the same blue as the pre-registered simulation row. The "Wrong-model worlds (28)" status says pre-registered, but 2 of the 28 are post hoc (including the single loss).
- Earns space: yes, as the one skim table; but add intervals and an "n independent units" column, and put the status in the verdict colour.

### injection.png
- Message: on real calm series with synthetic slowdowns added, a threshold on SARSOP's belief detects 57% of +5% slowdowns at about 10% false alarms, against 11% for CUSUM and GLR.
- Question: at the 10% false-alarm budget a detector at 10-11% detection is at chance, so the +2% and +5% baselines are showing no ability at all. Is the belief threshold calibrated to 9.9% on the same 537 series it is scored on (in-sample)? Which SARSOP model is plotted (the legend says only "SARSOP's belief")? It is a belief filter plus a threshold, with no lookahead. The ladder says "belief threshold, no lookahead" is the worst rule at 71%, so this is not evidence for planning. The injected step is exactly the onset model's generative assumption.
- Ambiguous: detection window (how many pushes after injection?). The shaded bands are not defined. Why do CUSUM and GLR cross at +10% and +20%?
- Earns space: no for the main text. It is favourable by construction. Replace with the held-out T6h ROC (one real, pre-registered set).

### value_ceiling.png
- Message: same ordering as overview (a), at two drifts, plus a points table and Flagger default (29%/23%).
- Question: QMDP and FIB (the textbook POMDP baselines) are absent because they "never ship" (stats.md shows +125.04 behind, identical for both). A reviewer will read identical QMDP and FIB outcomes as a degenerate baseline setup, not a finding. Argo static ships only 0.7% of mild bugs (stats.md), fewer than SARSOP's 1.9%, but it is not on the chart. The oracle ceiling is again an unexplained Monte Carlo number.
- Ambiguous: "SARSOP (POMDP)" is the tuned-alphabet solve; solver gaps are not shown (111 of 712 cached solves hit the time limit).
- Earns space: yes, this is the mechanism figure. Merge with overview (a), add QMDP/FIB as negative bars or a callout, and mark solve gaps.

### margins_forest.png
- Message: 69 of 72 margins favour SARSOP, 67 survive Holm.
- Question: the 72 margins are not 72 independent tests. They are variants of one simulator by the same author (two drifts times knobs times prices), so "69 of 72" counts replication, not evidence about the world. The reference is "the best rule, tuned or default", picked per scenario. Are rules re-tuned at each price setting? Sign convention: the axis says "SARSOP minus the best rule (outage-minutes per 100)", but positive means SARSOP better, so it is a reward margin labelled as a cost. A skimmer will read the direction backwards.
- Ambiguous: points are sorted by value inside a row, so no point can be traced to a world. The single loss (-3.66) is the post hoc world. No relative size is shown (1.4 outage-min/100 is small next to total harm of about 4.6-4.8). The x-axis has no reference scale.
- Earns space: yes, but it needs a direction label ("SARSOP better →"), labelled named worlds for the loss and the tie, and a note that points are not independent.

### realdata_forest.png
- Message: onset SARSOP detects about +13 points more than tuned SPRT pooled (+19 on held-out T6h) at about +3 (+9) points more noise flags; static SARSOP is roughly equal; IBM is null.
- Question: this compares single operating points, which says nothing about ranking quality (AUC says the GLR ranks better: 0.695 vs 0.655, CLAIMS S4). The onset model was introduced after the static one failed (post hoc), so orange is a researcher-degree-of-freedom model. "Real regression vs noise" labels come from alerts that a detector already fired on, so this tests alert triage, not rollout detection. How is a stage-and-hold policy applied to a stream of pushes (no exposure stage, no progress/rollback action)? T7's interval ends exactly at 0 with 13+13 cases, which looks like a degenerate bootstrap.
- Ambiguous: "(left)" in the right panel title. "Pooled equal test weights" vs "case-weighted" is unexplained. IBM has no noise class, so its right panel is blank.
- Earns space: yes, it is the honest real-data figure. Add an ROC or AUC row; cut T7.

### curves_mozilla.png
- Message: SARSOP's static points cluster at one operating point; the GLR/SPRT/CUSUM grids span the trade-off and dominate the orange onset points at 15% noise.
- Question: the central POMDP point: if cost and prior barely move the operating point (CLAIMS E3: 41-44% detected for P(bad) 0.01-0.4, a 333-fold price range), the policy is set by the observation model, not by the rewards. That undercuts the decision-theoretic selling point. The E7 headline (+11.3 at 10% flags) sits right before a step in the GLR staircase (11.4% noise jumps from 37% to 62% detected), so it is sensitive to the chosen budget.
- Ambiguous: SPRT/CUSUM markers overlap into a cloud. The "never flag / 5% / 10% / 15%" annotations collide with the axis. Which markers are which price/prior settings? The best-case envelope is selected on the test data, so the grid is favoured.
- Earns space: yes, if it replaces overview (b). Single most informative real-data picture.

### worked_example.png
- Message: on one real regression and one noise alert, the onset model rolls back fast on the true one and also on the noise alert, the static model is too slow, and SPRT/CUSUM behave like the onset model on the regression only.
- Question: n = 2, selection rule unknown. P(bad) comes from a model that assumes health is fixed at the start, applied to a series with a mid-stream change. The static model's belief barely moves until push 27 after the alert, which is the failure the onset model patches. The SPRT sum starts at -0.5 (SPRT floor) while CUSUM starts at 0, so the sums are not on the same scale.
- Ambiguous: x-axis in pushes, not 5-minute windows, so the time-to-decide has no common unit with the simulator. Overlaid lines hide each other.
- Earns space: marginal. Keep one panel (real regression) for intuition, or cut.

### model_diagram.png
- Message: stage chain 1-5-10-25-50-ship with hold loops and a rollback bus; telemetry window to symbols to belief to SARSOP; where each baseline reads from.
- Question: no numbers. The dynamics, reward magnitudes, discount, silent-bug definition and the observation likelihoods are all absent. A POMDP reviewer will ask what makes this a POMDP and not a stage-indexed sequential hypothesis test (health is static, stage is observed, belief lives on a 3-simplex per stage).
- Ambiguous: the floating word "action" with an arrow from the policy to the 50% box suggests the policy acts only at 50%. The bottom-row captions mix pipeline stages and baselines. The silent-bug state is only described in the header text.
- Earns space: yes, but compress. The "read here: ..." baseline mapping is the best idea and is worth keeping; add a mini table of S, A, O, T, R with the numbers.

### policy_map_row.png
- Message: a belief-simplex policy per stage. Progress shrinks to the healthy corner as exposure grows; rollback hugs the mild-critical edge (P(healthy) near 0).
- Question: this is a slice of a 4-state belief, with silent mass pinned to its prior. At 50% there is no progress region at all on this slice, so a reader sees a policy that never ships from 50%. Is shipping reachable only off-slice, or is this a bug? The map also looks like a stage-dependent two-threshold rule on P(healthy), which is what the points table distils (95%). The ladder then compares it with B7, a belief threshold with one theta (0.7). So the 71% vs 95% gap may measure stage-dependent thresholds, not lookahead. The claim that planning over the belief is the source (CLAIMS S1) is therefore confounded.
- Ambiguous: the drift shown is only the fitted one. Dots are policy choices of the alpha-vector set at grid beliefs, not reachable beliefs, so most of the plotted region may never occur. No reachable-belief density is overlaid.
- Earns space: yes. It is the signature POMDP figure. Overlay visited beliefs, and add a per-stage-threshold B7 for comparison.

### belief_traces_vs_sprt.png
- Message: SARSOP decides earlier than tuned SPRT (median 25 vs 30 min healthy; 20 vs 40 mild bug).
- Question: 20 releases simulated from the same model the belief filter assumes, so this is self-consistent by construction. Nothing shows the belief is calibrated under misspecification. A median over 20 samples is not a delay distribution. The decision tick merges ships and rollbacks.
- Ambiguous: the two panel titles overlap and are clipped. The x-axes differ in scale (0-55 vs 0-140). On mild bugs the belief reaches about 1.0 by 10-15 min while the decision ticks lie at 15-55 min, which is not explained.
- Earns space: no. Replace with a detection-delay CDF per policy at matched false-rollback rate over all releases.

## 2. Contribution, evidence and weakness from glances alone
- Contribution: a POMDP model of progress/hold/rollback for staged canaries, solved with SARSOP, beating tuned industry rules in a calibrated simulator, with a mostly mixed real-data section.
- Strongest evidence: value_ceiling (ladder) plus the forest plot of 72 margins. Both show the same in-simulator effect against tuned baselines.
- Most serious weakness: the win exists only in the author's simulator and is not tied to a solver certificate. "Share of attainable gain" is measured against an unbounded oracle, not against SARSOP's own bounds. On real data (overview b, curves_mozilla) the frontier of simple raw-value rules sits above SARSOP, and the only large real-data win (injection) uses a belief filter with a threshold, which is not planning.

## 3. Checks against the files
Where the figures match: bar values match stats.md section 0 exactly (95/94, 91/88, 82/78, 71/69, Flagger 29/23); realdata_forest matches CLAIMS S4 (pooled +13.0 / +3.2; T6h +19.3 / +9.4); the margins title matches stats.md (69/2/1, 67 after Holm).

Over-selling:
1. key_results colours the injection row blue ("SARSOP belief better") like a pre-registered win, while CLAIMS E8 says the strict D68 rule gives "no clear difference" (false alarms +0.4 to +0.6 points) and the step matches the onset model's assumption. The graphic does not say so.
2. key_results labels the 28 wrong-model worlds "pre-registered"; CLAUDE.md and the forest title say 2 are post hoc, and the one loss is among them. CLAIMS S3 counts "14 worlds at two drifts" while elsewhere it is "26 + 2"; the counting needs one consistent statement.
3. Headline +1.42 outage-min/100 is mostly speed: harm in stats.md is 4.6 (SARSOP) vs 4.8 (SPRT) outage-min/100, with 26 vs 33 min to ship. The "share of gain" bars hide that most of the difference is time, whose price is a modelling choice. Argo static ships 0.7% of mild bugs, fewer than SARSOP's 1.9%.
4. "Best tuned rule" in the IBM row is Flagger's default (7.4%, 0.46); SARSOP's 1.35 false alarms is about 3 times higher at essentially the same detection.
5. Margins "69 of 72" counts non-independent variants. The ± for the inconclusive tie is +0.56 ± 0.93 in stats.md but ± 0.47 in strong_points.md; reconcile.

Under-selling:
1. Panel (b)/curves already admit, correctly, that SARSOP does not dominate real-data rules; the table's "trade-off" wording is a fair reading. But the paper never shows that the posterior-threshold dial beats GLR at 10% noise (+11.3 [3.5, 19.1]); that is in CLAIMS E7 only.
2. The pre-registered misspecification evidence (paired regret vs re-solved reference, D28/D36) is the most POMDP-native robustness result and is shown only as dots in the forest, with no mismatch-size axis.
3. Convergence is hidden: 601 of 712 solves reached the target gap and 111 stopped at the time limit (strong_points W6), but no figure shows a gap anywhere.
4. QMDP/FIB identical outcomes (stats.md: both +125.04, 100% healthy never shipped) look degenerate. Without a one-line explanation (waiting looks free) it reads as a broken baseline.

## 4. Reading strong_points.md as a POMDP reviewer
Would impress:
- Ladder and value ceiling (#2), if the stage-threshold confound is fixed. The QMDP/FIB failure mechanism is a real POMDP insight.
- Misspecification worlds with paired regret against a re-solved reference (#5), and the explained loss fixed by an offset-aware model (+2.39 ± 0.07). A named failure with a tested remedy is credible.
- Observation-alphabet design (D35: shortlisting 5 candidates by I(H;O); 91% to 95%). This is an observation-abstraction contribution that the list barely mentions, and the unsolved question of which observations to feed a POMDP is what real-data results hinge on (#10).
- Distillation to a two-threshold points table at 95% (S2): interpretability.

Largely irrelevant to a POMDP reviewer: reproducibility manifest with SHA-256 (#4), per-1,000 table, rubric-weighted framing, TOST/Wilson/Holm (#7), pre-registration timeline (#3) as a headline. They are good hygiene, not decision-theoretic strengths, and they should not take main-text figure space. The injection result (#9) reads as favourable by construction.

Missing strength (the biggest gap): an in-model optimality certificate. SARSOP returns lower and upper bounds on V*(b0). The list never claims or shows (a) the final relative gap, (b) that simulated return of the SARSOP policy matches V_L(b0) within its Monte Carlo interval (a check that simulator, filter and solver agree), (c) that QMDP/FIB upper bounds and the oracle sit above it. Tiger validation (19.371) is buried in REPRODUCE. Without this, "95% of attainable gain" is an unanchored ratio.

Single figure a POMDP reviewer would most want:
- "Bounds and returns" on one reward axis for the main scenario, per drift. Dot-with-interval rows: no-telemetry plan, B7, SPRT, CUSUM, SARSOP default alphabet, SARSOP tuned alphabet, points table, oracle ceiling, and QMDP/FIB upper bounds. Overlay SARSOP's [V_L(b0), V_U(b0)] as a shaded band, and mark the solve's relative gap and whether it hit the time limit. Simulated return of the SARSOP policy should land inside that band. Add a B7 row with per-stage tuned thresholds to separate lookahead from stage-dependent thresholds. The caption should say whose "share" the percentages are. This single picture answers solver convergence, belief vs policy, what "share of attainable gain" is relative to, and baseline tuning at once, and it replaces overview (a), value_ceiling and key_results row 1.
