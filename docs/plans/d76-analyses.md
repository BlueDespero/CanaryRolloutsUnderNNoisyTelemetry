# D76: raw-number filtering, offset+onset on Mozilla, a dial, injection, claims, repeatable solves

Written on Thu 26 Nov 2026, 20:40 UTC, before any of these runs. Every item is **post hoc**: each was chosen after seeing the D74 and D75 results. The user chose all six (D76).

The ordering of the work reflects three weaknesses found in D75:
- the symbol alphabet loses evidence: a GLR on raw values ranks best (AUC 0.695 against 0.655);
- SARSOP's operating point does not move with its cost or prior;
- the onset model's extra detection on T6h comes with extra wrong flags.

Experiments stop Sun 29 Nov noon (UTC). Anything unfinished then is reported as not completed.

## Common settings

- **Calibration:** `iter5r`. Both headline drifts (0.0344 fitted, 0.0688). The fitted drift is the primary.
- **Fixed stage:** 10%, as in every real-data replay.
- **Evidence view:** each test's registered view: latency only for T6, T6b, T6h and T8; errors only for T7; both channels for IBM (T2).
- **Rules:** the tuned rules of each test's registered run, unchanged; their rows are reused.
- **Verdicts:** the D68 rule (`fair_tests._verdict`), descriptive, with no multiplicity correction.
- **Bootstraps:** 2,000 resamples, seed 77, within each test-by-class stratum (case tests) or over incidents (IBM).
- **New SARSOP solves** stop at a relative gap of 1% (absolute target 0.002; the D75 gate value), with a 3,600 s backstop (item 6). They are cached under `.cache/d76/`.

## Item 1: raw-number filtering with SARSOP's plan

**Idea:** the belief is updated from each window's actual numbers, not its symbol. The action is still SARSOP's: the best alpha vector at that belief.

**Likelihood** (the model's own, with no new parameters), for each state's health h (and offset k):
- latency: Normal density of the window's mean log-latency shift, mean ln(1 + latency_h) + ln(1 + offset_k), sd `latency_se(n)` = sqrt(sigma^2/n + tau^2);
- errors: the over-dispersed Binomial probability of the window's error count (the same integral over the rate variation as the symbol model);
- the belief is predicted through the model's transitions (so the onset hazard applies), then multiplied by the likelihood and normalised.

**Check variant:** latency with a Student-t density (3 degrees of freedom, same scale) instead of the Normal, because real benchmark series have outliers.

**Plans used:** static SARSOP and onset SARSOP (q 0.002) in each test's view (the D74 and D71 solves), and offset+onset SARSOP (item 2).

**1b, fine alphabet (the stronger version):** SARSOP re-solved with 12 levels per channel, flag alphas (0.8, 0.6, 0.4, 0.2, 0.1, 0.05, 0.0228, 0.01, 0.003, 0.001). The two loosest levels let a window below the baseline count as evidence of health. Static and onset (q 0.002), both drifts, in the views the tests need. This approximates planning with continuous observations using the project's main solver. It replaces the per-stage grid solve mentioned on 26 Nov, which would take 2-3 days to build and check.

**Tests:**
- pooled T6-T8 (case-weighted, as D74 part B) and T6h alone;
- IBM, pre-registered segments (as E1);
- the threshold-free AUC audit (D75 A1) with the raw-filter P(bad) added as scores;
- simulation, both headline scenarios: static SARSOP with the raw filter against the symbol filter, 1,500 releases per health, common random numbers (here the likelihood is exactly right).

**Predictions:**
- The raw filter's P(bad) ranks better (higher AUC) than the symbol filter's, closing part of the gap to the GLR.
- Raw SARSOP detects more than symbol SARSOP at no more wrong flags on the pooled tests.
- In simulation, the raw filter costs no more than the symbol filter (it uses strictly more information, but the plan was made for symbols).

## Item 2: offset+onset SARSOP on the Mozilla and Rust tests

- Model: D75 #3's 56-state model (offset {0, +5.3%}, prior 50/50; onset q 0.002), latency-only view.
- Solved at both drifts (item 6's stopping rule).
- Replayed on T6, T6b, T8 and T6h. In T7's errors-only view the offset cannot be seen, so T7 uses the onset rows; this is checked numerically (the two filters' P(bad) must agree on T7 to 1e-9).
- Pooled T6-T8 against the tuned rules and against onset SARSOP. T6h is reported alone; it is no longer untouched (D75 used it), so it is a secondary check.
- **Prediction:** fewer wrong flags than onset SARSOP at similar detection, as on IBM.

## Item 3: a dial on SARSOP's belief

**3a, threshold sweep:** roll back when P(bad) exceeds theta, for 40 values of theta evenly spaced in log-odds from 0.01 to 0.999. Six filters: static, onset and offset+onset, each with symbols and with raw numbers.
- Mozilla (T6 and T6b, fitted drift, as D74 part C): matched budgets of 5, 10 and 15% wrong flags, with selection on all cases and with D75's cross-fitting (split seed 75, seeds 75-84 as a check). Compared with the SPRT, CUSUM and GLR grids.
- T6h: the same curves, reported alone.
- IBM: matched budgets of 0.5, 1 and 2 false alarms per 100 calm windows, against the SPRT and CUSUM grids (as the D68 curves).

**3b, wider price sweep (a Lagrangian view of a false-alarm budget):** static SARSOP, latency view, false-rollback cost at 10 values log-spaced from 0.003 to 1 (D74 used 0.01-0.3). Mozilla operating points.

**Prediction:** the threshold sweep traces a smooth curve; at the 15% budget onset P(bad) detects at least as much as the SPRT and CUSUM. The price sweep stays nearly flat.

## Item 4: known regressions injected into real calm data

- **Calm series:** the windows before the change point of every T6, T6b, T6h and T8 case (both classes) with at least 24 such windows. They are calm by construction: before the alert's push or the first bad commit.
- **Injection:** from a start window u drawn uniformly from window 12 to the series' length minus 6 (seed 78, one draw per series), add ln(1 + d) to the log-latency shift, for d in {0, 2%, 5%, 10%, 20%}.
- **Outcomes:** a false alarm is any alarm before u (measured on d = 0, which shares those windows); detection is an alarm at or after u; delay is counted in windows from u.
- **Methods:** the SARSOP plans (static, onset, offset+onset; symbol and raw), the fine alphabet, the item 3a thresholds, the SPRT, CUSUM and GLR grids, and the tuned rules of T6.
- **Analysis:** each family's best setting within a 10% false-alarm share (selected on d = 0), then detection and median delay against d. SARSOP's fixed policies are shown as points. Paired bootstrap over series for differences at each d.
- **Prediction:** detection rises with d for every method; the raw-filter methods detect small shifts (2-5%) more often than the symbol methods at the same false-alarm share.

## Item 5: claims hierarchy

`paper/CLAIMS.md`: one primary claim, three or four secondary claims, the rest exploratory, each with its status (pre-registered or post hoc), its numbers and its file. It organises evidence for the student; it holds no paper prose.

## Item 6: repeatable solves

- **Manifest:** `results/iter5r/solution_manifest.csv`, with a SHA-256 of every cached SARSOP policy the paper uses, its bounds, gap, and whether it converged. `run_all.py` checks it at the freeze.
- **Determinism test:** re-solving a converged model twice gives identical alpha vectors (a `sarsop`-marked test).
- **New solves** stop at a fixed gap (above), so a re-run on a slower machine gives the same policy, unless it hits the backstop.
- **Timed-out solves** (the 900 s onset and latency solves, and D75 #3) are listed in the manifest as not repeatable from scratch; the cached policies are the record.

## What would change the plan

- A solve that does not reach the 1% gap within its backstop is used, marked, and listed in the manifest.
- If the raw filter cannot reproduce the symbol filter's results when given symbol likelihoods (a code check), item 1 stops until fixed.

## Addendum (26 Nov, 23:05 UTC, after the item 4 run, before any rerun)

- **T8 has no calm series** of 24 or more windows before its change point, so item 4 uses 537 series from T6, T6b and T6h.
- **Extra budgets (post hoc):** at the pre-registered 10% false-alarm budget, 6 of the 9 families with a setting knob (six P(bad) dials, SPRT, CUSUM, GLR) have no setting at all: their lowest false-alarm share on the untouched windows is above 10% (the SPRT grid's is 11.7%; five of the six P(bad) dials bottom out at 12-19% even at theta 0.999). Item 4 is therefore also reported at 15% and 20%, labelled as an addition chosen after seeing this. The 10% results stay the primary ones.
