"""Canary-vs-main telemetry for MediaWiki (mw-web) from Wikimedia's public Grafana.

Source: https://grafana.wikimedia.org, anonymous read, Prometheus API through the datasource
proxy (default Thanos datasource uid 000000026). Envoy sidecar metrics of the mw-web pods:

  requests   envoy_http_downstream_rq_total
  5xx        envoy_http_downstream_rq_xx{envoy_response_code_class="5"}
  latency    envoy_http_downstream_rq_time_sum / _count   (histogram, milliseconds)

selected with kubernetes_namespace="mw-web" and the ingress listener of each release:
canary pods report envoy_http_conn_manager_prefix="ingress_https_canary" (release="canary"),
the main fleet "ingress_https_main" (release="main"). Per 5-minute window:

  sum by (release) (increase(<metric>{kubernetes_namespace="mw-web", envoy_http_conn_manager_prefix=~"ingress_https_(main|canary)"}[5m]))

evaluated with step=300 over 7-day ranges (the polite cap), cached as CSV in data/wikimedia/.
Run: uv run python scripts/wikimedia_canary.py   (about 8 HTTP requests the first time)
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "wikimedia"
OUT = ROOT / "results" / "realism" / "wikimedia_canary_summary.csv"
BASE = "https://grafana.wikimedia.org/api/datasources/proxy/uid/000000026/api/v1/query_range"
SEL = 'kubernetes_namespace="mw-web", envoy_http_conn_manager_prefix=~"ingress_https_(main|canary)"'
METRICS = {
    "req": f"envoy_http_downstream_rq_total{{{SEL}}}",
    "err5": f'envoy_http_downstream_rq_xx{{{SEL}, envoy_response_code_class="5"}}',
    "lat_sum": f"envoy_http_downstream_rq_time_sum{{{SEL}}}",
    "lat_cnt": f"envoy_http_downstream_rq_time_count{{{SEL}}}",
}
WEEKS = {"week_a": "2026-11-05T00:00:00Z", "week_b": "2026-11-12T00:00:00Z"}  # end of each 7-day range


def fetch(expr: str, start: int, end: int) -> pd.DataFrame:
    params = urllib.parse.urlencode({"query": f"sum by (release) (increase({expr}[5m]))",
                                     "start": start, "end": end, "step": 300})
    time.sleep(1.1)  # be polite
    req = urllib.request.Request(f"{BASE}?{params}", headers={"User-Agent": "canary-pomdp-research/1.0"})
    result = json.load(urllib.request.urlopen(req, timeout=180))["data"]["result"]
    cols = {s["metric"]["release"]: pd.Series({int(t): float(v) for t, v in s["values"]}) for s in result}
    return pd.DataFrame(cols)


def load_week(name: str, end_iso: str) -> pd.DataFrame:
    path = DATA / f"{name}.csv"
    if path.exists():
        return pd.read_csv(path, index_col=0)
    end = int(pd.Timestamp(end_iso).timestamp())
    parts = []
    for key, expr in METRICS.items():
        df = fetch(expr, end - 7 * 86400, end)
        parts.append(df.add_prefix(f"{key}_"))
    wide = pd.concat(parts, axis=1)
    DATA.mkdir(parents=True, exist_ok=True)
    wide.to_csv(path)
    return wide


def pearson_dispersion(errors, requests) -> float:
    """Pearson chi^2 / df of per-window error counts against Binomial(n_i, pooled rate)."""
    errors, requests = np.asarray(errors, float), np.asarray(requests, float)
    keep = requests > 0
    errors, requests = errors[keep], requests[keep]
    p = errors.sum() / requests.sum()
    if p <= 0 or len(errors) < 2:
        return float("nan")
    return float((((errors - requests * p) ** 2) / (requests * p * (1 - p))).sum() / (len(errors) - 1))


def summarize(name: str, w: pd.DataFrame) -> dict:
    w = w.dropna()
    w = w[(w.req_canary > 0) & (w.req_main > 0) & (w.lat_cnt_canary > 0) & (w.lat_cnt_main > 0)]
    lat = {r: np.log(w[f"lat_sum_{r}"] / w[f"lat_cnt_{r}"]) for r in ("canary", "main")}
    diff = lat["canary"] - lat["main"]
    # first differences remove slow (diurnal) trends and keep window-to-window wobble
    calm = (w.err5_main / w.req_main) < (w.err5_main / w.req_main).quantile(0.95)  # drop incident windows
    d = lambda x: float(np.std(np.diff(x), ddof=1) / np.sqrt(2))
    return {
        "week": name, "windows": len(w),
        "canary_share_mean": float((w.req_canary / (w.req_canary + w.req_main)).mean()),
        "canary_share_sd": float((w.req_canary / (w.req_canary + w.req_main)).std()),
        "n_canary_median": float(w.req_canary.median()), "n_canary_min": float(w.req_canary.min()),
        "n_main_median": float(w.req_main.median()),
        "err5_rate_canary": float(w.err5_canary.sum() / w.req_canary.sum()),
        "err5_rate_main": float(w.err5_main.sum() / w.req_main.sum()),
        "err5_per_window_canary": float(w.err5_canary.mean()),
        "windows_canary_5xx_zero": float((w.err5_canary.round() == 0).mean()),
        "dispersion_canary_5xx": pearson_dispersion(w.err5_canary.round(), w.req_canary),
        "dispersion_canary_5xx_calm95": pearson_dispersion(w.err5_canary[calm].round(), w.req_canary[calm]),
        "dispersion_main_5xx": pearson_dispersion(w.err5_main.round(), w.req_main),
        "mean_latency_ms_canary": float((w.lat_sum_canary.sum() / w.lat_cnt_canary.sum())),
        "mean_latency_ms_main": float((w.lat_sum_main.sum() / w.lat_cnt_main.sum())),
        "sd_log_lat_diff": float(diff.std()), "sd_log_lat_canary": float(lat["canary"].std()),
        "sd_log_lat_main": float(lat["main"].std()),
        "sd_log_lat_diff_detrended": d(diff), "sd_log_lat_canary_detrended": d(lat["canary"]),
        "mean_log_lat_diff": float(diff.mean()),
    }


if __name__ == "__main__":
    rows = [summarize(n, load_week(n, e)) for n, e in WEEKS.items()]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(rows)
    table.to_csv(OUT, index=False)
    print(table.set_index("week").T.to_string())
