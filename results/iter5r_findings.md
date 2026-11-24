# Iteration 5r findings: the adjacent-window drift refit (D58)

Calibration `iter5r`: latency drift tau fitted from adjacent 5-minute windows only.
The main scenarios use tau 0.0344 (the fit) and 0.0688 (twice the fit). Everything
else is as in iteration 5. The pre-registered calibration `iter5` (tau 0.0373 and
0.0746) stays as the robustness check. This refit was decided after a code review,
so it is post hoc (D58). The run was `scripts/run_all.py`, all 18 steps, finished
24 Nov 2026 18:12 UTC after four container restarts. Every step was resumed from the
solution cache. Facts and tables only; the paper's prose is the student's.

Units: margin = SARSOP minus the best rule, in outage-equivalent minutes per 100
releases (1 score unit = 294 outage-min/100). ± is the standard error unless a 95%
interval is stated.

## 1. Headline (main scenarios, evaluation seed 2002)

| | iter5 (pre-registered) | iter5r (headline) |
|---|---|---|
| Margin over the tuned SPRT, fitted drift | +1.43 ± 0.11 (tau 0.0373) | +1.42 ± 0.10 (tau 0.0344) |
| Margin over the tuned SPRT, 2× drift | +1.69 ± 0.10 (tau 0.0746) | +1.71 ± 0.10 (tau 0.0688) |
| Margin over tuned CUSUM (B8) | +1.53 / +1.66 | +1.38 / +1.67 |
| Tuning seeds 1001, 3101, 4201, 5301 | +1.43 to +1.96 | +1.42 to +1.94 |
| SARSOP share of the attainable gain | 95% / 94% | 95% / 94% |
| Tuned SPRT share | 81% / 78% | 82% / 78% |
| SARSOP as a points table, behind SARSOP | −0.01 / +0.05 | +0.03 / +0.08 |
| SARSOP: healthy rolled back; mild bugs shipped; minutes to ship | 0.0%; 1.7%; 26 | 0.0% (0.0–0.3); 1.9% (1.3–2.8); 26 |
| Tuned SPRT: same | 0.2%; 6.2%; 33 | 0.2% (0.1–0.6); 5.2% (4.2–6.4); 33 |

Sources: `results/iter5r/stats.md`, `stats_ladder.csv`, `tuning_seeds_log.txt`,
`paper/tables/ladder.tex`. The intervals in brackets are Wilson 95%. The iter5r ±
uses the paired standard error from `stats_margins.csv`.

## 2. All 72 margins

| | iter5 | iter5r |
|---|---|---|
| Wins / ties / losses (95% intervals) | 67 / 5 / 0 | 69 / 2 / 1 |
| Wins after Holm (family-wise 5%) | 67 | 67 |

- **The loss (post hoc, D55):** the wrong-model world where the canary is 5.3% slower
  for every release, healthy ones included. This offset is the steady healthy-canary
  latency offset T1 found in Wikimedia data. At tau 0.0344, SARSOP minus the best
  rule is −3.66 (95% interval −4.61 to −2.71). The best rule here is Flagger's
  documented default (B1, k=1, N=10). It never rolls back a healthy release in this
  world, but it ships 7.9% of mild bugs.
  - At tau 0.0373 (iter5) the same world was a tie (−0.61 ± 0.40, against Kayenta).
  - At 2× drift (0.0688 and 0.0746) it is a win under both fits.
- **Why (from `misspec_table.csv`, tau 0.0344):** under this offset SARSOP wrongly
  rolls back 6.5% of healthy releases (3.5% at tau 0.0373), and the tuned SPRT
  9.9%. SARSOP still beats the tuned SPRT (0.190 against 0.176), but a lower
  drift makes a steady +5.3% look more like the +5% mild bug. Re-solved knowing
  the offset, SARSOP rolls back 0.0% of healthy releases and returns 0.211.
- **The two ties:**
  - sweep, error_cv = 0 at 2× drift: +0.15 ± 0.07, equivalent within ±0.5;
  - healthy errors 0.15% at 2× drift: +0.56 ± 0.47, inconclusive.

The forest figure (`figures/paper/iter5r/margins_forest.pdf`) now draws the loss as
a filled black square.

## 3. Real-data tests (`paper/tables/realdata.tex`)

| Test | iter5 | iter5r |
|---|---|---|
| T1 real/simulated healthy flag rate, errors (weeks C; D) | 0.88; 0.95 | 1.13 (1.01–1.25); 0.98 (0.86–1.11) |
| T1 same, latency | 2.11; 3.29 | 2.95 (2.69–3.19); 4.76 (4.65–4.86) |
| T2 IBM: SARSOP detected; false alarms / 100 calm windows | 6.9%; 1.27 | 8.0%; 1.35 |
| T2 best rule at no more false alarms | 7.4%; 0.46 | 7.4%; 0.46 |
| T3 Firefox 151.0 (exploratory) | SARSOP not flagged, 1 of 8 good flagged; SPRT hour 6, 2 of 8 | unchanged |
| T4 GitLab canary alerts not change-caused | 27–67% | unchanged (calibration-independent) |
| T5 MongoDB alerts triaged noise (D60) | — | 55% (47–66%); per commit 85% |

- **T1 latency:** the lower drift makes the simulation expect fewer latency flags on
  healthy windows. Real healthy windows flag 3.0–4.8 times as often as simulated
  (2.1–3.3 under iter5). This is the same offset as the loss in section 2.
- **T3's good set:** four of T3's eight "good" comparison releases (153.0, 154.0,
  155.0, 158.0) were held at 25% for crashes or incidents
  (`reports/data-search-2026-11-24-firefox-labels.md`). T3 is unchanged pending the
  user's decision.

## 4. What changed and what did not

- **Unchanged within noise:** the simulation headline, the ablation ladder, the value
  ceiling, the tuning-seed spread, the CUSUM comparison, the price sweep and the
  Pareto picture.
- **Changed:** the one assumption check that the lower drift makes harder. A healthy
  canary that is steadily slower than baseline (as in real Wikimedia data) now
  costs SARSOP more. At the fitted drift, SARSOP loses that post-hoc world to a lax
  tool default. Re-solving with the offset known removes the loss. That points to
  modelling the offset (future work, D59 template §7).
