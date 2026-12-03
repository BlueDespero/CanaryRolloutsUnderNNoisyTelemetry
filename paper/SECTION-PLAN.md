# Section plan for the final paper (version 5, 30 Nov; D77)

This is the plan you fill in. For each section of `paper/main.tex` it gives:
- **who** the section is for;
- **what** to cover;
- **where** the numbers are;
- **what to leave out**.

It replaces `reports/Canary POMDP paper template.md` (18 Nov).

**How it was tested.** Version 2 was tried out on 30 Nov:
- A private trial draft was written from it (never shown, never committed).
- It was compiled in IEEE format: about 3,250 words plus captions filled exactly 6 pages, references and AI disclosure included.
- Three role-played readers graded it from the PDF alone: a senior CS undergraduate, a POMDP-literate PhD student and a TA using the course rubric. The TA scored it 71/100.
- Version 3 was tried the same way (trial draft 2, same three readers): the TA's score rose to 75/100 and all three readers named the new policy figure the clearest. Version 4 answers their remaining points.
- Version 4 was tried a third time (trial draft 3; the TA and the undergraduate). The TA's score was 72, within grader noise of round 2. The remaining points were mostly about how densely the draft was written, which your own prose decides. Version 5 makes the last structural changes they asked for: one unit (per 1,000 releases) throughout, Figure 1 split into two single-message figures, the observation model as equations, and short letter labels in the margins figure.
- All three rounds' findings, and what changed, are at the end ("What the trial reviews found").

Everything here is notes, not paper text. The prose, captions included, must be yours (course rule, D7). Every number below was checked against the file named next to it. Paths are relative to `results/iter5r/` unless another folder is given.

## The message, and who reads it

**The message, in three parts:**
- In a simulator calibrated to public production data, planning over a belief (SARSOP) beats every tuned industry rule. Most of the gain comes from waiting for more evidence when unsure, with a bar that depends on the stage; a rule given that same structure and tuned by search comes close, and SARSOP finds it without the search.
- On real alerts and incidents there is no clear win.
- The observation model, not the POMDP framing, limits the real-data results.

Every section serves one of these parts. Anything that does not goes to the appendix or is left out.

**Four readers, in order of weight:**

| Reader | Needs | Gets it from |
|---|---|---|
| Grader (course staff, 10 rubric criteria; six are about communication) | problem and approach stated clearly, justified method, defined metrics, readable figures, limitations and future work | §1, §2, §3, §4, §7, §9 |
| Peer reviewers (classmates who know the textbook, not software releases; they skim figures first) | plain words, one unit, figures that make their point in 30 seconds | Fig. 1, the glossary below |
| A POMDP-literate reader | the model in textbook notation, why SARSOP, why planning wins (mechanism, not just bars), a fair comparison | §2, §3, the policy figure, §5 |
| A release engineer | practitioner units; honest real-data results | Table II, §6 |

## Plain words: define each term once, where it first matters

All three trial readers got lost on undefined terms. Define each term in one clause at its home, and use it the same way afterwards.

| Term | Plain definition (facts; word it yourself) | Home |
|---|---|---|
| canary / staged rollout | a new version is given to a growing share of users (1%, 5% ... 50%) before everyone | §1 |
| noise alert | an alert that engineers later judged invalid | §1 |
| outage-equivalent minutes per 1,000 releases ("the overall score") | harm, waiting and wrong rollbacks priced in minutes of full outage; one unit of the model's reward = 2.94 such minutes. It is what the solver optimises and what the pre-registered test compares, but engineers find it hard to relate to (the student, 2 Dec, D79), so it comes **after** the concrete outcomes (mild-bug releases shipped, time to ship, healthy releases rolled back) and never in the abstract. **Use per 1,000 releases for it everywhere in the body** (Table II and every body figure use it; round 3's undergraduate tripped over per 100 in the text against per 1,000 in the table) | §2 (the abstract leaves it out) |
| symbols (the observation alphabet) | each 5-minute window is reduced to a few levels per signal (normal / slight / elevated / severe); SARSOP's cut-offs between levels are tuned the way the rules' thresholds are | §2, two sentences |
| silent bug | a bad release whose telemetry looks healthy | §2 |
| SPRT, CUSUM, belief threshold, static gates | one clause each | §3 |
| GLR | a detector that fits a step change to the raw values | §3 |
| pre-registered / post hoc | planned and committed before the data were seen / chosen after; only "post hoc" is then marked in the text (do not define "planned": it is never used) | §4 |
| strict rule | "better" needs one measure's interval past zero and the other no worse; conservative by design | §4 |
| attainable gain, visible-bug oracle | 0% = ignore telemetry; 100% = told which releases have a visible bug | §5, in the Fig. 1a discussion |
| onset model | a variant in which a release may turn bad mid-rollout | §6 (only used there) |
| AUC | the chance a real regression scores higher than a noise alert | §7 (only used there) |

**Never use in the paper:**
- test codes (T1, T2, T6, T6b, T6h, T8) and baseline codes (B1, B6, B7);
- decision numbers and iteration names;
- "Wald sum", "case-weighted", "headline drift", "3-simplex", "Holm" (say "corrected for many comparisons");
- "drift" without the gloss "slow wander of the baseline latency".

## Keep out of the body

The readers marked these as detail a reader does not need. Put one plain clause in the text; the rest goes to the appendix or the repository.

| Detail | Instead, write |
|---|---|
| seeds 1001/2002, 200 and 1,500 releases per health | "tuned on one set of simulated releases and scored on a separate set of 1,500 per health" |
| Tiger values 1.933 and 19.371; "0.05% gap" | "the solver reproduces a textbook problem's value, and its bounds on our model differ by less than 0.1%" |
| 111 of 712 solves stopped at a time limit | "some robustness and real-data solves stopped at a time limit; the headline solves converged" |
| tuning seeds +1.42 to +1.94 | "the result holds when the rules are tuned on three other random sets" |
| exact parameters (prior vector, wobble, request counts per stage) | Table I (now trimmed to what a reader needs) |
| the D76 exploratory items (raw numbers, fine alphabet, dial, price sweep, injection) | §7 uses one of them as evidence (see §7); the rest are not mentioned |

## Say each thing once

Each result has **one home**. Other places may refer to it ("§5", "Fig. 1") but do not restate it. The trial draft repeated the real-data verdict five times; that was the TA's main complaint after jargon.

| Result | Only home | Elsewhere at most |
|---|---|---|
| Simulation headline (at equal mild-bug rates, about 20% less time to ship a healthy release than the best tuned rule, whatever it reads; then the overall score, 14 per 1,000) | §5 | Abstract: the speed result in one clause; nowhere else |
| How SARSOP decides (holding, per-stage thresholds) | §5 with the policy figure | §9: one clause, no numbers |
| Robustness (69 of 72, the loss, its cause and its post hoc remedy) | §5 with the margins figure | nowhere else |
| Real-data verdict ("no clear win") | §6, its last sentence | Abstract: one clause. §9: one clause. Not in §1, §5, §7 or any caption (both trial drafts repeated it five or six times; Figure 1 no longer carries a banner) |
| Why real data differ (the observation model) | §7 | Abstract: one clause |
| Status of each result | §4 defines the labels and says that unmarked results are pre-registered or planned | Mark only post hoc results, with "(post hoc)" once where each first appears. Round 2 readers found a label on every result defensive. Captions do not repeat it (the figures carry a small tag) |
| Contributions | §1 says what was **built and tested** | Not what was **found**: the abstract says that |

## Floats: eight in the body

Figures carry plain names, a status tag and units. LaTeX numbers floats in the order they are placed, so refer to them with `\ref{label}`. Put each full-width float one section before its discussion (IEEE places it at the top of the next page at the earliest). Put each column-width float right after the paragraph that first mentions it.

| Label | Float | File | Carries | Discussed in |
|---|---|---|---|---|
| `fig:overview` | Figure 1: the ladder (column width) | `figures/overview.pdf` | how much of the attainable gain each step captures, per 1,000 releases | cited in §1, discussed in §5 |
| `fig:heldout` | Chosen on one period, scored on another (column width) | `figures/heldout_shift.pdf` | each method's setting moved from the selection data (hollow) to the held-out data (filled) | §6 |
| `fig:model` | Model diagram (full width) | `figures/model_diagram.pdf` | states, actions, the monitoring loop | §2 |
| `tab:model` | Model in brief | `tables/model.tex` | what each part of the model is and where its value comes from | §2 |
| `tab:per1000` | Per 1,000 releases | `tables/per1000.tex` | the headline in practitioner units | §5 |
| `fig:policy` | SARSOP's action by stage (new) | `figures/policy_bands.pdf` | the mechanism: rolls back above about 35% P(bad) at every stage, and from 10% traffic on holds for one more window when unsure; the belief threshold has one line at 70% and never holds | §5 |
| `fig:forest` | All 72 comparisons | `figures/margins_forest.pdf` | robustness | §5 |
| `tab:realverdict` | Real data vs the tuned SPRT | `tables/realdata_verdicts.tex` | pooled alerts, the held-out set, IBM; each row with its strict-rule verdict | §6 |

**Appendix** (commented out until staff say whether appendices count; staff question 6):
- `figures/realdata_forest.pdf` (the same comparisons as `tab:realverdict`, with intervals drawn; round 2 readers found it slow to read, so the table replaced it in the body);
- `tables/realdata_appendix.tex` (every real-data row) and `tables/realdata.tex` (calibration check, IBM, AUC, alert noise);
- `tables/ladder.tex`;
- `figures/bounds.pdf`, `figures/value_ceiling.pdf`, `figures/curves_mozilla.pdf`, `figures/injection.pdf`, `figures/worked_example.pdf`, `figures/scorecard.pdf`, `figures/belief_traces_vs_sprt.pdf`.

The old mixed real-data table is gone from the body: all three round 1 readers found it unreadable, and its few numbers now live in the text, once each. The new `tab:realverdict` has one kind of row only.

**If over six pages, cut in this order:**
1. Shrink the model diagram to one column.
2. Move the margins figure to the appendix and keep "69 of 72" in the text.
3. Move the policy figure to the appendix (this loses the mechanism; avoid it).

## Section by section

### Abstract (about 150 words; at most two numbers)

**For:** everyone. The first trial abstract had about ten numbers, and all three readers found it too dense. Even two numbers drew "what is an outage-equivalent minute?" in round 2, so the abstract uses two outcomes an engineer already measures instead (D79).

**Cover:**
1. The decision: progress, hold or roll back a staged release when telemetry is noisy.
2. The approach: a POMDP solved with SARSOP, compared with industry rules tuned for the same problem.
3. The simulation result, in one sentence (D84, after D81): at the same rate of mild bugs shipped, SARSOP ships a healthy release in about 20% less time than the best tuned rule (5-9 minutes of about 30), and this holds whatever the rule reads (the same symbols, finer symbols or the raw numbers). Leave the overall score for §5. Do **not** use "1.9% vs 5.2% of mild bugs" or "no wrong rollbacks" (D81: the first depends on what the rule reads, the second is not significant). Do not imply fewer outages: harm to users barely differs.
4. Real data in one clause: no clear win.
5. The cause in one clause: real latency is noisier than the model assumes.
6. The practical takeaway in one clause, for example that a planner pays off once its observation model fits. It appears only here.

**Where:** `stats.md` §0 and §3.

**Leave out:** the interval (give it in §5), the ladder, the 72 comparisons, tool names (Flagger, Argo: §3), and every exploratory result.

### §1 Introduction (about 350 words; cites the overview figure)

**For:** the grader ("problem clearly stated") and peer reviewers.

**Cover:**
- **The hook:** release alerts are mostly noise. Between 23% and 67% of performance alerts in four public projects (GitLab, MongoDB, Rust, .NET) were judged invalid. Define a "noise alert" and a canary here.
  - Where: `tables/realdata.tex`, last row, which is in the appendix. Name the four projects, since the range only makes sense with them.
- **Why a fixed threshold struggles:**
  - a small canary sees few requests;
  - noise looks like a regression;
  - a wrong rollback costs engineer time;
  - the same doubtful reading means something different at 1% traffic than at 50%.
- **The research question:** a single sentence.
- **The idea:** keep a belief about the release's health and plan when to wait. Because the health is fixed, a sceptical reader will ask "isn't this just a hypothesis test?" (round 3's undergraduate did). Answer it here in two sentences: the stage changes both the evidence per window (a 50% stage sees 50 times the requests of a 1% stage) and the cost of a bug, and the planner may wait. A test has one fixed threshold and no reason to wait.
- **Three contributions, each saying what was built or tested, each pointing forward** (the section pointers go here only, not also in "the idea"):
  1. a POMDP formulation with the reward in outage-minutes (§2);
  2. a simulation comparison against tuned rules that adds one ingredient at a time, and a picture of the policy, to locate the gain (§5); do not call it "the ladder" before §5 defines it;
  3. real-data tests, including a pre-registered held-out set (§6).
- **Positioning, one clause:** cite the nearest work by reference only and say §8 compares. The novelty claim itself lives at the end of §8, so it is made once.

**Leave out:** result numbers and rule definitions.

### §2 Problem formulation (about 450 words; model figure, Table I)

**For:** the POMDP reader and the grader ("approach clearly stated").

**Cover:**
- **The tuple in textbook notation:**
  - hidden health: healthy, mild bug, critical, silent;
  - observed stage;
  - actions: progress, hold, roll back;
  - observations: one symbol per 5-minute window.
- **Why health is hidden and fixed within a rollout,** and why a silent state matters: no quiet window clears a release completely.
- **The reward and the unit,** defined only here. The discount in one clause: γ = 0.995, so waiting costs a little. Define "drift" here as the slow wander of baseline latency; later sections may say "twice the drift" without a new gloss.
- **The observation model as two equations,** for reproducibility (round 3's TA). Write them in your notation, with n the canary's requests in the window and h the health:
  - errors: K ~ Binomial(n, p_h e^ε), with a window-to-window wobble ε ~ N(−s²/2, s²);
  - latency: the mean log-latency shift x ~ N(δ_h + η, σ²/n), with δ_h = ln(1 + latency increase) and a slow drift of the baseline η ~ N(0, τ²).
  - Source: the docstring of `src/canary/models/observation.py`; s and τ in `noise_fit.json`.
- **The symbols in two sentences:** each signal is flagged when its one-sided tail probability under "healthy" falls below a cut-off (2.3% by default; SARSOP's tuned alphabet adds a looser 20% level). It is "severe" when the effect is past the midpoint between a mild and a critical bug. SARSOP's cut-offs are chosen on the tuning releases, like the rules' thresholds.
- **Table I's Source column** answers "how realistic is this?": point to it, do not list the sources.

**Where:** `tables/model.tex`; `noise_fit.json`; `reports/Canary POMDP parameters and risks.md` (the reasons behind the assumed values, for you, not the paper).

**Leave out:** derivations of the prices, request counts, the exact prior, and the onset and offset variants (§6 and §5 name them where they appear).

### §3 Solution method and baselines (about 300 words)

**For:** the grader ("appropriateness", "references") and the POMDP reader.

**Cover:**
- **Why SARSOP** (spell out the acronym once: Successive Approximations of the Reachable Space under Optimal Policies): a small model (28 states, 3 actions), a policy computed offline, and bounds on its own value. Cite it and the binary. The TA asked why not exact value iteration over the belief: answer in one clause (the belief is small but continuous; SARSOP's bounds certify how close its policy is to optimal). Give its stopping setting in one clause (it stops when its bounds are within a target gap).
- **Validity, in one sentence with at most one number:** "reproduces the textbook Tiger value; its bounds on our model are within 0.1%; simulated returns land on them" (appendix bounds figure).
- **The rules, one clause each:**
  - SPRT: adds up evidence window by window until it crosses a limit;
  - CUSUM: an SPRT whose sum never drops below zero;
  - belief threshold: the same exact belief as SARSOP, but it rolls back above one fixed P(bad) and never holds;
  - static gates: Flagger, Argo, CodeDeploy and SLO burn rate;
  - GLR (real data only).
  - All are tuned on separate simulated releases, and their documented defaults are also shown.
- **QMDP and FIB:** do not promise them here. They appear in §5 in one clause; round 2's undergraduate looked for a promised result and did not find it.

**Leave out:** tuning grids, alphabet candidates, Tiger numbers.

### §4 Experimental protocol (about 250 words)

**For:** the grader ("clearly described metrics") and the sceptical reader.

**Cover:**
- **Calibration:** healthy noise fitted to public production data, with a pre-registered split; the drift refit was post hoc, and the pre-registered fit gives the same result within 0.01 (no number).
- **Evaluation:** tuned on one set of simulated releases, scored on a separate set of 1,500 per health, with the same random draws for every policy (paired comparisons).
- **Metrics,** defined once:
  - healthy releases wrongly rolled back;
  - mild bugs shipped to everyone;
  - minutes to ship a healthy release;
  - harm in outage-minutes;
  - total cost (the unit from §2; do not define it again);
  - on real data: real regressions flagged, noise alerts flagged, false alarms per 100 calm windows.
- **Conventions:** brackets are 95% intervals; the 72 comparisons are corrected for many comparisons; the strict rule, saying it is conservative; "no clear difference" is not "equal".
- **Status labels:** define them once here.

**Leave out:** seeds, sample counts per tuning run, commands. Give the repository link once. The repository is private (D59), so decide before submitting: make it public, or write "code available on request". The TA counted a missing link against reproducibility.

### §5 Results in simulation (about 550 words; Figure 1, Table II, policy figure, margins figure)

**For:** all four readers; this section carries the main claim.

**Cover, in this order:**
1. **Headline** (Table II):
   - **Lead with the trade-off figure** (`fig:tradeoff`, D81/D84; post hoc): minutes to ship a healthy release against mild-bug releases shipped. SARSOP's curve (harm weighted 1 to 8 times) lies left of every rule's frontier, on the same 9 symbols, on SARSOP's 16 symbols and on raw numbers: at equal mild-bug rates it is 5-9 minutes faster (fitted drift; `tables/tradeoff.tex`, `frontier_summary.md`). Name the strongest rule found, CUSUM on raw numbers: equal mild bugs (−0.3 [−1.0, +0.5] points), 5.4 [5.2, 5.6] minutes slower, overall +0.70 [0.57, 0.87] outage-min/100 behind SARSOP.
   - **Then the pre-registered comparison** (Table `tab:per1000`), SARSOP against the tuned SPRT on its 9 symbols:
     - releases with a mild bug that reach every user: 1.9% against 5.2% (+3.3 [+2.2, +4.4] points); say in the same breath that this gap closes when the rule reads finer symbols or raw numbers (the figure);
     - healthy releases wrongly rolled back: 0.0% against 0.2%, **not clearly different** (+0.20 [0.00, +0.47] points; 0 against 3 of 1,500);
     - time to ship a healthy release: 26 against 33 minutes, so SARSOP saves 22% ("Time saved by SARSOP"). The fastest possible rollout is one 5-minute check per stage, 25 minutes: SARSOP almost never holds a healthy release, the SPRT holds it about 1.5 extra checks. Percentages carry over to other check lengths; note in §7 that they hold at our traffic per check.
   - **Then the overall score**, as the formal test: 14.2 outage-equivalent minutes per 1,000 releases less than the SPRT [12.3, 16.1] (Table II's last column; `stats.md` gives it per 100 as +1.42 [1.23, 1.61]). One sentence on what it is (everything above, priced in minutes of full outage) and that it is what was pre-registered and corrected for many comparisons (69 of 72 wins).
   - **Say plainly** that harm alone barely differs (46 against 48 per 1,000). The gain is mostly speed and fewer wrong rollbacks, valued at the model's prices, which are swept in the appendix. All three trial readers had to work this out themselves.
   - **Name the honest exception:** the tuned Argo gate ships fewer mild bugs (0.2 per 1,000) but rolls back 5.1 healthy releases and takes 45 minutes.
2. **Where the gain comes from** (Figure 1, then the policy figure):
   - Shares of the attainable gain (define it here):
     - belief threshold 71%;
     - SPRT and CUSUM 82%;
     - SARSOP 91% on the rules' symbols and 95% on its tuned symbols.
   - **Call the 91% row the like-for-like comparison:** on the rules' own symbols SARSOP is still about 9 outage-equivalent minutes per 1,000 releases better than the SPRT; tuning its symbol cut-offs adds the rest. The PhD reader asked for this. Give these percentages once, here, not in a separate paragraph.
   - The per-stage belief rules (post hoc) separate lookahead from stage-dependent thresholds:
     - one roll-back threshold per stage, no hold: 80% (71% at twice the drift);
     - two thresholds per stage with a hold: 88% (85% at twice the drift). On the same 9 symbols SARSOP still leads it by about 3 outage-equivalent minutes per 1,000 releases at both drifts (+0.27 ± 0.12 and ± 0.13 per 100), so planning adds a small but real amount;
     - the same two-threshold rule on SARSOP's tuned symbols: 94% (89%), not significantly behind SARSOP at the fitted drift (+0.15 ± 0.09 per 100), behind by 5 per 1,000 at twice the drift (+0.51 ± 0.15). Say it plainly: most of SARSOP's simulated lead comes from holding when unsure with thresholds that depend on the stage, plus its tuned symbols; lookahead beyond that adds little at the measured noise and more when the noise doubles. SARSOP's advantage is that it finds these thresholds by planning instead of by a 10-parameter search on simulated releases.
     - Source: `stage_thresholds.csv` (post hoc, D77); `tables/ladder.tex` (appendix) has all rows.
   - Then the policy figure: SARSOP rolls back above about 35% at every stage and holds for one more window in a band that widens with traffic. The belief threshold's single 70% line ships many mild bugs.
   - **Say why holding helps, in plain words** (round 2's PhD reader: "never explains why a hold option has value"). A window at 50% traffic carries 50 times the requests of a window at 1%. So one more window later in the rollout settles a doubt that a rule must otherwise gamble on, and it costs only a few minutes. A rule that cannot hold must pick one roll-back bar for every situation; a high bar avoids wrong rollbacks but ships mild bugs. Present the last point as your reading of the figure, not as a measured fact.
   - QMDP and FIB never ship. One clause: they assume the health is revealed after one step, so waiting looks free.
3. **Robustness** (margins figure):
   - SARSOP wins 69 of 72 comparisons. The 72 are 36 settings at two drifts, so not 72 independent tests (the figure's row labels give the split; do not list it in the text).
   - The figure labels the two ties and the loss A, B, C with a key under it; refer to them by letter.
   - Two ties.
   - The one loss is a canary that is steadily 5.3% slower (post hoc world): the model reads a constant offset as a mild bug and rolls back. An offset-aware model fixes it: +24 per 1,000 releases, and it costs 1 when there is no offset.
   - One clause on tuning: "holds when the rules are tuned on other random sets".

**Where:** `stats.md` §0 to §3; `tables/per1000.tex`; `value_ceiling.csv`; `stage_thresholds.csv`; `stats_margins.csv`; `policy_structure.csv` (the policy figure); `paper/CLAIMS.md` P and S1 to S3.

**Leave out:** the Pareto plot, the points table (optional: one clause), per-scenario lists, the tuning-seed range.

### §6 Tests on real data (about 400 words; `fig:heldout`, `tab:realverdict`)

**For:** the sceptical reader and the release engineer.

**Cover, in this order:**
1. **Does the simulator's noise look real?**
   - Error flags on real healthy windows match the simulation (1.13 and 0.98 times).
   - Latency flags real windows 3 to 5 times as often (2.95 and 4.76). This is the observation-model limit, stated once here and explained in §7.
2. **IBM incidents** (pre-registered):
   - SARSOP detects 8.0% with 1.36 false alarms per 100 calm windows.
   - Flagger's untuned default detects 7.4% with 0.46.
   - Equal detection, about three times the false alarms.
3. **Labelled regressions against noise alerts** (the verdict table):
   - Define the onset model here, as a variant that relaxes §2's fixed-health assumption: a release may turn bad part-way through a rollout. Round 3's undergraduate read it as a contradiction of §2 when it was not introduced that way.
   - The numbers are in the table; give only the reading, do not restate them: on alerts, the onset model catches more real regressions but also flags more noise, so the strict rule calls it no clear difference.
4. **Settings chosen on one period, scored on another** (`fig:heldout`, post hoc):
   - Every method lands at about twice its noise budget.
   - None separates from the tuned rules.
   - The GLR, best when tuned on the same data, drops from 68% to 38% detected.
5. **The verdict, in one sentence that closes the section:** under the strict rule no real test shows a clear difference, except IBM with the onset model (fewer false alarms). Do not also state the strict-rule result in point 3.

**Where:** `tables/realdata.tex` (T1 and IBM rows); `pooled_real_decisions.csv`; `heldout_t6h_{static,onset}_decisions.csv`; `heldout_budget_points.csv`; `stats.md` §4; `iter5r_findings.md` §8 to §10 and §12.

- **IBM, two comparisons that look contradictory but are not:** against the tuned SPRT (the table) SARSOP raises fewer false alarms at about equal detection. But the best rule with no more false alarms than SARSOP is Flagger's untuned default, which matches SARSOP's detection (7.4% against 8.0%) with a third of its false alarms (0.46 against 1.36 per 100 calm windows). Name the comparator before each number; round 3's draft writer found the two easy to confuse.
- **Power** (round 2's PhD reader): with these sample sizes and the strict rule, "no clear difference" is the likely outcome even if a small effect exists. One sentence here; why single-stage replays cannot test planning is explained in §7 only.

**Leave out:** test codes, per-test rows (appendix table), AUC (§7), and the injection test.

### §7 Discussion and limitations (about 300 words)

**For:** the grader ("conclusions follow logically", "limitations, assumptions") and the PhD reader ("why").

**Cover:**
- **Why the simulated lead does not carry over:**
  - The real replays are single-stage before-and-after series, so the planner's per-stage choices cannot help. With one stage, a belief is close to a threshold on the posterior, which is close to a tuned SPRT.
  - Real latency is noisier than the model's, so the symbols throw evidence away.
- **Evidence for the second point** (the PhD reader said it was only asserted). Write "consistent with", not "because": both readers in round 2 noted that neither point is tested by an experiment that changes the model.
  - A detector on the raw values (the GLR) ranks real regressions best: AUC 0.695 against 0.655, pooled.
  - Giving the same SARSOP plan the raw numbers instead of symbols ranks held-out regressions better: AUC +0.050 [0.014, 0.089] (exploratory, post hoc).
  - Where: `d76_auc_contrasts.csv`; `paper/CLAIMS.md` E5.
- **The planner's operating point barely moves with its prices or prior:** 41-44% detected across a 40-fold range of the prior; a threshold on the belief is the usable dial (post hoc). Source: `curves2_mozilla_points.csv`, `d76_dial_*`.
- **Limitations, one line each with its cause:**
  - the simulator is our own model (the wrong-model worlds test only the deviations we thought of);
  - the prices are assumed;
  - the headline drift is a post hoc refit (the pre-registered fit agrees);
  - the real samples are small (25 IBM incidents; 88 held-out regressions);
  - some solves stopped at a time limit (the headline solves converged).

**Leave out:** restating the §5 and §6 numbers. End on a limitation; future work is in §9.

### §8 Related work (about 220 words)

**For:** the grader ("adequacy of references").

**Cover, one or two sentences per group, ending with the gap:**
- sequential tests and change detection (Wald, Page, Lorden, Shiryaev, GLR);
- staged-rollout research (Zhao et al., Li et al., Pritchard et al.);
- production systems (Meta, Google);
- performance change-point practice and the Mozilla dataset (Besbes et al.);
- POMDPs for stopping and inspection.

Finish with the novelty claim, hedged ("to our knowledge") and stated once here: none of them plans over stages with a belief, tested against tuned rules and on held-out real data. The TA asked for the gap to be stated precisely.

**Where:** `paper/refs.bib`; verify the entries marked UNVERIFIED.

**Leave out:** definitions (§3).

### §9 Conclusion and future work (about 100 words)

**Cover:**
- the answer in words (not the abstract's takeaway sentence again);
- the main limit, as a pointer to §7, not a second explanation;
- two sentences of future work: re-solve with a latency model fitted to the real series (or let the planner act on raw values) to test whether the lead returns, then test on a real staged rollout with several stages.

The trial TA and the undergraduate both asked for more than one sentence of future work.

**Leave out:** numbers.

### After the body

- **References:** IEEE style; cite the software and the datasets.
- **AI disclosure:** required; facts in `paper/AI-DISCLOSURE-FACTS.md`. Keep it short, and write "I", not "we", for a solo project (round 3's TA). Readers found detail such as "subagents role-played readers" unnecessary; tools, purposes and the statement that the prose is yours are enough.
- **Author block:** your name, as the course expects.

## Space

Trial draft 2 (about 3,000 words of text, 450 of captions, the seven body floats) ended with three quarters of page 6 free, references and disclosure included. That slack is for your own wording, which will differ from a draft. Do not fill it with more results.

## Before you submit

- Check every number against `paper/NUMBERS.md`.
- Set `\finaltrue` (the build then fails on any leftover `\note`).
- Rebuild, and confirm the page count after every edit: the trial draft filled exactly 6 pages, with no slack.

## What the trial reviews found (30 Nov), and what changed

### Round 1 (trial draft 1; TA 71/100)

| Finding | Readers | Change in this plan or the figures |
|---|---|---|
| Undefined jargon and internal labels (T-codes, onset, drift, symbols, AUC, Holm, oracle) | all three | Glossary with one home per term; "never use" list |
| Execution detail (seeds, Tiger values, gap %, 111/712, prior vector) | all three | "Keep out of the body" table; Table I trimmed |
| Abstract too number-heavy | all three | At most two numbers; a practical takeaway |
| Real-data verdict repeated five times | TA, undergraduate | It has one home (§6) |
| Contributions repeat the abstract | TA | Contributions say what was built or tested, not found |
| Mechanism told, not shown | PhD | New policy figure; §5 explains holding and per-stage thresholds |
| Fair comparison unclear (tuned symbols) | PhD | §5 names SARSOP on the rules' 9 symbols as the like-for-like comparison |
| "Gain is mostly efficiency" left to the reader | all three | §5 says it plainly |
| Real-data diagnosis only asserted | PhD | §7 cites the raw-number ranking evidence |
| Figure 1b's point not visible | undergraduate, PhD | Redrawn: arrows from the chosen setting to its held-out result |
| Margins figure too dense | all three | One strip per kind of change; only ties and the loss labelled |
| Real-data figure too many rows, tiny text, codes | all three | Three rows, plain labels, larger text |
| Table III unreadable | all three | Removed from the body; numbers in the text once each |
| Model diagram arrow and codes confusing | undergraduate, PhD | Arrow points at the current stage; codes removed |
| One sentence of future work | TA, undergraduate | §9 has two sentences |
| "[X%]" placeholder visible | all three | Filled (§5 point 2) |

### Round 2 (trial draft 2 from version 3; TA 75/100)

| Finding | Readers | Change in version 4 or the figures |
|---|---|---|
| Figure text too small at print size; sans-serif looks pasted in | TA, PhD | Figures use a Times-like serif; body-figure text is at least 7 pt |
| Figure 1b still cluttered; its point not obvious | all three | Four methods instead of five; the legend no longer covers data |
| Real-data forest slow to read | all three | Replaced in the body by a one-kind-of-row table with the verdict per row; the figure is in the appendix |
| The verdict still repeated (Figure 1's banner, §5, §7) | all three | Banner removed; the plan forbids the verdict outside the abstract, §6 and §9 |
| Status labels everywhere read as defensive | all three | Mark only post hoc results |
| Why holding helps is not explained | PhD | §5 gives the plain reason (traffic grows, so evidence per window grows) |
| Is 1.42 a lot? | undergraduate | §5 gives it per 1,000 releases in minutes |
| Real-data diagnosis untested; tests underpowered | PhD, TA | §6 states low power and the single-stage limit; §7 says "consistent with"; §9's future work is the test that would settle it |
| QMDP/FIB promised in §3, missing later | undergraduate | §3 no longer promises them |
| Missing code link, solver settings, why not exact VI | TA | §4 and §3 notes |
| "One dot = one comparison" unclear in the margins figure | TA | Written in the figure |
| Bar labels "(95%)" read as an interval | undergraduate | Now "(95% of max)" |

### Round 3 (trial draft 3 from version 4; TA 72/100, undergraduate)

| Finding | Readers | Change in version 5 or the figures |
|---|---|---|
| Per 100 in the text, per 1,000 in the table | undergraduate | One unit, per 1,000 releases, in all body text and figures |
| Figure 1b crowded and off-message for an overview | both | Figure 1 is now the ladder alone; the real-data arrows are `fig:heldout` in §6 |
| Margins figure annotations collide | TA | Letters A, B, C on the points, key under the figure |
| Observation model not reproducible | TA | §2 gives the two distributions and the symbol rule |
| "Isn't this just a hypothesis test?" | undergraduate | §1 answers it in two sentences |
| "Ladder" used before it is defined | undergraduate | §1 describes it without the name |
| Onset model reads as contradicting §2 | undergraduate | §6 introduces it as relaxing §2's assumption |
| Points-table row read as a separate method | both | Removed from Table II (one clause in §5 is optional) |
| SARSOP never expanded; "our" in a solo paper | TA | §3 and the disclosure notes |
| Many numbers per sentence | both | Not a plan problem: the plan already puts the numbers in floats and asks the text for readings; keep it that way when you write |

