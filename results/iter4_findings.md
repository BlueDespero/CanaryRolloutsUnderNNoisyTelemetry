# Iteration 4 findings (15 Nov 2026)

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

## 2. Speed vs harm (plan step 3): is SARSOP better, or just tuned to a different taste?

**What was run:**
- For both main scenarios, every rule setting over its whole tuning grid: 450 per drift, from 8 families.
- The 7 documented tool defaults.
- SARSOP re-solved at 15 weights on harm, from 0.25 to 8; weight 1 is the main model.

Each point is two numbers, measured on the same 1,500 evaluation releases per health state:
- **speed:** minutes until a healthy release ships, a wrong rollback counting as a retry (D49);
- **harm:** outage-minutes per 100 releases (D48).

Data: `results/iter4/pareto_points.csv`. Figure: `figures/paper/pareto`. Lower-left is better.

**1. No rule setting is both faster and less harmful than any SARSOP point.** SARSOP's curve runs from 26 to 31 minutes, at 14.2 down to 11.9 outage-minutes.
- **Industry rules:** within SARSOP's speed range (31 minutes or less), the best industry setting causes 36 outage-minutes, because it ships almost every mild bug. The first one under 17 needs 31.5 minutes (B1 fail-count rule, 16.8), against SARSOP's 13.4–14.0 at the same or better speed.
- **The best tuned rules at the main prices are slower and no less harmful:**
  - drift 0.05: SPRT, 33 minutes and 15.7 outage-minutes, against SARSOP's 27 and 13.7;
  - drift 0.10: Flagger static, 44 minutes and 13.5, against SARSOP's 28 and 13.7.

**2. One rule touches SARSOP's curve at one point.** It is the belief-threshold rule (B7, θ = 0.2), which rolls back when our own Bayes estimate of "bad" passes 20%. It is our baseline, not an industry tool, and it uses the POMDP's belief.
- **Drift 0.05:** 27.3 minutes and 13.7, the same as SARSOP at weight 1. B7 wrongly rolls back 12.3% of healthy releases; SARSOP 0.1%.
- **Drift 0.10:** B7 is 1.0 outage-minute worse at about the same speed: 26.6 minutes and 14.9, against SARSOP's 27.1 and 13.9.

So most of the lead over industry rules comes from **using the belief at all**. SARSOP's planning (when to hold, when to step up) adds the rest: fewer wrong rollbacks, and a lower curve at drift 0.10. This matches the iteration 3 table, where B7 was often the second-best policy.

**3. The tool defaults are far from the frontier.**
- Flagger, Argo, CodeDeploy, SLO burn rate and B1 at their documented settings ship 95–100% of mild bugs: 35–42 outage-minutes per 100 releases, at 30 minutes.
- Kayenta's default (35 minutes, 12.0) gets low harm by rolling back 19% of healthy releases.
- SPRT's default takes 79 minutes for 13.4.

**4. Below the silent-bug line, harm falls only through blind rollbacks (D50).**
- **The floor:** silent bugs are 4.5% of releases and look healthy. Each that ships costs about 2.94 minutes, which puts a floor of about 13.2 outage-minutes on any policy that ships every healthy-looking release.
- **How the rules go lower:** by rolling back 19–99% of healthy releases. Their false alarms also stop some silent bugs by luck.
- **What SARSOP does instead:** its model knows the silent bugs are invisible, so raising the harm weight switches it straight from "catch visible bugs" (weight 5: 11.9 outage-minutes, 10.6% healthy rolled back) to "roll back every release" (weight 5.25 at drift 0.05, weight 5 at drift 0.10).
- **Why the region is an artifact:** it comes from the accounting. A rolled-back healthy release is retried on the speed axis, but a rolled-back silent bug is never retried on the harm axis. In practice it would be retried and ship.
- **The coin-flip comparison:** SARSOP plus a blind coin flip that rolls back a release at the start with probability q (dotted line) beats every rule setting there. At drift 0.05 and about 35 minutes it causes 5.2 outage-minutes, against 10.6 for the best rule.

**5. Solver notes:**
- Weights 3–4.75 hit the 300 s limit (gaps under 0.1%). They are evaluated anyway, as in D27.
- At drift 0.10, weight 4.5 timed out and tuned to a different alphabet (0.1 alone). Its point (37.6 minutes, 13.1) is beaten by SARSOP's own neighbouring weights and is drawn hollow.

## 3. Figures

`scripts/make_figures.py` builds all paper figures from committed results (`figures/paper/`):
- sweep margins;
- misspecification regret;
- price margins;
- the Pareto plot;
- real vs simulated false alarms;
- information per window;
- SARSOP's policy maps;
- belief traces (healthy vs mild-bug releases, per drift).

The policy maps and belief traces re-solve the main scenarios through the cache. The script warns if that solve differs from the headline's; today it matches. PDFs carry no timestamp, so a rerun changes only figures whose content changed.
