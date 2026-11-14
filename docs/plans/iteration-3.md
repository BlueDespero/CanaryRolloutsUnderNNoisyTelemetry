# Plan: Iteration 3, checking whether our result is real (14–22 Nov 2026)

Technical terms are explained briefly where they first appear. The **Glossary** at the end collects them, and step 0 publishes it as a standalone page.

## Why this iteration

**Where we are.** Our simulator now behaves like the public data:
- some bad releases are invisible to monitoring;
- metrics wobble from window to window;
- error counts are burstier than pure chance would produce.

In that simulator, the policy computed by SARSOP (the POMDP solver we use) gets a better overall score than every rule it was compared with, in all 10 scenarios we could evaluate. Against the best *tuned* industry rule the margin is 2–8%; against the rules as documented by the tools it is about +0.07 to +0.09 in the main scenario, roughly half of SARSOP's score. (`results/iter2_findings.md`.)

**Why that is not yet convincing.** Five weaknesses could make the result an artifact:

1. **SARSOP is tested in the same simulated world it was computed for.** It "knows" the true odds and noise levels. Real deployments never match a model exactly, so we must test it in worlds that differ from its assumptions. This is the overfitting concern you raised.
2. **The industry rules may not be tuned well enough.** The best tuned rule chose the most extreme setting we offered it (e.g. "fail the window if success < 99.9%", our strictest option). It might do better with even stricter settings we never tried.
3. **One standard comparison is missing:** SPRT, the sequential probability ratio test. It is the textbook optimal way to decide between "healthy" and "bad" from a stream of evidence, and a reviewer who knows POMDPs will ask for it.
4. **Three scenarios have no results.** In them, SARSOP did not prove that its policy was within 0.1% of optimal before its time limit, and the pipeline then skipped evaluating them entirely.
5. **No real data has been fed through any rule yet.** So far real data was only used to set simulator parameters.

**Your decisions (13 Nov):**
- the test worlds stay data-backed, with no "fault appears after a delay";
- real data is used for a window-by-window false-alarm check;
- the paper leads with the main in-flight cost and shows the full sensitivity range beside it.

## New finding: real canary data is available (answers "do we have enough data?")

**What we have now.**
- **RCAEval (injected faults):** how real bugs look.
- **Zenodo (healthy minutes) and NASA (error counts):** how noisy real metrics are.
- **Wikimedia train-stats:** how late real problems are found.
- **The gap:** none of it is a *canary compared side by side with the old version*, the exact signal a canary system watches. Our realism report lists this as the biggest open question: if the canary and the old version wobble together, comparing them cancels the wobble, and our simulator would then be too pessimistic.

**What I checked today (read-only requests).**

| Source | Status | Useful? |
|---|---|---|
| **Wikimedia's public Grafana** (`grafana.wikimedia.org`, the production monitoring of Wikipedia) | Anonymous read access works. Its metrics store (Thanos, a long-term Prometheus store) answers queries. Metrics carry `release="canary"` vs `release="main"` labels for **MediaWiki web and API traffic** (`mw-web`, `mw-api-ext`, `mw-api-int`, …). These include request counts by response class (`envoy_http_downstream_rq_xx`) and latency histograms (`envoy_http_downstream_rq_time_bucket`) | **Yes, very.** This is real production canary-vs-main telemetry, and real deployments happen several times a week. It can calibrate the noise of the canary-vs-main *difference*, and test every rule's false alarms on real canary windows. We already have Wikimedia's release-blocker records to label bad releases |
| GitLab.com monitoring | **No longer public.** The old public mirror `dashboards.gitlab.com` has no DNS address any more. GitLab's handbook says its metrics store "requires a @gitlab.com email address" and is "separated from the public for compliance, security and availability reasons" | The metrics, no. The one public piece, its production incident tracker (`gitlab.com/gitlab-com/gl-infra/production`), records incidents caused by deployments, which could help estimate how often releases are bad. Optional; only if time allows |
| OpenStreetMap Grafana (`prometheus.openstreetmap.org`), Wikimedia Cloud Grafana (`grafana.wmcloud.org`) | Public and reachable | **Not for canaries.** Real infrastructure metrics, but no canary-vs-main split. Only useful as more "healthy noise" if needed |
| Prometheus demo (`prometheus.demo.prometheus.io`) and PromLabs demo (`demo.promlabs.com`) | Reachable | **No.** Their services generate artificial traffic |
| Fedora, KDE, Debian monitoring | Not reachable or not public | No |
| Prometheus servers accidentally left open on the internet | — | **We should not use these.** Their owners never agreed to publish the data. Only intentionally public sources |

**Conclusion:** Wikimedia is the only public source of real canary-vs-main production telemetry I could find. The project's earlier data research found no public canary dataset either. Step 5 starts with a feasibility check, because it carries the most weight.

**How we query Wikimedia politely:**
- low request rates;
- the downsampled data source (5-minute resolution);
- results cached locally under `data/` (gitignored), so each query runs once;
- a User-Agent that names the project but carries no personal details. Wikimedia's policy asks for a contact address; I will ask you whether to add one.

## Changes to earlier plans and documents, and why

| Document | Change |
|---|---|
| **Proposal** (submitted, not edited) | Differences are reported in the status update and the paper, each justified in a new decisions log (step 0): <br>• **A 4th health state, "silent":** a bad release that does not change the monitored metrics at all. In RCAEval, 21 of 30 real code-level bugs looked like this, and incident studies find 14–45% of incidents are missed by monitoring. Without it, every simulated bug was visible, every rule caught every bug, and the problem was unrealistically easy (iteration 1). See "Why keep a state we can never tell apart from healthy?" below. <br>• **Binomial error counts with a per-window wobble in the error rate**, instead of the proposal's Poisson. Binomial is the exact count of failures among n requests, and Poisson is its approximation for rare errors, so they agree at 0.1% but Binomial stays correct at a 5% critical-bug error rate. The wobble is there because real error counts vary 2–4× more than either distribution predicts (NASA 4.3×, Zenodo ≈2×). <br>• **"Objectives: speed, safety, resilience"** becomes a Pareto sweep in iteration 4 (see Glossary). <br>• **"Outperform static thresholds":** met by a wide margin against tool defaults and modestly against tuned rules. Step 6 states this in measurable units |
| `reports/Canary rollout POMDP project plan.md` | Add a dated note rather than rewriting. **Dropped:** <br>• AR(1) noise, because the data shows windows are almost independent (correlation 0.12); <br>• delayed-onset faults, because there is no data support (your decision); <br>• a hand-written exact-solver bound, because FIB plus SARSOP's own guarantee already bracket the optimum. <br>**Kept:** SPRT, robustness tests, the Pareto plot and the information-per-window figure |
| `reports/Canary POMDP parameters and risks.md` | Dated note: the iteration 2 values (silent share, drift, error-rate wobble, in-flight cost) replace the table's, with sources |
| `docs/staff-questions.md` | <br>• Entry 15: correct the "0.98 autocorrelation" claim (the data says 0.12). <br>• Entry 14: there are now 4 health states. <br>• Entry 2: delayed onset is dropped. <br>• Entry 3 (is synthetic evaluation acceptable?): add the Wikimedia canary data as a possible real-data check |
| `CLAUDE.md` | Current state, the new commands, and a pointer to the glossary |

## Why keep a state we can never tell apart from healthy?

**Can we learn to recognise silent releases?** Not from these metrics: that is what "silent" means. After any number of windows, the odds of silent vs healthy stay exactly where they started, at 0.045 : 0.85 in the main scenario.

**Why it still matters:**
1. **It changes what a quiet window is worth.** Without silent faults, a run of clean windows drives P(bad) towards 0. With them, P(bad) can never fall below the silent share (about 5% here), so the planner knows "quiet" is not proof of health. That is the realistic position of a release engineer.
2. **It changes the stakes.** A silent bug still harms users (through paths the metrics don't cover). Rolling out has a built-in risk that no amount of watching removes, and that shifts the balance between speed and caution.
3. **It keeps the evaluation honest.** In the simulator each test release really is healthy *or* silent, with different outcomes. "Bad releases that reach 100%" then includes those no metric-based rule could have caught, which is the true picture.

**An honest technical note for the paper:** because silent and healthy look identical and behave identically, a 3-state model in which "looks healthy" carries the average reward of the two would make exactly the same decisions. The separate state is for clarity and for reporting, not extra decision power.

**A possible data-backed extension (not planned, your call):** in reality, silent bugs are eventually found by people. Wikimedia's blockers arrived a median 17.7 hours after exposure. A small per-window chance that a human reports a silent bug would make silent and healthy slowly distinguishable, and would give waiting ("baking") some value. At 17.7 hours the chance is about 0.3% per 5-minute window, roughly 2% over a 30-minute rollout. The effect is small, so I'd log it in the decisions file and staff questions rather than build it now.

## Steps (branch `iter-3`; small commits, tests passing after each)

**0. Close iteration 2, publish the glossary, write the decisions log.**
- **Close iteration 2:** run `/code-review` on the iteration 2 branch (speed-ups, results, findings), fix what it finds, then merge into `master`.
- **Glossary:** a short page explaining every term in this plan, in plain language. Its source is kept in the repo (`docs/glossary.html`) and published as an artifact, with one line on each term's role in *this* project.
- **Decisions log:** `docs/decisions.md`, one entry per modelling choice, giving the choice, the alternatives, the reason, the evidence and the date. It starts with:
  - the silent state;
  - Binomial with a per-window wobble vs Poisson;
  - no delayed onset;
  - the in-flight cost;
  - the 9 observation symbols;
  - SARSOP as the solver;
  - evaluating on raw telemetry.

  The paper's "modelling choices" section will be written from it.
- Then the document updates in the table above.

**1. Find out why SARSOP didn't converge, then evaluate its policy anyway.**
- **How SARSOP reports quality:** besides its policy, it gives two numbers: a score the policy is *guaranteed* to reach (lower bound), and a score *no policy* can beat (upper bound). We required these to be within 0.1% of each other before evaluating.
- **What went wrong:** in 3 scenarios it ran out of time first. The gaps were 3.7%, 2.6% and 0.104%, and the pipeline then threw the scenario away.
- **Is it just runtime?** Probably, but we'll check rather than assume.
  - **The 0.104% case** is a bookkeeping issue. SARSOP stops at an *absolute* accuracy of 0.0001, and the score there is small (0.09), so the *relative* gap lands just over 0.1%. A finer accuracy target fixes it in seconds.
  - **The two bursty-error cases (3.7% and 2.6%)** are slow, not stuck. The upper bound started near 0.20 and had come down to 0.125 after 30 minutes. The open question is which bound is lagging. If the guaranteed score (lower bound) stopped improving early and only the ceiling is still coming down, the policy is already essentially optimal and only the *proof* is slow.
  - **How we'll tell:** one long run (up to 3 hours, in the background) that records both bounds over time from SARSOP's progress output. In parallel, a simulation check that the policy's actual score matches its guaranteed score.
- **Why evaluating anyway is fair:** the policy it produced is still a working policy, just possibly slightly worse than the best possible. Any shortfall can only make SARSOP look *worse*, so a win would still be a real win.
- **The change:** evaluate it anyway, and report the gap next to the result. For the scenario that missed by a hair (0.104%), retry with a finer accuracy target.
- **Then:** rerun the 3 missing scenarios.

**2. Make sure the industry rules get a fair chance.**
- **Both versions stay in every table and every headline number:** the rules with the settings their tools document (what companies actually run) and the tuned versions. The paper reports SARSOP's margin over each. Wider tuning changes only the tuned rows. That the best tuned rule sat at the edge of the range we offered gets written up as a finding: "industry gates need much stricter settings than their documentation suggests to compete".
- **Wider tuning ranges:**
  - strict-success thresholds 99.95% and 99.99%;
  - up to 20 failed checks before rollback;
  - a 1.25× latency limit;
  - belief thresholds from 2% to 95%.
- **Edge check:** a new check flags any rule whose best setting is still at the edge of its range, which means the range should grow again.
- **"Oracle" tuning:** a deliberately unfair-to-SARSOP check. Each rule is tuned directly on the test episodes with 1,500 episodes per health state, instead of on separate tuning episodes. If SARSOP still wins, weak tuning does not explain its lead. We report both numbers.
- **Then:** rerun the main scenario. If the lead disappears, that becomes the headline.

**3. Add the SPRT rule (labelled B6 in the plan's baseline list).**
- **How it works:** at each stage it adds up, window by window, how much more likely the evidence is under "bad" than under "healthy" (a running log-likelihood ratio).
  - The total crosses an upper limit → roll back.
  - It crosses a lower limit → move to the next stage and start counting again.
  - Otherwise → wait another window.
- **Limits:** the textbook defaults (5% false-alarm rate, 20% miss rate) are reported, plus a tuned version. Tests check the limits, the restart after progressing, and the behaviour on clear-cut evidence.
- **Why it matters:** within one stage, SPRT is already optimal. SARSOP can only beat it by planning *across* stages, for example knowing that moving to a bigger stage gives stronger evidence, or by distinguishing more than two kinds of release. If SARSOP ties SPRT, that is important to know.

**4. Test SARSOP in worlds that differ from its assumptions.**
- **The setup:** SARSOP and every tuned rule are prepared with the *assumed* (main-scenario) world, then all are evaluated in a *different* true world, so both sides are equally wrong. For reference we also report the "if you had known the truth" versions: SARSOP re-solved for the true world, and the rules re-tuned for it. The difference shows how much each method loses from wrong assumptions.
- **The simulator change:** the true world produces the raw metrics and the scores; the assumed world defines the monitoring thresholds and the policies' beliefs. A test checks that identical worlds reproduce today's numbers exactly.
- **Each test world changes one thing:**
  - the share of bad releases: 5% or 30% instead of 15%;
  - the share of invisible bad releases: 0% or 60% instead of 30%;
  - how strongly a regression shows up: its error rate rises to 0.2% or 0.5% instead of 0.3% (healthy is 0.1%), and its latency rises 2.5% or 10% instead of 5%;
  - a milder critical bug: 2% errors instead of 5%;
  - metric wobble (drift): none or 0.18 instead of 0.10;
  - error-rate wobble: none or double;
  - a healthy error rate of 0.15% when the monitoring assumes 0.1% (a wrong baseline, a common real failure);
  - and the reverse case: a SARSOP that *ignores* wobble (plans as if metrics were clean) while the world is noisy.
- **Fixing the list in advance:** the list is committed *before* the first run, so the git history proves the scenarios were not chosen after seeing results.

**5. False alarms on real data, window by window.**
- **Wikimedia canary vs main:**
  - First a feasibility check: how far back the data goes, query cost, and whether deployment times can be matched to the data.
  - Then, for weeks without a reported blocker, build 5-minute windows of the canary's request count, error count and latency *relative to main*.
  - Measure:
    - how much the canary-vs-main difference wobbles, which is the drift parameter, now measured instead of assumed;
    - how bursty the canary errors are;
    - how often each rule's window test fires on these presumably healthy windows.
- **Zenodo and NASA:** the same per-window false-alarm count, as a second source.
- **What we look for:** any rule whose real false-alarm rate is far from its simulated one, which is a realism failure we report whichever rule it hurts. If the measured drift differs from our assumed 0.10, the iteration 2 sweep already tells us what that does to the result.
- **Possible follow-up:** whole-rollout replay on real canary windows, which no longer needs splicing because the series are continuous. I'll propose it only if the feasibility check works out.

**6. Write up the findings in measurable terms.** `results/iter3_findings.md` reports SARSOP vs each rule (documented defaults *and* tuned) in units an engineer can use:

| Measure | Unit |
|---|---|
| Bad releases that reach 100% of users | % of regressions, % of critical bugs |
| Healthy releases wrongly rolled back | % |
| Time to ship a healthy release | minutes (5-minute windows) |
| User harm per bad release | outage-equivalent minutes (minutes × share of users × error-rate increase) |
| Overall score difference | also converted to outage-equivalent minutes per 100 releases (1 score unit = a critical bug reaching everyone ≈ 2.94 full-outage minutes) |

It also covers:
- the oracle-tuning result;
- SPRT;
- the table of test worlds;
- real-data false alarms.

Surprises go into `docs/staff-questions.md`. Then `/code-review` and merge.

## Iteration 4 preview (23–29 Nov; code frozen 29 Nov)

- **Cost sensitivity:** how the result changes with the price of a false rollback, of an escaped regression, and the value of shipping.
- **Pareto plot:** speed vs harm (see Glossary).
- **All paper figures from one script.**
- **Optional:** an online solver.
- **The paper:** 30 Nov – 4 Dec, written by you.

## Critical files

- [src/canary/experiment.py](src/canary/experiment.py): the scenario pipeline, tuning ranges, oracle tuning and the edge check.
- [src/canary/simulate.py](src/canary/simulate.py): assumed vs true world.
- [src/canary/policies.py](src/canary/policies.py): the SPRT rule.
- [src/canary/models/observation.py](src/canary/models/observation.py): reused (symbol probabilities, thresholds, sampling).
- [scripts/run_iter2.py](scripts/run_iter2.py): the retry; new `scripts/run_iter3.py` with the pre-committed test worlds.
- [scripts/realism_check.py](scripts/realism_check.py) and [scripts/fetch_data.py](scripts/fetch_data.py): the real-data checks and the Wikimedia download.
- `docs/glossary.html`, `docs/decisions.md`.

## How we'll know it worked

- All tests pass. New tests cover the SPRT rule, assumed vs true world (identical worlds give identical numbers), and the edge check.
- The 3 missing iteration 2 scenarios have results. A bound-over-time plot from the long SARSOP run answers "just runtime?".
- The main scenario reports SARSOP's margin over the documented defaults, the tuned rules and the oracle-tuned rules.
- `scripts/run_iter3.py` runs in about 30 minutes, and `git log` shows the test-world list committed before the results.
- The real-data table exists, with the Wikimedia part or a clear note of why it wasn't possible.

## Glossary (to be published as its own page in step 0)

- **POMDP (partially observable Markov decision process).** A model for deciding under uncertainty when you can't see the true situation directly. Here the hidden fact is "is this release healthy?" and the clues are monitoring metrics.
- **Belief.** The probabilities the decision-maker currently assigns to each hidden possibility (e.g. 90% healthy, 7% regression, …), updated after each window by Bayes' rule.
- **Health states.**
  - **Healthy.**
  - **Regression:** a mild bug; errors 0.3% vs 0.1%, latency +5%.
  - **Critical:** a severe bug; 5% errors, double latency.
  - **Silent:** a bad release with no visible effect on the metrics.
- **Stage.** The share of users on the new version: 1, 5, 10, 25, 50, 100%.
- **Window.** One 5-minute look at the metrics.
- **Actions.**
  - **Progress:** move to the next stage.
  - **Hold:** wait one more window at the same stage.
  - **Rollback:** go back to the old version.
- **Return (score).** The model's overall score: a reward for shipping healthy releases, minus costs for harm to users, time spent and false rollbacks. Its unit is "one critical bug reaching all users" = −1.
- **SARSOP.** The POMDP solver we use, an existing, well-tested program. It computes a policy plus a guaranteed lower and upper bound on the best achievable score.
- **Gap / converged.** The distance between those two bounds. "Converged" means the gap is small (we require ≤ 0.1% of the score).
- **Policy.** A rule that maps what you have seen so far to an action.
- **QMDP and FIB (fast informed bound).** Quick approximations of the best possible score. Both assume the truth will be revealed very soon, which makes them optimistic. We use them as sanity-check upper bounds and as comparison policies. In our model they wait forever, because they keep expecting information that silent faults never provide.
- **BAWS (best action, worst state).** A pessimistic lower bound, used as a sanity check.
- **Baselines B0–B7.** Our labels for the comparison rules:
  - **B0:** fixed schedule.
  - **B1:** Flagger-style failed-check counter.
  - **B2:** Argo.
  - **B3:** CodeDeploy alarm.
  - **B4:** Kayenta score.
  - **B5:** SLO burn rate.
  - **B6:** SPRT.
  - **B7:** belief threshold, meaning "roll back when P(bad) exceeds θ". It tracks beliefs like SARSOP but never plans ahead.
- **Static threshold / gate.** A fixed rule on a raw metric, e.g. "fail the window if success < 99%".
- **Documented default vs tuned.**
  - **Default:** the setting the tool's documentation shows.
  - **Tuned:** the best setting found by trying many on separate tuning episodes.
- **Oracle tuning.** Tuning on the test episodes themselves. It is unfair *in favour of* the baselines, which is why it works as a check.
- **SPRT (sequential probability ratio test).** It sums the evidence for "bad" vs "healthy" window by window and decides when the sum crosses a limit. It is optimal for choosing between two simple hypotheses.
- **Drift (τ).** Window-to-window wobble in average latency that has nothing to do with the release (load, other changes). Measured at 0.04–0.18 in real data; we use 0.10.
- **Over-dispersion / error-rate wobble.** Real error counts vary more than pure chance (Binomial) predicts. We model it by letting the error rate itself wobble from window to window.
- **Binomial vs Poisson.**
  - **Binomial:** the exact distribution of failures among n requests.
  - **Poisson:** its approximation for rare events.
- **In-flight cost.** A per-window penalty while a bad release is still deployed (engineer attention, a blocked pipeline). Assumed, not measured.
- **Common random numbers / paired CI.** Every rule sees the *same* simulated telemetry, so differences between rules are measured precisely. The "±" is a 95% confidence interval on that difference.
- **Seed sets.** Two separate batches of random episodes: one for tuning, one for reporting. This prevents a rule from looking good just because it was tuned on the same luck it is scored on.
- **Misspecification.** The world differs from what the model assumes.
- **Mutual information I(H;O).** How much one window's metrics tell you, on average, about the hidden health, in bits. 1 bit means it settles a 50/50 question. It grows with stage, since more users means more evidence.
- **AR(1) noise.** Noise where each window partly repeats the previous one. Dropped, because real windows are nearly independent.
- **Pareto sweep / frontier.** Speed and safety trade off. Vary a policy's setting and plot each result as a point (time to ship vs harm caused). The frontier is the set of points where you can't get faster without causing more harm. Sweeping shows the whole trade-off curve instead of one number.
- **Grafana / Prometheus / Thanos.**
  - **Prometheus:** a common monitoring database.
  - **Thanos:** a long-term store for Prometheus data.
  - **Grafana:** dashboards on top of them.
