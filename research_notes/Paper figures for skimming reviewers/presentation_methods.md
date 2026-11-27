# Presenting quantitative findings so skimming reviewers read them correctly

Scope: presentation techniques only, no paper prose. Evidence gathered from search-result summaries and abstracts; full texts were mostly not opened (stated per item). Items marked "unverified" are secondhand.

## What makes figures understandable at a glance (guidelines and studies)

### Takeaway
Put the message in the figure (title/caption states the takeaway), use position/length encodings, group visually what must be compared, and design for the least-expert viewer. Evidence for titles stating the message is empirical (Borkin et al.); the perception ranking is well replicated but differences are sometimes small.

### Cited Findings
- Rougier, Droettboom and Bourne (PLoS Comput Biol 2014) open with: know your audience, identify the message; figures for a general audience should show only the most salient part; projected/skimmed figures need larger text and stronger contrast — [PMC4161295](https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295). (Only the first rules were retrieved.)
- Franconeri et al. 2021 (PSPI 22(3)): viewers extract global statistics fast but comparing subsets of values is slow; channels ranked position and length, then area, angle, colour intensity; zero baselines are not always best (can hide or invent patterns); use grouping cues to steer the intended comparison; integrate labels into the graphic; support low-domain-knowledge/low-numeracy viewers — [APS summary](https://www.psychologicalscience.org/publications/visual-data-communication.html), [PDF](https://data.europa.eu/sites/default/files/course/1.1_ScienceOfVisualDataCommunication.FranconeriEtAl2021.pdf). (From snippets.)
- Cleveland and McGill ranking: position on a common scale most accurate, then non-aligned position, length/angle, area, volume, colour saturation; original authors noted average accuracy differences were sometimes only 1-2 parts in 100 — [Cleveland-McGill](https://vis.arc.vt.edu/%7Enpolys/projects/safas/science.pdf). Heer and Bostock (CHI 2010) replicated it largely on Mechanical Turk — [Stanford HCI](https://hci.stanford.edu/publications/paper.php?id=142). A 2024 critique says the ranking is common, not universal — [search summary of SAGE paper](https://journals.sagepub.com/doi/10.1177/14738716241259432).
- Borkin et al. (IEEE VIS 2015, "Beyond Memorability"): visualizations with titles that concisely state the take-away message had better message recall than generic titles; redundancy (text plus graphic) helps; pictograms did not hurt understanding; memorable-at-a-glance visuals also conveyed the message — [Harvard VCG](https://vcg.seas.harvard.edu/publications/20150101-beyond-memorability-visualization-recognition-and-recall).
- Visual/graphical abstracts: randomized trials show higher social-media reach/engagement, but click-through and article views are mixed or null; effect may have faded as novelty wore off — [JAMA Network trial summary](https://medicalxpress.com/news/2023-10-visual-abstracts-journal-articles-social.pdf), [Peer Review Congress](https://peerreviewcongress.org/abstract/association-of-medical-research-visual-abstract-display-with-social-media-driven-site-traffic). No evidence found on comprehension or citations.
- Ancker et al. (JAMIA 2006, 24 studies): features that raise accuracy differ from those that change behaviour, and viewers' preferred designs (simple, familiar) did not track accuracy; show numerator and denominator together — [PMC1656964](https://pmc.ncbi.nlm.nih.gov/articles/PMC1656964).

### Inferences
- A skimming reviewer reads title, caption first line, axis labels: make each carry the verdict (e.g. a caption lead sentence stating the result and its unit). Supported by Borkin on titles; extension to captions is inference.
- Design for "least expert reader", and test by asking someone to state the result from the figure alone in 30 s; preference is not a proxy for accuracy (Ancker).

### Gaps
- No empirical study found on declarative captions specifically (only titles). No evidence found on "key results" boxes in short papers. Franconeri and Rougier full lists not read.

## Chart forms for the four result types, and misreadings

### Takeaway
Put effect sizes on a shared aligned axis with intervals (dot-and-whisker/forest/estimation style); show operating points in the error-rate plane with an explicit equal-budget marker; avoid bar-with-error-bar summaries and dual axes; do not read CI overlap as significance.

### Cited Findings
- Estimation plots show raw data plus the effect size and its CI in one graphic; precision is read from interval width, whereas a P value mixes magnitude and precision (Ho et al., Nature Methods 2019) — [PubMed](https://pubmed.ncbi.nlm.nih.gov/31217592/), [A*STAR summary](https://research.a-star.edu.sg/articles/highlights/the-p-value-is-dead-long-live-the-estimation-plot/).
- Weissgerber et al. (PLoS Biol 2015): many distributions give identical bar/line graphs; in 703 physiology papers small-sample studies rarely showed the distribution; recommends showing the data points — [PubMed](https://pubmed.ncbi.nlm.nih.gov/25901488/).
- CI misreading: Belia et al. 2005 (473 researchers) found severe misconceptions about error bars and CIs — [PubMed](https://pubmed.ncbi.nlm.nih.gov/16392994/). Secondhand and unverified: ~25% overlap can still be significant, and many picked "just touching" — [ScienceBlogs](https://www.scienceblogs.com/cognitivedaily/2007/03/29/most-researchers-dont-understa). Cumming and Finch rule of eye: for independent 95% CIs with similar widths and n>10, overlap of about half an arm is roughly p=.05 — [Cumming 2005](https://sci.utah.edu/~kpotter/Library/Papers/cumming:2005:CIRP/index.html). Researchers hardly outperformed students on CI statements (Hoekstra 2014) — [Springer](https://link.springer.com/article/10.3758%2Fs13423-013-0572-3).
- Do not compare significance statuses: estimates 27 (SE 12.5) vs 12 (SE 12) differ by 15 (SE 17.3), not significant (Gelman and Stern 2006) — [summary](https://www.lancaster.ac.uk/stor-i-student-sites/conor-murphy/2021/02/02/the-difference-between-significant-and-not-significant-is-not-itself-statistically-significant/). This directly warns against reading "better here, no difference there" verdict tables as heterogeneity.
- Reporting many comparisons: Agarwal et al. (NeurIPS 2021) argue for uncertainty-aware aggregates: IQM, performance profiles with bootstrap bands, because means are outlier-dominated and medians insensitive; profiles often cross, so add an aggregate — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264).
- Operating points: Saito and Rehmsmeier (PLoS ONE 2015) show ROC plots can look good under heavy class imbalance, with precision-recall more informative — [PMC4349800](https://pmc.ncbi.nlm.nih.gov/articles/PMC4349800). Relevant because bad releases are rare.
- Dual axes: Isenberg et al. (TVCG 2011) found superimposed dual-scale charts worse than cut-out/collocated ones, though a critique notes their study used multiple x axes and over-generalised — [Isenberg](https://www.lri.fr/~isenberg/publications/papers/Isenberg_2011_ASO.pdf), [critique](https://www.uncharted.software/assets/WhyTwoYAxes_Y2Y.pdf).
- Uncertainty for multiple quantities: hypothetical outcome plots (animated draws) beat error bars and violin plots for two- and three-quantity judgments, not for single quantities (Hullman et al. 2015) — [IDL](https://idl.uw.edu/papers/hops). Not usable in print.

### Inferences
- Forest/dot-and-whisker with one row per scenario, sorted by effect, zero line, same unit (outage-minutes per 100 releases) fits result (a) and (c); colour only for the verdict class. Avoid presenting CI overlap between methods; show the paired difference CI (paired simulations make this tight and valid), and say so.
- For (b), plot detection vs wrong-flag rate with each method's tuned operating point, plus a vertical line at the matched false-alarm budget so the comparison is a vertical gap; a Pareto front line for tunable rules; label directly, not by legend. State the base rate in the caption since imbalance changes how ROC looks.
- For (d) a ladder of attainable gain: one horizontal bar per method on a 0-100% axis where 0 = best baseline, 100 = oracle; direct labels. Axis anchoring must be stated, as share-of-gain hides absolute size; pair with the absolute unit.
- Avoid log scales for skim figures unless labelled "log"; avoid more than ~5-6 series (general practice; no study cited).

### Gaps
- No study found specifically on forest plots for skimmers, share-of-gain ladders, or matched-budget bar pairs; these are inferences. Log-scale misreading evidence not retrieved.

## Natural frequencies, icon arrays, uncertainty for non-experts

### Takeaway
Counts out of a fixed denominator (per 1,000 or per 100 releases) improve Bayesian-type reasoning over probabilities; icon arrays help especially low-numeracy readers; benefits depend on audience and design.

### Cited Findings
- Gigerenzer and Hoffrage (1995, 1999): natural frequencies keep base-rate information and cut computation; in a 1998 physician study, 16 of 24 reached the Bayesian answer with natural frequencies versus estimates from 1% to 99% with probabilities — [Hoffrage et al. 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4604268), [1999 paper](https://pure.mpg.de/pubman/item/item_2102742_6/component/file_2102741/GG_Overcoming_1999.pdf). Mechanism is still debated (same PMC page). Definition dispute: a study reporting no benefit may not have used true natural frequencies (Gigerenzer 2011) — [PDF](https://pure.mpg.de/pubman/item/item_2099208_1/component/file_2099207/GG_What_2011.pdf).
- Icon arrays improved accuracy for low and high numeracy, reduced denominator neglect (Galesic, Garcia-Retamero, Gigerenzer 2009; Garcia-Retamero and Galesic 2010) — [2009 PDF](https://pure.mpg.de/pubman/item/item_2099767_5/component/file_2562291/MG_Using_2009.pdf), [PMC2775772](https://pmc.ncbi.nlm.nih.gov/articles/PMC2775772). Counter-finding: many lower-SES women found them confusing — [PMC7657552](https://pmc.ncbi.nlm.nih.gov/articles/PMC7657552).

### Inferences
- A "per 1,000 releases" table with fixed denominators: "of 1,000 bad releases, X shipped" and "of 1,000 healthy, Y rolled back" (two separate denominators, stated). Mixing denominators is the main trap.
- In a 6-page paper, an icon array is probably too costly; a table row of counts is the cheap form.

### Gaps
- No evidence retrieved for reviewers who are expert readers (studies are on patients/physicians).

## Honest negative or mixed results

### Takeaway
Pre-state the verdict categories, show all comparisons with intervals, and give mixed cases equal visual weight; avoid significance-status contrasts.

### Cited Findings
- Gelman and Stern, Agarwal et al. above. The 2019 American Statistician editorial warns against concluding absence of effect from non-significance (cited in the Lancaster summary above).

### Inferences
- Use a three-way verdict with a pre-declared equivalence margin ("no clear difference" = CI inside margin vs "inconclusive" = CI wider than margin) so skimmers do not read wide CI as tie. Report counts of better / equivalent / worse / inconclusive in the caption or summary box, then the figure shows the rest. Place the losses in the main figure, not an appendix.
- Sort rows by effect, keep all rows including losses, mark which comparisons were pre-registered.

### Gaps
- No empirical study found on how skimmers read mixed-result tables; recommendations here are inference.

## Strong ML/systems papers and page budget

### Takeaway
Not established by sources retrieved.

### Gaps
- I did not retrieve concrete NeurIPS/ICML/OSDI/NSDI/SIGCOMM examples or conference author-guide advice on Figure 1 teasers, figure counts, or appendix policy in this pass. The only ML-reporting source found is Agarwal et al. (above). Nothing is cited here about page budgets; any figure count (e.g. 1 teaser plus 3-4 figures and 2-3 tables in 6 pages) would be an unsourced rule of thumb. Suggested follow-up: read IEEE author guidance and a few award-winning NSDI/SIGCOMM papers directly.
