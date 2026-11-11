# Running SARSOP from a Python project on Windows 11 (state as of 2026-11-11)

Scope: every route to SARSOP (or a faithful SARSOP implementation) usable from Python on Windows 11, for a 21-state / 3-action / ~10-observation POMDP. Primary evidence = PyPI/GitHub/CRAN/anaconda.org APIs queried on 2026-11-11, plus a hands-on test of the SARSOP_jll Windows binary in an isolated scratch folder.

Summary of verdict on the earlier claim:
- "SARSOP isn't packaged for Python" — CONFIRMED (no PyPI or conda package bundles it).
- "you'd have to build pomdpsol yourself, most easily under WSL" — REFUTED as a necessity: two independent prebuilt Windows `pomdpsol.exe` builds exist (SARSOP_jll from JuliaBinaryWrappers; rwinlib/appl, shipped inside the CRAN `sarsop` R package). Also, building upstream on current Ubuntu fails at link time without a `-fcommon` workaround.
- "pomdp_py's sarsop wrapper calls an external pomdpsol" — CONFIRMED, but it writes Cassandra `.pomdp`, which crashes the SARSOP_jll binary (see below), and pomdp_py has no Windows wheels.
- "install Julia and use the prebuilt pomdpsol.exe in SARSOP_jll" — WORKS, but Julia is NOT required: the tarball can be downloaded directly; it needs 3 MinGW runtime DLLs, and it only works with `.pomdpx` input (the `.pomdp` parser segfaults due to a bug in the JuliaPOMDP fork).

---

## 1. Is there any PyPI / conda / OS-package-manager / Docker package that bundles SARSOP?

### Takeaway
No. Nothing on PyPI or conda (conda-forge, defaults, r channel) ships a Windows `pomdpsol`. The only "packages" with Windows SARSOP binaries are non-Python: the Julia `SARSOP_jll` artifact and the CRAN R package `sarsop` (Windows binary zip contains `pomdpsol.exe`). A venv cannot change this; conda could only if a package existed, and none does for Windows.

### Cited Findings
- PyPI JSON API returned HTTP 404 (no such project) on 2026-11-11 for: `sarsop`, `pysarsop`, `appl`, `pomdpsol`, `pomdp-solve`, `pomdp_solvers`, `pomdp-solvers`, `sarsop-py`, `pomdp-sarsop`, `pyappl`, `julia-sarsop`, `hsvi`, `pbvi`, `pomdp`, `pomdpy`, `pomdp-tools` — e.g. [pypi.org/pypi/sarsop/json](https://pypi.org/pypi/sarsop/json) (404). Only `pomdp-py`, `ai-toolbox`, `AIToolbox` exist.
- PyPI `ai-toolbox` 0.0.1 is unrelated ("A Python with Tensorflow Toolbox", gr82morozr) — not Svalorzen's AI-Toolbox — [pypi.org/pypi/ai-toolbox/json](https://pypi.org/pypi/ai-toolbox/json).
- `pomdp-py` 1.3.5.1 (uploaded 2024-03-30, MIT) publishes only `manylinux_2_17_x86_64` wheels (cp38–cp312) plus an sdist; zero `win_amd64` wheels — [pypi.org/pypi/pomdp-py/json](https://pypi.org/pypi/pomdp-py/json). It does not bundle pomdpsol (see §5).
- anaconda.org search: no package named `sarsop`, `pomdpsol`, `pomdp-solve`, `r-sarsop`, or `sarsop_jll` in any channel; matches only `r/r-pomdp` and `r/r-pomdpsolve` — [api.anaconda.org/search?name=pomdp](https://api.anaconda.org/search?name=pomdp).
- `r/r-pomdp` (conda "r" channel): latest 1.1.2, platforms only `linux` and `osx`, last upload 2024-01-16 — [api.anaconda.org/package/r/r-pomdp](https://api.anaconda.org/package/r/r-pomdp).
- conda-forge feedstocks `sarsop-feedstock`, `appl-feedstock`, `pomdp-solve-feedstock`, `r-pomdp-feedstock`, `r-sarsop-feedstock` do not exist (GitHub API 404) — e.g. [github.com/conda-forge/sarsop-feedstock](https://github.com/conda-forge/sarsop-feedstock).
- Homebrew formula API 404 for `sarsop`, `appl`, `pomdp-solve` — [formulae.brew.sh/api/formula/sarsop.json](https://formulae.brew.sh/api/formula/sarsop.json). vcpkg has no `ports/sarsop` (404) — [github.com/microsoft/vcpkg/tree/master/ports](https://github.com/microsoft/vcpkg/tree/master/ports). Chocolatey OData query for Id `sarsop` returned 0 entries — [community.chocolatey.org](https://community.chocolatey.org/packages).
- Docker Hub search "sarsop" → one image `nageshwalchatwar/sarsop`, empty description, 231 pulls, last updated 2025-07-29 (unknown third party, unverified contents); "pomdpsol" → no images — [hub.docker.com/v2/search/repositories/?query=sarsop](https://hub.docker.com/v2/search/repositories/?query=sarsop).

### Inferences
- A venv only isolates Python packages; it cannot supply a C++ executable unless a wheel bundles one, and no wheel does. uv/venv therefore changes nothing for SARSOP.
- conda could deliver a native binary, but no conda package for SARSOP exists on Windows (the only related conda package, r-pomdp, is linux/osx-only and stale). Conda is not a route.
- The one Docker image is not trustworthy enough to recommend (no source, no description).

### Gaps
- winget and Scoop manifests were not exhaustively searched (winget-pkgs code search requires auth); no evidence of a package was found anywhere, and none is expected.
- GHCR images were not searched.

---

## 2. Upstream AdaCompNUS/sarsop and forks: maintenance and Windows build support

### Takeaway
Upstream is dormant (last push 2020-01-28) and Windows support is "unofficial"; native Windows `make` fails (Cygwin `sys/times.h` error reported), and builds with GCC ≥ 10 (Ubuntu 22.04+, incl. WSL Ubuntu) fail at link time with duplicate symbols `IP`/`IR` unless `-fcommon` is used. The JuliaPOMDP fork (used for SARSOP_jll) "fixed" those duplicates by renaming, which introduced a crash in the `.pomdp` parser.

### Cited Findings
- AdaCompNUS/sarsop: last push/commit 2020-01-28 ("Update README.md"), 94 stars, 7 open issues, no SPDX licence detected by GitHub (licence lives in `license/` dir) — [api.github.com/repos/AdaCompNUS/sarsop](https://api.github.com/repos/AdaCompNUS/sarsop).
- README: "Tested Operating systems: Linux; Mac OS X (unofficial); Windows (unofficial)"; tested compilers include "gcc/g++ 3.4.4 under Windows (Cygwin)" and "Microsoft Visual C++ 9 in Visual Studio 2008"; "The Visual Studio port is experimental. The generated binaries may behave differently from its Linux counterpart." Build = `cd sarsop/src; make` (GNU make, no CMake). Accepts "POMDP or POMDPX file format" — [AdaCompNUS/sarsop README](https://github.com/AdaCompNUS/sarsop/blob/master/README.md).
- Issue #7 "make error on windows 10" (open, 2023-02-27): Cygwin build fails with `./Utils/CPTimer.h:24:10: fatal error: sys/times.h: No such file or directory` — [AdaCompNUS/sarsop#7](https://github.com/AdaCompNUS/sarsop/issues/7). Issue "How to compile SARSOP under win10 environment?" (2018) still open — [AdaCompNUS/sarsop issues](https://github.com/AdaCompNUS/sarsop/issues).
- Issue #6 "make error on Ubuntu" (2022-12-15): fails on "Ubuntu 22.04, wsl Ubuntu" with `multiple definition of 'IP'` / `'IR'` (pomdp_spec.y vs mdpCassandra.c); reporter: "the cause of the issue is the version of gcc, g++. It succeeded on 9 but failed on 11." — [AdaCompNUS/sarsop#6](https://github.com/AdaCompNUS/sarsop/issues/6).
- GCC 10 changed the default to `-fno-common`, which turns such duplicate tentative definitions into link errors; `-fcommon` restores the old behaviour — [GCC 10 porting guide](https://gcc.gnu.org/gcc-10/porting_to.html); the same `-fcommon` workaround is used by distro maintainers for this error class — [Gentoo bug 707396](https://bugs.gentoo.org/show_bug.cgi?id=707396).
- In upstream, `IP`/`IR` are deliberately shared: `mdpCassandra.c` defines `I_Matrix *IP; I_Matrix *IR;` and allocates them (`IP = malloc(...)`, `IP[a] = newIMatrix(...)`), and the yacc parser fills the same globals — [mdpCassandra.c](https://github.com/AdaCompNUS/sarsop/blob/master/src/Parser/Cassandra/mdpCassandra.c).
- JuliaPOMDP/sarsop is a fork "that contains fixes to cross compile SARSOP on multiple platforms"; last push 2022-07-28; commit 4c0fd70 (PR #1 "Updates for MacOS", 2022-07-27, "clang compiler flagged duplicates - renamed") renames the parser's globals to `I_Matrix *IU; I_Matrix *IV;` in `pomdp_spec.tab.cc` while `mdpCassandra.c` still allocates `IP`/`IR` — [commit 4c0fd70](https://github.com/JuliaPOMDP/sarsop/commit/4c0fd7022b227a58c07558d487f717374884dc32); [fork README](https://github.com/JuliaPOMDP/sarsop).
- The fork's Makefile adds `WIN_CFLAGS = -lpsapi` for Cygwin and `-mfpmath=sse` only on non-aarch64 — [JuliaPOMDP/sarsop src/Makefile](https://github.com/JuliaPOMDP/sarsop/blob/master/src/Makefile).

### Inferences
- The rename means the parser writes into `IU[a]`/`IV[a]`, which are never allocated (NULL) → access violation whenever a Cassandra `.pomdp` file is parsed. This matches the empirical crash in §3 exactly (0xC0000005 on every `.pomdp` input, while `.pomdpx` works). It would affect every SARSOP_jll 0.96.1 platform build, not just Windows; it went unnoticed because SARSOP.jl only writes `.pomdpx`.
- Building under MSYS2/MinGW-w64 natively would likely hit the same `sys/times.h`/POSIX issues as Cygwin; BinaryBuilder cross-compiles the fork for `x86_64-w64-mingw32` successfully with GCC 5.2 (see §3), so a MinGW build is possible, but there is no documented MSYS2 recipe. Not recommended for a solo student.

### Gaps
- No primary report found of someone building SARSOP natively in MSYS2 with modern g++; not tested here (would require installing MSYS2).
- `-fcommon` as the fix for issue #6 is inferred from GCC docs and the error type; not tested here.

---

## 3. SARSOP_jll: prebuilt Windows `pomdpsol.exe` without installing Julia (empirically tested)

### Takeaway
Yes. The x86_64 Windows tarball can be downloaded straight from the JuliaBinaryWrappers GitHub release; `pomdpsol.exe` runs on Windows 11 once three MinGW runtime DLLs (`libstdc++-6.dll`, `libgcc_s_seh-1.dll`, `libwinpthread-1.dll`, taken from the CompilerSupportLibraries_jll artifact) are next to it or on PATH. It solved Tiger in `.pomdpx` format in ~0.02 s with the textbook value (19.37). It crashes on any Cassandra `.pomdp` input (and so does its `pomdpconvert.exe`), so you must write `.pomdpx` yourself.

### Cited Findings
- SARSOP_jll releases: `SARSOP-v0.96.1+0` published 2022-07-28 (latest) and `SARSOP-v0.96.0+0` 2020-10-01; assets include `SARSOP.v0.96.1.x86_64-w64-mingw32-cxx11.tar.gz`, `...-cxx03.tar.gz`, and i686 variants — [JuliaBinaryWrappers/SARSOP_jll.jl releases](https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl/releases).
- Exact URL used (the artifact Julia itself selects for x86_64 Windows, `cxxstring_abi = "cxx11"`, sha256 `23e5a598bf7242ddbfa9793dbab9eda3fa5d0db2fe1ae859dbbe0fb884106cc6`): `https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl/releases/download/SARSOP-v0.96.1+0/SARSOP.v0.96.1.x86_64-w64-mingw32-cxx11.tar.gz` — [SARSOP_jll Artifacts.toml](https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl/blob/main/Artifacts.toml). URL pattern: `.../releases/download/SARSOP-v{ver}+{build}/SARSOP.v{ver}.{arch}-w64-mingw32-{cxx03|cxx11}.tar.gz`.
- SARSOP_jll 0.96.1+0 Project.toml declares no dependency on CompilerSupportLibraries_jll (deps: JLLWrappers, Pkg, Libdl, Artifacts) — [Project.toml](https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl/blob/main/Project.toml).
- Build recipe: source `GitSource("https://github.com/JuliaPOMDP/sarsop.git", "4c0fd7022b227a58c07558d487f717374884dc32")`; `make CC=${CC} CXX=${CXX} LINKER=${CXX}`; renames `bin/*` to `*.exe` on mingw; products pomdpsol, pomdpsim, pomdpeval, pomdpconvert, polgraph — [Yggdrasil S/SARSOP/build_tarballs.jl](https://github.com/JuliaPackaging/Yggdrasil/blob/master/S/SARSOP/build_tarballs.jl).
- Historic Windows problem: SARSOP.jl issue #43 (2020-10-07) "pomdpsol.exe failure on Windows", `ProcessExited(3221225781)` (= 0xC0000135, DLL not found); running the exe directly reported missing `libgcc_s_seh-1.dll` and `libstdc++-6.dll`; closed 2021-04-10 with "I think this works now because no one reported problems in the class" — [SARSOP.jl#43](https://github.com/JuliaPOMDP/SARSOP.jl/issues/43).
- CompilerSupportLibraries_jll latest release `CompilerSupportLibraries-v1.5.7+0` (2026-07-19); Windows asset `CompilerSupportLibraries.v1.5.7.x86_64-w64-mingw32-libgfortran5.tar.gz` (sha256 `ae97a9cd4dcb1856e286e98c1c40c1c7e024436980908ee5c0466daffc3452cb`) contains `bin/libstdc++-6.dll`, `libgcc_s_seh-1.dll`, `libwinpthread-1.dll`, etc. — [CompilerSupportLibraries_jll releases](https://github.com/JuliaBinaryWrappers/CompilerSupportLibraries_jll.jl/releases).
- Licence files shipped in the artifact (`share/licenses/SARSOP/`): `GPL-2.0.txt`, `APACHE LICENSE-2.0.txt`, `zlib.txt`, `License` ("Part of APPL makes use of code based on an early version of ZMDP ... Apache License 2.0. The POMDPX parser makes use of TinyXML ... zlib License. The rest of APPL is released under GNU General Public License V2.") — artifact contents, consistent with [SARSOP.jl README licence section](https://github.com/JuliaPOMDP/SARSOP.jl).

#### Empirical test (run on this machine, 2026-11-11, all inside the session scratchpad `C:\Users\cezar\AppData\Local\Temp\claude\a0115671c57a7622\b3ba5792-41ee-4635-b6ff-32d0badfae54\scratchpad`)
1. `curl -sL -o SARSOP.tar.gz "https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl/releases/download/SARSOP-v0.96.1%2B0/SARSOP.v0.96.1.x86_64-w64-mingw32-cxx11.tar.gz"` → 26,031,725 bytes, sha256 matched Artifacts.toml. Extracted: `bin/pomdpsol.exe` (21.8 MB, unstripped), `pomdpconvert.exe`, `pomdpsim.exe`, `pomdpeval.exe`, `polgraph.exe`, `lib/libappl.a`, licences, build log. Build log: `x86_64-w64-mingw32-g++ (GCC) 5.2.0`, BinaryBuilder 0.5.5.
2. DLL names embedded in `pomdpsol.exe`: `KERNEL32.dll, msvcrt.dll, PSAPI.DLL, libstdc++-6.dll, libgcc_s_seh-1.dll` (+ the `libgcj-16.dll` string from MinGW's CRT, a lazy lookup, not a hard import).
3. `pomdpsol.exe --help` from Git Bash worked (only because Git for Windows' `mingw64/bin` happens to contain `libstdc++-6.dll`). `pomdpsol.exe --version` → `Approximate POMDP Planning (APPL) Toolkit Version 0.9`.
4. From PowerShell with `PATH=C:\WINDOWS\system32;C:\WINDOWS` → exit code `-1073741515` (0xC0000135 STATUS_DLL_NOT_FOUND).
5. Downloaded CompilerSupportLibraries v1.5.7 Windows tarball into a separate folder (18.4 MB). Copied `pomdpsol.exe` + `libstdc++-6.dll` + `libgcc_s_seh-1.dll` + `libwinpthread-1.dll` into one folder (46.9 MB total), clean PATH:
   `pomdpsol.exe tiger.pomdpx --precision 0.001 --output bundle.policy` → exit 0, "target precision reached / precision reached : 0.000977", 33 trials, 936 backups, LB 19.3711 / UB 19.3721, wall time ≈ 0.02 s. Removing `libwinpthread-1.dll` → 0xC0000135 again, so all three DLLs are required.
6. Output policy (`.policy`, XML):
   ```xml
   <Policy version="0.1" type="value" model="tiger.pomdpx" ...>
   <AlphaVector vectorLength="2" numObsValue="1" numVectors="5">
   <Vector action="1" obsValue="0">-81.5975 28.4025 </Vector>
   <Vector action="0" obsValue="0">3.01448 24.6954 </Vector>
   <Vector action="0" obsValue="0">24.6954 3.01452 </Vector>
   <Vector action="2" obsValue="0">28.4025 -81.5975 </Vector>
   <Vector action="0" obsValue="0">19.3711 19.3711 </Vector>
   </AlphaVector> </Policy>
   ```
7. Cassandra `.pomdp` input: three Tiger variants (named states with hyphens, short names, numeric `states: 2`) all crashed with exit `-1073741819` (0xC0000005 access violation) and no output under the default parser; `pomdpconvert.exe tiger.pomdp` crashed the same way. Same crash with Git's MinGW DLLs instead of CSL's. The `--fast` alternate parser instead rejected the files (`ERROR: line 3: syntax error in states statement`; `line 7: syntax error in T statement`) — it does not accept matrix-form or hyphenated identifiers.
8. The `cxx03` artifact crashed (0xC0000005) on all inputs including `.pomdpx` when paired with CSL's (cxx11-ABI) libstdc++ — use the `cxx11` artifact.
9. POMDPX gotcha: `<ProbTable>uniform</ProbTable>` in the transition function was rejected (`uniform keyword can only be used for initial belief`); `identity` was accepted; write explicit numbers instead.

### Inferences
- Minimal "no Julia, no compiler" recipe: download the two tarballs above, copy `pomdpsol.exe` + 3 DLLs into e.g. `tools/sarsop/` of the project (≈47 MB; consider `.gitignore` and a download script rather than committing), call it via `subprocess.run([...])`, parse `.policy` with `xml.etree.ElementTree`. Must write `.pomdpx` (flat: one StateVar with 21 values, one ObsVar with 10, one ActionVar with 3, TBL entries `<Instance>a - -</Instance>` with full row-major matrices — the `"action - -"` full-table form was verified in the Tiger test).
- Reading back: `action` attribute = 0-based index into the ActionVar `ValueEnum` order; vector entries are in StateVar `ValueEnum` order; `obsValue` is the fully-observed-variable index (always 0 for a plain POMDP). The alpha vectors are SARSOP's lower bound; `max_alpha · b0` = lower bound reported in the log.
- Licence (inference, not legal advice): APPL is GPL-2.0 (with Apache-2.0 and zlib parts). Invoking it as a separate process from your own Python code is generally treated as "mere aggregation", so it does not force your code to be GPL; if you redistribute the exe (e.g. commit it to a public repo), include the licence files and a pointer to the source (JuliaPOMDP/sarsop @ 4c0fd70).
- The `.pomdp` crash is a real bug, so the earlier "hybrid trick" claim is incomplete: anything that feeds `.pomdp` to this binary (pomdp_py's `sarsop()`, its `to_pomdpx_file` which uses `pomdpconvert`) will fail on Windows with this artifact.

### Gaps
- The `.policy` produced by `pomdpsol` was verified only for Tiger; a 21-state model was not run (no model file available yet).
- Binary is unsigned/unknown provenance beyond the official JuliaBinaryWrappers release and its published sha256; no malware scan performed.

---

## 4. Julia from Python (juliacall / juliapkg) with SARSOP.jl or NativeSARSOP.jl

### Takeaway
Works in principle and is fully automatic (`pip/uv add juliacall` → juliapkg downloads Julia), but it is heavy (~300 MB Julia download, multi-minute first-time package install/precompile) for a 21-state problem. Its real advantage: NativeSARSOP.jl is a pure-Julia SARSOP that takes tabular arrays directly (no file format), and SARSOP.jl drives the same SARSOP_jll binary with correct DLL handling.

### Cited Findings
- juliacall / PythonCall.jl latest v0.9.37 (2026-10-13), MIT, repo pushed 2026-11-11 — [JuliaPy/PythonCall.jl](https://github.com/JuliaPy/PythonCall.jl); PyPI `juliacall` 0.9.37 — [pypi.org/project/juliacall](https://pypi.org/project/juliacall/). `juliapkg` 0.1.28 — [pypi.org/project/juliapkg](https://pypi.org/project/juliapkg/).
- juliapkg's Julia discovery order: `-X juliapkg-exe` / `PYTHON_JULIAPKG_EXE`; `julia` on PATH; `juliaup` on PATH; "Otherwise, JuliaPkg downloads a compatible version of Julia and installs it into the Julia project." It keeps a separate Julia project per venv/conda env; `PYTHON_JULIAPKG_OFFLINE=yes` disables installs — [pyjuliapkg README](https://github.com/JuliaPy/pyjuliapkg).
- Latest stable Julia (1.13.3) Windows x64 download is 294.8 MB (zip) / 303.4 MB (tar.gz) — [julialang-s3 versions.json](https://julialang-s3.julialang.org/bin/versions.json).
- SARSOP.jl v0.6.0 (2025-06-19): wraps the C++ SARSOP via SARSOP_jll and writes POMDPX via POMDPXFiles.jl; usage `solver = SARSOPSolver(); policy = solve(solver, pomdp)`; README points to NativeSARSOP "that avoids the pomdpx file bottleneck" — [JuliaPOMDP/SARSOP.jl](https://github.com/JuliaPOMDP/SARSOP.jl).
- NativeSARSOP.jl v0.1.4 (2025-06-27), MIT, 6 stars: "a native julia implementation of the SARSOP POMDP algorithm. It has comparable speed to the wrapped C++ solver" — [JuliaPOMDP/NativeSARSOP.jl](https://github.com/JuliaPOMDP/NativeSARSOP.jl). `SARSOPSolver` keyword defaults: `epsilon=0.5, precision=1e-3, kappa=0.5, delta=0.1, max_time=1.0, max_steps=typemax(Int), verbose=true, init_lower=BlindLowerBound, init_upper=FastInformedBound, prunethresh=0.10`; returns a POMDPTools `AlphaVectorPolicy` — [NativeSARSOP src/solver.jl](https://github.com/JuliaPOMDP/NativeSARSOP.jl/blob/main/src/solver.jl).
- POMDPModels `TabularPOMDP(T, R, O, discount)` with `T[sp, a, s]` (S×A×S), `R[s, a]` (S×A), `O[o, a, sp]` (O×A×S) — [POMDPModels src/Tabular.jl](https://github.com/JuliaPOMDP/POMDPModels.jl/blob/master/src/Tabular.jl).

### Inferences
- Sketch (untested here): `import juliapkg; juliapkg.add("NativeSARSOP", "<uuid from NativeSARSOP's Project.toml>")` plus POMDPs, POMDPModels, POMDPTools; then `from juliacall import Main as jl; jl.seval("using POMDPs, POMDPModels, NativeSARSOP, POMDPTools")`; build `m = jl.TabularPOMDP(T, R, O, 0.95)` from NumPy arrays (Julia is column-major, 1-based; pass arrays with the shapes above); `pol = jl.solve(jl.SARSOPSolver(max_time=60.0, precision=1e-3), m)`; read `pol.alphas` (vector of vectors) and `pol.action_map` back to NumPy. Note the 1.0 s default `max_time`.
- First run on Windows: ~300 MB Julia + registry clone + POMDPs ecosystem precompilation; expect several minutes and a few hundred MB more in `~/.julia`. Subsequent runs still pay Julia startup/JIT (seconds). Robust enough for a one-off cross-check, overkill as the project's main solver.
- Using SARSOP.jl (not Native) via juliacall avoids the DLL problem (Julia's `bin` supplies libstdc++), and uses `.pomdpx`, so it does not hit the `.pomdp` crash.

### Gaps
- juliacall + NativeSARSOP on this Windows machine was not executed (would install Julia system-wide-ish under the user profile; outside the allowed test scope). Exact first-run time and disk usage are therefore estimates.
- NativeSARSOP registry UUID not verified.

---

## 5. pomdp_py's SARSOP integration

### Takeaway
`pomdp_py.sarsop(agent, pomdpsol_path, ...)` only shells out to an external `pomdpsol`, after writing a Cassandra `.pomdp` from a pomdp_py `Agent`; it then parses the `.policy` XML into an `AlphaVectorPolicy`. On Windows it is doubly impractical: pomdp_py has no Windows wheel (Cython build needs MSVC), and the only easily available Windows `pomdpsol` (SARSOP_jll) crashes on `.pomdp`. Its policy parser is ~6 lines and trivially reimplemented.

### Cited Findings
- `sarsop(agent, pomdpsol_path, discount_factor=0.95, timeout=30, memory=100, precision=0.5, pomdp_name="temp-pomdp", remove_generated_files=False, logfile=None)`: requires enumerable `agent.all_states/all_actions/all_observations`; calls `to_pomdp_file(agent, "./temp-pomdp.pomdp")`, then `subprocess.Popen([pomdpsol_path, "--timeout", ..., "--memory", ..., "--precision", ..., "--output", "temp-pomdp.policy", pomdp_path])`, then `AlphaVectorPolicy.construct(policy_path, all_states, all_actions)` — [pomdp_py/utils/interfaces/solvers.py](https://github.com/h2r/pomdp-py/blob/main/pomdp_py/utils/interfaces/solvers.py).
- `vi_pruning(agent, pomdp_solve_path, ...)` does the same for Cassandra's `pomdp-solve` (`.alpha`/`.pg` output) — same file.
- `to_pomdpx_file(agent, pomdpconvert_path, ...)` writes `.pomdp` then runs `pomdpconvert`; docstring: "I tested on Ubuntu 18.04, gcc version 7.5.0" — [pomdp_py/utils/interfaces/conversion.py](https://github.com/h2r/pomdp-py/blob/main/pomdp_py/utils/interfaces/conversion.py).
- `AlphaVectorPolicy.construct(..., solver="pomdpsol")`: `root = ET.parse(policy_path).getroot(); for vector in root.find("AlphaVector").iter("Vector"): action = actions[int(vector.attrib["action"])]; alpha_vector = tuple(map(float, vector.text.split()))` — same file.
- Note the defaults `precision=0.5`, `timeout=30`, `memory=100` (MB) — coarser than pomdpsol's own default precision 1e-3 (from `pomdpsol --help` output in §3).
- pomdp-py: latest 1.3.5.1 (2024-03-30), repo last pushed 2025-10-28, MIT; only manylinux wheels — [pypi.org/project/pomdp-py](https://pypi.org/project/pomdp-py/); [h2r/pomdp-py](https://github.com/h2r/pomdp-py).

### Inferences
- The wrapper can be used standalone only if you build a pomdp_py `Agent` (or copy the 30 lines). For this project it is simpler to write your own `.pomdpx` writer + subprocess call + the 6-line ET parser; no need to install pomdp_py at all.
- Installing pomdp_py on Windows via uv would trigger an sdist build of its Cython extensions, which needs MSVC Build Tools (not known to be installed).

### Gaps
- Did not attempt `uv pip install pomdp-py` on Windows (no Python installed; would require MSVC).

---

## 6. Other Python-accessible SARSOP/PBVI/HSVI options (R, AI-Toolbox, pure Python, pomdp-solve)

### Takeaway
A second prebuilt Windows SARSOP exists: the CRAN `sarsop` R package's Windows binary zip contains `bin/x64/pomdpsol.exe` (an MSVC 2013 build from rwinlib/appl, upstream code, so its `.pomdp` parser should not have the fork bug). R `pomdp` (Hahsler) calls it and also bundles pomdp-solve via `pomdpSolve`; usable from Python via rpy2 but that requires installing R. No credible pure-Python SARSOP exists; small PBVI repos exist; for 21 states the student's own PBVI/grid VI is adequate.

### Cited Findings
- CRAN `sarsop` 0.6.16, published 2025-04-16, GPL-2, maintainer Carl Boettiger; Windows binaries `sarsop_0.6.16.zip` for r-devel/r-release/r-oldrel — [CRAN sarsop](https://cran.r-project.org/web/packages/sarsop/index.html); repo [boettiger-lab/sarsop](https://github.com/boettiger-lab/sarsop) (pushed 2025-04-15).
- The CRAN Windows zip (`https://cloud.r-project.org/bin/windows/contrib/4.5/sarsop_0.6.16.zip`, 2.9 MB, "Built: R 4.5.3; x86_64-w64-mingw32; 2026-11-06") contains `sarsop/bin/x64/pomdpsol.exe` (773,632 B), `pomdpconvert.exe`, `pomdpsim.exe`, `pomdpeval.exe`, `polgraph.exe` (+ i386). Embedded DLL names: `KERNEL32.dll, MSVCP120.dll, MSVCR120.dll` (Visual C++ 2013 runtime); version string "APPL Toolkit Version 0.9" — inspected (not executed) from the zip; [CRAN Windows contrib](https://cloud.r-project.org/bin/windows/contrib/4.5/).
- Source of those exes: `src/Makevars.win` copies `../windows/appl-0.96/bin` into `inst/`; `tools/winlibs.R` "Build against MS Visual Studio builds of APPL" and downloads `https://github.com/rwinlib/appl/archive/v0.96.zip` — [boettiger-lab/sarsop tools/winlibs.R](https://github.com/boettiger-lab/sarsop/blob/master/tools/winlibs.R). rwinlib/appl ("For SARSOP algorithm", created 2016-04-06, last push 2016-04-08) contains `bin/x64/pomdpsol.exe` etc. — [rwinlib/appl](https://github.com/rwinlib/appl).
- R wrapper calls the exe via `processx::run(path, args)` where on Windows `path = system.file("bin", package="sarsop")/<r_arch>/pomdpsol.exe` — [boettiger-lab/sarsop R/appl.R](https://github.com/boettiger-lab/sarsop/blob/master/R/appl.R).
- CRAN `pomdp` 1.2.7 (2026-09-23, GPL ≥3, Hahsler): Imports `pomdpSolve (>= 1.0.4)`, Suggests `sarsop`; `solve_SARSOP()` writes a Cassandra `.pomdp` (`write_POMDP`) and calls `sarsop::pomdpsol`, reading back with `sarsop::read_policyx` — [crandb pomdp](https://crandb.r-pkg.org/pomdp); [mhahsler/pomdp R/solve_SARSOP.R](https://github.com/mhahsler/pomdp/blob/master/R/solve_SARSOP.R).
- CRAN `pomdpSolve` 1.0.7 (2026-09-23): Windows zip contains `pomdpSolve/bin/x64/pomdp-solve.exe` (480,928 B) — [CRAN Windows contrib pomdpSolve_1.0.7.zip](https://cloud.r-project.org/bin/windows/contrib/4.5/pomdpSolve_1.0.7.zip); [mhahsler/pomdpSolve](https://github.com/mhahsler/pomdpSolve).
- rpy2 3.6.9 (2026-10-11) ships a pure-Python wheel; its README says "The CI pipeline builds binary wheels for Linux, MacOS, and Windows" but R must be installed separately — [pypi.org/project/rpy2](https://pypi.org/project/rpy2/).
- AI-Toolbox (Svalorzen): GPL-3.0, last push 2025-03-18, 672 stars; Python bindings are built from source (C++/Boost), not on PyPI (the PyPI `AIToolbox`/`ai-toolbox` names are unrelated) — [Svalorzen/AI-Toolbox](https://github.com/Svalorzen/AI-Toolbox).
- GitHub "sarsop language:python": `ShiliSheng/POMDP-SARSOP` ("A python implementation of SARSOP", 0 stars, GPL-3.0, created 2024-05-24, two files `model.py`, `sarsop.py` ~10 KB); others are course projects that call the binary — [GitHub search](https://github.com/search?q=sarsop+language%3APython&type=repositories); [ShiliSheng/POMDP-SARSOP](https://github.com/ShiliSheng/POMDP-SARSOP).
- PBVI in Python: `namoshizun/PyPOMDP` (PBVI + POMCP, 120 stars, last push 2021-08-12), `rmoehn/piglet_pbvi` (12 stars, 2020) — [PyPOMDP](https://github.com/namoshizun/PyPOMDP); [piglet_pbvi](https://github.com/rmoehn/piglet_pbvi). No maintained HSVI Python package found.

### Inferences
- The rwinlib/CRAN `pomdpsol.exe` is a small (0.77 MB), self-contained MSVC build needing only the VC++ 2013 runtime (`msvcr120.dll`/`msvcp120.dll` are present in `C:\Windows\System32` on this machine). It can be extracted from the CRAN zip or downloaded from rwinlib/appl without installing R. Because it is built from upstream code (pre-rename), it likely parses `.pomdp` correctly — making it the better candidate if the student wants to write Cassandra `.pomdp`. Caveat: the APPL README calls the VS port "experimental ... may behave differently from its Linux counterpart", and it is a 2016 build.
- rpy2 + R `pomdp` works only after installing R for Windows (~100 MB) plus CRAN packages; it adds a second runtime for no gain over calling the exe directly.
- The ShiliSheng repo is an unreviewed 10 KB script — not a credible "faithful SARSOP". For a 21-state model, the student's own exact-ish solvers (grid VI, PBVI with dense belief sets) can be cross-checked against SARSOP's lower/upper bounds from the binary.
- pomdp-solve (Cassandra) for exact/incremental pruning VI on Windows: `pomdp-solve.exe` from the CRAN `pomdpSolve` zip is the easiest prebuilt one; 21 states × 3 actions × 10 obs is plausibly small enough for incremental pruning with a horizon/time limit, giving an independent cross-check.

### Gaps
- Neither the CRAN/rwinlib `pomdpsol.exe` nor `pomdp-solve.exe` was executed (instructions limited execution to JuliaBinaryWrappers binaries), so their `.pomdp` handling on Windows 11 is unverified.
- Quality/correctness of the Python PBVI repos was not reviewed.

---

## 7. WSL route

### Takeaway
Viable but needs a compile workaround on modern Ubuntu: upstream fails to link with GCC ≥ 10 (Ubuntu 22.04/24.04) unless `-fcommon` is added; the JuliaPOMDP fork links but has the `.pomdp` crash. Windows-side Python can call it via `wsl` with `/mnt/c/...` paths, or the whole project can live in WSL.

### Cited Findings
- Build = `git clone https://github.com/AdaCompNUS/sarsop.git; cd sarsop/src; make` → `pomdpsol`, `pomdpsim`, `pomdpeval`, `polgraph`, `pomdpconvert` — [AdaCompNUS/sarsop README](https://github.com/AdaCompNUS/sarsop/blob/master/README.md).
- Upstream Makefile: `CFLAGS = -g -w -O3 $(INCDIR) -msse2 -mfpmath=sse $(CYGWIN_CFLAGS)`, `CXXFLAGS = $(CFLAGS)`, `CC = gcc`, `CXX = g++`, `LINKER = g++`, `install:` target with `DESTDIR` — [src/Makefile](https://github.com/AdaCompNUS/sarsop/blob/master/src/Makefile).
- "Failed: Ubuntu 22.04, wsl Ubuntu" with `multiple definition of 'IP'`; "succeeded on [gcc] 9 but failed on 11" — [AdaCompNUS/sarsop#6](https://github.com/AdaCompNUS/sarsop/issues/6); GCC 10 defaults to `-fno-common` — [GCC 10 porting guide](https://gcc.gnu.org/gcc-10/porting_to.html).

### Inferences (steps not executed here)
- In WSL Ubuntu:
  ```bash
  sudo apt update && sudo apt install -y build-essential git
  git clone https://github.com/AdaCompNUS/sarsop.git && cd sarsop/src
  sed -i 's/^CFLAGS        = -g -w -O3/& -fcommon/' Makefile   # GCC>=10 workaround
  make -j"$(nproc)"
  ./pomdpsol --help
  ```
- From Windows Python: `subprocess.run(["wsl", "-e", "/home/<user>/sarsop/src/pomdpsol", "/mnt/c/Users/.../model.pomdpx", "--output", "/mnt/c/Users/.../model.policy", "--precision", "1e-3"], check=True)`; convert paths with `wsl wslpath -a 'C:\...'` or by hand (`C:\x\y` → `/mnt/c/x/y`). Each call pays WSL startup (~sub-second when the VM is warm).
- Alternatively run the whole Python project inside WSL with uv (Linux), where pomdp_py's manylinux wheel also installs, so `pomdp_py.sarsop(agent, "/path/pomdpsol")` works as designed.

### Gaps
- The `-fcommon` sed fix and the WSL build were not executed in this session.

---

## Route comparison (for the report writer)

| Route | Prebuilt Windows binary | Needs install of | Input format | Read-back | Status / licence | Known problems |
|---|---|---|---|---|---|---|
| A. SARSOP_jll tarball direct (no Julia) | Yes (v0.96.1+0, 2022-07-28) | nothing; download 26 MB + 18 MB tarballs, keep exe + 3 DLLs | `.pomdpx` only | parse `.policy` XML with `xml.etree` | GPL-2.0 (+Apache-2.0, zlib); fork dormant since 2022 | `.pomdp` → access violation (fork bug); needs libstdc++/libgcc/winpthread DLLs; use cxx11 variant. **Tested: works.** |
| B. rwinlib/appl or CRAN `sarsop` zip exe (no R) | Yes (MSVC 2013 build, 2016) | VC++ 2013 runtime (present on this PC) | `.pomdp` and `.pomdpx` (expected) | same XML | GPL-2.0; 2016 binary | Untested here; "experimental" VS port per upstream README |
| C. juliacall + NativeSARSOP.jl / SARSOP.jl | Julia auto-downloaded | juliacall (PyPI) → ~300 MB Julia + packages | NumPy arrays → `TabularPOMDP` | `policy.alphas`, `action_map` via juliacall | MIT (Native), active 2025 | heavy first run; NativeSARSOP default `max_time=1.0` s |
| D. pomdp_py `sarsop()` | No (and no Windows wheel) | MSVC to build pomdp_py; plus a pomdpsol | writes `.pomdp` | `AlphaVectorPolicy` | MIT, last release 2024-03 | `.pomdp` crashes SARSOP_jll exe; Windows install needs compiler |
| E. R `pomdp`/`sarsop` via rpy2 | Yes (CRAN Windows zips) | R for Windows + rpy2 | R model / `.pomdp` | R objects → Python | GPL; CRAN active 2025–2026 | Extra runtime; untested |
| F. WSL build | n/a | WSL Ubuntu + build-essential | `.pomdp`/`.pomdpx` | XML | upstream dormant 2020 | GCC ≥10 link error → add `-fcommon` |
| G. pomdp-solve exe (CRAN `pomdpSolve` zip) | Yes | nothing | `.pomdp` | `.alpha` text | GPL ≥3, 2026-09 | exact VI, not SARSOP; untested |
