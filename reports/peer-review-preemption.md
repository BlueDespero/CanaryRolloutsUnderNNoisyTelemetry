# Questions reviewers are likely to ask, and how ready we are (25 Nov 2026)

Who reads the paper:
- **Graders** use the 120-point rubric. Six of its ten quality criteria are about clarity. The four about substance are appropriateness of the approach, analysis, discussion with limitations, and prior work.
- **Two classmates** each write a one-page review "in the spirit of a real conference review".

This file lists the questions they are most likely to raise. For each one it gives the evidence we already have, the gap, and what would close it. These are notes for the student, not text for the paper.

Labels for the fix:
- **F (frame):** answered by wording or a sentence in the paper. The words are the student's.
- **T (table):** a table or figure from results we already have.
- **E (experiment):** needs new runs.

Readiness:
- **Ready:** the evidence exists.
- **Partial:** some evidence exists, but a reviewer could still push.
- **Open:** no answer yet.

## The five that matter most

1. **"SARSOP wins only in your own simulator. On real incidents the simple rules do as well or better."** This is the main weakness, and D68 confirmed it under fair calibration. Fix: report it as a limitation, with a tested explanation (items 1 to 3 in the table below). The one experiment that could change it is the onset model (E1).
2. **"The margin is small: 1.4 outage-minutes per 100 releases."** It needs to be put in practical terms: SARSOP ships about 60% fewer mild bugs, ships 7 minutes sooner, and gets 95% of the attainable gain against the SPRT's 82%. Fix: T2.
3. **"Too much was decided after seeing results."** Several analyses are post hoc (D55, D58, D61-D68). Everything is labelled, but there is no one place showing which result is which. Fix: T1, an analysis registry.
4. **"Static health is unrealistic."** Bugs can start partway through a rollout. This is the assumption the IBM result points at. Fix: F plus the diagnostic below, or E1.
5. **"Could someone reproduce this, and what does it cost to run?"** The pipeline is in the repository, but the paper has no compute or reproducibility statement. Fix: T3.

## Full list

| # | Likely question | What we have | Readiness | Fix |
|---|---|---|---|---|
| 1 | Does SARSOP work on real data? | T2 plus D68 V1-V3 and step 3: no variant beats most tuned rules. The usual pattern is fewer false alarms and fewer detections | Open (negative) | F: honest limitation; E1 onset model; E2 second labelled benchmark |
| 2 | Why does it lose there? | Diagnostic below: partial support for the onset explanation (built-up confidence), but SARSOP also detects less from the incident start | Partial | T4: diagnostic table; F |
| 3 | Is IBM even a canary test? | Each data centre against the other six. Real incidents, but no release and no staged traffic | Partial | F: say what IBM is and is not |
| 4 | Is the margin practically meaningful? | Ladder: mild bugs shipped 1.9% vs 5.2% (tuned SPRT); minutes to ship 26 vs 33; 95% vs 82% of the attainable gain | Ready (numbers) | T2: per-1,000-releases table |
| 5 | Static health and no onset mid-rollout | D16: fault-injection data shows no delayed onset; IBM suggests otherwise | Partial | F; E1 |
| 6 | The prices are made up | 18-scenario price sweep, Pareto plot, outage-minute units, 1% and 5% P(bad) | Ready | F |
| 7 | Discretising observations loses information (why not POMCPOW?) | Value ceiling: SARSOP reaches 95% of the attainable gain, so at most 5% is left to recover | Ready | F: cite the ceiling |
| 8 | SARSOP got its symbol cut-offs tuned: is that an unfair edge? | Ladder: SARSOP on the fixed 9 symbols still beats the tuned SPRT (+0.94 at the fitted drift) | Ready | F |
| 9 | Were the rules tuned fairly? | Same tuning seed and budget, grids reported, tuned values at a grid edge flagged, documented defaults shown, CUSUM added | Ready | F |
| 10 | Did SARSOP converge? | Bound gaps reported. The offset model did not converge (gap 1.9e-3); a 3-hour run showed that slow convergence does not mean a weak policy | Ready | F: one sentence plus the gaps |
| 11 | QMDP and FIB never ship: is that a bug? | Explained as an iteration 0 finding; ladder row | Ready | F |
| 12 | The planning model and the test simulator are the same: isn't that circular? | 28 wrong-model worlds; 69 wins, 2 ties, 1 loss (now fixed by D61) | Ready | F |
| 13 | The calibration was refitted after a code review | iter5 (pre-registered) gives the same headline: +1.43 vs +1.42 | Ready | F |
| 14 | Multiple comparisons | Holm: 67 of 72 wins remain; TOST on the ties | Ready | F |
| 15 | Real healthy canaries flag 3-5 times more often than simulated (T1) | D61 offset model: Wikimedia false rollbacks drop from 74% to 20% | Ready (post hoc) | F |
| 16 | T3 Firefox has n = 1 | Labelled exploratory; relabel D63 | Ready | F: keep it short or cut it |
| 17 | What do T4, T5 and the Rust and .NET rows say about your method? | Nothing directly. They show that automated alerts are often noise, which is the motivation | Partial | F: present them as motivation, not as method tests |
| 18 | Only one labelled real test of the method (IBM) | T3 is exploratory. A Kayenta-style labelled benchmark (Zenodo 24021904, 200 MB) is now downloadable | Open | E2 |
| 19 | Why a 10% stage in the replays? | Pre-registered choice; never varied | Partial | F; optional E3 (5% and 25%) |
| 20 | Reproducibility and compute | `run_all.py`, seeds, cache, SARSOP version; no compute table | Partial | T3 |
| 21 | Novelty: has anyone done a POMDP for canaries before? | Hedged claim; related-work list in the template | Partial | F: hedge, after a final literature check |
| 22 | Figures readable at two-column size and in greyscale? | Figures fixed on 24 Nov; not checked at final size | Partial | T5: legibility audit |
| 23 | Page budget: too much material for 6 pages | The template has a budget; post-hoc material should be trimmed | Partial | F: move post-hoc rows to one table |

## Diagnostic for items 1-2 (existing IBM runs, no new runs)

"Kept" is the detection share on the pre-registered segments divided by the detection share on the segments that start at the incident. The pre-registered segments include a calm warm-up before the incident. A policy that grows confident of "healthy" during the warm-up keeps less.

| Policy | Headline calibration: from start → with warm-up (kept) | IBM calibration: same |
|---|---|---|
| SARSOP | 23.4% → 8.0% (34%) | 12.6% → 4.6% (36%) |
| Tuned SPRT | 34.3% → 9.1% (27%) | 10.3% → 8.6% (83%) |
| Tuned CUSUM | 35.4% → 9.1% (26%) | 13.7% → 9.7% (71%) |
| Belief threshold B7 | 34.3% → 8.0% (23%) | 10.3% → 4.0% (39%) |

What it shows:
- **Under the IBM calibration:** the two belief-tracking policies (SARSOP and B7) lose about two thirds of their detections to the warm-up, while SPRT and CUSUM lose about a quarter. That fits the built-up-confidence explanation.
- **Under the headline calibration:** every policy loses most of its detections. This is partly because false alarms in the warm-up end runs early.
- **Even from the incident start:** under the headline calibration SARSOP detects less than the evidence-sum rules (23% against 34-35%). So onset is not the whole story.
- **Median delay** from the incident start to a detection:
  - Headline calibration: SARSOP 55 minutes, SPRT 96, CUSUM 94.
  - IBM calibration: SARSOP 58, SPRT 45, CUSUM 48.
  - So "SARSOP catches it sooner" holds only under the headline calibration (`results/iter5r/reviewer_tables.md`).

## Next batch (ordered by value per hour; estimates calibrated on 24-25 Nov)

| Id | Work | New runs? | Wall time | Addresses |
|---|---|---|---|---|
| T1 | Analysis registry: every result with pre-registered or post hoc, date and decision id | no | 30 min | 3, 13, 23 |
| T2 | Practical-significance table per 1,000 releases (mild bugs shipped, healthy rollbacks, minutes, outage-min) | no | 30 min | 4 |
| T3 | Compute and reproducibility table (solve time, policy size, decision time, commands) | no | 45 min | 20 |
| T4 | IBM diagnostic table (above, both segment types, delays) committed as a result | no | 30 min | 1, 2 |
| T5 | Figure legibility audit at 3.5 in column width; greyscale check | no | 1 h | 22 |
| E1 | Onset model: health may turn bad mid-rollout at a fixed hazard (pre-registered, post hoc); SARSOP re-solved; IBM replay plus a simulated cost check | yes | ~5 h (1 h code, 1 h solves, 2-3 h replays) | 1, 2, 5 |
| E2 | Second labelled benchmark: Zenodo 24021904 (180 Kayenta-style fault-injection canaries). Inspect, pre-register, replay SARSOP and the tuned rules | yes | ~4-5 h, if the format fits | 1, 18 |
| E3 | T2 at 5% and 25% stages | yes | ~3-4 h | 19 |
| D | Data-search round on the newly allowed hosts (SRE Workbook offsets, ASOS A/B noise, Treeherder, Chromium perf triage, Netflix and GitHub blogs) | background agents | ~2 h | 15, 17 |
