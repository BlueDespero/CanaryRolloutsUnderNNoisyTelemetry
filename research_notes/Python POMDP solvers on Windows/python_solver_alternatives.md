# Python POMDP solver options on Windows 11 (excluding pomdp_py and SARSOP bindings), as of 11 November 2026

Method notes (read first)

- **Checked on 11 Nov 2026.** PyPI facts come from the PyPI JSON API (`https://pypi.org/pypi/<name>/json`): latest version, upload time, file tags and declared dependencies. I also searched the full PyPI simple index (937,271 project names) for names matching `pomdp|despot|pomcp|sarsop|hsvi|pbvi|perseus|qmdp|mdptoolbox|ai-toolbox`. GitHub facts come from the GitHub REST API (`gh api repos/<owner>/<repo>`: last push, stars, licence, recent commits). Conda facts come from the anaconda.org search API (`https://api.anaconda.org/search?name=<q>`).
- **Install tests** ran in a throwaway venv under the session scratchpad: uv 0.12.24, CPython 3.14.8 (uv-managed), Windows 11, no MSVC. Nothing was installed system-wide and the project repository was not modified.
- **Solver timings** come from a minimal NumPy solver file I wrote for this note (`mini_solvers.py`, 135 lines) and a benchmark script, both in the scratchpad. They were run on this machine. They are my own measurements, not published benchmarks, and the "canary toy" model is an illustrative 21-state stand-in I invented, **not** the project's real model.
- Anything marked **(estimate)** or placed under **Inferences** is my own judgement.

---

## 1. Catalogue: which Python-usable POMDP solver packages exist, and which install cleanly on Windows 11 with uv

### Takeaway
No maintained PyPI package offers a complete, Windows-friendly offline toolbox (QMDP + FIB + PBVI/Perseus + HSVI/SARSOP + exact VI) for explicit-matrix POMDPs. The closest is **`pomdp-toolkit` 0.0.4**, a young pure-Python wheel. It has a Cassandra `.pomdp` parser plus PBVI variants, Perseus, HSVI, FSVI and MDP value iteration, and it installed and solved Tiger correctly on this machine. It has no QMDP/FIB/exact-pruning solver and no documentation, and it is a single-author 0.0.x release. **POMDPPlanners** 0.6.0 is the only maintained online-planner package (POMCP, POMCPOW, PFT-DPW, sparse sampling). Its PyPI release is sdist-only, and building it failed on Windows here. Everything else is MDP-only, RL-only, environment-only, unmaintained, C++/Julia-based, or not on PyPI.

### Cited Findings

**Comparison table** (status as of 11 Nov 2026; "uv test" = what happened in my scratch venv on Python 3.14.8 / Windows 11 without MSVC)

| Name | URL | Latest version / date | Maintenance | Licence | Windows install | Solvers | Model representation | Fit for this project |
|---|---|---|---|---|---|---|---|---|
| **pomdp-toolkit** | [PyPI](https://pypi.org/project/pomdp-toolkit/); homepage in metadata `github.com/PimLb/pomdp-toolkit` (returns 404 via GitHub API) | 0.0.4, 2026-05-28 (4 releases, 2026-03-25 to 2026-05-28) | New, single author, no README beyond one line, no public repo found | MIT | **Pure-Python wheel (`py3-none-any`)**. Declares **no dependencies** but imports numpy, scipy, matplotlib and tqdm (cupy optional). Installed and ran on Py 3.14 | PBVI (abstract base) + 5 PBVI variants (GER, RA, SSEA, SSGA, SSRA), Perseus, HSVI, FSVI, MDP VI; Cassandra `.pomdp` parser | Explicit matrices (T, O, R arrays; also `.pomdp` files) | Best "off-the-shelf" cross-check for PBVI/Perseus/HSVI; immature |
| **POMDPPlanners** | [GitHub](https://github.com/yaacovpariente/POMDPPlanners), [PyPI](https://pypi.org/project/POMDPPlanners/), [arXiv 2602.20810](https://arxiv.org/abs/2602.20810) | 0.6.0, 2026-10-08 (last push 2026-11-09) | Active (61 stars) | MIT | 0.1.0-0.2.0 shipped `py3-none-any` wheels; **0.3.1-0.6.0 are sdist-only**. The README says the release "needs a C++ compiler". uv build **failed** (path error deep in a `tests/test_isaac_lab_pomdp/...` folder). Full dependency resolve = 140 packages | Online only: POMCP, POMCP-DPW, POMCPOW, PFT-DPW, Sparse PFT, Sparse Sampling, BetaZero, ConstrainedZero, constrained/iCVaR variants, VOPP | Generative (subclass `Environment`, implement transition/observation/reward models); continuous observations supported | Good online/continuous-obs option **if** installed in WSL or pinned to a wheel version; too heavy for the core |
| **POMDPy** (pemami4911) | [GitHub](https://github.com/pemami4911/POMDPy) | Not on PyPI. Last code commit 2019-05-09; README edit 2026-03-11 | Dormant | MIT | Clone only. README badges show Python 2.7/3.5; needs TensorFlow >= 0.12 for one solver | POMCP, exact VI (Lark pruning), linear alpha-net | Generative + matrix (Tiger) | Not suitable (dead, old TF) |
| **AI-Toolbox** (Svalorzen) | [GitHub](https://github.com/Svalorzen/AI-Toolbox) | No releases; last push 2025-03-18 | Low activity (672 stars) | GPL-3.0 | **No PyPI package, no wheels, no conda package.** Python bindings are built with CMake `MAKE_PYTHON`; needs C++20 (g++ >= 10), Boost >= 1.67, Eigen 3.4, lp_solve. Open MSVC build issue [#62](https://github.com/Svalorzen/AI-Toolbox/issues/62) and lp_solve build issue [#68](https://github.com/Svalorzen/AI-Toolbox/issues/68) | AMDP, Blind, FIB, GapMin, Incremental Pruning, Linear Support, Perseus, POMCP, PBVI, QMDP, RTBSS, SARSOP, Witness, rPOMCP | Explicit matrices; parses "a reasonable subset of Cassandra's POMDP format" | Best algorithm coverage, but only buildable in WSL with effort; GPL |
| `aitoolbox` on PyPI | [PyPI](https://pypi.org/project/aitoolbox/) | 1.8.0, 2022-08-22 | n/a | MIT | wheel | **Unrelated** (PyTorch training framework by mv1388) | n/a | Name collision; do not install |
| **quickpomdps** | [GitHub](https://github.com/JuliaPOMDP/quickpomdps), [PyPI](https://pypi.org/project/quickpomdps/) | 0.1.2, 2023-08-03 | Stale (repo last push 2023-08-03) | MIT | Pure wheel, but depends on `julia` (pyjulia) `>=0.5,<0.7`, whose last release is 0.6.2 (2023-12-30). Needs a separate Julia install (README recommends juliaup) | Any POMDPs.jl solver; README only demonstrates `QMDPSolver()` | QuickPOMDP: explicit or generative | Possible but fragile cross-check route; pyjulia-based |
| **juliacall** (+ POMDPs.jl directly) | [PyPI](https://pypi.org/project/juliacall/), [PythonCall.jl](https://github.com/JuliaPy/PythonCall.jl) | 0.9.37, 2026-10-19 (Julia side v0.9.37, 2026-10-13) | Active | MIT (repo) | Pure wheel; also `conda-forge/pyjuliacall` 0.9.37 (noarch). juliapkg downloads Julia itself | Gives access to POMDPs.jl: QMDP.jl, FIB.jl, PointBasedValueIteration.jl, IncrementalPruning.jl, NativeSARSOP.jl (pure Julia), BasicPOMCP.jl, POMCPOW.jl, ARDESPOT.jl | Julia-side models | Most capable cross-check from Python on Windows; Julia learning cost |
| **pymdptoolbox** | [GitHub](https://github.com/sawcordwell/pymdptoolbox), [PyPI](https://pypi.org/project/pymdptoolbox/) | 4.0b3, 2015-01-12 | Unmaintained (repo push 2023-06-04) | BSD-3 | sdist only, pure Python; **built and ran on Py 3.14 here** | **MDP only**: VI, PI, Q-learning, etc. | Explicit P[a,s,s'], R | Useful for the fully observed MDP / QMDP inner MDP, but trivial to replace with NumPy |
| pymdptoolbox-roi | [PyPI](https://pypi.org/project/pymdptoolbox-roi/) | 4.2.0, 2025-05-31 | Fork | BSD | `py3-none-any` wheel; deps numpy, scipy | MDP only | Explicit | Same as above, newer packaging |
| mdptoolbox-hiive | [GitHub](https://github.com/hiive/hiivemdptoolbox), [PyPI](https://pypi.org/project/mdptoolbox-hiive/) | 4.0.3.1, 2020-02-18 | Dormant (push 2022-10-10) | BSD-like | sdist only | MDP only | Explicit | Not needed |
| rlberry | [GitHub](https://github.com/rlberry-py/rlberry), [PyPI](https://pypi.org/project/rlberry/) | 0.7.3, 2024-04-24 (repo push 2026-11-02) | Active repo, stale release | MIT | Wheel, but `requires_python <3.13`; on Py 3.14 uv silently fell back to rlberry 0.6.0 | RL agents and experiment manager, no POMDP planners | Gym envs | Not useful |
| gymnasium | [PyPI](https://pypi.org/project/gymnasium/) | 1.4.0, 2026-10-05 | Active | MIT | Pure wheel | None (environment API) | Generative env | Optional, as an env wrapper for an RL baseline |
| popgym | [GitHub](https://github.com/proroklab/popgym), [PyPI](https://pypi.org/project/popgym/) | 1.0.7, 2026-06-11 | Maintained | MIT | Pure wheel | None (POMDP environments + memory-model baselines) | Generative env | Not needed |
| matrix-pomdp-gym | [GitHub](https://github.com/asmteran/matrix-pomdp-gym), [PyPI](https://pypi.org/project/matrix-pomdp-gym/) | 0.1.0, 2025-06-11 | Single release | MIT | Pure wheel | None (Gymnasium env from matrices; continuous observations) | Explicit matrices | Could wrap the model as a Gym env for RL baselines |
| stable-baselines3 / sb3-contrib | [SB3](https://github.com/DLR-RM/stable-baselines3), [sb3-contrib](https://github.com/Stable-Baselines-Team/stable-baselines3-contrib) | both 2.9.2, 2026-10-26 | Active | MIT | Pure wheels; pull in torch >= 2.8 | `RecurrentPPO` ("recurrent policies for the PPO algorithm", LSTM state passed through `predict()`) | Gymnasium env | Optional model-free baseline only |
| pgmpy | [PyPI](https://pypi.org/project/pgmpy/) | 1.1.2, 2026-04-30 | Active | MIT | Pure wheel | Bayesian networks / causal inference, no POMDP planning | n/a | Not needed (the observation model is a 2-line naive-Bayes product) |
| cpomdp | [GitHub](https://github.com/inferogenesis/cpomdp), [PyPI](https://pypi.org/project/cpomdp/) | 0.5.1, 2026-10-31 | Active | MIT | Pure wheel (JAX) | "Continuous active inference ... sibling of pymdp", not a C-POMDP/DESPOT binding | JAX generative | Not relevant (active inference, not POMDP planning) |
| opof-pomdp | [PyPI](https://pypi.org/project/opof-pomdp/) | 0.2.1, 2023-04-30 | Dormant | BSD-3 | **manylinux wheel only**, no Windows | OPOF domains for online POMDP planning | C++ domains | Linux only |
| os-posg-hsvi-py | [PyPI](https://pypi.org/project/os-posg-hsvi-py/) | 0.0.1, 2022-01-07 | Single release | CC BY-SA 4.0 | sdist | HSVI for one-sided POSGs (games) | Explicit | Wrong problem class |
| PyPOMDP (namoshizun) | [GitHub](https://github.com/namoshizun/PyPOMDP) | Not on PyPI; last push 2021-08-12 | Dormant (bachelor-thesis code) | none stated | Clone only | PBVI, POMCP; reads `.pomdp`-style env files | Explicit | Reference reading only |
| AdaCompNUS/despot | [GitHub](https://github.com/AdaCompNUS/despot) | No releases; last push 2024-01-06 | Dormant | none stated in API | C++ only, **no Python binding found** | DESPOT; reads POMDPX | C++ API / POMDPX | Not usable from Python on Windows |

- **Package names that do not exist on PyPI** (HTTP 404 from the JSON API on 11 Nov 2026): `pomdpy`, `pomdp`, `pomdp-tools`, `pomdps`, `pypomdp`, `pomdp-solver`, `pomdp-solve`, `pomdp_problems`, `pysmdp`, `mdptoolbox`, `pydespot`, `despot-python`, `pomcp`, `pypomcp`, `pomdp-parser`, `pomdpx`, `jaxpomdp`, `pomdp-jax`, `pomdpsolve`, `sarsop`, `pysarsop` — [PyPI JSON API](https://pypi.org/pypi/pomdp/json).
- `despot` on PyPI (0.7.0, 2025-09-14) is **unrelated**: "A fast and simple client to free your music from that green streaming service" — [PyPI](https://pypi.org/project/despot/).
- The full PyPI name search found only these POMDP-related projects: cpomdp, cpomdp-workshop, dec-pomdp-diagnostics, matrix-pomdp-gym, opof-pomdp, os-posg-hsvi-py, pomdp-py, pomdp-toolkit, POMDPPlanners, quickpomdps, plus the MDP toolboxes (pymdptoolbox, pymdptoolbox-roi, mdptoolbox-hiive). Every `perseus`/`ai-toolbox` match was an unrelated project — [PyPI simple index](https://pypi.org/simple/).
- pomdp-toolkit contents (from the 0.0.4 wheel): `solvers/{pbvi, pbvi_ger, pbvi_ra, pbvi_ssea, pbvi_ssga, pbvi_ssra, perseus, hsvi, fsvi, vi}.py`, `parsers.py` (`POMDPParser`, reads Cassandra keywords `discount, values, states, actions, observations, T, O, R, start, ...`), `belief.py`, `value_function.py`, `mdp.py`, `pomdp.py`. The package is 6,254 lines in total: pbvi.py 487, perseus.py 238, hsvi.py 284, fsvi.py 243, vi.py 124. The `POMDP` constructor takes explicit `transition_table`, `observation_table`, `reward_table`, `end_states`, `end_actions`. GPU support is via optional cupy, and it prints a warning when cupy is missing. `PBVI.solve` raises `NotImplementedError('PBVI class is abstract so expand function is not implemented...')`, so one of the concrete subclasses has to be used — [pomdp-toolkit 0.0.4 wheel on PyPI](https://pypi.org/project/pomdp-toolkit/0.0.4/#files).
- POMDPPlanners README: "POMDPPlanners requires Python 3.10+". The PyPI release is a source distribution that "needs a C++ compiler" to build its C++ modules. The declared `requires_dist` includes ray, pandas, matplotlib, scipy, gymnasium, anytree, mlflow, redis, seaborn and plotly. The README mentions Optuna tuning and CARLA / Isaac Lab / nuPlan integrations — [GitHub README](https://github.com/yaacovpariente/POMDPPlanners); [PyPI JSON](https://pypi.org/pypi/POMDPPlanners/json).
- POMDPPlanners paper: "POMDPPlanners: Open-Source Package for POMDP Planning", Pariente and Indelman, arXiv:2602.20810, submitted 24 Feb 2026. It emphasises risk-sensitive settings, Optuna hyperparameter tuning, caching and parallel simulation — [arXiv](https://arxiv.org/abs/2602.20810).
- AI-Toolbox README: "Python 2 and 3 Bindings!" via CMake flag `MAKE_PYTHON`; C++20 "at least g++-10"; Boost >= 1.67; Eigen 3.4; lp_solve "a shared library must be available to compile the Python wrapper"; "we do parse a reasonable subset of Cassandra's POMDP format"; GPL-3.0 — [GitHub](https://github.com/Svalorzen/AI-Toolbox). The last commit (2025-03-18) is "fix: remove now unsupported python 2 from GH Actions" — [GitHub commits API](https://api.github.com/repos/Svalorzen/AI-Toolbox/commits).
- POMDPy README: dependencies numpy >= 1.11, scipy >= 0.15.1, matplotlib >= 1.4.3, future, tensorflow >= 0.12; "The easiest way to satisfy the dependencies is to use Anaconda"; solvers POMCP, Value Iteration with Lark's pruning, LinearAlphaNet; examples RockSample and Tiger. The last code commit was 2019-05-09; two issues filed on 2026-03-11 ("Fix TigerModel compatibility with POMCP solver", ...) are open — [GitHub](https://github.com/pemami4911/POMDPy).
- quickpomdps README: it "uses the pyjulia package" and "requires julia to be installed"; "We recommend using juliaup"; the only solver shown is `QMDPSolver()` in a light-dark example — [GitHub](https://github.com/JuliaPOMDP/quickpomdps).
- POMDPs.jl README: "Python can be used to define and solve MDPs and POMDPs via the quickpomdps package or through tables directly via pyjulia"; "OSX and Windows are supported for all native solvers*, and most non-native solvers should work, but may require additional configuration" — [POMDPs.jl README](https://github.com/JuliaPOMDP/POMDPs.jl). Julia solver package status (latest tag): NativeSARSOP.jl v0.1.4 (2025-06-27, MIT), POMCPOW.jl v0.3.11 (2025-04-29), BasicPOMCP.jl v0.3.12 (2025-04-13), ARDESPOT.jl v0.3.8 (2024-07-08); QMDP.jl, FIB.jl, PointBasedValueIteration.jl and IncrementalPruning.jl last pushed Nov 2025 — [GitHub API, JuliaPOMDP org](https://github.com/JuliaPOMDP).
- The pomdp-py docs' "Other POMDP Libraries" page lists only POMDPy, APPL (C++), POMDPs.jl, AI-Toolbox and simple_rl, plus DESPOT.jl and SARSOP.jl — [pomdp-py docs](https://h2r.github.io/pomdp-py/html/other_libraries.html).
- Web searches found **no JAX-based POMDP point-based solver**; the JAX packages found are MDP-only (MDPax: "GPU-accelerated MDP solvers in Python with JAX", JOSS) — [MDPax on PyPI](https://pypi.org/project/mdpax/); [JOSS paper](https://joss.theoj.org/papers/10.21105/joss.08897).
- Web searches found **no Python binding of the AdaCompNUS DESPOT C++ code**. The DESPOT README describes models given in POMDPX or C++ only — [AdaCompNUS/despot](https://github.com/AdaCompNUS/despot).
- sb3-contrib RecurrentPPO: "Implementation of recurrent policies for the Proximal Policy Optimization (PPO) algorithm"; supports Discrete/Box observation spaces; LSTM states must be passed through `predict()` — [sb3-contrib docs](https://sb3-contrib.readthedocs.io/en/master/modules/ppo_recurrent.html).
- pomdp-py (excluded from scope, listed for context): the latest PyPI release is still 1.3.5.1 (2024-03-30), with only a manylinux wheel and an sdist, so there is no Windows wheel — [PyPI JSON](https://pypi.org/pypi/pomdp-py/json).

**uv install tests (11 Nov 2026, Python 3.14.8, no MSVC)**
- `uv pip install pomdp-toolkit numpy scipy matplotlib tqdm pymdptoolbox` succeeded. `pymdptoolbox` 4.0b3 built from its pure-Python sdist and `mdptoolbox.mdp.ValueIteration` ran on its forest example. The resulting environment had numpy 2.5.4 and scipy 1.18.1.
- `uv pip install --no-deps POMDPPlanners` (0.6.0 sdist) **failed** during `setup.py build` with `error: could not create 'build\lib.win-amd64-cpython-314\POMDPPlanners\tests\test_environments\test_isaac_lab_pomdp\test_isaac_perception\test_observation_models\test_proprioception_models.py': No such file or directory`.
- Dry-run resolution succeeded for quickpomdps, juliacall, popgym, sb3-contrib, pgmpy, matrix-pomdp-gym and mdptoolbox-hiive. For rlberry, uv chose 0.6.0 because 0.7.3 requires Python < 3.13.

### Inferences
- The POMDPPlanners build failure looks like the Windows 260-character MAX_PATH limit: the file path is very deep, and the error is "No such file or directory" while copying a file that exists. Enabling Windows long paths, or using the 0.2.0 `py3-none-any` wheel, or building inside WSL would probably work. I did not test any of these. Even if it builds, the extension modules need a C++ compiler per its README, which this machine lacks, so **WSL is the realistic route** for POMDPPlanners.
- pomdp-toolkit is the only pure-Python package that can serve as an **independent offline cross-check** (PBVI/Perseus/HSVI on the same `.pomdp` file). Its missing dependency declarations, missing docs, abstract `PBVI` class and 0.0.x version mean it should not be the project's core dependency.
- "Exact VI with pruning", "QMDP" and "FIB" are not available in any pip-installable, Windows-ready Python package that I found. They are available in AI-Toolbox (needs a compiler), in POMDPs.jl via juliacall, and in the R `pomdp` package (section 4).
- For the continuous-observation variant, the only maintained Python implementations of POMCPOW/PFT-DPW are in POMDPPlanners (Windows build problem) and POMDPs.jl via juliacall (POMCPOW.jl). Hand-writing POMCPOW is also feasible (section 2).

### Gaps
- I could not open the pomdp-toolkit GitHub repository (API returned 404; it may be private or renamed). Its tests, issues and author intent are unknown, and I did not verify HSVI's upper-bound handling in the code.
- I did not run quickpomdps or juliacall end-to-end, because that requires downloading Julia (about 0.5 GB). Whether pyjulia 0.6.2 works with Python 3.14 on Windows is unverified.
- I did not test POMDPPlanners in WSL, with long paths enabled, or with its 0.2.0 wheel.
- There is no single maintained "awesome-POMDP" list. The pomdp-py "Other libraries" page was the only curated list I used.

---

## 2. Reference implementations, and how much code a hand-written NumPy QMDP / FIB / PBVI / exact or grid VI takes

### Takeaway
The textbook's own Julia code is the best reference. All of chapters 20-21 (conditional plans, pruning, exact VI, QMDP, FIB, lower bounds, PBVI, Perseus, sawtooth, belief expansion, heuristic search, triangulation) is about 630 lines of typeset Julia in one MIT-licensed file. Small Python PBVI references run 100-270 lines. A NumPy version covering belief update, QMDP, FIB, BAWS, PBVI with belief expansion, and exact VI with incremental-style LP pruning came to **135 lines** in my test (measured). With a simulator, a particle filter, policies and tests, I estimate 600-1,000 lines for the whole project core **(estimate)**.

### Cited Findings
- `algorithmsbooks/decisionmaking-code` holds "All typeset code blocks from the book, Algorithms for Decision Making" as one 4,593-line file, `decision_making_code.jl` (MIT, last push 2023-04-05) — [GitHub](https://github.com/algorithmsbooks/decisionmaking-code). Line positions of the POMDP algorithms in that file (my count from function and struct starts):
  - `struct POMDP` at line 2480.
  - Discrete belief `update` at lines 2493-2512 (about 20 lines).
  - Particle filters at 2595-2677.
  - Chapter 20 (ConditionalPlan, alpha vectors, `find_maximal_belief`, `find_dominating`, `prune`, `value_iteration`, `expand`) at 2678-2855 (**about 180 lines**).
  - `QMDP` at 2865-2883 (**about 19**).
  - `FastInformedBound` at 2884-2903 (**about 20**).
  - `baws_lowerbound` and `blind_lowerbound` at 2904-2924 (about 21).
  - PBVI `backup` plus solver at 2925-2961 (**about 37**).
  - Randomized PBVI (Perseus) at 2962-2991 (about 30).
  - Sawtooth at 2992-3047 (about 56).
  - `randstep` and belief expansions at 3048-3122 (about 75).
  - `SawtoothHeuristicSearch` at 3123-3162 (about 40).
  - Freudenthal triangulation and `TriangulatedIteration` at 3163 to about 3300 (about 140).
  - Source: [decision_making_code.jl](https://github.com/algorithmsbooks/decisionmaking-code/blob/master/decision_making_code.jl).
- `algorithmsbooks/DecisionMakingProblems.jl` (MIT, 55 stars, last push 2025-01-30) contains the book's problem definitions: `crying_baby.jl` 144 lines, `machine_replacement.jl` 178, `catch.jl` 89, `discrete_pomdp.jl` 52 — [GitHub](https://github.com/algorithmsbooks/DecisionMakingProblems.jl). These can be ported to give exact textbook test problems.
- Small Python references (line counts from the GitHub contents API):
  - **malayandi/Tiger-Problem-POMDP**: `pbvi.py` 106, `valueIteration.py` 83, `pruning.py` 58, `model.py` 52. "Implementation of POMDP algorithms on the tiger example, as described in Littman, Cassandra and Kaelbling". Last push 2017. [GitHub](https://github.com/malayandi/Tiger-Problem-POMDP).
  - **rmoehn/piglet_pbvi**: `pbvi.py` 270, `naive_pbvi.py` 101, MIT, last push 2020. [GitHub](https://github.com/rmoehn/piglet_pbvi).
  - **namoshizun/PyPOMDP**: `solvers/pbvi.py` 129, `solvers/pomcp.py` 227, `util/belief_tree.py` 178, `parsers/env_parser.py` 366. Last push 2021. [GitHub](https://github.com/namoshizun/PyPOMDP).
  - **pomdp-toolkit**: `pbvi.py` 487, `perseus.py` 238, `hsvi.py` 284. Production-style, with logging and GPU paths. [PyPI wheel](https://pypi.org/project/pomdp-toolkit/0.0.4/#files).
- Stanford course code is **Julia, not Python**. `sisl/AA228-CS238-Student` is "Starter code and data files for AA228/CS238" (top level: project1, project2, data; last push 2026-10-12), `sisl/aa228-notebook` holds "IJulia notebooks for AA228/CS238", and `sisl/StateEstimation.jl` is "Belief state estimation for Stanford's CS238/AA228" (last push 2026-09-21) — [GitHub search results via API](https://github.com/sisl). I found no official Python POMDP starter code.
- My test file `mini_solvers.py` is 135 lines including comments. It contains `belief_update` (5 lines), `qmdp` (10), `fib` (12, vectorised with `einsum`), `baws` (3), `pbvi_backup` (10, vectorised across all beliefs), `expand_beliefs` (12), `pbvi` (10), and exact VI with LP pruning (`_lp_dominates` 15, `prune` 10, `exact_vi` 15, using `scipy.optimize.linprog(method='highs')`) — measured in the scratchpad file.

### Inferences
- **(estimate)** Hand-written core for this project:
  - Model builder for the 21-state model (T, O, R, b0, terminal handling): 80-150 lines.
  - Discrete Bayes filter: 10 lines.
  - QMDP, FIB and BAWS/blind bounds: 40 lines.
  - PBVI/Perseus with belief expansion: 80-150 lines.
  - Exact finite-horizon VI with pruning: 60-100 lines.
  - Sawtooth upper bound plus heuristic search (HSVI-like): 150-250 lines.
  - Particle filter: 30-50 lines.
  - POMCP: 120-200 lines; POMCPOW adds about 80.
  - Simulation harness and heuristic policies: 150-250 lines.
  - Tests: 150-300 lines.
  - Total about 800-1,500 lines including tests. The solvers alone are about 300-500 lines.
- Porting from the book's Julia is mostly mechanical. Julia loops over `S`, `A`, `O` map directly to NumPy `einsum` over arrays `T[a,s,s']`, `O[a,s',o]`, `R[s,a]`. Julia uses 1-based indexing and vectors of vectors, so the port should switch to dense arrays.

### Gaps
- I did not count lines of an HSVI or SARSOP implementation in plain NumPy other than pomdp-toolkit's `hsvi.py` (284 lines). No small standalone Python SARSOP was found.
- I did not check whether `sisl/AA228-CS238-Student` project 2 has a Python variant inside the folder; I only listed the top level.

---

## 3. Realistic solve times and how to validate a hand-written solver (Tiger, Crying Baby, bounds)

### Takeaway
At this problem size, solve time is not a constraint for QMDP, FIB or PBVI: all run in milliseconds to seconds in NumPy. Exact VI is the one method that blows up. A generic implementation over the full 21-state simplex with 10 observations did not finish horizon 3 in about 7 minutes, so exact VI must exploit the observed-stage structure. Validate with (a) known reference values: Tiger at γ = 0.75 is 1.933439 (R `pomdp` vignette), and Tiger at γ = 0.95 reached 19.371 in both pomdp-toolkit and my code; (b) the bound sandwich BAWS ≤ PBVI ≤ U* ≤ FIB ≤ QMDP at b0; (c) agreement between independent solvers; (d) Monte Carlo policy evaluation matching the alpha-vector value at b0.

### Cited Findings
- The R `pomdp` vignette Tiger model: discount 0.75, listen −1, open with tiger −100, open with treasure +10, listen accuracy 0.85, uniform start, infinite horizon. `solve_POMDP(Tiger)` with default method "grid" reports **"Total expected reward: 1.933439"** with **5 alpha vectors** — [R pomdp vignette](https://mhahsler.r-universe.dev/pomdp/doc/pomdp.html).
- pomdp-toolkit on the standard Tiger `.pomdp` file (γ = 0.95, uniform start), on this machine:
  - `Perseus.solve(expansions=200)`: V(0.5, 0.5) = **19.371**, 5 alpha vectors, 38.0 s.
  - `HSVI.solve(expansions=200)`: V(0.5, 0.5) = **19.371**, 1,001 alpha vectors, 7.3 s.
  - With the default-like `expansions=20`, the values were only 12.246 (Perseus) and 12.050 (HSVI). These are under-converged lower bounds.
  - Source: my run of pomdp-toolkit 0.0.4 (scratchpad `toolkit_test.py`).
- My NumPy implementation (`mini_solvers.py`), Tiger at γ = 0.75: QMDP U(b0) = 29.000 (0.8 ms), FIB 14.857 (1.3 ms), BAWS −4.000, PBVI **1.933** (0.06 s, 21 beliefs, 5 alpha vectors). The PBVI value matches the R package's 1.933439 and its alpha-vector count — my measurement (scratchpad `bench_out.txt`).
- A first version of my PBVI that expanded beliefs with one random action per belief got stuck at the BAWS value (−4.000) with only 3 beliefs. Changing the expansion to one sampled successor per action per belief fixed it. This is a concrete instance of AFDM's warning that PBVI's result "will not necessarily be optimal because B typically does not include all beliefs reachable from the initial belief" — [AFDM §21.4, p. 434 (local docs/dm.pdf, PDF p. 456)](../../docs/dm.pdf); my measurement.
- My exact VI (prune after every cross-sum, i.e. incremental-pruning style, LP via SciPy HiGHS) on Tiger at γ = 0.75:
  - With LP tolerance 1e-9, |Γ| grew almost monotonically: 3, 5, 9, 9, 15, 17, 21, 23, 29, 29, 37, 37, 41, 45, 49, 51, 57, 59, 63, 67 over the first 20 steps.
  - With tolerance 1e-6, the sequence peaked at 47 vectors and fell back to about 30 by step 40.
  - At horizon 40, U(b0) = **1.933**, which equals the infinite-horizon reference. The run took 30.6 s.
  - The R package reaches the same value with only 5 vectors, so many of my vectors are near-duplicates. An ε-tolerance in the dominance LP, and stopping on value convergence rather than on the vector set, are necessary in practice.
  - Source: my measurement.
- AFDM gives the costs: QMDP O(|A|²|S|²) per iteration; FIB O(|A|²|S|²|O|) per iteration; one PBVI backup O(|Γ||S||A||O|) — [AFDM §21.1-21.4 and Ex. 21.3, pp. 428-450](../../docs/dm.pdf) (via the earlier textbook notes in `research_notes/Canary rollout POMDP project plan/textbook_methods.md`).
- AFDM states the bound directions: QMDP, FIB, sawtooth and triangulated value functions are upper bounds; PBVI from a lower-bound initialisation stays a lower bound; FIB is "no looser than" QMDP — [AFDM §21.1-21.10](../../docs/dm.pdf) (via textbook_methods.md).

**Measured results of `mini_solvers.py` (NumPy 2.5.4 / SciPy 1.18.1, Python 3.14.8, this laptop; my measurements, scratchpad `bench_out2.txt`)**

| Problem | γ | QMDP U(b0) | FIB U(b0) | BAWS | PBVI U(b0) (time, \|B\|, \|Γ\|) | Exact VI (horizon, U(b0), time) |
|---|---|---|---|---|---|---|
| Tiger, b0 = (0.5, 0.5) | 0.75 | 29.000 (0.8 ms) | 14.857 (1.3 ms) | −4.000 | **1.933** (0.06 s, 21, 5) | h = 40: **1.933**, 30.6 s |
| Tiger, b0 = (0.5, 0.5) | 0.95 | 189.000 (3.9 ms) | 87.179 (6.9 ms) | −20.000 | **19.371** (0.06 s, 21, 5) | h = 20: 11.880 (finite horizon, so lower than the infinite-horizon value), 22.9 s |
| Crying baby (AFDM F.7), b0 = sated | 0.9 | −12.385 (1.8 ms) | −16.071 (3.2 ms) | −100.000 | −16.305 (0.17 s, 301, 2) | h = 20: −13.997 (truncated costs), 0.23 s |
| Canary toy (21 states, 3 actions, 10 obs; illustrative, invented rewards) | 0.95 | 64.612 (0.1 ms) | 64.612 (0.5 ms) | −2020.000 | 43.405 (4.8 s, 301, 49) | h = 3: **did not finish** in about 7 minutes |

- The Tiger γ = 0.95 PBVI value (19.371) matches pomdp-toolkit's Perseus and HSVI to 3 decimals. The γ = 0.75 value matches the R pomdp vignette (1.933439).
- On the canary toy, the gap between the FIB upper bound and the PBVI lower bound at b0 is about 21 (64.6 vs 43.4). Closing it needs more or better-targeted belief points (exploratory/heuristic expansion), not more compute per backup.
- Naive exact VI over the full 21-state simplex with 10 observations is impractical even at horizon 3. The cross-sum over 10 observations produces thousands of candidate vectors, and each needs a 22-variable LP.

### Inferences
- **Validation recipe (recommendation):**
  1. Unit-test the belief update against AFDM Example 19.3 / Exercise 19.10 hand-computed numbers.
  2. Reproduce Tiger γ = 0.75 → 1.933 (R pomdp) and Tiger γ = 0.95 → 19.37 (pomdp-toolkit HSVI/Perseus and my PBVI agree to 3 decimals).
  3. Reproduce the crying baby policy shape: the infinite-horizon solution never sings, per AFDM Figure F.10.
  4. On the canary model, assert BAWS ≤ blind ≤ PBVI ≤ FIB ≤ QMDP at b0, and that the PBVI–FIB gap shrinks as beliefs are added. This gap is the HSVI-style certificate.
  5. Write the model to a Cassandra `.pomdp` file and solve it with pomdp-toolkit (Perseus/HSVI) and/or the R `pomdp` package (exact incremental pruning, grid, SARSOP) for an independent number.
  6. Simulate the PBVI policy with the Bayes filter for 10⁴-10⁵ episodes and check that the mean discounted return matches the alpha-vector value at b0 within the Monte Carlo confidence interval.
- **Exact VI should exploit the structure.** The stage is fully observed and deterministic given the action, and health is static, so this is a mixed-observability POMDP. Index alpha vectors by (stage, steps-to-go) with only 3 health components. The observation cross-sum then runs over 3-dimensional vectors, and the LPs have 4 variables instead of 22. Without this, my generic 21-state exact VI did not finish horizon 3 (table above).
- Because the canary hidden health is static and the stage is observed, the belief effectively lives on a 3-state simplex per stage. Grid / triangulated VI (AFDM §21.9) with fine resolution is cheap and gives a near-exact upper bound for this specific model, which is another strong cross-check.

### Gaps
- I found no source in this session for an official published Tiger γ = 0.95 value. 19.371 is reproduced by two independent implementations (pomdp-toolkit Perseus/HSVI and my PBVI), not quoted from a paper.
- I did not find published NumPy timing benchmarks for Baby or RockSample(4,4). The timings here are my own single-machine measurements.

---

## 4. File-format tools (.pomdp / .pomdpx) usable from Python or on Windows for cross-checking

### Takeaway
For Cassandra `.pomdp` files on Windows, the usable readers are pomdp-toolkit's `POMDPParser` (pure Python, tested here on Tiger), mbforbes/py-pomdp (small parser, unmaintained), PyPOMDP's parser, AI-Toolbox (C++ build), and the R `pomdp` package, which has CRAN Windows binaries and bundles pomdp-solve. Writing a `.pomdp` file from NumPy arrays is about 30 lines **(estimate)**. No maintained Python `.pomdpx` tool was found.

### Cited Findings
- pomdp-toolkit `POMDPParser.parse(file)` parsed the standard Tiger `.pomdp` file (with `identity`/`uniform` keywords and `R: action : start : * : *` rows) into a `POMDP` object on this machine. Its preamble parser handles `discount`, `values` (reward|cost), `states`, `actions`, `observations`; reserved keywords include `uniform`, `identity`, `start`, `include`, `exclude`, `reset` — [pomdp-toolkit 0.0.4](https://pypi.org/project/pomdp-toolkit/0.0.4/); my test.
- `mbforbes/py-pomdp`: "A small tool to parse a POMDP and load into python objects" (MIT, last push 2020-01-06, 37 stars) — [GitHub](https://github.com/mbforbes/py-pomdp).
- AI-Toolbox parses "a reasonable subset of Cassandra's POMDP format" — [GitHub](https://github.com/Svalorzen/AI-Toolbox).
- R `pomdp` package 1.2.7 (published 2026-09-23, GPL ≥ 3) imports `pomdpSolve (>= 1.0.4)` and suggests `sarsop`. It has CRAN Windows binaries for r-devel, r-release and r-oldrel — [CRAN pomdp](https://cran.r-project.org/package=pomdp). `pomdpSolve` 1.0.7 (2026-09-23) also has Windows binaries (`pomdpSolve_1.0.7.zip`) — [CRAN pomdpSolve](https://cran.r-project.org/package=pomdpSolve). The vignette lists methods "grid", "enum", "twopass", "witness", "incprune", says `solve_POMDP()`'s model can be "the name of a POMDP file", and says SARSOP is available via the sarsop package — [R pomdp vignette](https://mhahsler.r-universe.dev/pomdp/doc/pomdp.html).
- Julia `POMDPFiles.jl` exists in the JuliaPOMDP org (last push 2024-07-01) — [GitHub](https://github.com/JuliaPOMDP/POMDPFiles.jl).
- The DESPOT C++ solver reads POMDPX — [AdaCompNUS/despot](https://github.com/AdaCompNUS/despot).

### Inferences
- The cheapest independent cross-check of exact VI on Windows is the R `pomdp` package. It needs an R installation (a user-level install with CRAN Windows binaries, no compiler), which goes beyond "uv only" but avoids building any C/C++. WSL with pomdp-solve compiled from source is the alternative.
- Writing a `.pomdp` exporter is worth doing early: one file then feeds pomdp-toolkit, R pomdp/pomdp-solve, AI-Toolbox and POMDPs.jl (POMDPFiles.jl).

### Gaps
- I did not verify that the R `sarsop` package has Windows binaries, or that R `pomdp` reads the exact file that pomdp-toolkit parses.
- I did not find a Python `.pomdpx` reader or writer.

---

## 5. Does venv vs conda vs uv matter? Any conda-forge POMDP solver with win-64 builds?

### Takeaway
No. anaconda.org has **no conda-forge POMDP solver package for win-64**: the only POMDP hits are R packages (`r/r-pomdp`, `r/r-pomdpsolve`) on linux-64/osx-64/noarch, plus a 2015-era `tmoisan/pymdptoolbox` win-64 build for Python 2.7. Everything relevant is either a pure-Python PyPI wheel, which works the same under uv, venv or conda, or needs a compiler regardless. uv is fine.

### Cited Findings
- anaconda.org search, 11 Nov 2026:
  - `pomdp`: `r/r-pomdp` 1.1.2 (linux-64, osx-64 0.9.1_1, noarch 1.0.3), `r_test/r-pomdp`, `r/r-pomdpsolve` 1.0.4 (linux-64 only).
  - `sarsop`, `despot`, `pomcp`, `aitoolbox`, `ai-toolbox`, `pomdp-py`, `quickpomdps`: 0 hits.
  - `mdptoolbox`: `tmoisan/pymdptoolbox` 4.0_b3 win-64, build `nppy27_0`.
  - `juliacall`: `conda-forge/pyjuliacall` 0.9.37 noarch.
  - Source: [anaconda.org search API](https://api.anaconda.org/search?name=pomdp).
- PyPI wheels relevant here are all `py3-none-any`: pomdp-toolkit, pymdptoolbox-roi, quickpomdps, juliacall, gymnasium, popgym, stable-baselines3, sb3-contrib. pomdp-py, opof-pomdp and AI-Toolbox have no Windows binaries. POMDPPlanners ≥ 0.3.1 is sdist-only — [PyPI JSON API](https://pypi.org/pypi/pomdp-toolkit/json).
- rlberry 0.7.3 declares `requires_python <3.13,>=3.9`, so the Python version uv selects matters: on 3.14 uv resolved rlberry 0.6.0 instead — [PyPI JSON](https://pypi.org/pypi/rlberry/json); my uv dry run.

### Inferences
- Pin the project to a current CPython with `uv` (3.12 or 3.13 if torch/sb3 baselines are wanted, since PyTorch wheel availability for 3.14 should be checked; 3.14 is fine for NumPy/SciPy, both of which installed here). Conda gives no POMDP-specific advantage on Windows.
- WSL is the fallback for compiled solvers (AI-Toolbox, pomdp-solve, APPL SARSOP, POMDPPlanners). Conda does not remove the need for a compiler for any of them.

### Gaps
- I did not check whether torch has cp314 win_amd64 wheels as of Nov 2026 (relevant only to the optional sb3 RL baseline).

---

## 6. Recommended stack for this project (Windows + uv + Python), ranked

### Takeaway
Hand-write the solvers in NumPy, following the textbook's Julia listings. Use pure-Python wheels only for numerics, plots and the optional RL baseline. Use pomdp-toolkit and/or R `pomdp` as independent offline cross-checks via an exported `.pomdp` file. Keep POMDPs.jl via juliacall, and POMDPPlanners in WSL, as optional extras for SARSOP-class or POMCPOW comparisons.

### Cited Findings
- No pip-installable, Windows-ready Python package offers QMDP + FIB + exact pruning VI, and the only one offering PBVI/Perseus/HSVI is a 0.0.x release without docs — section 1, [pomdp-toolkit on PyPI](https://pypi.org/project/pomdp-toolkit/).
- The textbook code for every needed offline algorithm is about 630 lines of MIT-licensed Julia — [decisionmaking-code](https://github.com/algorithmsbooks/decisionmaking-code).
- My 135-line NumPy prototype reproduced the R pomdp Tiger value (1.933 vs 1.933439) in 0.06 s — section 3.

### Inferences (ranked recommendation, mine)
1. **Core (required): own NumPy/SciPy code** plus `numpy`, `scipy` (`linprog` for pruning), `matplotlib`, and optionally `pandas`/`tqdm`. Implement: model builder → Bayes filter → QMDP, FIB, BAWS/blind → PBVI/Perseus → finite-horizon exact VI with ε-pruning, written over the 3-dimensional health belief per observed stage (generic 21-dimensional exact VI did not finish horizon 3 in my test) → simulation harness with heuristic threshold policies. Optionally add sawtooth/heuristic search for an HSVI-style certified gap. Everything installs as wheels with `uv add numpy scipy matplotlib`.
2. **Cross-check A (cheap, pure Python): `uv add --dev pomdp-toolkit`** (add numpy, scipy, matplotlib, tqdm yourself, since it declares none). Export the model to `.pomdp` and compare its Perseus/HSVI value at b0 with your PBVI and FIB numbers. Pin `pomdp-toolkit==0.0.4`.
3. **Cross-check B (exact): R `pomdp` + `pomdpSolve`** from CRAN Windows binaries (`solve_POMDP(model_file, method="incprune")`, `"grid"`; SARSOP via the `sarsop` package). Needs R, not a compiler.
4. **Optional, SARSOP-class / online: `juliacall` → POMDPs.jl** (NativeSARSOP.jl, POMCPOW.jl, ARDESPOT.jl, QMDP.jl, IncrementalPruning.jl). Prefer juliacall over the pyjulia-based `quickpomdps`, which is stale. Julia packages that are "native" are stated to be supported on Windows.
5. **Optional, continuous-observation online planners:** hand-write POMCP/POMCPOW (about 200-300 lines, estimate), or use POMDPPlanners inside WSL.
6. **Optional, model-free baseline:** wrap the simulator as a Gymnasium env and train `sb3-contrib` RecurrentPPO. This only shows the gap to a learned policy, not POMDP solving.
7. **Not recommended:** POMDPy (2019, TF 0.12), AI-Toolbox on native Windows (C++20/Boost/lp_solve, open MSVC issue), PyPOMDP, pymdptoolbox (adds nothing over 10 lines of NumPy), rlberry, pgmpy, cpomdp, and the PyPI name collisions `aitoolbox` and `despot`.

### Gaps
- The ranking relies on my own small-scale tests and on README statements. Nobody has published a comparison of these options for a problem of this size.
