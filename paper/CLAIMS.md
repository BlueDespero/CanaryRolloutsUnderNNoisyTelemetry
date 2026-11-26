# Claims hierarchy (D76 item 5)

This page ranks what the evidence supports, so the paper leads with one claim and labels the rest. It organises results for the student. It is not paper prose: the wording of every claim in the paper is the student's (course rule D7).

**How to read the status column:**
- **Pre-registered:** the test, its data and its measure were committed before the result was seen (`docs/analysis-registry.md` gives the commit).
- **Planned:** written down before the run, but chosen after earlier results were seen.
- **Post hoc:** chosen after seeing results. A plan was still committed before each run, but the choice of analysis was informed by earlier outcomes.

Numbers are at the fitted drift (0.0344) unless stated. "Outage-min/100" is outage-equivalent minutes per 100 releases. Intervals are 95%.

## Primary claim

| # | Claim | Evidence | Status | Source |
|---|---|---|---|---|
| P | In a simulator calibrated to public production data, SARSOP's policy costs less than every tuned industry rule. | +1.42 ± 0.10 outage-min/100 over the tuned SPRT (+1.71 at 2× drift); 69 of 72 margins are wins and 67 survive Holm; 95% of the attainable gain against 82% for the SPRT; mild bugs shipped 1.9% (1.3-2.8) against 5.2%, with no healthy release rolled back. | Pre-registered (the iteration 5 fit gives the same headline: +1.43); iter5r is the post hoc refit (D58) | `results/iter5r/stats.md`, `results/iter5r_findings.md` §1-2 |

## Secondary claims

| # | Claim | Evidence | Status | Source |
|---|---|---|---|---|
| S1 | The gain comes from planning over the belief, not from belief tracking alone. | Ablation ladder: belief threshold (exact belief, no lookahead) 71% of the attainable gain; SPRT and CUSUM 82%; SARSOP on the default symbols 91%; on its tuned symbols 95%. QMDP and FIB never ship. | Planned (D57) | `stats.md` §0, `paper/tables/ladder.tex` |
| S2 | The policy compresses into a per-stage points table with almost no loss. | Points table behind SARSOP by 0.03 (fitted) and 0.08 (2×) outage-min/100. | Planned (D57) | `distilled_eval.csv` |
| S3 | The simulation win survives misspecified worlds, with one named exception that a model extension removes. | 26 of the 28 wrong-model margins (14 worlds at two drifts) are wins; one is an inconclusive tie (healthy errors 0.15% at 2× drift). The loss: a canary steadily 5.3% slower (−3.66; post hoc world). The offset-aware model turns it into +2.39 ± 0.07 and costs 0.12 when there is no offset. | Pre-registered worlds (D28, D36); the offset world and model are post hoc (D55, D61) | `misspec_table.csv`, `offset_model.csv` |
| S4 | On real incidents and real labelled regressions the evidence is mixed, and the limit is the observation model. | T2 IBM: SARSOP 8.0% detected, 1.35 false alarms per 100 calm windows, against the best rule at no more false alarms 7.4%, 0.46. Pooled T6-T8: onset SARSOP +13.0 [8.2, 17.8] detection and +3.2 wrong flags against the tuned SPRT ("no clear difference"). Held-out T6h: +19.3 [11.4, 28.4] and +9.4. A GLR on raw values ranks real regressions best (AUC 0.695 against 0.655). | T2 and T6h pre-registered; T6-T8 and the AUC post hoc | `realdata.tex`, `heldout_t6h_*`, `pooled_real_*`, `evidence_auc_*` |

## Exploratory (post hoc; report as such)

| # | Result | Evidence | Source |
|---|---|---|---|
| E1 | Allowing a release to turn bad mid-rollout (onset model) helps on IBM. | 10.9% detected, 1.60 false alarms per 100 calm windows; better than 4 tuned rules, worse than 1. | `onset_ibm_*` (D69) |
| E2 | Adding the latency offset to the onset model halves its IBM false alarms. | 12.6%, 0.70; minus onset only: +1.7 [−2.3, 6.3] detection, −0.89 [−1.21, −0.61] false alarms. | `offset_onset_*` (D75 #3) |
| E3 | SARSOP's operating point barely moves with its cost or prior. | Static SARSOP 41-44% detected at 9-12% wrong flags for P(bad) 0.01-0.4. | `curves2_mozilla_*` (D75 #2) |
| E4 | Raw numbers instead of symbols, with the same plan, help in simulation. | Mild bugs shipped 1.9% to 0.8%; −0.19 ± 0.02 outage-min/100 (−0.11 ± 0.05 at 2×). | `d76_sim.csv` (D76 #1) |
| E5-E9 | D76 real-data results (raw filter, fine alphabet, offset+onset on Mozilla and Rust, the dial, injected regressions). | Filled in when the D76 runs finish. | `d76_*` |

## Not claimed

- **Real-data superiority:** no real test shows SARSOP better than the best tuned rule on both detection and false alarms at once.
- **Generality beyond the tested data:** the data are latency and error series from four organisations' public archives.
- **The value of the planning prior or cost as a tuning knob:** see E3.
