# Adversarial reading: PhD statistician (change-point, online experimentation) with SRE background

Role-play notes for the student. Critique and redesign ideas only, no paper prose (course rule D7). Figures read first, files after. Figure folder: figures/paper/iter5r/.

## Part 1. Figure-by-figure (read blind)

### overview.png (a: share of attainable gain bars; b: Mozilla ROC-style scatter, "post hoc")
- (a) Message: SARSOP gets 95% of the attainable gain, tuned SPRT/CUSUM 82%, belief threshold 71%.
- (b) Message: on real Mozilla alerts SARSOP points sit in the middle of the tuned-rule cloud, and the onset model buys detection by raising noise flags.
- Issues:
  - (a) "Share of attainable gain" is a ratio whose denominator is the oracle told about every visible bug. It is computed inside the very model SARSOP was solved for, so 95% is partly "agrees with its own generative model". Silent bugs are excluded from the ceiling. Percent shares hide the absolute gap (about 1.4 outage-min/100) and make 13 points look big. SPRT and CUSUM both 82% to the digit looks suspicious or coincidental; say so.
  - (a) Interval type is unstated (tiny whiskers; Monte Carlo SE only, not calibration uncertainty). With CRN and many episodes any positive gap is "significant"; the SE says nothing about the simulator being right.
  - (b) The grey staircase is the upper envelope of ~450 settings scored on the same labelled data it is drawn on: selection on test. It flatters the baselines (conservative for SARSOP) but it also means the grey line is not a deployable policy. SARSOP points are single pre-fixed points. Reader cannot tell which side of the frontier is "better" without matched operating points. The onset square at (33.6, 70) is an unlabelled outlier.
  - (b) Panel (a) and (b) use different definitions of "false alarm" (healthy release rolled back vs triaged-invalid alert flagged). One overview figure invites reading them as the same quantity.
  - Mixed models: panel (a) is the static model; panel (b) shows two models (static and onset) with no label saying which one panel (a)'s 95% belongs to.
- Baselines: look fairly tuned in (a) (SPRT, CUSUM grids, tuned on a separate seed). In (b) the real baseline that matters, GLR on raw values, is only drawn as the grey envelope and is better than onset SARSOP at 11-15% noise.
- Redesign: split into two figures, or put the matched-operating-point comparison in (b): fix noise-flag budget at 10% and 15% and show detection with bootstrap intervals for each method, selected on a disjoint split. In (a), show absolute outage-min/100 with a numeric axis and the oracle and never-ship as reference lines; keep the % only as a secondary label.

### key_results.png (table)
- Message: SARSOP wins in simulation and wrong-model worlds; real data are "trade-off"; injection is a post hoc win.
- Issues:
  - Which SARSOP is in each row? Row 1 static symbols; row 3 onset model (the 48%/29% only reconciles with +19.3/+9.4 against SPRT 28%/19% if it is onset); row 4 static (8.0%/1.35); row 5 offset+onset belief threshold, not a policy. "SARSOP" in the column header hides four different models and one non-SARSOP decision rule.
  - "False alarm" means four things: healthy releases rolled back (row 1-2), triaged-invalid alerts flagged (row 3), false alarms per 100 calm windows (row 4), calm series with any alarm before the injected step (row 5). Not comparable down the column.
  - Row 2 "better in 1 (a slow healthy canary)" is the post hoc world that was the biggest loss (-3.66); summarising it as "26 of 28, 1 tie, 1 rule wins" is accurate but hides that the loss is large and that the 28 worlds are model-neighbours that the authors generated (all shifted versions of the same generative family).
  - "Verdict" colour makes only SARSOP wins blue; row 4 "trade-off" 8.0% vs 7.4% detection with 3x the false alarms (1.35 vs 0.46) is really "SARSOP worse at matched budget" and should not be labelled neutral.
  - No intervals for rows 3-5; row 4 is 25 incidents (heavily clustered, 7 data centres), so detection 8.0 vs 7.4 is noise.
  - Row 5 is post hoc and the injected step is the onset model's own assumption (CLAIMS E8 says so; the table does not).
- Redesign: one column per definition ("what counts as a false alarm") plus an n and interval column; split the table into "same world as the model" and "real data" bands; label model variant in the SARSOP column; put the post hoc/pre-registered status as a visible tag, and put row 5 under a "by-construction" heading.

### injection.png (detection vs injected slowdown, 3 methods at ~10% false alarms)
- Message: a threshold on SARSOP's (offset+onset) belief detects 57% of 5% slowdowns vs about 11% for CUSUM and GLR.
- Issues:
  - Injection matches the onset model's assumptions (a step at a random time, relative size known in advance via its prior). A tuned CUSUM/GLR is not told the size; the detector designed for the step is told to expect steps. Favours the onset model by construction (CLAIMS E8 says so, the legend does not).
  - Operating point selection: thresholds picked to hit ~10% on the same 537 series where detection is scored (selection on test), and the 10% budget was unattainable for the SPRT grid (lowest 11.7%) so the budget was loosened after seeing results (findings sec 11 #4). The three methods are at 9.9, 9.5, 9.3%, not identical, and the strict D68 rule calls the 5% row "no clear difference" because false alarms of the winner are above.
  - CUSUM and GLR at +2%, +5% sit on the same value (about 5-11%) and only separate at +10%; that looks like "the best setting at the budget is chosen once, not per effect size". A per-size ROC or a CUSUM with its reference value set for 5% would be the fair comparison. A CUSUM tuned for large shifts is a known strawman at small shifts.
  - False alarms are "series with one or more alarm before the step" (median 24 pushes), detection is "alarm at any time after the step in a median ~21 remaining pushes": different exposure windows; no detection delay shown, and a late detection counts the same as an immediate one (SRE cares about time to detect).
  - "Calm" series are the pre-change stretch of series that later got a Mozilla alert; selection by existing alerting; autocorrelation of series from the same suite makes 537 cases fewer effective cases (cluster bootstrap by suite not mentioned).
  - Shaded bands unlabelled (Monte Carlo over the random start? bootstrap over series?).
- Baselines fairly tuned? Not evidently (see above). SPRT absent from the plot even though it is the headline baseline elsewhere.
- Redesign: show full ROC at +5% (detection vs false-alarm share) for all methods including SPRT, with thresholds chosen on half the series and scored on the other half; add a median detection-delay panel; add a control injection that is not a step (ramp, spike, gradual) where the onset model's assumption is wrong.

### margins_forest.png (72 margins, SARSOP minus best rule, outage-min/100)
- Message: 69 of 72 margins favour SARSOP, 67 survive Holm; one big loss in a post hoc world.
- Issues:
  - Not 72 independent tests: "one knob" scenarios, price sweeps and wrong-model worlds are neighbours of the same simulator and the same two drifts; Holm is valid but correlated margins make "69 of 72" sound like replication. The effective number of independent conditions is small.
  - Intervals are Monte Carlo (paired, CRN) so tiny; they say the simulator difference is not noise, not that it generalises. Calibration uncertainty (drift refit, base rates) is outside the intervals.
  - "Best rule, tuned or default": best is chosen per row on the evaluation seed, a max over rules. That biases against SARSOP (good) but the comparator changes along the axis, so a row is not a fixed baseline; readers cannot see which rule won.
  - Order within each panel is by effect size, which hides scenario identity; dots are hard to map back to the worlds.
  - The loss (-3.66, interval -4.6 to -2.7) is drawn once and is three to four times larger in magnitude than any win in "wrong model"; the title's "1 loss" understates asymmetry. It is also a post hoc world (the studied failure was found after the fact) and the offset fix later "removes" it (+2.39) on the same world it was designed from: fitted to the failure.
  - The units: x-axis is "outage-minutes per 100 releases", but the Pareto figure shows SARSOP and the best tuned setting within roughly 0.2 harm-minutes at equal speed. Check whether +1.42 is a reward in outage-minute equivalents (harm plus delay plus false-rollback costs, which depend on prices) rather than literal harm.
- Redesign: label rows by condition (small multiples, or a table in the appendix), show the rule that won, add a cluster-aware summary (e.g. median margin with bootstrap over conditions) and a second panel in raw harm and minutes-to-ship separately.

### realdata_forest.png (real tests, SARSOP minus tuned SPRT, percentage points)
- Message: static SARSOP is indistinguishable from the tuned SPRT on real data; onset SARSOP detects more but flags more noise.
- Issues:
  - Comparator choice: only the tuned SPRT. curves_mozilla shows a GLR on raw values reaching 62-68% detection at 11-14% noise, above onset SARSOP (58-70% at 14-34% noise). SPRT is the weakest tuned comparator; against the GLR the picture is worse for SARSOP. Pick the comparator that is hardest to beat.
  - Differences at unmatched operating points: both axes move at once (T6h: +19.3 detection, +9.4 wrong flags). That can be pure movement along a common ROC; not evidence of a better detector. Two panels cannot be read jointly.
  - Multiplicity: 8 rows by 2 channels by 2 models, 95% intervals unadjusted; T6 and T6b are both Mozilla and nearly overlapping populations; "pooled case-weighted" and "equal test weights" are post hoc analytic choices that flip some intervals.
  - Resampling unit: alerts are clustered by suite/platform/push; the bootstrap unit is unclear (IBM says clustered by incident, others per alert).
  - Label noise: "noise" = triaged invalid, "real" = backed out/fixed; sheriff labels are an imperfect ground truth, and an alert already passed Mozilla's own detector, so the data are conditioned on a prior detection (selection on an existing alert).
  - IBM is shown without a noise class and "not pooled" which is honest, but it has 25 incidents; interval spans zero both ways.
  - T7 interval ends at exactly 0 (n=13+13); a degenerate bootstrap, not a finding.
  - Only the held-out T6h row has a black outline; the pre-registered/held-out nature should be the first thing a skimmer sees, not an outline.
- Redesign: report AUC and detection at fixed 10%/15% noise budget with the GLR as comparator, give a cluster bootstrap by suite, mark the pre-registered rows with a distinct panel, and show one Holm-adjusted line. Drop the pooled "equal test weights" row or move to appendix.

### curves_mozilla.png (every setting, T6+T6b)
- Message: SARSOP's operating points are not on a different curve from tuned rules; GLR on raw values sets the frontier; onset is an extreme point.
- Issues:
  - All baseline settings plotted and scored on the same data they are scored on: the grey staircase is an optimistic oracle frontier (good for fairness to baselines, but not a deployable comparison).
  - This is the most honest figure but the weakest argument for the paper; consider whether it lives in the main text with the forest, where the GLR is not shown.
  - SARSOP static points cluster at 42-44% / 9-12% (price sweep shows this barely moves), so the policy effectively has no operating dial; that is a practical negative for an SRE who needs a threshold.
  - The "never flag" cross and "always flag (100,100)" are good reference anchors.
  - No uncertainty on any point; with 77+38 real alerts, a single point has roughly +/-9 points of sampling noise on detection.
- Redesign: add bootstrap ellipses for the SARSOP points and the best-frontier points; show a cross-fit (settings chosen on half, evaluated on the other) so the grey line is out-of-sample.

### value_ceiling.png (ladder of methods, two drifts)
- Message: planning over the belief matters; tuned SPRT/CUSUM 82%, belief threshold 71%, SARSOP 95%; tool defaults 29%/23%.
- Issues:
  - Same as overview (a): in-model ceiling, in-model evaluation. A ladder inside the generating model shows SARSOP is a good solver for that model, which was never in doubt.
  - "Best tool default (B1 Flagger)" at 29% is a strawman only if shown without the tuned versions; here it is shown with them, fine. But Flagger's defaults are not designed for the 1% first step with 1-minute windows; an SRE would point out production users tune thresholds, so tuned bars are the fair comparison.
  - "SARSOP as a points table" and "fixed 9 symbols" mix model-class choices with solver choices; the alphabet was chosen among 5 on tuning seed (selection) while baselines keep the default alphabet (B1, Kayenta refuse others). That asymmetry (SARSOP gets 5 candidate alphabets, rules get one) is a hidden extra degree of freedom for SARSOP.
  - Two drifts shown as paired bars; the second (0.0688) is a stress case, not an independent replication.
- Redesign: show absolute outage-min/100 with the oracle and "always hold" anchors, mark the alphabet-selection step, and give the baselines the same "choose among several feature alphabets" budget (e.g. tuned window length, aggregated statistic).

### worked_example.png (two real alerts, traces for static, onset, SPRT, CUSUM)
- Message: onset SARSOP rolls back a real regression quickly, static SARSOP is slow, SPRT and CUSUM roll back about as fast; on a noise alert onset rolls back wrongly after ~35 pushes.
- Issues:
  - n = 1 per column, selection of the two alerts unstated (random, or shown because they illustrate?). The real regression is a clean step visible by eye; the noise alert has no clear cause. Anecdote, not evidence.
  - The figure actually shows that CUSUM and SPRT roll back at about the same push as the onset model (about 6-10) while static SARSOP is much slower (still 0.75 at push 27): this does not support the title it implies. A skimmer sees SARSOP static as the weak method.
  - SPRT sum floor (-0.5) and CUSUM floor (0) are drawn with different baselines in one panel; the thresholds (dotted) are close to each other; fine but confusing.
  - x-axis in pushes, not minutes; detection delay in pushes is not comparable to the simulation's minutes.
- Redesign: show a pre-chosen sample (first N alerts by id) or all alerts as a delay CDF; keep one illustrative example in an appendix, flagged as illustrative.

### pareto_simple.png (harm vs minutes-to-healthy-ship, 450 rule settings)
- Message: SARSOP sits on or just inside the speed-harm frontier of 450 rule settings; no tuned rule is both faster and less harmful.
- Issues:
  - Matched operating points done right, but the frontier is the lower envelope of 450 settings on the evaluation data, and SARSOP sits at about the same place (harm about 4.5-4.7 at 25-27 min vs frontier about 4.7 at 26.6). The distance is about 0.2 harm-minutes, not +1.42. If +1.42 is in a mixed-cost currency, the paper must say so (see forest note). A statistician will compute the distance on this plot and compare with the headline.
  - The dashed line "silent bugs alone (no monitor sees them)" is labelled as a harm floor, yet Kayenta default (3.8) and one frontier point (3.55) are below it. A rule that rolls back 19% of healthy releases also rolls back silent bugs by chance. So the floor is not a floor, and low harm can be bought with false rollbacks; the x-axis only counts a wrong rollback as a retry (D49).
  - The blue SARSOP cloud is several cost settings; the figure does not say what varies (prices?). If SARSOP's policy changes with prices but the rules are scored at the same prices, fine; say so.
  - 227 of 450 settings off the plot and five tool defaults off the top: omitted points shown only in text; a skimmer sees a clean frontier and does not know that.
  - Harm-minutes and minutes-to-ship both depend on the simulator's parametric drift; two-axis claim without intervals.
- Redesign: add error crosses for SARSOP and for the nearest frontier point, annotate the harm gap numerically (for example "0.2 outage-min/100 less harm at equal speed"), replace the "floor" line, and give the false-rollback rate as marker size or colour.

## Part 2. From glances alone

- The one finding a practitioner should take away: in a simulator built from public production data, a policy that plans over its belief (and not just filters) ships fewer mild bugs than every tuned threshold rule at similar speed; the gain is mostly from lookahead plus a sensible observation alphabet, and a tuned SPRT/CUSUM gets most (82%) of the benefit with far less machinery.
- The one not supported: any claim that SARSOP "beats" tuned rules on real telemetry. Real-data panels show trade-offs at unmatched operating points; against the GLR comparator they look worse; the injection win is post hoc, tuned on the test series, and uses the onset model's own assumption.

## Part 3. Checks against the files

Read: paper/CLAIMS.md, results/iter5r_findings.md section 11.

Where figures and files agree (good):
- Forest and key_results numbers match CLAIMS rows P, S3, S4 (69/72, 67 Holm, 26 of 28, +19.3 / +9.4, 5% injection 57.2 vs 10.6/11.4). Status labels: key_results.png labels the first four rows "pre-registered" and injection "post hoc", consistent with CLAIMS.

Where figures hide or disagree with the files:
1. Injection (CLAIMS E8, findings sec 11 #4): the file says the injected step matches the onset model's assumption "so this test favours it by construction"; injection.png and the key_results row do not. The pre-registered 10% budget was infeasible (SPRT floor 11.7%; five of six dials bottom out at 12-19%), 15%/20% budgets were added after the result was seen, and the figure shows only the 10% panel where the SARSOP threshold was chosen to meet it. Detection at 5%: 57.2% vs 10.6%/11.4%; strict D68 rule calls it "no clear difference" because the false-alarm point estimate is higher, which the figure omits. The injected raw-filter variant adds 3-8 points of false alarms on calm series (E6): the shown method is the symbol offset+onset, not the raw ones.
2. Pooled real tests: in the file the only SARSOP variant "better" than tuned SPRT/CUSUM on pooled T6-T8 is static raw (post hoc), and it does not replicate on T6h (no noise saving; detection -6.8). The forest shows only symbol variants; fine, but readers should know which variants were tried (garden of forking paths: ~7 filter variants x pooled/held-out x two drifts).
3. Dial (E7): the "usable dial" claim holds for static only, below 10% wrong flags, and on T6h "no dial setting works"; on IBM the dial does not help. curves_mozilla and the overview (b) show points at the dial's best setting and the grey envelope chosen on the same data, so the dial's advantage (+11.3 over GLR at 10%, interval [+3.5, +19.1]) uses settings chosen on all cases; cross-fitting keeps only some verdicts and with wide intervals.
4. Offset+onset (E9): +6.2 [+2.8, +9.7] wrong flags on Mozilla vs onset. Not visible in any figure; only the IBM benefit is cited elsewhere (E2).
5. Pareto vs forest unit: "outage-min/100" in the forest versus harm-min in the Pareto: the files describe both as outage-minute equivalents (CLAIMS note), but a skimmer will read +1.42 as literal harm; Pareto shows a much smaller harm gap at equal speed. This disagreement should be reconciled in the caption.
6. The key_results row 4 ("trade-off") vs CLAIMS S4: IBM SARSOP detects 8.0% with 1.35 false alarms per 100 calm windows vs best rule 7.4% / 0.46; CLAIMS labels it "mixed"; figure colours it neutral. At matched false-alarm budget this is a loss for SARSOP.
7. CLAIMS "Not claimed" explicitly says no real test shows SARSOP better on both axes; the key_results table, with blue "SARSOP belief better" in its last row, will read as the opposite to a skimmer.
8. Solve quality (findings sec 11, "Solves"): the latency-only fine solves hit the backstop with gaps 3.2-8.8%, offset+onset in the latency view 3.9% (15.5% at 2x drift, not interpreted). Any figure using those policies (overview (b) onset/offset variants, injection) rests on unconverged solves; plots show no gap annotation.
9. Matched claim in key_results row 2 "better in 26 of 28" counts wrong-model worlds chosen by the author in a pre-registered list, but includes two post hoc worlds (forest says so, the table row does not distinguish).

## Part 4. Review of research_notes/Paper figures for skimming reviewers/strong_points.md

Strengths that would convince a statistician or SRE:
- Auditability (rank 3): pre-registration with commit ids, an analysis registry, claims labelled by status, iter5 kept as a robustness check beside the post hoc iter5r headline (the headline moved 1.43 to 1.42), plus a Holm count and a SHA-256 manifest of solved policies. This is rare and is the best credibility asset.
- Baselines tuned on a separate seed with CRN and reporting on another seed; tuning-seed sensitivity (+1.42 to +1.94 over seeds 1001, 3101, 4201, 5301); tuned CUSUM added in response to an expected reviewer question.
- Honest negative real-data results and named, explained failures (steady 5.3% slow canary, T6's first result, T1 latency misses, offset+onset on Mozilla).
- Ablation ladder: showing that a belief threshold without lookahead is 71% is a useful mechanistic point, and the QMDP/FIB failure (over-holding) is a real insight for practitioners.

Overstated:
- "Simulation win controlled for multiplicity": Holm over 72 correlated margins from one simulator, with Monte Carlo-only intervals. It shows the result is not Monte Carlo noise, not that it is true of production.
- "69 of 72 margins" as robustness: neighbouring variations of one model family, two drifts, author-chosen worlds; the single loss is the largest and was found post hoc.
- "Pre-registered" on the real data: the pre-registered rows (T2 IBM, T6h) are the ones that are mixed or negative; most positive real-data claims (pooled T6-T8, dial, injection, raw filter, AUC) are post hoc. The status labelling is honest, but a skimmer reading the abstract sees "pre-registered" next to the simulation headline and misses that the simulator and its drift refit (iter5r, D58) were chosen after seeing earlier results.
- "95% of attainable gain": in-model ceiling.
- Reproducibility: 111 of 712 solves stopped at the time limit and are machine-dependent; fine as a caveat, overstated as "repeatable".
- The 5% injection result (57% vs 11%): by construction.

The one table or figure that would most raise my confidence:
A single out-of-sample, matched-operating-point comparison on real data: for Mozilla (T6h held-out, plus a second held-out period) and IBM, show detection at fixed noise-flag budgets of 5, 10 and 15%, and detection delay, for SARSOP (static, onset), tuned SPRT, tuned CUSUM and GLR on raw values, where every method's threshold is chosen on a disjoint tuning split, with a cluster bootstrap (by suite/incident) and one Holm-adjusted p-value per row. Add the injection ROC with a non-step control alongside. Whether SARSOP is "on the frontier" or "above it" on real data answers my main objection (a POMDP is only as good as its observation model, and nothing shows the model is better than a GLR on real telemetry). Second choice: one table reconciling the headline +1.42 outage-min/100 with the Pareto plot's raw harm and minutes-to-ship at equal speed.
