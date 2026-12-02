# Content inventory for the canary POMDP paper (as of 18 Nov 2026, branch `iter-4`)

Facts, numbers, figure and table paths and decision IDs, arranged by the paper section they belong to. This file contains no paper prose (D7). All numbers are copied from the cited repo file. Anything I computed or judged myself is marked **(inference)**. Links are relative to this folder.

Abbreviations used below:
- **FOM:** full-outage minutes.
- **outage-min/100:** outage-equivalent minutes per 100 releases. 1 score unit = 2.94 FOM (D9), so 1 score unit = 294 outage-min/100 (`MIN100 = 294.0` in `scripts/make_figures.py`).
- **±:** a 95% paired interval under common random numbers.
- **"Mild bug":** the figures' name for the model's "regression" state. The tables and code say "regression".

---

## Q0. Section-by-section inventory

### Takeaway
The iteration 5 results (P(bad) 5%, refitted noise, two co-equal mains at drift τ = 0.0373 and 0.0746) are the headline. Iterations 3–4 (P(bad) 15%) are one robustness row. Each section's facts, figures, decision IDs and pre-registered/post-hoc labels are listed below.

### Cited Findings

#### Abstract (facts only)
- **Problem:** the progress/hold/rollback decision in a staged canary rollout, modelled as a POMDP with hidden release health and an observed stage. It is solved offline with SARSOP and compared with tuned industry rules — [CLAUDE.md](../../CLAUDE.md); [canary.py](../../src/canary/models/canary.py).
- **Headline margin (simulation):** SARSOP minus the best tuned rule (SPRT) is **+1.43 ± 0.21** at drift 0.0373 and **+1.69 ± 0.20** at drift 0.0746, in outage-min/100 — [iter5_findings §1](../../results/iter5_findings.md); [tables.md §1](../../results/iter5/tables.md).
- **Practitioner units at the two mains:**
  - minutes to ship a healthy release: 26 (SARSOP) vs 33 / 32 (SPRT);
  - healthy releases rolled back: 0.1% / 0.0% (SARSOP) vs 0.2% (SPRT);
  - mild bugs shipped: 1.7% / 2.0% (SARSOP) vs 6.2% / 11.2% (SPRT);
  - harm: 4.6 outage-min/100 (SARSOP) vs 4.9 / 5.3 (SPRT)

  — [iter5_findings §1](../../results/iter5_findings.md).
- **Robustness:** of 72 margins, 67 are wins, 5 ties and 0 losses. All 67 wins survive Holm's correction (family-wise error 5%) — [stats.md §1](../../results/iter5/stats.md).
- **Value ceiling:**
  - SARSOP captures 95% / 94% of the attainable gain; the best tuned rule (SPRT) 81% / 78%.
  - Only 0.55 / 0.62 outage-min/100 remain for any better solver.

  — [iter5_findings §11](../../results/iter5_findings.md); [value_ceiling.csv](../../results/iter5/value_ceiling.csv) (0.947557, 0.940878; SPRT 0.811753, 0.780585; gaps 0.554037, 0.624597).
- **Real data, mixed (stated in the abstract per the paper-improvement plan):**
  - T1: the error channel is calibrated on held-out Wikimedia weeks; the latency channel is not, because of a steady 6–8% canary slowdown.
  - T2 (IBM incidents): a tie with the best rule at an equal false-alarm rate.
  - T3 (Firefox 151.0): undecidable.
  - T4: GitLab's real canary alerts are false 27–67% of the time.

  — [iter5_findings "In short", §4–7](../../results/iter5_findings.md); recommendation in [Improving report, "Real-data tests as assumption checks"](<../../reports/Improving the canary POMDP paper.md>).
- **Pre-registration:** the refit and the tests were committed in `0ecb7f8` ("Pre-register the iteration 5 refit and tests") before the fit commit `6e212d6` (2026-11-17, "Fit the healthy noise as pre-registered") — git log; [preregistration](../../docs/plans/iteration-5-preregistration.md).

#### Introduction
- **Motivation facts already in the repo:**
  - 27–67% of 355 user-facing GitLab.com canary alerts (2019–2026) were not caused by a change — [iter5_findings §7](../../results/iter5_findings.md); source `reports/data-search-2026-11-17-gitlab.md`.
  - Production sources put about 2–5% of deploys at causing an incident: Prime Video about 5%, a bank 2.4%, DORA elite 5%, Meta 5.4% — [decisions D54](../../docs/decisions.md).
- **Practitioner pain points:** the Improving report lists Google/Waze, Gandalf and Meta SHC, but flags them **"verify before citing"** (hosts were blocked). No number from Meta SHC may be cited yet — [Improving report, "Numbers to verify before citing"](<../../reports/Improving the canary POMDP paper.md>).
- **Contribution claim:** an application-and-evaluation contribution, hedged "to our knowledge". No published POMDP formulation of the canary progress/hold/rollback decision was found, but Google Scholar, ACM DL and IEEE Xplore were not searched directly — [Improving report, Related work](<../../reports/Improving the canary POMDP paper.md>); staff question 17 — [staff-questions.md](../../docs/staff-questions.md).

#### Related work
These come from the Improving report. Every quantitative detail there is marked as needing verification, and **no `.bib` file exists yet**.
- **Sequential tests:** Netflix anytime-valid canary tests (Lindon et al., KDD 2022, arXiv:2205.14762); Optimizely mSPRT (Johari et al., arXiv:1512.04922).
- **Adaptive ramp schedules:** Uber's staged rollout (Zhao et al. 2019, arXiv:1905.10493); Li, Mao, Bojinov, NeurIPS 2023 (Bayesian constrained batched bandit for phased release).
- **Production safety systems:** Meta SHC (ISSRE 2026, arXiv:2608.20513, full text not read); Gandalf (NSDI '20); Aegis.
- **CI performance change-point detection:** MongoDB E-Divisive (Daly et al., ICPE 2020).
- **The only MDP of staged rollout:** Q-learning with no hidden health (Pritchard et al., arXiv:2204.02189, preprint).
- **Framings:**
  - stopping-time POMDP with a controlled sensor; quickest change detection (Krishnamurthy 2016, ch. 12–13);
  - inspection/maintenance POMDPs (Morato et al., arXiv:2009.04547);
  - Bayesian dose-finding (Müller et al. 2006).
- **Methods cited by the results:**
  - CUSUM: Page 1954 — [iter5_findings §11](../../results/iter5_findings.md);
  - rollback-region convexity: Lovejoy 1987; Krishnamurthy 2016, ch. 12 — same file;
  - VIPER-style imitation (Bastani et al., NeurIPS 2018) — same file;
  - SARSOP (Kurniawati, Hsu, Lee, RSS 2008) — [research note](<../Canary POMDP parameters and risks/status_update_questions.md>);
  - MOMDP / mixed observability (Ong et al. 2010) — D8;
  - TOST (Schuirmann 1987) — Improving report.
- **Points of difference, phrased as content for the student:**
  - vs Pritchard: hidden health, offline-planned;
  - vs Uber: detection and ramping form one plan;
  - vs Li–Mao–Bojinov: discrete failure modes including silent, an explicit rollback, expected cost rather than a probability budget;
  - vs Netflix/Optimizely: no frequentist guarantee, so the false-rollback rate is reported empirically (0–0.1%)

  — [Improving report](<../../reports/Improving the canary POMDP paper.md>).
- **Points to state explicitly:**
  - the POMDP adapts the dwell time per stage, not the step size;
  - inside the simulator, a Wald SPRT with known alternatives is at least as strong as mSPRT

  — same report.

#### Problem formulation
The full table is under Q1. Decision IDs that justify each modelling choice:
- static hidden health, observed stage (mixed observability): **D8, D16**;
- silent state: **D17**; its per-window harm: **D30**;
- reward in outage minutes, critical at 100% = −1, γ 0.995: **D9**;
- in-flight cost 0.005: **D15, D24**;
- Binomial errors with log-normal rate wobble: **D18**;
- latency drift: **D19 → D34 → D54** (refit);
- windows independent (no AR(1)): **D20**;
- observation symbols from exact p-values with a 1e-3 floor: **D10**;
- tuned alphabets: **D35, D43, D47**;
- P(bad) 5%: **D54**;
- harm in physical units: **D48**; speed axis: **D49**.

#### Solution method
- **SARSOP:** prebuilt SARSOP_jll v0.96.1 binary, `.pomdpx` input, run as a subprocess (mixed Apache-2.0/zlib/GPL-2.0 licence) — D3; [fetch_sarsop.py](../../scripts/fetch_sarsop.py).
- **Solver settings:** absolute precision 1e-4, then re-solved to a relative gap of 1e-3 when the absolute target is met but the value is small. Time limit 300 s — [experiment.py `solve_sarsop`, `REL_GAP`](../../src/canary/experiment.py).
- **Unconverged runs** are evaluated anyway, with their gap reported (D27). This only makes SARSOP look worse.
- **Hand-written parts:** the Bayes filter, QMDP, FIB (upper bounds) and BAWS (lower bound). Own PBVI and exact VI were dropped — D3; [CLAUDE.md](../../CLAUDE.md).
- **Tuned observation alphabet (D35, D47):**
  - 5 candidates per scenario: the default 9 symbols, 2 "slight level" alphabets (16 symbols) and 2 "moved line" alphabets (9 symbols).
  - Candidates are shortlisted by I(H;O); SARSOP is solved for each, and the one with the best return on the tuning seed is kept.
  - Mains chose alphas (0.3, 0.0228), 16 symbols — [tables.md §1](../../results/iter5/tables.md).
  - The wider search (D43) adds nothing and is less robust, so it is reported as a check (D47).
- **Solver checks at the mains:**
  - bounds [0.2113, 0.2114] (0.0373) and [0.2108, 0.2109] (0.0746), converged — [tables.md §1](../../results/iter5/tables.md);
  - gap < 0.05% — [iter5_findings §1](../../results/iter5_findings.md);
  - "non-monotone policy: 3 switches on a ray", a near-tie accepted in D21.
- **Tiger ground truth:** 1.933 at γ = 0.75 and 19.371 at γ = 0.95 — [CLAUDE.md](../../CLAUDE.md).

#### Baselines (B0–B8, each with its documented default and tuned on the tuning seed; D12, D13, D29, D33)
- **B0** fixed schedule (bake N windows).
- **B1** Flagger-style failure counter (k passes, N failures).
- **B6 SPRT:** "bad" is the prior-weighted mix of regression and critical (D32). Default α 0.05, β 0.2.
- **B7** belief threshold θ: exact belief, no lookahead.
- **Flagger static, Argo static, CodeDeploy alarm, SLO burn rate, Kayenta score.**
- **B8 CUSUM:** added 18 Nov (D57) and tuned over 240 settings.
- **Grids:**
  - SPRT α ∈ {1e-5 … 0.2} × β ∈ {0.05 … 0.95}; B7 θ ∈ {0.02 … 0.95};
  - Flagger static latency grid widened with 1.02× and 1.03× (D40);
  - CUSUM h ∈ {0.5 … 16} × bake {1,2,3,5,8} × clear {0, 0.25, 0.5, 1}

  — [experiment.py `GRID`](../../src/canary/experiment.py); [cusum.py](../../scripts/cusum.py).
- **Tuning grid size:** 450 rule settings per drift over 8 families — [iter5_findings §9](../../results/iter5_findings.md).
- **Oracle tuning** (re-tuned on the evaluation seed, deliberately unfair to SARSOP), mains only: SARSOP still wins, +1.40 ± 0.13 and +1.60 ± 0.22 — [tables.md §2](../../results/iter5/tables.md) (D33).
- **Tuned rules hit the strictest settings offered** (D29), reported as a finding.
- **Information each policy uses:**
  - static gates judge raw window telemetry (`Policy.see_telemetry`);
  - B1, Kayenta, SPRT and B7 use the default 9 symbols; B1 and Kayenta refuse other alphabets;
  - only SARSOP uses the tuned alphabet

  — [CLAUDE.md](../../CLAUDE.md).

#### Experimental setup
- **Seeds:** tuning 1001, evaluation 2002 (`SEED_TUNE`, `SEED_EVAL`) — [experiment.py](../../src/canary/experiment.py); D12.
- **Episodes:**
  - 200 tuning releases per health state and 1,500 evaluation releases per health state (`n_tune, n_eval = 200, 1500`) — [run_iter2.py](../../scripts/run_iter2.py), [run_iter3.py](../../scripts/run_iter3.py);
  - "1,500 evaluation releases per health state" — [iter5_findings §1](../../results/iter5_findings.md).
- **Overall figures are prior-weighted** (AFDM eq. 14.4) — [simulate.py](../../src/canary/simulate.py).
- **Common random numbers:** telemetry keyed by (seed, health, episode, stage, visit) — D12.
- **Policies are evaluated on raw simulated telemetry**, not on symbols sampled from SARSOP's own table — D11.
- **Step cap:** 2,000 steps per episode (`max_steps = 2000`) — [simulate.py](../../src/canary/simulate.py).
- **Units:**
  - margin in outage-min/100;
  - harm (D48) in FOM/100 releases, counted from the rollout start: excess error × share × 5 min per window, the completion cost at 100%, and 5 residual minutes on a rollback;
  - speed (D49) = minutes until a healthy release ships, a wrong rollback counting as a retry.
- **Scenario counts:**
  - 24 sweep scenarios (2 mains, 2 drift points, and 10 one-knob points per main);
  - 28 wrong-model worlds (26 pre-registered + 2 post hoc; 27 solves per CLAUDE.md);
  - 18 prices;
  - Pareto: 450 settings per drift, 7 documented defaults and SARSOP at 15 harm weights (0.25–8)

  — [iter5_findings §2, 3, 8, 9](../../results/iter5_findings.md).
- **Sweep values** (`results/iter5/noise_fit.json`):
  - drift {0, 0.0746, 0.3358};
  - error wobble s {0, 0.6372, 0.9255};
  - silent share {0, 0.7}; in-flight {0, 0.02}; requests {10,000, 100,000}; P(bad) {0.15}.
- **Wrong-model worlds:**
  - P(bad) {0.0167, 0.1}; drift {0, 0.3642}; wobble {0, 0.9255};
  - plus iteration 3's unchanged worlds (weaker/stronger regression, milder critical bug, silent share 0/0.6, healthy errors 0.15%, reverse), each around both mains;
  - in every world, harm is priced in the assumed world's unit (D36), and in the wrong-baseline world it is counted above that world's real healthy rate (D38).

#### Results in simulation (sub-blocks)
1. **Main table** (copied from [tables.md §1](../../results/iter5/tables.md) and [iter5_findings §1](../../results/iter5_findings.md)):

| | SARSOP 0.0373 | SPRT 0.0373 | SARSOP 0.0746 | SPRT 0.0746 |
|---|---|---|---|---|
| Healthy releases rolled back | 0.1% | 0.2% | 0.0% | 0.2% |
| Mild bugs shipped to 100% | 1.7% | 6.2% | 2.0% | 11.2% |
| Critical bugs shipped | 0% | 0% | 0% | 0% |
| Minutes to ship a healthy release | 26 | 33 | 26 | 32 |
| Harm, outage-min/100 | 4.6 | 4.9 | 4.6 | 5.3 |

   - **Wilson 95% intervals** — [stats.md §3](../../results/iter5/stats.md):
     - SARSOP healthy rolled back 0.1% (0.0–0.4) and 0.0% (0.0–0.3);
     - SARSOP mild bugs shipped 1.7% (1.1–2.4) and 2.0% (1.4–2.8);
     - SPRT mild bugs shipped 6.2% (5.1–7.5) and 11.2% (9.7–12.9).
   - **Margins over the best documented default:** +7.11 ± 0.16 (Flagger fail-count N=10, at 0.0373) and +7.34 ± 0.14 (CodeDeploy alarm, at 0.0746). Documented defaults lose by 7–14; most ship 86–100% of mild bugs; the SPRT and Kayenta defaults roll back 4–18% of healthy releases.
   - **Tuned minus fixed symbols (SARSOP vs SARSOP):** +0.44 ± 0.12 and +0.70 ± 0.14.
   - **Harm floor:** silent bugs are 1.5% of releases; that alone is 4.4 outage-min/100. SARSOP's 4.6 is within 0.2 of it — [iter5_findings §1](../../results/iter5_findings.md).
   - **Smallest z among the mains:** 13.3 — [stats.md §1](../../results/iter5/stats.md).
2. **Ablation ladder** (copied from [stats.md §0](../../results/iter5/stats.md); drift 0.0373, with the 0.0746 values in brackets):

| step | share of attainable gain | behind SARSOP (outage-min/100) | mild bugs shipped | minutes to ship | harm |
|---|---|---|---|---|---|
| QMDP / FIB | never ships (99.9% of healthy held to the cap) | +124.96 [+124.94] | 0.0% | 9993 | 15.1 |
| B7 belief threshold | 70% [69%] | +2.62 [+2.69] | 36.0% [37.2%] | 25 | 7.2 [7.3] |
| CUSUM, tuned | 80% [78%] | +1.53 [+1.66] | 11.4% [11.6%] | 31 [32] | 5.3 |
| SPRT, tuned | 81% [78%] | +1.43 [+1.69] | 6.2% [11.2%] | 33 [32] | 4.9 [5.3] |
| SARSOP, default 9 symbols | 91% [88%] | +0.44 [+0.69] | 5.3% [8.7%] | 27 | 4.9 [5.2] |
| SARSOP, tuned symbols | 95% [94%] | +0.00 | 1.7% [2.0%] | 26 | 4.6 |
| SARSOP as a points table (additive, rounded) | 95% [94%] | −0.01 [+0.05] | 1.5% [2.9%] | 26 | 4.6 [4.7] |

3. **Value ceiling** — [value_ceiling.csv](../../results/iter5/value_ceiling.csv), [iter5_findings §11](../../results/iter5_findings.md):
   - **reference values:** blind 0.17702; visible oracle 0.21295 (0.212954); full information 0.22807 (0.228074); QMDP at b0 0.227691;
   - **SARSOP lower bound:** 0.211335 (0.0373) and 0.210823 (0.0746);
   - **silent bugs:** the gap between the visible oracle and full information is 4.4 outage-min/100, which no monitor can recover;
   - **QMDP below full information:** QMDP's value at b0 is below full information because QMDP picks one first action for the average state (this resolves the earlier "0.0004 gap").
4. **Evidence kept per window** (KL divergence, "mild bug" vs "healthy") — [evidence_per_window.csv](../../results/iter5/evidence_per_window.csv):
   - the tuned alphabet keeps 75.6–82.6% of the raw telemetry's evidence across stages and drifts (findings: "76–83%"); the default 9 symbols keep 35.7–60.0% (findings: "36–60%");
   - raw evidence per window rises from 0.60 nats at 1% (300 requests) to 3.31 at 50% (15,000) at drift 0.0373, about 5× (findings).
5. **Sweep:**
   - 22 wins and 2 ties of 24. The ties are error wobble 0: +0.15 ± 0.15 and +0.14 ± 0.15, both TOST-equivalent within ±0.5. Drift 0 is a near-tie win: +0.13 ± 0.05.
   - Largest margins: s 0.64 gives +2.32 / +2.67; s 0.93 gives +3.31 / +3.20 (unconverged at 300 s, D27); P(bad) 15% gives +2.29 / +3.33. IBM-sized drift 0.3358 gives +1.58 ± 0.20.
   - The best rule is SPRT in 18 scenarios, B7 in 5 and Flagger static in 1.

   — [iter5_findings §2](../../results/iter5_findings.md); [tables.md §2](../../results/iter5/tables.md).
6. **Wrong model:**
   - Pre-registered: 24 wins, 2 ties, 0 losses of 26. The ties are the stronger regression (+0.22 ± 0.22, equivalent) and healthy errors 0.15% at 0.0746 (+0.39 ± 0.96, inconclusive).
   - Post hoc, canary 5.3% slower: +1.52 ± 0.20 (0.0746) and −0.61 ± 0.78 (0.0373; tie, inconclusive).
   - SARSOP's largest regrets: wrong healthy baseline 4.2 / 1.9 (the best rule's 0.9 / 0.5); steady slowdown 3.4 (post hoc); clean-planning reverse 2.4 / 0.7; weaker regression 1.8 / 1.5.

   — [iter5_findings §3](../../results/iter5_findings.md); [tables.md §3](../../results/iter5/tables.md); [stats.md §2](../../results/iter5/stats.md).
7. **Prices:**
   - SARSOP wins all 18.
   - The smallest margin is a cheap mild bug (0.1×): +0.37 ± 0.14 and +0.33 ± 0.10. There B7 ships 52–62% of mild bugs and SARSOP 4–8%.
   - The largest is a valuable ship (1.0): +3.34 ± 0.64 and +3.41 ± 0.63.
   - The false-rollback price barely matters.
   - All 18 converged (gap ≤ 0.05%).

   — [iter5_findings §8](../../results/iter5_findings.md).
8. **Pareto:**
   - No rule setting is both faster and less harmful than any SARSOP point.
   - SARSOP spans 25–27 min at 4.5–4.7 (0.0373) and 26–29 min at 4.5–4.8 (0.0746).
   - The closest rule is B7 θ 0.1: about 26 min at 4.96 / 4.84, by rolling back 7% of healthy releases.
   - SPRT at the main prices: 33 min for 4.9–5.3.

   — [iter5_findings §9](../../results/iter5_findings.md); [pareto_points.csv](../../results/iter5/pareto_points.csv); D49, D50.
9. **CUSUM (B8):**
   - SARSOP beats it by +1.53 ± 0.22 and +1.66 ± 0.20.
   - CUSUM is level with SPRT: 31–32 min, 11% of mild bugs shipped.

   — [iter5_findings §11](../../results/iter5_findings.md).
10. **Points table** (distilled policy; copied from [iter5_findings §11](../../results/iter5_findings.md) and [distilled_log.txt](../../results/iter5/distilled_log.txt)):

| drift | version | agrees with SARSOP | keeps of lead over SPRT | healthy rolled back | mild shipped | min to ship |
|---|---|---|---|---|---|---|
| 0.0373 | exact points | 99.3% | 100% | 0.07% | 1.8% | 26 |
| 0.0373 | additive, rounded to 0.5 | 98.1% | 101% | 0.07% | 1.5% | 26 |
| 0.0746 | exact points | 99.1% | 99% | 0% | 2.3% | 26 |
| 0.0746 | additive, rounded to 0.5 | 97.4% | 97% | 0% | 2.9% | 26 |

   - **Per-stage thresholds**, exact points at 0.0373 (progress at or below p, roll back at or above r):
     - 1%: p 0.00, r inf (progresses blindly);
     - 5%: p 3.69, r 6.41;
     - 10%: p 5.97, r 6.20;
     - 25%: p 1.04, r 5.68;
     - 50%: p −3.34, r 5.05

     — [distilled_log.txt](../../results/iter5/distilled_log.txt); full points per symbol in [distilled_tables.csv](../../results/iter5/distilled_tables.csv).
11. **Policy structure** — [policy_structure.csv](../../results/iter5/policy_structure.csv):
    - the rollback region is consistent with convexity at every stage (midpoint test 100%); hold and progress are not convex;
    - shipping from 50% happens only while P(mild) is below 0.33% / 0.38%;
    - near-ties cover 0.9–12.8% of each stage's grid (findings: "1–13%").
12. **Tuning seeds** — [tuning_seeds_log.txt](../../results/iter5/tuning_seeds_log.txt):
    - re-tuning on seeds 3101, 4201 and 5301 gives +1.43 to +1.73 (0.0373) and +1.60 to +1.96 (0.0746);
    - the best rule is always an SPRT;
    - seed 1001 reproduces the headline exactly.
13. **Robustness at P(bad) 15%** (iterations 3–4):
    - mains +3.00 ± 0.39 and +3.67 ± 0.38;
    - 26 of 28 wrong-model worlds; all 18 prices;
    - the new-noise P(bad) 15% sweep point gives +2.29 ± 0.43 and +3.33 ± 0.38

    — [iter5_findings §10](../../results/iter5_findings.md).

#### Real-data tests (T1–T4)
Frame these as assumption checks, not a second leaderboard — [Improving report](<../../reports/Improving the canary POMDP paper.md>).

- **T1, Wikimedia held-out weeks C (Sep 2026) and D (Mar 2026)**, pre-registered criterion: the real/simulated ratio lies in [1/3, 3] — [iter5_findings §4](../../results/iter5_findings.md); [tables.md §4](../../results/iter5/tables.md):
  - **Fixed 9 labels, any flag:** 38% vs 3.7% ✗ | 18% vs 3.7% ✗ | 49% vs 3.6% ✗ | 6.3% vs 3.5% ✓.
  - **SARSOP labels:**
    - any flag: 70% vs 45% | 61% vs 45% | 97% vs 42% | 91% vs 42% (all ✓);
    - error channel: 18% vs 21%, 17% vs 18% (✓, ratio 0.9);
    - latency channel: 64% vs 30% ✓ | 53% vs 30% ✓ | 97% vs 30% ✗ | 89% vs 30% ✗. The last ratio is 3.02, with a block-bootstrap interval of 2.92–3.11, on the line.
  - **Cause:**
    - the healthy canary was a steady 6.0% (C) and 7.7% (D) slower than main;
    - detrended SD 0.064 and 0.025;
    - the model has only zero-mean wobble τ.
  - **Static gates fire 0–1.0% vs 0%.**
  - **Figure:** [real_false_alarms.png](../../figures/paper/iter5/real_false_alarms.png). It shows only the fixed-label "any flag" rate; see Q2.
- **T2, IBM Cloud Console incidents** (pre-registered window: 90 min before to 30 min after; 25 incidents × 7 data centres = 175 runs; fixed 10% stage; policies tuned only in simulation):
  - SARSOP detects 6.9% / 7.4% of runs at 1.27 / 0.68 false alarms per 100 calm windows.
  - The best rule at equal or lower false alarms is the Flagger static default: 7.4% at 0.46. **A tie.**
  - SARSOP's median delay is 88.5 / 49 min.
  - Cluster-bootstrap 95% intervals: SARSOP 6.9% (3.4–10.9) and 7.4% (4.0–11.4).

  — [iter5_findings §5](../../results/iter5_findings.md); [ibm_incidents_summary.csv](../../results/iter5/ibm_incidents_summary.csv); [stats.md §4](../../results/iter5/stats.md).
  - **Post hoc (D55), from the incident's start:**
    - SARSOP 20% / 12% (median delay 43 / 29 min);
    - B1 56–59% (24–27 min); Kayenta default 75% (13–17 min);
    - CUSUM 35% / 20%, the same as SPRT. **Forgetting does not help**, so the tie is not attributed to static health (D57).
  - **Likely cause (not tested):**
    - fleet-wide incidents show no difference between one data centre and the rest;
    - IBM's healthy noise is about 10× the main drift (τ 0.34 vs 0.037).
- **T3, Firefox 151.0** (exploratory, no pass/fail):
  - SARSOP never flags 151.0 and flags 1 of 8 good releases; tuned SPRT/B7 flag it at hour 6 and 2 of 8 good releases.
  - In its first 24 h, 151.0 had 1.16× the median crash count; good releases 152.0 and 157.0 had 1.80 and 1.62.
  - Counts without usage cannot decide this.

  — [iter5_findings §6](../../results/iter5_findings.md); [firefox_replay.csv](../../results/iter5/firefox_replay.csv).
- **T4, GitLab:**
  - Real: 27–67% of 355 alerts were not caused by a change.
  - Simulated share of rollbacks that hit healthy releases: SARSOP 1.8% / 0%; SPRT 5.4% / 5.6%; B7 13% / 15%; Flagger static 21%; CodeDeploy/SLO 61–62%; SPRT default 49% / 64%; Kayenta default 83% / 82%.
  - No pass/fail; not like for like.

  — [iter5_findings §7](../../results/iter5_findings.md); [gitlab_false_alarms.csv](../../results/iter5/gitlab_false_alarms.csv).
- **Data provenance:** Wikimedia weeks A+B were fit-only (29 Oct – 12 Nov 2026) and C+D test-only. IBM quiet days 2024-01-24 and 2024-01-28 were fit data; the 25 IBM incidents test data. IPFS (7–21 Mar 2022) set the sweep's range. Only intentionally public data was used (D26) — [preregistration §2](../../docs/plans/iteration-5-preregistration.md).

#### Discussion / limitations
See Q3. Staff questions that map onto discussion points ([staff-questions.md](../../docs/staff-questions.md); "Answered: none yet"):
- Q1: how to show the POMDP is worth it against SPRT (ladder + value ceiling);
- Q2: static vs latent onset (D16, D55, CUSUM result);
- Q3: is synthetic plus misspecified evaluation acceptable evidence;
- Q4: scalar reward vs Pareto vs CPOMDP;
- Q5: discretisation vs online solver (the ceiling bounds it at 0.55–0.62);
- Q19: result depends on the in-flight cost;
- Q20: tuning SARSOP's labels;
- Q21: persistent canary offset;
- Q22: harm below the silent line.

#### Conclusion
Facts to restate, no new numbers:
- SARSOP wins in simulation across 72 comparisons, mostly by speed and fewer wrong rollbacks.
- It reaches 94–95% of the attainable gain.
- Its policy fits a two-thresholds-per-stage points table.
- On real data the model's healthy baseline is the weak point (T1 latency offset, T4), and on real incidents there is no advantage (T2).
- **Future work named in the repo:**
  - a per-release latency offset state (staff Q21, D37, D52);
  - an onset hazard (would reopen D16);
  - an online solver (deferred in D54; the value ceiling caps its gain);
  - human reports of silent bugs (D31, Open);
  - robust POMDP and adversarial search (AFDM §14.5)

  — [Improving report, "What to frame, not fix"](<../../reports/Improving the canary POMDP paper.md>).

#### AI disclosure
- **Course rule:** AI may write code if the student reviews and understands it. The status update, paper and peer reviews are the student's own prose (D7). Project 3 is hand-typed and kept separate (staff Q9) — [CLAUDE.md](../../CLAUDE.md); [decisions D7](../../docs/decisions.md).
- **Audit trail:**
  - every commit carries a `Co-Authored-By` trailer (D4);
  - transcripts are exported per iteration with `/export` (CLAUDE.md);
  - the decisions log records "Who" (User / Accepted / Claude) for every decision ([decisions.md](../../docs/decisions.md)).
- **Format:** staff Q7's default is a short tool × purpose table plus a statement that the prose is the student's own — [staff-questions.md](../../docs/staff-questions.md).
- **What Claude did** (from the decision log's "Who" fields):
  - code, experiments and figures;
  - research reports (data searches, parameter research, paper-improvement report);
  - code reviews (D11, D30, D56);
  - proposed decisions accepted by the user (e.g. D49, D50).

#### Appendix
Candidates are under Q2.
- Full parameter table with sources (Q1).
- Pre-registration summary.
- Points-table thresholds per stage.
- Full main-scenario table with all baselines and oracle tuning ([tables.md §1](../../results/iter5/tables.md)).
- Sweep, misspecification and price tables.
- IBM full table ([stats.md §4](../../results/iter5/stats.md)).
- Iteration 3–4 results at P(bad) 15%.

### Inferences
- The paper's spine can be: formulation → practitioner scorecard → ladder/ceiling ("why a POMDP, and how much is left") → Pareto (no trade-off escape) → forest (robustness) → real-data assumption table → points table (practitioner takeaway). **(inference)**
- The QMDP/FIB "+124.96" margin is an artefact of the 2,000-step cap: they never ship. Report it as "never ships" rather than as a number. **(inference)**

### Gaps
- No `.bib` exists. Related-work numbers from Meta SHC, Li–Mao–Bojinov, Krishnamurthy and the AA228 rubric are flagged "verify before citing" in the Improving report.
- The page-limit question (whether references and appendices count) is unanswered (staff Q6).

---

## Q1. What exactly is the model? (formulation table)

### Takeaway
The model is a 28-state, 3-action POMDP:
- **States:** 4 hidden static health states × 7 observed stages (5 live, plus 100% and RolledBack, both absorbing).
- **Observations:** 17 (16 tuned telemetry symbols + 1 terminal) at the mains, or 10 with the default alphabet.
- **Dynamics:** deterministic stage transitions.
- **Rewards:** in full-outage minutes normalised so that a critical bug at 100% = −1 (2.94 FOM); γ = 0.995.

CLAUDE.md's "21 states" is out of date (it predates the silent state, D17).

### Cited Findings

| Element | Value | Source / decision |
|---|---|---|
| Health h (hidden, static per rollout) | healthy, regression ("mild bug"), critical, silent | `HEALTH` in [observation.py](../../src/canary/models/observation.py); D8, D16, D17 |
| Stage c (observed) | 1, 5, 10, 25, 50% live; 100% (shipped) and RolledBack absorbing, zero reward, terminal symbol | `CanaryParams.stages`, `canary_pomdp` in [canary.py](../../src/canary/models/canary.py) |
| \|S\| | 4 × 7 = 28 | `n_stages = len(stages) + 2`; [canary.py](../../src/canary/models/canary.py) |
| Actions | progress (to the next stage; from 50% the release completes), hold (one more 5-min window), rollback | [canary.py](../../src/canary/models/canary.py) |
| Transitions | deterministic in stage; health never changes | [canary.py](../../src/canary/models/canary.py); D8, D16 (no delayed onset: RCAEval faults visible within 22–35 s) |
| Observation timing | O(o \| a, s′): the window just served at the stage after the action; first decision on the prior alone (a blind progress from 1% is allowed) | [canary.py docstring](../../src/canary/models/canary.py) |
| Window / step | 5 min | `step_minutes = 5.0`; parameters report (Argo's 5m example) |
| Requests per window R | 30,000 (100 req/s × 5 min); the canary sees n = round(share × R): 300, 1,500, 3,000, 7,500, 15,000 | [observation.py](../../src/canary/models/observation.py); [evidence_per_window.csv](../../results/iter5/evidence_per_window.csv) |
| Error model | k ~ Binomial(n, p_h·e^ε), ε ~ N(−s²/2, s²); p = 0.1%, 0.3%, 5%, 0.1% (silent = healthy) | [observation.py](../../src/canary/models/observation.py); D18 |
| Error wobble s | 0.4628 (fitted, Wikimedia A+B; findings say 0.46) | [noise_fit.json](../../results/iter5/noise_fit.json); D54 |
| Latency model | mean log-latency shift x ~ N(δ_h + η, σ²/n), σ_log = 1.0, δ_h = ln(1 + {0, 0.05, 1.0, 0}), η ~ N(0, τ²) | [observation.py](../../src/canary/models/observation.py) |
| Latency drift τ | 0.0373 (fitted) and 0.0746 (2×), co-equal mains | [noise_fit.json](../../results/iter5/noise_fit.json); D34, D54; sensitivity 0.034 (D56) |
| Windows | independent given health (no AR(1)) | D20 (Zenodo lag-1 autocorrelation of about 0.12) |
| Symbols, default | per channel: normal / elevated / severe. Flag at one-sided p ≤ 0.0228 (z = 2), using the exact Binomial for errors. Severe if the estimated effect ≥ the midpoint (errors √(p_r p_c); latency (δ_r + δ_c)/2). 9 symbols + terminal | D10; [observation.py](../../src/canary/models/observation.py) |
| Symbols, tuned (mains) | flag_alphas (0.3, 0.0228): normal / slight / elevated / severe per channel, 16 symbols + terminal | D35, D47; [tables.md §1](../../results/iter5/tables.md) |
| Observation floor | 1e-3 (caps one window's log-LR at about 7) | `obs_floor`; parameters report |
| Prior (P(bad) 5%, silent 30%) | (0.95, 0.0257, 0.0093, 0.015) | [real_false_alarms_notes.md](../../results/iter5/real_false_alarms_notes.md); `split_prior` keeps the regression:critical ratio of 0.11:0.04 (Teams severity split) |
| Cost unit | critical excess error 0.049 × 60 min mitigation = 2.94 FOM = 1 reward unit | `cost_unit`, `critical_outage_minutes`; D9, D36 |
| Per-window harm rate | excess error: healthy 0, regression 0.002, critical 0.049; silent = regression's 0.002 (`silent_harm_ratio` 1) | `harm_rate`; D30 |
| R(hold) | −harm_rate·share·5 min / 2.94 − 0.001 − in-flight | [canary.py](../../src/canary/models/canary.py) |
| R(progress to a live stage) | −harm_rate·next share·5 / 2.94 − 0.001 − in-flight | same |
| R(progress from 50%) | completion − 0.001: healthy +0.25; regression −1 (ρ = 1); critical −1; silent −1 | same; D9 |
| R(rollback) | −harm_rate·share·5 min residual / 2.94, and −0.03 if healthy (effective cost 0.28 including the forgone +0.25) | same; parameters report |
| In-flight cost | 0.005 per step a bad release is deployed (hold/progress) | D15, D24 |
| Discount γ | 0.995 | D9 |
| Harm metric | the reward's harm terms in FOM, unweighted | `harm_table`; D48 |

**Parameter sources** ([parameters report](<../../reports/Canary POMDP parameters and risks.md>); [run_iter2.py](../../scripts/run_iter2.py); [decisions.md](../../docs/decisions.md)):
- **Stages:** bracketed by Apple's 1-2-5-10-20-50-100, Uber's 1-5-20-50-100 and Slack's 2-10-25-50-75-100 (confidence: High).
- **Prior and P(bad):** 5% from production incident rates (D54: Prime Video ~5%, a bank 2.4%, DORA elite 5%, Meta 5.4%); 15% kept as a robustness check.
- **Critical share of visible bad releases:** about 0.27, from Teams' 152 incidents (Low).
- **Healthy completion value +0.25:** free but bounded (≥ 0.18 by revealed preference), swept 0.05–1. No published source (staff Q13).
- **False rollback 0.03:** 2–4 engineer-hours at an assumed $75–150/h (Medium).
- **Time cost 0.001 per step:** one engineer for 5 min at about $150/h (Medium).
- **γ 0.995:** chosen so that the implicit delay (1−γ)·V ≈ the time cost (Medium).
- **Regression ×3 errors (0.3%):** keeps the 1% stage inconclusive (Low).
- **Critical 5%:** the mild end of the evidence (SRE Workbook 20%; Cloudflare 2019 80%) (Medium).
- **σ_log 1.0:** σ = ln(p99/p50)/2.326 with a 10× tail ratio (Low–medium).
- **Latency shifts +5% / +100%:** Kayenta example allowedIncrease 1.1 / criticalIncrease 1.5 (Low / Medium).
- **R = 3e4:** an assumed mid-size service; RCAEval loads are 10–200 req/s (Medium as a design choice).
- **Silent share 30%:**
  - 21 of 30 RCAEval RE3 faults are invisible on frontend metrics;
  - incident studies find 14–45% missed by monitoring;
  - 14 Wikimedia train rollbacks were invisible on the canary (note after D49);
  - swept 0 / 0.7.
- **In-flight cost:** an assumption (user decision), swept 0 / 0.02.
- **Refitted noise:** τ from the detrended SD of canary-minus-main log latency minus the sampling part; s by method of moments on a Poisson-lognormal (estimators in [preregistration §3](../../docs/plans/iteration-5-preregistration.md)). Source estimates — [iter5_findings §0](../../results/iter5_findings.md):

| source | windows | τ | s |
|---|---|---|---|
| Wikimedia A | 1,884 | 0.048 | 0.45 |
| Wikimedia B | 1,883 | 0.021 | 0.47 |
| IBM, median of 7 DCs | 576 each | 0.34 | 0.64 |
| IPFS | 4,196 | ≤ 0.36 | 0.64 |

### Inferences
- Present it as a mixed-observability POMDP (MOMDP): the belief is a point on a 3-simplex per stage (CLAUDE.md, D8, staff Q10). The policy-map simplices show 3 corners (healthy, mild, critical), so the caption must say how silent is handled. **(inference: check `make_figures.py policy_map_row`)**
- Harm counts only excess errors; latency degradation is not charged ([canary.py docstring](../../src/canary/models/canary.py)). This is a modelling choice to state.

### Gaps
- **Silent at 100% costs −1** (`silent_cost_ratio = 1.0`), labelled "assumption" in code. Its source is not documented beyond that.
- I did not verify how the policy-map figures place silent mass on the 3-simplex.

---

## Q2. Which figures and tables are strongest for 6 pages?

### Takeaway
**Main text (6 items):**
1. model_diagram
2. scorecard
3. ablation ladder table with the share-of-gain column (replaces the value_ceiling figure)
4. pareto_simple
5. margins_forest
6. a T1–T4 real-data assumption table

If space allows, add policy_map_row together with the compact points table. Everything else goes to the appendix. Three figures have defects to fix before the freeze.

### Cited Findings (my visual assessment of `figures/paper/iter5/*.png`, 18 Nov)

| Figure / table | Shows | Verdict | Issues seen |
|---|---|---|---|
| [model_diagram.png](../../figures/paper/iter5/model_diagram.png) | stages, actions, terminals, window → symbols → belief → SARSOP, and where each baseline "reads" | Main (Formulation) | The "action" arrow from the SARSOP box lands on the orange rollback bus, which reads as "policy → rollback only". "100%: shipped" text touches its box edge. It names the tuned 4-level symbols (normal/slight/elevated/severe), while the baselines use 3 levels |
| [scorecard.png](../../figures/paper/iter5/scorecard.png) | 4 practitioner panels with 95% intervals: SARSOP, points table, SPRT, CUSUM, B7, best tool default | Main (strongest Figure 1 per the Improving report) | Labels "best tool default: B1 flagger" at both drifts, but at 0.0746 the best default by margin is the CodeDeploy alarm default (+7.34; B1 default +7.51) — [tables.md §1](../../results/iter5/tables.md). Only the first panel has error bars visible |
| [value_ceiling.png](../../figures/paper/iter5/value_ceiling.png) | % of attainable gain per policy, both drifts | Main or folded into the ladder table | Bar-end labels overlap the error bars and the dashed 100% line. Its "best tool default" is 27% / 25%, which is per-drift best (25% = CodeDeploy default 0.246), inconsistent with the scorecard's label |
| [pareto_simple.png](../../figures/paper/iter5/pareto_simple.png) | drift 0.0373 only; 450 settings (228 off-plot); SARSOP curve; silent-bug floor; Kayenta default | Main (analytical figure) | "harm from silent bugs alone" overlaps the frontier line. Below-floor region needs the D50 caveat (Kayenta default rolls back 18% of healthy releases) |
| [margins_forest.png](../../figures/paper/iter5/margins_forest.png) | all 72 margins in 4 families; ties hollow; "67 of 72 … Holm" | Main (robustness) | **Possible colour bug:** in "one knob changed", nearly all points render blue (pixel count: orange ≈ 2 dots vs blue ≈ 20+). Yet 11 of the 24 sweep rows have `main_drift` 0.0746 in [stats_margins.csv](../../results/iter5/stats_margins.csv) and should be orange. The wrong-model and price families show both colours. Needs checking and regenerating |
| [policy_map_row.png](../../figures/paper/iter5/policy_map_row.png) | 5 simplices (1–50%), progress/hold/rollback | Main if space, else appendix | No drift stated on the figure. Silent is not a corner. The 50% map's "hold" at the healthy corner needs the caption "shipping from 50% is final; progress only while P(mild) < 0.33–0.38%" ([policy_structure.csv](../../results/iter5/policy_structure.csv)) |
| [belief_traces_vs_sprt.png](../../figures/paper/iter5/belief_traces_vs_sprt.png) | 20 healthy and 20 mild-bug releases, SARSOP's P(bad) with SARSOP and SPRT decision ticks | Appendix (or main if space) | Titles give **medians of 20** releases: 25 vs 30 min (healthy) and 25 vs 35 min (mild). These differ from the table's **means**, 26 vs 33. The drift is not stated |
| [real_false_alarms.png](../../figures/paper/iter5/real_false_alarms.png) | fixed-label "any flag" rate, real vs simulated, weeks labelled "Mar" / "Sep" | Replace with a T1 table | It omits the key result (error channel calibrated, latency not) and SARSOP's labels. It uses month names, while the findings use weeks C/D (C = Sep, D = Mar) |
| [pareto.png](../../figures/paper/iter5/pareto.png) | both drifts, all defaults, SPRT diamond | Appendix | The legend lists "SARSOP plus a blind coin-flip rollback", but it is not visibly drawn in this view |
| [information_by_stage.png](../../figures/paper/iter5/information_by_stage.png) | I(H;O) bits per window by stage, tuned vs fixed | Appendix (supports the "why tuned symbols" point) | Uses mutual information in bits, while the findings quote KL retention (76–83%): two different measures |
| policy_maps, belief_traces_drift_0.0373 / 0.0746, misspec_regret, cost_margins, sweep_margins (all in `figures/paper/iter5/`) | older per-family figures | Appendix; sweep_margins, misspec_regret and cost_margins are superseded by margins_forest (Improving report, fix 4) | not viewed in detail |

**Tables:**
- **Ablation ladder** ([stats.md §0](../../results/iter5/stats.md)): main text. It answers staff Q1 and "why a POMDP".
- **Points table** ([iter5_findings §11](../../results/iter5_findings.md); thresholds in [distilled_log.txt](../../results/iter5/distilled_log.txt)): main text in compact form (4 rows), with the per-symbol points in the appendix.
- **Main per-policy table:** appendix, full form ([tables.md §1](../../results/iter5/tables.md)).
- **IBM full table** ([stats.md §4](../../results/iter5/stats.md)): appendix.

### Inferences
- A 6-page budget probably cannot hold 7 figures plus 3 tables. Folding value_ceiling into the ladder's "share of attainable gain" column saves one figure. **(inference)**
- The real-data story fits best in a 4-row table (test → assumption → result → meaning), as the Improving report proposes, rather than the current real_false_alarms figure. **(inference)**

### Gaps
- The forest-plot colour issue was found by eye and a pixel count, not by reading the plotting code fully. `margins_forest` colours by the nearest main drift, which should give orange for 0.0746 rows, so the PNG may be stale or the colour logic may differ.
- Page-limit rules for appendices are unconfirmed (staff Q6).

---

## Q3. Honest limitations, and what is pre-registered vs post hoc

### Takeaway
The pre-registration covers the refit, the fit/test split, the sweep and world construction, and T1–T4 with their metrics. These were added after seeing data or results: the canary-slowdown world, the IBM from-start variant, CUSUM, and every D57 analysis. The deepest limitation is that real healthy canaries carry a steady latency offset the model lacks. Real incidents show no SARSOP advantage.

### Cited Findings

**Pre-registered** (commit `0ecb7f8`, before fit commit `6e212d6`, 17 Nov; [preregistration](../../docs/plans/iteration-5-preregistration.md); D54):
- What is fitted (τ, s only) and the estimators.
- The fit/test data split.
- The mains (τ, 2τ, s) and the sweep construction rule:
  - the low/high values come from IBM/IPFS;
  - within 20% → replaced by ½ or 2× main.
- The wrong-model world definitions: 26 worlds.
- T1 criterion [1/3, 3]; T2 metrics and the pre-specified comparison (detected share at an equal or lower false-alarm rate); T3 exploratory; T4 descriptive.
- Disclosed in the pre-registration itself: summary stats for weeks A/B were already known; weeks C/D were already used in iteration 4's false-alarm check.

**Decided before the iteration 5 runs, but after earlier results:**
- P(bad) 5% as the main (D54; user choice against Claude's recommendation to keep 15%).
- The alphabet tuning protocol (D35, chosen after iteration 3's bursty losses; D47 picks the 2-per-shape protocol after the D43 check).
- The in-flight cost (D15, an assumption; its size drives the margin, staff Q19).

**Post hoc — label it in the paper:**
- **"Canary 5.3% slower for every release" world** (D37), in 2 worlds: a tie at 0.0373 (−0.61 ± 0.78) and a win at 0.0746 (+1.52 ± 0.20). Kept out of the pre-registered summary.
- **T2 from-incident-start variant** (D55): descriptive only, with no false-alarm measurement.
- **D56 code review:**
  - τ 0.034 (adjacent windows only) is a sensitivity; 0.0373 is kept as pre-registered.
  - The T2/T3 alarm dating was fixed and rerun. SARSOP's T2 numbers are unchanged; some rules gain up to 5 detected incidents in the post-hoc variant.
- **D57 analyses, all added after the results:**
  - value ceiling, ablation ladder, Holm/TOST/Wilson/block and cluster bootstrap;
  - CUSUM (simulation and IBM; its IBM numbers are explicitly post hoc);
  - points table; extra tuning seeds; policy-structure check.
- **TOST margin ±0.5 outage-min/100:** chosen at analysis time and justified as the oracle headroom (Improving report). **(inference: label as post hoc)**

**Limitations, with numbers:**
1. **Steady latency offset.** Healthy canaries in 3 of 4 Wikimedia weeks ran 5–8% slower than main (D37 update). The T1 latency channel fails (97% vs 30%, 89% vs 30%). SARSOP's weak "slight" flags are the most exposed (D35 realism caveat). There is no model term for it (staff Q21; deferred D52).
2. **No real-incident advantage.**
   - T2 is a tie at 6.9–7.4% detection, and every policy detects little.
   - The post-hoc from-start variant shows SARSOP detecting less than the simpler rules: 20% / 12% vs B1 56–59%, Kayenta default 75%.
   - The cluster bootstrap says the from-start gap to SPRT/CUSUM is real (8–15 points); in the pre-registered window it is within noise.
3. **Static health.** There is no delayed onset (D16). After calm windows a belief policy reacts slowly (D55). CUSUM shows this is not the cause on IBM.
4. **IBM and IPFS are not release canaries**; they set ranges only. IBM's healthy noise is about 10× the main drift.
5. **Real-data intervals** treat windows as independent, so they are too narrow. The block bootstrap roughly doubles them (T1) — [iter5_findings Caveats, §11](../../results/iter5_findings.md).
6. **Wikimedia windows are assumed healthy** apart from the incident rule; no labelled bad release falls in 2026. The 14 timed Wikimedia rollbacks showed no canary signal (note after D49).
7. **Firefox (T3) is undecidable** without usage numbers.
8. **The margin depends on assumed prices:** cheap mild bugs +0.33 to +0.37; valuable ships +3.34 to +3.41; no in-flight cost (iteration 2) gave a much smaller gain (D15, staff Q19). The healthy-completion value has no source (staff Q13).
9. **Fragility to a wrong healthy baseline:** SARSOP's regret is 4.2 vs the best rule's 0.9 at 0.0746 — [iter5_findings §3](../../results/iter5_findings.md).
10. **Two unconverged scenarios** (s = 0.93) hit the 300 s limit (D27).
11. **Harm below the silent floor** on the Pareto plot is an accounting asymmetry (D50, staff Q22).
12. **The discretised observations** lose 17–24% of the per-window evidence (tuned alphabet); no online solver was built. The ceiling bounds its possible gain at 0.55–0.62 outage-min/100.
13. **Silent faults are invisible by construction.** Harm cannot fall below 4.4 outage-min/100 without blind rollbacks.

### Inferences
- The strongest honest framing (from the Improving report): the pre-registered tests locate a specific broken assumption, the same-age-baseline offset. Industry avoids that offset by comparing against a fresh same-age baseline (Google/Waze blog, flagged unverified). **(inference)**

### Gaps
- No ρ (onset hazard) experiment was run, so the effect of onset on SARSOP is unquantified (D57 "not taken").
- The persistent-offset model is not built, so no quantitative fix for T1 exists.

---

## Q4. Reproducibility facts to state

### Takeaway
State the following:
- Python 3.12 with `uv` (locked by `uv.lock`) and SARSOP_jll v0.96.1;
- seeds 1001 (tuning) and 2002 (evaluation), plus 3101/4201/5301;
- 200 tuning and 1,500 evaluation releases per health state; a 2,000-step cap;
- a 300 s SARSOP limit with 1e-4 absolute / 1e-3 relative gap;
- one script per result, all reading committed results.

### Cited Findings
- **Environment:**
  - Python 3.12 via `uv sync` from `uv.lock`;
  - pytest; matplotlib with mpltern;
  - developed on Windows 11 and a Linux cloud container (4 CPUs) — [CLAUDE.md](../../CLAUDE.md); [handover.md](../../docs/handover.md).
- **SARSOP:**
  - binary from the JuliaBinaryWrappers SARSOP_jll v0.96.1 release (`SARSOP.v0.96.1.x86_64-linux-gnu-cxx11.tar.gz`, or the Windows mingw build), fetched by `scripts/fetch_sarsop.py`;
  - only `.pomdpx` input works; run as a subprocess; the binary is not in the repo (licence) — [CLAUDE.md](../../CLAUDE.md); [fetch_sarsop.py](../../scripts/fetch_sarsop.py); D3.
  - Settings: `--precision 1e-4`, then relative 1e-3 (`REL_GAP`); `--timeout 300` — [experiment.py](../../src/canary/experiment.py), [run_iter2.py](../../scripts/run_iter2.py).
- **Seeds and episodes:**
  - tuning 1001, evaluation 2002;
  - n_tune 200 and n_eval 1,500 per health state;
  - extra tuning seeds 3101, 4201, 5301 — [experiment.py](../../src/canary/experiment.py); [run_iter3.py](../../scripts/run_iter3.py); [tuning_seeds_log.txt](../../results/iter5/tuning_seeds_log.txt).
  - T1 simulated windows: seed 3003; ≥ 20 simulated windows per real window; block bootstrap with 12-window (1 h) blocks and 2,000 resamples — [real_false_alarms_notes.md](../../results/iter5/real_false_alarms_notes.md).
- **Commands** ([CLAUDE.md](../../CLAUDE.md)):
  - `scripts/fit_noise.py` → `results/iter5/noise_fit.json`.
  - With `CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions`:
    - `run_iter2.py --name iter5/sweep`;
    - `run_iter3.py` (misspecification);
    - `run_iter4.py costs|pareto`;
    - `make_figures.py` → `figures/paper/iter5`.
  - Real-data tests: `real_false_alarms.py` (T1), `ibm_incidents.py` (T2), `firefox_replay.py` (T3), `gitlab_false_alarms.py --results results/iter5` (T4).
  - D57 scripts: `value_ceiling.py`, `paper_stats.py`, `cusum.py`, `distill_policy.py`, `tuning_seeds.py`, `policy_structure.py`.
  - Tables: `scripts/iter3_tables.py --dir results/iter5`.
- **Runtimes:**
  - misspecification run: 6,641 s, about 1.8 h ([misspec_log.txt](../../results/iter5/misspec_log.txt));
  - Pareto: 1,420 s with the solution cache ([pareto_log.txt](../../results/iter5/pareto_log.txt));
  - T1: 100 s ([real_false_alarms_notes.md](../../results/iter5/real_false_alarms_notes.md));
  - full iteration 5 rerun: about 12 hours of computing (D56);
  - CLAUDE.md estimates: sweep about 30 min (set by the SARSOP limit); prices about 1 h on 3 workers; Pareto 1–2 h.
- **Data:**
  - Wikimedia Grafana (MediaWiki canary, about 1.2% of traffic, vs main; Envoy counters);
  - IBM Cloud Console (quiet days 2024-01-24/28, 25 incidents);
  - IPFS gateway logs (7–21 Mar 2022, 3.9 GB streamed once, D54);
  - Mozilla crash counts; GitLab canary issues;
  - only intentionally public data (D26); `data/` is gitignored — [preregistration §2](../../docs/plans/iteration-5-preregistration.md); [real_false_alarms_notes.md](../../results/iter5/real_false_alarms_notes.md).
- **Freeze:**
  - no new experiments after Fri 27 Nov;
  - `/code-review`, the `paper-freeze` tag and a figure rerun by Sun 29 Nov (D57, superseding D54's 30 Nov);
  - merging to `master` needs the user's OK (D52).

### Inferences
- Cite the SARSOP build as Kurniawati et al. 2008 + APPL + SARSOP_jll v0.96.1 (staff Q8 default). **(inference from the staff-question default)**

### Gaps
- The runtimes for the iteration 5 sweep and price runs are not in their logs (no elapsed-time line).
- The hardware for the final runs is not recorded per run.

---

## Cross-file inconsistencies to fix or word carefully

1. **State count.** CLAUDE.md ("21 states") and the Improving report ("the 21 states stay") predate the silent state. The code has 4 × 7 = **28 states**. CLAUDE.md's "~10 observation symbols" is also out of date: there are 17 with the tuned alphabet.
2. **Latency offset percentages mix conventions.**
   - The findings' 6.0% (week C) and 7.7% (week D) are the mean log differences × 100 (0.0594 and 0.0771, healthy windows). As ratios these are 6.1% and 8.0% — [real_false_alarms_notes.md](../../results/iter5/real_false_alarms_notes.md).
   - D37's "5.3%" is a ratio (log 0.052). D37's update says "7.7% and 6.1%" for Mar/Sep.
   - The findings' "detrended SD 0.064" is the all-windows row; the healthy-window value is 0.063.
3. **Week naming.** The findings use weeks C/D, with C = 9–16 Sep 2026 and D = 11–18 Mar 2026. The pre-registration says "weeks C+D (Mar and Sep 2026)" (reversed order). The figure labels "Mar" and "Sep".
4. **T2 "most sensitive rules detect 15–22% … with 2–6 false alarms per 100 calm windows"** ([iter5_findings §5](../../results/iter5_findings.md)). The tuned Argo static rule detects 22.9% at 1.56 false alarms per 100 (26% of runs) at both drifts — [ibm_incidents_summary.csv](../../results/iter5/ibm_incidents_summary.csv). That is outside both ranges. The pre-specified comparison is unaffected (Argo has more false alarms than SARSOP).
5. **Value-ceiling numbers.** The Improving report's scratch figures (0.48 gap, 95.5% / 81.9%, KL 76–82%, "about 68 margins") are superseded by the committed ones (0.55 / 0.62; 95% / 81% and 94% / 78%; 76–83%; 72 margins). Cite only `value_ceiling.csv`, `evidence_per_window.csv` and `stats.md`.
6. **"Best tool default"** is B1 at both drifts in the scorecard, but per-drift in value_ceiling (25% at 0.0746 = CodeDeploy default) and in [iter5_findings §1](../../results/iter5_findings.md).
7. **"Never holds at 10%"** ([iter5_findings §11](../../results/iter5_findings.md)) describes the rounded points table and the reachable behaviour.
   - The exact-points table has a narrow hold band at 10% (progress ≤ 5.97, rollback ≥ 6.20).
   - Over the whole belief grid, hold covers 40% (0.0373) and 57% (0.0746) of the 10% simplex ([policy_structure.csv](../../results/iter5/policy_structure.csv)), and the policy_map_row figure shows that region.
   - The paper should say "in practice / on reached beliefs". **(inference)**
8. **Belief-trace titles** report medians of 20 releases (25 vs 30 min); the tables report means over 1,500 (26 vs 33).
9. **QMDP/FIB's return.** The healthy-release return (−0.1999, Improving report, from costs_table) differs from the prior-weighted return (−0.21397, value_ceiling.csv), and "+124.96 behind" is a step-cap artefact. Use "never ships".
10. **Freeze date.** CLAUDE.md says "freeze by Mon 30 Nov"; D57 moves it to Sun 29 Nov with no new experiments after Fri 27 Nov.
11. **D19 (τ = 0.10)** is still marked "Active" in the decisions index, although D34 and then D54 replaced its value. Mark it superseded or explain.
12. **Possible colour bug in margins_forest:** see Q2.
