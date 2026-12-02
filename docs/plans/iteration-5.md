# Plan: Iteration 5, refit on production data, retest, freeze

**Status: approved by the user on 17 Nov 2026 (decision D54).** Branch `iter-4`. Freeze by **Mon 30 Nov** at the latest (moved to Sun 29 Nov by D57); the paper (to 4 Dec) is written by the student.

## Why this iteration

- **Iterations 1–4** showed that SARSOP beats tuned industry rules in a simulator, in every scenario, wrong-model world and price setting we tried.
- **The weak point is that all of those wins are in simulation.** The only real-data check so far counts false alarms on healthy Wikimedia traffic. None of 14 real Wikimedia bad releases was visible on the canary, so no policy has faced a real bad event.
- **The 17 Nov data searches (D53)** found production sources that can (a) recalibrate the simulator's noise and (b) test the policies on real bad events.
- **Published production numbers** also say bad deploys are rarer than we assumed: about 2–5%, not 15%.

## What changes, and why

| Change | From → to | Why |
|---|---|---|
| Share of bad releases (main scenario) | 15% → **5%** | Production sources: Prime Video about 5%, a bank 2.4%, DORA elite 5%, Meta 5.4%. The user's decision. The 15% results stay as a robustness check |
| Healthy noise: latency drift and error wobble | Values from Wikimedia (all weeks), Zenodo and NASA → **refitted**: main values from Wikimedia weeks A+B; range from the IBM quiet days and the IPFS logs | Real canary data sets the main scenario; other production sources set the tested range, so disagreement between sources shows as a range |
| Two main scenarios | Drift 0.05 and 0.10 → **the fitted drift and twice it** | Same structure as before ("as measured" and "noisier"), fixed before the fit |
| Unchanged | Bug sizes, silent share (30% of bad releases), costs, the wrong-model world definitions (relative to the new main) | These could only be fitted on bad events, which are the test set. Fitting on them would make the tests meaningless |

## The fit/test split (written down before any fitting)

The split goes in `docs/plans/iteration-5-preregistration.md`, committed **by Thu 19 Nov**, before any fitting.

| Used for fitting only | Used for testing only |
|---|---|
| Wikimedia healthy weeks A+B (Oct–Nov 2026) | Wikimedia healthy weeks C+D (Mar, Sep 2026): real false alarms |
| IBM Cloud: 2 quiet days (Jan 2024) | IBM Cloud: 25 labelled incidents ±90 min: detection and false alarms around them |
| IPFS gateway logs (Mar 2022) | Firefox 151.0 staged rollout (held at 0%) against 17 other versions |
| | GitLab.com: 355 real canary alerts, 2019–2026 |

Data found after 19 Nov can only be an extra test, never fit data.

## Steps

**1. Pre-registration (by Thu 19 Nov).**
- The split above, the exact fitting method, and the test metrics with their pass/fail definitions.
- Committed before any fitting.

**2. Data and fit (by Sat 21 Nov).**
- IPFS: 3.9 GB streamed once, condensed to per-minute counts and response times (running).
- IBM: 196 MB of time slices, condensed to a 5 MB per-window table (done).
- The search continues until the freeze. Newly allowed hosts (17 Nov): GitHub, Ubuntu lists, the VOID incident database, the GitHub and Atlassian status pages.
- Fit drift and error wobble as pre-registered.
- Tests:
  - fitting code: tests on hand-made series with a known answer;
  - real-data tests: a hand-built window that must fire and one that must not.

**3. Full rerun on the new main (21–24 Nov, about 12–14 h of computing).**
- What runs: the one-change-at-a-time sweep, the 28 wrong-model worlds, the 18 price settings, and the speed-vs-harm Pareto points.
- How: SARSOP re-solved and rules re-tuned, with the same protocol as iterations 3–4 (D47).

**4. Real-data tests on the refitted model (24–26 Nov).**
- **IBM incidents:**
  - Setup: one data centre against the other six stands in for canary vs main. Every rule family at its tuned settings and its documented defaults, plus SARSOP's estimate of "bad", runs over the test windows.
  - Report: false alarms per window, the share of the 25 incidents flagged, and minutes from incident start to the first flag.
  - Limits: incidents are not deploys; the stand-in canary is a whole data centre.
- **Firefox 151.0 replay:**
  - Setup: each version's hourly crash count, relative to the version it replaces, is one window of evidence.
  - Report: when SPRT and SARSOP's estimate would have flagged 151.0, and whether they flag any good version.
  - Limits: crashes, not server errors; no usage numbers; one bad release.
- **GitLab false-alarm share:**
  - Report: the share of real canary alerts not caused by a bad change, by year (33–55% were changes), set beside the simulated share of wrongly rolled-back healthy releases.

**5. Findings (27–28 Nov).**
- `results/iter5_findings.md` and tables in measurable units: % of windows, minutes to detect, % of alerts, outage-minutes per 100 releases.
- They state plainly where SARSOP does worse, if it does.
- The old 15% results are reported as a robustness check.

**6. Freeze (by Mon 30 Nov; Sun 29 Nov per D57).**
- Final `/code-review`, tag `paper-freeze`, regenerate every table and figure on the tag, merge into `master` with the user's OK, `/export` the transcript.
- Choose the paper's main figures.
- **If not done in time:** if the new headline is not finished and checked by the freeze, the paper keeps the current results and reports the finished parts as extra checks.

## Not in this iteration, and why

- **Online solver (POMCPOW):** about 2–3 days of code and a day of computing for probably a small gain; the tuned labels already closed most of the gap. Named as future work.
- **Fitting bug sizes from the new data:** the bad events are the test set.
- **Modelling the steady canary slowdown:** only if staff ask (staff question 21).

## How we'll know it worked

- All tests pass, including the new ones for the fitting and real-data code.
- The pre-registration file's commit comes before the fit's commit in git history.
- `results/iter5/` holds the refit values, the rerun results, and the three real-data tests, each with its measurable units.
- Every paper table and figure regenerates from the `paper-freeze` tag in one command.
