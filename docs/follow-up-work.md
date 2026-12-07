# Follow-up work after the paper

This file lists work we chose not to do, or could not do, before the paper deadline (4 Dec 2026, grace to 7 Dec). For each item it gives:
- what the work is;
- why it matters;
- why it was not done;
- what already exists;
- a rough cost.

Sources are decision numbers in `docs/decisions.md` and dates from the working conversations. Collected 4 Dec 2026 from the decision log, the improvement reports in `reports/`, and the conversation transcript of 30 Nov – 4 Dec. Earlier conversations were checked only through the decision log.

"Rerun everything" below means: re-solve SARSOP for every setting, re-tune every rule, and recompute every table and figure. The pipeline does this (`scripts/run_all.py`), but it takes about a day of compute on 4 cores.

---

## 1. The model

### 1.1 Latency noise with the right level and offset (revised 7 Dec)
- **Revised after the D109 diagnosis:** the larger problems are a steady canary-vs-main offset (removable with a pre-deployment comparison) and a noise level that changes from week to week (week C: spread 0.080 against the fitted 0.034). Fit the noise per service and per period, with the offset removed, before changing the shape. The original item follows.

#### Original item: latency noise with the right shape
- **What:** replace the Normal latency noise with one of these:
  - a two-part mixture (a "contaminated Normal": most windows from the fitted Normal, τ = 0.0344, and a small share ε, say 2–5%, from a much wider Normal, the jumps);
  - a hidden "noisy period" switch that stays on for several windows. This is one more hidden variable in the state. SARSOP could then learn to discount latency while the switch is on.
- **Why:** the Normal model has the right overall spread but too few large jumps. Real calm latency crosses the flag line 3 to 5 times as often as simulated (T1). This is the main reason given for the weak real-data result (Discussion), and the cause of forest loss A (latency drift 10 times the fitted value).
- **Why not now:** it changes the observation model, so it needs a rerun of everything. On 4 Dec the user chose to keep the Normal and only flag the shape problem in the paper.
- **First step (about 15 minutes, descriptive):**
  1. Fit the Normal, a Student-t and the mixture on the Wikimedia fit weeks.
  2. Score each on the held-out weeks: the log-likelihood, and whether it reproduces the 3–5× flag rate.
  3. Check whether jumps cluster in time. Clustering favours the switch over the mixture.
- **Exists:** a Student-t with 3 degrees of freedom (D86) and per-series noise calibration (D83). Both were tried on the old real-data replays (a day before the code change) and not rerun after D96. Neither made SARSOP clearly better. D20 ruled out AR(1) noise early on; the switch would reopen it.

### 1.2 Users exposed, not only bad requests
- **What:** make the objective count how many users a bad release reaches, not only the bad requests they get. Options: a price per newly exposed user (D102), or a hard cap such as "no mild bug past 25% unless the evidence is strong".
- **Why:** SARSOP lets 45% of mild bugs reach 50% of users, against 14% for the SPRT. Engineers would not accept that. A price of 0.1 brings it to 14% at almost no cost in speed (D102).
- **Why not now:** the price was tested in the main setting only. Making it the main model needs a rerun of everything, and the price value is a guess.
- **Exists:** `scripts/exposure_price.py`, `results/iter5r/exposure_price.csv`.

### 1.3 The 1% check as part of the model (mostly answered, D107)
- **What:** plan with the check built in, instead of forcing a hold onto the solved policy (D103, D104).
- **Status:** D107 built the 32-state model ("1%, not yet watched") and solved it for its upper bound. SARSOP with the forced hold reaches 99.6% of that bound on the 16-symbol set, so building the check in could gain at most 0.4% of the gain. What remains is re-running the robustness settings with the 32-state model, which would change little.
- **Exists:** `scripts/first_look.py`, `first_look_robustness.py`, `first_look_main.py`, `first_look_bound.py`.

### 1.4 Releases that turn bad mid-rollout, and silent bugs revealed by users
- **What:**
  - an onset hazard, so health can change during a rollout (D16 ruled it out; D69 built E1 post hoc);
  - human bug reports that slowly reveal silent bugs (D31, closed as future work in D59).
- **Why:** real incidents often start mid-rollout. Silent bugs are 30% of bad releases, and today nothing can catch them.
- **Why not now:** D16 kept health static. The onset model was dropped from the real-data section once the replays started at the code change (D96).
- **Exists:** the E1 onset model (hazard 0.002 per window) and its IBM and simulation results.

### 1.5 A hidden canary offset
- **What:** a hidden, steady latency offset between canary and baseline, fitted per deployment.
- **Why:** forest loss B (a canary 5.3% slower for every release, post hoc). A steady offset and a mild bug's latency look the same, so the model needs another way to tell them apart, such as a pre-deployment comparison.
- **Why not now:** the 56-state model was built post hoc (D61). It is not in the paper, and its step was not rerun at the freeze (D85).

### 1.6 Latency in the harm measure
- **What:** count slow requests as harm, not only failed ones.
- **Why not now:** it needs a rerun of everything. The user rejected it on 3 Dec (D89).

### 1.7 Prices from real costs
- **What:** set the reward prices (false rollback, waiting, harm) from incident and engineering-time costs, instead of assuming them.
- **Why:** the prices are assumed (Discussion). The appendix price sweep shows the lead holds over a range, but not where real teams sit.

---

## 2. Solvers

### 2.1 An online solver on raw telemetry
- **What:** POMCPOW or DESPOT acting on the raw numbers instead of the 9 or 16 symbols. This was the plan's stretch goal.
- **Why:** on real data, raw numbers rank regressions better than symbols (AUC +0.057 [+0.013, +0.101], D76). Symbols throw information away.
- **Why not now:**
  - POMCPOW is Julia-only (D1: Python). `pomdp_py` works only in WSL on this machine.
  - In simulation the expected gain is small: the improvement report put it at 0.48–0.63 outage-minutes per 100 releases (`reports/Improving the canary POMDP paper.md`, in the units used before D89). The gain would show mostly on real data.
- **Exists:** the D76 raw-number filter, which runs SARSOP's plan on raw numbers.

### 2.2 A robust POMDP and adversarial failure search
- **What:** a policy that optimises for the worst model in a set, and a search for the worlds where SARSOP fails worst (AfDM §14.5).
- **Why not now:** there is no Python solver for robust POMDPs, and it was out of scope. The 28 wrong-model worlds are the textbook's robustness analysis (AfDM §14.3).

### 2.3 Exact per-stage grid value iteration
- **What:** an independent upper bound, as a check on SARSOP.
- **Why not now:** dropped in D3. SARSOP's own gap is under 0.05% in the main model (0.38% at worst).

---

## 3. Evaluation

### 3.1 Real staged rollouts with several stages
- **What:** test on real canary rollouts that progress through stages, with labels saying which releases were bad.
- **Why:** every real test here has one stage (a before and an after). That tests detection, not when to move to the next stage, which is where SARSOP's simulated lead comes from (Discussion).
- **Why not now:** no public dataset has this. Many data searches (D44, D51, D53, D67) found none. It needs an industry partner.
- **Partial substitute done (D109):** simulated staged rollouts reading real Wikimedia canary latency noise, with injected bugs (`scripts/staged_real_noise.py`). The lead survives on the 16-symbol set and is not distinguishable on the 9-symbol set, but every latency-reading policy wrongly rolls back 7-12% of healthy releases. Next steps: real error counts from a service with more errors per window, and recalibrating latency noise per service before a rollout.

### 3.2 More labelled real regressions
- **What:** more labelled cases than the 208 real regressions and 496 noise alerts we have now, to gain statistical power.
- **Why:** a difference of a few points in noise flagged cannot yet be told from chance.
- **Candidates already found:**
  - Chromium alerts that were filed as bugs against ignored ones (T9, D73);
  - .NET auto-filed performance issues (D65);
  - MongoDB CI change points (T5, D60).

### 3.3 A release-linked outage dataset
- **What:** the IBM Cloud outage test was run, then left out of the paper. Outages have many causes besides releases (D95).
- **Next:** a dataset that links incidents to the releases that caused them.

### 3.4 Analyses not redone after the first-look change (D104)
These still use SARSOP without the 1% check:
- the matched mild-bug trade-off (D81). The paper's sentence "5–10 minutes sooner at the same share of mild bugs shipped" comes from it and needs either a rerun with the check or a note;
- the robustness comparisons on the 16-symbol set (D104 re-scored only the 9-symbol set);
- the appendix ladder (`value_ceiling`);
- the CUSUM, points-table and tuning-seed analyses (D57);
- the exposure price (D102).

Each is cheap (minutes to an hour), because the solved policies are cached.

### 3.5 Freeze steps not rerun (D85)
- **What:** `d61_offset`, `d68_ibm`, `e3_stage_run`, `d76_traces` and the D76 IBM replay. Their committed outputs are kept; none is in the paper's body.
- **Why not now:** each takes longer than the time between container restarts (1 to 8 hours).

### 3.6 A finer P(bad) curve
- **What:** more points on the share of bad releases. The paper has 1%, 5% and 15% (D62).
- **Cost:** 10 scenarios, 2–4 hours.

### 3.7 The best rule picked after the fact
- **What:** the robustness comparisons pick the best rule after seeing the results, which favours the rules. A pre-registered single rule per setting would be cleaner.

---

## 4. Housekeeping after the deadline (needs the user's OK)
- Make the repository public. This needs a privacy and licence check first: the SARSOP binary stays out of the repo.
- Tag `paper-freeze` and merge `iter-4` into `master` (D52, D59).
- Export the conversation transcripts for the AI-use disclosure (`/export`).
- The Section III and Section II prose fixes the student deferred on 4 Dec are paper work, not follow-ups. They are listed in the Section III review.
