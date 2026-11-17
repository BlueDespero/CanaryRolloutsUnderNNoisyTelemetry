# Mozilla performance-alert dataset, 2026-11-17 (found by Claude's own search, D53 goal)

**Source:** "Mozilla performance time series dataset", Zenodo concept record 14642238 (version 15465568), CC BY 4.0, May 2023 – May 2024; paper arXiv 2503.16332. Fetched `alerts_data.csv` (17.3 MB), `bugs_data.csv`, `README.md` into `data/mozilla_perf/` (gitignored). Not fetched: `timeseries-data.zip` (543 MB, over the 100 MB limit).

**What it is:** Mozilla's automated performance-regression detector (Perfherder, a windowed t-test on CI performance tests) and how its alerts were triaged by people. 5,655 time series, 17,989 alerts in 3,912 alert groups ("summaries"), each with a human verdict. This is CI testing, not a production canary: the measurements come from repeated test runs on Mozilla's infrastructure.

**Privacy:** the CSV contains engineers' names and email addresses (classifier, assignee). They stay in the local file only; nothing personal goes into reports or the repository.

## Verdicts on the 3,912 alert groups (status codes mapped from the README's order)

| Verdict | Groups | Share |
|---|---|---|
| Reassigned (reviewed, passed on) | 1,224 | 31.3% |
| Improvement (not a regression) | 692 | 17.7% |
| Untriaged | 656 | 16.8% |
| Investigating | 565 | 14.4% |
| **Invalid (noise, false positive)** | 488 | 12.5% |
| Won't fix (real, no action) | 158 | 4.0% |
| Fixed | 84 | 2.1% |
| Downstream (same cause as another) | 30 | 0.8% |
| Backed out (change reverted) | 15 | 0.4% |

Of the 2,691 groups with a verdict (excluding untriaged and investigating), **18.1% were judged noise**, and 9.6% ended as fixed, backed out or acknowledged real (won't fix). Of 7,612 single regression alerts, 594 (7.8%) were marked invalid.

## Use for the project
- **A real false-alarm benchmark for a statistical regression detector on noisy measurements:** about one alert group in five is noise even with a t-test and human-tuned thresholds. This supports the paper's premise that fixed statistical gates misfire on noisy telemetry. It is not a canary false-alarm rate per release, and the noise differs from production traffic.
- **Possible extra test after 19 Nov (D54: extra tests only):** replay the saved time series (543 MB, needs the user's OK) through our SPRT and change rules, against Mozilla's verdicts.
- Caveat: "reassigned" and "investigating" hide the final verdict; the status mapping follows the README's listed order (Treeherder's enum order); to verify against Treeherder's source if used in the paper.
