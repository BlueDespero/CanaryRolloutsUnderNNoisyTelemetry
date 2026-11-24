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

## 5. Post-hoc additions decided on 24 Nov (D61-D66)

All are labelled post hoc. The headline (section 1) does not change.

### D61: offset-aware SARSOP (`scripts/offset_model.py`, `results/iter5r/offset_model.csv`)

A hidden canary latency offset (0 or +5.3%, prior 50/50, fixed within a rollout) gives
56 states. SARSOP ran 900 s per main without reaching the 1e-3 relative gap (gap 1.9e-3
and 2.3e-3); the policy is evaluated anyway.

| World | Policy | fitted drift 0.0344: healthy rolled back; mild shipped; offset model minus it (outage-min/100) | 2× drift 0.0688: same |
|---|---|---|---|
| no offset | SARSOP-offset | 0.00%; 3.3%; — | 0.00%; 2.5%; — |
| no offset | headline SARSOP | 0.00%; 1.9%; −0.12 ± 0.02 | 0.00%; 1.9%; −0.02 ± 0.02 |
| no offset | tuned SPRT | 0.20%; 5.2%; +1.29 ± 0.10 | 0.20%; 10.9%; +1.69 ± 0.10 |
| no offset | Flagger default | 0.00%; 84.5%; +6.90 ± 0.07 | 0.00%; 93.1%; +7.49 ± 0.05 |
| canary +5.3% | SARSOP-offset | 0.07%; 1.1%; — | 0.00%; 1.5%; — |
| canary +5.3% | headline SARSOP | 6.53%; 0.1%; +6.06 ± 0.48 | 0.40%; 0.9%; +0.38 ± 0.12 |
| canary +5.3% | tuned SPRT | 9.87%; 0.2%; +10.38 ± 0.58 | 0.20%; 4.6%; +1.85 ± 0.10 |
| canary +5.3% | Flagger default | 0.00%; 7.9%; +2.39 ± 0.07 | 0.00%; 79.2%; +6.83 ± 0.08 |

- **With the offset:** at the fitted drift the post-hoc loss becomes a win of +2.39 ± 0.07
  over Flagger's default, and +6.06 over the headline SARSOP.
- **Without an offset:** the extension costs 0.12 outage-min/100 (fitted drift), under
  D61's 0.5 limit, so it is close to a free fix rather than a trade-off.

### D62: P(bad) = 1% (`scripts/low_prior.py`, `results/iter5r/low_prior_table.csv`)

SARSOP minus the best tuned rule (now the belief threshold B7): +0.72 ± 0.09 (fitted drift)
and +0.68 ± 0.12 (2× drift) outage-min/100. SARSOP ships 3.0% and 4.7% of mild bugs, against
6.4% and 11.5% for the tuned SPRT, with no healthy rollbacks.

### D63: T3 relabel (`scripts/firefox_replay.py --relabel`, `results/iter5r/firefox_replay_relabel.csv`)

In this version 153.0, 154.0, 155.0 and 158.0 count as bad, and the baseline is the four
clean releases. No policy flags any of the four held releases within 10 days at either drift.
- **151.0:** flagged at hour 4 by the tuned SPRT and CUSUM and at hour 5 by Flagger (fitted
  drift); SARSOP flags it only at the 2× drift (hour 6).
- **Clean releases flagged:** Flagger 152.0, 157.0 and 159.0; SPRT and CUSUM 157.0 and 159.0;
  SARSOP none.
- **Why:** releases held at 25% reach fewer users, so their crash counts stay low (the
  counts-not-rates caveat in T3's pre-registration). The commit message of 836e453 says
  SARSOP flags nothing; that holds for the fitted drift only.

### D64: Flagger common practice (`scripts/common_practice.py`, `results/iter5r/common_practice.csv`)

With threshold 5 instead of the documented 10, B1 Flagger ships 39.7% of mild bugs instead of
84.5%. SARSOP's lead over it falls from +7.02 to +3.66 outage-min/100 (fitted drift; +7.51 to
+4.94 at 2×). Flagger static ships every mild bug at either threshold: its 1.5× latency limit
never trips on +5%.

### D65: noise shares (`results/rustc_triage`, `results/dotnet_noise`; `paper/tables/realdata.tex`)

- **Rust compiler perf triage, 2025:** 33.0% (Wilson 24.9–42.3%).
- **.NET auto-filed issues, closed, 2023–25:** 23.3%; by year 28.1%, 23.6%, 18.2%. The
  definitions were committed before the counts were taken.

### D66: Kubernetes #144231 (`scripts/k8s_regression.py`, `figures/paper/k8s_regression.pdf`)

Pod DELETE p99 median 739 → 3,049 ms (25 runs before, 7 after; load phase). A one-sided CUSUM
on log p99 (k 0.5, h 4 SDs of the runs before the change) never alarms before the change and
first alarms on the 3rd run after it.
