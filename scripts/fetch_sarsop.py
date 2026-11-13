"""Download the prebuilt SARSOP binaries for this platform into tools/sarsop/.

SARSOP has no Python or conda package, but Julia's SARSOP_jll publishes prebuilt
builds on GitHub (v0.96.1). Windows x86-64 also needs three MinGW runtime DLLs
from CompilerSupportLibraries_jll; Linux x86-64 (glibc, e.g. Claude Code on the
web or WSL) needs only the system libstdc++. Tarballs are pinned by sha256 (from
SARSOP_jll.jl's Artifacts.toml) and only the named members are extracted. Licences: SARSOP is mixed Apache-2.0 / zlib /
GPL-2.0, so the binaries stay out of the repository (tools/ is gitignored).

Usage: uv run python scripts/fetch_sarsop.py
"""

from __future__ import annotations

import hashlib
import io
import platform
import sys
import tarfile
import urllib.request
from pathlib import Path

GITHUB = "https://github.com/JuliaBinaryWrappers"
LICENSES = {
    "share/licenses/SARSOP/License": "licenses/License",
    "share/licenses/SARSOP/Notice": "licenses/Notice",
    "share/licenses/SARSOP/APACHE LICENSE-2.0.txt": "licenses/APACHE-2.0.txt",
    "share/licenses/SARSOP/GPL-2.0.txt": "licenses/GPL-2.0.txt",
    "share/licenses/SARSOP/zlib.txt": "licenses/zlib.txt",
}
LINUX = [
    {
        "url": f"{GITHUB}/SARSOP_jll.jl/releases/download/SARSOP-v0.96.1%2B0/"
        "SARSOP.v0.96.1.x86_64-linux-gnu-cxx11.tar.gz",
        "sha256": "be0a25e2222016ceed5f6455e0eb9f8de6d20bd6e1bbb1e9b92717f3bfc59a5c",
        "members": {"bin/pomdpsol": "pomdpsol", "bin/pomdpsim": "pomdpsim", **LICENSES},
    },
]
WINDOWS = [
    {
        "url": f"{GITHUB}/SARSOP_jll.jl/releases/download/SARSOP-v0.96.1%2B0/"
        "SARSOP.v0.96.1.x86_64-w64-mingw32-cxx11.tar.gz",
        "sha256": "23e5a598bf7242ddbfa9793dbab9eda3fa5d0db2fe1ae859dbbe0fb884106cc6",
        "members": {
            "bin/pomdpsol.exe": "pomdpsol.exe",
            "bin/pomdpsim.exe": "pomdpsim.exe",
            **LICENSES,
        },
    },
    {
        "url": f"{GITHUB}/CompilerSupportLibraries_jll.jl/releases/download/"
        "CompilerSupportLibraries-v1.5.7%2B0/"
        "CompilerSupportLibraries.v1.5.7.x86_64-w64-mingw32-libgfortran5.tar.gz",
        "sha256": "ae97a9cd4dcb1856e286e98c1c40c1c7e024436980908ee5c0466daffc3452cb",
        "members": {
            "bin/libstdc++-6.dll": "libstdc++-6.dll",
            "bin/libgcc_s_seh-1.dll": "libgcc_s_seh-1.dll",
            "bin/libwinpthread-1.dll": "libwinpthread-1.dll",
        },
    },
]

DEST = Path(__file__).resolve().parent.parent / "tools" / "sarsop"


def fetch(archive: dict) -> None:
    print(f"downloading {archive['url'].rsplit('/', 1)[-1]}")
    with urllib.request.urlopen(archive["url"], timeout=120) as response:
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != archive["sha256"]:
        raise SystemExit(f"sha256 mismatch: got {digest}, expected {archive['sha256']}")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for member, target in archive["members"].items():
            source = tar.extractfile(member)
            if source is None:
                raise SystemExit(f"{member} missing from archive")
            path = DEST / target
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(source.read())
            if not target.startswith("licenses/"):
                path.chmod(0o755)  # executables (and DLLs) must be runnable


def archives() -> list[dict]:
    machine = platform.machine().lower()
    if sys.platform == "win32" and machine in ("amd64", "x86_64"):
        return WINDOWS
    if sys.platform.startswith("linux") and machine in ("x86_64", "amd64"):
        return LINUX
    raise SystemExit(f"no pinned SARSOP build for {sys.platform}/{machine}; add one from "
                     "SARSOP_jll.jl's Artifacts.toml (url + sha256)")


def main() -> None:
    for archive in archives():
        fetch(archive)
    print(f"SARSOP installed in {DEST}")


if __name__ == "__main__":
    main()
