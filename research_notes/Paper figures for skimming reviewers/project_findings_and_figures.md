# Findings inventory and figure/table design for the canary-POMDP paper

Sources are repository files (no web research was needed). Viewed PNGs: margins_forest, value_ceiling, realdata_forest, curves_mozilla, worked_example, model_diagram, scorecard, pareto_simple, policy_map_row, belief_traces_vs_sprt. NOT viewed: cost_margins, misspec_regret, sweep_margins, information_by_stage, real_false_alarms, pareto, policy_maps, belief_traces_drift_*. Only captions as short factual labels are proposed (course rule D7).

## 1. For each claim in paper/CLAIMS.md, what is the single best representation, and does one exist?

### Takeaway
Seven of the 15 claims already have a fitting exhibit. The gaps: no single "Figure 1" story, no real-data-versus-simulation contrast, no pre-registered versus post hoc marker, and E4-E10 (D76) have no exhibit at all.

### Cited Findings (claim -> best representation -> status)
- P (SARSOP beats every tuned rule; +1.42 +/- 0.10 outage-min/100 over SPRT; 69/72 wins; 95% vs 82% of attainable gain; mild bugs shipped 1.9% vs 5.2%) -> natural-frequency table per 1,000 releases plus one headline number. EXISTS: `paper/tables/per1000.tex`; ladder in `paper/tables/ladder.tex`; source `results/iter5r/stats.md` sections 0, 3.
- S1 (gain from planning over belief) -> ladder bar chart "share of attainable gain". EXISTS: `figures/paper/iter5r/value_ceiling.png` (from `value_ceiling.csv`, `distilled_eval.csv`) and `ladder.tex`. They duplicate each other; keep one.
- S2 (points table loses 0.03 / 0.08) -> already a row in the ladder; no separate exhibit needed. `distilled_eval.csv`.
- S3 (26 of 28 wrong-world wins; one named loss, canary 5.3% slower, -3.66; offset model +2.39) -> forest/dot plot. EXISTS: `margins_forest.png` (`stats_margins.csv`). `misspec_regret.png` and `offset_model.csv` could give a two-row before/after for the one loss (post hoc world; offset-aware model +2.39 +/- 0.07, costs 0.12 with no offset).
- S4 (real data mixed; limit is the observation model) -> two-panel forest of SARSOP minus tuned SPRT: detection and wrong flags. EXISTS: `realdata_forest.png` (`pooled_real_decisions.csv`, `heldout_t6h_{static,onset}_decisions.csv`, `fair_tests_decisions.csv`, `onset_ibm_decisions.csv`). Plus `curves_mozilla.png` (`curves2_mozilla_points.csv`) for the operating-point trade-off, and AUC (`evidence_auc_auc.csv`, `d76_auc_auc.csv`) with no exhibit.
- E1, E2, E10 (onset, offset+onset, finer alphabet on IBM: detected / false alarms per 100 calm windows 10.9/1.60, 12.6/0.70, 11.4/0.74) -> a single small table or strip chart of IBM operating points (detected % vs false alarms/100 calm windows) for SARSOP variants and best rule (7.4/0.46). NO EXHIBIT. Files: `ibm_incidents_summary.csv`, `onset_ibm_summary.csv`, `offset_onset_summary.csv`, `d76_ibm_summary.csv`.
- E3, E7 (cost/prior is not a dial; belief threshold is) -> add SARSOP price-sweep points and dial curve to `curves_mozilla` (the 41-44% / 9-12% cluster is already visible there as the blue dots). Files: `curves2_mozilla_points.csv`, `d76_price_mozilla.csv` (columns policy, cost, label, flagged_after, false_alarm; aggregate per cost), `d76_dial_mozilla_points.csv` (policy, family, detected, wrong), `d76_dial_mozilla_decisions.csv`.
- E4 (raw numbers help in simulation; 1.9% -> 0.8% mild shipped; -0.19 +/- 0.02) -> one extra row in the ladder; `d76_sim.csv` (filter, mild_shipped, harm_minutes_per_100, minus_symbols_min_per_100, se_min_per_100). Do not give it a figure.
- E5, E6 (raw numbers on real data: AUC up, noise flags down pooled, not on T6h) -> a small dot plot of AUC per scoring rule with intervals, pooled and T6h; `d76_auc_auc.csv` (score, auc, auc_lo, auc_hi, test) and `d76_auc_contrasts.csv`. NO EXHIBIT. Appendix.
- E8 (injected slowdowns: 5% slowdown detected 57.2% vs CUSUM 10.6%, GLR 11.4% at 10% false alarms) -> detection-versus-slowdown-size lines at a fixed false-alarm budget; `d76_inject_selected.csv` (method, detected_0 ... detected_0.2 at false_alarm_share ~0.10) and `d76_inject_contrasts.csv`. NO EXHIBIT. Best single "where SARSOP's model wins" figure, but label as injected/post hoc and the step matches the model's assumption.
- E9 (offset+onset not a general fix; Mozilla wrong flags +6.2 [2.8, 9.7]) -> a row/marker in the IBM-vs-Mozilla contrast panel (section 4 below), `d76_pooled_decisions.csv`.
- Not-claimed items -> a one-line "scope" box, not a figure.

### Inferences
- The simulation story (P, S1-S3) is well covered; the real-data story (S4, E1-E10) has far more results than exhibits and is where a skimmer is most likely to get the verdict wrong.
- Reasonable to show E4-E10 as one appendix table (variant x [detection, wrong flags/false alarms, AUC], status column) rather than separate figures.

### Gaps
- Did not open the CSVs fully; exact column names beyond those listed above must be checked before building.

## 2. Assessment of existing figures and tables

### Takeaway
Highest information density: `margins_forest.png`, `realdata_forest.png`, `per1000.tex` / `ladder.tex`. Lowest: `pareto_simple.png`, `policy_map_row.png`, `belief_traces_vs_sprt.png`. `model_diagram.png` is a good orienting figure but too busy for Figure 1.

### Cited Findings (what a skimmer takes in 10 s; risks)
- `margins_forest.png` (title "69 of 72 margins favour SARSOP, 2 ties, 1 loss"): takeaway = nearly all dots right of zero. Risks: (a) the x-axis label says "SARSOP minus the best rule" but positive means SARSOP wins; the name "minus" reads as SARSOP worse, need "advantage of SARSOP" or an arrow "SARSOP better ->". (b) 72 dots are unlabelled: a skimmer cannot see which are the headline; only blue/orange are drift. (c) the single loss is a black square at -3.7 far left and gets more visual weight than 69 wins; it is the post hoc world (honest, but say what it is on the plot: label the point "canary 5.3% slower (post hoc)"). (d) the legend sits far below with six entries and 0.5 of the height is whitespace. (e) "tie" hollow marker is OK. (f) Evidence is tiny dots; font small at one-column width. Keep, but add direct labels and the headline row.
- `value_ceiling.png`: takeaway in 3 s: SARSOP bars longest (95%), rules ~82%, default tool 29%. Strong. Risks: "share of attainable gain" needs a plain label ("how close to a perfect-information oracle"); two bars per row (two drifts) double the clutter and the 0.0688 drift adds little; error bars are barely visible; B7 abbreviation; the dashed "100% = an oracle told about every visible bug" label collides with the top bar. Duplicates `ladder.tex`: keep either (preferred: figure with the table moved to appendix, or table with numbers in the figure as text).
- `scorecard.png` (already replaced by per1000): four panels, 6 rows x 2 drifts. Fine in appendix. Misread risk: panel 2 x-range 0-100 compresses SARSOP vs SPRT (1.9 vs 5.2) into the same spot; fix by plotting on 0-10 and clipping defaults.
- `per1000.tex` / `ladder.tex`: practitioner units, good. RISK found: `per1000.tex` column "Outage-min" is per 1,000 releases and is harm only (SPRT 48 vs SARSOP 46, a gap of 2 per 1,000 = 0.2 per 100), whereas claim P's +1.42 outage-min/100 is the full reward-based margin (including waiting and wrong rollbacks). A skimmer who compares 48 vs 46 with "+1.42" will see a mismatch. Either rename the column "harm only" or add a column "total cost (outage-equivalent min)" from `stats_ladder.csv`. Also "Mild bugs shipped" in per1000 (SPRT 1.3, SARSOP 0.5) is per 1,000 releases, while ladder/claims use per cent of mild bugs (5.2% vs 1.9%): same data, two denominators; state the denominator in the header. The per1000 table omits SARSOP's win in "min to ship" over CUSUM/SPRT (26 vs 31/33) being the biggest relative gap; bold best per column.
- `ladder.tex`: columns "share of gain" x two drifts and "behind SARSOP" x two drifts is 8 numeric columns; collapse to the 0.0344 drift in main text, move 0.0688 to appendix. "never ships" for QMDP/FIB is a good plain label.
- Possible reviewer question: stats.md section 3 shows Argo static ships only 0.7% of mild bugs (lower than SARSOP 1.9%) yet it is not in any figure; it must cost on healthy rolled back (0.5%) or time. Show Argo in the per1000 table or add a footnote, otherwise "beats every tuned rule" looks cherry-picked on the shipped-bug axis.
- `realdata_forest.png`: takeaway: orange squares right of zero for detection (more detected) but also right of zero for noise on the right panel (more wrong flags); blue circles hug zero. Risks: (a) right panel title "Fewer wrong flags is better (left)" while left panel says "More detection is better", with the same coloured dots, so a skimmer reads a right shift on the right panel as good; fix by flipping the sign of the right panel ("wrong flags avoided") or colouring the bad half; (b) 8 rows x 2 variants x 2 panels = 32 intervals, many crossing 0 => the "no clear difference" verdict is visible but not stated; add a verdict column/glyph; (c) pre-registered row (T6h) is distinguished only by a black marker outline; (d) pooled rows (case-weighted and equal weights) are shown as peers of single tests; (e) "q 0.002" in legend is jargon; (f) detection panel has +40 range while the wrong-flag panel -23 to +14: different scales encourage unfair comparison. Good: n real/noise in the row labels.
- `curves_mozilla.png`: takeaway: GLR cloud (grey diamonds) reaches 65-68% at 12-17% noise, above SARSOP's blue (about 42%) and the orange onset staircase (58%) only at much higher noise; orange stair extends to 70% at 33% noise. Strong for S4/E3/E7. Risks: abbreviation SPRT/B6 and "B8 grid"; markers for rule grids are tiny and overlap; "never flag" and the 5/10/15% labels collide with the axis bottom; "every setting" legend entry is subtle. Add the dial curve (E7) as a line and a vertical line at 10%.
- `worked_example.png`: 6 panels, 2 columns, one real regression and one noise alert. Takeaway: onset model alarms in 1.75 h for the real regression, but also alarms on the noise alert (rollback x at ~35); SPRT/CUSUM do not. Risk: a skimmer sees the onset model "winning" on the left and may not notice the noise-alert false alarm on the right; the P(bad) panel is not on the same y-scale; "evidence sum" and "latency shift (z)" are jargon. Mozilla alert numbers in titles are fine. Good for an intro; cases post hoc, say how chosen.
- `model_diagram.png`: clear 3-row structure (stages, window, belief, policy) with colours blue/orange/green. Risks: text is large but the right half is crowded; "action" arrow is a curved black line crossing the stage row; the "read here: ..." captions in grey are 4 lines of small type. The bottom row is the best content (it shows where each baseline reads the data): preserve; consider dropping the hidden-state sentence (move to caption).
- `pareto_simple.png`: takeaway is hard in 10 s: SARSOP blue dot cluster and a staircase of grey points; annotations (Kayenta triangle with harm 3.8 below SARSOP) can read as "a rule beats SARSOP on harm". It also uses a different unit (harm only) from the headline. Already cut (D75); keep cut or appendix. 
- `policy_map_row.png`: five simplex triangles with progress/hold/rollback regions. Pretty, informative about how the policy behaves per stage (stage 1 progress most, stage 50 mostly hold), but the triangle reading needs training, and a skimmer takes nothing quantitative. Appendix or cut (already first to cut).
- `belief_traces_vs_sprt.png`: left/right titles overlap each other (rendering bug: "median of these 20:" runs into the right panel title). Takeaway: SARSOP's P(bad) rises faster for a mild bug (decision median 20 min vs 40 min). The two panels use different x ranges; tick-bars at bottom are small. Could be a strong appendix figure for "decides earlier" but fix titles first. Candidate for replacement by a median-time bar pair or the `per1000` "min to ship" column.
- `cost_margins`, `sweep_margins`, `misspec_regret`, `information_by_stage`, `real_false_alarms`: not inspected; they appear to be components of the forest (S3, price sweep) and should be appendix.

### Inferences
- Cut or move to appendix: scorecard, pareto_simple, policy_map_row (or policy_maps), belief_traces_*, cost/sweep margins, information_by_stage, model.tex (if space), compute.tex.
- Keep in main text at ~6 pages: model_diagram (shrunk or in appendix if "Figure 1" below takes its place), per1000 table, ladder (one form), margins_forest, realdata table or forest (one of them; they carry the same T2/T6h/pooled numbers), curves_mozilla, worked_example.

### Gaps
- Fonts/sizes were judged from rendered PNG widths, not from the compiled PDF at column width.

## 3. Proposals

### Takeaway
Proposed Figure 1: a two-panel "simulation vs real data" contrast; a key-results box with natural frequencies; a ladder; and consistent visual language.

### Proposed "Figure 1" (whole story at a glance), two panels, full width
- Left panel "In the calibrated simulator" (claims P, S1): horizontal bars, one per policy, x = share of attainable gain (0-100%), rows = belief threshold 71, CUSUM 82, SPRT 82, SARSOP default symbols 91, SARSOP tuned 95; annotate the number of 72 margins won (69/72) and "mild bugs shipped 5.2% -> 1.9%". Data: `stats_ladder.csv` (columns from stats.md section 0: policy step, share of attainable gain) and `stats_margins.csv`. Use only the headline drift 0.0344.
- Right panel "On real data" (S4): the Mozilla operating-point plot reduced to four marks: tuned SPRT, SARSOP static, SARSOP onset, GLR (the grey best-within-budget), x = noise alerts flagged %, y = real regressions flagged %; use `curves2_mozilla_points.csv` and `curves2_mozilla_decisions.csv` ("matched budget"). Right panel makes the honest point: the margin shrinks to ties and the GLR on raw values is best.
- Purpose: left shows "planning beats rules in the simulator", right shows "mixed on real data". One caption line each.
- Alternative: reuse `model_diagram.png` as Figure 1 for the method and put the contrast figure in section 6.

### Results-at-a-glance table ("key results box"), natural frequencies, 4 rows x 4 columns
Rows (status in last column using the claims statuses): 
1. Simulation, per 1,000 releases: SARSOP vs tuned SPRT: healthy rolled back 0.0 vs 1.9; mild bugs shipped 0.5 vs 1.3; minutes to ship 26 vs 33 (from `per1000.tex`; for harm use "outage-equivalent min per 100 = +1.42 +/- 0.10").
2. Wrong-model worlds: 26 of 28 wins; 1 loss (post hoc), 1 inconclusive tie (`misspec_table.csv`, `stats.md` section 1-2).
3. Real data, held out (T6h, pre-registered): per 100 real regressions SARSOP flags +12.5 [2.3, 22.7] more than tuned SPRT (static), +1.0 [-4.4, 6.4] more noise cases; onset +19.3 and +9.4 (`heldout_t6h_{static,onset}_decisions.csv`). Verdict column: "no clear difference" per the D68 rule.
4. IBM incidents (T2): detected 8.0% vs 7.4%; false alarms/100 calm windows 1.35 vs 0.46 (`ibm_incidents_summary.csv`).
Columns: setting | SARSOP | best tuned rule | difference [95% interval] | status (Pre-registered / Post hoc). Replace "no clear difference" repetition with one glyph (equals sign) and shaded cells.

### Ladder, one exhibit
Use `value_ceiling.png` (bars) for the main text and `ladder.tex` in the appendix. Show only drift 0.0344 as bars; draw 0.0688 as a thin tick. Add one extra row from `d76_sim.csv` (SARSOP with raw numbers, 0.8% mild shipped) marked post hoc, or leave to appendix.

### Real-data contrast panel (simulation vs real)
Paired dot plot, 3 rows: "Simulation (headline)", "Real: IBM", "Real: Mozilla held-out". For each, plot SARSOP minus best tuned rule on one axis in percentage points of detection at same false-alarm budget, or the paired intervals already computed. Needs: simulation margin converted to a comparable unit; in practice show "mild bugs shipped" (1.9 vs 5.2) vs "regressions detected" (+12.5 [2.3, 22.7]) as separate small panels rather than a common axis. Risk of a unit mismatch; prefer the Figure 1 layout above.

### Redesigns
- `margins_forest`: rank by effect size and label families directly; put the headline (+1.42) as the first row with a larger marker; make post hoc points hollow squares across all charts; legend moved inside as direct labels; x label "SARSOP advantage (outage-min per 100 releases)" with arrows "SARSOP worse | SARSOP better". Data `stats_margins.csv`.
- `realdata_forest`: flip the right panel to "noise cases NOT flagged" or mark "better" side with an arrow in each panel; add a column of verdict glyphs; replace "q 0.002" by "onset model"; mark pre-registered rows with filled diamonds (convention below).
- `curves_mozilla`: add dial curve (`d76_dial_mozilla_points.csv`) and price-sweep cluster; draw a 10% noise vertical line; relabel B6/B8 to SPRT/CUSUM.
- Injected slowdowns (E8): new small figure from `d76_inject_selected.csv`: x = slowdown size (0, 2, 5, 10, 20%), y = detected share at 10% false alarms; lines: offset+onset belief, CUSUM, GLR; caption label "injected, post hoc". Appendix, or main text if space allows since it is SARSOP's best real-data-based result (+46 points at 5%).
- IBM strip (E1, E2, E10): small table: variant | detected % | false alarms per 100 calm windows | rules it beats (of 9/10). Sources in section 1.
- Fix `belief_traces_vs_sprt` title overlap and unify axes before any use.

### Consistent visual language (proposal)
- Colour: SARSOP in one blue family (dark blue = tuned SARSOP, light blue = SARSOP variants such as default symbols/static); tuned rules in grey or one muted green (SPRT green, CUSUM grey dashed, GLR dark grey diamonds), current figures already use blue and orange for SARSOP static and onset and for drift, so orange is overloaded (drift in forest/scorecard/ladder, onset model in real-data figures). Use orange only for one meaning; encode drift with marker fill (filled 0.0344, hollow 0.0688) or show only the headline drift.
- Marker shape: filled = pre-registered; hollow or diamond = post hoc; square for onset variants (current convention). Print the legend once in the caption.
- Plain labels: SPRT "evidence-sum test (SPRT)", CUSUM, GLR "raw-value change detector (GLR)", B7 "belief threshold", drop B0-B8 in figures, "drift 0.0344 (measured)" as "measured noise"; replace "outage-min / 100" consistently, and say "per 100 releases" in all axis labels.
- Sign convention: positive always means SARSOP better, with a small arrow label.
- Verdict wording: use one fixed set (win / tie / loss; or "no clear difference"), and place the verdict as text in the figure.
- Pre-registered vs post hoc: add a grey "post hoc" tag in row labels or a hatch band; claims table already gives the status per claim so reuse it as column.

### Inferences
- Do not rely on colour alone (blue/orange are fine for colour-blind readers, but marker fill adds redundancy).
- With about 6 pages and about 2 pages of floats, a feasible float set: Figure 1 (full-width contrast, doubles as the overview), per1000 table (with key results), ladder (merge into Figure 1's left panel or the table), margins_forest, realdata_forest or realdata table (not both), curves_mozilla, worked_example. Everything else in an appendix if the staff allow it (staff question 6 in the skeleton).

### Gaps
- Whether appendices count toward 6 pages is unresolved (staff question 6).
- Not verified: that `stats_margins.csv` and `stats_ladder.csv` carry exactly the columns mentioned; verify against `scripts/make_figures.py` / `scripts/paper_tables.py` before building.
