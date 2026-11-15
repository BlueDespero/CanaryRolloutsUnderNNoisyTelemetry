# Iteration 4 findings (15 Nov 2026, in progress)

**Question:** does SARSOP's lead depend on the prices we chose, and is SARSOP better than the rules or only tuned to a different taste? (Plan: `docs/plans/iteration-4.md`.)

**Numbers:** `results/iter4/tables.md` (section 5 for prices), built by `scripts/iter3_tables.py --dir results/iter4`. Figures: `figures/paper/`, built by `scripts/make_figures.py`.

**Units:**
- **Margin:** SARSOP's score minus the best tuned rule's, converted to outage-equivalent minutes per 100 releases (1 score unit = a critical bug reaching every user = 2.94 full-outage minutes, D9). The score includes the prices being varied, so a margin also counts engineer time, waiting and the value of shipping.
- **Harm** (D48): what users actually suffered, in full-outage minutes per 100 releases, counted from the rollout start. It does not depend on the prices, except that the mild-bug price sets how many minutes a mild bug at 100% counts for.
- "±" is a 95% paired interval: every policy sees the same simulated telemetry.

## 0. Wider label search (D43)

See `results/iter4/d43_findings.md`. A wider search adds nothing and is less robust, so the headline keeps iteration 3's protocol (D47).

## 1. Prices (plan step 2): SARSOP wins at every price

Each price was varied one at a time around both main scenarios: drift 0.05 (measured) and 0.10 (noisy). That gives 18 scenarios. At each price SARSOP was re-solved, its labels re-tuned, and every rule re-tuned, because the price changes what "best" means.

**SARSOP beats the best tuned rule in all 18** (figure `cost_margins`).

| Price (main value) | Values tried | SARSOP's margin, drift 0.05 | drift 0.10 |
|---|---|---|---|
| main prices | — | +3.00 ± 0.39 | +3.67 ± 0.38 |
| False rollback cost (0.03) | 0.01 / 0.1 | +3.01 ± 0.38 / +3.07 ± 0.41 | +3.64 ± 0.36 / +3.72 ± 0.46 |
| Value of shipping a healthy release (0.25) | 0.05 / 1 | +1.80 ± 0.56 / +4.79 ± 0.65 | +1.65 ± 0.55 / +5.22 ± 0.67 |
| Mild bug reaching 100%, × a critical bug (1) | 0.1 / 3 | +0.85 ± 0.14 / +3.82 ± 0.57 | +0.52 ± 0.27 / +3.07 ± 0.60 |
| Time cost per 5-minute window (0.001) | 0 / 0.005 | +2.62 ± 0.39 / +4.45 ± 0.44 | +2.54 ± 0.37 / +5.04 ± 0.94 |

**What moves the margin:**
- **The false rollback price barely matters.** Both SARSOP and the best rule roll back under 1% of healthy releases, so the price rarely applies.
- **Smallest margin: mild bugs that barely matter** (+0.52 and +0.85). If a 5% slowdown reaching everyone costs a tenth of an outage, shipping mild bugs is almost free. A simple rule then does nearly as well. The best rule (belief threshold, B7) ships 43–46% of mild bugs; SARSOP ships 4% (drift 0.05) and 14% (drift 0.10).
- **Valuing speed raises the margin.** It grows when shipping is worth more (+4.79, +5.22) or waiting costs more (+4.45, +5.04). SARSOP's lead is largely speed: at the main prices it ships a healthy release in 27–28 minutes, against 33 (SPRT) and 44 (Flagger static).
- **Shipping barely valued (0.05):** the best rule is SLO burn rate. It rolls back 34% of healthy releases and causes less harm: 9.0 against SARSOP's 13.3 outage-min per 100 releases. Its false alarms also catch silent bugs by luck. SARSOP still wins on the score (+1.65 to +1.80), because those rollbacks cost engineer time. The two SARSOP solves here hit the 300 s limit with a gap under 0.06%.

**Harm alone is not where SARSOP wins at drift 0.10.** At the main prices, SARSOP's harm is 13.7 outage-min per 100 releases, against 13.5 for the best rule (Flagger static). That rule is slower (44 against 28 minutes) and rolls back more healthy releases (0.9% against 0.0%), and those costs give SARSOP its margin. At drift 0.05 SARSOP has less harm (13.7 against 15.7 for SPRT), because SPRT ships 10.5% of mild bugs. The Pareto plot (section 2) separates speed from harm.

**Harm has a floor near 13 outage-min per 100 releases for every policy.** It comes from silent bugs: 4.5% of releases (30% of the 15% bad ones) that no policy can see. Each one that reaches everyone costs about 2.94 minutes.

**Solver checks:**
- 16 of the 18 solves converged.
- The two unconverged solves are at shipping value 0.05 (see above).
- Four carry the near-tie "non-monotone" flag accepted in D21. The flag means that along one line of beliefs SARSOP switches action 3–4 times where theory expects at most 2, at points where two actions are worth almost the same.

## 2. Pareto plot (plan step 3)

Running; this section follows when `results/iter4/pareto_points.csv` is complete.
