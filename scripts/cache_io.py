"""Small helpers for the post hoc scripts' caches (D76 code review).

- :func:`atomic_write` pickles to a temporary file and renames it, so a reader never sees a
  half-written cache file and two workers cannot interleave their writes.
- :func:`tag` fingerprints the inputs a cached replay depends on (the calibration, the
  policies' alpha vectors, settings), so a changed policy or setting gets a new cache file
  instead of silently reusing an old one.
"""

from __future__ import annotations

import hashlib
import os
import pickle
from pathlib import Path

import numpy as np

from canary.solvers.alpha import AlphaVectors


def atomic_write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    tmp.write_bytes(pickle.dumps(obj))
    tmp.replace(path)


def tag(*parts) -> str:
    """A 12-character fingerprint of alpha vectors and plain values (repr)."""
    h = hashlib.sha256()
    for p in parts:
        if isinstance(p, AlphaVectors):
            h.update(np.ascontiguousarray(p.alphas, dtype=np.float64).tobytes())
            h.update(np.ascontiguousarray(p.actions, dtype=np.int64).tobytes())
        else:
            h.update(repr(p).encode())
    return h.hexdigest()[:12]
