# Wikimedia public Grafana: canary-vs-main feasibility (13 Nov 2026)

Source: grafana.wikimedia.org, anonymous read, Prometheus API via `/api/datasources/proxy/uid/<uid>/api/v1/`. About 40 GET requests, User-Agent `canary-pomdp-research/1.0`. Code: `scripts/wikimedia_canary.py`; data: `data/wikimedia/week_{a,b}.csv` (gitignored); statistics: `results/realism/wikimedia_canary_summary.csv`. Weeks: a = 29 Oct to 5 Nov 2026, b = 5 to 12 Nov 2026; 1,984 and 1,983 usable 5-minute windows.

## Verdict

- **(a) Calibrate drift and over-dispersion of the canary-vs-main difference: yes.** Real production, real canary pods, thousands of windows.
- **(b) Per-window false-alarm check for our policies: yes**, with care. Replay the windows through the static gates and our filter and count false alarms per window on healthy releases. Windows hit by incidents (both fleets move together) must be reported separately.
- **(c) Whole-rollout replay: not directly.** There is no labelled good/bad outcome, no stage schedule (the canary share is a fixed ~1.2%, not 1/5/10/25/50/100%), and deploy times are only recoverable by hand from SAL or pod-hash churn. It gives healthy-release noise, not fault effect sizes. Fault injection on top of the real noise is possible.

## 1. Labels and metrics

Useful labels: `release` (canary, main, next), `kubernetes_namespace`, `site` (codfw, eqiad), `kubernetes_pod_name`, `pod_template_hash`, `envoy_http_conn_manager_prefix`, `envoy_response_code_class` (1 to 5). Most series carry dozens of egress prefixes. **User-facing ingress is `ingress_https_canary` for the canary pods and `ingress_https_main` for the main fleet** (`ingress_https_next` for release="next"). Without the prefix filter the sums mix in egress calls and are wrong.

```
SEL = kubernetes_namespace="mw-web", envoy_http_conn_manager_prefix=~"ingress_https_(main|canary)"
requests: sum by (release) (increase(envoy_http_downstream_rq_total{SEL}[5m]))
5xx:      sum by (release) (increase(envoy_http_downstream_rq_xx{SEL, envoy_response_code_class="5"}[5m]))
latency:  sum by (release) (increase(envoy_http_downstream_rq_time_sum{SEL}[5m]))
        / sum by (release) (increase(envoy_http_downstream_rq_time_count{SEL}[5m]))     (ms)
```
`_bucket` also exists (not used: the model uses mean latency). Only mw-web was probed; mw-api-ext has the same labels but was not queried (budget).

## 2. Retention (canary ingress series present at probe dates, 6-hour windows)

| Datasource | Data present | No data |
|---|---|---|
| default thanos (000000026) | 2026-10-20, 10-01, 09-01, 06-01, 2026-01-01, 2025-11-20, 2025-10-10 | 2025-09-01 |
| thanos-downsample-5m | 2026-10-01, 06-01, 2026-01-01, 2025-11-20 | 2025-09-01, 2025-06-01 |
| thanos-downsample-1h | 2026-01-01, 2025-11-20 | 2025-09-01, 2025-06-01, 2025-03-01, 2024-11-01, 2023-11-01 |

So roughly 13 months for this series on all three datasources; the cut-off lies between 2025-09-01 and 2025-10-10 (the series may simply start then; not bisected further). Weekly query_range at step 300 on the default datasource worked fine.

## 3. Canary share (canary / (canary + main) requests, per 5-minute window)

Mean 1.18% (week a) and 1.27% (week b); window-to-window SD 0.13 and 0.10 percentage points. Stable at about 1.2%: about 212 req/s against about 15,200 req/s for main at a midday sample. It is a fixed fleet slice (22 canary pods in one probe against 1,700+ main), not a staged ramp. The canary serves real user traffic through the same ingress as main.

## 4. Noise of a 5-minute window (mw-web)

| Statistic | week a | week b |
|---|---|---|
| canary n per window, median (min) | 58,757 (13,076) | 55,255 (28,445) |
| main n per window, median | 4.94 M | 4.29 M |
| 5xx rate, canary / main (pooled) | 1.63e-4 / 1.72e-4 | 1.31e-5 / 1.29e-5 |
| canary 5xx per window, mean; share of windows with zero | 9.7; 52% | 0.72; 63% |
| Pearson dispersion, canary 5xx, all windows | 482 | 5.4 |
| same, excluding windows where main 5xx rate is above its 95th percentile | 1.40 | 1.30 |
| correlation of per-window 5xx rate, canary vs main | 0.98 | 0.82 |
| SD of log mean latency, canary minus main (drift tau) | **0.099** | **0.032** |
| same, robust (MAD-based) | 0.056 | 0.028 |
| same, from first differences (detrended) | 0.049 | 0.021 |
| SD of log mean latency, canary alone | **0.180** | **0.108** |
| same, from first differences | 0.079 | 0.031 |
| correlation of log mean latency, canary vs main | 0.86 | 0.95 |
| mean latency canary / main (ms) | 217 / 218 | 175 / 166 |

Reading:
- **Over-dispersion is mostly incidents, shared by both fleets.** The all-window dispersion of 482 comes from outage minutes (e.g. 29 Oct 20:10 and 2 Nov 16:20 UTC, main 5xx rate 1 to 2%) that hit canary and main alike. In calm windows dispersion is about 1.3 to 1.4, close to Binomial. Healthy-window over-dispersion should therefore be small (about 1.3), with rare common-mode bursts that a canary-vs-main comparison cancels and an absolute threshold does not.
- **The difference cancels shared wobble.** Drift tau of the difference is 0.03 to 0.10 (robust 0.03 to 0.06), against 0.11 to 0.18 for canary alone. Our assumed 0.10 matches the noisy week and is about 3x too high for the quiet week. A reasonable calibrated value is 0.03 to 0.06, with 0.10 as the pessimistic case.
- **5xx are near zero.** The canary 5xx rate is 1.3e-5 in a normal week (0.7 per window of 55k requests); more than half of windows have none. These are Envoy-observed response codes at the ingress, so user-facing; I did not split by code, so overload 503/504 and code-bug 500s are not separated. With such a low base rate, a 5xx gate at this canary size has power only against loud faults.
- **Mean latency is 150 to 220 ms** (heavy-tailed, includes slow uncached requests); I did not compute quantiles.

## 5. Deployments

- **Pod hashes:** `pod_template_hash` on canary series changes constantly (about 70 distinct hashes in one week at hourly resolution, many lasting an hour or less). This includes config-only helmfile applies and restarts, so it is a noisy proxy for "a new version reached canary". Version strings are not a label on these series.
- **Grafana annotations (`/api/annotations`):** returned only alert state changes (MariaDB lag, Total Blocking Time); a `tags=deployment` query returned nothing. Not usable.
- **SAL (`sal.toolforge.org/production?d=2026-11-10`, HTML, 200):** timestamped lines such as "23:42 Started scap sync-world: Backport for gerrit:1368407 ..." followed by "23:52 Finished ...", plus helmfile START/DONE entries. Parsing day pages gives deploy and backport times (and reverts when worded so). No JSON API (`/api/v1/...` is 404). With the existing train-stats data, a few dozen real deploy times are recoverable; matching them to canary-vs-main windows is feasible but manual, and the canary exposure is still ~1.2%, not a staged ramp.

## Caveats

- `increase()` extrapolates at window edges, so counts are non-integer (5xx counts are rounded); about 1.7% of windows are missing and dropped.
- Two weeks only, one with incident minutes; week b is the more typical picture.
- The canary here is not a rollout stage: canary pods run the next build or config on ~1.2% of traffic continuously and main is the same code most of the time. The measured difference is mostly noise plus brief version skew, i.e. a null (healthy) distribution.
- Anonymous Grafana may rate-limit; the script makes 8 requests the first time and caches.
