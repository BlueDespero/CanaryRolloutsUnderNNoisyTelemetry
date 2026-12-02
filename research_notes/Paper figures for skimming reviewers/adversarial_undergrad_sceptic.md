# Adversarial undergraduate sceptic: figure-only read of the 10 iter5r figures

Persona: fourth-year undergrad, intro stats + one ML course, one summer as a software engineer (knows deploy and rollback, not canary statistics). Time-limited, looks only at figures, tables and labels. Notes only, no paper prose. Step 1 and 2 were written from the images alone, before CLAIMS.md or strong_points.md were opened. Figures are in /home/user/CanaryRolloutsUnderNNoisyTelemetry/figures/paper/iter5r/.

## Step 1. Glance notes per figure

### overview.png (bars "share of attainable gain" + Mozilla scatter "post hoc")
- (a) Message: the POMDP gets 95% of what is possible; tuned rules get 71-82%.
- (b) Overclaiming/unfairness: "attainable gain" is the authors' own scale (0 = ignore telemetry, 100 = oracle). It makes 95 vs 82 look like a near-win and hides how small the absolute difference may be. Panel (b) is labelled "post hoc" but reads as support; the orange onset-model points (a different model from the blue ones) sit at 58-70% detection with up to 34% noise flagged, and the grey "tuned rules" staircase reaches 68% detection at about 17% noise. The grey curve is higher than all blue SARSOP points at most noise levels. Panel (a) is simulation, panel (b) is real data, and they tell opposite stories side by side with no caption saying so. Also the SARSOP and "9 fixed symbols" bars are two SARSOP variants, so SARSOP gets two shots at the top.
- (c) Cannot decode: "onset model" vs "static model"; what a "noise alert" is; "tuned rules, every setting" (a swept curve, all points shown, or the envelope?). Why the bars have tiny error bars but no sample size.
- Credibility 3, clarity 3.

### key_results.png (summary table)
- (a) Message: SARSOP wins in simulation and wrong-model worlds, ties or trades off on real data, wins on injected slowdowns.
- (b) Best figure for honesty: it says "trade-off" twice and tags "post hoc". But: the one blue "SARSOP better" win on real-ish data is the post hoc injection row, whose detection numbers (57% vs 11%) are the biggest in the table. "Best tuned rule" picks a different rule per row. In the first row the margin (+1.42 min/100) is in outage-minutes; I cannot judge if that is big. "ships 1.9% of mild bugs vs 5.2%" is a 3-point gap on small numbers. "Better in 26 of 28 worlds" sounds strong, but worlds are the authors' own.
- (c) Cannot decode: "min/100", "mild bugs", "belief threshold" (a different method from the POMDP policy in the last row: the row title says SARSOP but it is a threshold on its belief). "Wrong-model worlds" = ?
- Credibility 4, clarity 4.

### injection.png (slowdowns injected into real calm series)
- (a) Message: at +5% and +10% slowdowns the SARSOP belief catches far more than CUSUM or GLR at the same false-alarm rate.
- (b) Looks cherry-picked: the "bug" injected is the same shape the SARSOP model was built to expect (a step), the baselines are generic. The advantage vanishes at +20% (GLR nearly equal) and is small at +2%. The false-alarm rate is "about 10%", which is enormous for real alerting. Legend overlaps the lines. No pre-registration tag in the figure itself, only the subtitle "known slowdowns added".
- (c) Cannot decode: CUSUM, GLR, "best setting" (best on which data? same data?). Whether "best setting" for the baselines was tuned on the same series.
- Credibility 2, clarity 3.

### value_ceiling.png (bars at two drifts)
- (a) Message: SARSOP 95/94%, points table the same, everything else lower; Flagger default 23-29%.
- (b) Same "attainable gain" scale as overview, so it is largely a repeat that makes the result feel replicated. The bad baseline (B1 Flagger default) is included to widen the visual gap; "best tool default" mixes untuned with tuned rows. Two drifts shown, with the "noisy" one apparently chosen as 2x of the measured one.
- (c) Cannot decode: "points table", "drift", "B7", "visible bug".
- Credibility 3, clarity 2.

### margins_forest.png (72 margins)
- (a) Message: SARSOP wins nearly every comparison across 72 settings.
- (b) 72 dots look like 72 independent tests, but they are 36 settings at two drifts, mostly one simulator with knobs changed; the title says "2 worlds post hoc". The single loss (black square, -3.7) is far bigger in magnitude than any win (about +3 max), and "wins" are small, mostly 1-3 min/100. "Best rule, tuned or default" differs per dot. Dots with no visible interval (tiny CIs) suggest very narrow simulation error, which is not the same as being correct about the real world. The y-axis groups ("one knob changed") are confusing.
- (c) Cannot decode: Holm correction, "knob", "drift sweep point", "outage-minutes per 100 releases", how the loss world relates to reality.
- Credibility 3, clarity 2.

### realdata_forest.png (real incidents and alerts, SARSOP minus tuned SPRT)
- (a) Message: on real data the differences are small, often straddling zero; the onset model detects more but flags more noise.
- (b) Honest-looking, but each row has two SARSOP variants and the better-looking one (orange onset) is the post hoc model; "pooled" rows pool T6-T8 chosen after seeing results. T6h held-out is marked only with a black outline, easy to miss. On the right panel, noise flags go up for onset (+9.4 on held-out), a hidden cost if you read only the left. IBM has a blank "no noise class" panel.
- (c) Cannot decode: T6, T6b, T7, T8, T6h, "equal test weights", "q 0.002", "static health".
- Credibility 4, clarity 2.

### curves_mozilla.png (detection vs noise-flag curves)
- (a) Message: GLR on raw values has the best operating curve; SARSOP sits in the middle, with the onset point having a far-right outlier at 34% noise.
- (b) Contradicts the overview headline: the dark GLR diamonds reach 65-68% detection at 14-17% noise, above the blue SARSOP dots (about 42%). This is the unfavourable figure; good that it is included. Wording "every setting" suggests all grid points are shown, which is fair.
- (c) Cannot decode: B6/B8 grid, GLR, "always flag = (100,100)".
- Credibility 4, clarity 3.

### worked_example.png (one real regression, one noise alert)
- (a) Message: onset-model SARSOP rolls back early on the real regression and (wrongly) late on the noise alert; the static model barely reacts; SPRT/CUSUM catch the regression.
- (b) Two hand-picked alerts (cherry-picking by construction, one anecdote per class), although the noise alert shows the onset model failing too, so it is not purely flattering. The static SARSOP (blue) does nothing in either: looks like a method that does not work on real data.
- (c) Cannot decode: P(bad), "evidence sum", why the two lines for SPRT/CUSUM differ in baseline (green at -0.5, grey at 0), x-axis units.
- Credibility 3, clarity 3.

### pareto_simple.png (speed vs harm)
- (a) Message: SARSOP is on or near the frontier of 450 tuned-rule settings.
- (b) Hidden loss: the staircase "best of 450" goes below SARSOP at 34-36 min (lower harm, about 3.5-4.3) and the Kayenta default (orange triangle) has lower harm than SARSOP (about 3.8 vs 4.5). SARSOP is faster but not lower harm at all points. The headline "227 off the plot" means half the comparison set is invisible. The dashed "silent bugs alone" line sits under SARSOP, meaning SARSOP's harm is basically at the floor, but it is unclear. Several callouts overlap.
- (c) Cannot decode: why a wrong rollback counts as a retry, what "silent bugs" are.
- Credibility 3, clarity 2.

### scorecard.png (four-panel dot plot)
- (a) Message: SARSOP is best or tied on all four measures; Flagger default is terrible on bugs shipped (85-93%) and harm.
- (b) The comparison that dominates the picture is against Flagger default (untuned), which stretches the x-axes (0-100) so that SARSOP vs tuned SPRT (about 2-5% mild bugs shipped) looks like zero difference; the useful comparison is squashed. The belief threshold B7 ships a third of mild bugs yet is fastest, an obvious speed-safety trade shown only by this chart. No CI bars on panels 2-4.
- (c) Cannot decode: "mild bug", "outage-minutes".
- Credibility 3, clarity 4.

## Step 2. From glances alone

Three findings I believe:
1. In their own simulator the POMDP policy beats the tuned rules by a small, consistent margin (scorecard, margins forest, value_ceiling agree, with fairly tight intervals).
2. Untuned tool defaults (Flagger) are bad, and tuning matters a lot (scorecard, value_ceiling): the authors did not leave the baselines weak, except in the comparison shown for contrast.
3. On real data there is no clear SARSOP win: the real-data forest and Mozilla curves show a trade-off and a raw-value GLR that is at least as good.

The one I doubt most: the injection figure (57% vs 11% at +5%). It is the biggest number in the whole set, on a test whose "bug" fits the model, and it is the only real-data-ish row where SARSOP is called better; I would not trust it.

## Step 3. Check against CLAIMS.md

Right:
- Real-data evidence is mixed and the limit is the model: CLAIMS S4 and "Not claimed" say exactly that.
- Injection is favourable by construction: CLAIMS E8 says "the injected step matches the onset model's assumption" and that the strict rule gives no clear difference.
- Pooled T6-T8 and the onset variant are post hoc: CLAIMS marks them.
- The margins figure's loss is the post hoc offset world: CLAIMS S3 confirms (-3.66, post hoc).

Wrong or misleading:
- I read the injection row in key_results.png as "SARSOP better, post hoc", which is correct, but the figure does not say that the strict decision rule (D68) fails to call it better (false alarms +0.4 to +0.6 points higher). The figure shows only the flattering half.
- Panel (a) of overview.png and value_ceiling.png: I took 95% vs 82% as a big gap. CLAIMS P puts the real gap at +1.42 outage-min per 100 releases; the "share of attainable gain" scale inflates it visually. The same-scale repeat also made it look like two separate confirmations (it is the same simulation).
- I took the 72 margins as 72 tests. CLAIMS says 28 wrong-model margins are 14 worlds at two drifts, so the real independent count is far lower; nothing in margins_forest.png says so beyond the axis group labels.
- I read the blue "static" SARSOP on worked_example as a broken method. CLAIMS S4/E-series explains it: the observation model misreads real data (symbols), a model limit, not a bug.

Figure that misled me most: overview.png. The left panel (simulation) is bold and blue, the right panel (real data, "post hoc") is small and shows the grey tuned-rule curve above SARSOP, but the joint title does not say simulation wins, real data does not. Second: scorecard.png, because the Flagger-default stretch hides the SARSOP-vs-SPRT difference that is the actual claim.

Was pre-registered vs post hoc visible in figures?
- Partly. Visible: overview (b) title "post hoc", key_results "Status" column (the best), margins_forest title and square marker for post hoc worlds, realdata_forest T6h label "pre-registered" (but only a thin black outline).
- Not visible: value_ceiling, scorecard, pareto_simple, curves_mozilla, injection (no status tag); worked_example. The two simulation drifts are unlabelled as to which calibration is pre-registered (iter5) and which is the post hoc headline (iter5r, D58). In margins_forest, the legend says "drift 0.0344 (measured)" without saying that this value comes from a post hoc refit. Pooled T6-T8 rows in realdata_forest are post hoc but are not marked.
- Net: only one figure (key_results) lets a skimmer separate the two categories without reading text.

## Step 4. Check against strong_points.md

Strengths that would convince me (sceptical undergrad):
- Rank 3, the auditable process (commit ids before runs, registry, status labels). This is the only thing that answers "you picked the analysis after seeing the data", and I can see the idea in key_results. It needs to be in one visible table.
- Rank 1, tuned baselines on a separate seed with common random numbers and Holm; I would believe the simulation win is not an accident of tuning.
- Rank 5 and 6, the reported loss and the failed predictions (T1 latency 2.95 and 4.76 times, T6 first result an artefact, offset+onset +6.2 wrong flags). Admitting these is what makes the rest credible.
- Rank 2, the ablation ladder, because it shows where the gain comes from (QMDP/FIB never ship; belief threshold 71%).
- W1 framed honestly in the "Not claimed" list.

What would still make me doubt:
1. The simulator is the author's model and the only place SARSOP clearly wins; calibration is partly from the same families of data later used for testing, and the headline calibration (iter5r) is post hoc (D58), even if iter5 gives +1.43.
2. +1.42 outage-minutes per 100 releases: I have no sense of whether that matters; the per-1000 table was "not yet wired in" per the notes. A 1.9% vs 5.2% mild-bug ship rate is a few releases.
3. Real data: no test where SARSOP beats the best tuned rule on both detection and false alarms. A raw-value GLR ranks real regressions best (AUC 0.695 vs 0.655). That is the setting the project is meant to serve, so "beats industry heuristics in a credible simulator" is only as credible as the simulator.
4. Many post hoc analyses (D68-D76), no multiplicity correction on real-data verdicts; the abstract-worthy positive ones (injection, belief dial, raw numbers) are post hoc or favourable by construction, and the strong-points note itself says do not lead with them.
5. 111 of 712 cached solves stopped at the time limit; onset 2x solves have 4-5% gaps; the "SARSOP" bar may not be a converged SARSOP.
6. Small real samples (T7: 13 per class; T6 labels from Perfherder alerts; Rust labels from a keyword classifier) and the IBM set of 25 incidents.
7. "Tuned rules" are the author's re-implementations of Flagger/Argo/Kayenta-style logic, not the tools; the CUSUM and SPRT grids (CUSUM 240, SPRT 31, SARSOP 4 settings) mean matched-budget comparisons are in SARSOP's disfavour, which helps, but I cannot verify that from a figure.

## Concrete asks (not prose, a to-do list for the student)
- Put a status tag (pre-registered / planned / post hoc) in every figure panel or legend, including which drift calibration is which.
- Show the SARSOP-vs-tuned-SPRT difference on the scorecard without the Flagger default stretching the axis (or add CIs on panels 2-4).
- Mark the effective number of independent worlds beside "69 of 72".
- On the injection figure, add the false-alarm gap and the strict-rule outcome.
- Define SPRT, CUSUM, GLR, "mild bug", "outage-minutes", "onset" and "static" once on the figure or caption of first appearance.
- Put a one-line simulation-vs-real-data message on overview.png, since the two panels point in opposite directions.
