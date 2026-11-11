"""Download the public datasets used to check the simulator's realism into data/ (gitignored).

| Dataset | What it informs | Licence |
|---|---|---|
| RCAEval RE3, Online Boutique (Pham et al., WWW 2025) | effect sizes and onset timing of code-level faults | MIT |
| Zenodo 13305663, Online Boutique fault injection | healthy noise: error sparsity, autocorrelation, drift | CC BY 4.0 |
| NASA-HTTP 1995 (Arlitt & Williamson) | over-dispersion of per-minute 5xx counts | freely redistributable |
| Wikimedia train-stats | when real release blockers surface across rollout groups | GPL-3.0 |

Usage: uv run python scripts/fetch_data.py [--only rcaeval,zenodo,nasa,wikimedia]
"""

from __future__ import annotations

import argparse
import json
import urllib.request
import zipfile
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
HF = "https://huggingface.co/datasets/phamquiluan/RCAEval"


def download(url: str, target: Path) -> Path:
    if target.exists() and target.stat().st_size > 0:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    print(f"  {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "canary-pomdp-data-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=300) as response:
        target.write_bytes(response.read())
    return target


def rcaeval() -> None:
    with urllib.request.urlopen("https://huggingface.co/api/datasets/phamquiluan/RCAEval/tree/main",
                                timeout=60) as response:
        cases = [x["path"] for x in json.load(response) if x["path"].startswith("re3ob_")]
    print(f"RCAEval RE3 Online Boutique: {len(cases)} cases")
    for case in cases:
        for name in ("metrics.parquet", "inject_time.txt"):
            download(f"{HF}/resolve/main/{case}/{name}", DATA / "rcaeval" / case / name)


def zenodo() -> None:
    print("Zenodo 13305663 Online Boutique")
    archive = download("https://zenodo.org/records/13305663/files/online-boutique.zip?download=1",
                       DATA / "zenodo_ob" / "online-boutique.zip")
    out = DATA / "zenodo_ob" / "extracted"
    if not out.exists():
        with zipfile.ZipFile(archive) as z:
            for member in z.namelist():  # refuse absolute paths and parent-directory escapes
                if member.startswith(("/", "\\")) or ".." in Path(member).parts:
                    raise SystemExit(f"unsafe path in archive: {member}")
            z.extractall(out)


def nasa() -> None:
    print("NASA-HTTP 1995")
    for month in ("Jul95", "Aug95"):
        download(f"https://ita.ee.lbl.gov/traces/NASA_access_log_{month}.gz",
                 DATA / "nasa" / f"NASA_access_log_{month}.gz")


def wikimedia() -> None:
    print("Wikimedia train-stats")
    download("https://gitlab.wikimedia.org/repos/releng/train-stats/-/raw/main/data/train.db",
             DATA / "wikimedia" / "train.db")


SOURCES = {"rcaeval": rcaeval, "zenodo": zenodo, "nasa": nasa, "wikimedia": wikimedia}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default=",".join(SOURCES))
    for name in parser.parse_args().only.split(","):
        SOURCES[name]()
    print(f"data in {DATA}")


if __name__ == "__main__":
    main()
