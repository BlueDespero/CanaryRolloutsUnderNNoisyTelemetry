# Iteration 3 findings (14 Nov 2026)

**Question:** is SARSOP's lead over the industry rules real, or an artifact of how we tested it? Iteration 3 checks five weaknesses (plan: `docs/plans/iteration-3.md`):
- under-tuned rules;
- a missing SPRT baseline;
- SARSOP's fixed observation labels;
- SARSOP being tested in the very world it was solved for;
- no real data passing through the rules.

**Numbers:** `results/iter3/tables.md`, built by `scripts/iter3_tables.py` from:
- `results/iter3/sweep_*` (22 scenarios);
- `results/iter3/misspec_*` (28 test worlds);
- `results/iter3/real_false_alarms*`.

**Units:** "outage-minutes per 100 releases" converts the score difference with 1 score unit = a critical bug reaching every user = 2.94 full-outage minutes (D9). "±" is a 95% paired interval: every policy sees the same simulated telemetry.

## Setup in one paragraph

- **Main scenarios** (D34, co-equal):
  - P(bad) 0.15, of which 30% are silent (bad, but invisible to the metrics);
  - per-window error-rate wobble 0.5;
  - in-flight cost 0.005 per window;
  - 3e4 requests per window;
  - latency drift τ = 0.05 (measured canary-minus-main on Wikimedia) or τ = 0.10 (noisy).
- **What changed since iteration 2:**
  - a deployed silent bug now harms users every window (D30);
  - the error-wobble integration bug is fixed;
  - the rules' tuning grids are wider (D33, D40);
  - SPRT is added as B6 (a test that adds up evidence window by window until it crosses a limit);
  - SARSOP's observation labels ("alphabet") are tuned per scenario like the rules' thresholds (D35).
- **Episodes:** 1,500 per true health state for evaluation, 200 per health state on a separate seed for tuning.

## 1. Main scenarios: SARSOP vs every rule

| Policy | Outage-min per 100 releases saved by SARSOP (τ 0.05 / τ 0.10) | Healthy rolled back | Regressions shipped | Minutes per healthy release |
|---|---|---|---|---|
| **SARSOP, tuned labels** | — | 0.1% / 0.0% | 1.3% / 1.2% | 27 / 28 |
| SARSOP, fixed 9 labels | +1.33 ± 0.27 / +1.70 ± 0.28 | 0.2% / 0.3% | 2.9% / 4.3% | 34 / 34 |
| Best tuned rule: SPRT (τ 0.05), Flagger static (τ 0.10) | +3.00 ± 0.39 / +3.67 ± 0.38 | 0.3% / 0.9% | 10.5% / 1.3% | 33 / 44 |
| Best oracle-tuned rule (tuned on the test episodes themselves) | +3.00 ± 0.39 / +3.50 ± 0.44 | | | |
| Best documented default: SPRT (α 0.05, β 0.2) | +7.43 ± 0.50 / +9.27 ± 0.79 | 2.1% / 5.9% | 0.6% / 1.2% | 77 / 75 |
| Best industry-tool default: Kayenta score | +10.97 ± 1.37 / +11.34 ± 1.38 | 18.7% / 18.7% | 4.9% / 7.1% | 28 / 28 |
| Flagger static default | +22.58 ± 0.18 / +22.53 ± 0.13 | 0.0% / 0.0% | 100% / 100% | 30 / 30 |
| Argo static default | +27.91 ± 0.27 / +27.86 ± 0.24 | 0.0% / 0.0% | 100% / 100% (60% of criticals too) | 30 / 30 |

- **No policy catches silent bugs.** SARSOP ships 99.8–99.9% of them, the rules 94–100%; the few rule catches are false-alarm luck. No policy ships a critical bug, apart from Argo's default (60%) and B0 (100%).
- **What SARSOP's margin is made of:**
  - against the best tuned rule, mostly speed and fewer missed regressions: about 6 minutes less per healthy release than SPRT, and 8 percentage points fewer regressions shipped at τ 0.05;
  - against the documented defaults, mainly the 95–100% of regressions those defaults ship.
- **Solver checks:** both main scenarios converged, pass every policy check, and no longer show the near-tie "non-monotone" flag (D21).

## 2. The sweep around each main scenario (22 scenarios)

**SARSOP beats the best tuned rule in all 22** (table 2 in `tables.md`).
- **Smallest margins: no noise at all.**
  - Drift 0: +0.26 ± 0.24 outage-min/100.
  - Error wobble 0: +0.32 ± 0.20 and +0.38 ± 0.18.
  - With clean metrics every sensible rule is nearly optimal.
- **Largest margins:**
  - heavy error wobble: +4.35 to +7.33;
  - few requests per window (1e4): +4.5 to +4.9;
  - a high in-flight cost (0.02): +4.20.
- **Bursty errors, lost in iteration 3 before D35:**
  - error wobble 1.0: +4.35 ± 0.63 (τ 0.05) and +5.51 ± 0.69 (τ 0.10);
  - error wobble 1.5: +5.54 ± 0.81 and +7.33 ± 1.00.
  - Previously −1.1 and −1.5 outage-min/100.
- **Tuned vs fixed labels (D35):**
  - the tuned labels add +1.3 to +1.7 in the main scenarios and up to +8.9 with heavy error wobble; about 0 without noise;
  - a 16-label alphabet with a "slight" step wins in 21 of 22 scenarios, mostly with the slight line at α = 0.3;
  - "moved line" wins only at drift 0.18.

## 3. Misspecification: prepared in one world, scored in another (28 worlds)

**Design (D28, D36).** SARSOP and the rules are prepared in a main scenario, then scored in a world that differs in one way. 26 worlds were committed before any run (pre-registered, commit `8de38c3`). 2 "canary 5.3% slower" worlds were added after seeing real data (post-hoc, D37). **Regret** is how much a policy loses compared with its version prepared in the true world.

- **SARSOP still beats the best rule in 26 of 28 worlds.**
- **The two losses**, both at τ 0.10:
  - **wrong healthy baseline** (true healthy error rate 0.15%, monitoring assumes 0.1%): −1.23 ± 1.18 outage-min/100;
  - **SARSOP planned as if metrics were clean** (drift 0, no wobble) while the world is the noisy main: −1.21 ± 0.86.
  - At τ 0.05 the same two worlds are wins: +2.49 ± 1.06 and +1.79 ± 0.65.
- **Where SARSOP is most fragile (its regret):**
  - weaker regressions than assumed (0.2% errors, +2.5% latency): 4.1–4.9 outage-min/100;
  - a wrong healthy baseline: 2.9 (τ 0.05) and 6.1 (τ 0.10);
  - the clean-metrics assumption: 2.0 and 5.0;
  - heavier error wobble (1.0): 2.8 and 4.1.
  - In those worlds the rules' regret is smaller (−3.1 to +3.0).
- **Where the rules are most fragile:** no latency drift (4.3) and heavier error wobble (2.1–3.0). SARSOP's regret there is 0.4–0.9 and 2.8–4.1.
- **Tuned vs fixed labels under misspecification:** mixed.
  - The fixed-label SARSOP has a large regret when drift is higher than assumed: 10.6 at τ 0.05 → 0.18, against 1.3 for the tuned labels.
  - It has a smaller regret under a wrong baseline (1.2–1.4) and heavier error wobble (−1.1 to −1.8).
- **Post-hoc "canary 5.3% slower":** SARSOP still wins, +0.91 ± 0.76 (τ 0.05) and +3.25 ± 0.44 (τ 0.10). Its regret there is 2.05 at τ 0.05, the scenario whose weak latency flag is most affected.

## 4. Real data: per-window false alarms (healthy windows)

Wikimedia canary vs main (2 weeks), Zenodo and NASA. Each real window is compared with simulated healthy windows of the same size and baseline (table 4; `real_false_alarms_notes.md` lists every approximation).
- **The fixed 9-label flags** (B1, Kayenta, SPRT, B7, fixed SARSOP):
  - τ 0.05: real 6.5% and 9.3% on Wikimedia, 12.0% on Zenodo, against 3.4–3.6% simulated;
  - τ 0.10: real 1.7–1.9% on Wikimedia (lower than simulated) and 7.1% on Zenodo;
  - NASA (errors only): 0.22% real vs 0.21% simulated.
- **The tuned labels' "slight" latency flag** (α 0.3): 50% (week a) and 81% (week b) at τ 0.05, against 30% simulated; 28% and 43% at τ 0.10.
  - Week b's healthy canary ran a steady 5.3% slower than main (D37).
  - The error channel's slight flag fires less often than simulated (12% vs 16–19% on Wikimedia).
- **The documented static gates** (Flagger, Argo, CodeDeploy, SLO burn rate) almost never fire on real healthy windows (0–0.5%), as in simulation.
- **Measured noise:**
  - Wikimedia canary-minus-main latency SD: 0.095 (week a) and 0.033 (week b), detrended 0.044 and 0.021;
  - healthy canary 5xx dispersion: 1.4 and 1.3 times Binomial.

## 5. Caveats and open points

- **Shortlist edge (D35):** four sweep scenarios chose α 0.4, the looser of the two shortlisted slight lines, so a looser line might score higher. Testing it needs a 3rd candidate per shape (the user chose 2). Waiting for the user.
- **Weak flags meet the realism gap:**
  - the flags that give the tuned alphabet its simulated advantage fire 1.7–2.7 times too often on real Wikimedia windows at τ 0.05;
  - the misspecification worlds that mimic this (wrong baseline, steady slowdown) cost SARSOP 2–6 outage-min/100;
  - staff questions 20 and 21.
- **Convergence:** the error-wobble 1.0 and 1.5 scenarios did not converge in 300 s (evaluated anyway, D27).
- **Near-tie flag (D21):** 7 sweep scenarios keep it; the main scenarios no longer do.
- **Standard errors on real data** treat windows as independent; neighbouring windows are correlated, so the real error bars are too narrow.
- **Unmatched blockers:** Wikimedia's release-blocker records end in 2023, so no 2026 canary window could be labelled as bad.
