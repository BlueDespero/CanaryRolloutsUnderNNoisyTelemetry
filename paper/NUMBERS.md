# Where each number in the paper comes from (D75 P5)

Every number the paper quotes should trace to a file under `results/iter5r/`, unless another path is given. Before submitting, check each quoted number against its source. After the freeze, regenerate (`paper/REPRODUCE.md`) and confirm that `git status` is clean.

Unless stated otherwise:
- drift 0.0344 (the fitted, headline value);
- "points" are percentage points;
- intervals are 95% bootstrap intervals.

## Tables

| Table (`paper/tables/`) | Written by | Reads |
|---|---|---|
| `model.tex` | `scripts/paper_tables.py` | `noise_fit.json`, the model parameters |
| `per1000.tex` | `scripts/reviewer_tables.py` | `stats_ladder.csv`, `sweep_table.csv` (Argo row). D79 layout: healthy releases rolled back and mild-bug releases shipped as % of that kind of release (`healthy_rolled_back`, `mild_shipped`); minutes to ship a healthy release; "Time saved by SARSOP" = 1 − SARSOP's minutes / the row's minutes (SPRT +22%, the belief threshold −3% because it never holds); "Harm" is harm to users per 1,000 releases; "Overall score vs SARSOP" is the whole score gap per 1,000, ten times the per-100 margin (SPRT +14.2 per 1,000 = +1.42 per 100) |
| `tradeoff.tex` (D81) | `scripts/frontier_tables.py` | `frontier_budget.csv` (matched mild-bug budgets; chosen on tuning releases, scored on evaluation releases; rule minus SARSOP, 95% paired bootstrap). Headline components with intervals: `results/iter5r/frontier_summary.md` from `frontier_headline.csv` |
| `tradeoff.pdf`, `tradeoff_2x.pdf` (D81) | `scripts/make_figures.py` | `frontier_grid.csv` (evaluation releases, wrong rollbacks ≤ 0.2%); SARSOP's points are the harm-weight solves of `run_iter4.py pareto` |
| `ladder.tex` | `scripts/paper_tables.py` | `stats_ladder.csv` |
| `compute.tex` | `scripts/reviewer_tables.py` | solve logs and timing runs |
| `realdata.tex` (main, 6 rows) | `scripts/paper_tables.py` | below |
| `realdata_appendix.tex` (all rows) | `scripts/paper_tables.py` | below |
| `realdata_verdicts.tex` (body, D77) | `scripts/paper_tables.py` | `pooled_real_decisions.csv`, `heldout_t6h_{static,onset}_decisions.csv`, `fair_tests_decisions.csv`, `onset_ibm_decisions.csv` (SARSOP minus the tuned SPRT) |

## Figures

| Figure (`paper/figures/`) | Drawn by `scripts/make_figures.py` from |
|---|---|
| `model_diagram.pdf` | model parameters |
| `margins_forest.pdf` | `stats_margins.csv` (sweep and misspecification margins) |
| `value_ceiling.pdf` | `value_ceiling.csv`, `distilled_eval.csv` |
| `realdata_forest.pdf` | `pooled_real_{decisions,rates}.csv`, `heldout_t6h_{static,onset}_decisions.csv`, `fair_tests_decisions.csv` (IBM static), `onset_ibm_decisions.csv` (IBM onset) |
| `worked_example.pdf` | `worked_example_{traces.csv,cases.json}` |
| `curves_mozilla.pdf` | `curves2_mozilla_points.csv` (includes D74's rows), `d76_dial_mozilla_points.csv` (the dial) |
| `overview.pdf` (Figure 1, D77) | `value_ceiling.csv`; gains per 1,000 releases (ten times the per-100 values in `stats.md`) |
| `heldout_shift.pdf` (D77) | `heldout_budget_points.csv` (15% budget) |
| `policy_bands.pdf` (D77) | SARSOP's alpha vectors at drift 0.0344 (solution cache), evaluated along P(bad) at each stage |
| `margins_forest.pdf` | `stats_margins.csv`, per 1,000 releases (ten times `margin_min_per_100`) |
| `key_results.pdf` (D77) | `heldout_t6h_onset_summary.csv`, `d76_inject_selected.csv`, `stats.md` §0, §3, §4 |
| `bounds.pdf` (D77, appendix) | `sweep_checks.json` (main rows), `value_ceiling.csv` |
| `injection.pdf` (appendix) | `d76_inject_selected.csv`, `d76_inject_contrasts.csv` |

## Real-data numbers quoted in the skeleton notes

| Quantity | Value | File | Row or column |
|---|---|---|---|
| Pooled T6-T8 cases | 208 real, 496 noise | `pooled_real_rates.csv` | test "pooled (cases)", n_bad, n_noise |
| Pooled onset minus SPRT, detection | +13.0 [8.2, 17.8] | `pooled_real_decisions.csv` | variant "onset q 0.002", test "pooled (cases)", rule B6 SPRT |
| Pooled onset minus SPRT, wrong flags | +3.2 [0.8, 5.8] | same | same |
| Pooled static minus SPRT | +3.4 [-2.4, 8.7]; +0.8 | same | variant "static" |
| Leave-one-test-out range, onset detection | +10.0 to +16.4 | `pooled_real_loo.csv` | variant onset, rule B6 SPRT |
| T6h cases | 88 real, 203 noise | `heldout_t6h_runs.csv` | SARSOP rows at drift 0.0344 |
| T6h onset minus SPRT | +19.3 [11.4, 28.4]; +9.4 [5.4, 13.8] | `heldout_t6h_onset_decisions.csv` | rule B6 SPRT, drift 0.0344 |
| T6h static minus SPRT | +12.5 [2.3, 22.7]; +1.0 [-4.4, 6.4] | `heldout_t6h_static_decisions.csv` | same |
| T6h rates (onset, static, SPRT) | 47.7/28.6, 40.9/20.2, 28.4/19.2 | `heldout_t6h_{onset,static}_summary.csv` | detected_share, wrong_flag_share |
| AUC pooled (onset, static, CUSUM, Wald, GLR) | 0.655, 0.613, 0.601, 0.582, 0.695 | `evidence_auc_auc.csv` | test "pooled" |
| AUC onset minus CUSUM, pooled | +0.054 [0.027, 0.084] | `evidence_auc_contrasts.csv` | test "pooled" |
| AUC onset minus GLR, pooled | -0.040 [-0.066, -0.013] | same | same |
| Mozilla curves, onset at the 15% budget | 58.3% at 14.0% vs 42.6% at 11.1% | `curves2_mozilla_decisions.csv` | analysis "matched budget", budget 0.15 |
| GLR best within 15% | 67.8% at 14.4% | `curves2_mozilla_points.csv` | family GLR |
| Worked example alarms | onset and CUSUM 1.75 h, SPRT 6.45 h, static none | `onset_real_t6_runs.csv`, `latency_only_t6_runs.csv` | summary 46547, delay_h |
| T9 Chromium dropped | 8 of 150 alerts passed the per-class minimum | `docs/decisions.md` D73 outcome | |
| Offset+onset on IBM (fitted drift) | 12.6% detected, 0.70 false alarms per 100 calm; minus onset only +1.7 [-2.3, 6.3], -0.89 [-1.21, -0.61] | `offset_onset_{summary,decisions}.csv` | segments "preregistered" |
| D76 raw filter, simulation | mild bugs shipped 1.9% to 0.8%; −0.19 ± 0.02 outage-min/100 | `d76_sim.csv` | filter "raw", drift 0.0344 |
| D76 raw filter, pooled T6-T8 | static raw 33.2% / 7.3%; minus symbols −0.5 [−4.8, 3.8], −4.2 [−6.7, −1.8] | `d76_pooled_{rates,decisions}.csv` | variant "static / raw", test "pooled (cases)" |
| D76 AUC | static raw minus symbols +0.025 pooled, +0.050 [0.014, 0.089] T6h; offset+onset raw t3 0.734 | `d76_auc_{auc,contrasts}.csv` | test "pooled", "t6h" |
| D76 dial, Mozilla 10% | static P(bad) 45.2% at 8.0% vs GLR 33.9% at 9.1%: +11.3 [3.5, 19.1] | `d76_dial_mozilla_decisions.csv` | matched budget 0.1 |
| D76 price sweep | 41-43% detected, 11.3-12.0% wrong flags, costs 0.003-1 | `d76_price_mozilla.csv` | |
| D76 injection, 10% false alarms | 5% slowdowns: offset+onset dial 57.2%, CUSUM 10.6%, GLR 11.4% | `d76_inject_selected.csv`, `d76_inject_contrasts.csv` | budget 0.1 |
| D76 offset+onset, Mozilla | minus onset: wrong flags +6.2 [2.8, 9.7] | `d76_pooled_decisions.csv` | variant "offset+onset / symbols", rule "ref: onset / symbols" |
| IBM, T2 | see `realdata.tex` row 2 | `ibm_incidents_summary.csv`, `onset_ibm_summary.csv` | preregistered segments |

## Simulation numbers

The headline margins, Holm and TOST results, the ladder and the value ceiling are in `results/iter5r/stats.md` (written by `scripts/paper_stats.py`) and `results/iter5r_findings.md` sections 1-5. Quote them from `stats.md`, which is the generated file.

- Robustness count (figure `fig:forest`, `CLAIMS.md` P): **69 of 72** margins are wins, from **36** settings (noise levels, prices, wrong-model worlds) at **2** drifts; two ties and one loss (A, B, C). Source: `results/iter5r/stats.md`.
- Speed in wrong-model worlds (D87, post hoc; `frontier_worlds_budget.csv`, `frontier_worlds_describe.csv`, findings §17): 5.1 to 8.2 minutes faster with 60% silent bad releases; rules wrongly roll back at least 48.6% under 10× latency drift; SARSOP's lowest mild-bug rate 7.7% under twice-as-noisy errors, 7.9 [7.6, 8.3] minutes faster at its most cautious weight.

## Per-stage belief rules (D77, post hoc; `stage_thresholds.csv`)

| Quantity | Value (fitted / 2× drift) | Column |
|---|---|---|
| One threshold per stage, no hold: share | 80% / 71% | `share_of_attainable_gain` |
| Two thresholds with hold, 9 symbols: share | 88% / 85% | same |
| SARSOP on 9 symbols minus that rule | +0.27 ± 0.12 / +0.27 ± 0.13 per 100 (± SE) | `sarsop_fixed9_minus_rule_*` |
| Two thresholds with hold, SARSOP's symbols: share | 94% / 89% | `share_of_attainable_gain` |
| SARSOP minus that rule | +0.15 ± 0.09 / +0.51 ± 0.15 per 100 (± SE) | `sarsop_minus_rule_*` |

