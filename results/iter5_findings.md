# Iteration 5 findings (18 Nov 2026)

**Question:** do the conclusions survive when the model's noise is fitted to production data under a pre-registered fit/test split, and when bad releases are rarer (P(bad) 5% instead of 15%)? Plan: `docs/plans/iteration-5.md` (D54); fit and test rules: `docs/plans/iteration-5-preregistration.md` (committed in 0ecb7f8 before the fit).

**Numbers:** `results/iter5/tables.md`, built by `scripts/iter3_tables.py --dir results/iter5`. Figures: `figures/paper/iter5/`, built by `CANARY_CALIBRATION=iter5 scripts/make_figures.py`.

**Units:**
- **Margin:** SARSOP's score minus the best tuned rule's, in outage-equivalent minutes per 100 releases (1 score unit = a critical bug reaching every user = 2.94 full-outage minutes, D9).
- **Harm** (D48): what users suffered, in full-outage minutes per 100 releases.
- "±" is a 95% paired interval: every policy sees the same simulated telemetry.
- A margin whose interval includes 0 is called a **tie**.

## In short

- **In simulation SARSOP still wins everywhere, by about half as much as before.** Main margins +1.43 ± 0.21 and +1.69 ± 0.20 outage-min per 100 releases (iteration 3: +3.00 and +3.67 at P(bad) 15%). It wins 22 of 24 sweep scenarios (2 ties), 24 of 26 pre-registered wrong-model worlds (2 ties, no losses) and all 18 prices. No rule setting is both faster and less harmful.
- **The lead is mostly speed and fewer wrong rollbacks:** 26 minutes to ship a healthy release against 32–33 for the best rule (SPRT), 0–0.1% healthy releases rolled back, 2% of mild bugs shipped (SPRT: 6–11%). Harm is within 0.2 outage-min of the floor set by silent bugs.
- **On real data the model is only partly right.** The error channel matches held-out Wikimedia weeks (T1); the latency channel does not, because the healthy canary ran a steady 6–8% slower than main, which the model has no term for. GitLab's real canary alerts are false far more often (27–67%) than the simulated rollbacks (T4).
- **On real incidents SARSOP shows no advantage.** On IBM (T2) it ties the best rule at an equal false-alarm rate, and all policies detect little; on Firefox 151.0 (T3, exploratory) crash counts without usage cannot separate the bad release.

## 0. The refit (pre-registered, fit data only)

Two noise numbers were refitted; everything else is unchanged from iteration 3.
- **Latency drift τ:** how much the canary's average latency wobbles from window to window beyond what the number of requests explains. Estimated as the detrended spread of canary-minus-main log latency, minus the part due to sampling.
- **Error wobble s:** how much the canary's error rate varies from window to window beyond chance (log-SD), from the excess dispersion of the error counts.

| Source (fit data only) | windows | τ | s |
|---|---|---|---|
| Wikimedia week A (canary vs main) | 1,884 | 0.048 | 0.45 |
| Wikimedia week B | 1,883 | 0.021 | 0.47 |
| IBM Cloud Console, quiet days, each data centre vs the rest (median of 7) | 576 each | 0.34 | 0.64 |
| IPFS gateway, 5-minute windows (τ is an upper bound: no control group) | 4,196 | ≤ 0.36 | 0.64 |

- **Main values** (Wikimedia, a real canary against its own main fleet, pooled): τ = **0.0373**, s = **0.46**. The second main uses 2τ = **0.0746** (D54), as iteration 3 used 0.05 and 0.10.
- IBM and IPFS set the sweep's upper ends (τ 0.34, s 0.64 and 0.93). Their "canary" is a whole data centre or the same series' past, not a release canary, so their noise is larger and serves as a range, not the main value.
- Compared with iteration 3 (τ 0.05 and 0.10, s 0.5 from a different estimator), the new mains are slightly quieter.
- **Sensitivity (code review, D56):** the pre-registered estimator also differences across the removed incident windows. Using adjacent windows only gives τ = 0.034 instead of 0.0373 (8% lower). The result is kept as pre-registered; the sweep's drift values (0, 0.0373, 0.0746, 0.34) bracket the difference, and SARSOP wins at each.

## 1. Main scenarios: SARSOP still wins, by less, because bad releases are rarer

| | drift 0.0373 | drift 0.0746 |
|---|---|---|
| Best tuned rule | SPRT (α 0.001, β 0.8) | SPRT (α 0.001, β 0.8) |
| SARSOP minus it | **+1.43 ± 0.21** | **+1.69 ± 0.20** |
| SARSOP minus the best documented default | +7.11 ± 0.16 (Flagger fail-count, N=10) | +7.34 ± 0.14 (CodeDeploy alarm) |
| Tuned labels minus fixed 9 labels (SARSOP vs SARSOP) | +0.44 ± 0.12 | +0.70 ± 0.14 |

What each policy does (1,500 evaluation releases per health state):

| | SARSOP, 0.0373 | SPRT, 0.0373 | SARSOP, 0.0746 | SPRT, 0.0746 |
|---|---|---|---|---|
| Healthy releases rolled back | 0.1% | 0.2% | 0.0% | 0.2% |
| Mild bugs (regressions) shipped to 100% | 1.7% | 6.2% | 2.0% | 11.2% |
| Critical bugs shipped | 0% | 0% | 0% | 0% |
| Minutes to ship a healthy release | 26 | 33 | 26 | 32 |
| Harm, outage-min per 100 releases | 4.6 | 4.9 | 4.6 | 5.3 |

- **SARSOP is faster and ships fewer mild bugs than the best rule, at both drifts.**
- **The margin is about half of iteration 3's** (+3.00 and +3.67 at P(bad) 15%). With 5% bad releases there is a third as much to catch, and most of the remaining margin is speed on healthy releases.
- **Harm floor:** silent bugs are 1.5% of releases (30% of 5%) and every policy ships them; that alone is 4.4 outage-min per 100 releases. SARSOP's 4.6 is within 0.2 of the floor. The slow static gates (Argo, Flagger static, 45 minutes per healthy release) reach 4.5 by catching a few silent bugs with false alarms.
- **Documented defaults lose by 7–14 outage-min per 100 releases.** Most ship nearly every mild bug (86–100%); the SPRT and Kayenta defaults instead roll back 4–18% of healthy releases.
- **Solver checks:** both mains converged (gap < 0.05%). Both carry the near-tie "non-monotone" flag accepted in D21 (3 switches on one line of beliefs, where two actions are worth almost the same).

## 2. Sweep: one knob at a time around each main (24 scenarios)

**SARSOP beats the best tuned rule in 22 of 24 scenarios and ties in 2; it never loses.**
- **Ties:** error wobble 0 (no extra error noise): +0.15 ± 0.15 and +0.14 ± 0.15. With clean error counts, a belief-threshold rule (B7) does as well.
- **Near-tie win:** drift 0 (no latency drift): +0.13 ± 0.05.
- **Largest margins:** heavy error wobble (s 0.64: +2.32 and +2.67; s 0.93: +3.31 and +3.20) and P(bad) 15% (+2.29 and +3.33).
- **IBM-sized drift (τ 0.34):** +1.58 ± 0.20.
- **Unconverged:** the two s = 0.93 scenarios hit the 300 s limit; they are evaluated anyway (D27).
- The best rule is SPRT in 18 scenarios, B7 belief threshold in 5, Flagger static in 1 (s = 0.93 at drift 0.0746).

## 3. Wrong model: prepared in one world, scored in another (28 worlds)

Worlds were defined from the fit before any run (`noise_fit.json`, D54): P(bad) ÷3 and ×2, drift 0 and 0.36 (the highest fit source), wobble 0 and 2s, plus iteration 3's unchanged worlds and the post-hoc "canary 5.3% slower" world (D37).

- **Pre-registered (26):** SARSOP beats the best rule in **24, ties in 2, loses none.**
  - Tie: stronger mild bugs than assumed (0.5% errors, +10% latency), drift 0.0373: +0.22 ± 0.22.
  - Tie: true healthy error rate 0.15% while monitoring assumes 0.1%, drift 0.0746: +0.39 ± 0.96. (In iteration 3 this world was a loss, −1.23 ± 1.18.)
- **Post-hoc "canary 5.3% slower for every release" (2):** a win at drift 0.0746 (+1.52 ± 0.20) and a tie at 0.0373 (−0.61 ± 0.78).
- **Where SARSOP is fragile (its regret: what it loses against SARSOP prepared in the true world):**
  - wrong healthy baseline: 4.2 (drift 0.0746) and 1.9 (0.0373); the best rule's regret there is 0.9 and 0.5;
  - canary steadily slower (post hoc): 3.4 at drift 0.0373;
  - planning as if error counts were clean when they are not: 2.4 and 0.7;
  - weaker mild bugs than assumed: 1.8 and 1.5;
  - IBM-sized drift: 1.8 at drift 0.0373.
- The pattern is iteration 3's: SARSOP gains most from an accurate model and loses most when the healthy baseline is wrong. Its lead is still large enough to survive every pre-registered world.

## 4. T1. Real false alarms on held-out Wikimedia weeks C and D

Each rule's per-window firing rate on healthy canary windows, real against simulated under the refitted model. Pre-registered criterion: "calibrated" = real/simulated within [1/3, 3].

| Window test | week C, 0.0373 | week C, 0.0746 | week D, 0.0373 | week D, 0.0746 |
|---|---|---|---|---|
| Fixed 9 labels, any flag (B1, Kayenta, SPRT, B7) | 38% vs 3.7% ✗ | 18% vs 3.7% ✗ | 49% vs 3.6% ✗ | 6.3% vs 3.5% ✓ |
| SARSOP tuned labels, any flag | 70% vs 45% ✓ | 61% vs 45% ✓ | 97% vs 42% ✓ | 91% vs 42% ✓ |
| — error channel | 18% vs 21% ✓ | 18% vs 21% ✓ | 17% vs 18% ✓ | 17% vs 18% ✓ |
| — latency channel | 64% vs 30% ✓ | 53% vs 30% ✓ | 97% vs 30% ✗ | 89% vs 30% ✗ (3.02) |
| SPRT one-window rollback | 0.9% vs 0.04% ✗ | 0.5% vs 0.3% ✓ | 1.2% vs 0.03% ✗ | 0.2% vs 0.09% ✓ |
| Static gates (Flagger, Argo, CodeDeploy, SLO) | 0–1.0% vs 0% | same | 0–0.3% vs 0% | same |

- **The error channel is calibrated in both weeks** (ratio 0.9).
- **The latency channel is not, and the cause is a steady offset, not wobble.** On healthy windows the canary was on average 6.0% (week C) and 7.7% (week D) slower than main, with little wobble around that (detrended SD 0.064 and 0.025). The model only has wobble around zero (τ), so a steady offset looks like evidence of a mild bug in almost every window. This is the iteration 3 finding again (week B, 5.3%, D37), now on two more weeks.
- **Consequence:** at drift 0.0373 the fixed labels fire 10–14 times as often as simulated; at 0.0746 (the "noisy" main) the gap shrinks to 1.8–4.9 times. Only the 2× main is close to calibrated on these weeks.
- The static gates almost never fire, as in simulation.
- Not pass/fail for the whole project: the wrong-model run (section 3) already scores SARSOP in a "canary 5.3% slower" world (a tie at 0.0373, a win at 0.0746).

## 5. T2. IBM incidents: no policy sees much, and SARSOP is no better than the best rule

**Setup.** IBM Cloud Console has no release canary, so each of its 7 data centres in turn plays the canary against the other six pooled, at a fixed 10% stage. Each policy watches 5-minute windows from 90 minutes before each of 25 labelled incidents to 30 minutes after its end (175 runs per policy). "Detected" = first rollback whose triggering window ended after the incident's start and by its end + 30 min; a rollback triggered by a window that ended by the start is a false alarm. Policies were tuned in simulation, never on IBM data. Data: `results/iter5/ibm_incidents_summary.csv`.

**Pre-specified comparison** (detected share at an equal or lower false-alarm rate):

| | drift 0.0373 | drift 0.0746 |
|---|---|---|
| SARSOP: runs detected | 6.9% | 7.4% |
| SARSOP: false alarms per 100 calm windows | 1.27 | 0.68 |
| Best rule with no more false alarms | Flagger static default: 7.4% detected, 0.46 false alarms | same |

- **A tie: SARSOP is not better than the best rule on IBM.** The best rule at an equal or lower false-alarm rate (Flagger's documented static gate) detects as many runs (7.4% against 6.9% and 7.4%).
- **Every policy detects little.** The most sensitive rules detect 15–22% of runs, but with 2–6 false alarms per 100 calm windows (a false alarm in 33–59% of runs). Any policy detects at least once in 69% of incident × data-centre pairs, and in all 25 incidents in some data centre.
- **Why so little (two likely reasons, not tested):** an incident that hits every data centre at once shows no difference between one data centre and the rest; and IBM's healthy noise is about 10 times the main drift (τ 0.34 against 0.037, section 0), so rules tuned for the quieter canary raise false alarms.
- **SARSOP is among the most conservative policies here**: at drift 0.0746 it has the fewest false alarms of any policy that detects anything, apart from Flagger's default gate and the SLO burn-rate rules.

**Post hoc (D55): starting at the incident's start.** With no calm windows before, a failure is present from the first window, as in the model. SARSOP detects 20% (drift 0.0373) and 12% (0.0746) of runs, with median delays of 43 and 29 minutes. The fail-count rule (B1) detects 56–59% (delay 24–27 minutes) and Kayenta's default 75% (13–17 minutes). Not pre-registered, so descriptive only. In the replay the health is fixed, so after calm windows SARSOP's belief is confident the release is healthy and it reacts slowly to a failure that starts later (D55). On the post-hoc windows that cannot be the cause; the likely reason is the 10-times-larger noise, which SARSOP's model attributes to chance.

## 6. T3. Firefox 151.0 replay (exploratory): crash counts cannot separate the bad release

**Setup.** Firefox 151.0 was held at 0% of users after release (a real bad release); 152.0–159.0 are the good comparison releases. With no public per-version usage, each hour since release compares a version's crash count with the median of the other versions at the same hour, at a fixed 25% stage. Each good version is replayed the same way against the others. Data: `results/iter5/firefox_replay.csv`.

| Policy (same at both drifts unless noted) | First flag on 151.0 (hour) | Good releases flagged (of 8) |
|---|---|---|
| SARSOP | never | 1 (152.0, hour 9–10) |
| SPRT (tuned) | 6 | 2 |
| B7 belief threshold (tuned) | 6 | 2 |
| B1 fail-count (tuned) | 4–5 | 2–4 |
| CodeDeploy, SLO burn rate, Kayenta default | 3 | 4–6 |
| Flagger and Argo static (tuned) | 11–16 | 8 |
| Flagger, Argo, B1 documented defaults | never | 0 |

- **No policy separates 151.0 from the good releases on crash counts.** In its first 24 hours 151.0 had 1.16 times the median count; two good releases had more (152.0: 1.80, 157.0: 1.62).
- **The likely reason is the one named in the pre-registration:** a held-back release reaches fewer users, so its crash *count* stays low even if its crash *rate* is high. Without usage numbers this test cannot be decided.
- **Descriptively:** the tuned SPRT and B7 flag 151.0 at hour 6 and 2 of 8 good releases; SARSOP flags no 151.0 and 1 good release. Exploratory, no pass/fail.

## 7. T4. GitLab: real canary alerts are false far more often than simulated rollbacks

**Real:** of 355 user-facing GitLab.com canary alerts (2019–2026), **27–67% were not caused by a change** (the range counts the unclear ones either way; yearly 17–38% to 48–84%). Source: `reports/data-search-2026-11-17-gitlab.md`.

**Simulated:** the share of rollbacks that hit healthy releases, at the main scenarios.

| Policy | drift 0.0373 | drift 0.0746 |
|---|---|---|
| SARSOP | 1.8% | 0% |
| SPRT (tuned) | 5.4% | 5.6% |
| B7 belief threshold (tuned) | 13% | 15% |
| Flagger static (tuned) | 21% | 21% |
| CodeDeploy alarm, SLO burn rate (tuned) | 61–62% | 61–62% |
| SPRT default, Kayenta default | 49%, 83% | 64%, 82% |

- **The simulated tuned policies raise far fewer false alarms than GitLab's real canary alerts.** Only loose rules that roll back 4–18% of healthy releases reach GitLab's share.
- This agrees with T1: real healthy canaries look less healthy than the model says (steady offsets, and noise from causes other than the release). Not like for like: a GitLab alert does not always mean a rollback, and GitLab's share of bad deployments is unknown. No pass/fail.

## 8. Prices: SARSOP wins at every price (18 of 18)

Each price varied one at a time around both mains, everything re-solved and re-tuned (as in iteration 4). Data: `results/iter5/costs_*`.

| Price (main value) | Values tried | drift 0.0373 | drift 0.0746 |
|---|---|---|---|
| main prices | — | +1.43 ± 0.21 | +1.69 ± 0.20 |
| False rollback cost (0.03) | 0.01 / 0.1 | +1.43 ± 0.20 / +1.45 ± 0.26 | +1.69 ± 0.19 / +1.73 ± 0.24 |
| Value of shipping a healthy release (0.25) | 0.05 / 1 | +0.95 ± 0.14 / +3.34 ± 0.64 | +1.15 ± 0.13 / +3.41 ± 0.63 |
| Mild bug reaching 100%, × a critical bug (1) | 0.1 / 3 | +0.37 ± 0.14 / +2.17 ± 0.32 | +0.33 ± 0.10 / +2.88 ± 0.32 |
| Time cost per 5-minute window (0.001) | 0 / 0.005 | +1.03 ± 0.21 / +2.45 ± 0.29 | +1.32 ± 0.20 / +2.39 ± 0.31 |

- **Same pattern as iteration 4, at about half the size.** The false-rollback price barely matters; the margin grows when shipping is worth more or waiting costs more.
- **Smallest margin: cheap mild bugs** (+0.33 to +0.37). The best rule (B7 belief threshold) then ships 52–62% of mild bugs, SARSOP 4–8%, and both are equally fast.
- **Solver checks:** all 18 converged (gap ≤ 0.05%); 11 carry the near-tie "non-monotone" flag (D21).

## 9. Speed vs harm (Pareto): still no rule setting is both faster and less harmful

Same design as iteration 4: every rule setting over its whole tuning grid (450 per drift, 8 families), the 7 documented defaults, and SARSOP re-solved at 15 weights on harm (0.25 to 8). Speed = minutes until a healthy release ships, a wrong rollback counting as a retry (D49); harm in outage-minutes per 100 releases (D48). Data: `results/iter5/pareto_points.csv`; figure `figures/paper/iter5/pareto`.

- **No rule setting is both faster and less harmful than any SARSOP point**, at either drift.
- **SARSOP's curve is short:** 25–27 minutes at 4.5–4.7 outage-min (drift 0.0373); 26–29 minutes at 4.5–4.8 (0.0746). The silent-bug floor is 4.4, so there is little harm left to trade for speed.
- **The closest rule** is a very trigger-happy belief threshold (B7, θ 0.1): about as fast (26 minutes) and only slightly more harmful (4.96 and 4.84). It gets there by rolling back 7% of healthy releases (SARSOP: 0–0.1%) and still ships 9–11% of mild bugs (SARSOP: 2%).
- **The best tuned rule at the main prices (SPRT)** needs 33 minutes for 4.9–5.3 outage-min.
- **Harm differences are now small** (tenths of an outage-minute per 100 releases): with 5% bad releases most of SARSOP's advantage is speed and fewer wrong rollbacks, not harm.

## 10. Robustness: iteration 3–4 results at P(bad) 15%

The old results (`results/iter3/`, `results/iter4/`) stay as a robustness check (D54): SARSOP won both mains (+3.00 ± 0.39 and +3.67 ± 0.38), 26 of 28 wrong-model worlds and all 18 prices. Under the new noise the P(bad) 15% sweep point gives +2.29 ± 0.43 and +3.33 ± 0.38, close to the old values.

## Caveats

- **Real-data intervals treat windows as independent**; neighbouring windows are correlated, so those intervals are too narrow.
- **Wikimedia's canary is a release canary but its windows are assumed healthy** apart from the incident rule (no labelled bad release falls in 2026).
- **IBM and IPFS are not release canaries**; they only set ranges.
- **T2's replay keeps health fixed** (`canary.replay`): after calm windows a belief policy is slow to react to a failure that starts later (D55). The post-hoc variant from the incident's start removes that effect; SARSOP still detects less than the simpler rules there.
- **The steady latency offset (T1) is a known gap since iteration 3 (D37).** The wrong-model run scores SARSOP in a "canary 5.3% slower" world (a tie at drift 0.0373, a win at 0.0746); a model term for a per-release offset is a candidate for future work, not part of iteration 5.
