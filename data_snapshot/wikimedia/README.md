# Wikimedia canary-versus-main telemetry (snapshot)

These four files are the real data that the noise sizes $\kappa$ and $\tau$ were
fitted to and tested on (Iteration 5, `docs/plans/iteration-5-preregistration.md`).
They are committed so that the fit can be checked after Wikimedia's metrics
store has dropped the raw series.

| File | Range (UTC) | Fetched | Role (pre-registered, D54) |
|---|---|---|---|
| `week_a.csv` | 29 Oct to 5 Nov 2026 | 13 Nov 2026 | fit |
| `week_b.csv` | 5 to 12 Nov 2026 | 13 Nov 2026 | fit |
| `week_c.csv` | 9 to 16 Sep 2026 | 14 Nov 2026 | test |
| `week_d.csv` | 11 to 18 Mar 2026 | 14 Nov 2026 | test |

## Source

Wikimedia's public Grafana (`https://grafana.wikimedia.org`), anonymous read,
Prometheus `query_range` through the Thanos datasource proxy
(`/api/datasources/proxy/uid/000000026/api/v1/query_range`). The query, per
5-minute window (`step=300`), for each metric:

    sum by (release) (increase(<metric>{kubernetes_namespace="mw-web",
        envoy_http_conn_manager_prefix=~"ingress_https_(main|canary)"}[5m]))

with `<metric>` one of the Envoy sidecar counters of the MediaWiki web pods:
`envoy_http_downstream_rq_total` (requests), `envoy_http_downstream_rq_xx`
with `envoy_response_code_class="5"` (5xx errors), and
`envoy_http_downstream_rq_time_sum` / `_count` (latency in milliseconds).
`scripts/wikimedia_canary.py` holds the exact code.

## Columns

`time` (Unix seconds, window end), then for each release (`canary`, `main`):
`req_*` requests, `err5_*` 5xx responses, `lat_sum_*` summed latency (ms),
`lat_cnt_*` latency count. Values are Prometheus `increase()` estimates, so
they are not whole numbers.

## Licence and attribution

Data: Wikimedia Foundation, from its public monitoring dashboards. No licence
is stated for these metrics (only the software, Grafana and Prometheus, carries
one), and Wikitech describes the dashboards and their JSON API as public. The
files are aggregate service counters with no user data, redistributed here
only so the results can be reproduced. They will be removed on request.

## Use

The scripts read `data/wikimedia/` (or `$CANARY_DATA_DIR/wikimedia/`). To run
them from this snapshot without fetching:

    mkdir -p data/wikimedia && cp data_snapshot/wikimedia/week_*.csv data/wikimedia/
