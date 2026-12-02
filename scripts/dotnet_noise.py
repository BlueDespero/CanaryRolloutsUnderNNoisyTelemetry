"""Decision D65 (post hoc): share of .NET's auto-filed perf-regression issues labelled Noise.

Implements docs/plans/dotnet-noise-definitions.md (committed before counting): per
creation year 2023-2025, GitHub search counts of closed ``perf-regression`` issues in
dotnet/perf-autofiling-issues, split into Noise, Look Again (not Noise; excluded) and
Real (neither), plus open issues; the noise share Noise / (Noise + Real) with a Wilson 95%
interval (too narrow: issues from one run are not independent).

Needs the ``gh`` CLI (GitHub search API; about 7 s between calls for its rate limit).
Writes results/dotnet_noise/noise_share.csv.
Usage: uv run python scripts/dotnet_noise.py
"""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "dotnet_noise"
BASE = "repo:dotnet/perf-autofiling-issues is:issue label:perf-regression"
CLASSES = {"all": "", "closed": "is:closed", "noise": "is:closed label:Noise",
           "look_again": 'is:closed label:"Look Again" -label:Noise',
           "real": 'is:closed -label:Noise -label:"Look Again"', "open": "is:open"}


def count(query: str) -> int:
    out = subprocess.run(["gh", "api", "-X", "GET", "search/issues", "-f", f"q={query}", "-f", "per_page=1"],
                         capture_output=True, text=True, check=True).stdout
    return int(json.loads(out)["total_count"])


def wilson(k: float, n: float, z: float = 1.959964) -> tuple[float, float]:
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for year in (2023, 2024, 2025):
        r = {"year": str(year), "queried_utc": time.strftime("%Y-%m-%d %H:%M")}
        for name, extra in CLASSES.items():
            r[name] = count(f"{BASE} created:{year}-01-01..{year}-12-31 {extra}".strip())
            time.sleep(7)
        if r["noise"] + r["look_again"] + r["real"] != r["closed"]:
            raise SystemExit(f"{year}: classes do not add up to the closed count: {r}")
        rows.append(r)
    df = pd.DataFrame(rows)
    pooled = {"year": "2023-2025", "queried_utc": rows[-1]["queried_utc"],
              **{k: int(df[k].sum()) for k in CLASSES}}
    df = pd.concat([df, pd.DataFrame([pooled])], ignore_index=True)
    df["noise_share"] = df.noise / (df.noise + df.real)
    lo, hi = zip(*(wilson(n, n + r) for n, r in zip(df.noise, df.real)))
    df["wilson_lo"], df["wilson_hi"] = lo, hi
    df.to_csv(OUT / "noise_share.csv", index=False, float_format="%.4f")
    print(df.to_string(index=False, float_format=lambda x: f"{x:.3f}"))


if __name__ == "__main__":
    main()
