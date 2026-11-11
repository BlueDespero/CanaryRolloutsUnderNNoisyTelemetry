# Iteration 0-1 pitfalls and diagnostics for the canary-rollout POMDP

Scope: modelling, reward, observation-model, solver, evaluation-statistics and comparison-fairness pitfalls that a first iteration of the 21-state canary POMDP should check for. Each item gives why it matters (with a source), how to detect it in Iteration 0/1 (a concrete test, plot or number), and what to do if it fires. It extends the six early-warning checks in the Iteration 0-1 plan (`C:\Users\cezar\.claude\plans\ticklish-waddling-hopper.md`).

Conventions:
- **AFDM** = *Algorithms for Decision Making* (local `docs/dm.pdf`). Pages are printed pages; PDF page = printed + 22. AFDM citations are taken from the already-verified map in `research_notes/Canary rollout POMDP project plan/textbook_methods.md`. I did not re-open the PDF for this note.
- **"Inference (mine)"** marks my own reasoning or arithmetic, not a statement from a source. Most of the project-specific diagnostics are, necessarily, inferences built on cited general principles.
- Research was cut short by a usage limit. Three fetches failed: the Krishnamurthy tutorial body, SARSOP `doc/Usage.txt` and Lovejoy (1987). Claims that depend on them are in the Gaps sections.

Numbers used below come from the plan: γ = 0.95; prior (0.85, 0.11, 0.04); completion +1, regression at 100% −0.3, critical at 100% −1, false rollback −0.01, hold −0.002/step; R = 1e5 requests/window; error rates 0.1% / 0.5% / 5%; observation floor 1e-6; `max_steps` = 50; 1,000 episodes per policy.

---

## 0. Prioritised catalogue (summary table)

Priority: **P1** = run in Iteration 0/1 before trusting any number; **P2** = run in Iteration 1 before the status-update claims; **P3** = schedule for Iteration 2-3.

| # | Pri | Pitfall | Iteration 0/1 detector | If it fires |
|---|---|---|---|---|
| R1 | P1 | Completion reward makes a false rollback cost ≈ 1, not 0.01 (opportunity-cost double counting) | Compute the effective cost ratio Q(b=healthy, progress) − Q(healthy, rollback) at each stage and compare it with critical-escape cost | Decide which you mean. Either drop the +1 and charge delay/rollback explicitly, or report the effective ratio, not the nominal one |
| R2 | P1 | γ, not the −0.002 hold cost, is the real delay penalty (each hold step costs ≈ (1−γ)·V ≈ 0.04-0.05) | Re-solve with hold cost 0 and with 10× hold cost. If the policy does not change, the hold cost is inert | Treat γ as a modelling parameter. Sweep γ ∈ {0.9, 0.95, 0.99}, or use γ ≈ 0.99 and put the delay into explicit costs |
| R3 | P1 | Hold as procrastination: discounting rewards postponing a certain loss | Policy at belief vertex "critical with certainty" at each stage must be **rollback**, never hold | Add per-step exposure cost while a bad release sits at a stage; check that the exposure cost exceeds (1−γ)·|terminal penalty| |
| R4 | P1 | Reward leaks from absorbing terminals (non-zero reward or non-self-loop in `.pomdpx`) | Assert all alpha-vector entries ∈ [min R/(1−γ), max R/(1−γ)]. More sharply: |α(terminal)| < 1e-9. Hand-check U(b0) for B0 against exact policy evaluation | Fix the writer: terminal self-loop, R = 0 for every action, a single deterministic observation |
| M1 | P1 | Problem collapses to per-stage two-hypothesis SPRT, which is Wald-Wolfowitz optimal | Compare SARSOP with tuned B6/B7 per true health. Repeat with critical merged into regression (2-state) | Lean on cross-stage planning, the 3-way state and asymmetric costs; add latent onset |
| M2 | P1 | Observation timing: model uses O(o \| a, s′); the simulator draws telemetry from the pre-transition stage (or vice versa) | Unit test: after "progress" from 5% the observation must be drawn at 10%. Check that model-consistent MC matches α·b0 | Make the planning model and simulator share one `observe(h, stage_after, a)` function |
| M3 | P1 | Rollback/terminal emits informative observations | Assert O(· \| rollback, ·) is identical across health states | One "terminal" symbol |
| O1 | P1 | Belief collapse from near-zero bin masses (floor 1e-6 dominates the likelihood ratio) | Report max over bins of \|log LR\| per stage. Values > ~10 mean one window decides everything | Raise the floor to the evaluation simulator's contamination rate (e.g. 1e-3), or add a background-incident symbol |
| O2 | P2 | Discretisation throws away most information at small stages | I(H; O \| c) for each stage: binned vs fine reference | Re-bin on LLR; move cut points per stage |
| O3 | P2 | Double counting (overlapping windows, error/latency correlation assumed independent, autocorrelation) | Posterior calibration plot: among episodes with P(critical) ≈ p at decision time, the fraction truly critical should be ≈ p | Coarser/merged symbols, a tempered likelihood, or longer windows |
| S1 | P1 | `.pomdpx` ordering/transposition bug | Round-trip test (write → parse → compare arrays). Permutation-invariance test. Asymmetric "tell-tale" toy | Fix the writer |
| S2 | P1 | Bound ordering violated | Assert SARSOP LB ≤ SARSOP UB ≤ FIB ≤ QMDP at b0; also exact per-stage VI on a 3-symbol alphabet within [LB, UB] | Stop and debug. One of the models differs from the others |
| S3 | P1 | MC return ≠ α·b0 | Model-consistent MC (symbols sampled from the O matrix) within ±1.96 SE of LB | Discount/time-index mismatch, b0 mismatch or writer bug |
| S4 | P2 | Truncation bias from `max_steps` = 50 | γ^50 = 0.077, so the bias is up to 0.077·max\|V\|. Report the fraction of episodes truncated | Raise to ≥ 200 steps (γ^200 ≈ 3.5e-5) or bootstrap with α·b at truncation |
| E1 | P1 | Too few critical episodes (≈ 40 in 1,000) | MCSE of escape rate = √(p(1−p)/n_crit) | Stratify by true health: a fixed N per health, re-weighted by the prior |
| E2 | P1 | CRN broken by diverging trajectories | Correlation of per-episode returns between policies; Var(diff) vs Var(A) + Var(B) | Index noise by (episode, stage, visit-count), not by global step |
| E3 | P1 | Baselines tuned on the evaluation seeds (in-sample) | Tune on seed set A, report on disjoint seed set B; report the in-vs-out gap | Always split seeds |
| E4 | P2 | Unequal information (baselines see raw telemetry, POMDP sees bins, or vice versa) | Write down an information-set table per policy | Give B7/B6 the same binned stream as SARSOP, and also report a raw-telemetry variant |
| E5 | P2 | Evaluating only in the planning model (verifies the solver, not the decision) | Three evaluation modes: model-consistent, generative, misspecified | Report all three; the headline is generative |
| I1 | P2 | Non-monotone/fragmented policy maps (bug or real?) | Ray test along P(critical) at each stage: count action switches | Check the observation order (MLR); if not explained, suspect a bug or an unconverged LB |

The detail for each item follows, organised by the key questions.

---

## 1. Modelling: does the problem have value-of-information structure, or does it degenerate into a sequential test / myopic rule?

### Takeaway
With static health and i.i.d. windows, each stage is a classical sequential hypothesis test. For two simple hypotheses, Wald's SPRT minimises expected sample size for given error rates under both hypotheses. A POMDP can beat a well-tuned SPRT/belief-threshold rule only through cross-stage planning (progress is a costlier but more informative "test"), the 3-way hidden state, asymmetric and stage-dependent costs, and stage-dependent observation quality. So the Iteration 1 table must be read per health state against B6/B7, not only against B0/B1.

### Cited Findings
- Wald and Wolfowitz (1948), "Optimum Character of the Sequential Probability Ratio Test", *Ann. Math. Statist.* 19:326-339. Among all sequential tests with error probabilities no larger than a given SPRT's, the SPRT has the smallest average sample number under both H0 and H1 — [Encyclopedia of Mathematics: SPRT](https://encyclopediaofmath.org/wiki/Sequential_probability_ratio_test); [Project Euclid](https://www.projecteuclid.org/euclid.aoms/1177730197)
- The optimality covers only the two simple hypotheses; it "will not carry over to values of θ other than θ0 and θ1" — [TU Berlin FSI notes on SPRT](https://platform.commit.tu-berlin.de/en/book/fsi/chapter/ch04/section/s01) (secondary teaching source)
- The project plan already flags the caveat: within a stage, each decision is a sequential hypothesis test, and the POMDP can beat a well-tuned B6 only via cross-stage planning, the 3-way state, asymmetric costs and stage-dependent observation quality. A latent-onset variant is the minimal extension that makes "hold" valuable in its own right — [plan report](../../reports/Canary%20rollout%20POMDP%20project%20plan.md)
- Stopping-time POMDPs (stop/continue) have structural results. Under monotone-likelihood-ratio (MLR) conditions the stopping set is convex and the optimal policy is monotone in the MLR order; in the two-state case the stopping set is an interval, so only a threshold needs computing. The proofs use submodularity and lattice programming — [Krishnamurthy, "Structural Results for POMDPs", arXiv:1512.03873](https://arxiv.org/abs/1512.03873) (abstract only); [Krishnamurthy, *Partially Observed Markov Decision Processes*, Cambridge](https://www.cambridge.org/core/books/partially-observed-markov-decision-processes/partially-observed-markov-decision-processes-structural-results/7AC009B75F74F5F69A2D858959E671C9). These come from search snippets of the book/tutorial pages; I could not read the theorem conditions.
- QMDP "assumes full observability after the first step", so it "can poorly approximate the value of information-gathering actions" but "can perform well in problems where the optimal policy does not include costly information gathering" — [AFDM §21.1, pp. 427-429](../../docs/dm.pdf)
- Crying baby: the infinite-horizon solution never sings (the information action), while some finite-horizon versions do (Fig. F.10, Fig. 20.3). Whether an information action appears can depend on horizon/discount — [AFDM App. F.7, Fig. 20.3](../../docs/dm.pdf)
- "We can make stationary policies account for time by incorporating time as a state variable" (p. 135). Terminal rewards need the horizon in the state (p. 617 fn. 8) — [AFDM §7.1, App. F.8](../../docs/dm.pdf)
- Real fault data argue against purely static manifestation. Wikimedia in-rollout blockers surfaced 38% / 46% / 16% at groups 0/1/2, and postmortems show intermittent and trigger-dependent faults — [plan report, citing Wikimedia train-stats and Cloudflare 2025](../../reports/Canary%20rollout%20POMDP%20project%20plan.md)

### Inferences
- **M1 (degeneracy test).** Diagnostics, each with its trigger:
  1. Solve a 2-health version (merge critical into regression with a cost of 0.04/0.15·(−1) + 0.11/0.15·(−0.3), so expected costs match). If SARSOP ≈ tuned B7 (myopic belief threshold) within paired CI there, but separates in the 3-health version, the 3-way state is the source of the advantage. Report that as a result.
  2. Per stage, compare SARSOP's hold region with an SPRT whose boundaries are fitted to SARSOP's own boundaries along the healthy↔regression edge of the simplex. If they coincide, "the POMDP rediscovers the SPRT", which is fine but must be stated honestly.
  3. Compute ΔV = U_SARSOP(b0) − U_B7(b0) by exact/MC evaluation. If ΔV is below 1-2 paired SEs at all 3 prior points, fire the plan's "B1 matches SARSOP" fallback.
- **Cross-stage value (what to look for).** The optimal policy should sometimes *progress under uncertainty* to get a stronger test at a larger share. Diagnostic: at stage c, find beliefs where SARSOP progresses while B7 (one-step) holds or rolls back. If no such beliefs exist, cross-stage planning brings nothing and the claim must be dropped.
- **Static vs time/load-dependent faults.** With static health and stage-dependent signal, "hold" at stage c only buys another i.i.d. sample from the same test. A latent-onset model (health switches from "latent" to "manifest" with a hazard per step, or above a load threshold) is the cheapest way to give bake time intrinsic value. Iteration 1 should leave a hook for it (a `T` that is not identity on health) even if it is not used.
- **Information state vs observation history.** For a static hidden state the belief is a sufficient statistic, *but only if windows are conditionally independent given (h, c)*. Any autocorrelation (§3 below) breaks this, and then the history carries information the belief ignores (or double counts).
- **Time in the state.** If any cost depends on elapsed time (an SLA deadline, a "max 2 hours per stage" rule, the Flagger N-failure counter), the 21-state model is not Markov in it. Then either add a hold-count to the state (a few values per stage) or accept that baselines using counters have information the POMDP lacks.

### Gaps
- Exact theorem conditions (TP2 observation kernel, submodular costs) for the multi-action, 3-state case were not read. Whether progress/hold/rollback with 10 unordered observation symbols satisfies them is unknown. See §5.
- No source found that states the "POMDP vs tuned SPRT" bound for staged rollouts specifically.

---

## 2. Reward design and discounting (stopping-problem pitfalls)

### Takeaway
In a stopping problem with absorbing terminals and γ = 0.95, the discount factor dominates the explicit delay cost, and a completion reward turns every rollback into an opportunity loss. Both effects can silently invert the intended cost ratios. Hold can also be used to *postpone* a certain loss. Check all three in Iteration 1 with vertex tests and cost-ablation re-solves.

### Cited Findings
- Utility is "unique up to a positive affine transformation" — [AFDM §6.1-6.2, p. 113](../../docs/dm.pdf). In a discounted problem with absorbing zero-reward terminals, adding a constant to rewards is *not* harmless, because a constant per step changes the relative value of stopping early vs late. (Inference (mine) applying the textbook statement; the affine invariance holds for one-shot lotteries.)
- Additive reward normalised against the worst outcome (critical at 100% = −1) is the textbook-endorsed design — [DMU15 §3.1.6, pp. 61-63](https://web.stanford.edu/group/sisl/public/dmu.pdf)
- R(s, a, s′) must be converted to R(s, a) = Σ T(s′|s, a) R(s, a, s′) — [AFDM §7.1 fn. 2, p. 134](../../docs/dm.pdf)
- Terminal states are absorbing with zero reward (Ex. 20.5; Ex. 7.5) — [AFDM, pp. 154, 425](../../docs/dm.pdf)
- A Bellman residual δ bounds the value error by δγ/(1−γ) — [AFDM §7.5, p. 142](../../docs/dm.pdf)
- Past AA228 project P1 set a 10× cost "arbitrarily" with no sensitivity check — [AA228 2018 final39](https://web.stanford.edu/class/aa228/reports/2018/final39.pdf)
- ACAS X tuning: "the cost of alert could be increased to reduce the number of alerts but at the expense of decreased safety". Design parameters must be tuned against several metrics with explicit weights — [DMU15 §10.5.3, p. 271](https://web.stanford.edu/group/sisl/public/dmu.pdf)

### Inferences (all arithmetic mine)
- **R1. False rollback is not −0.01.** If a healthy release earns +1 on reaching 100%, rolling it back at stage c forfeits ≈ γ^(steps to 100%) ≈ 0.95^k (0.77 from stage 1 with 5 progresses). The effective false-rollback cost is ≈ 0.78-0.96, not 0.01. The effective critical-escape : false-rollback ratio is then ≈ 1 : 0.8, not 100 : 1. This will make the policy *reluctant* to roll back and may be why it holds a lot.
  - **Detector:** print Q(e_healthy, progress) − Q(e_healthy, rollback) at each stage from the SARSOP/FIB alpha vectors (e_h = vertex belief).
  - **Fix:** decide whether the +1 represents "value of shipping" (then keep it and say so) or not (then use 0 at completion and keep the −0.01 rollback cost). Both are defensible, but the paper must report the *effective* ratios.
- **R2. γ is the delay cost.** One hold step multiplies all future value by γ. With V ≈ +0.8 for a healthy release, one hold costs ≈ (1−γ)·0.8 = 0.04, which is **20×** the explicit −0.002.
  - **Detector:** re-solve with hold cost ∈ {0, −0.002, −0.02}. If the policy maps and U(b0) barely move for the first two, the explicit cost is inert.
  - **Fix:** sweep γ ∈ {0.9, 0.95, 0.99} in Iteration 1 (three extra SARSOP solves), and report "policy is (not) sensitive to γ". Alternatively set γ = 0.99 and carry delay entirely in the explicit cost so units are interpretable (error-budget minutes).
- **R3. Hold as procrastination.** For a release known to be critical, rolling back now costs −0.01 (plus residual exposure). Holding forever costs Σ γ^t·(per-step exposure at stage c) = exposure/(1−γ). If per-step exposure × 20 < 0.01, *holding forever beats rolling back*. Likewise, deferring a −1 at 100% by k holds shrinks it to −γ^k.
  - **Detector:** vertex test. At every stage, π(e_critical) must be rollback and π(e_regression) must be rollback; π(e_healthy) must be progress (never hold, never rollback). Also simulate the policy with health = critical and an *uninformative* observation model (all bins equal). It must not hold forever: check the `max_steps` truncation rate.
  - **Fix:** exposure cost per step while bad and deployed ≥ (1−γ)·|critical penalty| ≈ 0.05·share-weighted. Or give the terminal penalty as a per-step exposure stream so postponement does not help.
- **R4. Reward leakage at terminals.** If 100% is absorbing but the +1 is attached to the *state* (R(s_100, ·) = 1) rather than the transition into it, value = 1/(1−γ) = 20.
  - **Detector:** assert max α ≤ max_{s,a} R(s,a) + small slack for a stopping problem whose reward is paid once. Assert α(terminal states) == 0. Also the BAWS/blind lower bounds must be finite.
- **Units.** Keep one unit (fraction of a critical incident, or error-budget minutes). Write a test that the reward table's extreme entries match the `CanaryParams` source notes.
- **Prior-to-cost interaction.** With P(critical) = 0.04 and a critical escape at −1, the expected critical loss under a never-rollback policy is −0.04, the same order as one hold step (R2). Expect the solution to be very sensitive to γ and prior at the plan's default values. This is a reason the "do conclusions flip across prior points?" check is P1.

### Gaps
- I found no source specific to "discount-induced procrastination" in POMDP stopping problems. The R2/R3 arguments are my derivation from the Bellman equation.

---

## 3. Observation model: discretisation, zeros, timing, double counting, planning vs evaluation mismatch

### Takeaway
The observation model is where a 21-state POMDP is most likely to be wrong in ways that make it look *too* good: floored bins create huge likelihood ratios, independent-product bins and autocorrelated windows double count evidence, and evaluating in the same discretised model the planner used verifies only the solver. Diagnose with per-stage likelihood-ratio and mutual-information tables plus a calibration plot in Iteration 1.

### Cited Findings
- "Avoid assigning zero probability to observations, just in case our belief, transition, or observation models are incorrect" — [AFDM Ex. 19.9, p. 400](../../docs/dm.pdf)
- When models are uncertain, "use simplified models with more diffuse distributions to help prevent overconfidence, which leads to brittleness in the state estimates" — [AFDM §19.2, p. 383](../../docs/dm.pdf)
- A strong wrong prior "can lead to poor state estimates, even after many observations" — [AFDM §19.1, p. 379](../../docs/dm.pdf)
- The belief update uses O(o | a, s′), the *post-transition* state (eq. 19.7) — [AFDM §19.2, p. 383](../../docs/dm.pdf)
- Naive-Bayes conditional independence: "if these conditional independence assumptions do not hold, then we can add the necessary directed edges between the observed features" — [AFDM §3.2, p. 48](../../docs/dm.pdf)
- Planning model simple, evaluation model "as complex as we can justify"; evaluate on deviating environments (stress testing) — [AFDM §14.3, pp. 288-289](../../docs/dm.pdf)
- Inspection of the Zenodo Online Boutique artifact found lag-1 autocorrelation 0.98-0.997 in 1-second latency, healthy per-second errors zero in ≥ 99.7% of seconds, and several-fold baseline shifts between runs — [plan report](../../reports/Canary%20rollout%20POMDP%20project%20plan.md)
- Likelihood-ratio quantisers are optimal for a broad class of detection problems — [Tsitsiklis 1993](https://dspace.mit.edu/handle/1721.1/3163?show=full). Observations inducing the same decision can be merged losslessly — [Hoey & Poupart, IJCAI 2005](https://mlanthology.org/ijcai/2005/hoey2005ijcai-solving)
- The book gives no error bound for discretising continuous observations and no bin-count guidance — [textbook_methods.md §5 Gaps](../Canary%20rollout%20POMDP%20project%20plan/textbook_methods.md)

### Inferences (diagnostics mine)
- **O1. Belief collapse / floor-dominated likelihoods.** At 50% share and 5% vs 0.1% error rate, the critical z-statistic is enormous, so P(">4" | healthy) is ~0 and gets floored to 1e-6. One "severe" window then gives LR ≈ 1e6 for critical vs healthy. That is fine if true, but in the generative/misspecified simulator any background incident produces that symbol under healthy, and the policy will roll back a healthy release on one window.
  - **Detector:** a table of max_o |log O(o|h,c) − log O(o|h′,c)| per stage. Values above log(1e3) ≈ 7 mean a single window can override the prior. Also count episodes where the belief moves > 0.9 in one step.
  - **Fix:** set the floor to the evaluation model's contamination rate (e.g. 1e-3), or add a "both arms elevated" symbol (differencing vs control).
- **O2. Discretisation loss.**
  - **Detector:** I(H; O | c) per stage for the 10-symbol alphabet vs a fine (e.g. 50×50) reference; report the % retained. Expect the 1% stage to retain little; that is legitimate (and is what makes progress-to-learn valuable), but losing it to bad cut points is not.
  - **Second detector:** execute the SARSOP policy with the *exact continuous* likelihood in the belief update (plan-with-bins, update-with-densities, textbook_methods §5 option 2). A large return change means discretisation matters.
- **O3. Double counting.** Three sources:
  1. Sliding/overlapping windows reuse requests.
  2. Error and latency bins modelled as a product when, under critical, they co-move: if O is built by MC from a joint generator the product issue disappears, but if O = O_err × O_lat it does not.
  3. AR(1) load/latency correlation across windows.
  - **Detector (calibration):** in generative simulation, bin decision-time beliefs P(bad) into deciles and plot the empirical fraction truly bad. Points below the diagonal mean overconfidence (double counting). A second detector is the false-rollback rate in a generative model with AR(1) ρ ∈ {0, 0.5, 0.9}.
  - **Fix:** temper the likelihood (raise O to a power < 1, an effective-sample-size correction), lengthen windows, or use canary-minus-control differencing.
- **M2. Action-dependent observations and timing.** Decide and test:
  - (a) after **progress** from c to c′, the observation is generated at c′ (matches O(o|a,s′));
  - (b) after **hold** at c, a fresh window at c;
  - (c) after **rollback**, a deterministic "terminal" symbol;
  - (d) the *first* decision at stage 1: is there an observation before the first action? If b0 is the prior with no stage-1 window, the first action is chosen blind. Make sure the simulator and `.pomdpx` agree.
  - **Detector:** a deterministic unit test with a known seed asserting which stage's distribution generated each symbol. Also run the S3 test (MC ≈ α·b0). A timing mismatch shows up as a systematic bias.
- **No-data symbol.** At R = 1e5 the 1% stage still gets 1,000 requests, so "no data" may never fire in the planning model and becomes a dead symbol (harmless but wasteful). If it fires only in the evaluation model (low-traffic hours), the planner has never valued it. Detector: P(no-data | c) table. Merge it if it is always < 1e-4.
- **E5. Planning-vs-evaluation mismatch.** Use three evaluation modes:
  - **(i) Model-consistent:** sample symbols from the O matrix. This is the solver check (S3).
  - **(ii) Generative:** simulate requests → compute z → bin with the same code. This checks how O was built.
  - **(iii) Misspecified:** AR(1), Negative-Binomial counts, latent onset, background incidents.
  - In Iteration 1 only (i) and (ii) are needed. A big (i)-(ii) gap means O was computed wrongly (e.g. a normal approximation to the binomial at small counts).

### Gaps
- No source quantifies how much autocorrelation is left after aggregating to 1-5 minute windows for canary-style data. It must be measured in Iteration 2.

---

## 4. Solver correctness (SARSOP via `.pomdpx`, QMDP, FIB, belief filter)

### Takeaway
Treat SARSOP as a black box that must pass the same invariants as the hand-written code:
- Tiger/crying-baby reproduction.
- Bound ordering QMDP ≥ FIB ≥ UB ≥ LB at b0.
- Model-consistent MC ≈ α·b0.
- Invariance under state/observation permutation.
- Vertex sanity actions.

Most `.pomdpx` bugs (ordering, transposition, b0, terminals) are caught by a round-trip test and a deliberately asymmetric toy.

### Cited Findings
- APPL/SARSOP takes POMDP or POMDPX input and writes a policy file; tools are `pomdpsol` (solve), `pomdpsim` (simulate, e.g. `--simLen 100 --simNum 1000 --policy-file out.policy`), `pomdpeval` (evaluate), `polgraph` (`.dot` policy graph) and `pomdpconvert` (POMDP→POMDPX). Format docs are `doc/POMDPX/PomdpxFileFormat.pdf` and the schema `doc/POMDPX/Pomdpx.xsd` — [AdaCompNUS/sarsop README](https://github.com/AdaCompNUS/sarsop)
- Release notes: v0.94 fixed a bug where "terminal states are not correctly recognized in some model". For MOMDP intra-slice dependencies, "Only edges fully observable state X to partially observable state Y are allowed". The Visual Studio port "is experimental" and "may behave differently from its Linux counterpart" — [AdaCompNUS/sarsop README](https://github.com/AdaCompNUS/sarsop)
- SARSOP: Kurniawati, Hsu, Lee, RSS 2008 — [paper PDF](https://www.comp.nus.edu.sg/~leews/publications/rss08.pdf). It builds on the HSVI idea of upper/lower bounds with gap-driven exploration from b0 — [AFDM §21.8 fn. 11, pp. 442-444](../../docs/dm.pdf)
- QMDP is an upper bound only after convergence or if initialised with an upper bound (p. 429). FIB is "no looser than" QMDP (p. 430). PBVI/point-based lower-bound alpha vectors stay lower bounds (pp. 433-434). The QMDP *policy's* realised value does not exceed the optimal one (p. 429 fn. 4) — [AFDM §21.1-21.4](../../docs/dm.pdf)
- Belief update returns uniform if the observation has zero likelihood (Alg. 19.2) — [AFDM p. 384](../../docs/dm.pdf)
- Exact policy evaluation for discrete models: U^π = (I − γT^π)^(−1) R^π (eq. 7.10). Controllers (threshold baselines on discrete symbols) can be evaluated exactly via eq. 23.1 — [AFDM §7.2, §23.1](../../docs/dm.pdf)
- Published Tiger values: SARSOP bounds 19.3711/19.3721 at γ = 0.95, and 1.933 at γ = 0.75, already reproduced on this machine — [plan report](../../reports/Canary%20rollout%20POMDP%20project%20plan.md)
- Morris et al.: "include methods with known properties as checks"; errors "are often detected when results are unexpected"; "start small and specific for one repetition, then build and generalise, including plenty of built-in checks" (§4.2) — [Morris, White, Crowther 2019, Stat Med (PMC6492164)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6492164)

### Inferences (tests mine)
- **S1. `.pomdpx` export bugs.** Typical failure modes: state/observation index order differing between the writer's enumerations and the `<ValueEnum>` lists; the `T`/`O` conditional-table parent order (the `<Parent>` order defines the instance index order); transposed s/s′; b0 written over all stages instead of only stage 1; terminal not a self-loop. Tests:
  1. **Round-trip:** write `.pomdpx`, parse it back with an independent ElementTree reader into T, O, R, b0, and compare with `np.allclose`.
  2. **Tell-tale toy:** a 3-state model where only state 2 emits observation 1, and only action 1 moves 0→1. Mistakes show up as a different optimal action at a vertex.
  3. **Permutation invariance:** permute states/observations randomly, re-solve, and compare U(b0) and the permuted policy.
  4. **Factored vs flat:** if stage is declared fully observed (MOMDP), compare with a flat 21-state encoding. U(b0) must agree within the gap.
- **Policy-file parsing.** SARSOP's XML policy holds alpha vectors tagged with an action and (for MOMDP) the value of the observed variable. Selecting α by the wrong observed-variable value, or using action *indices* from a different enumeration order, gives a plausible-looking but wrong policy. I could not verify the attribute names (Usage/format docs not fetched); from memory the vectors carry `action` and `obsValue` attributes.
  - **Test:** for each stage, max_α α·b computed by the parser must equal SARSOP's reported LB at b0 (stage 1), and the parsed action at vertices must pass the vertex test.
- **S2. Bound-ordering assertion at b0** (and also at the 3 vertices of each stage simplex and at a 66-point grid per stage): LB ≤ UB ≤ FIB ≤ QMDP. Also include **exact per-stage VI with pruning** on a 3-symbol alphabet as an independent reference, which must lie in [LB, UB]. A violation means two code paths are using different models.
- **S3. MC ≈ α·b0.** Run 10,000 model-consistent episodes, discounted with the *same* γ, rewards indexed from t = 0, starting at b0 with the first decision before (or after) the first observation exactly as in the model. Requirement: |MC − LB| < 1.96 SE + gap. An error of a factor γ points to an off-by-one discount. An error close to the gap size is fine.
- **QMDP/FIB sanity.** QMDP should never hold in the 21-state model (no value of information under full observability; [AFDM §21.1](../../docs/dm.pdf)). If QMDP holds, the model has a hold-specific reward or transition bug.
- **Convergence of hand-written QMDP/FIB.** Iterate until the Bellman residual δ satisfies δγ/(1−γ) < 1e-6 (= 19·δ at γ = 0.95), not a fixed number of sweeps ([AFDM §7.5](../../docs/dm.pdf)).
- **Numerical precision.** Beliefs after many windows can underflow (products of 1e-6). Update in log space, or renormalise every step and clip to [1e-300, 1]. SARSOP's own precision: set `--precision` (target gap at b0) and a time limit, and report the final gap. Also print every float in `.pomdpx` with `repr`/17 significant digits so rows still sum to 1 after parsing. Detector: a row-sum check in the round-trip test.
- **Benchmarks before the canary model:** Tiger γ = 0.95 (19.37) and γ = 0.75 (1.933), plus crying baby (AFDM App. F.7, γ = 0.9), whose infinite-horizon policy never sings — a perfect test that SARSOP and FIB agree on "no information action".

- `pomdpsol` options from `doc/Usage.txt`:
  - "run ends when target precision is reached. The target precision is 1e-3 by default".
  - `--timeout`: "There is no time limit by default". `--memory` likewise has no limit by default.
  - `--randomization`: "Randomization is off by default".
  - `--policy-interval`: writes intermediate policies.
  - The solver is "an anytime algorithm" and writes the policy on timeout, memory limit or Ctrl-C.
  - `pomdpsim`/`pomdpeval` take compulsory `--simLen`, `--simNum` and `--policy-file`, and print the "Expected Total Reward". `--srand`: the seed "is the current time by default". `--output-file` writes the simulation trace.
  - Source: [SARSOP doc/Usage.txt](https://raw.githubusercontent.com/AdaCompNUS/sarsop/master/doc/Usage.txt)

### Inferences (SARSOP tooling, mine)
- **A free independent check:** run `pomdpsim`/`pomdpeval` on the same `.pomdpx` and `.policy` with `--srand` set. Its expected total reward should match both the SARSOP lower bound and the project's own model-consistent MC (S3). If `pomdpsim` agrees with the bound but the Python MC does not, the bug is in the Python simulator, belief filter or policy parser, not in the writer.
- **Make runs reproducible:** always pass `--srand`, because the default seed is the clock. Pass `--precision` explicitly: the default 1e-3 is an absolute gap, which is large relative to rewards of order 0.01. Pass `--timeout`, because otherwise the solver can run indefinitely if the gap does not close.
- **Precision is absolute, not relative.** The plan's exit criterion "relative gap < 1e-3" must be computed by the project from the printed bounds. With U(b0) possibly near 0 (costs and rewards cancel), a relative gap can blow up, so report the absolute gap too.
- **Watch for timeouts.** A timeout still writes a policy, so a run that hit the time limit looks like a success. Parse the final bounds and assert that the gap is ≤ the target.

### Gaps
- SARSOP's console output columns were not verified: Usage.txt does not describe them. Read `doc/POMDPX/PomdpxFileFormat.pdf` (and `doc/FAQ.txt`) before writing the policy parser.
- I did not verify how SARSOP treats a state it recognises as terminal (the v0.94 fix). The safest choice is the explicit zero-reward self-loop already in the plan.

---

## 5. Policy structure and interpretation: what plots and sanity behaviours reveal bugs

### Takeaway
For a stopping problem with a static hidden state, the optimal policy should look like nested threshold regions on each stage's 2-simplex, ordered progress → hold → rollback as P(bad) rises. Deviations are either a real effect of an unordered observation alphabet or a bug. A ray test and vertex tests make this checkable in minutes.

### Cited Findings
- U*(b) is piecewise-linear and convex (eq. 20.12); policy regions need not be connected (machine replacement, Fig. F.11) — [AFDM §20.3, App. F.8](../../docs/dm.pdf)
- Stopping-time POMDP structural results: under MLR conditions the optimal policy is monotone and the stopping set convex, with a threshold in the two-state case. The tools are submodularity and stochastic dominance on the belief space — [Krishnamurthy, arXiv:1512.03873](https://arxiv.org/abs/1512.03873); [Cambridge book chapters](https://www.cambridge.org/core/books/partially-observed-markov-decision-processes/monotonicity-of-value-function-for-pomdps/FD9B6124421EEDD5AA4E7C7EB626B6E1) (snippet-level)
- Once a policy is threshold-type, only threshold beliefs need storing — [Krishnamurthy search snippet, arXiv:1701.00179](https://arxiv.org/pdf/1701.00179)
- State-conditioned evaluation plots (metric vs start state for optimal vs heuristic) show where each policy is risky — [AFDM Ex. 14.2, p. 284](../../docs/dm.pdf)

### Inferences (diagnostics mine)
- **I1 vertex tests (P1, a unit test on every solver output):** at every non-terminal stage:
  - π(e_healthy) = progress;
  - π(e_critical) = rollback;
  - π(e_regression) = rollback. With −0.3 at 100% against −0.01 for a rollback, it must be rollback. If the +1 completion reward is also forfeited by rolling back (R1), recompute: rolling back a known regression costs −0.01, and progressing it to 100% costs about −0.3·γ^k plus exposure. So rollback should still win; if it does not, the reward table is wrong.
- **Ray test (monotonicity):** for each stage and each of ~20 rays from e_healthy toward points on the regression–critical edge, evaluate π at 200 points and count action changes. Expected: ≤ 2 switches, in order progress → hold → rollback. More switches, or rollback → progress, means one of:
  - (a) an unconverged lower bound (sparse SARSOP alpha set in that region: check the alpha count and re-solve at tighter precision);
  - (b) an observation alphabet that is not MLR-ordered (no-data, or latency-high/error-low symbols);
  - (c) a bug.
  - Report the count as a figure caption fact.
- **Prior monotonicity:** lowering P(bad) in b0 should not slow the rollout. Expected steps to 100% for healthy releases should be non-increasing as the prior on healthy rises. Test at the 3 prior points.
- **Stage monotonicity:** later stages carry more exposure, so the rollback region should not shrink as c increases for fixed b (inference; it may fail because tests are stronger at larger c). Plot the region areas per stage.
- **Plots to produce in Iteration 1:**
  1. Per-stage ternary maps with action regions, SARSOP and B7 side by side, plus QMDP.
  2. Belief trajectories for 20 episodes per true health, overlaid on the maps.
  3. The P(bad) at rollback histogram per true health.
  4. "Stage reached" bar charts per health (blast radius).

### Gaps
- I could not confirm whether the MLR/TP2 conditions extend to a 3-action, 3-state stopping problem with a 10-symbol alphabet. The ray test is therefore a diagnostic, not a theorem check.
- Lovejoy (1987) monotonicity results could not be retrieved (the search failed under the usage limit).

---

## 6. Evaluation statistics (episodes, CRN, rare events, tuning, paired tests)

### Takeaway
1,000 unstratified episodes per policy gives about 40 critical episodes. That is too few to estimate escape rates or to separate policies on the safety metric. Stratify by true health with fixed per-health counts, use a seed-indexed CRN design whose correlation you actually verify, compute paired differences with their own SE, choose n from a target Monte Carlo SE, and tune every baseline on a seed set disjoint from the reporting set.

### Cited Findings
- MCSE formulas: proportion (coverage, power, any rate) √(p̂(1−p̂)/n_sim). Mean/bias √(Σ(θ̂ᵢ−θ̄)²/(n_sim(n_sim−1))). Required n_sim = p(1−p)/MCSE_req². Worked: 95% with MCSE 0.5% needs 1,900; the worst case p = 0.5 needs 10,000 — [Morris et al. 2019 §5.3, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC6492164)
- Simulate data once and apply every method to it, so "methods are matched on the same generated data"; the MCSE of comparisons depends on the correlation between methods (Table 6). Compare methods within a repetition (§7.2) — [Morris et al. 2019 §4.3, §7.2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6492164)
- Seed handling: "set the seed at the beginning, once and only once", "store the state of the random-number generator often". Re-seeding per repetition from a shared vector can make datasets overlap. Use separate streams in parallel. Some packages reset seeds internally — [Morris et al. 2019 §4.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6492164)
- Define the ADEMP structure up front (Aims, Data-generating mechanisms, Estimands, Methods, Performance measures). Record failures as missing with reasons — [Morris et al. 2019 §3, §4.2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6492164)
- SE = σ̂/√n, 95% CI ±1.96 SE (eq. 14.5). Relative SE for small probabilities (eq. 14.6); the book's example: 3 collisions in 10^4 runs, relative error 0.578. Importance sampling (eq. 14.12) with a proposal that "must not assign zero likelihood to any trajectory to which P assigns positive likelihood". Biasing the initial state distribution is common — [AFDM §14.1-14.2, pp. 285-288](../../docs/dm.pdf)
- Overall metric = Σ_s f_state(s) b(s) (eq. 14.4), i.e. evaluate per initial state and weight by the prior — [AFDM §14.1](../../docs/dm.pdf)
- Past project P5 (Roomba) tuned in-sample on 10 seeds. The out-of-sample score fell from 1.0 to 0.5 — [AA228 2018 final183](https://web.stanford.edu/class/aa228/reports/2018/final183.pdf). P6 had all solvers hit the ceiling, so the comparison could not discriminate — [AA228 2019 final133](https://web.stanford.edu/class/aa228/reports/2019/final133.pdf)
- ACAS X: "Estimated risk depends strongly on the distribution of the encounters represented by the model" — [DMU15 §10.5.1](https://web.stanford.edu/group/sisl/public/dmu.pdf). ACAS X validation leans on large fast-time encounter simulation, and sensor/pilot variability got limited attention (NLR critique) — [NLR report](https://reports.nlr.nl/server/api/core/bitstreams/c035ba8d-d0bc-47c7-8b61-f497e21cf504/content) (search snippet). Adaptive stress testing searches for failure trajectories, including *differential* failures where one system fails and the other does not — [NASA NTRS 20190002185](https://ntrs.nasa.gov/citations/20190002185) (search snippet)

### Inferences (numbers mine)
- **E1. Stratify by health (the cheapest rare-event fix, and exactly eq. 14.4).** Run N_h episodes with the true health fixed to each h, and report the overall metric as Σ_h b0(h)·mean_h. This targets the same estimand as prior sampling, with no IS weights.
  - For an escape rate p ≈ 2% under critical with MCSE 0.5%: n = 0.02·0.98/0.005² ≈ 784 critical episodes.
  - For a false-rollback rate ≈ 5% with MCSE 0.5%: n ≈ 1,900 healthy episodes.
  - **Iteration 1 recommendation:** 2,000 episodes per health state per policy. That is 6,000 per policy, seconds in NumPy.
  - Use AFDM §14.2 importance sampling only if a sub-event (e.g. a critical escaping past 25%) is < 1e-3.
- **E2. CRN that actually correlates.** Policies diverge (one holds, one progresses), so a single global RNG stream desynchronises after the first different action. Design: per episode, draw the health, then pre-generate a noise table `U[stage, visit_k]` (uniforms for the binomial/latency draws at the k-th window spent at that stage). Any policy at (stage c, k-th visit) sees the same telemetry.
  - **Detector:** report corr(G_SARSOP, G_B) per health and Var(G_A − G_B) vs Var(G_A) + Var(G_B). If the correlation is ≈ 0, CRN is not working.
  - Use `np.random.SeedSequence(root).spawn(n_episodes)` for independent per-episode streams (Morris §4.1 on overlapping seeds).
- **Paired comparison.** Report Δ = mean(G_A − G_B) ± 1.96·SD(diff)/√n per health and overall, and declare "tie" only when the CI covers 0 *and* the CI half-width is below a practically meaningful Δ (e.g. 0.01 = one false rollback). Otherwise the "do policies tie?" check can fire just because of low power.
- **E3. Tuning leakage.** Grid-tune B1 (k, N), B6 (α, β), B7 (θ) on seeds 0..9,999 (tuning set), and report on seeds 1,000,000+ (test set). Report both the tuned-in-sample and test numbers for the best baseline. A gap > 2 SE means the grid is overfitting noise. Also apply the same budget to SARSOP's design knobs (γ, costs) if they are tuned.
- **Exact evaluation as a cross-check.** B0, B1 (counter policies on discrete symbols) are finite-state controllers, so their value can be computed exactly via eq. 23.1 on the product (counter × state) chain. The MC estimate must match within SE. This is a free test of the simulator.
- **Ceiling/floor check (P6 failure mode).** If every policy has escape rate 0 and false rollback 0 per health, the scenario is too easy. Fire the plan's "smaller effects, more noise, lower R" fallback. **Number to check:** the per-window probability that a single 1% window separates regression from healthy. The plan report computes ~56% detection for "alarm at ≥ 5 errors" at 1%. If the 5% stage already separates cleanly, all sensible policies will tie.
- **Report the failure/truncation rate** (episodes hitting `max_steps`) per policy as a "missing" category (Morris §4.2), not silently as returns.

### Gaps
- I did not find a source on CRN design for policies whose trajectories diverge. The `U[stage, visit]` design is my construction.
- The Morris et al. §8 reporting guidance was not read (truncated fetch).

---

## 7. Comparison fairness and what textbooks / application papers explicitly warn about

### Takeaway
The explicit textbook warnings are:
- Zero-probability observations and overconfident models (AFDM §19.1-19.2, Ex. 19.9).
- QMDP undervaluing information (§21.1).
- PBVI/point-based bounds valid only over covered beliefs (§21.4).
- Evaluating on richer/deviating models, stress testing and rare events (§14.2-14.3).
- Trade-off curves over weights instead of single numbers (§14.4).
- Risk estimates depending on the scenario distribution (DMU15 §10.5.1).

Fairness pitfalls specific to this project are information asymmetry, tuning budget asymmetry and comparing a reward-optimised POMDP with baselines on that same reward only.

### Cited Findings
- Robustness: evaluate "on environments that deviate from the model assumed when optimizing the policy". Planning models should be simple "to prevent overfitting to potentially erroneous modeling assumptions" — [AFDM §14.3, pp. 288-289](../../docs/dm.pdf)
- Trade analysis: sweep the reward weight to get the optimised family's Pareto curve and compare with threshold families. The book's conclusion favours DP "at least in the way we defined them" (threshold policies) — [AFDM §14.4, pp. 289-292](../../docs/dm.pdf)
- Adversarial analysis finds the most likely failure trajectory (eq. 14.15, Alg. 14.1) — [AFDM §14.5](../../docs/dm.pdf)
- PBVI's converged value "will not necessarily be optimal because B typically does not include all beliefs reachable from the initial belief" — [AFDM §21.4, p. 434](../../docs/dm.pdf)
- ACAS X ran with QMDP-style execution on beliefs and *online costs* added at run time, and was tuned against weighted multi-metric objectives — [DMU15 §10.3-10.5](https://web.stanford.edu/group/sisl/public/dmu.pdf)
- Morris et al.: compared methods should be serious contenders targeting the same estimand (ADEMP "Methods") — [Morris et al. 2019 §3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6492164)

### Inferences
- **E4. Information-set table (write it in Iteration 1).** For each policy, list:
  - what it observes (binned symbol / raw counts / z-statistic);
  - whether it knows the prior;
  - whether it has memory (counter, belief);
  - whether it knows the stage.
  - B7 and B6 should consume the *same* symbol stream as SARSOP, so the comparison isolates lookahead. Flagger-style B1 naturally sees raw metrics: either feed it the binned version and say so, or give it raw metrics and also give SARSOP the continuous-likelihood belief update (textbook_methods §5 option 2).
- **Reward-vs-metric fairness.** Baselines are not optimising the POMDP reward, so winning on the POMDP's own discounted return is partly by construction. Always also report the operational metrics per health (false-rollback rate, escape rates, time to 100% for healthy, stage at rollback). Put the main claim on the Pareto plot (time-to-100% vs escape rate), where tuned baselines trace their own curve ([AFDM §14.4](../../docs/dm.pdf)).
- **Tuning budget parity.** If baselines get a grid of 30 settings, SARSOP should be shown at a comparable number of reward weightings, or the paper should state that its reward was fixed a priori.
- **Differential stress test (Iteration 3 hook).** Following ACAS X adaptive stress testing, search for telemetry sequences where SARSOP lets a critical release escape but B7 does not (and the reverse). Cheap version: log all such paired episodes under CRN and inspect five of them in Iteration 1.

### Gaps
- I did not read a medical-screening or maintenance POMDP review for its explicit validation warnings (the tool budget was exhausted by the usage limit). The ACAS X items above come from DMU15 and search-result snippets rather than full papers.

---

## 8. Additional early-warning questions to add to the plan's six (checklist form)

Each line is "question → number/plot → threshold that fires". All thresholds are my suggestions.

1. Is π(vertex) sane at every stage? → the vertex test → any failure fires (P1).
2. Is the false-rollback cost really ~0.01? → Q(e_healthy, progress) − Q(e_healthy, rollback) per stage → > 0.1 fires R1.
3. Does the explicit hold cost matter? → U(b0) and the hold-region area at hold cost 0 vs −0.002 → change < 1% means γ is the delay knob (R2).
4. Does the policy change with γ ∈ {0.9, 0.95, 0.99}? → ternary maps + steps-to-100% → a qualitative change means γ must be justified or swept.
5. Can one window decide? → max |log LR| per stage → > 7 fires O1.
6. How much information survives binning? → I(H;O|c) retained % per stage → < 70% at stages ≥ 5 fires O2.
7. Are beliefs calibrated in the generative simulator? → reliability diagram → points off-diagonal by > 0.1 fires O3.
8. Do the planning and generative simulators agree? → return of SARSOP in modes (i) vs (ii) → difference > 2 paired SE means O is mis-built.
9. Does the `.pomdpx` round-trip and permutation test pass? → `np.allclose` + U(b0) invariance → any failure fires S1.
10. Is the bound ordering at b0 and on per-stage grids respected, and does exact VI on a 3-symbol model sit in [LB, UB]? → assertions → any failure fires S2.
11. Is MC within 1.96 SE + gap of LB at 10,000 model-consistent episodes? → S3.
12. What fraction of episodes are truncated at `max_steps`? → > 0.5% fires S4/R3.
13. Are there ≥ 750 critical episodes per policy? → stratified counts → no means E1.
14. Is the CRN correlation between SARSOP and B7 returns > 0.5 within each health? → no means E2 is broken.
15. Does the best baseline's score drop on held-out seeds? → in vs out gap > 2 SE fires E3.
16. How many action switches does the ray test find? → > 2 on any ray means investigate I1.
17. Does SARSOP ever progress where B7 would hold/roll back (a cross-stage planning signature)? → count of beliefs on the grid → zero means cross-stage value is absent (M1).
18. Does the 2-health version tie with tuned B6/B7? → paired Δ CI → a tie means the advantage comes only from the 3-way state.
19. Are policies at the ceiling (escape = 0 and false rollback = 0 for all policies)? → yes means the scenario is too easy (P6 failure mode).
20. How many alpha vectors and how long did SARSOP take at precision 1e-4 vs 1e-3, and does the policy change? → a policy change means the gap is not yet small enough to trust the maps.
