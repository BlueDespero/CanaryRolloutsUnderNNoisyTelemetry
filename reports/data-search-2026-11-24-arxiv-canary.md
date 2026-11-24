# arXiv search for healthy canary-vs-baseline offsets, 24 Nov 2026

Question: how far does a HEALTHY canary's latency or error rate sit from its baseline in production (Wikimedia: steady 5-8% latency offset)? Also: canary false-positive rates and the canary traffic share.

## Queries (arxiv.org/search, size=50, searchtype=all)

| Query | Hits |
|---|---|
| canary analysis | 104 |
| canary deployment | 29 |
| canary release | 31 |
| automated canary | 14 |
| progressive delivery | 333 |
| deployment safety | 3,983 (too broad, not read) |
| A/A test latency | 2,535 (too broad, not read) |
| baseline canary comparison | 2 |
| safe deployment cloud | 81 (none relevant) |
| progressive delivery canary | 3 |
| canary rollout microservices | 1 |
| gradual rollout regression detection | 1 |
| blue-green canary rollback | 1 |

Almost all hits were about the word "canary" in other senses (LLM privacy canaries, telescopes, ASR models, Canary Islands). Six hits were about software canary releases; I downloaded and read all six as text (PDFs kept in the scratchpad, never executed).

## Papers read

### 2205.14762, Lindon, Sanden, Shirikian (Netflix), "Rapid Regression Detection in Software Deployments through Sequential Testing"
- Closest topic match. Real canary data, but the only numbers are for two regressions, not healthy releases.
- Sec. 4.1: a PlayDelay regression; "The median value of PlayDelay increased by at least 11 and at most 255 milliseconds in arm B, while the 75-percentile increased by at least 51 and at most 635 milliseconds (0.99 confidence interval)". The sequential p-value fell below 0.01 after about 65 s.
- Sec. 4.2: a playback-failure bug; p-value below 0.01 "in a mere 11.08 seconds". Axis ticks omitted for confidentiality.
- Discussion: fixed-n tests used for continuous monitoring give "an unacceptable number of false positives" (Appendix E, a simulation, no field rate).
- Verdict: no healthy offset, no field false-positive rate. Gives only regression effect sizes in ms (bounds, not rates).

### 1905.10493, Zhao, Liu, Deb (Uber), "Safely and Quickly Deploying New Features with a Staged Rollout Framework Using Sequential Test and Adaptive Experimental Design"
- Sec. on results (Tables III and IV): "all the three algorithms achieve false positive rate below 0.05 for A/A tests, and power above 0.9 for A/B tests". The A/A test is a simulation: user data randomly split by hashing user ID (Fig. 1, one week of sample data, three metrics).
- Verdict: the false-positive rate is the nominal test level (alpha 0.05) of a simulated A/A split, not a measured canary false-alarm rate. No healthy offset (A/A split by user hash has zero true offset by construction). Stage shares are relative sample sizes, not given as a canary percentage.

### 2503.05495, Malekabbasi, Pfandzelter, Bermbach, "Umbilical Choir: Automated Live Testing for Edge-To-Cloud FaaS Applications"
- Sec. on the evaluation: first stage exposes "5% of client requests" to the canary; later stages A/B 50-50, then 10%, 50%, 90% (three gradual stages). Rolled back if errors or execution times exceed "a specified threshold".
- Intro quotes 1-5% as typical canary traffic ("running a small percentage, e.g., 1-5% of the traffic").
- Verdict: only the traffic share (5% first stage; 1-5% typical). No offset or false-alarm numbers.

### 2110.08588, Carroll, Anand, Guo (Coursera), "Preproduction Deploys: Cloud-Native Integration Testing"
- Describes canaries of "1% or 10% of the production traffic" and error budgets (SLO 99.95% leaves 0.05% errors, about 20 minutes a month). Also "Works for Me" bugs from environment differences, "about 4% of all bugs" (citing another source, not a canary measurement).
- Verdict: traffic share only (1-10%). No offset or false-positive measurement.

### 2508.11867 and 2611.02251 (checked by text search and abstract)
- 2508.11867 (AI-augmented CI/CD): conceptual pipeline, no field measurements of canary offsets found by keyword search.
- 2611.02251 (retrain, alert or rollback for ML under concept drift): about model drift, not service latency or error canaries. Not relevant.
- Others in the listings (ICAN-Deploy 2605.28097, MANATEE 2601.14009, 2609.00406, 2604.08059) are about agents, Open RAN xApps or governance; only titles and abstracts seen, not read in full, no sign of production canary telemetry.

## Verdict

No arXiv paper found gives (a) a healthy canary-vs-baseline offset in latency or error rate, or (b) a field false-positive rate of canary verdicts on healthy releases, or (c) the share of canary failures that were not real. What exists:
- Traffic shares: 1-5% typical, 5% first stage (2503.05495); 1% or 10% (2110.08588). Wikimedia's canary share of about 1.2% fits.
- Regression effect sizes: Netflix median PlayDelay +11 to +255 ms (2205.14762).
- Nominal A/A false-positive level 0.05 in simulation (1905.10493), not a field rate.
The industrial canary-analysis literature with real numbers (Google CAS, Netflix Kayenta posts, Gandalf) is on non-arXiv hosts, already logged as blocked or dead ends. The 5-8% Wikimedia offset therefore remains the only measured healthy-canary offset in hand; this search adds no competing value. A/A latency literature (cloud instance spread, 0.1-20%) is already logged from earlier searches.
