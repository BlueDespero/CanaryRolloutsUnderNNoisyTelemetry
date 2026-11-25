# Fair real-data tests of SARSOP after T2 (D68): written before any run

Written on 25 Nov 2026 (UTC) and committed before any of the runs below. All of this is
post hoc: we decided to do it after seeing that SARSOP does not beat the rules in T2
(IBM incidents) at the D58 headline calibration. The pre-registered T2 result stays the
primary real-data result and is not changed. Every variant listed here is run once and
reported, whatever its outcome. No variant is added after this file is committed.

## What is already known (so not a test)

- **Pre-registered T2, iter5r, fitted drift 0.0344:** SARSOP detects 8.0% of runs with 1.35
  false alarms per 100 calm windows. The best rule with no more false alarms detects 7.4%
  with 0.46.
- **The IBM noise was fitted on 22 Nov** from two quiet days (2024-01-24 and 2024-01-28,
  each data centre against the other six; `results/iter5r/noise_fit.json`,
  `sources.ibm_median`): latency drift tau = 0.3359, error wobble s = 0.6372. These days
  overlap no incident segment (checked 25 Nov: 0 of 25 incidents within 90 min before to
  30 min after). They are the fit data of the iteration 5 pre-registration and are never
  part of T2's windows.

## Variants (each replays T2 exactly: same 25 incidents x 7 data centres, same segments, same alarm dating, same fixed 10% stage)

| Id | Calibration of the model and of the simulation the rules are tuned in | SARSOP model | Rules |
|---|---|---|---|
| V0 | headline iter5r (both mains) | 28 states | as tuned for the headline (existing T2; not re-run) |
| V1 | headline iter5r (both mains) | offset-aware, 56 states (D61: offset 0 or +5.3%, prior 50/50) | same as V0 (they cannot use an offset) |
| V2 | IBM quiet days: tau 0.3359, s 0.6372; all other knobs as the iter5r main | 28 states, solved for this calibration (tuned alphabet, D35) | every family re-tuned in simulation for this calibration on seed 1001 (`experiment.solve_scenario`); CUSUM re-tuned with `scripts/cusum.py`'s grid and rule; documented defaults unchanged |
| V3 | as V2 | offset-aware, 56 states, solved for this calibration | as V2 |

- **V1** tests the offset model on data that played no part in designing it (IBM).
- **V2** tests the protocol "fit the noise on your own quiet data, then solve and tune":
  SARSOP and the rules get exactly the same calibration.
- **V3** is the combination.
- **Offset settings for V1 and V3:** the D61 ones, unchanged (+5.3% came from Wikimedia
  week B). No setting is fitted to IBM.

## Metrics and decision rule (per variant, both T2 segment variants reported; the pre-registered segments are primary)

Per policy:
- **detection share:** runs with an alarm after the incident start;
- **false alarms per 100 calm windows:** alarms dated by a window that ended by the start;
- **95% intervals:** cluster bootstrap over incidents (2,000 resamples, seed 68).

For SARSOP (the variant's own) against each tuned rule and the tuned CUSUM of the same
variant:

- **SARSOP better:** detection difference interval above 0 and false-alarm difference
  (point) at most 0, or false-alarm difference interval below 0 and detection difference
  (point) at least 0.
- **Rule better:** the mirror image.
- **Otherwise:** "no clear difference (trade-off)".

Headline line per variant: how many tuned rules SARSOP is better than, how many are better
than SARSOP, and how many show no clear difference. V0 is computed the same way for
comparison. V1 is compared against V0's rules.

## Optional step 3 (only if V2 and V3 are finished by Fri 27 Nov 18:00 UTC)

Under the V2 calibration, an operating-curve comparison:
- **SARSOP:** solved at false-rollback costs 0.01, 0.03 (the main value), 0.1 and 0.3.
- **SPRT and CUSUM:** every setting of their tuning grids.
- **Measure:** detection share of each family's best setting at false alarms of at most 0.5,
  1 and 2 per 100 calm windows.

The same bootstrap and decision rule apply.

## Consistency check on Wikimedia (step 1 on T1; not an independent test)

The offset model was built because T1 showed excess latency flags on healthy canaries,
so this can only confirm the fix does what it was built for.
- **Data:** healthy windows of weeks C and D (T1's test weeks), split into non-overlapping
  segments of 24 consecutive healthy 5-minute windows (2 hours, no incident window inside).
- **Replay:** each policy at the fixed 10% stage, with the headline calibration.
- **Measure:** share of segments in which each policy rolls back (a false rollback).
- **Policies:** SARSOP (28 states), SARSOP-offset (56 states), and the tuned SPRT and
  CUSUM, at both mains.

## Reporting

Results go to `results/iter5r/fair_tests*.csv` and a section in
`results/iter5r_findings.md`. In the paper, V1-V3 are one table row or sentence each,
marked post hoc, next to the unchanged pre-registered T2.
