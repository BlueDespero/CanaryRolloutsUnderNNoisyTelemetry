"""Check the simulator's telemetry assumptions against public data (run fetch_data.py first).

1. RCAEval RE3 (30 code-level faults, Online Boutique): user-facing effect and onset of each fault.
2. Zenodo 13305663 (healthy minutes of ~125 runs): window-to-window noise, autocorrelation and
   the false-alarm rate of our z / exact-p flags when the baseline is estimated, not known.
3. NASA-HTTP 1995: over-dispersion of per-minute 5xx counts on real traffic.
4. Wikimedia train-stats: rollout group and delay at which real release blockers were raised.

Writes results/realism/*.csv and prints a summary.
Usage: uv run python scripts/realism_check.py
"""

from __future__ import annotations

import glob
import gzip
import os
import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
# CANARY_DATA_DIR points at the downloaded datasets when they live elsewhere (e.g. a git worktree).
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
OUT = ROOT / "results" / "realism"
ALPHA = 0.0228  # the model's flag level (one-sided z = 2)


def rcaeval() -> pd.DataFrame:
    rows = []
    for case in sorted(glob.glob(str(DATA / "rcaeval" / "re3ob_*"))):
        d = pd.read_parquet(Path(case) / "metrics.parquet")
        t0 = int((Path(case) / "inject_time.txt").read_text())
        pre, post = d[d.time < t0], d[d.time >= t0].reset_index(drop=True)
        err_pre = pre.frontend_error.sum() / pre.frontend_workload.sum()
        err_post = post.frontend_error.sum() / post.frontend_workload.sum()
        rolling = (post.frontend_error.rolling(10).sum() / post.frontend_workload.rolling(10).sum()).values
        onset = np.flatnonzero(rolling > max(0.05, 5 * err_pre))
        rows.append({
            "case": Path(case).name,
            "fault_type": "_".join(Path(case).name.split("_")[1:3]),
            "requests_per_s": pre.frontend_workload.mean(),
            "error_rate_pre": err_pre,
            "error_rate_post": err_post,
            "p50_ratio": post["frontend_latency-50"].mean() / pre["frontend_latency-50"].mean(),
            "p90_ratio": post["frontend_latency-90"].mean() / pre["frontend_latency-90"].mean(),
            "error_onset_s": float(onset[0]) if len(onset) else np.nan,
        })
    t = pd.DataFrame(rows)
    # A fault is user-visible if errors rise past 1% or a latency percentile moves by 10% or more.
    t["visible_errors"] = t.error_rate_post > np.maximum(0.01, 5 * t.error_rate_pre)
    t["visible_p50"] = (t.p50_ratio - 1).abs() >= 0.10
    t["visible_p90_only"] = ~t.visible_errors & ~t.visible_p50 & ((t.p90_ratio - 1) >= 0.10)
    t["invisible"] = ~t.visible_errors & ~t.visible_p50 & ~t.visible_p90_only
    return t


def _column(d: pd.DataFrame, *names: str) -> pd.Series | None:
    for n in names:
        if n in d:
            return d[n]
    return None


def zenodo_minutes():
    """Yield (run, has_errors, per-minute frame) for each Zenodo run's healthy minutes.

    The frame covers the minutes before the fault injection (the last, partial minute
    dropped) and has columns load (requests), err (5xx; 0 if the run has no error
    column) and lat (mean log of the per-second frontend latency). Runs with fewer
    than 20 healthy minutes are skipped.
    """
    for f in sorted(glob.glob(str(DATA / "zenodo_ob" / "extracted" / "online-boutique" / "*" / "*" / "data.csv"))):
        d = pd.read_csv(f)
        t0 = int(Path(f).with_name("inject_time.txt").read_text())
        load = _column(d, "frontend_load", "frontend_workload")
        lat = _column(d, "frontend_latency", "frontend_latency-50")
        err = _column(d, "frontend_error")
        if load is None or lat is None:
            continue
        h = pd.DataFrame({"t": d.time, "load": load, "lat": lat,
                          "err": err if err is not None else np.nan})[d.time < t0]
        h["minute"] = ((h.t - h.t.iloc[0]) // 60).astype(int)
        g = h.groupby("minute").agg(load=("load", "sum"), err=("err", "sum"),
                                    lat=("lat", lambda x: np.log(x[x > 0]).mean())).iloc[:-1]
        if len(g) < 20:
            continue
        run = str(Path(f).parent.relative_to(DATA / "zenodo_ob" / "extracted" / "online-boutique"))
        yield run, err is not None, g


def zenodo_healthy() -> pd.DataFrame:
    rows = []
    for run, has_errors, g in zenodo_minutes():
        base, test = g.iloc[:10], g.iloc[10:]
        # Latency flag with a baseline estimated from 10 healthy minutes, using the
        # observed minute-to-minute sd as the noise scale (the best case for the model).
        z = (test.lat - base.lat.mean()) / base.lat.std(ddof=1)
        row = {
            "run": run,
            "requests_per_min": g.load.mean(),
            "lat_minute_sd": g.lat.std(ddof=1),
            "lat_lag1_autocorr": g.lat.autocorr(1),
            "lat_flag_rate_healthy": float((z > stats.norm.ppf(1 - ALPHA)).mean()),
            "baseline_log_latency": g.lat.mean(),
        }
        if has_errors and g.load.sum() > 0:
            p0 = max(base.err.sum() / base.load.sum(), 1e-6)
            pv = stats.binom.sf(test.err - 1, test.load.round().astype(int), p0)
            row.update(error_rate=g.err.sum() / g.load.sum(),
                       error_dispersion=pearson_dispersion(g.err, g.load),
                       error_flag_rate_healthy=float((pv <= ALPHA).mean()))
        rows.append(row)
    return pd.DataFrame(rows)


LOG = re.compile(r'\[(\d+/\w+/\d+:\d+:\d+):\d+ [^\]]+\] "[^"]*" (\d{3}) ')


def nasa() -> pd.DataFrame:
    counts: dict[str, list[int]] = {}
    for f in sorted((DATA / "nasa").glob("*.gz")):
        with gzip.open(f, "rt", encoding="latin-1") as lines:
            for line in lines:
                m = LOG.search(line)
                if not m:
                    continue
                c = counts.setdefault(m.group(1), [0, 0])
                c[0] += 1
                c[1] += m.group(2).startswith("5")
    t = pd.DataFrame([(k, v[0], v[1]) for k, v in counts.items()], columns=["minute", "requests", "errors_5xx"])
    return t


def pearson_dispersion(errors, requests) -> float:
    """Pearson chi^2 / df of per-window error counts against Binomial(n_i, pooled rate).

    Unlike var(k) / mean Binomial variance, this compares each window with its own
    request volume, so traffic swings do not count as error-rate over-dispersion.
    """
    errors, requests = np.asarray(errors, float), np.asarray(requests, float)
    keep = requests > 0
    errors, requests = errors[keep], requests[keep]
    p = errors.sum() / requests.sum()
    if p <= 0 or len(errors) < 2:
        return float("nan")
    return float((((errors - requests * p) ** 2) / (requests * p * (1 - p))).sum() / (len(errors) - 1))


def nasa_summary(t: pd.DataFrame) -> dict:
    p = t.errors_5xx.sum() / t.requests.sum()
    return {
        "minutes": len(t), "requests_per_min": t.requests.mean(), "error_rate_5xx": p,
        "dispersion_vs_binomial": pearson_dispersion(t.errors_5xx, t.requests),
        "minutes_with_any_5xx": (t.errors_5xx > 0).mean(),
        "flag_rate_at_pooled_rate": float((stats.binom.sf(t.errors_5xx - 1, t.requests, p) <= ALPHA).mean()),
    }


def wikimedia() -> pd.DataFrame:
    with sqlite3.connect(DATA / "wikimedia" / "train.db") as c:
        b = pd.read_sql("select b.blocked, b.group_blocked as grp, t.start_time, t.group1, t.group2 "
                        "from blocker b join train t on t.id = b.train_id", c)
    reached = {0: "start_time", 1: "group1", 2: "group2"}
    b = b[b.grp.isin(reached)].copy()
    b["hours_after_group_reached"] = [
        (r.blocked - getattr(r, reached[r.grp])) / 3600 if getattr(r, reached[r.grp]) else np.nan
        for r in b.itertuples()
    ]
    return b


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    r = rcaeval()
    r.to_csv(OUT / "rcaeval_re3_effects.csv", index=False, float_format="%.5f")
    by_type = r.groupby("fault_type")[["error_rate_post", "p50_ratio", "p90_ratio", "error_onset_s"]].median()
    print("== RCAEval RE3: 30 code-level faults on Online Boutique")
    print(f"requests/s at the frontend: {r.requests_per_s.median():.1f}")
    print(by_type.round(3).to_string())
    print(f"visible in errors: {r.visible_errors.sum()}, in p50: {r.visible_p50.sum()}, "
          f"in p90 only: {r.visible_p90_only.sum()}, invisible: {r.invisible.sum()} of {len(r)}")

    z = zenodo_healthy()
    z.to_csv(OUT / "zenodo_healthy_noise.csv", index=False, float_format="%.5f")
    print("\n== Zenodo Online Boutique: healthy minutes before injection")
    print(z.describe().loc[["count", "mean", "50%", "min", "max"]].round(4).to_string())
    model_sd = 1.0 / np.sqrt(z.requests_per_min.median())  # sigma_log / sqrt(n) the model assumes
    print(f"model's per-minute latency sd at this traffic: {model_sd:.3f}")

    summary = nasa_summary(nasa())
    pd.DataFrame([summary]).to_csv(OUT / "nasa_5xx_summary.csv", index=False, float_format="%.6f")
    print("\n== NASA-HTTP 1995 per-minute 5xx")
    print({k: round(float(v), 5) for k, v in summary.items()})

    w = wikimedia()
    w.to_csv(OUT / "wikimedia_blockers.csv", index=False, float_format="%.3f")
    print("\n== Wikimedia train blockers by rollout group (0 = test wikis, 2 = all Wikipedias)")
    print(w.groupby("grp").hours_after_group_reached.describe(percentiles=[0.25, 0.5, 0.75]).round(2).to_string())


if __name__ == "__main__":
    main()
