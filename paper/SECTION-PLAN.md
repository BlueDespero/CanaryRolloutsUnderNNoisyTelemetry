# Section plan for the final paper (updated 30 Nov, D77)

This is the plan you fill in. For each section of `paper/main.tex` it gives:
- **who** the section is for;
- **what** to cover;
- **where** the numbers are;
- **what to leave out**, either because another section already says it or because it is detail a grader does not need.

It replaces `reports/Canary POMDP paper template.md` (18 Nov). That file used the old calibration (drift 0.0373) and an older figure set; keep it only for its notes on the course rubric and writing habits.

Everything here is notes, not paper text. The prose, captions included, must be yours (course rule, D7). Every number below was checked against the file named next to it. File paths are relative to `results/iter5r/` unless another folder is given.

## The paper in one sentence, and who reads it

**The message:**
- In a simulator calibrated to public production data, planning over a belief (SARSOP) beats every tuned industry rule. The gain comes from lookahead.
- On real alerts and incidents there is no clear win.
- The observation model, not the POMDP framing, is what limits the real-data results.

Every section serves one of these three parts. A result that does not serve one goes to the appendix or is left out.

**Four readers, in order of weight:**

| Reader | What they need | Where the paper gives it |
|---|---|---|
| Grader (course staff, AA228 rubric: 10 criteria of 10 points, six about communication) | Problem and approach clearly stated, justified method, metrics defined, figures that make the point, limitations and future work | §1, §2, §3, §4, §7 |
| Peer reviewers (classmates who know the textbook, not canary rollouts; they skim figures first) | Plain terms, one unit, a figure that tells the story at a glance | Fig. 1, §1, units fixed in §2 |
| A POMDP-literate reader | The model once in textbook notation, why SARSOP, evidence the solve is right, what lookahead adds | §2, §3, Fig. 1a |
| A release engineer | Practitioner units, honest real-data results | Table II (per 1,000 releases), §6 |

## Say each thing once: where every result lives

Each result has **one home**. Other sections may refer to it ("§5", "Fig. 1") but do not restate its numbers.

| Result | Its only home | Other sections may only... |
|---|---|---|
| The unit (outage-equivalent minutes per 100 releases; 1 unit = 2.94 outage-min) | §2, defined with the reward | use the short form "outage-min/100" |
| Definitions of SPRT, CUSUM, belief threshold, GLR, tool defaults | §3 | use the names |
| Metrics, the strict decision rule, status labels (pre-registered / planned / post hoc), "±" = standard error | §4 | use them |
| Solver validity (Tiger, bounds, simulated return) | §3 (one or two sentences) | — |
| Headline margin and the four practitioner measures | Abstract (one number), §5 (full) | §1 forward-references §5; §9 states the answer without numbers |
| Ladder: where the gain comes from | §5, Fig. 1a | §7 interprets it in one sentence |
| Robustness: 72 margins, the one loss and its fix | §5, Fig. 3 | §7 lists the post hoc fix as a limitation, without numbers |
| Real-data results | §6, Fig. 1b, Fig. 4, Table III | Abstract: one clause; §7: the cause |
| Why real data differ from the simulation | §7 | — |
| Future work | §9 (one sentence) | §7 ends on the limitation, not on future work |

## Floats: seven in the body, the rest in the appendix

Each float carries one result, and no two show the same numbers. Figures already carry plain names, a status tag and units (D77). LaTeX numbers floats in the order they are placed, so refer to them with `\ref{label}`, never a typed number; the numbers below are what a draft following "Placement in LaTeX" produced.

| # | Float | Generated file | Carries | Section |
|---|---|---|---|---|
| Fig. 1 | Overview (full width) | `figures/overview.pdf` | (a) the ladder in outage-min/100; (b) held-out real-data matched budget | cited in §1; discussed in §5 (a) and §6 (b) |
| Fig. 2 | Model diagram (full width) | `figures/model_diagram.pdf` | states, actions, observations and the loop | §2 |
| Table I | Model elements and parameters, with a source for each | `tables/model.tex` | numbers of the model | §2 |
| Table II | Per 1,000 releases | `tables/per1000.tex` | the practitioner view of the headline | §5 |
| Fig. 3 (`fig:realforest`) | Real-data forest (full width) | `figures/realdata_forest.pdf` | each labelled test vs the tuned SPRT | §6 |
| Fig. 4 (`fig:forest`) | All 72 margins | `figures/margins_forest.pdf` | robustness | §5 |
| Table III | Real-data checks no figure shows | `tables/realdata.tex` | calibration check, IBM, AUC, alert noise | §6 |

**Appendix** (commented out in `main.tex` until staff say whether appendices count; staff question 6):
- `tables/ladder.tex` (the ladder at both drifts, with mild bugs shipped, minutes and the per-stage rules);
- `figures/bounds.pdf`, `figures/value_ceiling.pdf`, `figures/curves_mozilla.pdf`, `figures/injection.pdf`, `figures/worked_example.pdf`;
- `tables/realdata_appendix.tex`;
- `figures/scorecard.pdf` and `figures/belief_traces_vs_sprt.pdf`.

**Not in the paper:** `figures/key_results.pdf`. Every row of it is already in Fig. 1, Table II, Fig. 3 or Fig. 4. Use it for a talk, a poster or the repository README.

**If over six pages, cut in this order:**
1. Move Table III to the appendix and keep its IBM sentence in the text.
2. Shrink Fig. 2 to one column.
3. Move Fig. 3 to the appendix and keep "69 of 72" in the text.

## Placement in LaTeX

IEEE puts a full-width float (`figure*`) at the top of the next page at the earliest. So put each `figure*` in the source one section **before** the one that discusses it: Fig. 1 right after the abstract, Fig. 2 at the end of §1, Fig. 4 at the start of §5. Column-width floats go just after their first mention.

## Leave out everywhere

- **Internal labels:** decision numbers (D58), iteration names (iter5r), test codes on their own (write "held-out Mozilla alerts", not "T6h"), baseline codes (B6, B7).
- **Process detail:** the alphabet search (one clause: "SARSOP's symbol cut-offs are tuned like the rules' thresholds"), the tuning grids (they are in the code), run times and cache hashes (one line pointing to the repository).
- **The D76 exploratory items** (raw-number filter, fine alphabet, offset+onset on Mozilla, price sweep). §7 takes at most one sentence on them, and none goes in the abstract. The injection test favours the model by construction: appendix only.
- **Data-search history:** dropped sources, T9 Chromium, fetch logs. At most one clause: "a seventh source was dropped because too few alerts passed the filters".

## Section by section

### Abstract (about 170 words)

**For:** everyone; the grader scores "a reasonable abstract".

**Cover:**
1. The decision: progress, hold or roll back a staged release under noisy telemetry.
2. The model: a POMDP solved with SARSOP, compared with tuned industry rules.
3. The simulation result as one number in practitioner units, plus one rate. +1.42 outage-min/100 over the tuned SPRT (95% interval 1.23 to 1.61); mild bugs shipped 1.9% against 5.2%. The unit is defined in §2, so gloss it here in a few words ("outage-equivalent minutes per 100 releases").
4. The real-data result in one clause: no clear win on held-out alerts or IBM incidents.
5. The cause in one clause: the observation model.

**Where:** `stats.md` §0 and §3; `stats_margins.csv`, row "main"; `heldout_budget_points.csv`.

**Leave out:** the ladder shares, the 72 margins, every exploratory result.

### §1 Introduction (about 350 words; cites Fig. 1)

**For:** the grader ("problem clearly stated") and peer reviewers.

**Cover:**
- **The hook: real numbers on why release alerts are hard.** Define a "noise alert" here (an alert that engineers later judged invalid); §4 and §6 then use the term. Between 23% and 67% of performance alerts in four public projects were noise (GitLab, MongoDB, Rust, .NET; Table III, last row). This is the only place that row is discussed.
  - Do not tell a single-incident story: no project file has the details (date, service, impact) one would need, and the worked example is a result, not motivation (appendix).
- Why thresholds struggle:
  - a small canary sees few requests;
  - noise looks like a regression;
  - wrong rollbacks cost engineer time.
- The research question.
- Three contributions, each pointing forward to its evidence:
  1. a POMDP formulation with the reward in outage-minutes (§2);
  2. a simulation comparison against tuned rules, with a ladder that locates the gain (§5, Fig. 1a);
  3. real-data tests, including a pre-registered held-out set (§6, Fig. 1b).
- The novelty claim, hedged ("to our knowledge"). Name the nearest work in one clause; the comparison itself belongs in §8.

**Leave out:** the results' numbers (they live in §5 and §6) and the definitions of the rules (§3). Cite the nearest work by reference only; the comparison is in §8.

### §2 Problem formulation (about 500 words; Fig. 2, Table I)

**For:** the POMDP reader and the grader ("approach clearly stated").

**Cover:**
- **The tuple in textbook notation:**
  - hidden health: healthy, mild bug, critical, silent;
  - observed stage;
  - actions: progress, hold, roll back;
  - observations: symbols from each 5-minute window.
- **Why health is hidden and fixed within a rollout.**
- **Why a silent state:** some bugs never show in telemetry, so no quiet window clears a release completely.
- **The reward:** in outage-equivalent minutes. Define the unit once here: a critical bug at 100% = 2.94 outage-min, and all margins are in outage-min/100.
- **The observation model in two sentences:**
  - errors are Binomial with a per-window rate wobble;
  - latency is a log-normal shift with drift;
  - both are reduced to symbols whose cut-offs are tuned.
- **Table I's Source column** says which values are fitted, documented, or assumed and swept. Point to it in one clause; do not list the sources again in the text.

**Where:** `tables/model.tex`; `noise_fit.json` (drift 0.0344, wobble 0.4628); `reports/Canary POMDP parameters and risks.md` (the reasons behind each assumed value).

**Leave out:** the parameter derivations (one sentence plus the Source column), and the onset and offset model variants (§6 and §7 name them where they are used).

### §3 Solution method and baselines (about 300 words)

**For:** the grader ("appropriateness of approach", "references for algorithms not developed here") and the POMDP reader.

**Cover:**
- **Why SARSOP:**
  - the model is small (28 states, 3 actions, up to 17 symbols);
  - the policy is computed offline;
  - it returns bounds on its own value.
  - Cite Kurniawati et al. 2008 and the SARSOP_jll build.
- **Solver validity, in one or two sentences:**
  - Tiger is reproduced: 1.933 at γ = 0.75 and 19.371 at 0.95 (`tests/test_tiger.py`).
  - The final bound gap is 0.05%.
  - The simulated return lands within 0.1 outage-min/100 of the bounds (appendix bounds figure; `iter5r_findings.md` §12).
- **The rules:**
  - Define in one clause each: SPRT (adds up evidence until a limit), CUSUM (an SPRT whose sum never drops below 0), belief threshold (rolls back when P(bad) passes one threshold, never holds), and the static gates of Flagger, Argo, CodeDeploy, SLO burn rate and Kayenta.
  - All are tuned on a separate seed; documented tool defaults are also shown.
  - GLR (fits a step change to raw values) is used on real data only.
- **QMDP and FIB:** upper-bound methods; their failure as policies is a result for §5.

**Leave out:** the tuning grids and the alphabet candidates.

### §4 Calibration and experimental protocol (about 300 words)

**For:** the grader ("clearly described metrics", reproducibility) and the sceptical peer reviewer.

**Cover:**
- **Calibration:**
  - healthy noise fitted to public production data, with a pre-registered fit/test split;
  - the drift refitted after a code review, which is post hoc; say it once, and that the pre-registered fit gives the same headline within 0.01 (no number here: the headline belongs to §5).
- **Evaluation:**
  - tuning seed 1001 with 200 releases per health; evaluation seed 2002 with 1,500 per health;
  - common random numbers, so differences are paired.
- **The metrics, defined once:**
  - healthy releases wrongly rolled back;
  - mild bugs shipped to everyone;
  - minutes to ship a healthy release;
  - harm in outage-minutes;
  - the total score in outage-min/100;
  - on real data: share of real regressions flagged, share of noise flagged, and false alarms per 100 calm windows.
- **Conventions:**
  - "±" is one standard error; brackets are 95% intervals.
  - Holm correction across margins.
  - The strict rule for real data: "better" needs one measure's interval past 0 and the other measure no worse.
- **Status labels**, defined once: pre-registered, planned, post hoc. Then tag each result with one word where it appears.

**Where:** `docs/analysis-registry.md` (status and commit for every analysis); `paper/REPRODUCE.md` (one line on regenerating).

**Leave out:** the regeneration commands themselves (give the repository link only).

### §5 Results in simulation (about 550 words; Fig. 1a, Table II, Fig. 3)

**For:** all four readers; it carries the primary claim.

**Cover, in this order:**
1. **Headline** (Table II):
   - SARSOP costs +1.42 outage-min/100 less than the tuned SPRT (95% 1.23 to 1.61; +1.71 at twice the drift).
   - Per 1,000 releases:
     - healthy releases rolled back: 0.0 against 1.9;
     - mild bugs shipped: 0.5 against 1.3;
     - minutes to ship: 26 against 33.
   - **Reconcile the units in one sentence:** harm alone differs little (46 against 48 per 1,000). Most of the +14.2 per 1,000 is speed and fewer wrong rollbacks, valued at the model's prices.
   - **Name the honest exception:** the tuned Argo gate ships fewer mild bugs (0.2 per 1,000) but rolls back 5.1 healthy releases per 1,000 and takes 45 minutes.
2. **Where the gain comes from** (Fig. 1a):
   - Shares of the attainable gain:
     - belief threshold 71%;
     - SPRT and CUSUM 82%;
     - SARSOP on the rules' 9 symbols 91%;
     - SARSOP on its tuned symbols 95%.
   - The per-stage belief rules (post hoc, D77) separate lookahead from stage-dependent thresholds:
     - one roll-back threshold per stage, no hold: 80% at the fitted drift, 71% at twice the drift (up from 71% and 69% for one threshold overall);
     - two thresholds per stage with a hold: **[filled in once the run ends]**.
   - QMDP and FIB never ship. One clause gives the mechanism: they assume the health is revealed after one step, so waiting looks free.
   - Optional, one sentence: SARSOP's policy compresses into a per-stage points table that loses 0.03 outage-min/100.
3. **Robustness** (Fig. 3):
   - SARSOP wins 69 of 72 margins, and 67 survive Holm. The 72 are 36 settings at 2 drifts: 12 one-setting changes, 14 wrong-model worlds, 9 prices and the CUSUM comparison. Say so: they are not 72 independent tests.
   - There are two ties.
   - The one loss is a canary steadily 5.3% slower (−3.66; post hoc world).
   - Name the remedy: the offset-aware model turns it into +2.39 and costs 0.12 when there is no offset.
   - Results hold across four tuning seeds: +1.42 to +1.94.

**Where:** `stats.md` §0 to §3; `tables/per1000.tex`; `value_ceiling.csv`; `stage_thresholds.csv`; `stats_margins.csv`; `tuning_seeds_log.txt`; `paper/CLAIMS.md` P, S1 to S3.

**Leave out:** the Pareto plot (one clause at most), the price sweep and policy maps (appendix), and the per-scenario lists (Fig. 3 shows them).

### §6 Tests on real data (about 450 words; Fig. 1b, Fig. 4, Table III)

**For:** the sceptical reviewer and the release engineer; the rubric's "salient aspects".

**Cover, in this order:**
1. **Calibration check** (Table III; the AUC row of Table III is discussed in §7, the alert-noise row in §1):
   - The error channel matches real healthy windows: 1.13 and 0.98 times the simulated flag rate.
   - Latency flags real windows 2.95 and 4.76 times as often. This is the first sign of the observation-model limit.
2. **IBM incidents** (pre-registered; Table III):
   - SARSOP detects 8.0% with 1.36 false alarms per 100 calm windows.
   - Flagger's untuned default detects 7.4% with 0.46.
   - Give only the reading (equal detection, about three times the false alarms) and point to Table III; do not restate its numbers.
3. **Labelled regressions against noise alerts** (Fig. 4):
   - Mozilla, Rust and Firefox crashes, pooled, post hoc: the onset model flags +13.0 points more real regressions and +3.2 more noise.
   - Held-out Mozilla 2023 to 2024, pre-registered: +19.3 detection and +9.4 noise.
   - The strict rule gives "no clear difference" everywhere except IBM onset.
   - Define the onset model in one clause here (a release may turn bad mid-rollout), since it appears only in this section.
4. **Matched budgets, settings chosen on other data** (Fig. 1b; post hoc):
   - Settings are chosen on Nov 2025 to Nov 2026 alerts at no more than 15% noise flagged, then scored on the held-out alerts.
   - Every method flags about twice its noise budget.
   - SARSOP, SPRT and CUSUM tie.
   - The GLR, best when tuned on the same data, falls from 68% to 38% detected.

**Where:**
- `tables/realdata.tex`;
- `pooled_real_decisions.csv`;
- `heldout_t6h_{static,onset}_decisions.csv`;
- `heldout_budget_points.csv` and `heldout_budget_decisions.csv`;
- `stats.md` §4;
- `iter5r_findings.md` §8 to §10 and §12.

**Leave out:**
- the per-test tables (appendix table);
- AUC beyond one sentence (it is in Table III);
- E4 to E10;
- the injection test (appendix, labelled "favourable by construction").

### §7 Discussion and limitations (about 300 words)

**For:** the grader ("conclusions follow logically", "limitations, assumptions"). This is the section where the paper explains *why* the two halves of the results differ.

**Cover:**
- **Why the simulated lead shrinks on real data:**
  - on a single-stage replay, a two-hypothesis belief is close to a threshold on the posterior, which is close to a tuned SPRT;
  - real latency is noisier than the model's, so the symbols lose evidence: the GLR on raw values ranks real regressions best (the AUC row of Table III; refer to it, do not repeat the numbers).
- **SARSOP's operating point barely moves with its prices or prior** (41-44% detected across a 40-fold range of the prior). So the usable dial for a practitioner is a threshold on the belief, not the reward. Tag it post hoc and give it one sentence; source `curves2_mozilla_*` and `d76_dial_*`.
- **Limitations, each in one line with its cause:**
  - the simulator is the author's own model;
  - the prices are assumed (swept in the appendix);
  - the headline drift is a post hoc refit (the pre-registered fit agrees);
  - the offset remedy was designed on the world it fixes;
  - 111 of 712 cached solves stopped at their time limit rather than at the target gap; the two headline solves converged (0.05% gap). `solution_manifest.csv` lists which;
  - the real samples are small (25 IBM incidents; 88 held-out regressions).

**Where:** `paper/CLAIMS.md` ("Not claimed", E3, E7); `solution_manifest.csv`; `iter5r_findings.md` §10 and §11.

**Leave out:** a second retelling of the numbers from §5 and §6. Refer to them.

### §8 Related work (about 220 words)

**For:** the grader ("adequacy of references").

**Cover:**
- sequential tests and change detection (Wald, Page, Lorden, Shiryaev, GLR);
- staged-rollout research (Zhao et al., Li et al., Pritchard et al.);
- production systems (Meta, Google);
- performance change-point practice and the Mozilla dataset (Besbes et al.);
- POMDPs for stopping and inspection.

For each group, one sentence on how this work differs.

**Where:** `paper/refs.bib` (verify the entries marked UNVERIFIED); `research_notes/` (related-work notes).

**Leave out:** definitions already given in §3.

### §9 Conclusion (about 80 words)

**Cover:** the answer to the research question in words, the main limit, and one next step: fit the observation model to real latency, or let the planner act on raw values.

**Leave out:** numbers. They are in the abstract, §5 and §6.

### After the body

- **References:** IEEE style; cite the software (SARSOP, its binary build) and the datasets.
- **AI-use disclosure:** required. The facts are in `paper/AI-DISCLOSURE-FACTS.md`. Keep it short enough to fit whether or not it counts toward the limit.
- **Appendix:** as listed under "Floats" above, if staff allow one.

## Before you submit

- Check every quoted number against `paper/NUMBERS.md` and the file named here.
- Set `\finaltrue` in `main.tex`; the build then fails on any `\note` left in.
- Tag each result once with its status: pre-registered, planned or post hoc.
