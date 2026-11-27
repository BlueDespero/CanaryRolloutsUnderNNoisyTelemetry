# Adversarial newcomer read (3rd-year CS undergrad, ~2 minutes, figures only)

Persona: knows basic probability, has heard of MDPs, knows nothing of SARSOP, canary rollouts, SPRT, CUSUM, GLR. Notes for the student; not paper prose.

All figures are in figures/paper/iter5r/. Scores are clarity 1-5.

## Step 1: figure-by-figure glance

### overview.png (proposed Figure 1)
- (a) Message: a method called "SARSOP (POMDP)" gets 95% of something, beating grey methods at 82% and 71%; on the right, real data, SARSOP's dots sit in the middle of other methods.
- (b) Tripped on: "SARSOP" (never explained), "SPRT", "CUSUM", "attainable gain" (the x-label needs a two-line footnote: "0 = ignore telemetry, 100 = told about every visible bug"; I read "told about every visible bug" as an oracle but had to guess). "9 fixed symbols": symbols of what? Panel (b) title says "post hoc" with no gloss, so I do not know if that is good or bad. "Noise alerts flagged" vs "Real regressions flagged": I do not know what a Mozilla perf alert is. Panel (b) has two SARSOP flavours, "static model" and "onset model", undefined. The grey staircase "tuned rules, every setting" goes higher than SARSOP's blue (up to ~68% vs ~45%) at slightly higher x. A newcomer sees the grey line beating the blue one.
- (c) Trust: panel (a) trusted, because the bars are big and clean. Panel (b) made me distrust (a): the orange squares and the grey line look as good or better than the blue, so the headline "95%" looks simulator-only.
- (d) Score: 2. Panel (a) is 4, panel (b) is 1-2, and the two panels pull in opposite directions without a sentence saying so.

### key_results.png (results-at-a-glance table)
- (a) Message: SARSOP wins in the simulator and in wrong-model worlds, ties or "trade-off" on real data, wins on a post hoc injected test.
- (b) Tripped on: "SARSOP better (+1.42 ± 0.10 min/100)": minutes of what per 100 what? "ships 1.9% of mild bugs": I do not know what shipping a bug means here. "5.2%, 0.2% (tuned SPRT)": the column header does not say these are the same two measures; the two numbers have no labels. "Wrong-model worlds (28)... better in 1 (a slow healthy canary)": cryptic. "trade-off" in grey with no numbers showing who is worse on what. "IBM incidents 8.0%, 1.35 false alarms per 100 calm" vs "7.4%, 0.46": SARSOP has 3x the false alarms and is called a "trade-off", not a loss; this felt generous. "pre-registered" and "post hoc": status column helps, but I only know "post hoc" is bad from tone.
- (c) Trust: moderately. The honest "trade-off" rows increase trust. Blue "SARSOP better" on the last row (post hoc) is the same blue as pre-registered wins, so colour overstates it.
- (d) Score: 3. Best figure for a skimmer, but every cell needs a unit.

### injection.png
- (a) Message: the blue line (SARSOP belief threshold) catches more injected slowdowns than CUSUM and GLR, especially at +5% and +10%.
- (b) Tripped on: "GLR on raw values", "CUSUM, best setting", "threshold on SARSOP's belief" (what belief?). "Held to about 10% false alarms" in the subtitle only. The legend overlaps the bottom of the grey lines, and the three legend entries each carry a different false-alarm %, which looked like fudging. At +20% the GLR almost catches up (86 vs 89) and then the line crossing looks odd. The shaded bands are not explained.
- (c) Trust: medium. "Known slowdowns added" sounds artificial (a test the method was built for). The caption does not say whose model fits the injected step.
- (d) Score: 3.

### value_ceiling.png
- (a) Message: ladder of methods; SARSOP 95%, then down to a "best tool default (B1 Flagger)" at 29%/23%.
- (b) Tripped on: "B7", "B1" (B-numbers never defined), "SARSOP as a points table", two colours for two "drift" values (0.0344 "measured", 0.0688 "noisy": drift of what?). The "100% = an oracle told about every visible bug" label is clipped against the dashed line. Percent labels at the right are stacked two per row and easy to misalign with bars.
- (c) Trust: good. Same message as overview (a), and the ladder is a clear idea. The tiny black error bars look suspiciously tight but are fine.
- (d) Score: 4. Duplicates overview panel (a); if both are in the paper I would ask why.

### margins_forest.png
- (a) Message: nearly all dots are to the right of 0, so SARSOP is better in most scenarios; one black square on the left is the loss.
- (b) Tripped on: "forest plot" (new to me), "Holm correction" (title), "95% interval", "one knob changed (24 scenarios)", "different prices", "vs CUSUM". X-axis "SARSOP minus the best rule... outage-minutes per 100 releases": is positive good or bad? Minus a cost would mean bad if positive. This is the worst trap: I had to guess that positive = SARSOP better from the title. The legend has "loss" as a black dot but the loss is drawn as a square (square is in "post-hoc world"), so loss and post-hoc are conflated. Orange/blue meaning (two drifts) is only in the legend at the bottom. The y-axis ticks sit mid-group, not at the dots.
- (c) Trust: the sheer number of dots is persuasive, and the visible loss is good for trust.
- (d) Score: 3 (2 for the sign convention).

### realdata_forest.png
- (a) Message: on real data the intervals mostly cross zero; SARSOP detects more only in orange rows, but flags more noise too.
- (b) Tripped on: "T6, T6b, T7, T8, T6h, T2": test codes never explained; "onset, q 0.002" (what is q?); "static health"; "case-weighted vs equal test weights"; "pooled"; "no noise class". Left panel title "More detection is better" but the right panel says "Fewer wrong flags is better (left)": left of what? Two panels, different x-ranges. Hard to see the outlined markers (held-out) in the legend; they are not in the legend at all.
- (c) Trust: I trusted it as an honest "it's a wash" figure, but I could not tell what the result is.
- (d) Score: 2.

### curves_mozilla.png
- (a) Message: a scatter of operating points; grey diamonds (GLR) reach higher than blue circles and green triangles; the orange square far right at 34% noise is an outlier.
- (b) Tripped on: "SPRT (B6 grid)", "CUSUM (B8 grid)": B-codes and "grid". "always flag = (100, 100)": cryptic. "never flag" label overlaps "5%". The "5% 10% 15%" labels at the bottom are unexplained (I guessed target noise levels). Faint staircase lines unexplained. Lots of points, no obvious winner.
- (c) Trust: low-medium; GLR clearly sits above SARSOP, contradicting the headline, and nothing says so.
- (d) Score: 2.

### worked_example.png
- (a) Message: on the left, a real regression: latency jumps and the orange line (onset model) spikes P(bad) and rolls back early; on the right, a noise alert where the orange line also spikes and rolls back wrongly after a long time.
- (b) Tripped on: "latency shift (z)", "P(bad)", "evidence sum", dotted horizontal lines (thresholds? unlabelled), "Pushes relative to the alert", "triaged invalid". The blue line stays near 0 in both columns; on the left it rises only at the very end, so static SARSOP looks like it misses the regression. X marks are small. Different x ranges per column. The green and grey lines on the bottom row overlap.
- (c) Trust: good as an illustration, since the story is visible if you read left to right. But it is two cherry-picked alerts (one each), so as an undergraduate I would ask if they are typical.
- (d) Score: 3.

### model_diagram.png
- (a) Message: a pipeline: rollout stages 1% to 100% on top; telemetry window, symbols, belief and policy chain below; each box says which industry tool it corresponds to.
- (b) Tripped on: the big black curved arrow from "SARSOP policy" up to the "50%" box is mislabelled by the word "action" floating in the middle; the arrow ends at the 50% box rather than the whole row, so I read it as "only 50% gets an action". The word "action" has no connection to anything. "Hold" loops are tiny. "read here: Flagger, Argo..." is cute but meaningless to me. "Bayes filter" is clear to me; "belief" is explained by "P(healthy, mild, critical, silent)". "silent bug" is explained in the header, good. The dashed grey arrow from 1% down to the window box is odd (why the 1% box?).
- (c) Trust: high that the model is sensible. Easiest figure for me to follow.
- (d) Score: 4 (the arrow and "action" label cost one point).

## Step 2: three findings I would tell a friend from the glances alone
1. The authors' POMDP method (SARSOP) beats all the standard rules in their own simulator, getting about 95% of a perfect score versus 82% for the best rival, by a small but consistent margin in nearly every scenario.
2. On real data the picture is muddy: SARSOP is about equal to the tuned rules, trading more detections for more false alarms, and in the Mozilla scatter another method (GLR) actually looks best.
3. If the simulator assumes a slightly wrong world, SARSOP still mostly wins; the one world it lost in is a slower healthy canary.

(Not something I could say from glances: what any of the metrics actually mean in minutes, why SARSOP wins, or that the process was pre-registered.)

## Step 3: comparison with paper/CLAIMS.md

### Correct readings
- Simulation win over tuned rules (claim P): got this from overview (a), value_ceiling and margins_forest.
- Robustness to wrong models, one loss (S3): got this from margins_forest.
- Real-data evidence is mixed (S4): got this from key_results, realdata_forest, curves_mozilla.
- Pre-registered vs post hoc status exists: key_results Status column.

### Missed or wrong
- Missed S1, mechanism: that the gain comes from planning over the belief (lookahead) rather than from tracking the belief. The ladder in value_ceiling shows belief threshold 71% vs SARSOP 95%, but nothing says why; "belief threshold B7" (undefined) is the key rung and I could not read it as "belief without lookahead" (it is only named so in overview's panel a, not here). Cause: value_ceiling.png and overview.png; B-codes.
- Missed S2, points table with almost no loss: "SARSOP as a points table" looked like a minor variant, not a practitioner-facing result. Cause: value_ceiling.png (no hint of why it matters; "engineers" appears only in model_diagram.png's last box, in small grey text).
- Misread the sign of margins_forest (had to infer positive = SARSOP better). Cause: x-label "SARSOP minus the best rule" with a cost unit; a loss-world square coloured black but the legend calls a black dot "loss", mixing marker and status.
- Misread the real-data finding as "SARSOP about equal, GLR best". CLAIMS says the GLR leads only on ranking (AUC), the limit is the observation model, and the held-out T6h test actually confirmed onset SARSOP detects more (+19.3) at +9.4 more wrong flags. The realdata_forest legend does not show the outlined held-out markers, and the pre-registered label sits only in a row name. Cause: realdata_forest.png and curves_mozilla.png.
- Missed E8/E9 caveat: the injection result (+46 points) is favourable by construction (the injected step matches the model's assumption). Nothing on injection.png says so; I read it as the strongest evidence in the paper. This is the largest overclaim risk. Cause: injection.png subtitle (no caveat) and key_results blue "SARSOP belief better" using the same blue as the pre-registered wins.
- Missed that the "onset model" and "static model" are different models of the same solver and that onset is the post hoc fix. Cause: overview (b), realdata_forest, curves_mozilla, worked_example all use the words without a gloss.
- Misread overview (b)'s grey staircase as a rival that beats SARSOP. It is a tuned-rule envelope picked per setting; CLAIMS notes selection works against SARSOP (grids: CUSUM 240 settings vs SARSOP 4), so the grey "every setting" curve is an optimistic oracle choice. Nothing on the figure says this. Cause: overview.png (b), curves_mozilla.png.
- Missed the process/auditability point entirely (pre-registration, commit ids). Only the words "pre-registered" and "post hoc" appear, with no explanation of what they buy.
- Missed the units: "outage-min/100" never became concrete (the table has "min/100" with no object).

## Step 4: strong_points.md, what an undergraduate would notice

### Would notice and find convincing
- #1 Simulation win with controls: yes, via margins_forest (many dots, nearly all right of zero) and the one-line title "69 of 72 margins". The count is the persuasive part; Holm I ignored.
- #2 Ablation ladder: partly. The bars (71, 82, 91, 95) were visible and clean, so "more sophisticated = better" registered, but not the mechanism.
- #5 Named failure (the loss world): yes; the visible black square on the left of margins_forest and "better in 1 (a slow healthy canary)" in key_results were the things that raised my trust.
- #6 Honest real-data reporting: yes, the "trade-off" rows in key_results and the forest crossing zero made it feel honest; I trusted the paper more for it, though I did not know what to conclude.
- The worked example (model_diagram and worked_example) gave me the intuition that a belief rises in a regression; this is not listed in the strong points but was the easiest thing for me to grasp.

### Would pass me by
- #3 Auditability (commit ids, registry): invisible in the figures; only a column header "Status".
- #4 Reproducibility (SHA-256 manifest, Tiger check): invisible.
- #7 Statistical care (Holm, TOST, Wilson, cluster bootstrap): jargon; I saw "95% interval" and ignored the rest. TOST in particular is nowhere in the figures.
- #8 Conservative decision rule (D68): not visible; I judged "better" by eye.
- #9 Injection result: noticed, but as a headline, not as a caveated post hoc (see above). The strong-points file warns not to lead with it; the figure invites exactly that.
- #10 Structural findings (SARSOP's operating point barely moves with cost/prior; belief threshold as dial): invisible. curves_mozilla shows the cluster of blue dots, but nothing says the point.
- Weak points W2, W3, W4, W6: invisible in the figures; the newcomer cannot see the post hoc refit, the unconverged solves, or the symbol alphabet limit.

## Top fixes ranked by cost to a newcomer
1. Define on-figure or in captions (one clause each): SARSOP, SPRT, CUSUM, GLR, B1/B6/B7/B8, static vs onset model, T-codes. Replace B/T codes in labels with plain names.
2. margins_forest: put "right = SARSOP better" as an arrow or text under the x-axis, and use a distinct marker for "loss" vs "post hoc".
3. injection.png: add "favourable by construction: injected step matches the model" in the figure subtitle and use a hatched or grey status marker in key_results for post hoc wins.
4. Overview (b) and curves_mozilla: say in the caption that the grey envelope picks the best of hundreds of settings per point, and that SARSOP has 4.
5. realdata_forest: add the outlined held-out marker to the legend and tag the pre-registered rows.
6. model_diagram: tie the "action" arrow to the whole stage row and remove the floating word.
7. Units: define "outage-minutes per 100 releases" once, in the key_results row, with a worked per-1,000 sentence (e.g. about 60% fewer mild bugs shipped).
