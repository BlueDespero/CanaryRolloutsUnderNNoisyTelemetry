# Methods that could explain or narrow the gap between the POMDP's simulated wins and its real-data tie (canary rollouts)

Scope and honesty notes. Read from the repo: docs/handover.md, results/iter5r_findings.md (sections 6-8), docs/plans/d74-onset-real-pooled-curves.md, reports/peer-review-preemption.md, src/canary/models/onset.py, latency_only.py, and the SprtPolicy/CusumPolicy/BeliefThreshold docstrings in src/canary/policies.py. Web-verified in this session (arXiv abstract pages only): Lindon et al. 2205.14762, Adams & MacKay 0710.3742, Veeravalli & Banerjee 1210.5552, POMCPOW 1709.06196, DESPOT 1609.03250. Everything marked "(recalled, unverified)" is from my memory of the literature and was not checked against the paper; the textbook (docs/dm.pdf) ch. 19-22 was not opened. No repo file other than this one was changed, nothing was run.

Repo facts that drive the analysis (from the files above):
- B6 SPRT, B8 CUSUM and B7 belief-threshold all use the planning model's own (floored) observation table, with H1 = prior mix of regression + critical. So all four policies see the same discretised symbols and the same likelihoods; the quantisation cannot be a differential handicap for SARSOP vs the rules (it can still lower everyone's absolute power).
- The real-data replays serve one coarse symbol per window at a fixed 10% stage and score only detection share and false-alarm share. Progress/hold/rollback timing, exposure growth and the asymmetric prices, which are where SARSOP's lookahead earns its simulated margin, are not scored.
- The IBM diagnostic (reports/peer-review-preemption.md) shows the belief-tracking policies (SARSOP, B7) lose about two thirds of their detections to the calm warm-up under the IBM calibration; SPRT and CUSUM lose about a quarter. Onset-SARSOP (hazard q = 0.002) was the only variant that beat most rules on IBM.

---

## 1. Sequential change detection theory: fair comparison with CUSUM/SPRT, reduction of a static-health POMDP to an SPRT, and when a Bayesian detector beats CUSUM

### Takeaway
A static-health POMDP with a stopping action is a Bayesian sequential test, and for two simple hypotheses with i.i.d. evidence the Bayes-optimal rule is an SPRT-type threshold on the belief, so a tie with a tuned SPRT is the theoretically expected outcome whenever the replay only exercises "stop or continue". The onset model (a healthy release turns bad with a fixed per-window hazard) is exactly Shiryaev's geometric-prior change-point model, which explains why it was the one variant that helped on IBM and gives a principled, cheap way to compare against CUSUM / Shiryaev-Roberts with detection-delay vs false-alarm curves.

### Cited Findings
- The quickest-change-detection survey presents two formulations, Bayesian and minimax, and discusses optimal or asymptotically optimal solutions to each — [Veeravalli & Banerjee, arXiv:1210.5552](https://arxiv.org/abs/1210.5552)
- Adams & MacKay derive an exact online algorithm for the posterior over the run length (time since the most recent changepoint) — [Adams & MacKay 2007, arXiv:0710.3742](https://arxiv.org/abs/0710.3742)
- Lindon et al. build canary-test monitoring on sequential tests of stochastic order and of equality in distribution that keep the false detection probability controlled at every look, demonstrated on two Netflix case studies; this is the closest published "canary as sequential test" baseline — [Lindon et al., arXiv:2205.14762](https://arxiv.org/abs/2205.14762)
- Repo: CusumPolicy is documented as the minimax-optimal rule for a change at an unknown time (Lorden 1971) and SprtPolicy as Wald's SPRT; both use the model's likelihoods — src/canary/policies.py (lines 160-260)
- The repo's own diagnostic: under the headline calibration SARSOP detects 23% from the incident start versus 34-35% for SPRT/CUSUM, and under the IBM calibration SPRT keeps 83% of detections through the warm-up against SARSOP's 36% — reports/peer-review-preemption.md
- Theory results I rely on (recalled, unverified; all in Tartakovsky, Nikiforov & Basseville, *Sequential Analysis*, CRC 2014, and Veeravalli & Banerjee above): (a) Wald-Wolfowitz 1948: the SPRT minimises expected sample size under both hypotheses among tests with the same error probabilities; (b) Shiryaev 1963: for a geometric prior on the change time the Bayes-optimal rule stops when the posterior probability of "changed" crosses a threshold; (c) Lorden 1971 / Moustakides 1986: CUSUM minimises Lorden's worst-case delay (WADD) subject to the mean time to false alarm; (d) Pollak 1985 / Pollak & Tartakovsky 2009: Shiryaev-Roberts is (asymptotically) optimal for Pollak's criterion; (e) as the false-alarm rate goes to zero, CUSUM, Shiryaev-Roberts and Shiryaev share the first-order delay log(1/alpha)/KL and differ only in second-order constants (Lai 1998).

### Inferences
- **Static health = Bayes SPRT.** With health fixed for the rollout and a stopping action, the POMDP's belief is the Bayes posterior of the hypothesis "bad". With one scalar evidence stream and linear costs the optimal stopping set is a threshold on that posterior (Wald-Wolfowitz, Arrow-Blackwell-Girshick; recalled). The tuned SPRT already approximates it. SARSOP can only beat it through what the SPRT cannot represent: three bad severities with different costs, discounting, hold-vs-progress lookahead, and exposure that grows by stage. The real-data replays score none of these, so a tie is predicted. This matches the repo's finding that the distilled two-threshold table (D57) and the value ceiling already capture most of SARSOP's value (check numbers in results/iter5r before quoting; I did not open them).
- **The onset model is Shiryaev's model.** A constant hazard q per window is the geometric change-time prior; the belief recursion with hazard is the Shiryaev statistic recursion (posterior odds of "changed" updated with the likelihood ratio, plus a hazard injection each step). The injection acts as a soft reflecting barrier: odds cannot fall below roughly q-scaled floor, the analogue of CUSUM's max(0, .) at 0. Without it (static health) the log-odds drifts to minus infinity during calm windows, which is exactly the "built-up confidence" seen in the IBM diagnostic. So E1's gain is the Shiryaev-versus-static-Bayes gap, not a POMDP-specific effect.
- **When Bayes beats CUSUM / when CUSUM wins.** Bayes (Shiryaev or the static POMDP) is better when the prior on the change time is informative and correct: change at window 0 (static health), or at stage boundaries, or unequal costs, or several post-change hypotheses. CUSUM/SR are better, or at least safer, when the change time is unknown and not matched to the prior, because they are worst-case optimal. Real labelled data (Mozilla, IBM, Rust, Nightly) has changes at arbitrary positions after calm windows, so theory predicts the SPRT-with-restarts / CUSUM family to catch up with or pass a static-health Bayesian rule there while losing in a simulator that draws health at t = 0. This is consistent with the observed pattern; it is a prediction, not a proof.
- **Fair comparison protocol.** Compare detectors by the full delay-versus-false-alarm trade-off, not by one tuned operating point: on finite labelled data, plot detection share (or median delay to detection) against false alarms per 100 calm windows (an empirical stand-in for 1/ARL to false alarm), sweep every detector's threshold, and report matched-budget points with cluster-bootstrap intervals. D68 step 3 already does this for IBM; D74 Part C does it for Mozilla. Report both a Lorden-style worst-case delay (max over cases of the delay) and a mean/median delay, because Lorden/Pollak/Bayes criteria rank the rules differently by construction.
- **Selection bias in "best setting per family".** The repo notes the caveat (CUSUM 240 settings vs SARSOP 4). The standard fix is to choose each family's threshold on one half of the cases and report on the other half (cross-fitting), or to compare whole curves (area under the delay-FAR curve over a pre-set FAR range).

### Gaps
- I did not verify the Lorden/Moustakides/Pollak/Lai statements against the primary papers or the Tartakovsky book; they are standard but unchecked here.
- Whether the repo's belief recursion with hazard is algebraically identical to the Shiryaev recursion (multi-state bad mass, floored likelihoods, symbol observations) was reasoned, not tested. A unit test (hazard model with two health states vs a hand-coded Shiryaev recursion) would confirm it in under an hour.
- No published head-to-head of POMDP-solved detectors against CUSUM on real telemetry was found in this session (limited search: arXiv endpoints for search were blocked; only abstract pages worked). Treat "no such comparison exists" as unverified.

---

## 2. Observation discretisation: does a coarse alphabet lose detection power, and cheap fixes

### Takeaway
By the data-processing inequality any quantisation can only lose information, and likelihood-ratio quantisers are the right way to lose the least; but here the rules share the same alphabet, so discretisation cannot explain SARSOP-vs-rule ties, only low absolute power on real data, and the repo's own D43 wider-shortlist test already found no simulated gain from finer or more alphabets. It is a cheap thing to quantify and a weak explanation of the tie.

### Cited Findings
- Repo: SPRT/CUSUM/B7 read the same floored observation table as the POMDP, so the alphabet is shared — src/canary/policies.py (SprtPolicy docstring)
- Repo: tuned alphabets (5 candidates per scenario, 9 to 17 symbols, picked on a tuning seed) beat the fixed 9-symbol alphabet by +0.0045 to +0.0058 in the mains; D43's wider shortlist gave no gain — docs/handover.md section 3 and 4
- Repo: the value ceiling shows SARSOP reaches about 95% of the attainable gain in simulation, so at most about 5% remains for a finer discretisation or a better solver there — reports/peer-review-preemption.md (item 7)
- Repo: on Mozilla the first replay fed the wrong channel and gave 3.9%/3.9% until the latency-only view (D71) gave 41.6%/11.5%; the evidence mapping, not the solver, dominated that result — results/iter5r_findings.md section 8
- Theory (recalled, unverified): data-processing inequality for KL/mutual information; Tsitsiklis 1993, "Extremal properties of likelihood-ratio quantizers", IEEE Trans. Communications, shows likelihood-ratio quantisers maximise a wide class of divergences for a given number of cells; Poor & Thomas 1977 treat quantiser design for detection.

### Inferences
- **Why it is not the tie's cause.** Rules and SARSOP lose the same information, so a finer alphabet should help all of them; the gap between them can only change if the extra resolution interacts with lookahead. Expect small effect on the comparison, possibly some on absolute detection.
- **Cheap quantification (no solves).** For the headline alphabet, compute per-window KL(H1||H0) from the symbol table versus from the underlying continuous model (log-normal latency, binomial errors) by Monte Carlo; the ratio is the fraction of per-window evidence retained. Also compute the same ratio on real windows by taking the empirical LLR of the symbol stream versus a continuous z-statistic for the Mozilla/IBM series. If retention is high (say above 80%), say so in one sentence and close the topic; if low on real data, that explains weak absolute detection for every policy.
- **Argument for the paper.** Present it as: (a) information retained per window, (b) the shared alphabet across policies, (c) D43 and the ablation ladder showing alphabet choice does not change the ranking. Do not claim more.
- **Cheap fixes if retention is low:** LR-binning (cut points at equal-LLR increments rather than equal z), a 16 to 24 symbol alphabet on the latency channel only for the latency-only replays; requires re-solving (about 900 s each) and is the only part of this item that costs solves.

### Gaps
- I did not find a source quantifying detection-power loss from coarse symbol alphabets specifically in POMDP policies; the argument rests on general quantisation-for-detection theory (recalled).
- How the Mozilla/IBM series are converted to symbols (thresholds in z or in raw units) was not checked in the scripts; the retention number depends on it.

---

## 3. Model misspecification on real data: heavy tails, autocorrelation, drift, unknown effect size; robust POMDPs, model averaging, adaptive noise, online replanning

### Takeaway
Cheap and informative here: diagnostics of the real calm windows (autocorrelation, tail weight, LR martingale check), tempered likelihoods, a GLR/mixture CUSUM that handles unknown effect size, and semi-synthetic injection of known regressions into real calm windows. Not worth the time: POMCP/DESPOT/POMCPOW replanning, because the gap is in the model and the evidence mapping, not in planning quality.

### Cited Findings
- POMCPOW targets continuous state, action and observation spaces and shows that plain double progressive widening collapses beliefs to a single particle — [Sunberg & Kochenderfer, arXiv:1709.06196](https://arxiv.org/abs/1709.06196)
- DESPOT is an online planner built on a sparse determinised belief tree with regularisation; POMCP (Silver & Veness, NIPS 2010) is the Monte-Carlo tree search precursor (the latter recalled, unverified) — [Somani et al./Ye et al., arXiv:1609.03250](https://arxiv.org/abs/1609.03250)
- Robust formulations: Nilim & El Ghaoui 2005 (Operations Research) for robust MDPs with uncertainty sets on transition probabilities; Osogami 2015 (NeurIPS, "Robust partially observable Markov decision process") for the POMDP case (both recalled, unverified, not fetched).
- Repo: 24 of 26 pre-registered wrong-model worlds are SARSOP wins and 2 are ties; the post-hoc "canary 5.3% slower for every release" world is a loss at the fitted drift; the 56-state offset model cut Wikimedia false rollbacks from 74% to 20% but did not change IBM — docs/handover.md; results/iter5r_findings.md section 6
- Repo: under the IBM calibration the latency drift (tau 0.336) is about six times the 5.3% offset, so a steady offset has almost no weight and V3 equals V2 — results/iter5r_findings.md section 6
- Repo: mean 8 to 11% of IBM incidents are detected by any policy; T8 Rust flags 16% of real regressions; real-effect sizes are small relative to the noise — results/iter5r_findings.md sections 6 and 8
- Repo: Lindon et al. style sequential tests of stochastic order are distribution-free; CUSUM and SPRT in the repo assume the model's parametric likelihood — [Lindon et al.](https://arxiv.org/abs/2205.14762); src/canary/policies.py

### Inferences
- **Heavy tails and autocorrelation (cheap, no solve).** Compute, on real calm windows (Wikimedia, IBM quiet days, Mozilla noise alerts' pre-change segments), the model's per-window LLR sequence and check: (i) lag-1 autocorrelation and a Ljung-Box test; (ii) the likelihood-ratio martingale identity E0[Lambda] = 1 under the calm class (a failure means the model's H0 likelihoods are wrong and false alarms are mis-priced; this is a direct, assumption-light check of T1); (iii) kurtosis and the share of windows with |LLR| beyond what the model's tails allow. Under positive autocorrelation the effective number of independent windows shrinks, so every evidence-summing rule (SPRT, CUSUM, belief) over-alarms; the belief-based rules over-alarm in proportion to the model's confidence. 3 hours.
- **Tempered (power) likelihood.** Replace O by O^eta (renormalised), eta below 1, equivalent to dividing each LLR by 1/eta: the standard cheap response to misspecified likelihoods and dependent data (Grünwald "safe Bayesian" / generalized posteriors, recalled, unverified). It can be done post hoc for the belief-threshold policy (no solve), or via re-solve for SARSOP. Choose eta on calm real data only to match the model-predicted false alarm rate, never on labelled regressions.
- **Unknown effect size.** The POMDP has a few fixed bad states; the real regression size is a continuum, mostly small. The GLR-CUSUM (maximise over post-change parameter) or a mixture over a grid of effect sizes (Lorden & Pollak 2005; Siegmund & Venkatraman 1995; both recalled) is the standard rule family; it is an obvious reviewer demand for the baselines and would raise the bar. For the POMDP the equivalent is model averaging via extra hidden states (what the 56-state offset model already does for the offset). Add a mixture-CUSUM baseline (about 4 h, no solves) before arguing the POMDP is not worse than "the best rule".
- **Semi-synthetic injection (highest diagnostic value).** Take real calm windows (Wikimedia, IBM quiet days, calm Mozilla stretches) as the noise and inject regressions of known size and onset position into them; run all policies. If SARSOP wins there, the real-data tie comes from the bugs' shape and timing (onset, small size, dependence); if it ties, the model's noise description is the problem. This separates two causes that the current real-data tests confound. Labelled synthetic; cost 6 to 8 h; risk is in how the injection is defined, so pre-register it. Fault injection into real A/A traffic is the standard canary-methods practice (the Netflix paper's A/A case study is the same idea; I only verified the abstract mentions two case studies).
- **Robust POMDP.** There is no off-the-shelf robust SARSOP; the cheap robust variants are (a) the 56-state offset model, (b) solving at several noise levels and choosing by minimax regret on the existing 28 worlds (machinery exists), and (c) a mixture-over-worlds POMDP with a hidden "world" variable. The value on the real data is expected to be small because the dominant mismatch there is the onset and offset, already tested. Rank low.
- **Adaptive noise estimation / online replanning.** Bayes-adaptive POMDPs (Ross et al. 2008, recalled) and POMCP/DESPOT/POMCPOW address planning cost, not model error. The value ceiling shows planning is within about 5% of attainable value in simulation, so these cannot explain the real-data tie and are not feasible to validate in 1.5 days. Do not pursue.

### Gaps
- I did not verify the Osogami 2015, Nilim & El Ghaoui 2005, Lorden & Pollak 2005, Siegmund & Venkatraman 1995, Silver & Veness 2010, Ross et al. 2008 or Grünwald citations in this session.
- Which real calm segments are long enough for autocorrelation estimates was not checked (IBM per data centre, Wikimedia weeks C and D should be).

---

## 4. Calibration: tuning rules but not refitting the POMDP's noise per dataset

### Takeaway
It is not an unfairness against the POMDP in the repo's current design: D68 V2 re-tuned every rule and recalibrated the POMDP on the same IBM quiet-day data, and the rules improved more. The residual fairness issue is the opposite direction, per-family selection on the test cases, and the standard remedy is cross-fitting.

### Cited Findings
- Repo V2: with everything calibrated to IBM quiet days, the rules' false alarms fall (tuned SPRT 2.28 to 0.57, tuned CUSUM 2.35 to 0.60, SLO burn rate 0.26 to 0.06), SARSOP loses its false-alarm advantage, and tuned CUSUM, CodeDeploy and SLO burn rate become better than SARSOP — results/iter5r_findings.md section 6
- Repo: "oracle tuning" (rules tuned on the evaluation seed) was added as D33 to avoid favouring SARSOP; tuning-seed spread was added in D57 — docs/handover.md
- Repo: the operating-curve table shows SARSOP's curve is almost a point under false-rollback-cost changes (4.6%/0.82 to 5.1%/0.70), while SPRT and CUSUM sweep a wide range — results/iter5r_findings.md section 6
- General practice (recalled, unverified): Cawley & Talbot 2010, JMLR, "On over-fitting in model selection and subsequent selection bias in performance evaluation", motivate nested or cross-fitted selection; classical change-detection papers compare by delay-at-matched-false-alarm curves rather than by tuned points.

### Inferences
- **How to argue it.** The comparison to claim is "equal calibration data budget": each method (POMDP noise parameters, rule thresholds, alphabet) fitted on the same calm-data split and judged on a held-out split. V0 gives SARSOP the simulation-fitted calibration and the rules the same, V2 gives both the IBM quiet-day fit; both are already reported.
- **Cross-fitting (about 3 h, no solves if the calibrations already exist).** Split cases (or incidents) in two halves; select each rule's threshold and each SARSOP cost setting on half A, score on half B, swap, average. This answers the selection-bias caveat the repo already states and costs only replays.
- **Asymmetry to flag.** SARSOP's operating point is nearly fixed (almost a point), so it cannot be tuned to a deployment's false-alarm budget, while rules can slide along a curve. That is a practical disadvantage a reviewer will see in the matched-budget tables; the structural fix is giving SARSOP's false-rollback price as the knob and refitting it on quiet data (a decision-theoretic calibration of the price), but the existing sweep shows the knob barely moves the policy, so expect no change.

### Gaps
- I found no paper that directly addresses "tuned baselines vs un-refitted model-based method" in canary or AIOps benchmarks; the Cawley & Talbot reference is a general ML analogue (unverified here).

---

## 5. Diagnostic analyses that would most convincingly explain why the tie happens

### Takeaway
Five analyses that reuse existing results and need no new data; the first three need no SARSOP solves and can be done in about a day. They test five competing explanations: reduction to an SPRT, a weak-evidence ceiling, built-up calm confidence (onset), mis-specified calm noise, and unscored lookahead.

### Cited Findings
- Repo evidence for the onset explanation: policy-by-policy "kept" shares, warm-up vs from-start segments, median delays — reports/peer-review-preemption.md
- Repo evidence for the evidence-mapping explanation: the T6 correction from 3.9%/3.9% to 41.6%/11.5% when the error channel was summed out — results/iter5r_findings.md section 8
- Repo evidence that onset-SARSOP (q = 0.002 and 0.0002) beats SPRT, CUSUM, B7 and Kayenta on IBM at the headline calibration but not Argo, and does not under the IBM calibration — results/iter5r_findings.md section 7
- BOCPD's constant-hazard run-length posterior is the standard Bayesian way to show a belief trajectory with onset — [Adams & MacKay](https://arxiv.org/abs/0710.3742)

### Inferences (ranked in section 6 with costs)
- **Per-window evidence audit.** For each real replay compute the policy-independent LLR per window under the model, split by class (real regression, noise alert, calm), and compare to the simulator's LLR distribution under H0 and H1: mean (the per-window KL), spread, tails, autocorrelation. The mean LLR under real regressions versus the model's KL tells how much total evidence the data contains; if it is small, no detector can detect more than about the observed share, and the tie is a data ceiling. A threshold-free measure follows: the AUC of the case-level statistic max over windows of the CUSUM sum, of the SPRT sum and of the belief P(bad), regression versus noise class, with bootstrap intervals (three statistics, one number each).
- **Reduction test.** Measure how often SARSOP's action equals the best SPRT's action on the same real belief paths, and report the distilled two-threshold table's agreement with SARSOP (already built in D57). High agreement (say above 95%) is a direct explanation of the tie.
- **Shiryaev replacement.** B7 with the onset belief (hazard q) is a Shiryaev detector; sweeping q and the threshold gives a delay-vs-FAR curve with no solves. Placing SARSOP-static, SARSOP-onset, Shiryaev-B7, CUSUM, SR and SPRT on one curve shows whether lookahead adds anything beyond a threshold on the right posterior.
- **Belief trajectories.** Plot P(bad) over windows for a handful of IBM incidents and Mozilla regressions for static vs onset belief, with the CUSUM sum overlaid; this makes the built-up confidence visible and fits in a figure.
- **Semi-synthetic injection** (section 3) and the **score-what-lookahead-does** point: the replays do not score hold or progress, so the tie is about stopping only. State this explicitly as a limitation of what real labelled data can test.

### Gaps
- Without running them I cannot say how large the effects are. Expected-effect statements in section 6 are my guesses, labelled.

---

## 6. Ranked list of improvements and diagnostics (under 1.5 days, 4 CPU cores; experiments stop Sat 28 Nov noon)

Ranking weights: explains the gap, paper value, no new data, cost. Hours are focused work incl. writing results, my estimates (not measured). "Solves" = SARSOP runs (about 900 s each; fine on 4 cores).

| # | Item | Why it applies here | Expected effect | Cost (h) | Risk | Source |
|---|---|---|---|---|---|---|
| 1 | Per-window evidence audit plus threshold-free case-level AUC (max CUSUM sum, max SPRT sum, max P(bad)) on IBM, T6/T6b, T7, T8; LR-martingale check E0[Lambda]=1 on calm windows | Tells whether the tie is a data ceiling (little evidence in real windows), or a miscalibrated H0; removes the tuning-selection dispute because AUC has no threshold | Likely shows real per-window KL far below the model's and AUCs close to each other; explains the tie, no change to headline | 4-5, no solves | Low; interpretation needs care since real regressions are not model-generated | Veeravalli & Banerjee [arXiv:1210.5552](https://arxiv.org/abs/1210.5552); LR martingale (Tartakovsky et al. 2014, recalled) |
| 2 | Shiryaev equivalence and detector curves: B7 on the onset belief (hazard sweep q in {0.0002, 0.002, 0.02, 0.05}) vs CUSUM, Shiryaev-Roberts, SPRT, SARSOP static and onset on the delay-vs-FAR curves of IBM and Mozilla; unit-test the recursion against hand-coded Shiryaev | Onset model is Shiryaev's model; explains why it helped and shows whether SARSOP adds anything over a posterior threshold; fair-comparison format a reviewer expects | Probably a Shiryaev-B7 curve nearly equal to SARSOP-onset; supports "gain is from onset, not lookahead"; gives CUSUM-vs-Bayes theory a figure | 5-6, no solves | Medium: q sweep is post hoc (label it); Pollak/Lorden delay definitions need defining for finite data | Shiryaev 1963; Pollak & Tartakovsky 2009 (both recalled); [Adams & MacKay](https://arxiv.org/abs/0710.3742) |
| 3 | Semi-synthetic injection: inject regressions of known size and onset position into real calm windows (Wikimedia, IBM quiet days) and run all policies; pre-register | Separates noise-model mismatch from bug-shape mismatch, which the current real tests confound | If SARSOP wins: the tie comes from bug shape/onset/size; if it ties: noise realism. Either way a clean causal sentence | 6-8, no solves (uses cached policies) | Medium: injection definition must be fixed before running; reviewer may call it synthetic | Fault injection into A/A traffic as in canary practice; [Lindon et al.](https://arxiv.org/abs/2205.14762) case studies (abstract only verified) |
| 4 | Matched operating curves on Mozilla with cross-fitted selection (completes D74 Part C, adds split-half choice of settings) | Closes the "best setting per family picked on the test cases" caveat; shows trade-off-better vs only different | Probably no clear difference at matched budgets, as on IBM; reduces selection-bias objection | 3-4 plus the D74 solves (up to 8 solves, parallel on 4 cores, about 1 h wall) | Low | Cawley & Talbot 2010 (recalled); D68 step 3 |
| 5 | Mixture/GLR-CUSUM (unknown effect size) baseline, plus a tempered-likelihood (eta below 1, fitted on calm data only) variant of B7 | Closes the "your rules assume the same effect size as the POMDP" objection; handles autocorrelation cheaply | Raises the rule bar slightly; narrows or erases SARSOP's few real-data margins; tempered B7 may cut false alarms on Wikimedia | 4-5, no solves | Medium: a stronger baseline can only make the real-data story worse for SARSOP (scientifically useful) | Lorden & Pollak 2005; Siegmund & Venkatraman 1995; Grünwald "safe Bayes" (all recalled) |
| 6 | Reduction test: action agreement SARSOP vs best SPRT vs distilled table along real belief paths; belief-trajectory figure (static vs onset vs CUSUM sum) for 4-6 cases | Direct evidence for "static-health POMDP is an SPRT in disguise" and for built-up confidence | Agreement likely high; one explanatory figure | 2-3, no solves | Low | Wald-Wolfowitz 1948 (recalled); repo D57 distilled table |
| 7 | Quantisation retention: per-window KL retained by the symbol alphabet vs the continuous model, simulated and on real series | Settles the "coarse alphabet" objection with one number; the rules share the alphabet so it cannot explain the gap | Probably 70-95% retained; closes the question | 2-3, no solves (finer alphabet re-solve optional, 3-4 extra) | Low | Data-processing inequality; Tsitsiklis 1993 (recalled) |
| 8 | Autocorrelation / tail diagnostics on real calm windows (Ljung-Box, effective sample size, kurtosis) feeding the false-alarm explanation of T1 | Explains false alarms at 3-5 times the simulated rate; supports the offset model as the fix | Expected positive autocorrelation, explaining over-alarming; no headline change | 2-3, no solves | Low | Time-series practice; effect on CUSUM (Bagshaw & Johnson 1975, recalled) |
| 9 | Cross-fitted calibration statement for the rules vs POMDP (equal calibration data budget), folded into item 4 | Answers the calibration fairness objection | Reporting only | 1 (beyond item 4) | Low | Cawley & Talbot 2010 (recalled) |
| 10 | Robust variant by minimax regret over solved noise levels on the existing 28 worlds | Cheap "robust POMDP" proxy | Small; the 56-state offset model already covers the observed mismatch | 6+, several solves | Medium | Osogami 2015; Nilim & El Ghaoui 2005 (recalled) |
| 11 | POMCP / DESPOT / POMCPOW online replanning, adaptive noise learning (Bayes-adaptive POMDP) | Addresses planning, not model error; the value ceiling already puts SARSOP within about 5% of attainable value | No effect expected on the real-data gap | 20+ | High | [POMCPOW](https://arxiv.org/abs/1709.06196); [DESPOT](https://arxiv.org/abs/1609.03250). Not recommended |

Suggested order for the available time (about 12 focused hours leaves slack): 1, 6, 7, 8 on day one (about 11 h, all no-solve, reusing runs CSVs and cached policies), then 2 overnight/morning; 3 only if time remains and pre-registered first; 4 and 5 are partly in the existing D74 queue. Items 1, 2 and 6 together support a three-sentence explanation of the tie (static-health Bayes is an SPRT with a wrongly-timed prior; the real data hold little per-window evidence; onset hazard fixes part of it).

### Cited Findings
- All numerical claims about the repo come from docs/handover.md, results/iter5r_findings.md, docs/plans/d74-onset-real-pooled-curves.md and reports/peer-review-preemption.md in the repo.

### Inferences
- The recommended explanation chain is a hypothesis for the paper's discussion, to be confirmed by items 1, 2 and 6; none of it has been run.

### Gaps
- Time estimates are mine, not measured; the cost of items 2 and 3 depends on how reusable `real_false_alarms.py`, `fair_tests.py` and the replay harness are, which I did not read.
- arXiv's search API and the Stanford course site were blocked by the proxy in this session, so literature discovery beyond abstract pages for known IDs was not possible; recalled references should be checked before citing (Google Scholar or the publisher pages).
