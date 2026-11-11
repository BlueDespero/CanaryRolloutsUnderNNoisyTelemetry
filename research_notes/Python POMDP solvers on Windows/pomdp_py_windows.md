# Installing pomdp_py (h2r/pomdp-py) on Windows 11, as of November 2026

Research date: 2026-11-11. Every claim below was checked against a live source or a local test run in this session. Local tests ran in an isolated scratch directory on the target machine and in a throwaway `/tmp` directory inside the machine's WSL Ubuntu. Both were deleted afterwards. Nothing was installed system-wide. Local-test evidence is cited as **[Local test]**, and the exact commands and outputs are in the "Local test record" subsection of the last question.

**Bottom line:** The earlier claim is essentially **correct**, with two corrections.

1. **Wheels: verified.** The latest release is 1.3.5.1, published 2024-03-30. PyPI has only manylinux2014 x86_64 wheels for CPython 3.8 to 3.12, plus an sdist. There are no Windows, macOS, cp313 or cp314 wheels. Nothing on `main` or in any PR changes this. On Windows, uv or pip falls back to the sdist, and the build fails with `error: Microsoft Visual C++ 14.0 or greater is required`. This was reproduced on this machine.
2. **"Python <= 3.12 is safest": only half true.**
   - On **Linux/WSL**, 3.12 is the newest Python that gets a prebuilt wheel, so pinning 3.12 avoids needing a compiler.
   - The source itself is **not** limited to 3.12. On Linux it compiled and ran correctly on Python **3.13.18 and 3.14.10** with numpy 2.5.4 **[Local test]**.
   - On **Windows** you must compile no matter which Python you use, so the Python version matters much less than having MSVC.
3. **Cython is no longer a manual prerequisite.** The sdist declares `Cython>=3.0.8` in `[build-system].requires`, so uv and pip fetch it automatically. The compiler is the only missing piece. The wiki's advice to "pip install Cython first" is obsolete (it dates from 2021).
4. **Neither a venv nor conda gets around the compiler.** No conda package exists on any channel I checked. conda-forge cannot redistribute MSVC.
5. **Fastest working route, verified here:** WSL2 Ubuntu + uv + Python 3.12. `uv pip install pomdp-py` downloads the 5.3 MiB manylinux wheel, and a Tiger POUCT run worked.

---

## Q1. Latest release, wheel files, unreleased changes, Windows-wheel PRs/issues

### Takeaway
The latest release is **1.3.5.1, uploaded 2024-03-30**, on both PyPI and GitHub. PyPI hosts five `manylinux_2_17_x86_64.manylinux2014_x86_64` wheels (cp38, cp39, cp310, cp311, cp312) plus the sdist `pomdp-py-1.3.5.1.tar.gz`. There are **no** win_amd64, macOS, cp313 or cp314 files in any release. CI publishes only from `ubuntu-latest` with a Python 3.8–3.12 matrix, and no cibuildwheel or Windows workflow exists. No issue or PR asks for Windows wheels.

### Cited Findings
- **PyPI JSON metadata:**
  - `info.version` = `1.3.5.1` and `requires_python` = `null`.
  - `requires_dist` = `numpy>=1.18.0`, `scipy>=1.6.0`, `tqdm>=4.55.0`, plus the extras `matplotlib`, `pygame` and `opencv-python` under `[problems]`.
  - **Latest-release files:**

    | File | Size | Uploaded (UTC) |
    |---|---|---|
    | `pomdp_py-1.3.5.1-cp310-cp310-manylinux_2_17_x86_64.manylinux2014_x86_64.whl` | 5,055,188 B | 2024-03-30T17:17:09 |
    | `…cp311-cp311-manylinux…whl` | 5,629,104 B | |
    | `…cp312-cp312-manylinux…whl` | 5,539,954 B | |
    | `…cp38-cp38-manylinux…whl` | 5,169,426 B | |
    | `…cp39-cp39-manylinux…whl` | 5,091,450 B | |
    | `pomdp-py-1.3.5.1.tar.gz` (sdist) | 115,846 B | 2024-03-30T17:16:52 |

  — [PyPI JSON](https://pypi.org/pypi/pomdp-py/json), [PyPI files page](https://pypi.org/project/pomdp-py/#files)
- I scanned the filenames of all 17 releases, from 1.2 through 1.3.5.1, for "win", "macos", "cp313" and "cp314". There were **zero matches**. Every wheel ever uploaded is a manylinux x86_64 build for cp37 to cp312. The 1.3.0 files are yanked. — [PyPI JSON](https://pypi.org/pypi/pomdp-py/json) (parsed locally **[Local test]**)
- **GitHub releases:**
  - Recent releases: v1.3.5.1 (2024-03-30), v1.3.5 (2024-03-29), 1.3.4 (2024-01-27), 1.3.3 (2023-07-25).
  - No release or tag is newer than v1.3.5.1.
  - **Repo stats:** default branch `main`, last push 2025-10-28, 283 stars, 55 forks, 14 open issues.

  — [GitHub releases](https://github.com/h2r/pomdp-py/releases) (via `gh api repos/h2r/pomdp-py/releases`)
- **Commits to `main` since the release:**
  - #69 (2024-04-19): GitHub Actions trigger tweak.
  - #78 and #79 (2025-04): rocksample fixes.
  - #86 (2025-10-25): "Fixing macos CI".
  - #85 (2025-10-28): rocksample improvements and a `--benchmark` flag.
  - None of these touches packaging or wheels.

  — [GitHub commits](https://github.com/h2r/pomdp-py/commits/main)
- **Workflows on `main`:** `build_wheel.yml`, `macos.yml`, `pre_commit.yml`, `pypi_deployment.yml`, `python-package.yml`, `ubuntu.yml`.
  - `pypi_deployment.yml` runs on `ubuntu-latest` with `python-version: ["3.8", "3.9", "3.10", "3.11", "3.12"]` and runs `scripts/pomdp_py_release.sh`.
  - `build_wheel.yml` builds only on `ubuntu-latest` with Python 3.10.
  - `macos.yml` is a test job that runs `pip install -e .` on `macos-latest`. It does not publish wheels.
  - There is no Windows job and no cibuildwheel.

  — [workflows dir](https://github.com/h2r/pomdp-py/tree/main/.github/workflows), [pypi_deployment.yml](https://github.com/h2r/pomdp-py/blob/main/.github/workflows/pypi_deployment.yml)
- **PRs:** of the 40 most recent, the only open one is #68, "An implementation of CC-POMCP" (2024-04-19). No PR adds Windows or macOS wheels or cibuildwheel. — [GitHub PRs](https://github.com/h2r/pomdp-py/pulls?q=is%3Apr)
- **Issues:** searching for "windows", "wheel", "install" and "3.13" turned up only old install issues: #2 (2020), #15 (2021), #17 (2021, "ModuleNotFoundError … basics", where the reporter says it happened "on a windows desktop and macbook") and #24 (2023, a Windows user's Cython-module import errors). The "3.13" search returned nothing, and no issue requests Windows wheels. — [issue #17](https://github.com/h2r/pomdp-py/issues/17), [issue #24](https://github.com/h2r/pomdp-py/issues/24)

### Inferences
- Development activity is low: one minor commit burst in 2025 and no release in more than 2.5 years. A Windows wheel is very unlikely to appear before the course project ends.
- `requires_python` is null, so uv and pip will happily pick the sdist on any Python and any OS. The failure only shows up at build time.

### Gaps
- I did not check TestPyPI or the `dev-latest` GitHub release for stray Windows artifacts. Its workflow builds on Ubuntu only, so any wheels there would also be Linux-only.

---

## Q2. conda-forge, other conda channels, prefix.dev/pixi

### Takeaway
**No conda package of pomdp_py exists** on conda-forge or on any channel indexed by anaconda.org. There is no feedstock and no staged-recipes PR. Conda therefore cannot supply a prebuilt Windows binary.

### Cited Findings
- `https://api.anaconda.org/package/conda-forge/pomdp-py` and `.../conda-forge/pomdp_py` both return **HTTP 404**. — [anaconda.org API](https://api.anaconda.org/package/conda-forge/pomdp-py)
- **anaconda.org search:**
  - `?name=pomdp` returns only R packages: `r/r-pomdp` (latest 1.1.2; linux-64, noarch, osx-64), `r_test/r-pomdp` and `r/r-pomdpsolve`.
  - `?name=pomdp-py` and `?name=pomdp_py` return `[]`.

  — [anaconda.org search API](https://api.anaconda.org/search?name=pomdp)
- **conda-forge feedstock and staged recipes:**
  - `github.com/conda-forge/pomdp-py-feedstock` and `.../pomdp_py-feedstock` both return 404.
  - `gh search prs --repo conda-forge/staged-recipes pomdp` returns no results.

  — [conda-forge GitHub](https://github.com/conda-forge/pomdp-py-feedstock)

### Inferences
- pixi and prefix.dev mirror conda-forge, so they would not have it either.
- The R package `pomdp` is unrelated (it is an R interface to pomdp-solve and SARSOP) and is not a substitute for a Python project.

### Gaps
- The prefix.dev page for `conda-forge/pomdp-py` returned HTTP 200. The site is a single-page app that answers 200 for any path, so this proves nothing. I relied on the anaconda.org API 404 and the missing feedstock instead.

---

## Q3. Forks or third-party builds with Windows wheels

### Takeaway
I found **no** trustworthy (or any) third-party Windows build. None of the 55 GitHub forks shows activity aimed at Windows, and no similarly named package exists on PyPI.

### Cited Findings
- **Forks:** the 55 forks of h2r/pomdp-py have 0–1 stars each. The most recently pushed are `y-veys/pomdp-py` (2026-04-02) and `tukilp21/pomdp-py-tukilp21` (2026-01-11). None is described or released as a Windows build. — [GitHub forks](https://github.com/h2r/pomdp-py/forks)
- **Similar PyPI names:** `https://pypi.org/pypi/pomdp-py-windows/json` returns **404**. — [PyPI](https://pypi.org/pypi/pomdp-py-windows/json)
- **Docker:** the official docs mention a Docker image ("Instructions for using pomdp_py via Docker can be found here", linked to Docker Hub). It is a Linux container, not a Windows binary. — [pomdp_py installation docs](https://h2r.github.io/pomdp-py/html/installation.html)

### Inferences
- Installing a random fork's wheel would be untrustworthy anyway: compiled binary code from an unknown maintainer. It is unnecessary given the WSL route.

### Gaps
- I did not inspect each fork's GitHub Releases page or search PyPI exhaustively for other spellings. A full PyPI name search is not possible through the API. I only checked the obvious name.

---

## Q4. What building from source on Windows actually requires (Cython, compiler, wiki, issues)

### Takeaway
Building from source on Windows needs **only a C compiler, MSVC 14.x**, because uv and pip build in isolation and fetch Cython 3 themselves.

- **What the sdist contains:** `.pyx`/`.pxd` sources only, with no pre-generated `.c` files. Cython must run and MSVC must compile the 14 extension modules.
- **Reproduced failure:** on this machine, which has no MSVC, `uv pip install pomdp-py` (Python 3.12.15) got all the way to `build_ext` and then stopped with `error: Microsoft Visual C++ 14.0 or greater is required. Get it with "Microsoft C++ Build Tools"`.
- **Fix:** install Build Tools for Visual Studio with the "Desktop development with C++" workload (`Microsoft.VisualStudio.Workload.VCTools`).
- **MinGW and clang** are not supported routes for CPython ≥3.5 on Windows.
- **The Windows wiki page dates from 2021.** It predates `pyproject.toml` and its "install Cython first" advice is obsolete.

### Cited Findings
- **Build configuration:**
  - `pyproject.toml` on `main` (still version `1.3.5.1`): `[build-system] requires = ["setuptools", "wheel", "Cython>=3.0.8"]`, `build-backend = "setuptools.build_meta"`.
  - It has no `requires-python` and no upper pins.
  - Black's `target-version` lists py38–py312. That is formatting config only.

  — [pyproject.toml](https://github.com/h2r/pomdp-py/blob/main/pyproject.toml)
- **`setup.py`:**
  - It does `from Cython.Build import cythonize`.
  - It builds one `Extension` per `.pyx` file in `framework`, `algorithms`, `utils`, `representations.distribution`, `representations.belief`, `problems.tiger.cythonize` and `problems.rocksample.cythonize`.
  - It calls `cythonize(..., compiler_directives={"language_level": "3"})`.

  — [setup.py](https://github.com/h2r/pomdp-py/blob/main/setup.py)
- **Sdist contents:** 14 `.pyx`, 12 `.pxd` and 113 `.py` files, and **no `.c` files**. `MANIFEST.in` also lists `thirdparty/pomdp-solve/src/pomdp-solve`, which is absent; this only produces a harmless warning. — [sdist on PyPI](https://pypi.org/project/pomdp-py/#files) (downloaded and listed **[Local test]**)
- **uv builds in isolation:** "uv builds all packages in isolated virtual environments alongside their declared build dependencies" (PEP 517). — [uv docs: project config](https://docs.astral.sh/uv/concepts/projects/config/)
- **Empirical confirmation:** the isolated build ran `build_ext` and printed `building 'pomdp_py.framework.basics' extension`. That means Cython had already been fetched and the `.c` files generated. It then failed with `error: Microsoft Visual C++ 14.0 or greater is required. Get it with "Microsoft C++ Build Tools": https://visualstudio.microsoft.com/visual-cpp-build-tools/`. Nothing was preinstalled except the bare venv. **[Local test]**
- **Windows long-path pitfall (observed):**
  - This machine has `LongPathsEnabled = 0` (`HKLM\SYSTEM\CurrentControlSet\Control\FileSystem`).
  - My first attempt used a deep uv cache directory. It failed *before* the compiler step with `error: could not create 'build\lib.win-amd64-cpython-312\pomdp_py\problems\multi_object_search\models\observation_model.py': No such file or directory`, which is a MAX_PATH (260-character) failure.
  - Mapping a short path (`subst Q:` + `UV_CACHE_DIR=Q:\c`) moved the failure to the MSVC error above.
  - **[Local test]**
- **Official installation docs:**
  - Requirements: "Python 3.8+".
  - Install command: `pip install pomdp-py`, which "should just work for Linux and MacOS."
  - Windows note: "On Windows, you may need to first run `pip install Cython` then run the above command."
  - No mention of a C compiler or of which wheels exist.

  — [pomdp_py installation docs](https://h2r.github.io/pomdp-py/html/installation.html)
- **Wiki page "Installing pomdp‐py on Windows":**
  - Last edited 2021-11-05.
  - The maintainer installed Python 3.8.10, hit `ModuleNotFoundError: No module named 'Cython'`, ran `pip install Cython` (0.29.24) and then `pip install pomdp-py`. That built `pomdp_py-1.3.0.1-cp38-cp38-win_amd64.whl` locally ("Building wheel for pomdp-py (setup.py) ... done"), and `python -m pomdp_py -r tiger` worked.
  - The page never mentions installing a compiler. The author evidently already had MSVC from a Visual Studio install.

  — [wiki: Installing pomdp-py on Windows](https://github.com/h2r/pomdp-py/wiki/Installing-pomdp%E2%80%90py-on-Windows) (cloned via `https://github.com/h2r/pomdp-py.wiki.git`)
- **Compiler requirement:** the Python wiki lists **Microsoft Visual C++ 14.x** for CPython 3.5 through "3.12+". It recommends Visual Studio 2022 or later, or the standalone Build Tools with C++ build tools and a Windows SDK. It says MinGW-w64 works only for Python "up to 3.4". The page is a legacy migrated page and may be dated. — [Python wiki: WindowsCompilers](https://wiki.python.org/python/platforms/WindowsCompilers.html)
- **Build Tools workload:**
  - ID: `Microsoft.VisualStudio.Workload.VCTools` ("Desktop development with C++"). Its required components include C++ Build Tools core features and the Windows Universal C Runtime.
  - **Recommended components:** "MSVC v143 x64/x86 build tools (Latest)" (`Microsoft.VisualStudio.Component.VC.Tools.x86.x64`) and a Windows 11 SDK (`Microsoft.VisualStudio.Component.Windows11SDK.26100`). Use `includeRecommended`, otherwise the compiler itself is not added.

  — [MS Learn: Build Tools component directory](https://learn.microsoft.com/en-us/visualstudio/install/workload-component-id-vs-build-tools)
- **Getting MSVC from Microsoft (doc dated 2026-08-20):**
  - In the installer, "choose **Desktop development with C++** to install the latest released C++ toolset."
  - The command-line Build Tools installer is `vs_buildtools.exe` (Stable: https://aka.ms/vs/stable/vs_buildtools.exe).
  - With winget, "Use `--id Microsoft.VisualStudio.BuildTools` to install the Build Tools on the Stable channel."
  - The page's examples refer to Visual Studio 2026 (version 18.x) and MSVC 14.50/14.51.

  — [MS Learn: Install the MSVC Build Tools](https://learn.microsoft.com/cpp/overview/acquire-msvc)
- **winget pattern used in practice:** `winget install Microsoft.VisualStudio.2022.BuildTools --force --override "--passive --wait --add Microsoft.VisualStudio.Workload.VCTools;includeRecommended"`. — [Microsoft Q&A answer](https://learn.microsoft.com/en-us/answers/a/12391961)
- **Install size:** I found no official figure. One user reported about 7 GB for the core C++ components plus CMake, and others cite 10+ GB. Treat these as rough, unofficial numbers. — [Rust users forum thread](https://users.rust-lang.org/t/how-to-install-rust-microsoft-c-build-tools-on-windows-without-msdn-license/65896)
- **This machine:** no MSVC (`C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe` is absent), and no `cl`, `gcc` or `clang` on PATH. **[Local test]**

### Inferences
- **Suggested commands on Windows once MSVC is installed** (not executed here):
  ```powershell
  # one-time, admin PowerShell (several GB; current Stable = VS 2026 Build Tools)
  winget install -e --id Microsoft.VisualStudio.BuildTools --override "--passive --wait --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
  # then, in the project folder (new terminal)
  uv python pin 3.12          # or 3.13 / 3.14 — see Q5
  uv venv
  uv pip install pomdp-py     # or: uv add pomdp-py
  uv run python -c "import pomdp_py; print(pomdp_py.POUCT)"
  ```
  setuptools locates MSVC automatically through vswhere, so a "Developer Command Prompt" is not needed. This is standard setuptools behaviour that I did not verify on this machine.
- **The long-path failure may also hit the default uv cache path** (`%LOCALAPPDATA%\uv\cache`), depending on the temporary build directory length. I only observed it with a deeper custom path. **Mitigations:**
  - Enable Win32 long paths (admin): `reg add HKLM\SYSTEM\CurrentControlSet\Control\FileSystem /v LongPathsEnabled /t REG_DWORD /d 1 /f`, or the Group Policy equivalent.
  - Or set a short cache path, for example `$env:UV_CACHE_DIR="C:\uvc"`, for the one install.
- **MinGW, clang or zig on native Windows are unsupported and fragile.** setuptools' Windows path is MSVC-centric, and conda-forge calls its m2w64 compilers obsolete (see Q6). I would not recommend these routes for a student project.
- **A low-install alternative** (not tested): build a `win_amd64` wheel once on a GitHub Actions `windows-latest` runner, which ships with MSVC (for example with `uv build --wheel` or cibuildwheel). Download the artifact and run `uv pip install pomdp_py-1.3.5.1-cp312-cp312-win_amd64.whl`. This avoids a local multi-GB install but adds CI plumbing.

### Gaps
- **Not tested end-to-end on Windows with MSVC**, because installing Build Tools was out of bounds. I cannot confirm that the Cython-generated C compiles cleanly under MSVC 14.5x for 1.3.5.1. The 2021 wiki run (1.3.0.1, Cython 0.29) succeeded, and the code compiles under gcc/clang-type compilers on 3.12–3.14 (see Q5). Success with MSVC is likely but not verified.
- I found no GitHub issue reporting a Windows build of 1.3.4/1.3.5.x with Cython 3, numpy 2 or Python 3.12+, either successful or failed.

---

## Q5. Is the "Python <= 3.12" constraint real? uv Python pinning

### Takeaway
The constraint is **only about prebuilt wheels on Linux**, not about source compatibility. The package declares no `requires-python` and no numpy upper bound. Built from the sdist on Linux, 1.3.5.1 imports and runs correctly on **Python 3.13.18 and 3.14.10 with numpy 2.5.4**. Python 3.12 is the newest version with a prebuilt (manylinux) wheel, so on WSL/Linux pinning 3.12 means you don't need a compiler. uv can install and pin any of these Python versions without a system Python.

### Cited Findings
- **No version constraints:** `requires_python: null`. Dependencies are `numpy>=1.18.0`, `scipy>=1.6.0` and `tqdm>=4.55.0`, with no upper bounds. — [PyPI JSON](https://pypi.org/pypi/pomdp-py/json); [pyproject.toml](https://github.com/h2r/pomdp-py/blob/main/pyproject.toml)
- **Resolution on Windows Python 3.12.15:** resolves to `pomdp-py==1.3.5.1`, `numpy==2.5.4`, `scipy==1.18.1`, `tqdm==4.70.1` and `colorama==0.4.6` (`uv pip install --dry-run`). numpy and scipy have Windows wheels; only pomdp-py needs building. **[Local test]**
- **WSL, Python 3.12.3:**
  - pomdp-py installed from the **manylinux wheel** (5.3 MiB), with no compiler present.
  - `basics.cpython-312-x86_64-linux-gnu.so` loaded and the Tiger problem with POUCT (500 sims, 3 steps) ran.
  - It emits harmless `SyntaxWarning: invalid escape sequence` warnings from docstrings.

  **[Local test]**
- **WSL, Python 3.13 and 3.14 without a compiler:** uv falls back to the sdist. The build fails with `error: [Errno 2] No such file or directory: 'cc'`, which confirms there is no cp313/cp314 wheel. **[Local test]**
- **WSL, Python 3.13 and 3.14 with zig as the compiler:** zig came from the PyPI `ziglang` wheel and was used only as a test compiler via `CC`/`LDSHARED`. The build succeeded on both versions. `import pomdp_py` worked (`basics.cpython-313-…so` and `basics.cpython-314-…so`) and the Tiger POUCT run printed "TIGER POUCT OK" with numpy 2.5.4. **[Local test]**
- **uv Python management:**
  - `uv python install 3.12` installs the latest patch release.
  - `uv venv --python 3.12` downloads the interpreter if needed ("By default, uv will automatically download Python versions when needed").
  - `uv python pin` writes `.python-version`.
  - uv respects `requires-python` in `pyproject.toml`.
  - Managed CPython builds come from Astral's `python-build-standalone`.

  — [uv docs: Python versions](https://docs.astral.sh/uv/concepts/python-versions/)
- **uv on this machine:**
  - `uv venv --python 3.12` printed "Downloaded cpython-3.12.15-windows-x86_64-none" and created the venv. I redirected `UV_PYTHON_INSTALL_DIR` to the scratchpad.
  - uv 0.12.24 is installed and already manages CPython 3.14.8 under `C:\Users\cezar\AppData\Roaming\uv\python`, plus a `python3.14.exe` shim in `~/.local/bin`. A uv-managed Python therefore already exists on this machine, besides the Store alias.

  **[Local test]**

### Inferences
- **On native Windows,** pinning 3.12 brings no advantage over 3.13 or 3.14 for pomdp_py itself, because a compile is needed either way. **Inside WSL,** pin 3.12 to get the wheel. Otherwise, install `build-essential` and use any of 3.12–3.14.
- `requires-python = ">=3.12,<3.13"` in the student's `pyproject.toml` together with `uv python pin 3.12` makes the WSL route reproducible.

### Gaps
- MSVC compilation on 3.13/3.14 was not tested (see the Q4 gap). Free-threaded builds (3.13t/3.14t) were not tested.

---

## Q6. Can a venv or conda environment avoid compilation?

### Takeaway
**No.** A venv, including one made with `uv venv`, is just an isolated `site-packages`. It provides neither binaries nor a compiler, and the failure is identical inside it. Conda would help only if (a) a conda package existed, which it does not (Q2), or (b) conda could supply a working compiler. On Windows, conda-forge **cannot redistribute MSVC**: its compiler packages are activation scripts that still need Visual Studio or Build Tools installed separately, and its MinGW (`m2w64-*`) compilers are obsolete.

### Cited Findings
- The reproduced MSVC error happened *inside* a fresh `uv venv --python 3.12` environment. **[Local test]**
- **conda-forge on Windows compilers:**
  - "The default C and C++ compilers are GCC on Linux, Clang on macOS and VS2022 on Windows."
  - "conda-forge is not allowed to redistribute the MSVC compiler used on Windows" and "only provides the activation scripts for an externally installed compiler". Users must "install Microsoft Visual Studio manually."
  - "The `m2w64-*` compiler packages (with the exception of `m2w64-sysroot`) are obsolete and no longer updated." MinGW C++/Fortran "are not ABI-compatible with the default stack."
  - Clang (`clang`/`clang-cl`) can be used on Windows as a conda-forge build compiler.

  — [conda-forge docs: infrastructure / compilers](https://conda-forge.org/docs/maintainer/infrastructure/)

### Inferences
- Using conda (Miniforge) on Windows would just reproduce the same sdist build and need the same MSVC install, with added complexity. It is not worth it for this project.
- The conda-forge `clang`/`clang-cl` packages are meant for conda-build recipes. Making setuptools use `clang-cl` for a pip/uv build on Windows is not a documented, supported workflow, and `clang-cl` still expects the MSVC/Windows SDK headers and libraries anyway. I did not test this.

### Gaps
- I did not test the conda-forge `clang` route empirically; installing conda was out of bounds.

---

## Q7. Other routes (WSL2, Docker, Codespaces/devcontainer), trade-offs, pure-Python fallback, and the ranked workaround list

### Takeaway
**WSL2 (Ubuntu) + uv + Python 3.12 is the lowest-effort, verified-working route on this machine:** the wheel installs in seconds with no compiler. VS Code works seamlessly through the WSL extension. Docker and Codespaces work for the same reason (Linux) but add overhead. **pomdp_py has no pure-Python fallback**: `__init__.py` imports the compiled modules directly.

### Cited Findings
- **WSL on this machine:** WSL2 with an `Ubuntu` distro (Ubuntu 24.04.2 LTS, system Python 3.12.3). It has no `gcc`, `cc`, `pip3` or `uv` installed by default. **[Local test]**
- **WSL install is quick:** a standalone uv in WSL plus `uv venv --python 3.12` and `uv pip install pomdp-py` installed numpy 2.5.4, pomdp-py 1.3.5.1, scipy 1.18.1 and tqdm 4.70.1 ("Prepared 4 packages in 1.67s"). The POUCT Tiger planner then ran. **[Local test]**
- **VS Code with WSL:**
  - Install the WSL extension (`ms-vscode-remote.remote-wsl`), then run `code .` from the distro shell.
  - VS Code runs as client/server: the UI runs on Windows and "the server (your code, Git, plugins, etc)" runs in WSL.
  - The Python extension "must be installed separately on each WSL distribution."
  - Files can be edited on the Linux filesystem or on mounted Windows paths (`/mnt/c`).

  — [MS Learn: Get started using VS Code with WSL](https://learn.microsoft.com/en-us/windows/wsl/tutorials/wsl-vscode) (updated 2026-06-02)
- **No pure-Python fallback:**
  - `pomdp_py/__init__.py` does `from pomdp_py.framework.basics import *`, `from pomdp_py.algorithms.po_uct import POUCT, …`, `from pomdp_py.algorithms.pomcp import POMCP`, `from pomdp_py.algorithms.value_iteration import ValueIteration  # Cython compiled`, and so on.
  - There is no `try/except ImportError` and no `pyximport` anywhere in the package.
  - Core classes (`POMDP`, `Agent`, `Environment`, `Histogram`, `Particles`, `POUCT`, `POMCP`, `ValueIteration`) exist only as `.pyx`.

  — [sdist on PyPI](https://pypi.org/project/pomdp-py/#files) (inspected **[Local test]**); [setup.py](https://github.com/h2r/pomdp-py/blob/main/setup.py)
- **Docker:** an official Docker route exists (linked from the install docs). — [pomdp_py installation docs](https://h2r.github.io/pomdp-py/html/installation.html)

### Inferences — ranked workarounds for this student (effort and reliability)

1. **WSL2 + uv, Python 3.12.** Effort: low, about 10 minutes. Reliability: **verified on this machine.**
   ```bash
   # inside Ubuntu (wsl -d Ubuntu); keep the project on the Linux FS (e.g. ~/projects) for speed, or use /mnt/c/... for the existing repo
   curl -LsSf https://astral.sh/uv/install.sh | sh     # per-user install into ~/.local/bin
   cd ~/projects/canary-pomdp          # or: cd /mnt/c/Users/<you>/Documents/.../CanaryRolloutsUnderNNoisyTelemetry
   uv python pin 3.12
   uv init --bare    # if no pyproject yet; then set requires-python = ">=3.12,<3.13"
   uv add pomdp-py   # pulls the cp312 manylinux wheel; no compiler
   uv run python -c "import pomdp_py; print(pomdp_py.POUCT)"
   code .            # opens VS Code (Windows UI) attached to WSL; install the Python extension "in WSL"
   ```
   To use Python 3.13 or 3.14 inside WSL instead, run `sudo apt install build-essential` first, so uv can compile the sdist.

   Trade-offs: the project runs in Linux, the files are reachable from Windows, and matplotlib output gets saved to files or shown through WSLg. Note that a `.venv` created on Windows and one created in WSL are not interchangeable. Keep one environment per OS, or only run from WSL.
2. **Native Windows + MSVC Build Tools + uv (any Python 3.12–3.14).** Effort: medium, with a multi-GB admin install. Reliability: high in principle, since MSVC is the standard Windows extension compiler, but **not verified here**. Commands are in Q4. Also enable long paths or use a short `UV_CACHE_DIR`. Good if the student wants everything native, for example a Windows Jupyter.
3. **Build a win_amd64 wheel once on GitHub Actions `windows-latest`** and install the downloaded wheel locally. Effort: medium (CI YAML). Reliability: likely but untested. It avoids the local multi-GB install, but a new wheel is needed for each Python minor version.
4. **Docker Desktop or the official pomdp_py Docker image, or a devcontainer.** Effort: medium. Docker Desktop on Windows uses the WSL2 backend anyway, so it adds a layer on top of option 1 for little gain to a solo student.
5. **GitHub Codespaces / devcontainer** (Linux cloud VM). Effort: low to medium. The wheel installs as in option 1, but you depend on the network, a quota and a remote environment. Reasonable as a fallback or for sharing reproducible runs.
6. **Not recommended:** conda or Miniforge (no package, and still needs MSVC); MinGW, zig or clang on native Windows (unsupported for CPython extensions, fragile); unofficial forks or wheels (none exist, and they would be untrusted).
7. **Orthogonal option:** for a 21-state / 3-action / ~10-observation POMDP, exact or point-based value iteration, or a small POMCP, is easy to write in pure NumPy with no compiled dependency. This is outside this note's scope and is noted only as a fallback if every install route is blocked.

### Gaps
- I did not test Docker Desktop, Codespaces or the official pomdp_py Docker image.
- I did not test the WSL route with the project folder on `/mnt/c` versus the Linux filesystem. Performance differences were not measured; the MS doc above says editing on either works.

### Local test record (exact commands run, abridged output)
All Windows tests ran in `C:\Users\cezar\AppData\Local\Temp\claude\a0115671c57a7622\b3ba5792-41ee-4635-b6ff-32d0badfae54\scratchpad\test`. `UV_CACHE_DIR` and `UV_PYTHON_INSTALL_DIR` were redirected into the scratchpad, so nothing was installed system-wide. The WSL tests used `/tmp/pomdptest`, which was deleted afterwards. The scripts are in `...\scratchpad\scripts\wsl_pomdp_test.sh` and `wsl_zig_test.sh`.

1. **Environment:** `uv --version` printed `uv 0.12.24 (… x86_64-pc-windows-msvc)`, and `uv python list --only-installed` showed `cpython-3.14.8-windows-x86_64-none`.
2. **Create the venv:** `uv venv --python 3.12 v312` printed `Downloaded cpython-3.12.15-windows-x86_64-none` and `Creating virtual environment at: v312`.
3. **Dry run:** `uv pip install --dry-run --python v312\Scripts\python.exe pomdp-py` printed `Would install 5 packages: colorama 0.4.6, numpy 2.5.4, pomdp-py 1.3.5.1, scipy 1.18.1, tqdm 4.70.1`.
4. **Real install, deep cache path:** `uv pip install --python v312\Scripts\python.exe pomdp-py` printed `Building pomdp-py==1.3.5.1` and then `error: could not create 'build\lib.win-amd64-cpython-312\pomdp_py\problems\multi_object_search\models\observation_model.py': No such file or directory`. `LongPathsEnabled` was `0x0`.
5. **Real install, short cache path** (`subst Q:` mapped to the scratchpad, `UV_CACHE_DIR=Q:\c`): the build went through `running build_ext` and `building 'pomdp_py.framework.basics' extension`, then failed with `error: Microsoft Visual C++ 14.0 or greater is required. Get it with "Microsoft C++ Build Tools": https://visualstudio.microsoft.com/visual-cpp-build-tools/`.
6. **WSL Ubuntu 24.04.2:**
   - A standalone uv 0.13.7 was installed into `/tmp/pomdptest/bin`.
   - Python 3.12: installed `+ pomdp-py==1.3.5.1` (wheel, "Downloading pomdp-py (5.3MiB)"), printed `IMPORT OK 3.12.3 numpy 2.5.4 …basics.cpython-312-x86_64-linux-gnu.so` and `TIGER POUCT OK`.
   - Python 3.13 and 3.14 without a compiler: the sdist build failed with `error: [Errno 2] No such file or directory: 'cc'`.
7. **WSL with zig cc** (from `uv pip install ziglang`, with `CC`/`LDSHARED` pointing to a `python -m ziglang cc` wrapper):
   - Python 3.13: `IMPORT OK 3.13.18 numpy 2.5.4 …cpython-313…so` and `TIGER POUCT OK`.
   - Python 3.14: `IMPORT OK 3.14.10 numpy 2.5.4 …cpython-314…so` and `TIGER POUCT OK`.
8. **Cleanup:** `subst Q: /D`, and `rm -rf /tmp/pomdptest` in WSL.
