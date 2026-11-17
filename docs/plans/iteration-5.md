# Plan: Iteration 5, test against production data, then freeze (17 Nov 2026)

**Status: approved by the user on 17 Nov 2026 (D54), with these changes to the draft below:**
- **Bad releases:** the main scenario moves to **5%** (from 15%), and all headline results are rerun.
- **Refit, written down before fitting:**
  - Only the healthy-noise settings are refitted: latency drift and error wobble.
  - Fit data: Wikimedia weeks A+B (Oct–Nov 2026) give the main values; IBM's 2 quiet days and the IPFS gateway logs set the sweep's range.
  - Bug sizes, the silent share (30% of bad releases), costs and the wrong-model world definitions (relative to the new main) stay unchanged.
  - Test data, never used for fitting: Wikimedia weeks C+D (Mar, Sep 2026), the IBM incidents, Firefox 151.0 and the GitLab alerts.
  - The split goes in `docs/plans/iteration-5-preregistration.md`, committed by Thu 19 Nov, before any fitting.
- **Two main scenarios:** the fitted drift and twice it, both at 5% bad releases.
- **All three real-data tests** (IBM, Firefox, GitLab) run on the refitted model.
- **IPFS logs:** 3.9 GB streamed once, kept only as per-minute summaries.
- **Old results:** the iteration 3–4 results (15% bad, earlier calibration) are kept as a robustness check.
- **Not in this iteration:** an online solver.
- **Search:** continues until the freeze. Data found after 19 Nov can only be an extra test, not fit data.
- **Freeze:** Mon 30 Nov at the latest.
- **Schedule:**

  | Dates | Work |
  |---|---|
  | by Thu 19 Nov | Pre-registration |
  | by Sat 21 Nov | IPFS and fit |
  | 21–24 Nov | Rerun: sweep, wrong-model worlds, prices, Pareto (about 12–14 h of computing) |
  | 24–26 Nov | Real-data tests |
  | 27–28 Nov | Findings |
  | by 30 Nov | Freeze |

The draft as first proposed follows.

Branch `iter-4` continues (it is merged into `master` up to 16 Nov, D52). **Code freeze Sun 29 Nov**; the paper (30 Nov – 4 Dec) is written by the student.

## Why this iteration

Iterations 1–4 answered "does SARSOP beat tuned industry rules in a credible simulator?": yes, in every scenario, wrong-model world and price setting we tried. The weak point a grader will press on is that **all of those wins are in simulation**. Our real-data checks so far only measure false alarms on healthy Wikimedia traffic. None of 14 real Wikimedia bad releases was visible on the canary, so no policy has ever been tested on a real bad event.

The 17 Nov searches (D53) found three production sources that can close part of that gap, plus published numbers that question one of our assumptions:

| Source | What it has | What it can test |
|---|---|---|
| **IBM Cloud Console** (Zenodo, real production, 2024) | 5-minute windows for 7 data centres: requests per status code, response times; 25 incidents labelled by IBM's own monitoring; 93 downtime windows | Do the rules (and SARSOP's evidence model) fire during **real incidents**, how fast, and how often on real healthy windows? One data centre vs the others stands in for canary vs main |
| **Firefox staged rollouts** (Mozilla, 2026) | Hourly crash counts per version during the 25% → 100% rollout; version 151.0 was held at 0% (a real bad release), 17 other versions for comparison | Would a sequential evidence test have flagged 151.0 earlier than the release managers, without flagging the good versions? |
| **GitLab.com canary alerts** (public incident tracker, 2019–2026) | About 200 canary alerts; of 25 read so far, only 12 were caused by a bad change | How often a real canary alarm is a false alarm, against our simulated false-rollback rates |
| **Published deploy statistics** (Prime Video, a bank, Meta, DORA) | About 2–5% of deploys cause an incident | Our main scenario assumes 15% of releases are bad |
| **IPFS public gateway logs** (Zenodo 7876622, 2022, real production, IPs removed) | Two weeks of per-request status codes and response times | How bursty errors and how wandering latency are in a modern production service: a second real source for the simulator's noise besides Wikimedia (NASA 1995 could then be dropped) |

## Steps

**0. Finish the data search (by Fri 20 Nov).**
- GitLab round 3 classifies all ~200 canary alerts; the IBM download (196 MB, approved) completes; the request-logs agent reports.
- One approval prompt for the remaining hosts the agents need, e.g. github.com (Microsoft's labelled production monitoring set, the AIOps-2018 KPIs), lists.ubuntu.com, the VOID incident database.
- Then the search stops, with a summary in `reports/data-search-log.md`. *Effort:* background; about 2 hours of review.

**1. Real-incident test on IBM data (main step).**
- *What:* turn each data centre's 5-minute windows into the same telemetry our rules see (error count out of requests, latency relative to the other data centres). Run every rule family at its tuned settings and its documented defaults, plus SARSOP's Bayes filter (its estimate of "bad"), over: (a) quiet days, to count false alarms per window; (b) the 25 labelled incidents, to count how many each flags and how many minutes after the start.
- *Why:* the first test of any policy on real bad events. Even though IBM's incidents are not deploys, "does this rule notice a real production problem, and how quickly" is the question a reader will ask.
- *Limits to state:* no deploys, the stand-in canary is a whole data centre, and the incident labels come from IBM's issue tracker, chat and test logs.
- *Effort:* about 1 day of code and review, minutes to run.

**2. Firefox 151.0 replay.**
- *What:* treat each new version's hourly crash count, relative to the version it replaces, as one window of evidence. Run SPRT (B6) and SARSOP's evidence model on it. Report when each would have flagged 151.0, and whether any good version would have been flagged.
- *Why:* the only real staged rollout we have with a known bad release.
- *Limits:* crashes, not server errors; no usage numbers, only ratios between versions; one bad release.
- *Effort:* about half a day.

**3. Real canary false-alarm share (GitLab).**
- *What:* share of real canary alerts not caused by a bad change, by year, set beside the simulated share of wrongly rolled-back healthy releases.
- *Why:* our model's false alarms are simulated; this is a production yardstick.
- *Effort:* about 2 hours (the agent does the counting; Claude checks a sample).

**4. The share of bad releases (decision below).** Depending on your answer, add re-solved scenarios at 5% bad releases for both drifts (about 1 hour in the background), or rerun the headline at 5%.

**5. Freeze (Sun 29 Nov).** A final `/code-review`, tag `paper-freeze`, rerun every table and figure on the tag, merge into `master` with your OK, `/export` the transcript. Choose the paper's main figures (left open on 16 Nov).

## Not planned, and why

- **Modelling the steady canary slowdown** (staff question 21): only if staff ask.
- **An online solver** (POMCPOW): days of work; the tuned labels closed the gap that motivated it.
- **Changing the model to fit the new data** (e.g. new bug types from IBM or Firefox): the new data tests the policies, it does not refit them. Refitting after looking at the test data would make the test meaningless.

## Questions for you before approval

1. **Share of bad releases.** Our model assumes 15% of releases are bad. Production sources say about 2–5% of *deploys* cause an incident (Prime Video ~5%, a bank 2.4%, DORA elite 5%). We chose 15% because a "release" in our model bundles many changes (the parameter report assumed 80–160 changes at 0.1–0.2% bad each), so per-release it should be higher than per-change. We already tested a 5% world without re-solving: SARSOP still wins by +1.6 / +1.9 outage-minutes per 100 releases. Options:
   - (a) keep 15% as the main scenario and add re-solved, re-tuned 5% scenarios beside it (recommended: cheap, nothing else changes);
   - (b) make 5% the main scenario and rerun all headline results (about a day of background runs, every table and figure changes, less margin before the freeze);
   - (c) keep 15% and only cite the evidence in the paper.
2. **Real-data tests (steps 1–3).** These are new experiments after the 16 Nov "freeze prep only" decision (D52). Run all three, only IBM (the strongest), or none?
3. **IPFS gateway logs.** 3.9 GB compressed, over your 100 MB limit. They can be streamed once and condensed to per-minute counts and latency (only a few MB kept), but the full 3.9 GB passes through the container. Download it, or skip it?
4. **Data search end date.** Stop on Fri 20 Nov as proposed, or keep searching until the freeze?

## How we'll know it worked

- All tests pass; new code for the real-data tests has its own tests (e.g. a hand-built window that must and must not fire).
- `results/iter5/` holds per-window false-alarm rates and per-incident detection times (IBM), the Firefox replay, and the GitLab false-alarm share, each in measurable units (% of windows, minutes to detect, % of alerts).
- The findings say plainly where SARSOP's evidence model does or does not beat the rules on real events, including if it does worse.
- The freeze happens on 29 Nov with every figure regenerated from the tag.
