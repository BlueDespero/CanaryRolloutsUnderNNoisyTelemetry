# Download SARSOP, skip the compiler entirely

Both claims are right about what is missing and wrong about what follows from it. **pomdp_py 1.3.5.1 (30 March 2024, still the latest release) ships only manylinux x86_64 wheels for CPython 3.8-3.12.** On Windows, uv therefore builds it from source, and the build fails with "Microsoft Visual C++ 14.0 or greater is required". This was reproduced on this machine. No conda package, fork or third-party Windows wheel exists. **The "Python ≤ 3.12" part is wrong, though.** The source compiles and runs on 3.13 and 3.14. Version 3.12 matters only because it is the newest version with a Linux wheel, which is what makes WSL the zero-compiler route for pomdp_py. **SARSOP really has no Python or conda package, but nobody has to build it.** The JuliaBinaryWrappers release of SARSOP_jll contains a prebuilt Windows `pomdpsol.exe`. With three MinGW runtime DLLs beside it, it solved Tiger on this machine in about 0.02 s at the textbook value, with no Julia and no compiler. Building it "the easy way" in WSL actually fails at link time on Ubuntu 22.04 and later unless you add `-fcommon`. A venv or conda environment changes nothing, because neither can supply a compiled binary that nobody has packaged. The recommended stack therefore needs no compiler at all:

- **Environment:** native Windows, uv, Python 3.12.
- **Solvers:** hand-written NumPy/SciPy solvers that follow the textbook. A 135-line prototype reproduced the reference Tiger values.
- **Off-the-shelf cross-check:** the pure-Python `pomdp-toolkit` wheel, for PBVI, Perseus and HSVI.
- **SARSOP:** the downloaded `pomdpsol.exe`, fed `.pomdpx` files. Its `.pomdp` parser crashes because of a bug in the fork it was built from.
- **WSL:** only if pomdp_py's online planners are wanted.

## pomdp_py: Linux-only wheels confirmed, the 3.12 ceiling is not

### What PyPI actually serves

The wheel claim checks out exactly. PyPI's metadata for pomdp-py lists version 1.3.5.1 with `requires_python: null`. Its only binary files are five `manylinux_2_17_x86_64` wheels (cp38 to cp312), plus a 116 KB source distribution. A scan of all 17 releases, from 1.2 to 1.3.5.1, found **zero Windows, macOS, cp313 or cp314 files** ([PyPI JSON](https://pypi.org/pypi/pomdp-py/json)). The cause is structural. The release workflow runs only on `ubuntu-latest` with a Python 3.8-3.12 matrix. There is no Windows job and no cibuildwheel ([pypi_deployment.yml](https://github.com/h2r/pomdp-py/blob/main/.github/workflows/pypi_deployment.yml)). Only five commits have landed since the release, all CI or example fixes, and no open PR or issue asks for Windows wheels ([GitHub commits](https://github.com/h2r/pomdp-py/commits/main)). With no release in over 2.5 years, a Windows wheel will not appear before 4 December.

### Why a native Windows install fails

On Windows, uv falls back to the source distribution, and the failure has two layers. The sdist contains only `.pyx`/`.pxd` sources and no pre-generated C. It declares `Cython>=3.0.8` as a build requirement ([pyproject.toml](https://github.com/h2r/pomdp-py/blob/main/pyproject.toml)), and uv fetches that automatically into an isolated build environment ([uv docs](https://docs.astral.sh/uv/concepts/projects/config/)). So the official docs' advice to "first run `pip install Cython`" is obsolete ([pomdp_py installation docs](https://h2r.github.io/pomdp-py/html/installation.html)). So is the 2021 wiki page, whose author evidently already had Visual Studio ([wiki](https://github.com/h2r/pomdp-py/wiki/Installing-pomdp%E2%80%90py-on-Windows)).

On this machine, a clean `uv venv --python 3.12` plus `uv pip install pomdp-py` reached `building 'pomdp_py.framework.basics' extension` and then stopped. The error was **`Microsoft Visual C++ 14.0 or greater is required`** ([local test record](../research_notes/Python%20POMDP%20solvers%20on%20Windows/pomdp_py_windows.md)). Before that, the first attempt failed even earlier with a path longer than 260 characters, because `LongPathsEnabled = 0` here. A short `UV_CACHE_DIR` moved the failure on to the compiler step.

The only supported compiler is MSVC 14.x. MinGW works only for CPython up to 3.4 ([Python wiki](https://wiki.python.org/python/platforms/WindowsCompilers.html)). Getting MSVC means the Build Tools "Desktop development with C++" workload ([MS Learn](https://learn.microsoft.com/cpp/overview/acquire-msvc)). That is an admin install that users report at roughly **7-10+ GB** ([Rust users forum](https://users.rust-lang.org/t/how-to-install-rust-microsoft-c-build-tools-on-windows-without-msdn-license/65896)).

### Why "Python ≤ 3.12" is the wrong constraint

The package declares no upper bound on Python or NumPy. Built from source in WSL with a test compiler, 1.3.5.1 imported and ran a Tiger POUCT plan on **Python 3.13.18 and 3.14.10 with NumPy 2.5.4** ([local test record](../research_notes/Python%20POMDP%20solvers%20on%20Windows/pomdp_py_windows.md)). The accurate statement is this:

- **On native Windows**, any Python version needs MSVC.
- **In WSL**, Python 3.12 gets a 5.3 MiB prebuilt wheel that installs in under two seconds with no compiler. On 3.13 or 3.14, you need `build-essential` first.

One gap remains: nobody has verified that 1.3.5.1 compiles under MSVC 14.5x. It probably does, but this was not tested.

### Nobody has already solved it

There is no conda package on any channel: the anaconda.org API returns 404 and no conda-forge feedstock exists ([anaconda.org API](https://api.anaconda.org/package/conda-forge/pomdp-py)). None of the 55 GitHub forks is a Windows build ([forks](https://github.com/h2r/pomdp-py/forks)). The official Docker image is a Linux container ([installation docs](https://h2r.github.io/pomdp-py/html/installation.html)). There is also no pure-Python fallback, because `pomdp_py/__init__.py` imports the compiled `basics`, `po_uct`, `pomcp` and `value_iteration` modules directly, with no `ImportError` guard ([setup.py](https://github.com/h2r/pomdp-py/blob/main/setup.py)).

## SARSOP: unpackaged for Python, but already prebuilt for Windows

### Not packaged anywhere a Python tool can reach

The first half of claim 2 holds. PyPI returns 404 for `sarsop`, `pysarsop`, `appl`, `pomdpsol` and a dozen variants ([PyPI](https://pypi.org/pypi/sarsop/json)). The same is true of anaconda.org, conda-forge feedstocks, Homebrew, vcpkg and Chocolatey ([anaconda.org search](https://api.anaconda.org/search?name=pomdp); [conda-forge](https://github.com/conda-forge/sarsop-feedstock)). The single Docker Hub image has no description and an unknown publisher ([Docker Hub](https://hub.docker.com/v2/search/repositories/?query=sarsop)).

### "Build it yourself under WSL" is the harder route

The second half fails twice over. First, building is unnecessary: **two independent prebuilt Windows `pomdpsol.exe` binaries exist**. Second, building under WSL is not easy. Upstream AdaCompNUS/sarsop has been dormant since January 2020 ([GitHub API](https://api.github.com/repos/AdaCompNUS/sarsop)). An open issue reports it failing on "Ubuntu 22.04, wsl Ubuntu" with `multiple definition of 'IP'` ([sarsop#6](https://github.com/AdaCompNUS/sarsop/issues/6)). That is the GCC 10 switch to `-fno-common`, and adding `-fcommon` is the standard workaround ([GCC 10 porting guide](https://gcc.gnu.org/gcc-10/porting_to.html)). The workaround was not tested here. Native Cygwin builds fail on a missing `sys/times.h` ([sarsop#7](https://github.com/AdaCompNUS/sarsop/issues/7)).

### The first prebuilt binary: SARSOP_jll, tested here

The tested binary comes from **SARSOP_jll v0.96.1+0**. It is the artifact Julia's SARSOP.jl downloads, built by BinaryBuilder from the JuliaPOMDP fork. You can fetch it directly from GitHub without Julia ([SARSOP_jll releases](https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl/releases); [Artifacts.toml](https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl/blob/main/Artifacts.toml)). On this machine it first exited with `0xC0000135` (DLL not found). That matches an old SARSOP.jl Windows bug report ([SARSOP.jl#43](https://github.com/JuliaPOMDP/SARSOP.jl/issues/43)). It needs `libstdc++-6.dll`, `libgcc_s_seh-1.dll` and `libwinpthread-1.dll`, which come from the CompilerSupportLibraries_jll Windows tarball ([CSL releases](https://github.com/JuliaBinaryWrappers/CompilerSupportLibraries_jll.jl/releases)). With all three DLLs beside it, the binary **solved Tiger (γ = 0.95) in about 0.02 s with bounds 19.3711/19.3721** and wrote an XML alpha-vector policy ([local test record](../research_notes/Python%20POMDP%20solvers%20on%20Windows/sarsop_from_python.md)).

Three findings constrain its use:

- **It crashes on every Cassandra `.pomdp` input** with an access violation, and its `pomdpconvert.exe` crashes the same way. The cause is in the fork. A 2022 commit renamed the parser's globals `IP`/`IR` to `IU`/`IV` to silence clang duplicate-symbol errors, but the code that allocates them still allocates `IP`/`IR`. The parser therefore writes through null pointers ([commit 4c0fd70](https://github.com/JuliaPOMDP/sarsop/commit/4c0fd7022b227a58c07558d487f717374884dc32); [mdpCassandra.c](https://github.com/AdaCompNUS/sarsop/blob/master/src/Parser/Cassandra/mdpCassandra.c)). This is an inference from the source, but it matches the crash exactly. The bug went unnoticed because SARSOP.jl only ever writes `.pomdpx`.
- **The `cxx03` variant crashed on all inputs.** Use the `cxx11` variant.
- **`uniform` was rejected in the `.pomdpx` transition table.** Write explicit numbers instead.

### The second prebuilt binary: the CRAN/rwinlib build, untested

The CRAN R package `sarsop` 0.6.16 ships a separate **MSVC 2013 build** in its Windows zip, at `bin/x64/pomdpsol.exe` (774 KB). It is taken from rwinlib/appl and needs only the VC++ 2013 runtime, which is already present in System32 here ([CRAN sarsop](https://cran.r-project.org/web/packages/sarsop/index.html); [rwinlib/appl](https://github.com/rwinlib/appl)). It is built from pre-fork upstream code, so it should parse `.pomdp`. It was not executed in this session, and upstream calls the Visual Studio port "experimental" ([README](https://github.com/AdaCompNUS/sarsop/blob/master/README.md)).

### pomdp_py's SARSOP wrapper is not a route either

pomdp_py's own `sarsop()` wrapper only shells out to an external `pomdpsol` after writing a `.pomdp` file ([solvers.py](https://github.com/h2r/pomdp-py/blob/main/pomdp_py/utils/interfaces/solvers.py)). That is precisely the input the SARSOP_jll binary crashes on, so the earlier "pomdp_py plus SARSOP_jll" idea does not work on Windows.

## Venvs, conda, Docker and forks do not change the picture

A venv, including one made by uv, is an isolated `site-packages`. It provides neither binaries nor a compiler: the MSVC failure above happened *inside* a fresh uv venv. Conda could help only if a package existed, and none does for pomdp_py or SARSOP. conda-forge also states that it "is not allowed to redistribute the MSVC compiler" and only ships activation scripts for an externally installed Visual Studio. Its MinGW `m2w64-*` compilers are "obsolete and no longer updated" ([conda-forge docs](https://conda-forge.org/docs/maintainer/infrastructure/)). The table below ranks every route the research covered.

| Route | Gets pomdp_py? | Gets SARSOP? | Cost on this machine | Status |
|---|---|---|---|---|
| uv / venv on Windows | No (needs MSVC) | No | none | Verified failing |
| conda / Miniforge / pixi | No package; still needs MSVC | No package | ~GB install | Verified absent |
| **Download SARSOP_jll `pomdpsol.exe` + 3 DLLs** | n/a | **Yes (`.pomdpx` only)** | ~45 MB download, no admin | **Verified working (Tiger)** |
| CRAN / rwinlib `pomdpsol.exe` | n/a | Probably (`.pomdp` and `.pomdpx`) | 3 MB zip, no R needed | Untested |
| **WSL2 Ubuntu + uv + Python 3.12** | **Yes (wheel)** | Build needs `-fcommon` | ~10 min | **pomdp_py verified**; SARSOP build untested |
| MSVC Build Tools + uv on Windows | Yes (any Python 3.12-3.14) | Not supported (upstream VS port is "experimental") | 7-10+ GB, admin | Untested |
| GitHub Actions `windows-latest` to build a wheel | Yes, one wheel per Python version | n/a | CI YAML | Untested |
| juliacall + NativeSARSOP.jl | n/a | Yes, pure-Julia SARSOP from NumPy arrays | ~300 MB Julia + precompile | Untested |
| R + rpy2 + `pomdp`/`sarsop` | n/a | Yes | R install | Untested |
| Docker Desktop / official image / Codespaces | Yes (Linux) | Same as WSL | Docker uses WSL2 anyway | Untested |
| Forks, third-party wheels or images | None exist | One opaque Docker image | — | Not recommended |

The juliacall row is the most capable fallback, but it is heavy. `juliacall` is a pure-Python wheel, and its helper juliapkg downloads Julia automatically if none is found ([pyjuliapkg README](https://github.com/JuliaPy/pyjuliapkg)). That download is **~295 MB** ([Julia versions.json](https://julialang-s3.julialang.org/bin/versions.json)). It gives access to NativeSARSOP.jl, a pure-Julia SARSOP that takes tabular arrays and avoids file formats altogether ([NativeSARSOP.jl](https://github.com/JuliaPOMDP/NativeSARSOP.jl)). Note that its default `max_time` is 1 second ([solver.jl](https://github.com/JuliaPOMDP/NativeSARSOP.jl/blob/main/src/solver.jl)).

## Python alternatives: one usable toolkit, and NumPy covers the rest

### The package landscape

A search of the full PyPI name index (937,271 projects) found no maintained, Windows-ready Python package offering the textbook's offline ladder: QMDP, FIB, PBVI, HSVI/SARSOP and exact pruning value iteration ([PyPI simple index](https://pypi.org/simple/)).

The closest is **`pomdp-toolkit` 0.0.4 (28 May 2026, MIT)**. It is a pure-Python `py3-none-any` wheel with a Cassandra `.pomdp` parser and PBVI variants, Perseus, HSVI and FSVI. It installed under uv on Windows and solved Tiger (γ = 0.95) to **19.371 with both Perseus (38 s) and HSVI (7.3 s)** at `expansions=200` ([PyPI](https://pypi.org/project/pomdp-toolkit/); [local test record](../research_notes/Python%20POMDP%20solvers%20on%20Windows/python_solver_alternatives.md)). It is immature, though:

- it declares no dependencies but imports numpy, scipy, matplotlib and tqdm;
- it has no documentation, and its GitHub repo returns 404;
- its `PBVI` base class is abstract;
- with about 20 expansions it reports badly under-converged values (12.2 on Tiger).

Use it as a cross-check, not a foundation.

Every other candidate fails for this project on at least one count:

- **POMDPPlanners 0.6.0** is the only maintained online-planner suite (POMCP, POMCPOW, PFT-DPW). It is sdist-only, needs a C++ compiler, resolves to 140 dependencies, and its build failed here on a MAX_PATH error ([PyPI](https://pypi.org/project/POMDPPlanners/); [GitHub](https://github.com/yaacovpariente/POMDPPlanners)).
- **AI-Toolbox** has the widest algorithm coverage, including SARSOP, incremental pruning and FIB. Its Python bindings must be built with CMake against Boost, Eigen and lp_solve, and an MSVC build issue is open ([AI-Toolbox](https://github.com/Svalorzen/AI-Toolbox)).
- **quickpomdps** depends on the stale pyjulia ([quickpomdps](https://github.com/JuliaPOMDP/quickpomdps)).
- **POMDPy**'s last code commit was in 2019, and it needs TensorFlow ≥ 0.12 ([POMDPy](https://github.com/pemami4911/POMDPy)).
- **pymdptoolbox** is MDP-only.
- **`aitoolbox` and `despot` on PyPI are unrelated projects** that only share the names ([aitoolbox](https://pypi.org/project/aitoolbox/); [despot](https://pypi.org/project/despot/)).

### Hand-written NumPy is enough at this size

At 21 states, NumPy is sufficient on its own. The textbook's complete chapter 20-21 code is about 630 lines of MIT-licensed Julia ([decisionmaking-code](https://github.com/algorithmsbooks/decisionmaking-code)). Within it, QMDP takes about 19 lines, FIB about 20 and PBVI about 37. A NumPy port of the belief update, QMDP, FIB, BAWS, PBVI with belief expansion, and exact VI with SciPy-HiGHS LP pruning came to **135 lines**. It matched the R `pomdp` package's Tiger γ = 0.75 value of **1.933439** with the same 5 alpha vectors ([R pomdp vignette](https://mhahsler.r-universe.dev/pomdp/doc/pomdp.html)).

| Problem (measured on this laptop) | QMDP U(b₀) | FIB U(b₀) | PBVI U(b₀), time | Exact VI |
|---|---|---|---|---|
| Tiger, γ = 0.75 | 29.000 | 14.857 | **1.933**, 0.06 s | 1.933 at h = 40, 30.6 s |
| Tiger, γ = 0.95 | 189.000 | 87.179 | **19.371**, 0.06 s | — |
| 21-state canary toy (invented rewards), γ = 0.95 | 64.612 | 64.612 | 43.405, 4.8 s | **h = 3 did not finish in ~7 min** |

Source: measurements recorded in the [local test record](../research_notes/Python%20POMDP%20solvers%20on%20Windows/python_solver_alternatives.md).

Two lessons follow from the table:

- **Runtime is not the constraint for QMDP, FIB or PBVI.** The 21-point gap between FIB and PBVI on the toy is a belief-coverage problem, not a compute problem.
- **Generic exact VI over a 21-state simplex with 10 observations is infeasible.** Exact VI has to exploit the model's structure. The stage is observed and health is static, so alpha vectors can be indexed by stage and steps-to-go with only 3 health components. The pruning LPs then have 4 variables instead of 22.

A first PBVI version that expanded beliefs with one random action got stuck at the BAWS lower bound. Expanding one successor *per action* fixed it, which is exactly the textbook's warning about belief coverage in PBVI.

## The recommended stack, with exact steps

### What goes in the stack

| Layer | Choice | Why |
|---|---|---|
| Environment | Native Windows, uv, **Python 3.12** | Every core wheel installs without a compiler. 3.12 is also the version whose pomdp_py wheel works in WSL, so one version covers both OSes. 3.13/3.14 also work for the core. |
| Core solvers | Own NumPy/SciPy: Bayes filter, QMDP, FIB, BAWS/blind, PBVI/Perseus, structure-exploiting exact VI, per-stage grid upper bound | Small, testable and explainable under the course AI policy |
| Cross-check A | `pomdp-toolkit==0.0.4` (dev dependency), via an exported `.pomdp` file | Independent Perseus/HSVI numbers |
| Cross-check B | SARSOP_jll `pomdpsol.exe` (cxx11) via `.pomdpx`, called with `subprocess` | Reference SARSOP bounds; GPL binary kept outside the repo |
| Optional | WSL2 + uv + pomdp_py (POMCP/POUCT); juliacall + NativeSARSOP | Only for online planning on undiscretised observations, or a second SARSOP |

### Step 1: create the environment (PowerShell, repository root)

```powershell
uv python pin 3.12          # downloads CPython 3.12.x if needed; writes .python-version
uv init --bare              # only if there is no pyproject.toml yet
uv add numpy scipy matplotlib mpltern pandas tqdm
uv add --dev pytest pomdp-toolkit==0.0.4
uv run python -c "import numpy, scipy; print(numpy.__version__, scipy.__version__)"
```

`pomdp-toolkit` prints a warning when cupy is missing; this is harmless. If any build ever fails with a "No such file or directory" path deep inside `build\lib...`, enable Win32 long paths (admin) or set a short `$env:UV_CACHE_DIR = "C:\uvc"` for that install. Commit `pyproject.toml`, `uv.lock` and `.python-version`.

### Step 2: fetch SARSOP once (PowerShell, no admin, no Julia)

Windows 11 ships `curl.exe` and `tar`, so the download needs nothing extra. The SARSOP URL and hash were verified. The CompilerSupportLibraries URL follows the release's naming pattern, and its hash comes from the release listing.

```powershell
$dst = "$env:LOCALAPPDATA\sarsop"; $tmp = "$env:TEMP\sarsop-dl"
New-Item -ItemType Directory -Force $dst, "$tmp\s", "$tmp\c" | Out-Null
$gh = "https://github.com/JuliaBinaryWrappers"
curl.exe -L -o "$tmp\sarsop.tar.gz" "$gh/SARSOP_jll.jl/releases/download/SARSOP-v0.96.1%2B0/SARSOP.v0.96.1.x86_64-w64-mingw32-cxx11.tar.gz"
curl.exe -L -o "$tmp\csl.tar.gz" "$gh/CompilerSupportLibraries_jll.jl/releases/download/CompilerSupportLibraries-v1.5.7%2B0/CompilerSupportLibraries.v1.5.7.x86_64-w64-mingw32-libgfortran5.tar.gz"
(Get-FileHash "$tmp\sarsop.tar.gz").Hash  # expect 23E5A598BF7242DDBFA9793DBAB9EDA3FA5D0DB2FE1AE859DBBE0FB884106CC6
(Get-FileHash "$tmp\csl.tar.gz").Hash     # expect AE97A9CD4DCB1856E286E98C1C40C1C7E024436980908EE5C0466DAFFC3452CB
tar -xzf "$tmp\sarsop.tar.gz" -C "$tmp\s"; tar -xzf "$tmp\csl.tar.gz" -C "$tmp\c"
Copy-Item "$tmp\s\bin\pomdpsol.exe", "$tmp\s\share\licenses\SARSOP\*" $dst
"libstdc++-6.dll","libgcc_s_seh-1.dll","libwinpthread-1.dll" | % { Copy-Item "$tmp\c\bin\$_" $dst }
& "$dst\pomdpsol.exe" --version   # expect: Approximate POMDP Planning (APPL) Toolkit Version 0.9
```

Keep the three DLLs in the same folder as the exe. Windows searches the exe's own folder first, so a different `libstdc++` elsewhere on PATH, such as Git's, cannot be picked up instead. Commit this script, not the binary.

### Step 3: solve from Python through `.pomdpx`

The writer below uses the flat "action - -" full-table form that was verified on Tiger. It has not yet been run on the 21-state model. Model terminal states (rolled back, 100%) as zero-reward self-loops.

```python
import subprocess, tempfile, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

SARSOP = Path.home() / "AppData/Local/sarsop/pomdpsol.exe"

def write_pomdpx(path, T, O, R, b0, gamma):
    """T[a,s,s'], O[a,s',o], R[s,a], b0[s]. Rows must sum to 1 with explicit numbers."""
    nA, nS, _ = T.shape; nO = O.shape[2]
    f = lambda m: " ".join(f"{x:.17g}" for x in np.ravel(m))
    names = lambda p, n: " ".join(f"{p}{i}" for i in range(n))
    ent = lambda inst, body, tag="ProbTable": f"<Entry><Instance>{inst}</Instance><{tag}>{body}</{tag}></Entry>"
    cond = lambda var, parent, entries, kind="CondProb": (
        f"<{kind}><Var>{var}</Var><Parent>{parent}</Parent><Parameter type=\"TBL\">"
        + "".join(entries) + f"</Parameter></{kind}>")
    xml = "\n".join([
        '<?xml version="1.0" encoding="ISO-8859-1"?>', '<pomdpx version="0.1" id="canary">',
        f"<Discount>{gamma}</Discount>", "<Variable>",
        f'<StateVar vnamePrev="s_0" vnameCurr="s_1" fullyObs="false"><ValueEnum>{names("s", nS)}</ValueEnum></StateVar>',
        f'<ObsVar vname="obs"><ValueEnum>{names("o", nO)}</ValueEnum></ObsVar>',
        f'<ActionVar vname="act"><ValueEnum>{names("a", nA)}</ValueEnum></ActionVar>',
        '<RewardVar vname="rew"/>', "</Variable>",
        "<InitialStateBelief>" + cond("s_0", "null", [ent("-", f(b0))]) + "</InitialStateBelief>",
        "<StateTransitionFunction>" + cond("s_1", "act s_0", [ent(f"a{a} - -", f(T[a])) for a in range(nA)]) + "</StateTransitionFunction>",
        "<ObsFunction>" + cond("obs", "act s_1", [ent(f"a{a} - -", f(O[a])) for a in range(nA)]) + "</ObsFunction>",
        "<RewardFunction>" + cond("rew", "act s_0", [ent(f"a{a} -", f(R[:, a]), "ValueTable") for a in range(nA)], "Func") + "</RewardFunction>",
        "</pomdpx>"])
    Path(path).write_text(xml, encoding="ascii")

def sarsop(T, O, R, b0, gamma, precision=1e-4, timeout=300):
    with tempfile.TemporaryDirectory() as d:          # temp path has no spaces
        model, pol = Path(d, "m.pomdpx"), Path(d, "m.policy")
        write_pomdpx(model, T, O, R, b0, gamma)
        log = subprocess.run([str(SARSOP), str(model), "--precision", str(precision),
                              "--timeout", str(timeout), "--output", str(pol)],
                             capture_output=True, text=True, check=True).stdout
        vecs = list(ET.parse(pol).getroot().find("AlphaVector").iter("Vector"))
    actions = np.array([int(v.attrib["action"]) for v in vecs])          # 0-based ActionVar index
    alphas = np.array([[float(x) for x in v.text.split()] for v in vecs]) # StateVar order
    return actions, alphas, log      # policy: actions[np.argmax(alphas @ b)]; log holds the LB/UB gap
```

The alpha vectors are SARSOP's lower bound, so `max(alphas @ b0)` should equal the lower bound printed in the log. Report the final upper-minus-lower gap from the log as well. The SARSOP binary is GPL-2.0, with Apache-2.0 and zlib parts. Calling it as a separate process is generally treated as mere aggregation, so it does not make your code GPL; this is an interpretation, not legal advice. Cite SARSOP ([Kurniawati et al., RSS 2008](https://www.comp.nus.edu.sg/~leews/publications/rss08.pdf)) and the fork commit it was built from (JuliaPOMDP/sarsop @ 4c0fd70).

### Step 4: cross-check with pomdp-toolkit

Export the same arrays as a Cassandra `.pomdp` file (about 30 lines: `discount`, `values: reward`, `states`, `actions`, `observations`, `start`, then one `T: a` and one `O: a` matrix per action and `R: a : s : * : *` rows). Parse it with `POMDPParser.parse(path)` and run a concrete solver class, Perseus or HSVI, with `expansions` of about 200. The package has no docs, so confirm the constructor signatures in its installed source under `.venv\Lib\site-packages`.

### Validation checklist (Tiger and the bound sandwich)

Before trusting any number on the canary model, check four things:

1. Your code reproduces **Tiger γ = 0.75 → 1.933** and **γ = 0.95 → 19.371**.
2. On the canary model, **BAWS ≤ PBVI ≤ SARSOP lower bound ≤ SARSOP upper bound ≤ FIB ≤ QMDP** at b₀.
3. pomdp-toolkit's Perseus/HSVI values land inside SARSOP's bounds.
4. A 10⁴-episode Monte Carlo run of each policy matches its alpha-vector value within the 95% confidence interval.

### Step 5 (optional): pomdp_py in WSL, verified

```bash
wsl -d Ubuntu
curl -LsSf https://astral.sh/uv/install.sh | sh
cd /mnt/c/Users/<you>/Documents/stanford/finalproject/CanaryRolloutsUnderNNoisyTelemetry
export UV_PROJECT_ENVIRONMENT=.venv-wsl     # never share the Windows .venv with Linux
uv add "pomdp-py; sys_platform == 'linux'"  # cp312 manylinux wheel in WSL; skipped on Windows
uv run python -c "import pomdp_py; print(pomdp_py.POUCT)"
```

Open VS Code attached to WSL with `code .` from the WSL shell. Install the Python extension inside WSL ([MS Learn](https://learn.microsoft.com/en-us/windows/wsl/tutorials/wsl-vscode)). Use this only for POMCP/POUCT on undiscretised telemetry. A POMCP written from AFDM chapter 22 in about 120-200 lines is the native-Windows alternative.

If the `.pomdp` format is preferred for SARSOP too, the CRAN zip's MSVC `pomdpsol.exe` (`cloud.r-project.org/bin/windows/contrib/4.5/sarsop_0.6.16.zip`, under `sarsop/bin/x64/`) is the candidate. Test it on Tiger first. Native MSVC Build Tools for pomdp_py remain possible (`winget install -e --id Microsoft.VisualStudio.BuildTools --override "--passive --wait --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"`), but they cost several gigabytes and buy nothing the WSL route doesn't.

## Conclusion

The real obstacle was never Windows itself. It is that compiled research code has stopped being packaged. pomdp_py's last release predates Python 3.13, and upstream SARSOP has not changed since 2020. The useful binaries now live in other language ecosystems: Julia's BinaryBuilder artifacts and CRAN's Windows zips. Both can be downloaded and run without installing the language they belong to. That reverses the usual risk calculus. Hand-written NumPy solvers plus a downloaded executable are lower-risk than any Python POMDP library, and the course's expectation that students "understand the underlying methods" favours the same choice ([AA228](https://aa228.stanford.edu/)). A side finding is worth knowing even outside Windows. The `.pomdp` crash in SARSOP_jll 0.96.1 comes from the fork's source, not the platform. Any tool that feeds that binary Cassandra files should therefore crash on every platform the artifact ships for. This is an inference from the source; only Windows was tested.

Four uncertainties remain open:

- `pomdpsol.exe` has not yet been run on a 21-state model;
- the CRAN MSVC binary is untested;
- pomdp_py has not been compiled under MSVC;
- pomdp-toolkit is a single-author 0.0.x release.

None of them sits on the critical path. The core stack installs in minutes with `uv add`. Every external solver is an optional cross-check whose disagreement would itself be a finding worth reporting.
