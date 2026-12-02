# Iteration 5 pre-registration: refit and tests (17 Nov 2026)

Written and committed **before any fitting** (decision D54). Its git commit must come before the commit that adds the fitted values. Changing anything here after the fit has been run requires a new decision in `docs/decisions.md`, marked post hoc.

**What was already known when this was written.**
- Iterations 2–3 computed summary statistics for Wikimedia weeks A and B (`results/realism/wikimedia_canary_summary.csv`: detrended SD of the latency difference 0.046 and 0.021 over all windows; Pearson dispersion of canary 5xx on calm windows 1.4 and 1.3).
- The estimators below follow those same definitions; they were not chosen to give a particular value.
- The IBM and IPFS data were downloaded but not analysed.
- Weeks C+D were already used in iteration 4's false-alarm check. They remain test data, and the refitted model's simulated rates are new.

## 1. What is fitted

Only the healthy-noise settings of the telemetry model (`src/canary/models/observation.py`):

- **Latency drift τ** (`latency_drift`): the per-window standard deviation of the canary's mean log-latency shift beyond sampling noise.
- **Error wobble s** (`error_rate_cv`): the log-standard deviation of the canary's per-window error rate.

Everything else keeps its value: bug sizes, the silent share (30% of bad releases), costs, requests per window (R = 30,000), σ_log = 1, the alphabet protocol (D47) and the SARSOP time limit (300 s). The share of bad releases changes by decision, not by fitting: **P(bad) = 0.05** (D54).

## 2. Data split

| Fit only | Test only |
|---|---|
| Wikimedia canary vs main, weeks A+B (`data/wikimedia/week_a.csv`, `week_b.csv`; 29 Oct – 12 Nov 2026) | Wikimedia canary vs main, weeks C+D (`week_c.csv`, `week_d.csv`; Mar and Sep 2026) |
| IBM Cloud Console, quiet days 2024-01-24 and 2024-01-28 (UTC) | IBM Cloud Console, the 25 labelled incidents ±90 min (`data/ibm/anomaly_windows.csv`) |
| IPFS gateway logs, 7–21 Mar 2022 (`data/ipfs/minutes.csv`) | Firefox 151.0 and the other saved versions (`data/mozilla/`) |
| | GitLab.com canary alerts (`data/gitlab/canary_issues_classified.csv`) |

Data found after 19 Nov 2026 can only be an extra test, never fit data.

## 3. Estimators (all on 5-minute windows)

**Healthy windows.**
- Wikimedia: windows whose main 5xx rate is below its 95th percentile within the week (`real_windows.mark_incidents`, as in iterations 3–4).
- IBM quiet days and IPFS: all windows.

**Latency drift τ.**
- Per window, d = log(canary mean latency) − log(control mean latency).
- Detrended SD: SD of first differences of d / √2. This removes slow, daily trends and keeps window-to-window wobble, as in `scripts/wikimedia_canary.py`.
- τ² = max(0, detrended SD² − median(σ_log²/n_canary + σ_log²/n_control)), with σ_log = 1.
- Pooled over sources' windows as the root-mean-square over windows of the per-week (or per-data-centre) estimates, weighted by window count.

**Error wobble s.**
- Method of moments for a Poisson-lognormal mixture: Var(k) = μ + μ²(exp(s²) − 1).
- Expected count per window: μ_i = n_i × (control's 5xx rate in the same window), with a floor of `real_windows.RATE_FLOOR`.
- Pearson dispersion: D = mean_i (k_i − μ_i)² / μ_i.
- s² = max(0, ln(1 + (D − 1) / mean_i μ_i)).

**Sources.**

| Source | Canary | Control | Notes |
|---|---|---|---|
| Wikimedia A+B (sets the main values) | `ingress_https_canary` | `ingress_https_main` | — |
| IBM quiet days (sweep range) | Each data centre in turn | The other six pooled | Kind = SERVER; latency = sum of avg × count / sum of count over all status codes; 5xx = status ≥ 500. One τ and one s per data centre; the source value is the median over data centres |
| IPFS (sweep range) | — (no canary) | — | 5-minute windows from the per-minute file. τ from the detrended SD of the mean log response time of cache HITs, with no control: an **upper bound**. s with μ_i from each hour's pooled 5xx rate |

## 4. Scenarios built from the fit

**Mains.** τ_main = Wikimedia A+B's τ; τ_noisy = 2 τ_main; s_main = Wikimedia A+B's s.

**One-knob sweep** around each main. Drift and error wobble use {0, low, high}:
- low = the lowest, high = the highest of the IBM and IPFS estimates;
- a value within 20% of the main value, or of another sweep value, is replaced by half the main value (for low) or twice the main value (for high).

Kept as before: silent share {0, 0.7}, in-flight cost {0, 0.02}, requests {10,000, 100,000}. Added: P(bad) {0.15}, the earlier main, linking the new results to iterations 3–4.

**Wrong-model worlds** (`scripts/run_iter3.py`), relative to the new main:
- P(bad): ÷3 and ×2 (0.0167 and 0.10), as 0.05 and 0.30 were relative to 0.15.
- Latency drift: 0 and max(0.18, the highest source τ).
- Error wobble: 0 and 2 × s_main (1.0 was 2 × 0.5).
- Regression and critical-bug strength, silent share and healthy baseline: unchanged (absolute).
- The reverse world: clean versus the new main.
- The post-hoc canary-slowdown world (5.3%): kept, still labelled post hoc.

**Prices and Pareto** (`scripts/run_iter4.py`): the same price values and harm weights, around the new mains.

## 5. Tests and their metrics

**T1. Real false alarms, Wikimedia weeks C+D.**
- Per-window firing rate on healthy windows, real against simulated under the refitted model, for each rule's documented default, each tuned rule, and SARSOP's tuned labels.
- Reported as a ratio. "Calibrated" means a ratio within [1/3, 3], as in iterations 3–4.

**T2. IBM incidents.**
- Stand-in canary: each data centre against the other six; stage fixed at 10% (each data centre carries about 1/7 of traffic).
- For each of the 25 incidents and each data centre, the policy runs from 90 minutes before the incident's start, with its own decision logic at the fixed stage. Progress and hold mean "keep watching"; rollback is the alarm.
- Policies: SARSOP (its belief and action), SPRT, the best tuned rule of each family at the new main (tuned in simulation, never on IBM data), and the documented defaults.
- Metrics:
  - **detected**: first alarm between the incident's start and its end + 30 min;
  - **delay**: minutes from start to first alarm;
  - **false alarm**: first alarm before the start, reported per 100 healthy windows before the start;
  - **missed**: no alarm by end + 30 min.
- Reported per policy as the share of incident × data-centre runs detected (and the share of incidents detected in at least one data centre), the median delay, and false alarms per 100 healthy windows.
- No pass/fail threshold. The pre-specified comparison: SARSOP against the best rule on detected share at an equal or lower false-alarm rate.

**T3. Firefox 151.0 replay: exploratory, no pass/fail.**
- With no usage numbers, the comparison is descriptive.
- Per hour since release: 151.0's crash count divided by the median crash count of the good versions at the same hour since release.
- SPRT and SARSOP's evidence model are applied to that ratio as a crash-rate shift.
- Report the hour each would first flag 151.0, and whether any good version is flagged in the same way (each good version against the median of the others).

**T4. GitLab real canary false-alarm share.**
- Real: the share of user-facing canary alerts not caused by a change; a range from "unknown counted as not change" to "unknown counted as change".
- Simulated, per policy at the new main: P(healthy) × wrong-rollback rate / (P(healthy) × wrong-rollback rate + P(bad) × rollback rate on bad releases).
- Reported side by side. No pass/fail.

## 6. Reporting

- All results in `results/iter5/`; findings in `results/iter5_findings.md`, in measurable units.
- Anything decided after seeing results is labelled post hoc.
- The iteration 3–4 results (P(bad) 0.15, earlier calibration) are reported as a robustness check.
