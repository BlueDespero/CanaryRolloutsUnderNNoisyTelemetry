# Evaluating and reporting a detector or decision policy across heterogeneous real datasets plus a simulator

Scope: metrics, pooling, statistics, post hoc labelling, the D68 decision rule, and figures, tied to citations and to what the project already has. Notes only, no paper prose. Researched 26 Nov 2026. Where a source text was read in full (PDF downloaded and grepped this session) it is marked "read"; where only a search snippet or abstract was seen it is marked "snippet". Items from memory with no source are in Gaps or marked UNVERIFIED.

Project state read first: `results/iter5r_findings.md` (sections 1-5), `docs/analysis-registry.md`, `docs/plans/d74-onset-real-pooled-curves.md`, `scripts/fair_tests.py::_verdict`, `scripts/perfherder_test.py::summarise`, `reports/related-work-check-2026-11-26.md`. The pooled outputs `results/iter5r/pooled_real_*` and `curves_mozilla_*` did not exist yet when I looked (D74 parts B and C pending), so recommendations about them are about their planned design.

## 1. What metrics do the closest papers report?

### Takeaway
The change-point literature (MongoDB, Hunter, Mozilla CPD, TCPDBench) reports precision, recall and F1 of detected change points with a tolerance margin, usually at default and at oracle-tuned settings; the Netflix canary paper reports no detector metric at all, only type I error control and two case studies. None reports detection delay, false alarms per unit time, or pooled statistics with intervals. The project's measures (detection share, wrong-flag share, false alarms per 100 calm windows, delay in some tests) are in line with, and richer than, this literature.

### Cited Findings
- Hunter (DataStax, ICPE 2023) evaluates on Cassandra latency series with artificially injected real changes (9 scenarios x 5 series), using F1 and Rand index; a detection counts as a true positive if it lies within a margin M of the true change point and each true point can be matched only once. Hunter is compared with PELT and DYNP, and F1 is shown against the allowed margin of error. Read. — [Hunter, arXiv:2301.03034](https://arxiv.org/abs/2301.03034)
- Hunter also reports an operational anecdote (no false positive after a hardware migration, previous all false positives) rather than a rate with an interval. Read, paraphrased from the PDF. — [Hunter](https://arxiv.org/pdf/2301.03034)
- MongoDB (Daly et al., ICPE 2020) describes E-Divisive-means change point detection with human triage. The abstract states it "dramatically dropped our false positive rate"; the evaluation is qualitative plus triage counts, not precision/recall with intervals. In the body, a prior threshold system had a false positive rate between 40% and 80% (my grep of the PDF; context lines were truncated, so the exact wording needs checking before quoting). Read (partial). — [arXiv:2003.00584](https://arxiv.org/abs/2003.00584)
- Mozilla dataset paper (Besbes et al., 2025): 5,655 time series, 17,989 alerts, May 2023 to May 2024. Alert summaries are labelled by sheriffs; alerts that "do not represent real performance issues" are `invalid`. Of alerts, 56.31% are true, 31.21% uncertain and 12.47% false, so a large share of labels is uncertain. The paper is a data artifact and reports no detector metrics. Read. — [arXiv:2503.16332](https://arxiv.org/abs/2503.16332)
- A follow-up Mozilla study evaluates 25 CPD methods and 15 ensembles on 174 time series annotated by eleven Mozilla engineers; it reports that offline and hybrid CPD methods improve recall over Perfherder's t-test "at a high cost to precision", and that ensemble voting gives an 11% F1 improvement. It also reports 12.5% of alert groups as false positives and about 6.8% as containing missed regressions. Abstract and some body text read. Note the arXiv id (2606.18377) is dated June 2026 and fetched successfully from arxiv.org this session. — [arXiv:2606.18377](https://arxiv.org/abs/2606.18377)
- TCPDBench (van den Burg and Williams, 2020) uses two metrics, F1 with a margin of error (M = 5) and a segmentation covering metric; reports a "Default" experiment (package defaults) and an "Oracle" experiment (best over a hyperparameter grid, explicitly "not necessarily a realistic measure of practical algorithm performance"); includes a trivial "zero" baseline that never flags and it beats many methods; and uses Demšar-style critical-difference diagrams of mean ranks across series. Read. — [arXiv:2003.06222](https://arxiv.org/abs/2003.06222)
- A 2026 evaluation of CPD methods for software performance data (Costa et al., arXiv:2610.09023, read from a PDF in the shared scratchpad, header seen; verify the id before citing) uses F1 from precision and recall, reports default and "Oracle" settings, and notes that algorithms are less accurate with default parameters (e.g., BOCPD 62% precision default vs 97% tuned). Read (partial). — [arXiv:2610.09023](https://arxiv.org/abs/2610.09023)
- Netflix sequential testing (Lindon, Sanden, Shirikian, 2022): the contribution is a sequential test of stochastic order with strict type I (false detection) control at any stopping time, a practical-equivalence tolerance tau, and two Netflix case studies. No precision/recall or delay table in the abstract; the argument is by guarantee, not by benchmark. Abstract and grep read. — [arXiv:2205.14762](https://arxiv.org/abs/2205.14762)

### Inferences
- Convention in this field is: (a) tolerance-margin F1 (or precision and recall), (b) a default vs oracle-tuned split, (c) a trivial baseline, (d) rank-based comparison across series. The project already has (b) in the form of "tuned on seed A, reported on seed B" and "SARSOP vs tuned rules"; it lacks (c) on the real data.
- Cheap addition using existing runs: a "never flag" and an "always flag at first window" row in each real-data table (detection 0%/100%, wrong flags 0%/100%). It follows TCPDBench's zero baseline and shows what the wrong-flag share is worth. No new data needed; it is arithmetic on the labelled counts.
- F1 is the field's default but is awkward here: the project's real tests have class imbalance that is arbitrary (13 to 358 cases per class), and F1 hides the trade the project cares about. Keep the two-rate presentation (detection share, wrong-flag share) and, if a reviewer expects a single number, add precision at the same flags (precision = flagged real / all flagged), computable from counts in `*_runs.csv`. Mark it as derived, and note that precision depends on the test's class mix, not the field's.
- Detection delay and false alarms per unit time are reported rarely in this literature; the project has both for IBM (false alarms per 100 calm windows). Keep them; they are an advantage over the cited work.
- Label quality: Mozilla's own labels are 31% uncertain; TCPDBench notes annotators agree at about 0.9 median F1 (read, line 452-455 of the text). A one-line statement of label noise as an upper bound on any detector's measured accuracy is a normal caveat in this literature.

### Gaps
- Daly et al.'s exact false-positive figures were not confirmed (grep context truncated).
- Besbes et al. report no detector metric, so no direct number to compare with the project's Perfherder test.
- I did not find a source that reports detection delay with intervals in a performance-regression paper.

## 2. Pooling across 4 heterogeneous datasets with 13-358 cases per class

### Takeaway
With only four datasets, do not fit a random-effects model or draw a critical-difference diagram; report per-dataset effects with intervals, plus one case-weighted pooled estimate (as D74 plans), and an equal-weight secondary and a leave-one-dataset-out check as sensitivity. State that the pooled number is a summary of these four sources, not an estimate of a population of datasets.

### Cited Findings
- Demšar (2006): for comparing methods over multiple data sets, use the Wilcoxon signed-ranks test for two methods and the Friedman test with post hoc tests (for more) displayed as critical-difference diagrams. A worked N = 14 example needs the smaller rank sum to be at most 21 at alpha 0.05. Snippet; the critical-difference formula was only seen in a secondary summary and is unverified. — [Demšar 2006, JMLR 7](http://www.jmlr.org/papers/volume7/demsar06a/demsar06a.pdf)
- TCPDBench applies this via CD diagrams across many series. It also warns that average scores "are not suitable for evaluating the significance of performance differences because they represent measurements on distinct data sets (Demšar, 2006)". Read. — [arXiv:2003.06222](https://arxiv.org/abs/2003.06222)
- Random-effects meta-analysis with few studies: the Hartung-Knapp-Sidik-Jonkman adjustment works when studies have comparable precision but exceeds nominal error when precisions differ much; the modified version is very conservative at k = 2; a REML simulation found at least 10 studies are needed for reasonable coverage; Bayesian methods covered better in most scenarios. Snippet. — [Röver, Knapp, Friede 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4647507/); [Partlett and Riley 2017](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5157768/)
- Benavoli et al. (JMLR 2017) argue against null-hypothesis tests for comparing classifiers and propose Bayesian tests including a signed-rank test with a region of practical equivalence (ROPE) [-r, r]; the ROPE makes conclusions more conservative; a hierarchical version exists (Machine Learning 2017). Snippet. — [Benavoli et al., arXiv:1606.04316](https://arxiv.org/pdf/1606.04316)

### Inferences
- With N = 4 datasets, a two-sided exact Wilcoxon signed-rank test cannot give p below 0.125 (smallest possible two-sided p is 2/2^4; my arithmetic, not from a source). So a Demšar-style rank test or Nemenyi CD diagram would be uninformative by construction. Do not use it; say why in one line if a reviewer asks. If using ranks anywhere, use them over the 72 simulation margins, not over the four real datasets.
- A random-effects estimate of between-dataset variance from k = 4 would be unstable (see the k >= 10 finding) and would also mix incomparable units (benchmark timings, crash shares, IBM incidents). Prefer descriptive heterogeneity: per-dataset difference with interval, the range, and the count of datasets with the same sign (for example "4 of 4 positive").
- D74's primary pooling (all cases together, bootstrap within test-by-class strata, seed 74) is a fixed-weight pooled estimate dominated by the biggest dataset (358 cases in one class). The equal-test-weight secondary is the right companion; add a third, leave-one-dataset-out, so the reader sees that no single dataset drives the result. All three are computable from the case-level runs files, no new data.
- Cluster structure: Perfherder alerts share series and pushes; Mozilla's alert summaries group alerts by revision (read in Besbes et al.). `summarise()` bootstraps over `summary_id`, which is the right unit for Perfherder; confirm the same cluster choice for Rust, Firefox crash and pooled analyses (UNVERIFIED for those scripts, not inspected). State the cluster unit under each table.
- Pooling is justified only for measures with the same definition. D74 correctly leaves out delay (different units) and IBM (different measures); keep IBM as a separate panel.

### Gaps
- No source on pooling proportions across heterogeneous detector benchmarks specifically; the meta-analysis few-study literature is from medicine.
- The CD formula from Demšar was not verified from the primary PDF.

## 3. Presenting negative, null and post hoc real-data results credibly

### Takeaway
Credible presentation separates what was fixed before the data from what was decided afterwards, reports every analysis that was run, and does not recast a post hoc check as a confirmation. The project's `docs/analysis-registry.md` already does most of this; the paper only needs to carry its three-way status (pre-registered, planned, post hoc) into tables and figures.

### Cited Findings
- Nosek et al. (PNAS 2018): preregistration distinguishes analyses and outcomes that result from predictions from those that result from postdictions, and it can be applied in less-than-ideal cases such as pre-existing data. Abstract seen. — [The preregistration revolution, PNAS 115(11)](https://www.pnas.org/doi/10.1073/pnas.1708274114) (via the [PubMed record](https://pubmed.ncbi.nlm.nih.gov/29531091/))
- Ledgerwood's letter and the authors' reply argue that preregistering predictions and preregistering analysis plans serve different purposes ("predictions without analysis plans are inert"). Snippet. — [PNAS 2018 letter](https://www.pnas.org/doi/10.1073/pnas.1812592115)
- Hunter reports its negative or messy results plainly (low absolute F1 of 0.1481 at a one-second margin; the other algorithms scored zero at that margin) and the Mozilla CPD study says offline and hybrid methods gain recall "at a high cost to precision". Read. — [Hunter](https://arxiv.org/pdf/2301.03034); [arXiv:2606.18377](https://arxiv.org/abs/2606.18377)
- Netflix's paper makes its claim through a guarantee and two case studies, with no benchmark leaderboard, which sets the norm that a canary paper can be credible without a large real-data win. Abstract read. — [arXiv:2205.14762](https://arxiv.org/abs/2205.14762)

### Inferences
- Registry mapping (no new work): `docs/analysis-registry.md` already has Status = Pre-registered / Planned / Post hoc with commit ids and times. Reuse as a compact paper table or appendix, and add a "result direction" column (win, tie, loss, not decided) so that nulls and the single loss (the +5.3% offset world) sit next to the wins, not elsewhere. A reader then sees how many tests exist, not only the favourable ones.
- Distinguish confirmatory from exploratory in the label itself, as the registry already does for T3 ("pre-registered, exploratory"). On the real-data tests, nearly all comparisons are post hoc because the labelled data pre-existed; Nosek's "pre-existing data" case supports saying: plan written down first, data not yet analysed by us, but the data are public and we cannot rule out prior knowledge. One sentence per table footnote.
- Report the forking count: how many real-data tests were run in total (T1-T9, E1-E3, V1-V3, T6b, T7, T8), how many are in the paper, and why the rest are omitted (T9 not completed). The pooled analysis as planned has 4 tests; say it is all four that completed, not a selection.
- A loss and several ties are an asset if stated first: the +5.3% world loss and its D61 fix; T3 (SARSOP flags no good release but also misses releases held at 25%). Present with the same table style as the wins.
- Sensitivity labelled "robustness" (iter5 vs iter5r, P(bad) 1%, Flagger threshold 5) versus "exploratory extension" (offset model, onset model) should use two different words consistently; the findings file already groups them in section 5 with "post hoc" labels.

### Gaps
- Did not find a standard in the performance-regression or canary literature for labelling post hoc analyses; the guidance comes from the general preregistration literature.
- Nosek's full text was not read; claims rest on the abstract and the letter exchange.

## 4. Is the D68 decision rule standard, and what should complement it?

### Takeaway
The D68 rule (SARSOP is "better" if its 95% interval excludes 0 on one measure while the other measure's point estimate is no worse) is a reasonable dominance rule but not a standard one, and it has three weak spots: it uses a point estimate where an interval is needed for the "no worse" side, it applies no correction across the many rules compared, and it says nothing about equivalence. Complement it, do not replace it: add a matched-operating-point comparison (planned in D74 part C) and a price-ratio sweep.

### Cited Findings
- `_verdict` in `scripts/fair_tests.py` (read): "SARSOP better" if (detection interval low > 0 and wrong-flag point difference <= 0) or (wrong-flag interval high < 0 and detection point difference >= 0); "rule better" is the mirror; else "no clear difference". `summarise()` in `scripts/perfherder_test.py` (read) computes the two intervals from a within-class bootstrap, 2,000 resamples, and applies `_verdict` separately against each tuned rule.
- Benavoli et al. recommend a region of practical equivalence so that tiny differences are called equivalent, not "different", and report this makes claims more conservative. Snippet. — [arXiv:1606.04316](https://arxiv.org/pdf/1606.04316)
- Netflix's method builds a practical-equivalence tolerance tau into the decision rule ("A is equivalent to B within tau"), so equivalence is a first-class verdict in canary analysis. Abstract and grep read. — [arXiv:2205.14762](https://arxiv.org/abs/2205.14762)
- TCPDBench separates Default from Oracle (best over a grid) and states Oracle is not a realistic practical measure; it is the field's way of saying "compare at matched tuning effort", which is the idea behind matched operating points. Read. — [arXiv:2003.06222](https://arxiv.org/abs/2003.06222)
- The project's simulation already has equivalence testing (TOST, equivalence within +-0.5 outage-min/100 per `results/iter5r_findings.md` section 2) and Holm correction across 72 margins. Read.

### Inferences
- Issue 1, asymmetry: on the "other measure no worse" side the rule uses a point estimate (`dfa <= 0`, `ddet >= 0`). A point estimate of 0.0 passes even when its interval spans a large harm. Add a non-inferiority variant: "other measure's interval upper bound <= delta", with delta stated in measurable units (for example 5 percentage points of wrong flags). Report the verdict under both the D68 rule and the non-inferiority variant for the pooled row only, to limit table clutter. Uses existing bootstrap draws, no new data.
- Issue 2, multiplicity: each test compares SARSOP with several tuned rules and two drifts. The simulation applies Holm; the real-data verdicts do not. Either apply Holm within each test's family of verdicts and state the number of verdicts, or state explicitly that real-data verdicts are descriptive and uncorrected (the less work, and honest, option given post hoc status). Either way, state it in the table footnote. Whether the paper already says this was not checked.
- Issue 3, single operating point: a SARSOP that catches more and also flags more noise (T6b, T8) cannot be judged by a single point; D74 part C already addresses it. Keep that design (matched budgets at 5, 10, 15% wrong flags; best setting per family; same D68 rule). This is the same device as TCPDBench's oracle search and IBM's curves in `fair_tests.py`. Describe the oracle search caveat: the best setting per budget is chosen on the test data for every family, which favours families with large grids (SPRT, CUSUM) over SARSOP with four cost settings. That bias works against SARSOP, so it is conservative; say so.
- Cost-weighted utility with explicit prices (no new data): U(lambda) = detection share minus lambda x wrong-flag share, or in project units outage-minutes saved minus review cost. Plot the difference SARSOP minus rule against lambda on a log axis for each test and pooled; report the range of lambda where SARSOP wins, loses, ties, and mark the lambda implied by the simulator's reward. This is a "win region" analysis that keeps the verdict from depending on one price. It is the real-data analogue of the simulation price sweep (iteration 4) so it should fit in one paper sentence. The simulator's own cost ratios (false rollback 0.03 relative to a missed bug) would supply a reference lambda; confirm the exact mapping from `scripts/run_iter4.py` before claiming one.
- The rule is not standard (I found no paper that uses it), so describe it as the project's own conservative dominance rule and cite the sources only for the ideas (equivalence region, matched tuning), not as a standard.

### Gaps
- No source found that compares or recommends a specific dominance rule for two-measure detector comparisons; the recommendation is the author's inference.
- The lambda mapping between the simulator's prices and the real-data measures was not checked in code.

## 5. Which one or two figures summarise a multi-dataset detector comparison in six pages?

### Takeaway
Use one two-panel forest plot (SARSOP minus each comparator, per dataset and pooled, with 95% intervals) and one detection-versus-wrong-flag plane with small multiples per dataset showing each rule's tuned family as a curve and SARSOP's cost settings as markers. Together they show effect size, uncertainty, heterogeneity and the operating trade-off.

### Cited Findings
- TCPDBench summarises across datasets with critical-difference diagrams and tabulated Default and Oracle scores; Hunter plots F1 against allowed margin of error and against number of points; neither plots detection against false alarm trade-off for the compared detectors. Read. — [arXiv:2003.06222](https://arxiv.org/abs/2003.06222); [Hunter](https://arxiv.org/pdf/2301.03034)
- The Mozilla CPD study frames the finding as a precision-recall trade-off (recall gained "at a high cost to precision"), which is exactly what an operating-plane figure shows. Abstract read. — [arXiv:2606.18377](https://arxiv.org/abs/2606.18377)
- The project already plans `figures/paper/realdata_forest.pdf` (rows per test plus pooled, two panels: detection difference and wrong-flag difference, comparator SPRT) in `docs/plans/d74-onset-real-pooled-curves.md`, and already has a simulation margins forest (`figures/paper/iter5r/margins_forest.pdf`) and a speed-vs-harm Pareto plot. Read.

### Inferences
- Figure 1 (main): the D74 real-data forest, with three additions that cost nothing: (a) the pooled row drawn as a diamond or wider marker, and the equal-weight pooled row beside it; (b) IBM in its own panel, not pooled, as planned; (c) a shaded band for the equivalence margin (for example +-5 percentage points) so ties are readable. Colour for SARSOP vs onset-SARSOP variants; marker shape for pre-registered vs post hoc (the registry's status), so labels travel with the data.
- Figure 2: the operating plane, x = wrong-flag share (or false alarms per 100 calm windows for IBM), y = detection share, one small panel per dataset (4 to 5 panels fit in a double-column width). Curves for SPRT and CUSUM from their grids, markers for SARSOP at false-rollback costs 0.01, 0.03, 0.1, 0.3, plus the "never flag" and "always flag" corners. This is the visual form of D74 part C; extend it from Mozilla only to every test whose grids already exist (IBM curves exist in `fair_tests_curves_*`). If curves exist only for IBM and Mozilla, show those two and state the rest are single-point. Bootstrap bands optional.
- If space allows only one figure, choose the forest; if the paper cannot afford both, move the operating plane to a one-panel version for the pooled Mozilla data.
- A CD diagram is not recommended (see section 2). A single table at the pooled level (detection, wrong flags, verdict) beats per-dataset tables in the main text; put the full per-dataset tables in the appendix. Existing `paper/tables/realdata.tex` can stay as the appendix source.
- For the simulation side, the existing margins forest (72 margins, Holm) is the matching figure; no new figure needed.

### Gaps
- No source dictates a figure for this combination; the choice is the author's inference from the cited papers' practice.
- I did not look at the rendered existing figures in `figures/paper/` or the contents of `paper/tables/*.tex` beyond listing them (files: compute, ladder, model, per1000, realdata).

## Short checklist for Sat 28 Nov noon (all from existing results)
1. Add "never flag" and "always flag" reference rows to each real-data table (arithmetic only). Source: TCPDBench zero method.
2. Pooled analysis: keep case-weighted primary and equal-weight secondary; add leave-one-dataset-out; show per-dataset effects, same-sign count; no random-effects model, no CD diagram. Source: few-study meta-analysis, Demšar, TCPDBench.
3. Add a non-inferiority-margin variant of the D68 verdict for the pooled row, and state the multiplicity treatment on the real-data verdicts. Source: Benavoli ROPE, Lindon tau.
4. Add a price-ratio (lambda) sweep of the pooled difference; report the win range.
5. Carry registry status (pre-registered, planned, post hoc) into every real-data table and the forest figure markers; put the loss and ties alongside wins. Source: Nosek 2018.
6. Figures: real-data forest, plus the operating plane for the datasets with existing grids.
7. State cluster unit (alert summary, incident, release) and label-noise caveat (Mozilla: 31% uncertain) under each real-data table.
