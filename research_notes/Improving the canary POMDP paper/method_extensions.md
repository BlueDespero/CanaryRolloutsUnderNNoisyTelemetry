# Method extensions for the canary POMDP paper (research notes, 18 Nov 2026)

Scope: which methodological extensions would most strengthen the paper in the ~12 days to the freeze (Mon 30 Nov, D54) and the paper deadline (Fri 4 Dec), and how to do each cheaply and correctly on this codebase. Written for the student; terms are explained where they first appear.

Reading notes:
- **Units.** "Outage-min / 100" = full-outage minutes per 100 releases. 1 score unit per release = 2.94 outage-minutes, so score × 294 = outage-min / 100 (D9, `results/iter5_findings.md`).
- **Local calculations.** Three small calculations were run for these notes (seconds each, nothing in the repo changed). The scripts are in the session scratchpad (`/tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/{ceiling,kl_check,mi_check}.py`), which is temporary. Each method is described in enough detail below to redo it.
- **Network.** `arxiv.org` and `spinnaker.io` could not be fetched from this session (not on the network allowlist). Literature claims below come from search-result summaries of those pages, not from reading the full papers, and are marked as such.
- **Textbook.** `docs/dm.pdf` is not present in this container. AFDM page numbers come from the earlier map in [textbook_methods.md](<../Canary rollout POMDP project plan/textbook_methods.md>) (printed page; PDF page = printed + 22).
- **Process constraints that apply to every extension:**
  - D52 and D54 say no new experiments before the freeze unless the user agrees, so each extension needs a decision entry.
  - D16 (no delayed-onset faults, re-confirmed by the user on 13 Nov) directly blocks extension 2 unless the user reopens it.

---

## Mid-rollout onset: how to add a hazard of health changing during a rollout, does quickest-change-detection theory say it fixes the IBM result, and what does it cost?

### Takeaway
A per-window "onset hazard" is a few lines in `canary_pomdp` (the 21 states stay; only T changes) and SARSOP re-solves in seconds. It is exactly Shiryaev's Bayesian change-point model, where the change time is geometric and the optimal rule thresholds the posterior that the change has happened, embedded in the multi-stage rollout.

It would remove the "slow after calm windows" mechanism found in D55, because the belief can no longer become certain the release is healthy. But it cannot fix the second, larger cause of the IBM tie: IBM's noise is about 10 times the modelled drift. In the post-hoc run from the incident's start, where onset timing plays no role, SARSOP still detected only 12–20% against 56–75% for the simple rules. Expect the IBM result to improve somewhat, not to turn into a win.

The simulator needs the most work, because `run_episode` currently refuses non-deterministic transitions. About 1.5–2 days of work in total, plus a few hours of computing.

### Cited Findings
- Shiryaev solved the Bayesian quickest-detection problem for i.i.d. observations with a **geometric prior on the change point**. The optimal procedure compares the posterior probability that the change has already happened with a threshold. As the geometric parameter goes to 0, the Shiryaev statistic converges to the Shiryaev–Roberts statistic. — [Tartakovsky et al., "Quickest change-point detection: a bird's eye view" (arXiv 1310.3285)](https://arxiv.org/pdf/1310.3285); [Veeravalli/Banerjee-style survey, arXiv 2104.04186](https://arxiv.org/pdf/2104.04186) (search summaries; full texts not fetched).
- In the Bayesian formulation, the objective is to minimise average detection delay subject to a constraint on the probability of false alarm. Strict optimality needs the threshold set so the false-alarm probability equals the chosen level exactly, which is rarely possible. — [arXiv 1109.2938 (Tartakovsky, "State-of-the-art in sequential change-point detection")](https://arxiv.org/pdf/1109.2938) (search summary).
- **Krishnamurthy: quickest detection as a stopping-time POMDP.**
  - For a multi-state Markov chain, the set of beliefs where stopping is optimal is convex.
  - In the two-state case the stopping set is an interval [π*, 1], so only a threshold needs computing.
  - With monotone-likelihood-ratio (MLR) assumptions, the optimal policy is monotone in the belief, so a single threshold curve splits the simplex.
  - Sources: [Krishnamurthy, "Structural results for POMDPs" tutorial, arXiv 1512.03873](https://arxiv.org/pdf/1512.03873); [Krishnamurthy, *Partially Observed Markov Decision Processes*, Cambridge 2016, stopping-time POMDP chapters](https://www.cambridge.org/core/product/3B7A99345FDE6B01A2329141A01B80B7) (search summaries).
- The stopping set stays convex for concave nonlinear delay costs; with nonlinear false-alarm costs, convexity can fail. — [Krishnamurthy, arXiv 1701.00179](https://arxiv.org/pdf/1701.00179) (search summary).
- CUSUM (Page 1954), a statistic that restarts its running log-likelihood sum from 0 whenever the sum goes negative, is the classical non-Bayesian detector of a shift in a monitored series. Practitioner guides tune it on "false alarms per day versus median detection delay". — [TU Berlin course notes on CUSUM](https://platform.commit.tu-berlin.de/en/book/fsi/chapter/ch04/section/s02); [observability change-point playbook (practitioner blog, low authority)](https://velobot-wiki.pages.dev/article/software/online-change-point-detection-observability-playbook/).
- **Project facts (D55 and the replay code).**
  - In the current model, health is static, so a belief policy that sees many calm windows becomes almost certain the release is healthy. A failure that starts later then takes about as many windows to show. SPRT recovers faster, because it restarts its sum after each "progress". The replay tells a belief policy it "held", and with `T[HOLD]` = identity on health its belief cannot drift back.
  - Sources: [decisions.md D55](../../docs/decisions.md); [src/canary/replay.py](../../src/canary/replay.py); [tests/test_replay.py](../../tests/test_replay.py) (`test_a_failure_starting_late_is_slow_for_a_static_health_belief`).
- **IBM T2.**
  - Pre-registered run: SARSOP detects 6.9% / 7.4% of runs at 1.27 / 0.68 false alarms per 100 calm windows. Flagger's default gate detects 7.4% at 0.46.
  - Post-hoc run from the incident's start: SARSOP detects 20% / 12% (median delay 43 / 29 min); B1 fail-count detects 56–59%; Kayenta default 75%.
  - IBM's healthy drift is τ ≈ 0.34, against 0.037 in the main model.
  - Source: [results/iter5_findings.md §0, §5](../../results/iter5_findings.md).
- **Simulator constraint.**
  - `simulate.run_episode` raises "the canary simulator expects deterministic transitions". Telemetry noise is keyed by `(seed, health, episode)` per stage.
  - The SARSOP writer emits the full `T[a]` matrix, so a non-identity health transition needs no solver change.
  - Sources: [src/canary/simulate.py](../../src/canary/simulate.py) lines 97–146; [src/canary/solvers/sarsop.py](../../src/canary/solvers/sarsop.py) line 83.
- Measured SARSOP solve times for the iteration 5 main scenarios: 0.4–31 s per alphabet candidate. One whole main scenario, including baseline tuning, took about 1,175–1,195 s. — [results/iter5/sweep_checks.json](../../results/iter5/sweep_checks.json).
- D16: "bad releases show their effect from the first window. No 'fault appears after a delay', neither in the main model nor as a misspecification stress test", re-confirmed by the user on 13 Nov. Evidence: RCAEval faults became visible within 22–35 s. Staff question 2 asks exactly this. — [decisions.md D16](../../docs/decisions.md); [docs/staff-questions.md #2](../../docs/staff-questions.md).

### Inferences
- **How to implement (AFDM §19.2, eq. 19.7, p. 383: the Bayes filter already uses T, so nothing changes in `belief.py`).**
  1. Add `onset_hazard: float = 0.0` (ρ) to `CanaryParams`. Under hold and progress, healthy → (regression, critical, silent) with probability ρ × (the prior's bad split), and stays healthy with 1 − ρ. Bad states stay bad, and rollback is unchanged. With ρ = 0 the model is bit-identical to today's, so every existing test should still pass.
  2. Simulator: draw an onset window per episode from Geometric(ρ_true) using a separate random stream keyed `(seed, episode, "onset")`. Common random numbers (CRN) stay intact, because every policy sees the same onset time and the same telemetry draws. After onset, `sample_window` gets the new health, and harm and reward use the new health's row. Relax the deterministic-transition check only for the health part.
  3. Replay: no change. Replacing `T[HOLD]` lets the belief "forget" automatically.
- **Choice of ρ** (a modelling decision for the user; give the why):
  - ρ is the chance per 5-minute window that a release which looked healthy turns bad. For a delayed-onset bug, such as a memory leak or a cache that expires, ρ ≈ 1e-3 means about a 1% chance over a 10-window rollout.
  - The belief's floor on "bad" is then about ρ per window. In log-odds this caps the evidence a calm stretch can bank at roughly −ln ρ ≈ 7 nats.
  - Sweep ρ ∈ {0, 1e-4, 1e-3, 1e-2}.
- **Why it should help the pre-registered T2 replay (back-of-envelope, not computed for IBM's calibrated models).**
  - Static model: after k calm windows the log-odds against "bad" grow roughly as k × KL(healthy‖bad) without bound, and detection then needs about that many more windows of bad evidence. (KL, the Kullback–Leibler divergence, is the expected evidence per window.)
  - Hazard model: the deficit is capped at about −ln ρ, so detection needs roughly −ln ρ / KL(bad‖healthy) extra windows. With the main model's 16-symbol KL of 1.4–2.5 nats per window at stages ≥ 5% (calculation below), that is about 3–5 windows (15–25 minutes).
  - This is the mechanism that makes Shiryaev and CUSUM-like detectors "forget" and react to late changes.
- **Why it will probably not produce a win on IBM.** The post-hoc run from the incident's start already removes the onset problem, and SARSOP still detects 12–20% against 56–75%. The remaining gap is the noise mismatch (τ 0.34 against 0.037). So the hazard model should at best move SARSOP's pre-registered detection toward its post-hoc level, not past the rules.
- **Statistical status.** The IBM incidents have been seen. Any hazard-model rerun on T2 is post hoc and must be labelled exploratory. A confirmatory test needs a new pre-registered world: a simulated onset world with ρ_true fixed in advance.
- **What to report** (all paired, CRN):
  1. The "insurance premium": the hazard-SARSOP margin in the static main world (ρ_true = 0), in outage-min / 100. Expect a small loss, from slightly more caution on healthy releases.
  2. In onset worlds (ρ_true = 1e-3, 1e-2): % of late-onset bugs caught before 100%, median minutes from onset to rollback, % of healthy releases wrongly rolled back, and the margin over SPRT and B1.
  3. T2 rerun as exploratory: % of runs detected at equal or lower false alarms per 100 calm windows.
- **Literature link worth one sentence in the paper's related work.** The hazard POMDP is a multi-stage, three-action generalisation of Shiryaev's problem. Krishnamurthy's structural results (a convex stopping set, MLR monotonicity) predict a threshold-shaped rollback region. The existing policy maps and ray check (D21) can be read as an empirical check of that structure, with the near-tie non-monotone band as the exception.
- **Effort.**
  - Model, unit tests, and a ρ = 0 regression test: about 3 h.
  - Simulator onset plus CRN tests: 4–6 h.
  - Runs: each world takes about 20 min per scenario on 2 workers, so 2 mains × (1 static + 2 onset worlds) ≈ 2–3 h with the solution cache. The T2 rerun takes minutes to an hour.
  - Total about 1.5–2 days.
- **Risk.**
  - Medium. It reopens D16 and staff question 2.
  - Some reviewers may say a canary bug cannot appear mid-rollout. Answer with the documented delayed-onset classes (leaks, time-based triggers), and note that the evidence for those classes was not gathered in this session.
  - A larger ρ makes SARSOP hold more on healthy releases and can cost speed.

### Gaps
- No source fetched in this session gives the base rate of delayed-onset canary faults, so ρ has no empirical anchor. It would be a swept assumption, like the in-flight cost (D15).
- The CUSUM minimax-optimality result (Lorden 1971; Moustakides 1986) is standard background but was not re-verified here, because the full texts were unreachable.
- The 3–5-window recovery estimate uses the main simulated model's KL, not IBM's calibrated per-window models, so the real T2 effect is unquantified until it is run.

---

## Online planning: is POMCP / DESPOT / sparse sampling over raw continuous telemetry worth adding as a row, and is it feasible in Python in the time?

### Takeaway
Probably not worth building a full online solver. Two calculations made here bound the possible gain, and that bound is the more valuable result for the paper:
- **Information.** The tuned 16-symbol alphabet keeps 76–82% of the per-window evidence that separates a mild bug from a healthy release. The fixed 9-symbol alphabet keeps 36–60%.
- **Value.** In the main scenario, the best any monitor could do (an oracle that sees the visible health exactly) beats SARSOP by only 0.48 outage-min / 100 at drift 0.0373 and 0.63 at drift 0.0746, against SARSOP's lead of 1.43 and 1.69 over SPRT. No online solver can add more than that in simulation.

If a row is wanted, the cheapest correct one needs no tree-search library: SARSOP's alpha vectors with an exact continuous-likelihood belief filter and a one-step lookahead (AFDM eq. 20.13, §22.2 forward search with offline leaf values). POMCP is the wrong tool for continuous observations; POMCPOW is Julia-only.

### Cited Findings
- **POMCP** (Silver & Veness, NIPS 2010) pairs a sampled particle belief with Monte-Carlo tree search and needs only a black-box simulator. — [NeurIPS 2010 poster page](https://neurips.cc/virtual/2010/poster/2145); [MIT DSpace record](https://dspace.mit.edu/handle/1721.1/100395).
- **POMCP with continuous observations** (Sunberg & Kochenderfer, POMCPOW, ICAPS 2018):
  - Every simulation creates a new observation node, so the tree is "too wide and shallow".
  - Double progressive widening alone is not enough: beliefs in the tree collapse to one particle, giving a suboptimal policy whatever the compute.
  - POMCPOW and PFT-DPW fix this by weighting particles with the observation density.
  - Sources: [arXiv 1709.06196](https://arxiv.org/abs/1709.06196v2); [AAAI/ICAPS PDF](https://cdn.aaai.org/ojs/13882/13882-40-17400-1-2-20201228.pdf) (search summaries; full text not fetched).
- **DESPOT** (Ye, Somani, Hsu, Lee, JAIR 58, 2017) searches a sparse tree of sampled "scenarios" and regularises policy size; the code is from the authors' NUS page. — [JAIR article](https://jair.org/index.php/jair/article/view/11043); [NIPS 2013 version](https://papers.nips.cc/paper/5189-despot-online-pomdp-planning-with-regularization).
- **pomdp_py** implements POMCP and PO-UCT (plus a naive exact value iteration). It installs with pip on Linux and macOS (Python 3.8+); the source build uses Cython. — [pomdp_py paper, arXiv 2004.10099](https://arxiv.org/pdf/2004.10099); [installation docs](https://h2r.github.io/pomdp-py/html/installation.html); [GitHub](https://github.com/h2r/pomdp-py).
- **AFDM.**
  - §22.2 Forward Search, eq. 22.1, p. 453: Q_d(b,a) = R(b,a) + γ Σ_o P(o|b,a) U_{d−1}(Update(b,a,o)), with leaf values from an offline method (Example 22.1 uses QMDP).
  - §22.4 Sparse Sampling, eq. 22.2, pp. 456–457, costs O(|A|^d m^d).
  - §22.5 MCTS, Algorithm 22.1, p. 458, names POMCP; §22.6 DESPOT, pp. 459–463.
  - Exercise 19.5, p. 398: rejection particle filters fail with continuous observations.
  - Source: [textbook_methods.md](<../Canary rollout POMDP project plan/textbook_methods.md>).
- **The observation model is analytically tractable.** A window's latency shift is Normal(δ_h, σ²/n + τ²) (`TelemetryParams.latency_se`). Its error count is a Binomial mixed over a log-normal rate, integrated on a fixed 3,201-point grid (`_error_tail`). An exact continuous likelihood P(k, shift | h) is therefore a product of two cheap terms. — [src/canary/models/observation.py](../../src/canary/models/observation.py) lines 58–150, 252–270.
- **Calculation 1 (this session; drift 0.0373 and 0.0746, error wobble 0.4628, 3e4 requests per window; 40,000 Monte Carlo regression windows per stage).** Expected log-likelihood ratio per window, regression against healthy, i.e. KL(reg‖healthy) in nats. "Raw" uses the exact continuous likelihood (± about 0.01).

  | stage | 9 symbols, drift 0.0373 | 16 symbols (tuned, α 0.3/0.0228) | raw | 9 symbols, drift 0.0746 | 16 symbols | raw |
  |---|---|---|---|---|---|---|
  | 1% | 0.21 | 0.49 | 0.60 | 0.17 | 0.40 | 0.48 |
  | 5% | 0.90 | 1.41 | 1.76 | 0.72 | 1.10 | 1.37 |
  | 10% | 1.27 | 1.88 | 2.38 | 1.03 | 1.48 | 1.89 |
  | 25% | 1.72 | 2.33 | 3.02 | 1.44 | 1.86 | 2.44 |
  | 50% | 1.93 | 2.54 | 3.30 | 1.63 | 2.05 | 2.70 |

  The 16-symbol alphabet keeps 76–82% of the raw evidence; the 9-symbol one keeps 36–60%. The prior-weighted mutual information I(H;O), which is dominated by the easy critical-vs-healthy contrast, is already 85–100% recovered by 16 symbols. Source: local calculation (scripts `kl_check.py`, `mi_check.py`) using the repo's `obs.symbol_probabilities` and `obs.sample_window`.
- **Calculation 2 (this session, drift 0.0373 main, P(bad) 5%, silent share 0.3, in-flight 0.005).** Value at the initial belief, in score units per release.
  - **Full information** (silent also revealed): 0.22807. The repo's QMDP/FIB value in `sweep_checks.json` is 0.22769; the 0.0004 difference, about 0.1 outage-min / 100, was not resolved.
  - **Visible-information oracle:** regression and critical revealed; silent indistinguishable from healthy, so that pair is planned open-loop. Value 0.21295.
  - **SARSOP lower bound:** 0.21134 (tuned alphabet).
  - **SPRT** (SARSOP minus its margin): 0.20646.
  - **Best open-loop "blind" plan** (ignores telemetry): 0.17702.
  - **In outage-min / 100:** oracle − SARSOP = 0.48; SARSOP − SPRT = 1.43; SARSOP − blind = 10.1.
  - **Share of the attainable gain over blind:** SARSOP 95.5%, SPRT 81.9%. At drift 0.0746 the oracle is unchanged, because it does not depend on the noise. SARSOP is 0.21082, so oracle − SARSOP = 0.63; SARSOP 94.1%, SPRT 78.0%.
  - Source: local calculation (`ceiling.py`) with the repo's `canary_pomdp` and `realistic_params`; SARSOP and SPRT numbers from [results/iter5/sweep_checks.json](../../results/iter5/sweep_checks.json).
- **SARSOP's simulated outcomes at the main settings.** 26 min to ship a healthy release, with 25 min the floor of one window per stage; 1.7–2.0% of mild bugs shipped; 0–0.1% of healthy releases rolled back. — [results/iter5_findings.md §1](../../results/iter5_findings.md).
- D35 already lists "an online solver on raw telemetry (POMCPOW)" as option (c). D48, D52 and D54 each deferred an online solver to future work. — [decisions.md](../../docs/decisions.md).

### Inferences
- **The headroom is tiny in simulation.**
  - Mild bugs are about 2.6% of releases (P(bad) 5% × 70% visible × 73% mild). SARSOP ships 1.7% of them, so catching all of them would save about 0.026 × 0.017 × 2.94 × 100 ≈ 0.13 outage-min / 100 at completion.
  - Healthy releases already ship within one window of the minimum.
  - Together with the 0.48–0.63 ceiling, a continuous-observation solver cannot change the simulated headline. It could only turn "SARSOP captures 94–96% of what is attainable" into about 97–98%.
- **The cheap, correct row if the user wants one: "SARSOP + exact filter + 1-step lookahead".**
  - Track the 4-health belief with the exact likelihood (Binomial–log-normal × Normal), not the symbol table.
  - Choose a = argmax_a R(b,a) + γ E_o[U_SARSOP(b')] (AFDM eq. 20.13, p. 412). Compute the expectation by sampling m ≈ 50–200 raw windows per health, or by quadrature. Use SARSOP's alpha vectors as U at the leaves (AFDM Example 22.1 does the same with QMDP).
  - The cost per decision is tiny (4-dimensional belief), so 1,500 × 4 evaluation episodes run in minutes to an hour in NumPy.
  - It is a heuristic: the leaf values come from the discretised model. It must be evaluated in simulation like every row, and it could come out slightly worse.
  - Effort 6–10 h including tests.
- **Do not use pomdp_py's POMCP for this.** With continuous observations it degenerates, as the POMCPOW paper explains. Discretising the observations for POMCP throws away the reason for using it. POMCPOW is in the Julia POMDPs.jl ecosystem, which the user ruled out (D1).
- **A depth-2–3 sparse-sampling search** (AFDM §22.4) over exact beliefs is feasible: (3 × m)^d nodes, e.g. m = 10, d = 2 gives 900 belief updates per decision. It is unlikely to beat the 1-step version, given the 0.5 outage-min ceiling.
- **The bound is the paper-worthy result.** Report the KL table (evidence kept per window) and the value ceiling (outage-min left on the table) as the answer to "does discretisation lose information?" (weakness 4, staff question 5). It costs about 2 hours to turn the scratch scripts into a committed script and table.
- **On real data the story differs.** The real-data failures (T1 latency offset, T2 noise) are model errors, not discretisation errors. A continuous-likelihood filter trusts the model more and would likely be more exposed to the steady 6–8% offset, not less.

### Gaps
- The value ceiling is an in-model number. The simulated telemetry return of SARSOP (0.21107 ± 0.0002 at drift 0.0373) is within 0.1 outage-min of its bound, so this matters little, but the oracle was not simulated.
- No measurement exists of what an exact-filter policy would do in the misspecified worlds or on T1–T2.
- The POMCPOW paper's quantitative results were not read (arXiv unreachable).

---

## Value-of-information and interpretability analyses that are cheap and impressive (policy maps, exact per-stage grid VI, ablations, sensitivity to P(bad))

### Takeaway
The single most valuable cheap addition is the **value ceiling / gain decomposition** from the previous section. It turns "SARSOP wins by 1.43" into "SARSOP captures about 95% of the value any monitor could get; the best tuned rule about 80%; the remaining 0.5 outage-min is all that is left". It runs in seconds per scenario and can be added to every sweep point and price.

Policy maps already exist (`figures/paper/iter5/policy_maps`). Most ablations already exist inside the sweep: silent share 0/0.7, in-flight cost 0/0.02, tuned vs fixed alphabet, P(bad) 15%. They need a compact table, not new runs.

An exact per-stage triangulated grid value iteration (AFDM §21.9) is an independent upper bound, cheap to build (about 4–6 h). But SARSOP's own gap is already below 0.05%, so it adds credibility rather than information: an appendix line.

### Cited Findings
- **AFDM §21.9 Triangulated value functions, pp. 445–447.** Freudenthal triangulation; grid size eq. 21.17 |B| = (m+n−1)! / (m!(n−1)!); interpolation eq. 21.18 over at most n+1 vertices; Algorithms 21.15–21.16. §21.10 lists triangulated value functions among the **upper bounds**. — [textbook_methods.md](<../Canary rollout POMDP project plan/textbook_methods.md>).
- Lovejoy (1991), "Computationally feasible bounds for partially observed Markov decision processes", *Operations Research* 39(1):162–175, builds grid-based upper and lower bounds; the grid is typically a uniform Freudenthal triangulation of the belief simplex. Secondary sources differ on which construction gives which bound. — [RePEc record](https://ideas.repec.org/a/inm/oropre/v39y1991i1p162-175.html); [Krishnamurthy tutorial, arXiv 1512.03873](https://arxiv.org/pdf/1512.03873); [arXiv 2206.14081 (constrained POMDP LP methods)](https://arxiv.org/pdf/2206.14081) (search summaries).
- **AFDM §21.3, p. 432:** the blind lower bound (Algorithm 21.5, eq. 21.6) is the value of committing to one action forever. **AFDM §14.4, pp. 289–292:** trade analysis and Pareto frontiers (Example 14.5 sweeps a reward weight). — [textbook_methods.md](<../Canary rollout POMDP project plan/textbook_methods.md>).
- **Existing analyses in the repo.**
  - `experiment.simplex_grid`, `disagreement` (share of simplex beliefs where SARSOP and tuned B7 choose differently), `policy_maps`, `belief_traces`, `check_rays` (non-monotonicity check), `information_by_stage`.
  - Paper figures: `figures/paper/iter5/{policy_maps, belief_traces_*, information_by_stage, sweep_margins, misspec_regret, cost_margins, pareto, real_false_alarms}`.
  - Sources: [src/canary/experiment.py](../../src/canary/experiment.py) lines 184–340; [scripts/make_figures.py](../../scripts/make_figures.py).
- **Existing one-knob sweeps that act as ablations** (iteration 5, 24 scenarios):
  - silent share 0 and 0.7; in-flight cost 0 and 0.02; error wobble 0 / 0.64 / 0.93; drift 0 / 0.0746 / 0.34; requests 1e4 / 1e5; P(bad) 0.15.
  - Tuned minus fixed-alphabet SARSOP: +0.44 ± 0.12 and +0.70 ± 0.14 outage-min / 100 in the mains.
  - Wrong-model worlds also vary P(bad) to 0.0167 and 0.1.
  - Sources: [results/iter5/noise_fit.json](../../results/iter5/noise_fit.json); [results/iter5_findings.md §1–3](../../results/iter5_findings.md).
- Staff question 1 asks how to show the POMDP is worth it against a tuned SPRT. Option (b) is to "decompose the gain into belief tracking (B7) vs lookahead". — [docs/staff-questions.md #1](../../docs/staff-questions.md).
- Calculation 2 above: SARSOP captures 95.5% / 94.1% of the attainable gain over blind deployment, SPRT 81.9% / 78.0%; the ceiling is 0.48 / 0.63 outage-min / 100 above SARSOP.

### Inferences
- **Extension A, the gain decomposition ("waterfall"). Rank 1 overall.**
  - **Steps, each in outage-min / 100 at both mains:**
    1. blind (ignore telemetry: the best open-loop plan);
    2. best documented default;
    3. best tuned rule;
    4. B7 belief threshold (belief tracking, no lookahead);
    5. SARSOP with the fixed 9 symbols;
    6. SARSOP with tuned symbols;
    7. visible-information oracle;
    8. full information (silent revealed; unattainable by any monitor).
  - **What it answers:**
    - steps 3 → 4: the value of a belief;
    - steps 4 → 6: the value of planning (lookahead) plus a better alphabet;
    - steps 6 → 7: everything any better solver or continuous observations could add;
    - steps 7 → 8: the cost of silent faults, a monitoring limit no policy can remove.
  - **How:**
    - The ceilings come from value iteration on the stage chain with health known, or with healthy and silent merged into one open-loop mixture: about 40 lines; the scratch `ceiling.py` already does it.
    - Policy rows use existing simulated returns (`results/iter5/sweep_table.csv`).
    - Report the "share of attainable gain captured" = (V_policy − V_blind) / (V_oracle − V_blind). Use the simulated return for the policy rows and the exact value for the ceilings, and state that the two differ by under 0.1 outage-min.
  - **Effort:** 3–5 h, including a figure in `make_figures.py`. Compute: seconds per scenario.
  - **Risk:** low. Define "blind" carefully: the best open-loop plan with the stage observed, not AFDM's single-action blind bound. It reframes the headline.
- **Extension B, ceiling across sweeps and prices.** The same calculation over all 24 sweep points and 18 prices shows where headroom exists, e.g. heavy error wobble and P(bad) 15%. Effort: about 1 h on top of A.
- **Extension C, exact per-stage grid value iteration (independent upper bound).**
  - **Structure to exploit:** the stage is observed and moves only forward. Solve backward from the 50% stage. At each stage, iterate U_c(b) = max{ R(b,prog) + γ Σ_o P(o|b) U_{c+1}(b'), R(b,hold) + γ Σ_o P(o|b) U_c(b'), R(b,rollback) } to a fixed point on a Freudenthal grid over the 4-health simplex (n = 4).
  - **Grid size:** m = 20 gives 1,771 points per stage; m = 40 gives 12,341. Each backup needs |O| = 16–17 interpolations per action, so vectorised NumPy runs in seconds.
  - **Check:** grid value ≥ SARSOP upper ≥ SARSOP lower, at b0 and on the existing simplex grid.
  - **Effort:** 4–6 h with a Tiger-style test, using a 2-state toy and the closed form.
  - **Value:** "a hand-written exact method agrees with SARSOP to within X" removes any doubt about the binary. That doubt is already low (gap < 0.05%; FIB and QMDP ordering checked in `bounds_ordered`). An appendix line, not a headline.
- **Extension D, structural check against Krishnamurthy's results.** On the existing policy maps, overlay the 50% contour of P(visible bad) and test that the rollback region is convex per stage, by sampling segments between rollback beliefs on the 40-grid. This connects to the QCD literature at almost no cost (about 2 h). The known near-tie non-monotone band (D21) should be reported as the exception, with its size in score units.
- **Extension E, P(bad) sensitivity curve.** Today there are 3–4 P(bad) points (0.0167 world, 0.05 main, 0.1 world, 0.15 sweep).
  - A 6-point curve (0.01, 0.02, 0.05, 0.10, 0.15, 0.25) at both drifts is 10 new scenarios at about 20 min each on 2 workers, about 2–4 h of computing with the cache.
  - Report the margin and the share of attainable gain against P(bad).
  - Medium-low value: the existing points already show the margin scales with P(bad).
- **Extension F, ablation table from existing results** (no compute):
  - no silent state (silent share 0);
  - no in-flight cost;
  - fixed vs tuned alphabet;
  - B7 (no lookahead);
  - plus the misspecification row "plan as if errors were clean" (wobble 0 world).
  
  Present as Δ margin in outage-min / 100 with paired intervals. About 1–2 h. It answers "which model component matters" from data already committed.

### Gaps
- The visible-information oracle assumes regression and critical are revealed at time 0, before any canary exposure, so it is a strict upper bound. A tighter but still unattainable bound, "revealed after the first window", was not computed.
- The 0.0004-unit discrepancy between the computed full-information value and the repo's QMDP value was not resolved. It could be a QMDP iteration cap or a convention at b0, and should be checked before publishing the full-information step.
- Whether graders value the grid upper bound was not established. Staff question 12 recorded the decision to stop at SARSOP + QMDP/FIB.

---

## Robustness: robust / ambiguity-aware POMDP, a mixture over drift parameters, or Bayesian updating of the noise parameters online

### Takeaway
A full robust POMDP (worst case over an ambiguity set; Osogami 2015, Nakao et al. 2021) has no off-the-shelf solver and is too big for 12 days.

The cheap, principled alternative is to put the uncertain parameter into the hidden state (the Bayes-adaptive idea of Ross, Chaib-draa and Pineau): for example, a hidden "canary offset ∈ {0, +6%}" or "drift regime ∈ {quiet, IBM-like}" factor. That stays a small discrete POMDP (4 × 2 × 7 = 56 states) that SARSOP solves in seconds to minutes, and it targets exactly the largest measured fragility: wrong healthy baseline, steady canary slowdown, and T1's latency failure.

The industry answer to the offset is design, not modelling: Kayenta and Spinnaker deploy a fresh baseline cluster beside the canary. The paper can cite that as the operational fix at zero cost.

### Cited Findings
- **Osogami (2015)** formulates a robust POMDP in which uncertain parameters lie in an ambiguity set and policies are judged against the worst-case model. The robust value function is convex in the belief, and the paper gives value-iteration methods. **Nakao, Jiang and Shen (DR-POMDP)** use moment-based ambiguity sets over transition and observation distributions, prove a piecewise-linear convex value function, propose a heuristic search value iteration, and report policies more robust than standard POMDPs and less costly than robust POMDPs on epidemic control. — [Nakao et al., arXiv 1906.05988](https://arxiv.org/pdf/1906.05988); [Optimization Online](https://optimization-online.org/2019/06/7251/); description of Osogami via [arXiv 2609.12007 (robust POMDP for lung-cancer screening)](https://arxiv.org/pdf/2609.12007) (search summaries; Osogami's paper itself not retrieved).
- **Bayes-adaptive POMDPs (Ross, Chaib-draa, Pineau, NIPS 2007; JMLR 2011)** fold uncertainty about T and O into the state as experience counts (S′ = S × T × O counts), so the agent plans the trade-off between learning the model, identifying the state and gaining reward. Applied to learning observation models online in dialogue systems. — [NIPS 2007 paper](https://www.cs.mcgill.ca/~jpineau/files/sross-nips07-bapomdp.pdf); [JMLR 2011](https://www.jmlr.org/beta/papers/v12/ross11a.html); [Png, Pineau, Chaib-draa](https://www.cs.mcgill.ca/~jpineau/files/png-jstsp12-final.pdf).
- **Canary practice (Kayenta / Spinnaker).** Compare the canary against an **equivalent baseline deployed at the same time**, not against long-running production. Production instances have run longer, and cache warm-up, heap size and load balancing skew the comparison. Matching deployment time, instance count and traffic isolates the code and config version as the only difference. — [Spinnaker canary best practices](https://spinnaker.io/guides/user/canary/best-practices/) (page not fetchable here; via search summary); [Google Cloud blog, "Canary analysis: lessons learned and best practices from Google and Waze"](https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze); [InfoQ on Kayenta, 2018](https://www.infoq.com/news/2018/04/kayenta).
- **AFDM.**
  - §14.3 Robustness analysis, pp. 288–289: keep the planning model simple; "our evaluation model can be as complex as we can justify".
  - §19.2, p. 383: when models are uncertain, use "more diffuse distributions to help prevent overconfidence".
  - §14.5, pp. 291–294: adversarial analysis finds the most likely failure trajectory.
  - Source: [textbook_methods.md](<../Canary rollout POMDP project plan/textbook_methods.md>).
- **SARSOP's fragilities** (regret against SARSOP re-solved in the true world, iteration 5): wrong healthy baseline 4.2 / 1.9; canary steadily slower (post hoc) 3.4 at drift 0.0373; planning as if errors were clean 2.4 / 0.7; weaker mild bugs 1.8 / 1.5; IBM-sized drift 1.8. T1: the latency channel fires 53–97% on real healthy windows against 30% simulated, because of a steady 6.0–7.7% canary slowdown. — [results/iter5_findings.md §3–4](../../results/iter5_findings.md).
- D48, D52 and staff question 21: modelling the persistent canary offset was deferred, waiting for staff advice. — [decisions.md](../../docs/decisions.md); [docs/staff-questions.md #21](../../docs/staff-questions.md).

### Inferences
- **Extension G, hidden canary-offset factor (rank 4).**
  - **Model:** state = (health, offset ∈ {0, +6%}, stage). The offset is static per rollout and adds to every health's latency shift. Its prior comes from data: the share of Wikimedia weeks with a steady offset is 3 of 4 (D37 and the iteration 4 notes); the size comes from weeks B–D (5.3–7.7%).
  - **Code:** a loop over offset in `canary_pomdp`; `symbol_probabilities` called with the shifted δ; the stage index arithmetic (`state_index`, `% C` in the simulator) needs care, because it assumes 4 healths × C stages.
  - **Effort:** model 4 h; simulator and policies 4–6 h (every baseline uses the original model, and `state_index` assumptions are spread around).
  - **Compute:** solves of a 56-state model are probably still under minutes, not measured. Mains plus the D37 world plus a T1 rerun take a few hours.
  - **Expected effect:**
    - the latency channel is down-weighted until errors corroborate;
    - SARSOP's regret in the "canary slower" world should fall;
    - T1's latency flags would still fire, since they are symbol rates, but the policy's rollbacks on healthy windows would fall;
    - in the clean main world SARSOP pays a premium, losing some mild-bug detection, because +5% latency is now ambiguous.
  - **Report:** the premium in the main world and the regret reduction in the D37 world, in outage-min / 100; real-window rollback rate on weeks C/D.
  - **Risk:** medium-high in the time; post hoc with respect to T1. Identifiability is weak within one rollout: an offset and a regression's latency are the same signal, so only the error channel separates them.
- **Extension H, drift-regime mixture.** The same machinery with τ ∈ {0.037, 0.34} as a hidden factor. Its value is IBM-type robustness: the policy learns, within the rollout, that the environment is noisy and discounts latency. Lower priority than G, because the misspecification regret for IBM-sized drift (1.8) is smaller than the baseline and offset regrets (3.4–4.2).
- **Not recommended in the time:**
  - a true robust or DR-POMDP: it needs a custom robust value iteration (Osogami) or a conic heuristic search (Nakao), with no Python solver found;
  - online empirical-Bayes updating of τ, s and the healthy baseline across releases: a good future-work item. The fit already shows the parameters vary 10-fold between sources, which motivates it.
- **Zero-cost framing for the paper.** The worst real-data failure (T1 latency) is the problem industry tools avoid with a same-age baseline cluster. Stating that the model assumes a Kayenta-style baseline, and that Wikimedia compares against an older main fleet, explains T1 without a rerun. The misspecification table already reports what it costs when the assumption fails (D37 world).

### Gaps
- No base rate was found for how often real canaries run against a same-age baseline versus long-running production.
- The solve time of a 56-state SARSOP model was not measured. It is expected to be small given 0.4–31 s for 21 states, but that is unverified.
- Osogami (2015) was not retrieved directly; its description comes from a secondary source.

---

## Statistical rigor: paired confidence intervals, multiple comparisons, effect sizes with common random numbers, pre-registration

### Takeaway
The simulated comparisons are already in good shape: paired 95% intervals under common random numbers (CRN), a tuning/evaluation seed split, oracle tuning as an unfair-to-SARSOP check, and pre-registered test worlds. The main margins are about 13 standard errors from zero, so any multiple-comparison correction leaves the headline unchanged.

The gaps that a careful grader could hit are:
1. real-data intervals that treat correlated windows as independent (already flagged in the iteration 5 caveats);
2. "tie" used as if it meant "equal", which it does not, since an interval containing 0 can also mean too few episodes;
3. no correction stated across about 70 margin intervals;
4. tuning-seed variance not in the intervals.

Each fix costs hours, not days.

### Cited Findings
- **Equivalence testing.**
  - TOST (two one-sided tests; Schuirmann 1987, *J. Pharmacokinetics and Biopharmaceutics* 15(6):657–680) takes non-equivalence as the null; rejecting both one-sided tests concludes the difference is within a pre-set margin.
  - "A non-significant result alone does not show an effect is absent."
  - Tutorial: Lakens, Scheel and Isager (2018), *AMPPS* 1(2):259–269.
  - Sources: [Cornell CSCU equivalence notes](https://cscu.cornell.edu/wp-content/uploads/equiv.pdf); [TOSTER vignette, CRAN](https://cran.r-project.org/web/packages/TOSTER/vignettes/IntroductionToTOSTER.html).
- **Project statistics as they stand.**
  - "±" is a 95% paired interval; every policy sees the same simulated telemetry; 1,500 evaluation releases per health state.
  - Main margins +1.43 ± 0.21 and +1.69 ± 0.20.
  - Ties: error wobble 0 (+0.15 ± 0.15, +0.14 ± 0.15); stronger mild bugs (+0.22 ± 0.22); wrong healthy baseline (+0.39 ± 0.96); post-hoc slowdown (−0.61 ± 0.78).
  - Real-data intervals treat windows as independent; neighbouring windows are correlated, so those intervals are too narrow.
  - Source: [results/iter5_findings.md](../../results/iter5_findings.md) (units, §1–3, caveats).
- Seeds: baselines tuned on seed 1001 and reported on seed 2002, with paired differences (D12). The alphabet is picked on SEED_TUNE (D35). Oracle tuning on the evaluation seed is a deliberately unfair check (D33). — [decisions.md D12, D33, D35](../../docs/decisions.md).
- `summarise` computes the SE as `ret.std(ddof=1) / sqrt(n)`; `paired_difference` gives the paired difference. — [src/canary/simulate.py](../../src/canary/simulate.py) lines 173–220.
- AFDM §14.1, p. 282: besides the mean, report the variance, the 5th percentile, or the mean below the 5th percentile (a tail-risk view). — [textbook_methods.md](<../Canary rollout POMDP project plan/textbook_methods.md>).
- T2's 175 runs per policy are 25 incidents × 7 data centres, so runs within an incident are not independent. — [results/iter5_findings.md §5](../../results/iter5_findings.md).

### Inferences
- **Extension I, statistics package (rank 2; about 6–8 h; compute minutes, except item 5).**
  1. **Multiplicity.** State the family (2 mains + 22 other sweep points + 28 worlds + 16 other prices ≈ 68 margins) and report Holm–Bonferroni-adjusted verdicts, or simultaneous intervals at z ≈ 3.4 (Bonferroni, 68 two-sided tests at 5%). The main margins (z ≈ 13) survive. Re-count the "wins" under the adjusted rule and report the count, e.g. "N of 68 survive". This needs no reruns: the SEs are in the tables.
  2. **Equivalence for ties.** Pre-state a practically negligible margin, e.g. ±0.5 outage-min / 100: about the visible-oracle headroom, or one third of the main margin. Run TOST on every "tie". Many ties will turn out underpowered (e.g. +0.39 ± 0.96), and saying so honestly is better than "tie". The same applies to the T2 claim "SARSOP is no better than the best rule": TOST on the detection-rate difference with clustered SEs.
  3. **Clustered or block intervals on real data.**
     - T2: cluster bootstrap by incident (resample the 25 incidents with their 7 runs).
     - T1: moving-block bootstrap over windows, with blocks of about 12 windows (1 h), or a block length chosen from the autocorrelation; the lag-1 autocorrelation is about 0.12 in Zenodo (D20), but Wikimedia was not measured.
     - Recompute the real/simulated firing-rate ratios and their pass/fail at [1/3, 3].
     - The T1 latency ratio of 3.02 at week D, drift 0.0746, sits right on the line, so its interval matters.
  4. **Proportions.**
     - Wilson intervals on the percentages, e.g. mild bugs shipped 1.7% vs 6.2%.
     - The denominator is the number of regression episodes (1,500 per health state), so 1.7% is about 25 releases.
     - Paired binary outcomes under CRN: McNemar's test, or a paired difference of proportions.
  5. **Tuning-seed variance.** Repeat the baseline and alphabet tuning on 2–3 more tuning seeds for the two mains only, about 20 min each on 2 workers, 1–2 h in total. Report the spread of the margin. This shows the win does not hinge on one lucky tuning draw.
  6. **Tail metric (AFDM §14.1).** Add the 95th percentile of per-release harm or minutes-to-ship. It is cheap from the existing episodes, if they are stored per episode; otherwise it needs a rerun of the evaluation only.
- **Pre-registration.** Say plainly which results are confirmatory: the pre-registered worlds, T1–T4 as specified. Say which are post hoc: the D37 slowdown world, the T2 incident-start variant, and any hazard or offset extension. Any new extension should get a one-paragraph pre-registration committed before its runs, as `docs/plans/iteration-5-preregistration.md` was.

### Gaps
- Whether per-episode returns are stored in the committed results (needed for tail metrics and McNemar without reruns) was not checked.
- The autocorrelation of Wikimedia canary-minus-main windows (needed to pick a block length) is not in the files read for these notes.
- No course-staff guidance was found on which multiple-comparison treatment they expect (staff question 11 asks about statistics generally).

---

## Which extensions would change the paper's headline versus just adding a row? (ranked list)

### Takeaway
Two extensions change what the paper can claim:
- **The value ceiling / gain decomposition (A).** It reframes the result as "about 95% of attainable value, against about 80% for the best rule", and it bounds what any better solver could add.
- **The onset hazard (2).** It is the only way to address the real-incident weakness inside the model, but it probably improves T2 rather than reversing it.

The statistics package (I) changes how the existing headline is stated (adjusted wins, ties tested for equivalence, honest real-data intervals). The rest add rows or appendix checks. Given 12 days to the freeze, the recommendation is **A + I for certain, 2 if the user reopens D16, then C/D or G only if time remains.** The online solver should be reported as a bound, not built.

### Cited Findings
- Freeze and process: freeze by Mon 30 Nov; no new experiments without agreement; an online solver was deferred in D48, D52 and D54; D16 forbids delayed onset. — [decisions.md D16, D52, D54](../../docs/decisions.md); [docs/handover.md §5–6](../../docs/handover.md).
- A full iteration rerun takes about 12 hours (D56). One main scenario including tuning takes about 20 min; single SARSOP solves take 0.4–31 s. — [decisions.md D56](../../docs/decisions.md); [results/iter5/sweep_checks.json](../../results/iter5/sweep_checks.json).
- Calculation 2 (this session): oracle headroom 0.48 / 0.63 outage-min / 100; share captured SARSOP 95.5% / 94.1%, SPRT 81.9% / 78.0%. Calculation 1: the 16-symbol alphabet keeps 76–82% of the regression evidence per window.
- The IBM result is a tie, and post hoc the simple rules detect 3–6 times as many incidents — [results/iter5_findings.md §5](../../results/iter5_findings.md).

### Inferences
Each entry gives what it adds to the argument, how to do it, effort and compute, risk, and how to report it.

1. **A + B. Value ceiling and gain decomposition** (AFDM §21.1–21.3 bounds, §14.4).
   - **Adds:** a headline-level reframing; answers staff question 1(b) and weakness 4 (how much discretisation or a better solver could add).
   - **How:** VI on the stage chain for health-known and healthy+silent-merged ceilings, plus existing simulated returns; a waterfall figure.
   - **Effort:** 4–6 h; compute seconds.
   - **Risk:** low.
   - **Report:** outage-min / 100 per step, and "% of attainable gain captured" per policy, across mains, sweeps and prices.
2. **I. Statistics package** (Holm/Bonferroni, TOST for ties, cluster/block bootstrap on T1–T2, Wilson intervals, tuning-seed spread).
   - **Adds:** credibility; replaces "tie" with "equivalent within ±X" or "underpowered"; fixes a stated caveat.
   - **Effort:** 6–8 h; compute minutes, plus 1–2 h for the tuning seeds.
   - **Risk:** low. Some current "ties" become "inconclusive". Some T1 pass/fail verdicts may flip at the [1/3, 3] boundary (the 3.02 case).
   - **Report:** adjusted win count out of about 68; TOST p-values; real-data intervals.
3. **2. Onset hazard (Shiryaev-style change point inside the POMDP)** (AFDM §19.2; Krishnamurthy stopping-time POMDPs).
   - **Adds:** fixes the D55 mechanism; ties the paper to the quickest-detection literature; an exploratory T2 rerun.
   - **Effort:** 1.5–2 days; compute 3–4 h.
   - **Risk:** medium. Needs D16 reopened. The T2 rerun is post hoc. It likely does not beat B1 or Kayenta on IBM, because the noise mismatch remains.
   - **Report:**
     - premium in the static world (outage-min / 100);
     - in onset worlds: % of late bugs caught, minutes from onset to rollback, % of healthy releases rolled back;
     - T2: % detected at an equal false-alarm rate.
4. **G. Hidden canary-offset factor (Bayes-adaptive-style parameter-as-state).**
   - **Adds:** targets the T1 latency failure and the largest misspecification regrets (3.4–4.2).
   - **Effort:** 1–1.5 days; compute a few hours.
   - **Risk:** medium-high (state-index assumptions, weak identifiability, post hoc).
   - **Alternative at zero cost:** cite the Kayenta/Spinnaker same-age baseline practice as the operational fix, and keep the D37 world as the measured cost.
   - **Report:** main-world premium and D37-world regret reduction in outage-min / 100; healthy-window rollback rate on Wikimedia weeks C/D.
5. **D + F. Structural check and ablation table** (Krishnamurthy convex stopping set; existing sweeps).
   - **Adds:** interpretability, and a link to theory; the ablation answers "which component matters" from committed data.
   - **Effort:** 3–4 h; no compute.
   - **Risk:** low.
   - **Report:** Δ margin per removed component (outage-min / 100); convexity violations as a share of simplex segments, with their size in score units.
6. **C. Exact per-stage triangulated grid VI upper bound** (AFDM §21.9, Lovejoy 1991).
   - **Adds:** an independent check of the SARSOP binary; appendix level.
   - **Effort:** 4–6 h; compute seconds.
   - **Risk:** low. It may reveal small interpolation gaps that need explaining.
   - **Report:** grid bound vs SARSOP bounds at b0, in outage-min / 100.
7. **E. P(bad) sensitivity curve.**
   - **Adds:** a smooth curve instead of 3–4 points.
   - **Effort:** 1–2 h of code; 2–4 h of compute.
   - **Risk:** low.
   - **Report:** margin and % of attainable gain against P(bad).
8. **Continuous-observation row (exact filter + 1-step lookahead on SARSOP leaves; AFDM eq. 20.13, §22.2).** Only if the user wants the row. The ceiling says the gain is at most 0.48–0.63 outage-min / 100 in simulation.
   - **Effort:** 6–10 h; compute about 1 h.
   - **Risk:** may underperform, and is more exposed to the latency offset on real data.
   - **Do not** use pomdp_py POMCP: it degenerates with continuous observations; POMCPOW is Julia-only.

Sequencing suggestion within the freeze:
- Days 1–2: A, B and I. No reruns needed, apart from the tuning-seed spread.
- Days 3–5: extension 2, if the user reopens D16, with a short pre-registration first.
- Remaining slack: D/F, then C. Leave G and the continuous row as named future work, unless 2 is declined and time allows G.

Each one needs a decision entry (D57+) and, for 2 and G, a pre-registration commit before running. The prose that reports them must be the student's own (D7).

### Gaps
- All effort estimates are judgement from reading the code, not measured. The cloud container's restarts (handover §2.8) can stretch wall-clock time. Use `CANARY_SOLUTION_CACHE`.
- Whether the course staff reward extra analyses over a cleaner write-up is not known. The rubric material was not re-read for these notes.
