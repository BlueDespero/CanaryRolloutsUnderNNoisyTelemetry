"""Test T5 (D60): share of MongoDB's automated change-point alerts triaged as noise.

Implements docs/plans/t5-mongodb-preregistration.md exactly (committed before the labels
were read). Data: MongoDB Performance Test Result Dataset, Zenodo 5138516, extracted to
``data/mongodb/extract/mongodb_performance_results/`` (only ``expanded_metrics/change_points``,
``perf/processed_change_points`` and ``suspect_points.json`` are needed):

    tar -xzf data/mongodb/mongodb_performance_results.tgz -C data/mongodb/extract \\
      mongodb_performance_results/expanded_metrics/change_points.bson.gz \\
      mongodb_performance_results/perf/processed_change_points.bson.gz \\
      mongodb_performance_results/suspect_points.json

Commit author, email and message fields are dropped on load and never written anywhere.

Writes results/t5_mongodb/alert_noise.csv (one row per measure and slice) and prints a summary.
No pass/fail; it is compared with T4 and the simulated wrong-rollback shares in the findings.
Usage: uv run python scripts/mongodb_alert_noise.py
"""

from __future__ import annotations

import gzip
import json
import os
from pathlib import Path

import bson
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data")) / "mongodb" / "extract" / "mongodb_performance_results"
OUT = ROOT / "results" / "t5_mongodb"
REPS, SEED = 2000, 60  # cluster bootstrap over commits (pre-registered)
MIN_VERDICTS = 100  # fewer alerts with a verdict -> "not possible"


def _series_key(d: dict) -> str:
    return json.dumps([d.get(k) for k in ("project", "variant", "task", "test", "measurement")]
                      + [sorted((d.get("args") or {}).items())], default=str)


def load_expanded() -> pd.DataFrame:
    rows = []
    with gzip.open(DATA / "expanded_metrics" / "change_points.bson.gz", "rb") as f:
        for d in bson.decode_file_iter(f):
            ts = d.get("time_series_info") or {}
            triage = d.get("triage") or {}
            calc = d.get("calculated_on")
            rows.append({"project": ts.get("project"), "commit": d.get("commit"),
                         "series": _series_key(ts),
                         "status": triage.get("triage_status") or "not_triaged",
                         "year": calc.year if calc is not None else None})
            # author, author_email and message are deliberately not read
    return pd.DataFrame(rows)


def load_legacy() -> pd.DataFrame:
    rows = []
    with gzip.open(DATA / "perf" / "processed_change_points.bson.gz", "rb") as f:
        for d in bson.decode_file_iter(f):
            rows.append({"project": d.get("project"), "processed_type": d.get("processed_type")})
    return pd.DataFrame(rows)


def wilson(k: float, n: float, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def shares(df: pd.DataFrame) -> dict:
    c = df.status.value_counts()
    fp, tp, ui = (int(c.get(s, 0)) for s in ("false_positive", "true_positive", "under_investigation"))
    nt = int(len(df) - fp - tp - ui)
    out = {"alerts": len(df), "false_positive": fp, "true_positive": tp, "under_investigation": ui,
           "not_triaged_or_other": nt, "share": fp / (fp + tp) if fp + tp else np.nan,
           "share_low": fp / (fp + tp + ui) if fp + tp + ui else np.nan,
           "share_high": (fp + ui) / (fp + tp + ui) if fp + tp + ui else np.nan}
    out["wilson_lo"], out["wilson_hi"] = wilson(fp, fp + tp)
    return out


def cluster_bootstrap(df: pd.DataFrame) -> tuple[float, float]:
    """95% interval of FP/(FP+TP) resampling commits (all of a commit's alerts together)."""
    d = df[df.status.isin(["false_positive", "true_positive"])]
    g = d.assign(fp=d.status.eq("false_positive")).groupby(["project", "commit"], dropna=False).fp.agg(["sum", "count"])
    fp, n = g["sum"].to_numpy(float), g["count"].to_numpy(float)
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(g), size=(REPS, len(g)))
    est = fp[idx].sum(axis=1) / n[idx].sum(axis=1)
    return float(np.quantile(est, 0.025)), float(np.quantile(est, 0.975))


def per_commit(df: pd.DataFrame) -> dict:
    d = df[df.status.isin(["false_positive", "true_positive", "under_investigation"])]
    grp = d.groupby(["project", "commit"], dropna=False).status.agg(set)
    real = grp.map(lambda s: "true_positive" in s)
    noise = grp.map(lambda s: s == {"false_positive"})
    unresolved = ~real & ~noise
    n = len(grp)
    return {"alerts": n, "false_positive": int(noise.sum()), "true_positive": int(real.sum()),
            "under_investigation": int(unresolved.sum()), "not_triaged_or_other": np.nan,
            "share": noise.sum() / (noise.sum() + real.sum()) if n else np.nan,
            "share_low": noise.sum() / n if n else np.nan,
            "share_high": (noise.sum() + unresolved.sum()) / n if n else np.nan}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_expanded()
    rows = []
    s = shares(df)
    if s["false_positive"] + s["true_positive"] < MIN_VERDICTS:
        print(f"T5 not possible: only {s['false_positive'] + s['true_positive']} alerts have a verdict")
    s["boot_lo"], s["boot_hi"] = cluster_bootstrap(df)
    rows.append({"measure": "primary (per alert)", "slice": "all", **s})
    suspect = {_series_key(d) for d in json.loads((DATA / "suspect_points.json").read_text())}
    clean = df[~df.series.isin(suspect)]
    rows.append({"measure": "sensitivity (suspect series removed)", "slice": "all", **shares(clean)})
    rows.append({"measure": "secondary (per commit)", "slice": "all", **per_commit(df)})
    for year, g in df.groupby("year"):
        rows.append({"measure": "primary (per alert)", "slice": f"year {year:.0f}", **shares(g)})
    for project, g in df.groupby("project"):
        rows.append({"measure": "primary (per alert)", "slice": f"project {project}", **shares(g)})
    leg = load_legacy()
    c = leg.processed_type.value_counts()
    hid, ack = int(c.get("hidden", 0)), int(c.get("acknowledged", 0))
    lo, hi = wilson(hid, hid + ack)
    rows.append({"measure": "secondary (legacy hidden share, upper bound on noise)", "slice": "all",
                 "alerts": len(leg), "false_positive": hid, "true_positive": ack,
                 "not_triaged_or_other": len(leg) - hid - ack,
                 "share": hid / (hid + ack) if hid + ack else np.nan, "wilson_lo": lo, "wilson_hi": hi})
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "alert_noise.csv", index=False, float_format="%.4f")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(res.to_string(index=False, float_format=lambda x: f"{x:.3f}"))


if __name__ == "__main__":
    main()
