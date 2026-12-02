# Effect sizes of bad releases: model values vs public evidence (2026-11-24)

Question: are the model's mild ("regression") and critical bug sizes realistic? Units:
error-rate multiple (bad error rate / healthy error rate) and latency increase (% over
healthy mean latency).

## 1. The model's assumed values

Read from `src/canary/models/observation.py` (`TelemetryParams`, the defaults that
`realistic_params` in `scripts/run_iter2.py` inherits; `run_iter2.py` changes only
drift, error-rate variation, silent share, in-flight cost and request count):

| health | error rate | error-rate multiple | latency increase |
|---|---|---|---|
| healthy | 0.1 % | 1x | 0 |
| regression ("mild") | 0.3 % | 3x | +5 % (`latency_increase[1] = 0.05`) |
| critical | 5 % | 50x | +100 % (`latency_increase[2] = 1.0`) |
| silent | 0.1 % (= healthy) | 1x | 0 |

Other settings: silent share 0.3 (main), P(bad) 0.15 with critical:regression about 1:3
(`cm.split_prior`). Latency drift and error-rate variation are fitted separately
(`results/iter5r/noise_fit.json`) and are not effect sizes. The comment in
`observation.py` cites no source for the effect sizes.

## 2. Public sources checked

### 2a. Kayenta AI Canary Judge, Zenodo 22553878 (Apache-2.0, v1.0.0)
Archive `VladStefanDieaconu-kayenta-ai-canary-judge-a3707f5.zip` (290 KB), extracted to
`/tmp/claude-0/-home-user-CanaryRolloutsUnderNNoisyTelemetry/bfb744e2-0555-5a1f-98bb-283206e57925/scratchpad/kayenta_judge/src/`
and read as text only. The generator is `tools/eval_dataset.py`.

Fault families (latency metric = p99 in seconds, base 0.200 s; errors metric = errors/s,
base 0.50/s; 30-minute window, 1-minute steps):

| family | injected magnitude (code) | in error-rate or latency terms |
|---|---|---|
| clean_mean_shift | latency x 1.25-1.45 | +25 to +45 % latency |
| subtle_regression | latency x 1.06-1.085 | +6 to +8.5 % latency |
| variance_increase | noise sd x 6-10 (median unchanged) | no mean change |
| tail_regression | 3-5 spikes at x 2.5-4.0 | tail only |
| gradual_drift | ramp to x 1.30-1.50 over last ~20 % | up to +30 to +50 % latency at end |
| cross_metric_marginal | latency, memory, errors each x 1.018-1.032 | +2 to +3 % per metric |
| healed_transient (PASS) | x 1.5-1.9 for 40-50 % of window, then recovers | +50 to +90 % while degraded |
| no_change / noise_equivalent (PASS) | within +-1.5 % / same distribution | none |

Generalisation families (`GENERALISATION_FAMILY_SPEC`): partial_recovery (x 1.5-1.9, then
a residual x 1.18-1.25), late_transient (step x 1.35-1.55), sustained_excursion (x 1.25-1.45).
No error-rate multiple (5xx or errors/s over a healthy base) is injected for any family
except the cross-metric one, which is 1.8-3.2 %.

Origin of the magnitudes: **invented.** The file comments tie the *statistical gates*
to Kayenta's source (1.05 and 1.25 thresholds), but none of the injected factors cite an
incident, postmortem or dataset. The README says the dataset is "synthetic: parametric
and seeded ... built to embody the known statistical blind spots". Its numbers are
design choices for judge testing, not measured effects.

Verdict on use as evidence: not evidence of real effect sizes. Useful only as a second
synthetic stress test of the same kind as our Iteration 3 misspecification worlds.

### 2b. Netflix sequential regression detection, arXiv 2205.14762
Full text read (pypdf). Case study PlayDelay (time to first frame, ms) at Netflix:
median increased by at least 11 and at most 255 ms; 75th percentile by 51 to 635 ms
(0.99 confidence band). No baseline value is given, so no percentage can be computed.
Verdict: real, measured, but in absolute ms only; no error-rate numbers.

### 2c. Mozilla performance alerts (already fetched: `data/mozilla_perf/alerts_data.csv`)
Source: Besbes et al., arXiv 2503.16332 / Zenodo 15465568 (CC BY 4.0). These are
benchmark-run regressions in CI (not production traffic). Filter used: `single_alert_is_regression`
True and lower-is-better series, 7,538 alerts; the human verdict (triage status) was not
applied, so the figures include alerts later marked invalid. Share of alerts by size of
the percentage change (`single_alert_amount_pct`):

| percent change | share of alerts at or above |
|---|---|
| 5 % | 77 % |
| 10 % | 51 % |
| 25 % | 23 % |
| 50 % | 12 % |
| 100 % | 7 % |

Median 10.1 %, 25th percentile 5.3 %, 75th 22.8 %, 90th 58.7 %, 95th 139 %. Error-rate
multiples are not in this data. Verdict: gives a realistic spread of latency-like changes;
most detected regressions are 5-25 %, a long tail above 50 %.

### 2d. Other arXiv hits (titles and abstracts read, no magnitudes)
- arXiv 2605.28097 (ICAN-Deploy), 2604.08059 (governed capability evolution), 2503.05495
  (Umbilical Choir): no effect sizes in abstracts.
- arXiv 2607.06766 (Prime Video, diff-aware deployment risk): now reachable (HTTP 200);
  reports recall and F1 for predicting risky changes, not effect sizes.
- arXiv 2205.14762 abstract: see 2b.

### 2e. Not reached
- Google CAS / SRE material: sre.google blocked by this environment; skipped as instructed.
- Microsoft safe-deployment paper on arXiv: no match in an arXiv title/abstract search for
  "canary deployment regression" (five hits, listed above). Not found.
- Meta safe-deployment: not found; the Meta Conveyor OSDI '23 abstract (already logged)
  gives change-failure rates, not effect sizes.
- export.arxiv.org: host not resolvable here; used arxiv.org/search and arxiv.org/abs.
- Netflix/Spinnaker canary examples with percentages: no others found (see 2b).

## 3. Verdict on the model's sizes

- **Mild regression, +5 % latency and 3x errors.** The latency part is small. Among
  Mozilla CI alerts, 5 % is about the 25th percentile of detected regressions and 77 % of
  alerts are at least 5 %; Kayenta's "subtle" family starts at 6 %. A +5 % shift is
  therefore realistic but at the **small** end of what gets flagged. The 3x error multiple
  has no public source at all: neither Kayenta (no error-multiple in the errors metric
  beyond 1.8-3.2 %) nor Netflix nor Mozilla gives one. **Unsourced; plausibly a moderate
  bug, not a measured value.**
- **Critical, 50x errors and +100 % latency.** The latency is at the **large** end: +100 %
  is about the 93rd-94th percentile of Mozilla alerts (90th 59 %, 95th 139 %) and Kayenta's
  largest shifts are +45 %, with tail spikes at 2.5-4x. A 50x error multiple (5 % errors)
  is severe; it is a plausible outage-level bug but again has no public source. **Large
  for latency, unsourced for errors.**
- **Silent**: no public source sets a size for a fault with no telemetry change; the model's
  assumption (0 change) is a definition, not a measurement.

Recommendation for the paper: say the sizes are assumptions chosen to span the range;
cite the Mozilla distribution (latency, 5-25 % typical, >50 % tail) as the reference for
latency; state that error-rate multiples have no public source here; keep the
misspecification test worlds (`scripts/run_iter3.py`) as the check that matters, since
they vary the mild size directly. Staff question candidate: do course staff know a public
source for error-rate multiples of production regressions?
