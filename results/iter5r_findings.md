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
  - healthy errors 0.15% at 2× drift: +0.56 ± 0.47 (standard error; 95% interval ± 0.93), inconclusive.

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

## 6. Fair real-data tests after T2 (D68, post hoc; plan `docs/plans/real-data-fair-tests.md`)

Run 25 Nov 2026, once each, as committed in the plan before any run. Files:
`results/iter5r/fair_tests_ibm_runs.csv`, `fair_tests_summary.csv`, `fair_tests_decisions.csv`,
`fair_tests_wiki.csv`, and the `fair_tests_*_log.txt` logs. The pre-registered T2 (section 3)
is unchanged and stays the primary real-data result.

### IBM incidents, pre-registered segments (25 incidents x 7 data centres, fixed 10% stage)

| Variant | SARSOP detected; false alarms / 100 calm windows | SARSOP better than / rule better / no clear difference (tuned rules) |
|---|---|---|
| V0 headline, fitted drift (existing T2) | 8.0%; 1.35 | 2 / 0 / 7 |
| V0 headline, 2× drift | 7.4%; 0.71 | 1 / 0 / 8 |
| V1 offset-aware, fitted drift | 5.1%; 0.50 | 0 / 0 / 9 |
| V1 offset-aware, 2× drift | 2.9%; 0.64 | 0 / 1 / 8 |
| V2 IBM quiet-day calibration, everything re-tuned | 4.6%; 0.81 | 0 / 3 / 7 |
| V3 = V2 with the offset-aware model | 4.6%; 0.81 | 0 / 3 / 7 |

- **Decision rule (from the plan):** "SARSOP better" needs a 95% interval (cluster bootstrap
  over incidents, 2,000 resamples, seed 68) for one measure on SARSOP's side with the other
  measure no worse at the point estimate; "rule better" is the mirror image.
- **V0:** SARSOP is better than the tuned belief threshold (B7) and Kayenta at the fitted
  drift, and than B7 at 2×. Every other comparison is a trade-off: SARSOP raises fewer false
  alarms (the interval is below 0 against seven rules) but also detects fewer runs.
- **V1:** the offset-aware model cuts SARSOP's false alarms by about two thirds (1.35 to 0.50
  per 100 calm windows) but detects fewer runs (8.0% to 5.1%), so every comparison becomes a
  trade-off. At 2× drift the tuned SLO burn rate is better (detection 6.3% against 2.9%, false
  alarms 0.26 against 0.64).
- **V2:** with every rule re-tuned for the IBM noise, the rules' false alarms fall too: tuned
  SPRT 2.28 to 0.57, tuned CUSUM 2.35 to 0.60, CodeDeploy 5.63 to 0.61, SLO burn rate 0.26
  to 0.06. SARSOP loses the false-alarm advantage it had in V0. The tuned CUSUM (9.7%; 0.60),
  CodeDeploy (11.4%; 0.61) and SLO burn rate (6.3%; 0.06) are better than SARSOP; the other
  seven comparisons are trade-offs.
- **V3 equals V2:** the two policies' alarm times differ in 3 of 350 runs and the rates are
  identical. Under the IBM calibration the latency drift (tau 0.336) is about six times the
  5.3% offset, so a steady offset carries almost no weight in the belief.
- **Segments from the incident start (post hoc, detection only):** SARSOP detects 23.4% (V0,
  fitted), 12.0% (V0, 2×), 11.4% (V1, both drifts) and 12.6% (V2, V3). The tuned rules' median
  is 34.3%, 24.3% and 12.0%. Rules better: 5 (V0 fitted), 7 (V0 2×, V1), 3 (V2, V3); SARSOP
  better than 2, 1, 1 and 2.

### Wikimedia consistency check (not an independent test)

89 healthy 2-hour segments (24 windows) from weeks C and D, fixed 10% stage, headline
calibration. Share of segments in which each policy rolls back a healthy canary:

| Policy | fitted drift 0.0344 | 2× drift 0.0688 |
|---|---|---|
| SARSOP (28 states) | 66 of 89 (74%) | 21 of 89 (24%) |
| SARSOP-offset (56 states) | 18 of 89 (20%) | 2 of 89 (2%) |
| tuned SPRT | 63 of 89 (71%) | 14 of 89 (16%) |
| tuned CUSUM | 64 of 89 (72%) | 15 of 89 (17%) |

The offset model removes most false rollbacks on the data it was built for (as expected; this
is the T1 symptom it targets). At the fitted drift every model without the offset rolls back
most healthy Wikimedia canaries within two hours.

### Step 3: operating curves under the IBM calibration (optional step of the plan)

Run 25 Nov, since V2 and V3 had finished. SARSOP at four false-rollback costs, every SPRT
(31) and CUSUM (240) setting, pre-registered segments. Files: `fair_tests_curves_runs.csv`,
`fair_tests_curves_points.csv`, `fair_tests_curves.csv`, `fair_tests_curves_*log.txt`.

| SARSOP false-rollback cost | 0.01 | 0.03 (main) | 0.1 | 0.3 |
|---|---|---|---|---|
| Detected; false alarms / 100 calm windows | 4.6%; 0.82 | 4.6%; 0.81 | 4.6%; 0.78 | 5.1%; 0.70 |

| False-alarm budget | best SARSOP | best SPRT | best CUSUM | verdict (SPRT; CUSUM) |
|---|---|---|---|---|
| 0.5 | none within budget | 8.6%; 0.50 | 8.0%; 0.26 | no SARSOP setting |
| 1 | 5.1%; 0.70 | 12.0%; 0.71 | 10.9%; 0.96 | no clear difference; no clear difference |
| 2 | 5.1%; 0.70 | 12.0%; 0.71 | 10.9%; 0.96 | same as at 1 |

- **SARSOP's curve is almost a point.** Raising the false-rollback cost thirtyfold moves it
  from 4.6% / 0.82 to 5.1% / 0.70. SPRT spans 0.10 to above 2 false alarms, CUSUM 0.06
  upwards, so only they reach the 0.5 budget.
- **At budget 1 against SPRT:** SPRT detects 6.9 points more (95% interval of SARSOP minus
  SPRT: −12.0 to −1.7 points) at the same false-alarm rate (0.70 against 0.71; interval
  −0.35 to +0.31). The plan's rule calls this "no clear difference" only because SPRT's
  false-alarm point estimate is 0.005 higher. In plain terms SPRT is better here.
- **Against CUSUM:** detection interval −12.0 to 0.0 points, false alarms −0.56 to +0.03:
  a trade-off by the rule.
- **Selection caveat:** each family's best setting is picked on the same incidents it is
  judged on, which favours the families with more settings (CUSUM 240, SPRT 31, SARSOP 4).
  Here that caveat does not change the reading: SARSOP's four settings barely differ.

### What this says

- On the IBM incidents no variant makes SARSOP better than most tuned rules. The common
  pattern is a trade-off: SARSOP alarms less and detects less.
- Calibrating everyone to the deployment's own quiet data (V2) helps the rules more than
  SARSOP, because the rules' main problem in V0 was false alarms, which the calibration fixes.
- The offset model fixes the Wikimedia false rollbacks but does not change the IBM result.
- At equal false alarms on IBM, the best SPRT setting catches more incidents than any SARSOP
  setting, and SARSOP's false-rollback cost barely moves its operating point.

## 7. Reviewer batch (D69, post hoc; plan `docs/plans/reviewer-batch-preregistration.md`)

### E1 onset model, simulation (`results/iter5r/onset_sim.csv`)

A healthy release may turn bad mid-rollout (hazard q = 0.002 per window). Onset-SARSOP minus
each policy, in outage-min/100 (paired SE):

| World | headline SARSOP | tuned SPRT | tuned CUSUM | Flagger default |
|---|---|---|---|---|
| no onset, fitted drift | -0.00 ± 0.01 | +1.41 ± 0.10 | +1.38 ± 0.10 | +7.02 ± 0.07 |
| no onset, 2× drift | -0.01 ± 0.01 | +1.70 ± 0.10 | +1.67 ± 0.10 | +7.50 ± 0.05 |
| onset q 0.002, fitted drift | +0.35 ± 0.25 | +2.02 ± 0.35 | +2.34 ± 0.47 | +9.12 ± 0.65 |
| onset q 0.002, 2× drift | +0.16 ± 0.17 | +2.53 ± 0.41 | +2.65 ± 0.47 | +9.82 ± 0.69 |

- **Without onset:** the onset model costs nothing.
- **With onset:** its edge over the headline SARSOP is within noise. Only 9-15 of 1,500
  healthy releases per policy turned bad, and of those it ships 20% (fitted drift)
  against the headline SARSOP's 40%.
- The IBM replays follow in the next subsection.

### E1 onset model on the IBM incidents (`onset_ibm_*`)

Pre-registered segments (with the 90-minute warm-up). SARSOP-onset against the tuned rules
of the same calibration (V0's for the headline, V2's for IBM):

| Calibration, hazard | SARSOP-onset: detected; false alarms / 100 calm | better than / rule better / no clear difference | Headline SARSOP without onset (V0/V2) |
|---|---|---|---|
| headline 0.0344, q 0.002 | 10.9%; 1.60 | 4 / 1 / 5 | 8.0%; 1.35 → 2 / 0 / 8 |
| headline 0.0344, q 0.0002 (check) | 9.1%; 1.58 | 4 / 1 / 5 | same |
| headline 0.0688, q 0.002 | 10.9%; 0.99 | 5 / 0 / 5 | 7.4%; 0.71 → 1 / 0 / 9 |
| IBM calibration, q 0.002 | 9.7%; 1.00 | 0 / 2 / 8 | 4.6%; 0.81 → 0 / 3 / 7 |
| IBM calibration, q 0.0002 (check) | 8.6%; 0.89 | 0 / 2 / 8 | same |

- **Headline calibration:** knowing that a release can turn bad mid-rollout lets SARSOP
  catch as many incidents as the tuned SPRT, CUSUM and B7 (10.9% against 9.1-9.7%) with
  fewer false alarms (0.99-1.60 against 1.44-2.35 per 100 calm windows).
  - That turns the earlier trade-offs into wins over SPRT, CUSUM, B7 and Kayenta (and
    CodeDeploy at 2×).
  - The tuned Argo gate is still better at the fitted drift: it detects 22.9%.
- **IBM calibration:** the re-tuned CUSUM and CodeDeploy are better (fewer false alarms at
  equal detection), as in V2.
- **The 10× lower hazard** gives nearly the same verdicts, so the result does not hinge on
  the exact hazard.
- **Segments from the incident start** (post hoc, detection only): the rules detect more
  in most comparisons (rule better 3-6), as in V0.

### E3 IBM at 5% and 25% stages (`stage_ibm_*`)

| Stage | SARSOP detected; false alarms / 100 calm | better / rule better / no clear difference |
|---|---|---|
| 5% | 8.0%; 1.36 | 2 / 0 / 8 |
| 10% (T2) | 8.0%; 1.35 | 2 / 0 / 8 |
| 25% | 8.0%; 1.35 | 2 / 0 / 8 |

The fixed stage does not change T2: the replay serves each window's real request count at
any stage, and SARSOP acts the same at all three.

### E2 independent simulator: the Kayenta judge benchmark (synthetic, `kayenta_benchmark_*`)

- **Source:** 160 scenarios regenerated by a verified port of the published generator.
  All 180 seeds and every drawn parameter match the deposit. gradual_drift (memory only)
  is excluded.
- **Fitted drift:** SARSOP detects 23% of FAIL scenarios with 0% wrong rollbacks. It
  catches every clean mean shift and misses tail, variance and cross-metric regressions.
  - Against the tuned rules: SARSOP better than 4, rule better 0, no clear difference 6.
  - Kayenta's own statistical judge (38%, 0%) is better than SARSOP.
- **2× drift:** SARSOP detects nothing. Rule better 2, SARSOP better 1, no clear
  difference 7.
- **Caveat:** these runs use the flawed neutral-error mapping that section 8 corrects.

### Reviewer tables (D69)

- **Analysis registry:** `docs/analysis-registry.md`.
- **Per 1,000 releases, compute, IBM warm-up diagnostic:** `results/iter5r/reviewer_tables.md`,
  `paper/tables/per1000.tex` and `compute.tex`.
- **Figure legibility:** `results/iter5r/figure_audit.txt`. Every paper figure now prints
  at 6.0-7.4 pt.

## 8. T6 Mozilla Perfherder: real labelled regressions (D70, post hoc) and the latency-only correction (D71)

**Data** (`docs/plans/t6-perfherder-preregistration.md`; autoland, talos and browsertime):
- 77 summaries whose regression was backed out or fixed, and 358 alerts judged invalid in
  the last year. Another 271 summaries had no usable alert, and 3 + 3 series were too
  short; both were dropped as planned.
- One push is one window, at a fixed 10% stage.
- Before/after series: no canary arm, latency channel only.

**Pre-registered result** (`perfherder_*`):

| Drift | SARSOP: regressions flagged; noise alerts flagged | tuned SPRT | tuned CUSUM |
|---|---|---|---|
| fitted | 3.9%; 3.9% | 29.9%; 13.1% | 31.2%; 12.6% |
| 2× | 0.0%; 0.0% | 13.0%; 3.6% | 13.0%; 3.9% |

All comparisons are "no clear difference": SARSOP is lower on both measures, with
intervals below 0.

**Why:** the plan fed every window the healthy error count, which is evidence against our
mild bug (it also raises errors). SARSOP's belief in a bug collapsed, although 82% of the
windows after a real regression raised a latency flag, against 21% after a noise alert.

**Corrected** (D71, a deviation after seeing results, written first in
`docs/plans/latency-only-correction.md`; `latency_only_t6_*`):
- The error channel is summed out of the model.
- SARSOP is re-solved: converged at the fitted drift, relative gap 4.2e-3 at 2×.
- B7, SPRT and CUSUM read the same latency-only evidence with unchanged settings.

| Drift | SARSOP | tuned SPRT | tuned CUSUM | belief threshold B7 |
|---|---|---|---|---|
| fitted | 41.6%; 11.5% | 39.0%; 12.3% | 39.0%; 12.3% | 33.8%; 9.8% |
| 2× | 37.7%; 11.7% | 23.4%; 6.7% | 23.4%; 6.7% | 22.1%; 7.0% |

- **Fitted drift:** SARSOP is level with the best tuned rules on both measures. SARSOP
  minus SPRT is +2.6 points of detection (95% interval -7.8 to +13.0) and -0.8 points of
  noise flags (-3.9 to +2.2). All 10 comparisons are "no clear difference".
- **2× drift:** SARSOP catches more real regressions than SPRT, CUSUM or B7 (+14.3 points,
  interval +7.8 to +23.4) but also flags more noise alerts (+5.0, +1.7 to +8.4): a
  trade-off.
- **Median delay to a flag on a real regression:** SARSOP 4.3 h (fitted drift) against
  0.7 h for SPRT and CUSUM.
- **The same correction for E2** (`latency_only_e2_*`): every model-based policy becomes
  far more trigger-happy. SARSOP rolls back 66% of FAIL and 62% of PASS scenarios at the
  fitted drift; SPRT and CUSUM 88% and 68%. At 2× SARSOP is better than B7. The
  generator's per-minute samples are noisier and more patterned than our model expects,
  so E2 says little in either version.

**What this says:**
- On real Mozilla regressions, given evidence in the form it can use, SARSOP separates
  real regressions from noise alerts as well as the best tuned rules: 41.6% against 11.5%.
- It does not beat them clearly, and it flags later.
- The first, registered result was an artefact of feeding SARSOP evidence its model
  misreads, not a property of the method. That is also a warning for real deployments:
  a POMDP is only as good as its observation model.

### T6b: four more Perfherder suites (D72, post hoc; latency-only from the start)

- **Data:** 38 real regressions and 92 noise alerts from build_metrics, awsy, devtools and
  mozperftest (`perfherder_t6b_*`).
- **Fitted drift:**
  - SARSOP flags 44.7% of regressions and 12.0% of noise alerts.
  - The tuned SPRT and CUSUM flag 39.5% and 4.3%; Flagger's counter 42.1% and 9.8%.
- **2× drift:** SARSOP 44.7% and 14.1%; the tuned SPRT and CUSUM 28.9% and 9.8%.
- **Verdict:** all 10 comparisons are "no clear difference". SARSOP catches a little more,
  flags more noise, and flags later (median 7.8 h against 0.1-0.2 h).
- **By suite (SARSOP, fitted drift):** mozperftest 71% against 15%, devtools 47% against
  11%, build_metrics 25% against 13%.

### T7: Firefox Nightly crash regressions (D72, post hoc; errors only)

- **Data:**
  - 13 real crash regressions (Bugzilla topcrash+regression bugs with a regressor) and 13
    control signatures (`nightly_crash_*`).
  - crash-stats keeps about six months of reports, so 187 of 216 candidate bugs have no
    data, and 16 more had under 20 reports.
  - 905 builds with under 10 reports were skipped (plan addendum).
- **Both drifts:** SARSOP flags 61.5% of regressions and 23.1% of controls. The tuned SPRT,
  CUSUM and B7 flag 69.2% and 30.8%, at a median 64.8 h after the first bad build against
  75-84 h.
- **Verdict:** SARSOP is better than the tuned Argo static gate (Argo: 30.8% and 46.2%),
  with no clear difference against the other 9. With 13 cases per class, the intervals are wide.

### T8: Rust compiler perf regressions (D73, post hoc; latency-only)

- **Data** (`rust_*`): 80 triage entries of 2025 judged real (fixed, reverted or accepted)
  and 33 judged noise. Labels come from the keyword classifier, used as it stands. The
  telemetry is the wall-time of the top-moved benchmark. One window is one commit.
- **Fitted drift:**
  - SARSOP flags 16.2% of real regressions and 6.1% of noise entries.
  - The tuned SPRT flags 11.2% and 3.0%; CUSUM 12.5% and 3.0%; B7 13.8% and 0%.
  - Flagger static (threshold 5) flags 22.5% and 12.1%.
- **2× drift:** SARSOP 13.8% and 6.1%; SPRT and CUSUM 7.5% and 3.0%.
- **Verdict:** all 20 comparisons are "no clear difference". SARSOP catches a little more,
  flags a little more noise, raises no false alarms before the change, and flags later
  (median 10 commits against 2).
- **Low detection for everyone:** many real Rust regressions are around +1% in
  instructions. That is below the 0.4-2.8% wall-time noise, so no policy can see them in
  wall-time.

### T9: Chromium perf alerts (D73, post hoc): not completed

- **Assembled data:** 150 alerts with a filed bug and 150 alerts marked ignored, from 2024,
  each with a series (`data/chromium_t9`).
- **After the pre-registered drop rules** (at least 15 baseline points and 10 after the
  alert), 137 bug alerts but only 8 ignored alerts remain. Most ignored alerts sit on
  sparse series.
- **Verdict:** under 30 per class, so by the plan T9 is reported as not completed, with
  no verdict and no paper row.
- **Descriptive only** (`chromium_*`, fitted drift): SARSOP flags 61.3% of the
  bug-filed alerts; the tuned SPRT and CUSUM flag 56.9-57.7%.

## 9. D74: onset model on the real labelled tests, pooling, matched curves (post hoc; plan `docs/plans/d74-onset-real-pooled-curves.md`)

All figures below are at the fitted drift unless stated otherwise. Comparisons are against
the tuned SPRT, the closest rule. Every verdict uses the D68 rule.

### Part A: onset-aware SARSOP (q 0.002) on each test (`onset_real_*`)

| Test | Static SARSOP: regressions flagged, noise flagged | Onset SARSOP: regressions flagged, noise flagged | Onset minus SPRT: detection | Onset minus SPRT: wrong flags |
|---|---|---|---|---|
| T6 Mozilla (77 real, 358 noise) | 41.6%, 11.5% | 54.5%, 15.6% | +15.6 pts [6.5, 24.7] | +3.4 pts [0.6, 6.1] |
| T6b Mozilla, 4 suites (38, 92) | 44.7%, 12.0% | 65.8%, 8.7% | +26.3 [13.2, 42.1] | +4.3 [-1.1, 9.8] |
| T7 Nightly crashes (13, 13) | 61.5%, 23.1% | 61.5%, 23.1% | -7.7 [-23.1, 0] | -7.7 [-23.1, 0] |
| T8 Rust (80, 33) | 16.2%, 6.1% | 18.8%, 6.1% | +7.5 [2.5, 13.8] | +3.0 [-6.1, 12.1] |

- **Rules beaten:**
  - The onset SARSOP is "better" than the tuned Flagger gates B1 and Flagger static on T6
    and T6b, and than Argo on T7.
  - Against SPRT, CUSUM and B7 the verdict is "no clear difference" everywhere. Where it
    catches significantly more, it also flags more noise.
- **Median delay on real regressions:** 1.2 h on T6 and 1.1 h on T6b. The static SARSOP
  is in section 8.
- **On T7:** the result does not change, because the onset model reads the same errors-only
  evidence.
- **Check hazard (q 0.0002):** similar on T6 and T8, and lower detection on T6b (52.6%).
- **At 2× drift:** T6b 63.2%, 9.8%; T6 55.8%, 14.2%.
- **Solver convergence:**
  - The latency-only onset solves timed out at 900 s, with relative gaps of 1.8e-3 to
    7.5e-3 at the fitted drift and 4.3e-2 to 5.5e-2 at 2×. The 2× rows deserve more
    caution.
  - The errors-only solves converged, with a gap of 4.7e-4.

### Part B: pooled (`pooled_real_*`, figure `figures/paper/iter5r/realdata_forest.pdf`)

The pooled set has 208 real regressions and 496 noise cases (T6, T6b, T7, T8).

| SARSOP | Case-weighted: detection, wrong flags | Minus SPRT: detection | Minus SPRT: wrong flags | Equal-weight: detection, wrong flags |
|---|---|---|---|---|
| Static | 33.7%, 11.5% | +3.4 [-2.4, +8.7] | +0.8 [-1.6, +3.6] | +1.3, +0.5 |
| Onset q 0.002 | 43.3%, 13.9% | +13.0 [+8.2, +17.8] | +3.2 [+0.8, +5.8] | +10.4 [4.3, 15.6], +0.8 [-4.3, 5.2] |

- **Verdict:** "no clear difference" against SPRT, CUSUM and B7 for both variants. For
  the onset variant, both differences are above 0.
- **In practical units:** per 100 real regressions, the onset SARSOP catches about 13 that
  the tuned SPRT misses. Per 100 noise alerts, it flags about 3 more.

### Part C: matched operating curves on Mozilla, T6 and T6b together (`curves_mozilla_*`)

- **What was compared:** 271 rule settings (31 SPRT, 240 CUSUM) and SARSOP at 4
  false-rollback costs, both static and onset.
- **The rules hit a ceiling.** No SPRT or CUSUM setting in the grid flags more than 42.6%
  of the real regressions, at any wrong-flag rate up to 14.2%.
- **The static SARSOP sits on that ceiling** (42.6%, 11.3%).
- **The onset SARSOP lies above it** (57.4-58.3% at 14.2-15.6% wrong flags). The
  false-rollback cost barely moves SARSOP's operating point, as on IBM (D68 step 3).
- **Pre-registered budgets:**
  - At 5% and 10% wrong flags, no SARSOP setting qualifies. The SPRT reaches 38.3% at
    10.0%.
  - At 15%, the onset SARSOP (58.3%, 14.2%) is compared with the best SPRT or CUSUM
    (42.6%, 11.1%): detection +15.7 [+9.6, +22.6], wrong flags +3.1 [-0.4, +6.2].
  - The verdict is "no clear difference", because the rule's best setting within the budget
    has fewer wrong flags at the point estimate.
- **Descriptive reading, not a verdict:** within the grids tried, the onset SARSOP reaches
  an operating point that no tuned rule setting reaches. It catches about 16 more of
  every 100 real regressions for about 3 more wrong flags per 100 noise alerts.
- **Caveat:** the grids are finite, and a more aggressive SPRT outside the grid might
  catch more. The SPRT grid's largest wrong-flag rate is 14.2%.

### What this says

- Letting a healthy release turn bad partway through matters on real data. The static
  model's calm-window confidence holds back detection, as the IBM diagnostic suggested.
- With the onset hazard, SARSOP catches clearly more real regressions than any tuned SPRT
  or CUSUM setting in the grid, at the cost of a few more wrong flags.
- Under the pre-registered D68 rule this is still "no clear difference", not a win. That
  rule needs the other measure to be no worse at the point estimate.
- All of this is post hoc, after the static real-data results were known.

## 10. D75: held-out Mozilla test, threshold-free audit, GLR, curves and cross-fitting (plans `docs/plans/d75-heldout-mozilla.md`, `docs/plans/d75-analyses.md`)

All figures are at the fitted drift unless stated otherwise. "Points" means percentage points. Intervals are 95% bootstrap intervals. Verdicts use the D68 rule and are descriptive, with no multiplicity correction.

### Held-out test T6h (pre-registered; `heldout_t6h_*`)

**Data:** Mozilla autoland alerts from 22 May 2023 to 8 May 2024 (Zenodo 14642239). The period does not overlap T6 or T6b. 88 real regressions and 203 noise alerts remain after T6's segment filters.

| SARSOP | Regressions flagged | Noise flagged | Minus tuned SPRT: detection | Minus tuned SPRT: wrong flags |
|---|---|---|---|---|
| Static | 40.9% | 20.2% | +12.5 [+2.3, +22.7] | +1.0 [-4.4, +6.4] |
| Onset q 0.002 | 47.7% | 28.6% | +19.3 [+11.4, +28.4] | +9.4 [+5.4, +13.8] |

The tuned SPRT flags 28.4% of regressions and 19.2% of noise.

- **Prediction:** onset SARSOP detects more than the tuned SPRT. **Confirmed:** the interval is above 0.
- **D68 verdict:** "no clear difference", because onset SARSOP also flags more noise.
- **Secondary (wrong-flag upper end at most +5 points):** not met (+13.8).
- **Static SARSOP:** detects more, and its wrong-flag difference is about zero (+1.0). The point estimate is above 0, so the verdict is still "no clear difference".
- **Other rules:** onset SARSOP is "better" than 1 of 10 tuned rules and ties the rest.
- **Check hazard q 0.0002:** the same at the fitted drift.
- **At 2× drift:** onset +34.1 [22.7, 44.3] detection, +13.3 wrong flags. Static +19.3 detection, +6.4 wrong flags.
- **Reading:** the onset model's extra detection replicates on unseen data. Its extra wrong flags are larger than on T6 (+9.4 against +3.4).

### A1. Threshold-free evidence audit (`evidence_auc_*`)

The AUC is the chance that a random real regression scores higher than a random noise case from the same test. Each score is the statistic's maximum at or after the change.

| Score | Pooled T6-T8 (208 real, 496 noise) | T6h held out (88, 203) |
|---|---|---|
| Onset P(bad) | 0.655 [0.595, 0.712] | 0.620 [0.555, 0.684] |
| Static P(bad) | 0.613 [0.551, 0.670] | 0.612 [0.546, 0.677] |
| CUSUM statistic | 0.601 [0.540, 0.659] | 0.585 [0.519, 0.651] |
| Wald sum | 0.582 [0.525, 0.638] | 0.577 [0.510, 0.646] |
| GLR on raw values | 0.695 [0.643, 0.742] | 0.609 [0.543, 0.673] |

- **Pooled:**
  - Onset P(bad) ranks better than CUSUM (+0.054 [0.027, 0.084]), the Wald sum (+0.073) and static P(bad) (+0.042).
  - It ranks worse than the GLR (-0.040 [-0.066, -0.013]). Static P(bad) ties CUSUM.
- **Held-out T6h:** every contrast is "no clear difference". Onset minus CUSUM is +0.035 [-0.004, +0.075].
- **Per test:** the pooled ordering comes mainly from T6 and T6b. T7 and T8 show no clear differences.
- **Reading:**
  - Every AUC lies between 0.53 and 0.77, so the data separate regressions from noise only weakly for every method.
  - The onset prior improves ranking over the static model and over the symbol-based rules.
  - A detector on the raw values ranks best. Quantising the evidence into symbols, which SARSOP and the B6/B8 rules share, costs ranking power on these benchmark series. That cost does not show in the simulation (D43).
- **Precision fix:** the first run saved scores at 6 significant digits, which turned beliefs near 1 into ties. Scores are now saved at full precision. The numbers above match the in-memory run. The pooled count was also fixed to exclude T6h.

### A2 and A3. Reference rows and leave-one-test-out (`pooled_real_loo.csv`)

- **References:** "never flag" is 0% detected and 0% wrong flags. "Always flag" is 100% and 100%.
- **Leave-one-test-out:** onset minus SPRT detection stays between +10.0 and +16.4 points, and each interval excludes 0. The wrong-flag difference stays between +2.9 and +3.5.
  - Detection is higher in 3 of 4 tests (all but T7). With one test left out, it is higher in 2 or 3 of the 3 remaining.
  - The four-test rows reproduce D74 part B exactly.

### #2, #5 and #7. Operating curves with a planning-prior knob, GLR and cross-fitting (`curves2_mozilla_*`, figure `curves_mozilla.pdf`)

**The prior barely moves SARSOP either:**
- Static SARSOP stays at 41-44% detected and 9-12% wrong flags for P(bad) 0.01-0.4.
- Onset SARSOP stays at 58% and 14-18% for P(bad) 0.01-0.2. At P(bad) 0.4 it moves to 70% and 34%.
- So SARSOP still offers no setting that trades detection against noise smoothly.

**Solves:** all 10 static solves converged. The onset solves hit their 900 s limit with relative gaps of 3.6e-3 to 3.9e-2. At prior 0.4 the absolute gap is 4.5e-4; the relative gap there means little because the value is near 0.

**GLR on raw values:** 40 thresholds. It reaches 62% at 11.3% wrong flags and 68% at 14.4%. No other family comes close above 45% detection, except onset SARSOP at 58%.

**Matched budgets:** the best setting per family uses all cases (selection on the test data).

| Budget | Comparison | Detection | Wrong flags | Verdict |
|---|---|---|---|---|
| 5% | any | — | — | no SARSOP setting qualifies |
| 10% | static SARSOP (44.3%, 8.7%) vs SPRT (38.3%, 10.0%) | +6.1 [-0.9, +13.9] | -1.3 | no clear difference |
| 10% | static SARSOP vs GLR (33.9%, 9.1%) | +10.4 [+2.6, +18.3] | -0.4 | SARSOP better |
| 15% | onset SARSOP (58.3%, 14.0%) vs SPRT and CUSUM (42.6%, 11.1%) | +15.7 [+9.6, +22.6] | +2.9 [-0.7, +6.2] | no clear difference |
| 15% | onset SARSOP vs GLR (67.8%, 14.4%) | -9.6 [-19.1, +0.9] | -0.4 | no clear difference |
| 15% | static SARSOP vs GLR | -23.5 [-33.9, -12.2] | -5.8 [-9.8, -1.8] | no clear difference (a trade-off) |

No CUSUM setting falls within 10%.

**Cross-fitting:** settings are chosen on one half and scored on the other (split seed 75; seeds 75-84 as a check).
- **Onset SARSOP:** it has no setting within 15% on a selection half, because its wrong-flag share sits at 14-18%. So it cannot be compared under cross-fitting.
- **Static SARSOP at 15% (41.7%, 9.8%):** ties SPRT (38.3%, 11.1%) and CUSUM (37.4%, 11.6%).
- **GLR (63.5%, 13.6%):** detects 21.7 points more than static SARSOP [-33.9, -2.6].
- **Selection effect:** at the 15% budget, cross-fitting lowers each family's detection against its matched-budget value: static SARSOP by 2.6 points, SPRT and GLR by 4.3, and CUSUM by 5.2. Choosing settings on the test data favoured the large grids most.

### #4. Worked example (`worked_example_*`, figure `worked_example.pdf`)

The cases were chosen by the plan's rule.

**T6 regression 46547** (38 calm pushes before the alert):
- **Onset SARSOP and CUSUM:** both roll back about 6 pushes after the change (1.75 h).
- **Tuned SPRT:** about 10 pushes (6.45 h).
- **Static SARSOP:** does not roll back within the 48 h window. Its P(bad) is still under 0.75 at the end.

**T6 noise alert 48878:** onset SARSOP rolls back 35 pushes after the alert, and the others never do. This shows the onset model's cost.

The traced alarms match the registered runs.

### #3. Offset and onset in one model (`offset_onset_*`)

The model has 56 states. The plan's 112 was wrong, because the onset adds transitions, not states.

**Trial at the fitted drift:** after 3,600 s, SARSOP's bounds are [0.20608, 0.20654], a relative gap of 2.2e-3. The gate (1% or less) is **passed**.

**2× drift solve:** after 3,600 s, bounds [0.20581, 0.20646], a relative gap of 3.2e-3. Neither solve converged formally; both are within the gate. The policies are large (about 36,000 alpha vectors), so each IBM incident takes 3-5 minutes to replay.

**IBM incidents, pre-registered segments** (as E1; the tuned rules are V0's; "false alarms" are per 100 calm windows):

| Drift | Offset+onset: detected; false alarms | Onset only (E1) | Better than / rule better / no clear difference (10 tuned rules) | Offset+onset minus onset only |
|---|---|---|---|---|
| 0.0344 | 12.6%; 0.70 | 10.9%; 1.60 | 4 / 0 / 6 (E1: 4 / 1 / 5) | detection +1.7 [-2.3, +6.3], false alarms -0.89 [-1.21, -0.61]: better |
| 0.0688 | 10.3%; 0.85 | 10.9%; 0.99 | 5 / 0 / 5 (E1: 5 / 0 / 5) | detection -0.6 [-2.9, +1.7], false alarms -0.15 [-0.28, -0.04]: no clear difference |

- **Better than:** SPRT, B7, CUSUM and Kayenta at both drifts, plus CodeDeploy at 2×. The D68 rule counts fewer false alarms at no lower detection as better; the detection differences against these rules are small (0.0 to +4.6 points) and each interval includes 0.
- **Argo** is no longer "rule better" at the fitted drift: it still detects 10.3 points more [-18.3, -2.3], but raises 0.86 more false alarms per 100 calm windows.
- **Segments from the incident start** (post hoc, detection only): the rules detect more in 8 of 10 comparisons at both drifts. At the fitted drift offset+onset detects 19.4% against onset only's 27.4% (-8.0 [-13.1, -3.4]).
- **Reading:** adding D61's offset to the onset model halves the onset model's false alarms on IBM at the fitted drift, with detection unchanged within its interval, and removes the one "rule better" verdict. At 2× drift it changes little. Caveats: post hoc, one dataset of 25 incidents, many contrasts with no multiplicity correction, and it detects less from the incident start.

### What this says

- **The onset result replicates on unseen data in direction:**
  - It catches 19 more regressions per 100 than the tuned SPRT on 2023-24 alerts, against 13 in the pooled post hoc set.
  - The noise cost is larger (9 more noise flags per 100), so the pre-registered verdict stays "no clear difference".
- **Without thresholds,** the onset belief ranks regressions above noise better than CUSUM and the static model on the post hoc tests, but not clearly on the held-out set.
- **The strongest method on these benchmark series is a GLR change detector on the raw values,** not any symbol-based method. On real benchmark data, the shared symbol alphabet discards usable evidence. A continuous-observation model, or a finer alphabet for real data, is the obvious next step. This is a limitation of the observation model, not of the POMDP framing.
- **Combining the offset and onset models helps on IBM.** At the fitted drift it keeps the onset model's detection with half its false alarms, and no tuned rule is better on the pre-registered segments.
- **SARSOP's operating point is still insensitive to its cost and prior knobs.** A practitioner cannot dial it along a curve the way a threshold can be dialled.

## 11. D76: raw-number filtering, fine alphabet, offset+onset on Mozilla, a dial, injected regressions (post hoc; plan `docs/plans/d76-analyses.md`)

All figures are at the fitted drift unless stated otherwise. "Points" means percentage points. Intervals are 95% bootstrap intervals (seed 77). Verdicts use the D68 rule, with no multiplicity correction. Every item is post hoc.

**Words used below:**
- **Symbol filter:** SARSOP's usual belief update, which first turns each window into one of 5-17 symbols.
- **Raw filter:** the same update fed the window's actual numbers through the model's own densities (Normal log-latency, over-dispersed Binomial errors). "Raw t3" swaps the Normal for a heavier-tailed Student-t.
- **Fine alphabet:** SARSOP re-solved on 12 levels per signal instead of 3-4.
- **Dial:** roll back when P(bad) passes a threshold, swept over 40 values.

**Code check:** the new trace code reproduces every registered SARSOP row (static and onset, all five tests, both drifts: 0 of 1,990 cases differ) and D75's P(bad) scores exactly.

### Solves (`d76_solves.csv`, `d76_solve_log.txt`)

- 24 solves with gap-based stopping (target 0.002 absolute, about 1%; backstop 3,600 CPU seconds).
- Met the target: all errors-only and full-view fine-alphabet solves, the fitted-drift latency-only fine static solve and all 10 price-sweep solves.
- Hit the backstop (used and marked, as planned): the latency-only fine solves (gaps 3.2-8.8%) and offset+onset in the latency view (3.9% at the fitted drift, 15.5% at 2×). The 2× offset+onset rows are weak and are not interpreted.

### #1. Raw numbers instead of symbols

**Simulation** (`d76_sim.csv`; the likelihood is exactly right here):
- Static SARSOP with the raw filter ships 0.8% of mild bugs instead of 1.9%, with no healthy release rolled back.
- It costs 0.19 ± 0.02 outage-min/100 less (0.11 ± 0.05 less at 2× drift). The Student-t check gives 0.16 ± 0.02.

**Real labelled tests, pooled T6-T8** (208 regressions, 496 noise alerts; `d76_pooled_*`):

| Filter | Regressions flagged | Noise flagged | Minus tuned SPRT: detection | Minus tuned SPRT: wrong flags | Verdict |
|---|---|---|---|---|---|
| Static, symbols (D74) | 33.7% | 11.5% | +3.4 [−2.4, +8.7] | +0.8 [−1.8, +3.2] | no clear difference |
| Static, raw | 33.2% | 7.3% | +2.9 [−2.4, +7.7] | −3.4 [−6.0, −1.0] | **SARSOP better** |
| Static, raw t3 | 28.4% | 9.3% | −1.9 | −1.4 | no clear difference |
| Onset, symbols (D74) | 43.3% | 13.9% | +13.0 [8.2, 17.8] | +3.2 [1.0, 5.6] | no clear difference |
| Onset, raw | 41.8% | 13.9% | +11.5 [5.8, 17.3] | +3.2 [0.4, 6.0] | no clear difference |
| Fine static, symbols | 28.8% | 9.7% | −1.4 | −1.0 | no clear difference |
| Fine onset, symbols | 41.8% | 14.1% | +11.5 [6.7, 16.8] | +3.4 [0.4, 6.7] | no clear difference |

- **Static raw minus static symbols:** detection −0.5 [−4.8, +3.8], wrong flags −4.2 [−6.7, −1.8]. The raw filter removes about a third of the noise flags at the same detection, and it is the first SARSOP variant "better" than the tuned SPRT and CUSUM on the pooled real tests.
- **Held out (T6h, 88 and 203):** static raw flags 34.1% of regressions and 20.2% of noise, against 40.9% and 20.2% for static symbols (detection −6.8 [−15.9, +2.3]). The noise saving does not replicate there.
- **At 2× drift:** raw versus symbols changes little (static: −0.5 detection, −2.2 wrong flags).

**Threshold-free AUC** (`d76_auc_*`; D75 A1's audit, pooled T6-T8 / T6h):

| Score | Pooled | T6h |
|---|---|---|
| Static, symbols | 0.613 | 0.612 |
| Static, raw | 0.638 | **0.662** |
| Onset, symbols | 0.655 | 0.620 |
| Onset, raw t3 | 0.705 | 0.616 |
| Offset+onset, symbols | 0.700 | 0.603 |
| Offset+onset, raw t3 | **0.734** | 0.607 |
| Fine onset, symbols | 0.709 | 0.597 |
| CUSUM statistic | 0.601 | 0.585 |
| GLR on raw values (D75) | 0.695 | 0.609 |

- **Raw minus symbols, static:** +0.025 [+0.001, +0.050] pooled, **+0.050 [+0.014, +0.089] on T6h**. This is the one ranking gain that replicates on held-out data.
- **Static raw minus GLR:** −0.057 pooled, **+0.052 [+0.015, +0.089] on T6h**. Offset+onset raw minus GLR: −0.002 pooled (a tie).
- **So the gap to the GLR found in D75 closes:** the best pooled score is now a POMDP belief (offset+onset, raw t3, 0.734), and on the held-out set the static raw belief ranks best of all scores.
- The fine alphabet raises the pooled AUC (+0.032 static, +0.054 onset), but not on T6h (+0.015, −0.024).

### #2. Offset+onset on Mozilla and Rust

- **Prediction (fewer wrong flags than onset, as on IBM): not confirmed.** Pooled T6-T8 (symbols): 44.2% of regressions and 20.2% of noise flagged, against onset's 43.3% and 13.9%. Minus onset: detection +1.0 [−1.4, +3.4], wrong flags **+6.2 [+2.8, +9.7]**.
- **T6h:** 51.1% and 29.1% against 47.7% and 28.6% (+3.4, +0.5).
- **A likely reason (not tested):** on IBM the offset absorbs a steady healthy slowdown. On these benchmark series a noise alert is often a real, steady shift that the onset part then reads as a new bug, and the extra offset state makes small steady shifts cheaper to believe in either way.
- **T7 check:** in the errors-only view the offset+onset and onset beliefs agree exactly (difference 0.0), as expected.

### #3. A dial on SARSOP's belief, and a wider price sweep

**Price sweep** (static SARSOP, T6+T6b, costs 0.003-1, a 333-fold range; `d76_price_mozilla.csv`): detection stays at 41-43% and wrong flags at 11.3-12.0%. Changing the price of a false rollback does not move SARSOP's operating point (D75 #2 found the same for the prior).

**Threshold on P(bad), Mozilla T6+T6b** (`d76_dial_mozilla_*`; matched budget, settings chosen on all cases):

| Budget | Dial | Its best setting | Best rule setting | Detection difference | Verdict |
|---|---|---|---|---|---|
| 10% | static, symbols | 45.2%, 8.0% | GLR 33.9%, 9.1% | +11.3 [+3.5, +19.1] | **SARSOP better** |
| 10% | static, symbols | 45.2%, 8.0% | SPRT 38.3%, 10.0% | +7.0 [0.0, +14.8] | no clear difference |
| 10% | static, raw | 43.5%, 6.7% | SPRT 38.3%, 10.0% | +5.2; wrong flags −3.3 [−6.2, −0.4] | **SARSOP better** |
| 15% | onset, symbols | 58.3%, 14.0% | SPRT/CUSUM 42.6%, 11.1% | +15.7 [+9.6, +22.6] | no clear difference |
| 15% | onset, symbols | 58.3%, 14.0% | GLR 67.8%, 14.4% | −9.6 [−20.0, +0.9] | no clear difference |
| 15% | static, raw | 43.5%, 6.7% | SPRT/CUSUM 42.6%, 11.1% | +0.9; wrong flags −4.4 [−7.6, −1.6] | **SARSOP better** |

- **The static belief gives a usable dial** below 10% wrong flags. The onset and offset+onset beliefs do not: on these series they jump from almost nothing flagged to more than 10%.
- **Cross-fitting** (choose on one half, score on the other) keeps the static raw dial "better" than the SPRT and CUSUM at 15% (wrong flags −5.1 [−7.8, −0.2]), and the onset raw dial "better" than the SPRT at 15% (detection +21.7 [+6.9, +29.6]). The intervals are wide.
- **T6h alone:** no dial works. For every filter, the only threshold within 15% wrong flags catches nothing; the GLR reaches 18.2% at 8.4% and 31.8% at 13.3%.
- **IBM:** see the IBM part below.

### #1 and #3 on the IBM incidents (T2's pre-registered segments; `d76_ibm_*`)

The symbol filters reproduce V0, E1 and D75 #3 exactly (700 of 700 runs each). "False alarms" are per 100 calm windows; "better / rule better / tie" counts the 9 tuned rules in V0's runs (D68 rule, bootstrap over incidents). The tuned CUSUM (D57) is not among them, which is why E1 and D75 #3 report 10 rules.

| Filter (fitted drift) | Detected | False alarms | Better / rule better / tie | Minus its symbol (or onset) version |
|---|---|---|---|---|
| Static, symbols (V0) | 8.0% | 1.36 | 2 / 0 / 7 | — |
| Static, raw | 0.6% | 2.55 | 0 / 5 / 4 | −7.4 detection, +1.20 false alarms: worse |
| Static, raw t3 | 4.6% | 0.87 | 0 / 1 / 8 | −3.4, −0.48 |
| Onset, symbols (E1) | 10.9% | 1.60 | 3 / 1 / 5 | — |
| Onset, raw | 13.1% | 4.47 | 0 / 3 / 6 | +2.3, +2.87 |
| Onset, raw t3 | 9.7% | 1.44 | 3 / 0 / 6 | −1.1, −0.16 |
| Offset+onset, symbols (D75 #3) | 12.6% | 0.70 | 3 / 0 / 6 | +1.7, −0.89 (minus onset) |
| Fine static, symbols | 7.4% | 0.60 | 0 / 0 / 9 | −0.6, −0.76 |
| **Fine onset, symbols** | **11.4%** | **0.74** | **3 / 0 / 6** | **+0.6 [−2.9, +4.6], −0.86 [−1.12, −0.61]: better** |

- **Raw numbers (Normal) are over-confident on IBM too:** false alarms rise 2-3 times. Over the whole incident (segments from the start, post hoc, detection only) they detect far more: onset raw 52.0% against 27.4% for onset symbols, better than 6 rules and worse than 1. The trade-off is the same as on calm Mozilla series.
- **The 12-level alphabet helps on IBM:** with the onset model it halves the false alarms at the same detection and is better than the tuned SPRT, B7 and Kayenta (false alarms −1.54, −1.58 and −1.25). At 2× drift: 11.4% and 0.19, better than 4 rules. With both channels the fine solves converged; only the latency-only fine solves did not.
- **The dial on IBM:** almost no threshold keeps false alarms within 0.5 or 1 per 100 calm windows (only offset+onset with symbols at 1: 12.6%, 0.70, tied with CUSUM's 14.9%, 0.79). Within 2, the static and onset dials detect 3-5 points fewer than the best SPRT and CUSUM settings (ties). The dial does not help on IBM.

### #4. Known regressions injected into real calm series (`d76_inject_*`)

- **Data:** the calm stretch before the change point of 537 Mozilla series (T6 263, T6b 92, T6h 182; median 45 pushes). T8 has no calm stretch of 24 pushes. A slowdown of 2, 5, 10 or 20% starts at a random push (median push 24).
- **False alarms** are alarms before the slowdown starts. They are identical for every size.
- **The pre-registered 10% budget is hard to meet on real calm data:** the SPRT grid's lowest false-alarm share is 11.7%, and five of the six P(bad) dials bottom out at 12-19% even at a threshold of 0.999. 15% and 20% budgets were added after this was seen (plan addendum).

**Detected share at the 10% false-alarm budget** (each family's most sensitive setting within it):

| Method | False alarms | 2% | 5% | 10% | 20% |
|---|---|---|---|---|---|
| Offset+onset P(bad) > 0.73 | 9.9% | 13.6% | **57.2%** | 81.9% | 89.0% |
| CUSUM (h 16) | 9.5% | 4.5% | 10.6% | 60.3% | 76.7% |
| GLR (> 58.8) | 9.3% | 6.0% | 11.4% | 41.3% | 85.7% |

- **Against CUSUM and GLR:** the offset+onset dial detects 46 more 5% slowdowns per 100 (+46.6 [+41.7, +51.2] and +45.8 [+41.3, +50.7]), at a false-alarm share 0.4 and 0.6 points higher (intervals −1.5 to +2.6). The strict D68 rule calls this "no clear difference" because the false-alarm point estimate is above 0.
- **At 15%:** the same dial is "better" than the SPRT and CUSUM at 2, 5 and 10% slowdowns (+46.2 [+41.7, +50.8] at 5%).
- **The fixed SARSOP policies** sit at 10-23% false alarms. Offset+onset with symbols: 14.0%; it detects 63% of 5% slowdowns.
- **Raw versus symbols on calm real series:** the raw filter adds 3-8 points of false alarms (static +3.0 [+1.1, +4.8]; onset +4.3; offset+onset +8.2) without more detection. The Student-t version removes 3 points of false alarms but loses detection of large shifts.
- **Caveat:** an injected step at a random time is exactly what the onset model assumes, so this test favours it by construction. Real regressions are not always steps.

### What this says (D76)

- **The symbols cost ranking power, and raw numbers win it back:** with the same plan, the raw belief ranks real regressions better (held-out T6h +0.050), beats the GLR on T6h, and in simulation ships fewer mild bugs. On pooled real alerts it cuts noise flags by a third at equal detection.
- **The raw belief is over-confident on real calm series:** in the injection test it raises more false alarms than the symbol belief. A Normal likelihood is too thin-tailed for real benchmark noise; the symbols' bounded evidence is a crude but effective guard.
- **A threshold on SARSOP's belief is the dial practitioners need,** at least for the static model: at 10% wrong flags it detects more than the best GLR setting on Mozilla, and on injected 5% slowdowns the offset+onset belief detects five times as many as CUSUM or GLR at the same false-alarm share. Pricing false rollbacks does not provide such a dial.
- **The offset+onset model is not a free fix:** it halves false alarms on IBM but adds noise flags on Mozilla.
- **The fine alphabet helps where it can be solved:** on IBM (both signals, converged solves) the 12-level onset policy halves false alarms at equal detection. In the latency-only view its solves end at gaps of 3-9% and it adds little on Mozilla.
- **On IBM, raw numbers trade false alarms for detection,** and no dial setting reaches 1 false alarm per 100 calm windows except offset+onset.

## 12. D77: solver bounds, per-stage belief rules, held-out matched budgets (post hoc; plan in `docs/decisions.md` D77)

All three were planned on 30 Nov after the skimming-reviewer report (`reports/Paper figures for skimming reviewers.md`), before any run. All are post hoc.

### Item 11. Solver bounds and simulated returns (figure `bounds.pdf`; no new run)

Values relative to the visible-bug oracle, outage-equivalent minutes per 100 releases (fitted drift; 2× drift in brackets):

| Quantity | Value |
|---|---|
| Full information (health known at the start) | +4.45 |
| QMDP = FIB upper bound at the start belief | +4.33 |
| Visible-bug oracle | 0 |
| SARSOP lower to upper bound (tuned symbols) | −0.47 to −0.44 (−0.61 to −0.59) |
| SARSOP simulated on raw telemetry, 95% interval | −0.51 ± 0.05 (−0.60 ± 0.06) |
| SARSOP on 9 fixed symbols: bounds; simulated | −0.93 to −0.90; −0.99 ± 0.13 |
| Tuned SPRT, simulated | −1.93 ± 0.20 |
| Ignore telemetry (exact) | −10.57 |

- **The solve converged:** the final relative gap is 0.05% at both drifts.
- **Simulator, filter and solver agree:** SARSOP's simulated return lies within 0.1 outage-min/100 of its bound interval. The bounds are computed on the model's symbols; the simulation runs on raw telemetry turned into symbols, so a small gap is expected.
- **QMDP and FIB** give a loose upper bound (+4.33, near full information). As policies they never ship (−125), because they assume the health is revealed after one step. The BAWS lower bound is −2,511.

### Item 13. Held-out matched budgets (`heldout_budget_*`)

Each family's setting is chosen on Mozilla T6 + T6b (Nov 2025 to Nov 2026; 115 real, 450 noise) and scored on T6h (May 2023 to May 2024; 88 real, 203 noise). The bootstrap redoes the selection in every resample.

**15% budget** (selection set → held out, detected / noise flagged):

| Family | Chosen on T6 + T6b | On held-out T6h |
|---|---|---|
| SARSOP, onset model (as solved) | 58.3% / 14.2% | 47.7% / 28.6% |
| SARSOP, static model (as solved) | 42.6% / 11.6% | 40.9% / 20.2% |
| Threshold on static P(bad) (symbols) | 45.2% / 8.0% | 31.8% / 17.7% |
| SPRT, tuned | 42.6% / 11.1% | 37.5% / 19.2% |
| CUSUM, tuned | 42.6% / 11.1% | 37.5% / 19.2% |
| GLR on raw values | 67.8% / 14.4% | 37.5% / 33.5% |

- **Every family flags about twice its noise budget on the held-out alerts,** and most lose detection. The GLR, best in-sample, loses the most (68% to 38% detected, 14% to 34% noise).
- **Verdicts (D68):** every contrast against SPRT and CUSUM is "no clear difference". Static SARSOP is "better" than the GLR (wrong flags −13.3 [−20.2, −1.0], detection +3.4). Onset SARSOP detects more than SPRT and CUSUM (+10.2 [+2.3, +25.0]) at more noise (+9.4 [+0.5, +13.8]).
- **10% budget:** SARSOP as solved and CUSUM have no setting within 10% on the selection set. The static dial ties SPRT and GLR on T6h.
- **Reading:** chosen on one period and scored on another, no method separates from the tuned rules. The in-sample GLR lead (D75 #5) does not carry over.
- **Interval caveat (freeze review, 2 Dec):** a bootstrap resample counts only if both families have a setting within the budget on the resampled selection set (`resamples_used`). At 15% that is 1,971 of 2,000 for static SARSOP and 1,377 for onset SARSOP, whose one setting sits near the budget (14.2%); at 10% the dial-against-SPRT rows use 1,636. The intervals are therefore conditional on the method qualifying and may be slightly narrow. The paper uses only this analysis's point estimates (Figure `fig:heldout`), so no paper number depends on these intervals.

### Item 12. Per-stage belief rules: is the ladder's gap lookahead? (`stage_thresholds*`)

Three belief rules with no lookahead, tuned by coordinate descent on the tuning seed (1,000 releases per health, 3 sweeps over 25 thresholds), scored on the evaluation seed. Shares of the attainable gain (fitted drift / 2× drift), and SARSOP's paired lead in outage-min/100 (± standard error):

| Rule | Share | SARSOP (tuned symbols) minus rule | SARSOP (9 symbols) minus rule |
|---|---|---|---|
| One threshold, no hold (B7, for reference) | 71% / 69% | +2.57 / +2.67 | — |
| One threshold per stage, no hold | 80% / 71% | +1.65 ± 0.20 / +2.48 ± 0.19 | +1.17 ± 0.19 / +1.79 ± 0.17 |
| Two thresholds per stage with hold, 9 symbols | 88% / 85% | +0.75 ± 0.14 / +0.96 ± 0.15 | +0.27 ± 0.12 / +0.27 ± 0.13 |
| The same on SARSOP's tuned symbols | 94% / 89% | +0.15 ± 0.09 / +0.51 ± 0.15 | −0.33 ± 0.10 / −0.19 ± 0.15 |

- **The prediction (SARSOP keeps a gap over every per-stage rule) holds in part.** On the same 9 symbols SARSOP still beats the best tuned two-threshold rule at both drifts (about 2 standard errors). On SARSOP's own symbols the tuned rule is level with SARSOP at the fitted drift and behind at 2× drift.
- **Where the ladder's gap comes from:** per-stage thresholds alone add 9 points (71% to 80%); the hold option adds 8 more (to 88%); SARSOP's tuned symbols add 6 more (to 94%). Lookahead beyond a tuned two-threshold rule adds 1 to 5 points (3 on the 9 symbols at both drifts; 1 and 5 on the tuned symbols).
- **Reading:** SARSOP's simulated lead comes mostly from the structure of its policy (hold when unsure, a bar that depends on the stage), which a search over 10 thresholds can find given the same symbols and 4,000 simulated releases. SARSOP finds that structure by planning, with no search and with a certified bound. CLAIMS S1 is reworded accordingly.
- **Run note:** a container restart stopped the run after most jobs had finished two sweeps; it was resumed from its log (`--resume-log`), and the three jobs that had finished reproduced their numbers exactly.


### D81. The best rules on SARSOP's tuned symbols (post hoc; `rules_tuned_symbols*`)

The SPRT and CUSUM tuned and scored on SARSOP's 16-symbol alphabet with the headline protocol (fitted drift / 2× drift):

| Rule | Symbols | Share of attainable gain | Mild-bug releases shipped | Minutes to ship | Healthy rolled back | SARSOP's lead (outage-min/100) |
|---|---|---|---|---|---|---|
| SPRT | 9 (headline) | 81.8% / 78.1% | 5.2% / 10.9% | 33.0 / 32.6 | 0.20% / 0.20% | +1.42 ± 0.10 / +1.71 ± 0.10 |
| SPRT | 16 | 81.6% / 78.8% | 1.1% / 1.3% | 34.3 / 37.2 | 0.53% / 0.20% | +1.43 ± 0.14 / +1.64 ± 0.09 |
| CUSUM | 9 | 82.1% / 78.4% | 8.5% / 11.3% | 31.4 / 32.3 | 0.20% / 0.20% | +1.38 ± 0.10 / +1.67 ± 0.10 |
| CUSUM | 16 | 86.1% / 82.6% | 2.1% / 8.8% | 31.4 / 30.9 | 0.40% / 0.13% | +0.96 ± 0.12 / +1.23 ± 0.09 |
| SARSOP | 16 | 95.2% / 94.3% | 1.9% / 1.9% | 25.7 / 26.1 | 0.00% / 0.00% | — |

- **The prediction held:** on SARSOP's own symbols the best rule (CUSUM) trails SARSOP by +0.96 ± 0.12 outage-min/100, about SARSOP's like-for-like lead on the 9 symbols (+0.94). SARSOP's overall lead does not come from the alphabet.
- **But the mild-bug comparison does depend on it:** given the 16 symbols, the SPRT ships fewer mild bugs than SARSOP (1.1% against 1.9%), paying with slower shipping (34 against 26 minutes) and more wrong rollbacks (0.53% against 0%). So "1.9% against 5.2% of mild bugs shipped" is a comparison of different inputs; SARSOP's robust advantages are speed and no wrong rollbacks, at an overall lead of about 10-14 outage-min per 1,000 releases whichever symbols the rules read.

**Addendum: the whole trade-off (`rules_tuned_symbols_grid.csv`).** All 271 SPRT and CUSUM settings on SARSOP's 16 symbols (fitted drift, evaluation seed), against SARSOP's Pareto points (`pareto_points.csv`, harm counted 1 to 8 times):

| SARSOP, harm weight | Minutes to ship | Mild bugs shipped | Wrong rollbacks | Rule settings at least as good on all three |
|---|---|---|---|---|
| 1 (headline) | 25.7 | 1.9% | 0.0% | 0 of 271 |
| 2 | 25.9 | 1.1% | 0.0% | 0 |
| 4 | 26.4 | 0.8% | 0.0% | 0 |
| 8 | 27.0 | 0.5% | 0.0% | 0 |

- To ship at most 1.1% of mild bugs with at most 0.2% wrong rollbacks, the fastest rule setting needs 36.1 minutes (SPRT alpha 0.001, beta 0.8: 0.7% mild, 0.13% wrong rollbacks); SARSOP with harm weighted twice ships 1.1% in 25.9 minutes.
- **Reading:** SARSOP is not "worse but faster". At the headline prices it picks speed because those prices value five minutes on every healthy release above an occasional mild bug; priced otherwise, it catches as many mild bugs as the best rule setting at about 10 minutes less per healthy release. No rule setting matches it on speed, mild bugs and wrong rollbacks together.
- **Wrong rollbacks alone are not evidence:** 0 of 1,500 healthy releases against 3 (0.2%) is not significant (Fisher p ≈ 0.25); against 8 (0.53%) it is (p ≈ 0.008).
- Caveats: post hoc, fitted drift only; SARSOP's points are each re-solved for their harm weight, the rules' settings are a fixed grid.

## 13. D82: equivalence bounds on the held-out matched budgets (post hoc; `heldout_budget_decisions.csv`)

Two one-sided tests at 5% (90% bootstrap intervals) on the D77 held-out comparisons (settings chosen on Mozilla T6+T6b, scored on T6h; 88 real regressions, 203 noise alerts):

- **No pair is equivalent within 10 points of detection, let alone 5.** The prediction (equivalence within 10 points at the 15% budget) failed: the 90% intervals span about 20-30 points (for example SARSOP static minus the tuned SPRT, +3.4 [-5.7, +18.2] points).
- **One one-sided bound holds:** SARSOP as solved (static model) is not worse than the tuned SPRT or CUSUM by more than 10 points of detection at the 15% budget (lower 90% bounds -5.7 and -6.8), at a similar noise rate (+1.0 [-7.4, +5.4] points). Against the GLR the bound is -13.6.
- **Reading for the paper:** with these samples the data cannot show the methods equal; they can say SARSOP is at most a few points worse and possibly much better at equal noise. "No clear difference" stays the verdict; the bound is the most the data support.

## 14. D83: a per-series calibrated drift on the real Mozilla alerts (post hoc; `calibrated_*`)

Each of the 856 Mozilla cases (T6, T6b, T6h) got its own drift from its pre-alert windows (1.4826 × MAD, snapped to 6 values: 309, 187, 175, 96, 43 and 46 cases from the quietest to the noisiest). SARSOP was re-solved per value (5 converged; τ = 0.0688 stopped at 900 s with a 0.25% gap) and the rules read the matching model. The fast SPRT/CUSUM replay matched `Replayer.run` exactly on a sample (0 mismatches).

- **Calibration makes every method more sensitive and noisier.** The median series is quieter (τ̂ ≈ 0.02) than the fitted 0.0344, so the calibrated models read small shifts as evidence. As solved, on T6+T6b: calibrated SARSOP 46% of real regressions / 14% of noise flagged; calibrated tuned SPRT 61% / 16%; uncalibrated tuned SPRT 39% / 11%.
- **Primary outcome (held-out matched budget, 15%):** calibrated SARSOP dial minus the best calibrated rule (SPRT): detection −8.0 [−22.7, +4.5] points, noise flags −6.4 points; "no clear difference". Against the uncalibrated rules: +2.3 [−10.2, +17.0]; "no clear difference". At 10%, no calibrated rule had a setting within the budget on the selection data.
- **Noise budgets fail worse with calibration:** settings chosen at 15% on T6+T6b flag 23-30% of the held-out noise alerts (uncalibrated: 19-20%).
- **Reading:** calibrating the drift per series from the typical calm window does not fix the transfer; the robust spread describes the bulk of the calm windows, but the real series' heavy tails are what produce the false flags, so the calibrated model is over-confident for SARSOP and the rules alike. The observation-model limit (§11) is about the *shape* of real noise, not only its size. Reported as a negative post hoc result; nothing in the paper's claims changes.

## 15. D81 extension: the trade-off frontier, fairly (post hoc; `frontier_*`, figures `tradeoff`, `tradeoff_2x`)

All 272 SPRT and CUSUM settings on three inputs (9 symbols, SARSOP's 16 symbols, raw numbers) and SARSOP at nine harm weights (16 and 9 symbols), on tuning (500 per health) and evaluation releases (1,500 per health), both drifts. Summary tables: `results/iter5r/frontier_summary.md`, `paper/tables/tradeoff.tex`.

- **The prediction held.** At every mild-bug budget and both drifts, the fastest rule setting that meets the budget (chosen on the tuning releases, wrong rollbacks at most 0.2%) is slower than SARSOP on the evaluation releases, with intervals far from zero: on raw numbers +5.1 to +8.2 minutes per healthy release (fitted drift) and +7.6 to +8.6 (2× drift); on SARSOP's 16 symbols +8.3 to +10.2 and +9.4 to +14.8; on 9 symbols against SARSOP on 9 symbols, +26 to +39.
- **The figure:** SARSOP's curve (harm weight 1 to 8) lies entirely left of every rule input's frontier; no rule setting is both as fast and as safe.
- **Budgets are matched only approximately:** they are chosen on 500 tuning releases per health, so the realised mild-bug rates on the evaluation releases differ by up to about a point (for example SARSOP 2.3% at the 2% budget). The figure, drawn on the evaluation releases, is the cleaner comparison.
- **Headline components with paired 95% intervals (fitted drift, rule minus SARSOP at harm weight 1):**
  - against the headline SPRT (9 symbols): minutes +7.3 [+7.0, +7.7]; mild bugs shipped +3.3 [+2.2, +4.4] points; wrong rollbacks +0.20 [0.00, +0.47] points (not clearly different); overall score +1.42 [+1.24, +1.63] outage-min/100;
  - **against the strongest rule found, CUSUM on raw numbers:** minutes +5.4 [+5.2, +5.6]; mild bugs −0.3 [−1.0, +0.5] (equal); wrong rollbacks +0.13 [0.00, +0.33]; overall +0.70 [+0.57, +0.87] outage-min/100;
  - the SPRT on raw numbers ships fewer mild bugs than SARSOP (−1.5 [−2.2, −0.9] points) but takes 8.8 minutes longer; overall +1.14 [+1.04, +1.27];
  - like for like, SARSOP on 9 symbols against the headline SPRT: minutes +6.0 [+5.7, +6.2], mild bugs +0.5 [−0.5, +1.3] (equal), overall +0.94 [+0.73, +1.14].
- **Reading:** SARSOP's robust advantage is speed at equal safety: about 5-9 minutes (20-25%) less per healthy release than the best tuned rule, whatever the rule reads, with mild bugs shipped equal or better and wrong rollbacks not clearly different. Its overall lead shrinks from 14 to 7 outage-equivalent minutes per 1,000 releases when the rule reads raw numbers, and stays significant.

**Code review, 3 Dec (D81-D83 code):** the D83 matched-budget table first counted the uncalibrated belief dial as a rule family; corrected and rerun (`calibrated_budget_decisions.csv`), with no change to the primary outcome. Two notes on the estimates: the frontier's "minutes to ship" is the mean time healthy releases spend in the rollout, the same definition as Table `tab:per1000` (not D49's "a wrong rollback counts as a retry"); and D83's pre-registered drift estimate (the MAD of each series' pre-alert shifts) includes the model's sampling term σ²/n, so it overstates the drift slightly for the quietest series. The trade-off figure draws each rule input's frontier from the evaluation releases (the best of about 270 settings), which, if anything, flatters the rules.

**Freeze check note (3 Dec):** regenerating `offset_onset_decisions.csv` (D75 #3, IBM offset+onset) from its sorted input gives identical point estimates and verdicts; bootstrap interval ends move by up to 0.042 (4.2 points) because the resampling follows row order. Commit d4a34f7's message says 0.006, which was the first rows only. The same row-order sensitivity affects `fair_tests_curves.csv` (reproduced exactly on the committed row order).

## 16. D86: a heavy-tailed (t3) latency model on the real Mozilla alerts (post hoc; `heavytail_*`)

The agent's latency model became a Student-t with 3 degrees of freedom (same scale and cut-offs), so it expects a calm window's latency to be flagged 7.3% of the time instead of 2.7% (real calm windows: 3-5 times the normal model's rate, T1). SARSOP re-solved (converged, gap 4.5e-4); the rules read the same t3 model; the fast replay matched `Replayer.run` (0 mismatches).

- **As solved, selection period (T6+T6b, 115 real / 450 noise):** heavy-tailed SARSOP 41.7% detected / 10.2% noise flagged; heavy-tailed tuned SPRT 33.0% / 11.3%: **"SARSOP better"** (+8.7 [+0.9, +17.4] points detection, −1.1 noise). Against the uncalibrated tuned SPRT: no clear difference.
- **As solved, held out (T6h, 88 / 203):** heavy-tailed SARSOP 29.5% / 20.2%; heavy-tailed tuned SPRT 29.5% / 12.8%: **"rule better"** (equal detection, +7.4 [+2.0, +12.8] points more noise for SARSOP). The selection-period win does not replicate.
- **Primary outcome (held-out matched budget, 15%):** heavy-tailed SARSOP dial minus the heavy-tailed SPRT: −4.5 [−13.6, +15.9] points detection, +2.5 noise: no clear difference (at 10%: +11.4 [−11.4, +19.3], no clear difference).
- **Prediction partly held:** the heavy tail brought the rules' held-out noise flags close to their budget (about 13% as solved, against 19% before), but not SARSOP's (20%).
- **Reading:** a heavier-tailed noise model helps the evidence-summing rules on real alerts more than it helps SARSOP; no version of the observation model tried (D76 raw numbers, D83 per-series calibration, D86 heavy tails) makes SARSOP clearly better on the held-out period. The real-data verdict stays "no clear difference", now with three model variants behind it. Post hoc; report in §7 as part of the observation-model diagnosis, not as a new claim.

## 17. D87: the speed-at-equal-safety headline in wrong-model worlds (post hoc; `frontier_worlds_*`)

Three pre-registered wrong-model worlds at the fitted drift. Policies keep their assumed-world models and settings: SARSOP at the nine harm weights (16 symbols) and all 271 SPRT and CUSUM settings reading raw numbers. Settings chosen on 500 tuning releases per health in each world and scored on 1,500 evaluation releases, paired, 95% bootstrap intervals (the D81 protocol).

- **Silent share 0.6 (60% of bad releases show no telemetry): the prediction held.** At every mild-bug budget (2% to 0.5%, wrong rollbacks at most 0.2%), the fastest rule setting is slower than SARSOP by **+5.1 to +8.2 minutes** per healthy release (intervals within ±0.4), with mild bugs equal or slightly fewer for the rule (at most 0.7 points) and wrong rollbacks at most 0.13% for both.
- **Latency drift 0.3626 (calm windows' latency wanders 10 times more than modelled): the planned comparison is impossible, in SARSOP's favour.** Every raw-number rule setting wrongly rolls back at least 48.6% of healthy releases (the drift looks like a slowdown to a rule that reads the raw latency), and the best of them ships 30% of mild bugs. SARSOP also exceeds the 0.2% wrong-rollback cap but stays usable: 1.3-3.7% wrong rollbacks and 1.8-11% mild bugs on the evaluation releases (31.6 minutes, 1.7% and 4.9% at harm weight 1). Its overall cost is lower than the best rule setting's by 35 outage-min/100 (rule chosen on the evaluation releases, which flatters it).
- **Error wobble 0.9255 (error counts twice as noisy as modelled): the prediction failed at the pre-registered budgets.** SARSOP cannot get its mild-bug rate below 7.7% (evaluation; 8.4% tuning), against 1.9% in the assumed world; the rules can, by holding longer (for example, the SPRT with α = 10⁻⁵, β = 0.5: 38.9 minutes, 2.0% mild bugs). So no budget from 2% to 0.5% can be met by SARSOP.
- **Descriptive comparison (addendum, chosen after the run):** for each SARSOP harm weight within the wrong-rollback cap, the fastest rule with at most SARSOP's mild-bug rate (`frontier_worlds_describe.csv`):
  - error wobble: the rule (CUSUM h = 10, raw numbers) takes 35.6 minutes and ships 6.5% mild bugs; SARSOP takes 26.1-27.7 minutes and ships 7.7-17.4%. Only at SARSOP's most cautious weight (6) is the mild-bug difference within noise (rule −1.3 [−2.7, +0.2] points): there SARSOP is **7.9 [7.6, 8.3] minutes faster**. At lower weights SARSOP is faster but ships clearly more mild bugs (a trade-off, not a win). SARSOP's overall cost is lower at every weight (by 0.9-1.5 outage-min/100), helped by the rule's 0.5 points more wrong rollbacks on the evaluation releases.
  - silent share 0.6: SARSOP 5.6-8.5 minutes faster at every weight; mild bugs equal within noise at weights 0.25, 0.5 and 4-8.
- **Reading:** the speed advantage survives where a matched comparison exists (silent share; the most cautious weight under error wobble). Two limits: when telemetry drifts more than modelled, raw-number rules break entirely while SARSOP degrades; when errors are noisier than modelled, SARSOP loses its ability to catch mild bugs below about 8% and a slow rule becomes the only way to be that safe. For the paper: "the speed advantage held in the wrong-model worlds where it could be tested; with noisier errors SARSOP's lowest mild-bug rate rose to about 8%", with the post hoc label. This does not change P (the pre-registered score) or the 69-of-72 robustness count.
