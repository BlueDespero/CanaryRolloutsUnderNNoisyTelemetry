# Reviewer batch E1-E3 (D69): written before any run

Written on 25 Nov 2026 (UTC) and committed before any of the runs below. All three
experiments are post hoc: they were chosen after D68 showed that SARSOP does not beat
the tuned rules on the IBM incidents, and after the review analysis in
`reports/peer-review-preemption.md`. The pre-registered results (iteration 5, T1-T5) and
the D68 results are not changed. Every run listed here is run once and reported,
whatever its outcome. Nothing is added after this file is committed. The settings below
are fixed now and are not fitted to any test data.

Common to all three:
- **Seeds:** tuning seed 1001, evaluation seed 2002.
- **Bootstrap:** 2,000 resamples, seed 68.
- **Decision rule:** the D68 rule from `docs/plans/real-data-fair-tests.md` (a 95% interval for one measure on one side, with the other measure no worse at the point estimate).
- **Units:** detection share, wrong rollbacks or false alarms, outage-minutes per 100 releases.

## E1. Onset model: a healthy release may turn bad partway through a rollout

**Why:** the D68 diagnostic suggests that SARSOP grows confident that a release is
healthy during calm windows and then reacts slowly when an incident starts. The headline
model assumes health is fixed for the whole rollout (D16).

**Model** (`canary.models.onset`, 28 states, the same states as the headline):
- At every step to a live stage (progress or hold), a healthy release turns bad with
  hazard q per 5-minute window.
- The new health is regression, critical or silent, in proportion to their shares of
  the prior's bad mass.
- Bad releases stay bad, and rollback and completion are unchanged.
- Observations and rewards follow the health after the step, as in the headline model.

**Hazard:**
- Main: q = 0.002 per window, about 4.7% over 24 windows (2 hours). This matches the 5%
  P(bad).
- Robustness check: q = 0.0002.
- Neither value comes from IBM.

**Solving:** SARSOP on each base solution's tuned alphabet (as D61 did), timeout 900 s.
The result is used whether or not SARSOP converges, and the gap is reported.

**Tests:**
1. **IBM incidents** (T2's data, segments, alarm dating and fixed 10% stage):
   - q = 0.002 on the headline calibration at both drifts, compared with the V0 rules,
     and on the IBM calibration, compared with the V2 rules.
   - q = 0.0002 on the headline fitted drift and on the IBM calibration.
   - Output: `results/iter5r/onset_ibm_*.csv`.
2. **Simulation without onset** (the main world, 1,500 releases per health, common
   random numbers):
   - Policies: onset-SARSOP (q = 0.002), the headline SARSOP, the tuned SPRT, the tuned
     CUSUM and Flagger's documented default, at both drifts.
   - Reported: what the onset model costs when no bug starts mid-rollout. The D61 limit
     of 0.5 outage-min/100 counts as "close to free".
3. **Simulation with onset** (a wrong-model world, post hoc):
   - The main world plus onset at q = 0.002, and the same policies.
   - Every release starts with its prior health, and a healthy release may turn bad.
     Flips use their own random stream, the same for every policy.
   - Reported: return, healthy releases rolled back, bad releases shipped (counting a
     release that turned bad as bad), and minutes to ship.

## E2. Independent simulator: the published Kayenta judge benchmark (synthetic)

**Source:**
- The scenario generator of the `kayenta-ai-canary-judge` testbed (Zenodo 22553878,
  Apache-2.0; `tools/eval_dataset.py`), with the labels of its 180-scenario headline
  benchmark (Zenodo 24021904, CC BY 4.0).
- These are synthetic, made by another team for another purpose. They test whether
  SARSOP's lead survives a simulator we did not write, with labels we did not set.
  They are not real data.

**Scenarios:** `build_scenarios(master_seed=20260621, n_per_family=20)`. The scenario
names are checked against the deposit's `results/corrected/results_raw.csv` before use.

**Mapping** (fixed now):
- Each 1-minute sample is one window, 31 windows per scenario.
- latency_shift = ln(canary sample / control sample).
- Requests per window: the main scenario's canary count at the 10% stage. Healthy error
  rate: the main scenario's.
- Error count:
  - Families without an error metric: the expected healthy count, rounded, so the error
    channel is neutral.
  - cross_metric_marginal: that count times the canary/control ratio of its error
    sample.
- gradual_drift uses only a memory metric, which our model has no channel for. It is
  excluded and reported as excluded.
- The memory metric of cross_metric_marginal is ignored.
- Used: 8 families, 160 scenarios. PASS families: no_change, noise_equivalent,
  healed_transient. FAIL families: clean_mean_shift, variance_increase,
  tail_regression, cross_metric_marginal, subtle_regression.

**Policies:** the headline SARSOP and every tuned rule, the tuned CUSUM and the
documented defaults, each at both drifts. All are replayed at the fixed 10% stage with
the T2 replayer, so each window gets its own calibrated model.

**Measures:**
- Share of FAIL scenarios rolled back (detection) and share of PASS scenarios rolled
  back (wrong rollbacks), per family and pooled.
- Kayenta's own statistical judge verdicts from the deposit are shown as a reference
  row.
- Decision rule: the D68 rule on (detection, wrong-rollback share), with the bootstrap
  over scenarios stratified by family.

## E3. IBM at other stages

**Setup:** T2 exactly (the V0 policies at the fitted drift 0.0344, both segment types),
but at a fixed 5% stage and a fixed 25% stage instead of 10%.

**Measures and rule:** as in D68. Output: `results/iter5r/stage_ibm_*.csv`.

## Reporting

- Results go to `results/iter5r_findings.md` section 7, labelled post hoc, with the
  outcome added to D69 in `docs/decisions.md`.
- In the paper: at most one table row or sentence each.
- E2 is described as an independent synthetic simulator, never as real data.
