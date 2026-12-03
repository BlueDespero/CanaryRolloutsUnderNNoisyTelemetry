# Claims hierarchy (D76 item 5)

This page ranks what the evidence supports, so the paper leads with one claim and labels the rest. It organises results for the student. It is not paper prose: the wording of every claim in the paper is the student's (course rule D7).

**How to read the status column:**
- **Pre-registered:** the test, its data and its measure were committed before the result was seen (`docs/analysis-registry.md` gives the commit).
- **Planned:** written down before the run, but chosen after earlier results were seen.
- **Post hoc:** chosen after seeing results. A plan was still committed before each run, but the choice of analysis was informed by earlier outcomes.

Numbers are at the fitted drift (0.0344) unless stated. "Outage-min/100" is outage-equivalent minutes per 100 releases. Bracketed intervals are 95%; a ± value is one standard error (so +1.42 ± 0.10 has the 95% interval 1.23 to 1.61).

## Primary claim

| # | Claim | Evidence | Status | Source |
|---|---|---|---|---|
| P | In a simulator calibrated to public production data, SARSOP's policy costs less than every tuned industry rule. | +1.42 ± 0.10 outage-min/100 over the tuned SPRT (+1.71 at 2× drift); 69 of 72 margins are wins and 67 survive Holm; 95% of the attainable gain against 82% for the SPRT; mild bugs shipped 1.9% (1.3-2.8) against 5.2% (but see P′ and D81: with SARSOP's 16 symbols or raw numbers the rules match or beat this mild-bug rate at the cost of speed; the rollback difference is not significant). Concrete framing for the abstract (D79): a healthy release ships in 25.7 against 33.0 minutes (22% less time; the floor is 25 minutes, one 5-minute check per stage); harm to users barely differs (4.63 against 4.84 outage-min/100), so the claim is "catches more mild bugs and ships faster", not "fewer outages". Against the visible-bug oracle SARSOP leaves 0.51 outage-min/100 of avoidable cost and the SPRT 1.93 (74% less). | Pre-registered (the iteration 5 fit gives the same headline: +1.43); iter5r is the post hoc refit (D58) | `results/iter5r/stats.md`, `results/iter5r_findings.md` §1-2 |
| P′ | At equal safety, SARSOP ships healthy releases faster than any tuned rule, whatever the rule reads. | At every mild-bug budget (wrong rollbacks ≤ 0.2%), the fastest rule setting is slower than SARSOP by +5.1 to +8.2 min per healthy release on raw numbers, +8.3 to +10.2 on SARSOP's 16 symbols (fitted drift; 95% intervals within ±0.4 min); figure `tradeoff`. The strongest rule, CUSUM on raw numbers: SARSOP +5.4 [+5.2, +5.6] min faster, mild bugs equal (−0.3 [−1.0, +0.5] points), overall +0.70 [+0.57, +0.87] outage-min/100. Wrong rollbacks: no clear difference (headline SPRT +0.20 [0.00, +0.47] points). | Post hoc (D81), extends P | `frontier_summary.md`, `tables/tradeoff.tex`, `figures/tradeoff.pdf` |

## Secondary claims

| # | Claim | Evidence | Status | Source |
|---|---|---|---|---|
| S1 | Most of the gain comes from holding when unsure with stage-dependent thresholds on an exact belief; planning finds them, and adds a small further amount on the same symbols. | Ablation ladder: belief threshold (one threshold, no hold) 71% of the attainable gain; SPRT and CUSUM 82%; SARSOP on the default symbols 91%, on its tuned symbols 95%. Post hoc rungs (D77): one threshold per stage, no hold, 80%; two thresholds per stage with hold, 88% (SARSOP on the same 9 symbols leads by +0.27 ± 0.12 outage-min/100); the same rule on SARSOP's symbols 94% (SARSOP leads by +0.15 ± 0.09, not significant; +0.51 ± 0.15 at 2× drift). QMDP and FIB never ship. | Planned (D57); per-stage rungs post hoc (D77) | `stats.md` §0, `stage_thresholds.csv`, `paper/tables/ladder.tex` |
| S2 | The policy compresses into a per-stage points table with almost no loss. | Points table behind SARSOP by 0.03 (fitted) and 0.08 (2×) outage-min/100. | Planned (D57) | `distilled_eval.csv` |
| S3 | The simulation win survives misspecified worlds, with one named exception that a model extension removes. | 26 of the 28 wrong-model margins (14 worlds at two drifts) are wins; one is an inconclusive tie (healthy errors 0.15% at 2× drift). The loss: a canary steadily 5.3% slower (−3.66; post hoc world). The offset-aware model turns it into +2.39 ± 0.07 and costs 0.12 when there is no offset. | Pre-registered worlds (D28, D36); the offset world and model are post hoc (D55, D61) | `misspec_table.csv`, `offset_model.csv` |
| S4 | On real incidents and real labelled regressions the evidence is mixed, and the limit is the observation model. | T2 IBM: SARSOP 8.0% detected, 1.35 false alarms per 100 calm windows, against the best rule at no more false alarms 7.4%, 0.46. Pooled T6-T8: onset SARSOP +13.0 [8.2, 17.8] detection and +3.2 wrong flags against the tuned SPRT ("no clear difference"). Held-out T6h: +19.3 [11.4, 28.4] and +9.4. A GLR on raw values ranks real regressions best (AUC 0.695 against 0.655). | T2 and T6h pre-registered; T6-T8 and the AUC post hoc | `realdata.tex`, `heldout_t6h_*`, `pooled_real_*`, `evidence_auc_*` |

## Exploratory (post hoc; report as such)

| # | Result | Evidence | Source |
|---|---|---|---|
| E1 | Allowing a release to turn bad mid-rollout (onset model) helps on IBM. | 10.9% detected, 1.60 false alarms per 100 calm windows; better than 3-4 tuned rules (D69 counted 10 rules, D76 counts V0's 9), worse than 1. | `onset_ibm_*` (D69) |
| E2 | Adding the latency offset to the onset model halves its IBM false alarms. | 12.6%, 0.70; minus onset only: +1.7 [−2.3, 6.3] detection, −0.89 [−1.21, −0.61] false alarms. | `offset_onset_*` (D75 #3) |
| E3 | SARSOP's operating point barely moves with its cost or prior. | Static SARSOP 41-44% detected at 9-12% wrong flags for P(bad) 0.01-0.4. | `curves2_mozilla_*` (D75 #2) |
| E4 | Raw numbers instead of symbols, with the same plan, help in simulation. | Mild bugs shipped 1.9% to 0.8%; −0.19 ± 0.02 outage-min/100 (−0.11 ± 0.05 at 2×). | `d76_sim.csv` (D76 #1) |
| E5 | With the same plan, raw numbers rank real regressions better than symbols, and the gap to a raw-value detector closes. | AUC static raw minus symbols +0.025 [+0.001, +0.050] pooled, +0.050 [+0.014, +0.089] on held-out T6h; static raw beats the GLR on T6h (+0.052); best pooled score offset+onset raw t3 0.734 against GLR 0.695. | `d76_auc_*` (D76 #1) |
| E6 | Raw numbers cut noise flags on pooled real alerts, but not on the held-out set, and add false alarms on calm real series. | Pooled T6-T8 static raw minus symbols: detection −0.5 [−4.8, +3.8], wrong flags −4.2 [−6.7, −1.8]; "better" than the tuned SPRT and CUSUM. T6h: detection −6.8, wrong flags 0. Injection: +3.0 to +8.2 points of false alarms. | `d76_pooled_*`, `d76_inject_*` (D76 #1, #4) |
| E7 | A threshold on SARSOP's belief is a usable dial; its cost and prior are not. | Mozilla, 10% wrong flags: static P(bad) 45.2% against GLR 33.9% (+11.3 [+3.5, +19.1]). Price sweep over a 333-fold range: 41-43% detected, 11-12% wrong flags. T6h: no dial setting works. | `d76_dial_*`, `d76_price_mozilla.csv` (D76 #3) |
| E8 | On known slowdowns injected into real calm series, the offset+onset belief detects far more small shifts at the same false-alarm share. | 10% false alarms: 5% slowdowns detected 57.2% against CUSUM 10.6% and GLR 11.4% (+46 points, intervals about ±5); false alarms +0.4 to +0.6 points. The injected step matches the onset model's assumption. | `d76_inject_*` (D76 #4) |
| E9 | The offset+onset model is not a general fix. | Mozilla pooled: offset+onset minus onset wrong flags +6.2 [+2.8, +9.7] (on IBM it halves false alarms, E2). | `d76_pooled_*` (D76 #2) |
| E10 | A finer alphabet helps on IBM, where it can be solved; raw numbers and the dial do not. | IBM fitted drift: 12-level onset 11.4% detected, 0.74 false alarms per 100 calm windows against onset's 10.9%, 1.60 (minus onset −0.86 [−1.12, −0.61]); better than 3 tuned rules, worse than none. Raw numbers: false alarms ×2-3. Dial: no setting within 1 false alarm except offset+onset. On Mozilla the fine alphabet adds little (latency-only solves end at 3-9% gaps). | `d76_ibm_*`, `d76_pooled_*`, `d76_solves.csv` (D76 #1, #3) |
| E11 | At equal noise on held-out real alerts, SARSOP is not much worse than the tuned rules, but equivalence cannot be shown. | D82: no pair equivalent within 10 points (90% intervals span 20-30 points); SARSOP static minus tuned SPRT +3.4 [−5.7, +18.2] (90%), so not more than 10 points worse. | `heldout_budget_decisions.csv` (D82) |
| E12 | Calibrating the drift per series does not rescue the real-data comparison. | D83: every method becomes more sensitive and noisier; held-out at 15%: calibrated SARSOP dial minus calibrated SPRT −8.0 [−22.7, +4.5] detection, −6.4 noise flags; noise budgets overshoot to 23-30%. | `calibrated_*` (D83) |
| E13 | A heavy-tailed (t3) latency model does not make SARSOP clearly better on held-out real alerts. | D86: as solved, "SARSOP better" than the t3 SPRT on the 2025-26 alerts (+8.7 [+0.9, +17.4] detection) but "rule better" on the held-out 2023-24 alerts (equal detection, +7.4 [+2.0, +12.8] noise flags); held-out matched budget at 15%: −4.5 [−13.6, +15.9], no clear difference. | `heavytail_*` (D86) |

## Not claimed

- **Real-data superiority:** no real test shows SARSOP better than the best tuned rule on both detection and false alarms at once. The closest are post hoc: static SARSOP with raw numbers on pooled T6-T8 (fewer wrong flags at equal detection; not replicated on T6h) and the belief dials (E7, E8).
- **Generality beyond the tested data:** the data are latency and error series from four organisations' public archives.
- **The value of the planning prior or cost as a tuning knob:** see E3.
