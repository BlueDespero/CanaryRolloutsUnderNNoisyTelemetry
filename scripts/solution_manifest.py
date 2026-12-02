"""Decision D76 item 6: a manifest of every cached SARSOP policy, to make the freeze check repeatable.

SARSOP is deterministic, so a solve that stops at its target gap gives the same policy on
any machine. A solve stopped by its time limit does not: a faster or slower machine stops
at a different iteration. The paper's results come from the cached policies, so this
records a SHA-256 of each one (alpha vectors and their actions), with its bounds and how it
stopped. ``--check`` recomputes the hashes and fails if any cached policy differs from the
committed manifest, so a regeneration that silently re-solved something is caught.

Writes results/<cal>/solution_manifest.csv.
Usage: CANARY_CALIBRATION=iter5r uv run python scripts/solution_manifest.py [--check]
"""

from __future__ import annotations

import hashlib
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS

from canary.solvers.alpha import AlphaVectors

ROOT = Path(__file__).resolve().parent.parent
CACHES = ("solutions", "onset", "onset_real", "latency_only", "error_only", "offset", "offset_onset", "d76")
OUT = CAL_RESULTS / "solution_manifest.csv"


def digest(av: AlphaVectors) -> str:
    h = hashlib.sha256()
    h.update(np.ascontiguousarray(av.alphas, dtype=np.float64).tobytes())
    h.update(np.ascontiguousarray(av.actions, dtype=np.int64).tobytes())
    return h.hexdigest()[:16]


def entries(obj) -> list[tuple[str, AlphaVectors, dict]]:
    """(entry name, policy, bounds) for every SARSOP policy in a cached object."""
    if isinstance(obj, dict) and isinstance(obj.get("policy"), AlphaVectors):
        return [("sarsop", obj["policy"], obj)]
    out = []
    for name in ("sarsop", "fixed"):
        r = getattr(obj, name, None)
        if r is not None and isinstance(getattr(r, "policy", None), AlphaVectors):
            out.append((name, r.policy, {k: getattr(r, k) for k in ("lower", "upper", "converged", "relative_gap")}))
    return out


def scan() -> pd.DataFrame:
    rows = []
    for cache in CACHES:
        for path in sorted((ROOT / ".cache" / cache).glob("*.pkl")):  # top level only: run checkpoints are in subfolders
            try:
                obj = pickle.loads(path.read_bytes())
            except Exception as exc:  # noqa: BLE001 (an unreadable checkpoint is reported, not fatal)
                print(f"skipped {cache}/{path.name}: {exc}")
                continue
            for entry, av, b in entries(obj):
                rows.append({"cache": cache, "file": path.name, "entry": entry, "alpha_vectors": len(av.alphas),
                             "states": av.alphas.shape[1], "sha256": digest(av), "lower": b["lower"],
                             "upper": b["upper"], "converged": bool(b["converged"]),
                             "relative_gap": b["relative_gap"],
                             "repeatable_from_scratch": "yes (target gap)" if b["converged"] else "no (time limit)"})
    return pd.DataFrame(rows)


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    now = scan()
    if "--check" not in sys.argv:
        now.to_csv(OUT, index=False, float_format="%.8g")
        c = now.groupby("repeatable_from_scratch").size().to_dict()
        print(f"{len(now)} cached SARSOP policies in {now.cache.nunique()} caches: {c}; wrote {OUT}")
        return
    ref = pd.read_csv(OUT)
    keys = ["cache", "file", "entry"]
    m = ref.merge(now, on=keys, how="outer", suffixes=("_manifest", "_cache"), indicator=True)
    missing = m[m._merge == "left_only"]
    extra = m[m._merge == "right_only"]
    changed = m[(m._merge == "both") & (m.sha256_manifest != m.sha256_cache)]
    print(f"{len(ref)} policies in the manifest: {len(changed)} changed, {len(missing)} not in the cache, "
          f"{len(extra)} in the cache but not in the manifest")
    for r in changed.itertuples():
        print(f"  CHANGED {r.cache}/{r.file} {r.entry}: {r.sha256_manifest} -> {r.sha256_cache}")
    for r in missing.itertuples():
        print(f"  missing {r.cache}/{r.file} {r.entry} (re-solved on use; repeatable: {r.repeatable_from_scratch_manifest})")
    for r in extra.itertuples():
        print(f"  EXTRA {r.cache}/{r.file} {r.entry}: {r.sha256_cache} (a solve the manifest does not know)")
    # A changed input re-solves under a new file name (the name is a hash of the inputs), so
    # it shows as an extra policy, not as a changed one: both fail the check.
    if len(changed) or len(extra):
        raise SystemExit("cached SARSOP policies differ from the manifest")


if __name__ == "__main__":
    main()
