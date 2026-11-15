# Plan: Iteration 4, trade-offs and paper figures (draft for approval, 14 Nov 2026)

**Status: approved by the user on 15 Nov 2026 (D48), with these details:**
- **Harm:** counted from the rollout start, in outage-minutes (step 1).
- **Prices:** the cost sweep ranges as proposed (step 2).
- **Pareto plot:** y = outage-minutes of harm per 100 releases; SARSOP's curve re-solved with a weight on *all* harm (step 3).
- **Figures script:** written now; its final run is on the `paper-freeze` tag (step 4).
- **Wikimedia hosts:** the three hosts are allowed for the bad-release search.
- **Labels:** iteration 3's alphabet protocol (D47).

The D43 rerun (step 0) is done: `results/iter4/d43_findings.md`.

Branch `iter-4`. Code freeze Sun 29 Nov; the paper (30 Nov – 4 Dec) is written by the student. Technical terms are explained where they first appear; the glossary is `docs/glossary.html`.

## Why this iteration

Iteration 3 showed that SARSOP's lead is real and robust:
- it wins all 22 scenarios;
- it wins 26 of 28 misspecified worlds;
- its lead survives tuning the rules on the test episodes themselves.

Three things the paper still needs are missing.

1. **The lead may depend on our prices.** Every result uses one set of costs:
   - a false rollback costs 0.03;
   - shipping a healthy release earns 0.25;
   - a mild bug reaching everyone costs as much as a critical one;
   - each 5-minute window costs 0.001.

   Only the in-flight cost has been varied. A reader will ask: "if I value speed more, or mild bugs less, does SARSOP still win?"
2. **One number hides the trade-off.** Every rule can be made safer by making it slower, and SARSOP too. The rubric and the project plan ask for a **Pareto plot** (each policy setting drawn as a point of speed against harm; the frontier is the set of points where you cannot get faster without causing more harm). It shows whether SARSOP sits on a better frontier or just at a different point on the same one. This follows the textbook (Algorithms for Decision Making, Example 14.5).
3. **The figures are scattered.** Every paper figure must come from one script, run on frozen code, so the paper can be reproduced.

## Steps

**0. Finish the wider alphabet rerun (D43; already running).**
- Commit `results/iter4/sweep_*`, `misspec_*` and the real-data check with all four Wikimedia weeks.
- Update the tables and findings.
- Report whether looser "slight" lines help, next to their real-data false-alarm rates.
- *Effort:* the run is 5–7 hours in the background; about 1 hour of review.

**1. Measure harm in outage-minutes per release.**
- *What:* each simulated episode also records the harm users suffered (excess error rate × traffic share × minutes, the same formula as the reward). Tables then show "outage-minutes per bad release" directly, not only the overall score.
- *Why:* the iteration 3 plan's measurable-units table promised it, and the Pareto plot needs it on one axis.
- *Effort:* small: a field on the episode record and tests. No rerun: the evaluation re-simulates from cached solutions.

**2. Cost sensitivity sweeps.**
- *What:* vary one price at a time around both main scenarios (drift 0.05 and 0.10). SARSOP is re-solved for each price, and the rules re-tuned for each, because the price changes what "best" means. Proposed values:
  - **false rollback cost:** 0.01 and 0.1 (main 0.03). A false rollback wastes engineer time and delays a good release; a tenfold range covers cheap and expensive teams.
  - **value of shipping a healthy release:** 0.05 and 1.0 (main 0.25). No source pins it (staff question 13); this range covers "shipping barely matters" to "shipping matters as much as avoiding an outage".
  - **mild bug at 100%, relative to a critical bug:** 0.1 and 3 (main 1). Some teams barely care about a 5% slowdown; others treat any user-visible regression as severe.
  - **time cost per window:** 0 and 0.005 (main 0.001). It sets how much waiting itself hurts.
- *Why:* the headline must not hinge on prices we chose. If SARSOP's lead vanishes at some price, that is a finding to report (D6).
- *Effort:* 16 new scenarios, each with 7 SARSOP solves. About 3–4 hours in the background on 4 CPUs, plus 1 hour of review.

**3. The Pareto plot (speed vs harm).**
- *Axes:*
  - x: minutes to ship a healthy release;
  - y: outage-minutes of harm per 100 releases (from step 1).
- *Points:*
  - every rule family over its whole tuning grid, evaluated on the evaluation episodes (one point per setting; the family's frontier as a line);
  - SARSOP solved for a range of weights on harm, e.g. the mild-bug cost ratio from 0.1 to 3, giving SARSOP's own frontier;
  - the documented defaults marked separately.
- *Both drift values* side by side.
- *Why:* it answers "is SARSOP better, or just tuned to a different taste?" without picking one price.
- *Effort:* moderate. Evaluating every rule setting on the evaluation episodes is the slow part: about 1,000 settings × 4 health states × 1,500 episodes, an estimated 1–2 hours on 4 CPUs. SARSOP needs about 8 extra solves per drift value.

**4. All figures from one script (`scripts/make_figures.py`).** Colour-blind-safe and readable in black-and-white print:
- **SARSOP policy maps:** one ternary plot per stage (a triangle whose corners are healthy, mild bug and critical bug, coloured by the action SARSOP takes at each belief);
- **the Pareto plot** (step 3);
- **the sweep:** SARSOP's margin over the best tuned rule per scenario, with intervals, in outage-minutes per 100 releases;
- **misspecification:** each side's regret per test world, with post-hoc worlds marked;
- **real data:** per-window false-alarm rate, real vs simulated, per rule;
- **information per window** (mutual information, how much one window tells you about the release's health, in bits) by stage, for the fixed and tuned label sets;
- **belief traces:** how SARSOP's estimate of "bad" evolves on mild-bug releases.

*Why:* reproducibility and the rubric's "clarity of graphs" line (10 points). *Effort:* about half a day; no new simulation.

**5. Freeze on 29 Nov.** Tag the commit `paper-freeze`, run `/code-review`, merge `iter-4` into `master`, and export the transcript (`/export`) for the AI-use disclosure.

## Not planned, and why

- **An online solver on raw numbers** (POMCPOW; the plan's stretch goal). The tuned labels closed the gap that motivated it (D35). It would take days, and the student's time goes to Project 3 and the paper. Revisit only if staff ask (staff question 5).
- **Real bad-release windows** (D44). The hosts holding deploy and revert times (sal.toolforge.org, phabricator.wikimedia.org, wikitech.wikimedia.org) are not on this environment's allowlist. If the user allows them, a small agent can find exact times and query Grafana. That is a short, optional add-on, and it would give the paper its only real test on bad releases.
- **Modelling a persistent canary offset** inside the POMDP (staff question 21). Wait for staff feedback.

## Questions for the user before approval

1. **Cost sweep values (step 2):** are the four ranges reasonable, or should a price be added or dropped?
2. **Pareto axes (step 3):** "minutes to ship" vs "outage-minutes per 100 releases" is my proposal. An alternative y-axis is "% of mild bugs shipped".
3. **Bad-release windows:** allow the three Wikimedia hosts so that check can run?

## How we'll know it worked

- All tests pass, including new ones for the harm measure.
- `results/iter4/` holds the cost sweep, the Pareto data and the D43 rerun.
- `scripts/make_figures.py` regenerates every paper figure from committed results in one command.
- The findings report SARSOP's margin in outage-minutes for every price, and say plainly where (if anywhere) a rule matches it.
