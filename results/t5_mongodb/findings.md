# T5 findings: MongoDB automated change-point alerts triaged as noise (D60)

Pre-registration: `docs/plans/t5-mongodb-preregistration.md`, committed
(228e918) before the triage labels were read. Script:
`scripts/mongodb_alert_noise.py`. Numbers: `alert_noise.csv`. Run 24 Nov 2026.

| Measure | Alerts with a verdict | Noise share | 95% interval |
|---|---|---|---|
| Primary: per alert, false_positive / (false_positive + true_positive) | 15,796 (8,742 noise, 7,054 real) | 55.3% | 46.6-65.6% (cluster bootstrap over commits); Wilson 54.6-56.1% assumes independence |
| Range with the 440 under_investigation alerts | 16,236 | 53.8-56.6% | |
| Suspect series removed (sensitivity) | 15,796 | 55.3% | unchanged: no triaged alert sits on a suspect series |
| Secondary: per (project, commit) group | 1,421 resolved groups of 1,457 | 84.7% (range 82.6-85.0%) | |
| Secondary: legacy perf, hidden / (hidden + acknowledged) | 90,037 | 85.8% | upper bound on noise: "hidden" also covers duplicates |

What it says:
- Over half of MongoDB's automated performance alerts that people
  judged were judged not a real regression; counted per commit, about
  five in six commits that raised alerts were noise. This is within or
  above GitLab's canary range (T4, 27-67%).
- Only 5.5% of the 287,663 change points were ever triaged (271,427 were
  not). The share is about the alerts people looked at, which may not be
  a random sample.
- The share varies a lot by project and year: 96% in 2020 against 50% in
  2021; from 13% (sys-perf-5.0) to 99% (performance-4.4). The pooled
  number hides that spread; the cluster bootstrap interval is wide for
  that reason.
- These are CI benchmark alerts on dedicated machines, not canary
  traffic. As fixed in advance, T5 is evidence that automated alarms on
  code changes are often noise in practice (supporting a real cost for
  wrong rollbacks, D9), not a test of any policy.
