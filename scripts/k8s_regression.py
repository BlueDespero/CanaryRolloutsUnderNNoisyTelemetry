"""Decision D66 (post hoc): a real bad change seen through noisy repeated measurements.

Kubernetes issue #144231 (opened 2026-11-17): in the 5000-node EC2 scale test, pod DELETE
latency rose from the run of 2026-11-13 on. The test's results are public in the
``kubernetes-ci-logs`` bucket (storage.googleapis.com), one run about every two days. For
every run this reads ``APIResponsivenessPrometheus_load_*.json`` (the "load" phase; the
issue's 1.519 s quotes the "simple_load" phase) and keeps the p50 and p99 of
resource-scoped pods DELETE calls (reports/data-search-2026-11-24-k8s-recent-regressions.md).

Illustration only (benchmarks, not canary traffic): a figure of p99 per run before and
after the change, and a one-sided CUSUM on log p99 standardised by the runs before the
change (reference k = 0.5 SD, limit h = 4 SD; Page 1954), showing when it first alarms
and how often it alarms on the runs before the change.

Writes data/k8s/ (raw files, gitignored), results/k8s_regression/runs.csv and
figures/paper/k8s_regression.pdf/.png.
Usage: uv run python scripts/k8s_regression.py [--offline]
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "k8s"
OUT = ROOT / "results" / "k8s_regression"
FIG = ROOT / "figures" / "paper"
BUCKET = "kubernetes-ci-logs"
PREFIX = "logs/ci-kubernetes-e2e-ec2-scale-performance-5000/"
FIRST_BAD = "2121136425117159424"  # first failing run, 2026-11-13 (issue #144231)
K, H = 0.5, 4.0  # CUSUM reference and limit, in before-period SDs
BLUE, ORANGE, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e4e3df"


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "canary-course-project"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def _list(prefix: str, delimiter: str | None = None) -> dict:
    q = {"prefix": prefix, "maxResults": "1000"}
    if delimiter:
        q["delimiter"] = delimiter
    url = f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?{urllib.parse.urlencode(q)}"
    return json.loads(_get(url))


def fetch() -> None:
    """Download started.json and the load-phase responsiveness file of every run (a few MB)."""
    RAW.mkdir(parents=True, exist_ok=True)
    runs = [p.rstrip("/").split("/")[-1] for p in _list(PREFIX, "/").get("prefixes", [])]
    for run in sorted(runs):
        d = RAW / run
        d.mkdir(exist_ok=True)
        if not (d / "started.json").exists():
            try:
                (d / "started.json").write_bytes(
                    _get(f"https://storage.googleapis.com/{BUCKET}/{PREFIX}{run}/started.json"))
            except urllib.error.HTTPError as e:  # a run still in progress or never started
                print(f"  run {run}: started.json {e.code}, skipped")
            time.sleep(0.5)
        if (d / "done").exists():
            continue
        # a run has thousands of artifacts: list only the load-phase responsiveness files
        for it in _list(f"{PREFIX}{run}/artifacts/APIResponsivenessPrometheus_load_").get("items", []):
            name = it["name"]
            (d / name.split("/")[-1]).write_bytes(
                _get(f"https://storage.googleapis.com/{BUCKET}/{urllib.parse.quote(name)}"))
            time.sleep(0.5)
        (d / "done").write_text("ok\n")


def table() -> pd.DataFrame:
    rows = []
    for d in sorted(p for p in RAW.iterdir() if p.is_dir()):
        files = sorted(d.glob("APIResponsivenessPrometheus_load_*.json"))
        if not files or not (d / "started.json").exists():
            continue
        started = json.loads((d / "started.json").read_text())
        data = json.loads(files[0].read_text())
        for it in data.get("dataItems", []):
            lab = it.get("labels", {})
            if lab.get("Resource") == "pods" and lab.get("Verb") == "DELETE" and lab.get("Scope") == "resource":
                rows.append({"run": d.name, "started_utc": pd.to_datetime(started["timestamp"], unit="s"),
                             "p50_ms": it["data"]["Perc50"], "p99_ms": it["data"]["Perc99"]})
    df = pd.DataFrame(rows).sort_values("started_utc").reset_index(drop=True)
    df["after_change"] = df.run.astype(int) >= int(FIRST_BAD)
    return df


def cusum(df: pd.DataFrame) -> pd.DataFrame:
    x = np.log(df.p99_ms.to_numpy())
    before = x[~df.after_change.to_numpy()]
    z = (x - before.mean()) / before.std(ddof=1)
    s, out = 0.0, []
    for v in z:
        s = max(0.0, s + v - K)
        out.append(s)
    return df.assign(z_log_p99=z, cusum=out, alarm=np.array(out) >= H)


def figure(df: pd.DataFrame) -> None:
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                         "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
                         "pdf.fonttype": 42, "savefig.bbox": "tight", "legend.frameon": False})
    fig, ax = plt.subplots(figsize=(3.4, 2.1))
    b, a = df[~df.after_change], df[df.after_change]
    ax.plot(b.started_utc, b.p99_ms / 1000, "o", color=BLUE, ms=3.2, label=f"before the change ({len(b)} runs)")
    ax.plot(a.started_utc, a.p99_ms / 1000, "s", color=ORANGE, ms=3.2, label=f"after ({len(a)} runs)")
    for frame, color in ((b, BLUE), (a, ORANGE)):
        ax.hlines(frame.p99_ms.median() / 1000, frame.started_utc.min(), frame.started_utc.max(), color=color,
                  lw=1.0, ls="--")
    first_alarm = df[df.alarm].started_utc.min() if df.alarm.any() else None
    if first_alarm is not None:
        ax.axvline(first_alarm, color=MUTED, lw=0.8, ls=":")
        ax.annotate("first CUSUM alarm", (first_alarm, 0.42), xytext=(-4, 0), textcoords="offset points",
                    ha="right", va="bottom", fontsize=6.5, color=MUTED)
    ax.set_yscale("log")
    ticks = [0.5, 1, 2, 4]
    ax.set_yticks(ticks, [f"{t:g}" for t in ticks])
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_ylim(0.35, 5)
    ax.set_ylabel("pod DELETE p99 (s)")
    ax.set_title("Kubernetes 5000-node scale test, one run per point (issue #144231)", fontsize=7, loc="left")
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=(1, 15)))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d %b"))
    ax.legend(fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "k8s_regression.pdf", dpi=300, metadata={"CreationDate": None})
    fig.savefig(FIG / "k8s_regression.png", dpi=300)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="use data/k8s as downloaded")
    args = parser.parse_args()
    if not args.offline:
        fetch()
    df = cusum(table())
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "runs.csv", index=False, float_format="%.4g")
    figure(df)
    b, a = df[~df.after_change], df[df.after_change]
    first = df[df.alarm & df.after_change].index.min()
    print(f"{len(df)} runs with a load-phase file: {len(b)} before, {len(a)} after the change")
    print(f"p99 median {b.p99_ms.median():.0f} -> {a.p99_ms.median():.0f} ms; p50 median {b.p50_ms.median():.0f} -> "
          f"{a.p50_ms.median():.0f} ms; shift in before-period SDs of log p99: {a.z_log_p99.median():.1f}")
    print(f"CUSUM (k={K}, h={H}): alarms on {int(b.alarm.sum())} of {len(b)} runs before the change; "
          f"first alarm after it at run {int(first - len(b)) + 1 if pd.notna(first) else 'none'} of {len(a)}")
    print("wrote results/k8s_regression/runs.csv and figures/paper/k8s_regression.pdf/.png")


if __name__ == "__main__":
    main()
