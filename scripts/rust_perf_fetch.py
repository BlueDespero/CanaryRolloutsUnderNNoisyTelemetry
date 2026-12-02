"""Decision D73, T8: download the pre-registered Rust compiler data set.

Follows docs/plans/t8-t9-rust-chromium-preregistration.md (T8).
- **Cases:** the 2025 triage entries in `data/perfsearch/rust_all/labels.csv` (keyword
  classifier, used as it stands).
  - Regressions or Mixed sections only.
  - Positives: labels real_fixed_or_followup and real_accepted.
  - Negatives: label noise.
- **Benchmark per case:** the relevant compile benchmark with the largest absolute
  instructions:u change in the PR's comparison (`POST /perf/get`, MessagePack).
- **Series:** its wall-time series (`GET /perf/graphs`) for 40 commits before and 25 after
  the PR's end commit.

At most one request per second; resumable. Writes data/rust_t8/ (gitignored): cases.json
and series/<pr>.json.
Usage: uv run python scripts/rust_perf_fetch.py
"""

from __future__ import annotations

import csv
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

import msgpack

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "data" / "perfsearch" / "rust_all" / "labels.csv"
OUT = ROOT / "data" / "rust_t8"
API = "https://perf.rust-lang.org/perf"
POSITIVE, NEGATIVE = ("real_fixed_or_followup", "real_accepted"), ("noise",)
BEFORE, AFTER = 40, 25
_last = [0.0]


def request(url: str, body: bytes | None = None) -> bytes:
    wait = 1.0 - (time.monotonic() - _last[0])
    if wait > 0:
        time.sleep(wait)
    headers = {"User-Agent": "canary-course-project (research; 1 req/s)"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                _last[0] = time.monotonic()
                return r.read()
        except Exception:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    return b""


def main() -> None:
    (OUT / "series").mkdir(parents=True, exist_ok=True)
    rows = [r for r in csv.DictReader(LABELS.open())
            if r["section"] in ("Regressions", "Mixed") and r["label"] in POSITIVE + NEGATIVE]
    cases_path = OUT / "cases.json"
    cases = json.loads(cases_path.read_text()) if cases_path.exists() else {}
    for r in rows:
        key = f"{r['pr']}-{r['date']}"
        if key in cases:
            continue
        d = msgpack.unpackb(request(f"{API}/get", json.dumps(
            {"start": r["start"], "end": r["end"], "stat": "instructions:u"}).encode()), raw=False)
        rel = [c for c in d.get("compile_comparisons", []) if c["comparison"]["is_relevant"]]
        top = max(rel, key=lambda c: abs(c["comparison"]["statistics"][1] / c["comparison"]["statistics"][0] - 1),
                  default=None)
        cases[key] = {"pr": r["pr"], "date": r["date"], "label": "bad" if r["label"] in POSITIVE else "noise",
                      "triage_label": r["label"], "end": r["end"], "end_date": (d.get("b") or {}).get("date"),
                      "benchmark": top and top["benchmark"], "profile": top and top["profile"],
                      "scenario": top and top["scenario"]}
        cases_path.write_text(json.dumps(cases, indent=1))
    for key, c in cases.items():
        path = OUT / "series" / f"{key}.json"
        if path.exists() or not c["benchmark"] or not c["end_date"]:
            continue
        t_end = datetime.fromisoformat(c["end_date"])
        q = {"start": f"{t_end - timedelta(days=14):%Y-%m-%d}", "end": f"{t_end + timedelta(days=10):%Y-%m-%d}",
             "stat": "wall-time", "kind": "raw", "benchmark": c["benchmark"], "profile": c["profile"].capitalize(),
             "scenario": c["scenario"]}
        g = json.loads(request(f"{API}/graphs?{urllib.parse.urlencode(q)}"))
        try:
            s = g["benchmarks"][c["benchmark"]][c["profile"].capitalize()][c["scenario"]]
        except KeyError:
            path.write_text(json.dumps({"error": "series not found"}))
            continue
        shas = [sha for _, sha in g["commits"]]
        if c["end"] not in shas:
            path.write_text(json.dumps({"error": "end commit not in series"}))
            continue
        i = shas.index(c["end"])
        lo, hi = max(0, i - BEFORE), min(len(shas), i + AFTER + 1)
        path.write_text(json.dumps({"end_index": i - lo, "commits": g["commits"][lo:hi],
                                    "points": s["points"][lo:hi]}))
    n = {lab: sum(1 for c in cases.values() if c["label"] == lab) for lab in ("bad", "noise")}
    print(f"done: {n} cases")


if __name__ == "__main__":
    main()
