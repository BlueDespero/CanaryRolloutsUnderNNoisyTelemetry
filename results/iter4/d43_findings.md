# Wider alphabet shortlist (D43): findings, 15 Nov 2026

**Question:** in iteration 3, four scenarios chose the looser of the two "slight" lines offered (α = 0.4). Would an even looser line do better?

**Change:** per shape, the 2 most informative lines plus the next looser one (7 candidates per scenario instead of 5). Everything else as in iteration 3. Numbers: `results/iter4/tables.md`. Margins are SARSOP minus the best tuned rule, in outage-minutes per 100 releases, ± a 95% paired interval.

## Sweep (22 scenarios): no gain

- **Unchanged:** 18 scenarios pick the same alphabet as before, with identical results.
- **Looser line picked:** 4 scenarios pick a looser line on the tuning episodes:
  - main drift 0.10: 0.3 → 0.5;
  - silent share 0 at drift 0.10: 0.3 → 0.5;
  - silent share 0.7 at drift 0.10: 0.3 → 0.4;
  - 1e5 requests at drift 0.05: 0.2 → 0.4.
- **Effect on the evaluation episodes:** the margin over the best rule stays the same or gets slightly smaller:
  - main drift 0.10: +3.67 → +3.40;
  - silent 0: +4.37 → +4.20;
  - silent 0.7: +2.23 → +2.16;
  - 1e5 requests: +2.01 → +1.99.
- **Conclusion:** the looser lines win the tuning by chance (200 tuning episodes per health state). SARSOP still beats the best tuned rule in all 22 scenarios.

## Misspecification (28 worlds): less robust

- **Wins:** SARSOP beats the best rule in 25 of 28 worlds (26 in iteration 3). 3 losses lie beyond their 95% interval (2 before).
- **Drift 0.10 main (now α = 0.5):** SARSOP's margin shrinks in 12 of 14 worlds, by 0.1–0.5. Examples:
  - P(bad) 0.30: +4.53 → +4.11;
  - weaker regression: +2.43 → +1.96;
  - wrong healthy baseline: −1.23 → −1.76 ± 1.16.
- **Reverse case** (SARSOP planned as if metrics were clean, true world noisy): the clean world now picks a "moved line" at 0.2 instead of a slight level at 0.3.
  - drift 0.05: +1.79 → −0.69 ± 0.63;
  - drift 0.10: −1.21 → −5.18 ± 0.73.
- **Drift 0.05 main:** unchanged (it keeps α = 0.3).

## Real data (four Wikimedia weeks)

- **Loose latency flags misfire most:** the looser the line, the more often it fires on real healthy windows. At drift 0.10:
  - α = 0.5 fires 68–99% on real windows against about 50% simulated;
  - the fixed 9 labels fire 1.7–11% against 3.4%.
- **Steady slowdown:** 3 of 4 weeks show the canary 5–8% slower than main (D37).
- **Note (15 Nov, after D47):** `results/iter4/real_false_alarms.csv` now checks the headline alphabets (iteration 3's, D47): at drift 0.10, α = 0.3 fires 22–80% on real windows against 32–45% simulated. The α = 0.5 rates above come from the earlier run; `CANARY_ALPHABETS_DIR=results/iter4` reproduces them.

## Reading

A wider label search adds no measurable gain in the assumed world and costs robustness when the world differs. Looser lines fit the assumed noise more tightly. The paper reports iteration 3's protocol (D47, decided 15 Nov).
