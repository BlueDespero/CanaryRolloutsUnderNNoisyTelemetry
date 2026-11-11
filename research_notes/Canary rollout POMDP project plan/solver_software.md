# POMDP software ecosystem for the "Canary Rollouts under Noisy Telemetry" project (state as of 2026-11-11)

Method note: versions and dates were taken from the GitHub REST API (`/repos/{owner}/{repo}` and `/releases`), the Julia General registry (`Versions.toml` / `Compat.toml`), PyPI JSON metadata, and raw source files in the repositories, all fetched on 2026-11-11. "Last push" is the repository's `pushed_at` timestamp, which can reflect CI or bot commits as well as real development. Facts about the student's own machine come from a local check run on 2026-11-11 and are labelled **[local check]**. Code skeletons are put together from the documented APIs and have **not been executed**.

---

## 1. POMDPs.jl (JuliaPOMDP): versions, maintenance, solvers, tools, Windows support

### Takeaway
POMDPs.jl 1.0.0 (June 2024) and POMDPTools 1.1.0 are stable, and the organisation is still active (POMDPs.jl was pushed 2026-11-08). Most solver packages last released in mid-2024 or 2025, and most had a maintenance push in November 2025. They are mature but slow-moving rather than abandoned. All the solvers this project needs (QMDP, FIB, PBVI, IncrementalPruning, NativeSARSOP, BasicPOMCP, POMCPOW, ARDESPOT, AdaOPS) are pure Julia and should run natively on Windows. The C++ SARSOP binary also ships prebuilt for Windows x86_64 through SARSOP_jll, so WSL is not needed.

### Cited Findings

**Core packages**
- POMDPs.jl: latest tagged release v1.0.0 (2024-06-12), plus a docs-only tag v1.0.0+docs (2024-06-13). The repo was last pushed 2026-11-08, has 771 stars, is not archived, and has 25 open issues. — [GitHub API: POMDPs.jl](https://api.github.com/repos/JuliaPOMDP/POMDPs.jl), [Releases](https://github.com/JuliaPOMDP/POMDPs.jl/releases)
- The v1.0.0 release notes: the docs now incorporate POMDPExamples and POMDPGallery, Julia compat was moved to LTS 1.6, a `show` option was added to `DiscreteBelief`, and `SparseCat` was extended. v0.9.6 restored macOS and Windows CI. v0.9.5 consolidated functionality into POMDPTools. — [POMDPs.jl releases](https://github.com/JuliaPOMDP/POMDPs.jl/releases)
- The registry lists POMDPs versions 0.9.5, 0.9.6 and 1.0.0 (latest 1.0.0), and POMDPTools 0.1.6, 1.0.0 and 1.1.0 (latest 1.1.0). POMDPTools 1.x is compatible with `julia = "1.6.0-1"` and `POMDPs = ["0.9.6-0.9", "1"]`. — [General registry: POMDPTools](https://github.com/JuliaRegistries/General/tree/master/P/POMDPTools)
- POMDPTools lives inside the POMDPs.jl repository at `lib/POMDPTools` (Project.toml version 1.1.0). Its dependencies include DataFrames, Distributed, Distributions, ProgressMeter, StatsBase and UnicodePlots. It "acts as a 'standard library' for the POMDPs.jl interface", providing policies, belief updaters, distributions and simulators. The older POMDPSimulators, POMDPPolicies and BeliefUpdaters packages were folded into it (v0.9.5 "Consolidated functionality into POMDPTools"). — [POMDPTools Project.toml](https://github.com/JuliaPOMDP/POMDPs.jl/blob/master/lib/POMDPTools/Project.toml), [POMDPs.jl README](https://github.com/JuliaPOMDP/POMDPs.jl), [Releases](https://github.com/JuliaPOMDP/POMDPs.jl/releases)
- POMDPs.jl CI tests Julia `'1'` and `'1.6'` on `ubuntu-latest` and `windows-latest` (among others). — [POMDPs.jl CI.yml](https://github.com/JuliaPOMDP/POMDPs.jl/blob/master/.github/workflows/CI.yml)
- README OS statement: "POMDPs.jl and all packages in the JuliaPOMDP project are fully supported on Linux. OSX and Windows are supported for all native solvers, and most non-native solvers should work, but may require additional configuration." — [POMDPs.jl README](https://github.com/JuliaPOMDP/POMDPs.jl)
- QuickPOMDPs.jl: latest release v0.2.15 (2024-06-13), last push 2024-11-19, 10 open issues. It provides the "Quick" keyword interface and the older "Discrete Explicit" interface ("suitable for problems with small discrete state, action, and observation spaces... pedagogically useful"). — [GitHub API: QuickPOMDPs.jl](https://api.github.com/repos/JuliaPOMDP/QuickPOMDPs.jl), [QuickPOMDPs README](https://github.com/JuliaPOMDP/QuickPOMDPs.jl)
- POMDPModels.jl (TigerPOMDP, BabyPOMDP, LightDark1D and others): v0.4.22 released 2026-03-20, the most recently released package in the organisation. — [GitHub API: POMDPModels.jl](https://api.github.com/repos/JuliaPOMDP/POMDPModels.jl)

**Solver table from the POMDPs.jl README** (columns: online/offline; continuous states-actions-observations; the maintainers' own star rating)
- QMDP (suboptimal): offline; N-N-N; 5 stars
- NativeSARSOP: offline; N-N-N; 4 stars
- SARSOP*: offline; N-N-N; 4 stars (*non-Julia dependency)
- IncrementalPruning: offline; N-N-N; 3 stars
- POMDPSolve*: offline; N-N-N; 3 stars
- FIB (suboptimal): offline; N-N-N; 2 stars
- PointBasedValueIteration: offline; N-N-N; 2 stars
- BeliefGridValueIteration: offline; N-N-N; 2 stars
- MCVI: offline; Y-N-Y; 2 stars
- CompressedBeliefMDPs: offline; Y-Y-Y; 4 stars
- POMCGraphSearch: offline; Y-Y-Y; 4 stars
- BasicPOMCP: online; Y-N-N¹; 4 stars
- ARDESPOT: online; Y-N-N¹; 4 stars
- AdaOPS: online; Y-N-Y; 4 stars
- POMCPOW: online; Y-Y²-Y; 3 stars
- ParticleFilterTrees (SparsePFT, PFT-DPW): online; Y-Y²-Y; 3 stars
- AEMS: online; N-N-N; 2 stars
- GapHeuristicSearch: online; ?; 3 stars
- MDP solvers: DiscreteValueIteration (5 stars), MCTS (4 stars), Local/GlobalApproximationValueIteration
- RL: TabularTDLearning, DeepQLearning, Crux
- ¹ "Will run, but will not converge to the optimal solution" (continuous observations). ² "optimality is unproven and it likely won't work well on multidimensional action spaces."
- Tools packages: POMDPTools, ParticleFilters, GaussianFilters. Model packages: POMDPModels, RockSample, LaserTag, TagPOMDPProblem, and others. — [POMDPs.jl README](https://github.com/JuliaPOMDP/POMDPs.jl)

**Solver package versions and activity** (latest registry version, last release date, last push, open issues) — [GitHub API](https://api.github.com/orgs/JuliaPOMDP/repos), [General registry](https://github.com/JuliaRegistries/General)
| Package | Latest version | Last GitHub release | Last push | Open issues |
|---|---|---|---|---|
| QMDP.jl | 0.1.8 (registry); last GitHub release object v0.1.6 (2021-03-20) | 2021 (later versions registered without GitHub releases) | 2025-11-17 | 0 |
| FIB.jl | 0.4.5 | 2024-06-14 | 2025-11-16 | 3 |
| PointBasedValueIteration.jl | 0.2.4 | 2024-06-14 | 2025-11-16 | 1 |
| IncrementalPruning.jl | 0.3.2 | 2024-06-14 | 2025-11-17 | 1 |
| SARSOP.jl | 0.6.0 | 2025-06-19 | 2025-06-19 | 3 |
| NativeSARSOP.jl | 0.1.4 | 2025-06-27 | 2025-06-27 | 12 |
| BasicPOMCP.jl | 0.3.12 | 2025-04-13 | 2025-11-16 | 7 |
| POMCPOW.jl | 0.3.11 | 2025-04-29 | 2025-11-16 | 5 |
| ARDESPOT.jl | 0.3.8 | 2024-07-08 | 2025-11-16 | 9 |
| AdaOPS.jl | 0.6.1 | 2024-06-14 | 2025-11-16 | 0 |
| MCVI.jl | 0.3.4 | 2024-06-14 | 2025-11-16 | 3 |
| DiscreteValueIteration.jl | 0.4.8 | 2024-06-13 | 2025-11-16 | 7 |
| BeliefGridValueIteration.jl | 0.1.3 | 2024-06-14 | 2025-11-16 | 0 |
| POMDPSolve.jl | 0.3.1 | 2024-06-14 | 2025-11-16 | 3 |
| ParticleFilters.jl | 0.6.1 | 2025-04-26 | 2025-04-26 | 14 |
| POMDPXFiles.jl | 0.3.1 | 2025-06-19 | 2025-06-19 | 5 |
| POMDPFiles.jl | 0.2.5 | 2024-06-14 | 2024-07-01 | 4 |
| RockSample.jl | 0.2.1 (registry) | — | — | — |
- `ParticleFilterTrees.jl` is not at `JuliaPOMDP/ParticleFilterTrees.jl` (the API returned nothing). Its README is at `WhiffleFish/ParticleFilterTrees.jl`. — [WhiffleFish/ParticleFilterTrees.jl](https://github.com/WhiffleFish/ParticleFilterTrees.jl)

**SARSOP.jl vs NativeSARSOP.jl, and Windows**
- SARSOP.jl wraps the C++ APPL SARSOP via `SARSOP_jll`, built with BinaryBuilder/Yggdrasil from the JuliaPOMDP fork of sarsop. The license is GPL-2.0 (APPL). — [SARSOP.jl README](https://github.com/JuliaPOMDP/SARSOP.jl)
- The SARSOP_jll README (v0.96.1+0) lists prebuilt platforms including **`Windows x86_64 {cxxstring_abi=cxx03}` and `{cxxstring_abi=cxx11}` (`x86_64-w64-mingw32`)**, Windows i686, Linux x86_64/i686 and macOS x86_64/aarch64. Its products are the executables `pomdpsol`, `pomdpsim`, `pomdpeval`, `pomdpconvert` and `polgraph`. — [SARSOP_jll.jl README](https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl)
- SARSOP.jl CI matrix includes `windows-latest`. — [SARSOP.jl CI.yml](https://github.com/JuliaPOMDP/SARSOP.jl/blob/master/.github/workflows/CI.yml)
- SARSOP.jl 0.6.0 requires `POMDPs = "1"`, `POMDPTools = "1"`, `POMDPXFiles 0.3.1-0.3`, a new `MOMDPs = "0.1"` dependency, and Julia ≥ 1.6. — [General registry: SARSOP Compat.toml](https://github.com/JuliaRegistries/General/blob/master/S/SARSOP/Compat.toml)
- SARSOP.jl `SARSOPSolver` options (from source): `fast=false`, `randomization=false`, `precision=1e-3`, `timeout=nothing` [s], `memory=nothing` [MB], `trial_improvement_factor=0.5`, `policy_interval=nothing`, `verbose=true`, `policy_filename="policy.out"`, `pomdp_filename="model.pomdpx"`. `solve` writes a `.pomdpx` file to the **current working directory**, shells out to `pomdpsol`, reads back the alpha vectors and returns an `AlphaVectorPolicy`. — [SARSOP.jl src/solver.jl](https://github.com/JuliaPOMDP/SARSOP.jl/blob/master/src/solver.jl)
- An old (Julia 0.6 era) Windows report: a "no such file or directory" error launching `pomdpsol`, caused by a failed build. This predates the jll-based binary. — [pomdps-users Google group](https://groups.google.com/g/pomdps-users/c/LJiYI3Aa48M)
- NativeSARSOP.jl is a "native julia implementation of the SARSOP POMDP algorithm. It has comparable speed to the wrapped C++ solver, but avoids the bottleneck of writing to a pomdpx file, so it can often find a result in less total time." MIT license. — [NativeSARSOP.jl README](https://github.com/JuliaPOMDP/NativeSARSOP.jl)
- NativeSARSOP `SARSOPSolver` keyword defaults (from source): `epsilon=0.5`, `precision=1e-3`, `kappa=0.5`, `delta=1e-1`, **`max_time=1.0` (seconds)**, `max_steps=typemax(Int)`, `verbose=true`, `init_lower=BlindLowerBound(bel_res=1e-2)`, `init_upper=FastInformedBound(bel_res=1e-2)`, `prunethresh=0.10`, `use_binning=true`. The loop stops when the iteration limit, time limit or `root_diff(tree) <= precision` is reached, and returns an `AlphaVectorPolicy`. — [NativeSARSOP.jl src/solver.jl](https://github.com/JuliaPOMDP/NativeSARSOP.jl/blob/main/src/solver.jl)
- NativeSARSOP CI matrix lists only `ubuntu-latest` (no Windows runner). — [NativeSARSOP.jl CI.yml](https://github.com/JuliaPOMDP/NativeSARSOP.jl/blob/main/.github/workflows/CI.yml)
- Both packages export a type named `SARSOPSolver`, so loading both with `using` causes a name clash. — [SARSOP.jl README](https://github.com/JuliaPOMDP/SARSOP.jl), [NativeSARSOP.jl README](https://github.com/JuliaPOMDP/NativeSARSOP.jl)

**Other solver options (from source/README)**
- `QMDPSolver(max_iterations=20, belres=1e-3, verbose=true)`. It can wrap `SparseValueIterationSolver` from DiscreteValueIteration.jl: `QMDPSolver(SparseValueIterationSolver(...))`. — [QMDP.jl README](https://github.com/JuliaPOMDP/QMDP.jl)
- `FIBSolver(; max_iterations=100, tolerance=1e-3, verbose=false)` returns an `AlphaVectorPolicy`. FIB is described in Sec. 21.2 of *Algorithms for Decision Making*. — [FIB.jl src/vanilla.jl](https://github.com/JuliaPOMDP/FIB.jl/blob/master/src/vanilla.jl), [FIB.jl README](https://github.com/JuliaPOMDP/FIB.jl)
- `PBVISolver(; max_iterations=10, ϵ=0.01, verbose=false)` returns an `AlphaVectorPolicy`. Its backup explicitly treats `isterminal` states (terminal states get no future value). Note the low default iteration count of 10. — [PointBasedValueIteration.jl src/pbvi.jl](https://github.com/JuliaPOMDP/PointBasedValueIteration.jl/blob/master/src/pbvi.jl)
- `PruneSolver()` (IncrementalPruning): "This solution method is exact (ϵ-optimal) but is much slower than modern approximate solution techniques. As such, it is only computationally feasible for small problems." — [IncrementalPruning.jl README](https://github.com/JuliaPOMDP/IncrementalPruning.jl)
- BasicPOMCP implements PO-UCT only. Particle reuse for belief updates is not implemented, so an external updater is needed. Defaults: `max_depth=20`, `c=1.0`, `tree_queries=1000`. — [BasicPOMCP.jl README](https://github.com/JuliaPOMDP/BasicPOMCP.jl)

**POMDPTools simulators, policies and belief updaters**
- Simulators: `RolloutSimulator(; rng, eps=0.0, max_steps=typemax(Int))`, where `simulate(rs, m, policy)` returns the discounted reward. `HistoryRecorder(; rng, capture_exception, show_progress, eps, max_steps)` returns a `SimHistory`. Also `stepthrough(problem, policy, "s,a,o", max_steps=...)` and `DisplaySimulator`. — [POMDPTools simulators docs](https://juliapomdp.github.io/POMDPs.jl/stable/POMDPTools/simulators/)
- Batch runs: `Sim(m::POMDP, p::Policy[, updater[, initial_belief[, initialstate]]]; rng, max_steps, simulator, metadata)`. `run_parallel(queue)` and serial `run(queue)` both return a `DataFrame` (by default the discounted reward plus the metadata). A `do sim, hist ... end` block returns custom columns, e.g. `(n_steps=n_steps(hist), reward=discounted_reward(hist))`. Also `discounted_reward(h)` and `undiscounted_reward(h)`. — [POMDPTools simulators docs](https://juliapomdp.github.io/POMDPs.jl/stable/POMDPTools/simulators/)
- `run_parallel(process, queue, pool=default_worker_pool(); proc_warn=true, show_progress=true)` uses `Distributed.pmap`/`progress_pmap`. If there is only one worker it warns: "To use multiple processes, use addprocs() or the -p option (e.g. julia -p 4)". Parallelism is multi-process, not multi-threaded. — [POMDPTools parallel.jl](https://github.com/JuliaPOMDP/POMDPs.jl/blob/master/lib/POMDPTools/src/Simulators/parallel.jl)
- Policies: `FunctionPolicy(f)` (`action(p, x)` returns `f(x)`, where x is whatever the updater produces), `FunctionSolver`, `AlphaVectorPolicy(pomdp, alphas, action_map)` with `alphavectors(p)`/`alphapairs(p)`/`beliefvec`, `RandomPolicy(problem; rng, updater=NothingUpdater())`, `StochasticPolicy`, `EpsGreedyPolicy`, `PlaybackPolicy`, `PolicyWrapper(policy; payload)`. `evaluate(m::MDP, p::Policy)` does exact MDP policy evaluation. — [POMDPTools policies docs](https://juliapomdp.github.io/POMDPs.jl/stable/POMDPTools/policies/)
- Belief updaters: `DiscreteBelief(pomdp, b; check=true)`, `DiscreteUpdater(pomdp)` ("discrete Bayesian filter"), `uniform_belief(pomdp)`, `PreviousObservationUpdater`, `KMarkovUpdater(k)` (keeps the k most recent observations, useful for windowed threshold heuristics), `NothingUpdater`. For particle filters: "see ParticleFilters.jl". — [POMDPTools beliefs docs](https://juliapomdp.github.io/POMDPs.jl/stable/POMDPTools/beliefs/)
- `has_consistent_distributions(pomdp)` from POMDPTools checks that probabilities sum to one. The FAQ recommends `@assert has_consistent_distributions(pomdp)` when a solver gives suboptimal policies. Policies can be saved with JLD2. — [POMDPs.jl FAQ](https://juliapomdp.github.io/POMDPs.jl/stable/faq/)

### Inferences
- **The recommended Julia offline stack for Windows** is NativeSARSOP + QMDP + FIB + PBVI + IncrementalPruning (all pure Julia), with SARSOP.jl (C++ via SARSOP_jll) as an optional cross-check. A Windows x86_64 binary exists and SARSOP.jl CI runs on Windows, so it should install with `] add SARSOP` without WSL. This was not run on this machine. Note that NativeSARSOP itself is not CI-tested on Windows, but it is pure Julia, so OS-specific failures are unlikely.
- NativeSARSOP's default `max_time=1.0` s is very short. For publishable bounds, set e.g. `max_time=60.0, precision=1e-4` and report the final upper-lower gap.
- SARSOP.jl writes `model.pomdpx`/`policy.out` to the current directory. In tests or parallel runs, set `pomdp_filename`/`policy_filename` to temp paths to avoid collisions.
- Maintenance verdict: the ecosystem is stable rather than fast-moving. The core interface is at 1.0, and the solver packages get compat/CI maintenance pushes (Nov 2025) but few feature releases. For a 6-week course project this is acceptable.

### Gaps
- I could not read the open-issue titles for NativeSARSOP (12 open) or SARSOP.jl (3 open), so I can't rule out a known bug affecting this use case. Check https://github.com/JuliaPOMDP/NativeSARSOP.jl/issues before relying on it.
- I found no 2024-2026 report confirming that SARSOP.jl 0.6.0 works on Windows 11 in practice. The evidence is indirect (Windows jll artifact plus Windows CI).
- POMDPXFiles' terminal-state handling is now partly verified. See the pitfalls section.

---

## 2. Defining the canary POMDP in POMDPs.jl: code skeletons

### Takeaway
Use `QuickPOMDP` with explicit `states`/`actions`/`observations` vectors and `SparseCat` distributions for the discretised model. All the offline solvers need this explicit form. For the continuous-observation variant, use the same transition and reward, with `observation` returning a Distributions.jl distribution (e.g. a product of Poisson and LogNormal) and `obstype` set instead of an `observations` list.

### Cited Findings
- QuickPOMDP keyword arguments map one-to-one to POMDPs.jl API functions (`states`, `actions`, `observations`, `discount`, `transition`, `observation`, `reward`, `initialstate`, `isterminal`, `obstype`). The Tiger example uses `SparseCat`, `Deterministic` and `Uniform`. — [QuickPOMDPs README](https://github.com/JuliaPOMDP/QuickPOMDPs.jl), [POMDPs.jl "Defining POMDPs"](https://juliapomdp.github.io/POMDPs.jl/stable/def_pomdp/)
- Alternatives: an object-oriented `struct M <: POMDP{S,A,O}` with methods (which needs `stateindex`/`actionindex`/`obsindex`), the generative `gen(s, a, rng) -> (sp=, o=, r=)`, and `TabularPOMDP(T, R, O, γ)` with `T[sp,a,s]`, `O[o,a,sp]` and `R` of size |S|×|A|. Integer states only. — [POMDPs.jl "Defining POMDPs"](https://juliapomdp.github.io/POMDPs.jl/stable/def_pomdp/)
- Observation functions should usually be defined as `observation(a, sp)`. The `(s, a, sp)` form is derived automatically. Continuous example: `(a, sp) -> Normal(sp[1], 0.15)`. — [POMDPs.jl "Defining POMDPs"](https://juliapomdp.github.io/POMDPs.jl/stable/def_pomdp/)
- Reward can be `(s,a)`, `(s,a,sp)` or `(s,a,sp,o)`. Implement the fewest-argument version. If several are implemented, the shorter ones must be expectations of the longer. — [POMDPs.jl "Defining POMDPs"](https://juliapomdp.github.io/POMDPs.jl/stable/def_pomdp/), [FAQ](https://juliapomdp.github.io/POMDPs.jl/stable/faq/)
- Do not call `rand` inside `transition`/`observation` except within an `ImplicitDistribution` sampler, and use the supplied `rng` for reproducibility. — [POMDPs.jl "Defining POMDPs"](https://juliapomdp.github.io/POMDPs.jl/stable/def_pomdp/), [FAQ](https://juliapomdp.github.io/POMDPs.jl/stable/faq/)
- QuickPOMDPs "can also be used from Python via pyjulia" (examples/tiger.py). — [QuickPOMDPs README](https://github.com/JuliaPOMDP/QuickPOMDPs.jl)
- Solve API examples: `solve(SARSOPSolver(), pomdp)` (both SARSOP packages), `solve(QMDPSolver(...), pomdp)`, `solve(FIBSolver(), pomdp)`, `solve(PBVISolver(), pomdp)`, `solve(PruneSolver(), pomdp)`. QMDP actions on a belief use `action(policy, uniform_belief(pomdp))`. — [NativeSARSOP README](https://github.com/JuliaPOMDP/NativeSARSOP.jl), [QMDP.jl README](https://github.com/JuliaPOMDP/QMDP.jl), [FIB.jl](https://github.com/JuliaPOMDP/FIB.jl), [PBVI.jl](https://github.com/JuliaPOMDP/PointBasedValueIteration.jl), [IncrementalPruning.jl](https://github.com/JuliaPOMDP/IncrementalPruning.jl)

### Inferences
Untested skeletons (API names from the sources above. Dynamics such as `p_progress`, `obs_probs` and the reward constants are placeholders for the student's model):

```julia
# Project.toml deps: POMDPs, POMDPTools, QuickPOMDPs, Distributions,
#   NativeSARSOP, QMDP, FIB, PointBasedValueIteration, IncrementalPruning, (SARSOP optional)
using POMDPs, POMDPTools, QuickPOMDPs, Distributions, Random

const HEALTH = (:healthy, :regression, :critical)
const STAGE_PCT = (1, 5, 10, 25, 50, 100)          # stage 7 == RolledBack
struct CS; h::Symbol; k::Int; end                   # immutable -> hashable, works as Dict key
const S = [CS(h, k) for h in HEALTH for k in 1:7]   # 21 states
const A = [:progress, :hold, :rollback]
const NB = 30                                        # number of discretised obs bins
const O = collect(1:NB)

isdone(s) = s.k == 7 || s.k == 6     # design choice: RolledBack and 100% both terminal (or absorbing)

function T(s, a)
    isdone(s) && return Deterministic(s)
    a == :rollback && return Deterministic(CS(s.h, 7))
    a == :progress && return Deterministic(CS(s.h, s.k + 1))  # optionally: hidden health may drift
    return Deterministic(s)                                   # :hold
end

Z(a, sp) = SparseCat(O, obs_probs(sp))   # obs_probs(sp)::Vector{Float64}, length NB, sums to 1,
                                          # precomputed by binning Poisson/LogNormal; strictly > 0

R(s, a) = reward_table(s, a)              # e.g. blast-radius cost ∝ STAGE_PCT * bug severity, delay cost for :hold

canary = QuickPOMDP(
    states = S, actions = A, observations = O,
    discount = 0.97,
    initialstate = SparseCat([CS(h, 1) for h in HEALTH], [0.85, 0.12, 0.03]),
    transition = T, observation = Z, reward = R,
    isterminal = isdone,
)

@assert has_consistent_distributions(canary)

# ---- offline solvers ----
using NativeSARSOP, QMDP, FIB, PointBasedValueIteration
pol_sarsop = solve(NativeSARSOP.SARSOPSolver(max_time = 30.0, precision = 1e-4), canary)
pol_qmdp   = solve(QMDPSolver(max_iterations = 1000, belres = 1e-6), canary)
pol_fib    = solve(FIBSolver(max_iterations = 1000, tolerance = 1e-6), canary)
pol_pbvi   = solve(PBVISolver(max_iterations = 100, ϵ = 1e-4), canary)
# optional C++ cross-check (do NOT `using` both SARSOP packages: both export SARSOPSolver)
# import SARSOP; pol_c = solve(SARSOP.SARSOPSolver(timeout = 30.0, pomdp_filename = tempname()*".pomdpx",
#                                                   policy_filename = tempname()*".policy"), canary)

# ---- heuristic baselines ----
# (a) belief-free threshold on the latest observation bin
thresh_policy(τ) = FunctionPolicy(o -> o === nothing ? :progress : (o >= τ ? :rollback : :progress))
#    run with PreviousObservationUpdater() (or KMarkovUpdater(k) for a sliding window)
# (b) threshold on posterior P(bad) using the exact Bayes filter
pbad(b) = sum(pdf(b, s) for s in support(b) if s.h != :healthy)
belief_thresh(θ) = FunctionPolicy(b -> pbad(b) > θ ? :rollback : :progress)

# ---- Monte Carlo evaluation ----
up = DiscreteUpdater(canary)
policies = Dict("sarsop" => (pol_sarsop, up), "qmdp" => (pol_qmdp, up),
                "belief_thr_0.3" => (belief_thresh(0.3), up),
                "obs_thr_20" => (thresh_policy(20), PreviousObservationUpdater()))
sims = Sim[]
for (name, (p, u)) in policies, seed in 1:2000
    push!(sims, Sim(canary, p, u; rng = MersenneTwister(seed), max_steps = 60,
                    metadata = (policy = name, seed = seed)))
end
df = run(sims) do sim, hist           # or run_parallel after `using Distributed; addprocs(4); @everywhere ...`
    (reward = discounted_reward(hist), steps = n_steps(hist))
end
```
- Using the same `seed` across policies gives common random numbers, which lowers the variance of policy-difference estimates. This is good practice for the paper's comparison tables.
- For `run_parallel`, the model and policy definitions must be loaded on all workers (`@everywhere`). On Windows, each worker process pays the Julia compile latency again. For ~10⁴ short episodes of a 21-state model, serial `run` is probably fast enough. This is an inference, not measured.
- With 21 states × 3 actions × ~30–100 observation bins, every offline solver listed should handle the model, since its size is comparable to classic small benchmarks. Exact incremental pruning may still blow up in alpha-vector count with ~100 observations at γ close to 1. Run it with few bins (e.g. 3–10) as an "exact reference" only.

- (Verified in source.) When `states`/`actions`/`observations` are given as collections, `QuickPOMDP` auto-generates `stateindex = Dict(s=>i for (i,s) in enumerate(states))`, and does the same for `actionindex` and `obsindex`. A vector of immutable custom structs therefore works with the offline solvers, as long as the struct hashes and compares correctly (immutable structs of bits/Symbols do). — [QuickPOMDPs src/quick.jl](https://github.com/JuliaPOMDP/QuickPOMDPs.jl/blob/master/src/quick.jl)

### Gaps
- `PreviousObservationUpdater` gives `nothing` (or the initial distribution) before the first observation. The exact behaviour of `FunctionPolicy` at t=0 should be checked in a unit test.

---

## 3. Python options: pomdp_py, AI-Toolbox, POMDPy, pomdp-solve, R `pomdp`, Gymnasium/SB3

### Takeaway
pomdp_py (h2r) is the only reasonably maintained pure-Python POMDP framework, and its latest release is 1.3.5.1 (March 2024). **PyPI has only Linux wheels**, so on Windows it compiles from the sdist (Cython plus a C compiler). Its offline solvers (SARSOP, pomdp-solve) are external binaries you must build yourself (tested on Ubuntu). For this Windows project, Python is the weaker choice for the solver part, though it is good for plotting and analysis.

### Cited Findings
- pomdp_py: latest GitHub release v1.3.5.1 (2024-03-30), last push 2025-10-28, 283 stars, 14 open issues, MIT. — [GitHub API: h2r/pomdp-py](https://api.github.com/repos/h2r/pomdp-py), [pomdp-py repo](https://github.com/h2r/pomdp-py)
- PyPI `pomdp-py` 1.3.5.1 files: **only `manylinux_2_17_x86_64` wheels for cp38–cp312**, plus `pomdp-py-1.3.5.1.tar.gz`. There are no Windows or macOS wheels and no cp313+ wheels. — [PyPI pomdp-py JSON](https://pypi.org/pypi/pomdp-py/json)
- Build system: `requires = ["setuptools", "wheel", "Cython>=3.0.8"]`. Dependencies are numpy, scipy and tqdm. The `[problems]` extra adds matplotlib, pygame and opencv-python. Classifier "Development Status :: 4 - Beta". — [pomdp-py pyproject.toml](https://github.com/h2r/pomdp-py/blob/main/pyproject.toml)
- Install docs: Python 3.8+. `pip install pomdp-py` "should just work for Linux and MacOS". On Windows "you may need to first run `pip install Cython`", with a link to a wiki page. — [pomdp_py installation docs](https://h2r.github.io/pomdp-py/html/installation.html)
- Changelog: 1.3.5.1 (03/30/2024) hot fixes; 1.3.5 (03/12/2024) POUCT refactor and a GHA wheel-release workflow; 1.3.4 (01/26/2024) moved to pyproject and added CI. — [pomdp-py CHANGELOG](https://github.com/h2r/pomdp-py/blob/main/CHANGELOG.rst)
- Built-in solvers: PORollout, POUCT, POMCP and ValueIteration ("only feasible for small problems where states, actions, and observations can be explicitly enumerated"). External: `vi_pruning` (pomdp-solve, Cassandra) and `sarsop` (AdaCompNUS binary). — [pomdp_py existing solvers](https://h2r.github.io/pomdp-py/html/existing_solvers.html)
- External-solver API: `to_pomdp_file(agent, output_path, discount_factor=0.95, float_precision=9)`, `to_pomdpx_file(agent, pomdpconvert_path, ...)`, `vi_pruning(agent, pomdp_solve_path, discount_factor, options=["-horizon","100"], return_policy_graph=False)`, and `sarsop(agent, pomdpsol_path, discount_factor=0.95, timeout=30, memory=100, precision=0.5, ...)`. They return `AlphaVectorPolicy` (or `PolicyGraph`), and the belief update is manual via `pomdp_py.update_histogram_belief`. "The author tested the build on Ubuntu 18.04 with gcc 7.5.0." — [pomdp_py external solvers example](https://h2r.github.io/pomdp-py/html/examples.external_solvers.html)
- AdaCompNUS/sarsop (the upstream C++ SARSOP) was last pushed 2020-01-28. It has 94 stars and 7 open issues, and no GitHub releases. — [GitHub API: AdaCompNUS/sarsop](https://api.github.com/repos/AdaCompNUS/sarsop)
- AI-Toolbox (C++ with Python bindings): implements AMDP, Blind Strategies, FIB, GapMin, Incremental Pruning, Linear Support, PERSEUS, POMCP, PBVI, QMDP, RTBSS, SARSOP, Witness and rPOMCP. It requires C++20 (g++ ≥ 10), CMake ≥ 3.12, Boost ≥ 1.67, Eigen 3.4 and lp_solve. Python bindings are built with CMake (`MAKE_PYTHON=1`) and are not on pip. The README makes no Windows statement and only gives Ubuntu install instructions. Last push 2025-03-18, 672 stars, no releases. — [AI-Toolbox README](https://github.com/Svalorzen/AI-Toolbox), [GitHub API](https://api.github.com/repos/Svalorzen/AI-Toolbox)
- POMDPy (pemami4911): last push 2026-03-11, 256 stars, 7 open issues. — [GitHub API: POMDPy](https://api.github.com/repos/pemami4911/POMDPy)
- Gymnasium 1.4.0 (2026-10-05, Python ≥ 3.10) and sb3-contrib 2.9.2 (2026-10-26, Python ≥ 3.10) are actively released. — [PyPI gymnasium](https://pypi.org/project/gymnasium/), [PyPI sb3-contrib](https://pypi.org/project/sb3-contrib/)
- No `pomdp-solve` package exists on PyPI (the JSON endpoint returned nothing). — [PyPI pomdp-solve](https://pypi.org/pypi/pomdp-solve/json)

### Inferences
- On Windows, `pip install pomdp-py` needs MSVC Build Tools (or another C compiler) to compile the Cython extensions, and Python ≤ 3.12 is the safest choice, since the newest wheels target cp312. Getting the external `pomdpsol`/`pomdp-solve` binaries means building C++ yourself, most easily in WSL. In practice, the Python route to SARSOP on Windows is either WSL or the Julia SARSOP_jll binary.
- POMDPy appears to be a legacy research codebase (Python 2-era design, per its age). I would not recommend it. Its maturity was not verified beyond the metadata above.
- An RL baseline (sb3-contrib `RecurrentPPO` on a Gymnasium wrapper of the simulator) is possible and could make an interesting "model-free vs model-based" comparison. It adds a large dependency (PyTorch) and tuning burden, though, and isn't needed for a 21-state problem with a known model. I know RecurrentPPO is in sb3-contrib from background knowledge, not from a page fetched here.
- A good split, if Python is wanted at all, is Julia for the model, solvers and simulation, writing CSV/Arrow output, with Python only for plots. Alternatively, Julia end to end.

### Gaps
- I could not fetch the pomdp_py Windows wiki page (usage limit), so the exact Windows build steps and known issues are unverified.
- I could not retrieve the CRAN `pomdp` R package version (the request timed out). From background knowledge, the R package `pomdp` (Hahsler) bundles pomdp-solve and supports Windows via CRAN binaries, but this is unverified for 2026. Check https://cran.r-project.org/package=pomdp.
- The maintenance status and README of POMDPy, and Python-version compatibility of AI-Toolbox bindings, were not verified.

---

## 4. Calling Julia from Python and hybrid workflows

### Takeaway
juliacall/PythonCall is actively maintained (0.9.37, October 2026) and is the modern bridge. pyjulia, which QuickPOMDPs' README still mentions, is the older route. A hybrid workflow is technically practical, but for a solo project it adds two toolchains and a cross-language debugging layer. Exporting `.pomdpx` from Python for an external SARSOP is possible through pomdp_py, but it needs a self-built `pomdpconvert`/`pomdpsol` on Windows.

### Cited Findings
- PythonCall.jl v0.9.37 was released 2026-10-13 (v0.9.36 on 2026-09-18). The repo was last pushed 2026-11-08 and has 1082 stars and 212 open issues. — [GitHub API: PythonCall.jl](https://api.github.com/repos/JuliaPy/PythonCall.jl)
- PyPI `juliacall` 0.9.37 (uploaded 2026-10-19) is a pure-Python wheel (`py3-none-any`). — [PyPI juliacall](https://pypi.org/project/juliacall/)
- QuickPOMDPs README: "can also be used from Python via pyjulia. See examples/tiger.py." — [QuickPOMDPs README](https://github.com/JuliaPOMDP/QuickPOMDPs.jl)
- POMDPXFiles.jl writes `.pomdpx` from any POMDPs.jl model (`write(pomdp, POMDPX("my.pomdpx"))`) and reads SARSOP policies (`read_pomdp`). POMDPFiles.jl handles Cassandra `.pomdp` format. — [POMDPXFiles README](https://github.com/JuliaPOMDP/POMDPXFiles.jl), [GitHub API: POMDPFiles.jl](https://api.github.com/repos/JuliaPOMDP/POMDPFiles.jl)
- pomdp_py `to_pomdp_file`/`to_pomdpx_file` export (the latter needs the SARSOP `pomdpconvert` binary). — [pomdp_py external solvers](https://h2r.github.io/pomdp-py/html/examples.external_solvers.html)
- SARSOP_jll ships `pomdpconvert`, `pomdpsol`, `pomdpsim` and `pomdpeval` executables for Windows x86_64. — [SARSOP_jll README](https://github.com/JuliaBinaryWrappers/SARSOP_jll.jl)

### Inferences
- A cheap hybrid trick: install Julia + SARSOP_jll, then call the bundled `pomdpsol.exe` on a `.pomdp` file written by Python (`to_pomdp_file`). This gives the C++ SARSOP on Windows without compiling anything. Not tested.
- The simplest robust architecture is all-Julia (model, solvers, simulation, CSV output) with plots in either Julia or Python reading the CSV. That avoids juliacall entirely.

### Gaps
- No 2025–2026 user report was found on QuickPOMDPs + juliacall in particular. Whether `examples/tiger.py` still works with juliacall instead of pyjulia is unverified.

---

## 5. What AA228/CS238 recommends or allows; tutorials and starter code

### Takeaway
The course is explicitly language-agnostic for the final project ("any programming language... any libraries"). It demonstrates algorithms in Julia and points to a JuliaAcademy POMDPs.jl course with Pluto notebooks. AI-generated code is allowed for the final project as long as the student reviews, tests and understands it, but the written report must be in the student's own words. The paper is 4–6 pages in a conference template, and an optional Overleaf template exists.

### Cited Findings
- "Your final project may be done in any programming language, and you may use any libraries or software available to you." FarmShare is suggested for heavy compute. — [AA228 Final Project page](https://aa228.stanford.edu/final-project/)
- Final project AI policy: "You may use AI tools to generate, revise, and debug code". You "must review and test the code you use, understand the underlying methods, and be able to explain how your implementation works". "We still expect your written work... to be in your own words." — [AA228 Final Project page](https://aa228.stanford.edu/final-project/)
- The course home page says, for course projects (Projects 0–3), "All code for the course must be typed by hand" and requires an AI disclosure statement. This conflicts with the final-project page's AI-code permission. The final-project page is the more specific rule for the final project. — [AA228 home](https://aa228.stanford.edu/); contrast [Final Project page](https://aa228.stanford.edu/final-project/)
- Paper: "Write a 4-6 page paper", conference style. AAAI, AIAA, NeurIPS or IEEE templates are accepted. biblatex, pgfplots and tikz are recommended (optional). Proposal template on Overleaf: https://www.overleaf.com/read/ddwygbxkfzkv#3aab4c. The rubric has 120 points, including "Clarity of Drawings, Graphs, Tables" and "Adequacy of References and Prior Work" (cite software not developed in the project). Solo projects are allowed and graded to the same standard. — [AA228 Final Project page](https://aa228.stanford.edu/final-project/)
- Final project weight on the home page: 28% (3% proposal, 3% status update, 20% paper or video, 2% peer review). The final-project page lists the proposal as 5%, which is inconsistent. — [AA228 home](https://aa228.stanford.edu/), [Final Project page](https://aa228.stanford.edu/final-project/)
- Julia page: the course is "language agnostic" but uses Julia to demonstrate algorithms. It mentions IJulia/Jupyter and Pluto.jl, and has a troubleshooting note that Windows users with spaces in their file path may need a Miniconda workaround (for the Jupyter/IJulia setup). — [AA228 Julia page](https://aa228.stanford.edu/julia/)
- Notes page links the JuliaAcademy course "Decision Making Under Uncertainty with POMDPs.jl" by former TA Robert Moss (https://juliaacademy.com/courses/decision-making-under-uncertainty-with-pomdps-jl) and "Interactive Pluto notebooks and lecture videos" at https://github.com/JuliaAcademy/Decision-Making-Under-Uncertainty. The textbook *Algorithms for Decision Making* (MIT Press 2022, free PDF at algorithmsbook.com) "serves as the class notes". — [AA228 notes](https://aa228.stanford.edu/notes/), [AA228 home](https://aa228.stanford.edu/)
- A third-party listing reports the JuliaAcademy repo was last updated around January 2024. — [relatedrepos listing](https://relatedrepos.com/gh/JuliaAcademy/Decision-Making-Under-Uncertainty)
- The JuliaAcademy course covers MDPs, POMDPs, particle-filter state estimation, approximate methods, deep RL, imitation learning and black-box validation. — [Class Central](https://classcentral.com/course/juliaacademy-decision-making-under-uncertainty-with-pomdps-jl-59237)
- Citable papers: POMDPs.jl (Egorov et al., JMLR 18, 2017) — [JMLR](https://jmlr.csail.mit.edu/papers/v18/16-300.html). pomdp_py (Zheng & Tellex, ICAPS 2020 PlanRob workshop) — [pomdp-py README](https://github.com/h2r/pomdp-py).
- FIB.jl's README cites Sec. 21.2 of *Algorithms for Decision Making* for FIB. — [FIB.jl README](https://github.com/JuliaPOMDP/FIB.jl)

### Inferences
- Choosing Julia + POMDPs.jl matches the course's examples, textbook and teaching staff familiarity, which helps the "Appropriateness of Approach" and "References" rubric items. Cite POMDPs.jl (JMLR 2017), each solver's original paper, and the textbook.
- The local Julia page's Julia version note is stale ("1.10.5 as of Aug 27"). Use the current release (see section 8).

### Gaps
- I did not find algorithmsbook.com code repositories (fetch blocked by usage limit). From background knowledge, the textbook's algorithm code is Julia, embedded in the book, and there are companion notebooks under the `algorithmsbook` GitHub org. Unverified.
- The specific Autumn 2026 deadlines are in the course schedule Google Sheet, which was not read.

---

## 6. Solve times and solution quality for a ~21-state, 3-action, ≤100-observation problem

### Takeaway
I found no published benchmark at exactly this size with current software. The problem sits between Tiger (2 states) and small RockSample (RockSample[4,4] has 257 states), and point-based solvers handle those classic small benchmarks routinely. Expect QMDP/FIB in well under a second and NativeSARSOP to converge to a tight bound gap within its time budget. The student should measure and report the actual times and bound gaps.

### Cited Findings
- The HSVI paper (Smith & Simmons) reports per-benchmark solve times against PBVI on small benchmarks, e.g. Tiger-Grid and RockSample[4,4]. The extracted numbers were inconsistent between tables in the secondary rendering I saw (HSVI on Tiger-Grid shown as both 10,113 s and 1,053 s), so I'm not reporting them as reliable figures. — [HSVI paper (arXiv 1207.4166)](https://arxiv.org/pdf/1207.4166)
- SARSOP (Kurniawati, Hsu, Lee, RSS 2008) samples beliefs reachable under optimal policies and maintains upper and lower bounds. The original paper contains benchmark tables, but its PDF could not be text-extracted in this session. — [SARSOP RSS'08 PDF](https://www.comp.nus.edu.sg/~leews/publications/rss08.pdf)
- IncrementalPruning.jl: exact but "only computationally feasible for small problems". — [IncrementalPruning.jl README](https://github.com/JuliaPOMDP/IncrementalPruning.jl)
- NativeSARSOP reports a convergence quantity (`root_diff`, the gap between upper and lower bound at the root) and logs it when `verbose=true`. That gives a directly reportable optimality gap. — [NativeSARSOP src/solver.jl](https://github.com/JuliaPOMDP/NativeSARSOP.jl/blob/main/src/solver.jl)

### Inferences
- QMDP and FIB cost one value-iteration-like sweep per iteration over |S|²|A| (QMDP) or |S|²|A||O| (FIB) terms. With 21 states, 3 actions and 100 observations that is about 10⁵ operations per sweep, so it should take milliseconds after compilation. Julia compile time will dominate the first call.
- QMDP is known to undervalue information-gathering actions (it assumes full observability after one step). For this problem it would be expected to under-use `:hold` as an information-gathering action. That makes it a good, explainable contrast to SARSOP in the paper.
- Exact incremental pruning: the number of alpha vectors can grow as |A|·|Γ|^|O| per backup before pruning. With 100 observations this is likely infeasible over long horizons. Use IP only on a coarse (e.g. 4–9 bin) version and compare against SARSOP on the same coarse model, as a correctness check.
- Recommended reporting: solve wall-time (excluding first-call compilation), number of alpha vectors, SARSOP bound gap, and Monte Carlo mean discounted return with 95% CI over ≥1000–5000 episodes per policy.

### Gaps
- No verified numeric solve times for SARSOP/PBVI/QMDP/FIB on Tiger, Baby or RockSample with current JuliaPOMDP packages were found. Measuring them is part of the project.

---

## 7. Continuous-observation variant: solvers that use a generative model plus an explicit observation density

### Takeaway
Keep the same `transition`/`reward`, and make `observation(a, sp)` return a continuous Distributions.jl distribution (e.g. `product_distribution([Poisson(λ), LogNormal(μ,σ)])`). POMCPOW, PFT-DPW/SparsePFT and AdaOPS are designed for continuous observations and need both sampling and a likelihood (`pdf`). BasicPOMCP and ARDESPOT will run but do not converge to the optimum with continuous observations. Belief tracking in the evaluation loop can use a ParticleFilters.jl bootstrap filter. Because the hidden state is discrete with 21 states, it can also use an exact Bayes filter on the continuous likelihood, which needs a custom updater.

### Cited Findings
- POMCPOW: "a generative model for the dynamics and an explicit observation model" (same requirements as an importance-sampling particle filter). Defaults: `tree_queries=1000`, `max_depth=10`, `criterion=MaxUCB(1.0)`, `k_observation=10`, `alpha_observation=0.5`, `estimate_value=RolloutEstimator(RandomSolver(rng))`, `check_repeat_obs=true` ("can be disabled for speed in continuous" spaces), `max_time=Inf`. The example uses `POMCPOWSolver(criterion=MaxUCB(20.0))` on BabyPOMDP with `HistoryRecorder`. — [POMCPOW.jl README](https://github.com/JuliaPOMDP/POMCPOW.jl)
- ParticleFilterTrees (`PFTDPWSolver`, `SparsePFTSolver`): parameters `n_particles=100`, `k_o=10`, `alpha_o=0.0`, `tree_queries=1000`, `max_time=Inf`, `value_estimator=FastRandomSolver()`. The example is on `LightDark1D` (continuous observations). — [ParticleFilterTrees.jl README](https://github.com/WhiffleFish/ParticleFilterTrees.jl)
- AdaOPS (NeurIPS 2021): for "the POMDPs.jl generative interface". It needs `bounds=IndependentBounds(lower, upper)`, with lower bounds via `PORollout`/`FORollout`/`RolloutEstimator` and value bounds via `FOValue`/`POValue` (any offline MDP/POMDP solver). It uses an adaptive particle filter with KLD sampling, which requires a `StateGrid` and a `convert` to `SVector`. For a discrete state space the grid can be disabled (`grid=StateGrid()`). — [AdaOPS.jl README](https://github.com/JuliaPOMDP/AdaOPS.jl)
- ARDESPOT: `DESPOTSolver(bounds=IndependentBounds(lower, upper))`, where `lower` is often `DefaultPolicyLB(policy)`. "check_terminal and consistency_fix_thresh keyword arguments of IndependentBounds should be used to add robustness". The README table marks continuous observations as "will run, but will not converge to the optimal solution". — [ARDESPOT.jl README](https://github.com/JuliaPOMDP/ARDESPOT.jl), [POMDPs.jl README](https://github.com/JuliaPOMDP/POMDPs.jl)
- The DESPOT family relies on determinized scenarios built from the supplied `rng`. Ignoring the `rng` argument may break its guarantees. — [POMDPs.jl FAQ](https://juliapomdp.github.io/POMDPs.jl/stable/faq/)
- BasicPOMCP does not implement particle reuse, so it needs an external belief updater. — [BasicPOMCP.jl README](https://github.com/JuliaPOMDP/BasicPOMCP.jl)
- ParticleFilters.jl v0.6.1 (2025-04-26), last push 2025-04-26, 14 open issues. "simple generic particle filters... compatible with POMDPs.jl". — [ParticleFilters.jl README](https://github.com/JuliaPOMDP/ParticleFilters.jl), [GitHub API](https://api.github.com/repos/JuliaPOMDP/ParticleFilters.jl)
- MCVI (offline, continuous observations Y) is rated 2 stars. CompressedBeliefMDPs and POMCGraphSearch (offline, Y-Y-Y) are rated 4 stars. — [POMDPs.jl README](https://github.com/JuliaPOMDP/POMDPs.jl)

### Inferences
- With only 21 discrete hidden states, an exact discrete Bayes filter works with continuous observations. b'(s') ∝ pdf(Z(a,s'), o) · Σ_s T(s'|s,a) b(s). It is a ~20-line custom `Updater`. This is better than a particle filter for evaluation (no particle depletion) and is a useful "ground-truth belief" for the paper. `DiscreteUpdater` may already work if it only calls `pdf(observation(...), o)`, but this is unverified.
- To compare the offline and online variants fairly, evaluate the offline policies on the continuous simulator by binning each continuous observation before the belief update. That isolates the cost of discretisation.
- (Verified in source.) `DiscreteUpdater.update` loops over states with positive belief, iterates `weighted_iterator(transition(pomdp, s, a))`, and weights by `obs_weight(pomdp, s, a, sp, o)`. It never enumerates the observation space. So it should also give an exact belief update for the continuous-observation model, provided `obs_weight` falls back to `pdf(observation(...), o)`. That fallback is the POMDPs.jl default as I understand it, but I haven't separately verified it. — [POMDPTools discrete.jl](https://github.com/JuliaPOMDP/POMDPs.jl/blob/master/lib/POMDPTools/src/BeliefUpdaters/discrete.jl)
- (Verified in source, ParticleFilters.jl 0.6.) `BootstrapFilter(m::POMDP, n::Integer; resample_threshold=0.9, postprocess=..., rng=Random.default_rng())` builds a `BasicParticleFilter` with an ESS-conditional low-variance resampler, `POMDPPredictor(m)` and `POMDPReweighter(m)`, initialising a `WeightedParticleBelief`. There is also a model-free form, `BootstrapFilter(dynamics::Function, likelihood::Function, n)`. — [ParticleFilters.jl src](https://github.com/JuliaPOMDP/ParticleFilters.jl/tree/master/src)
- Online solvers are slow to evaluate in Monte Carlo: ~1000 tree queries per step × ~20–60 steps × thousands of episodes. Budget compute time and report the per-step planning time.

### Gaps
- No benchmark comparing POMCPOW vs PFT-DPW vs AdaOPS on a small discrete-state, continuous-observation problem was found.

---

## 8. Supporting tooling: Julia installation, plotting, distributions, reproducibility, testing, ternary plots, LaTeX

### Takeaway
Install Julia 1.13.x (current stable) or 1.10.x LTS through the official Windows installer (juliaup-based). Use a project `Project.toml` + `Manifest.toml`, and Test.jl for unit tests. Plot with Plots.jl/PGFPlotsX or CairoMakie in Julia, or matplotlib + mpltern (ternary belief-simplex plots) in Python via uv, which is already installed. The machine currently has no Julia, no Python and no LaTeX installed **[local check]**.

### Cited Findings
- julialang.org (fetched 2026-11-11): current stable **Julia 1.13.3 (October 25, 2026)**, LTS **1.10.13**. Windows: the MSIX App Installer https://install.julialang.org/Julia.appinstaller, or `winget install --name Julia --id 9NJNWW8PVKMN -e -s msstore`. — [julialang.org downloads](https://julialang.org/downloads/)
- Registry latest versions on 2026-11-11: Plots 1.41.7, Makie 0.24.17, CairoMakie 0.15.17, PGFPlotsX 1.6.2, Distributions 0.25.134, TernaryDiagrams 0.1.3, TernaryPlots 0.1.0, PythonCall 0.9.37. — [General registry](https://github.com/JuliaRegistries/General)
- Python ternary plotting: `mpltern` 1.0.5 (uploaded 2026-06-26, maintained) vs `python-ternary` 1.0.8 (last upload 2021-02-17). — [PyPI mpltern](https://pypi.org/project/mpltern/), [PyPI python-ternary](https://pypi.org/project/python-ternary/)
- Local machine **[local check, 2026-11-11]**: `uv 0.12.24 (x86_64-pc-windows-msvc)` is installed. `julia`/`juliaup` are not on PATH. `python` resolves only to the Microsoft Store alias (not installed). WSL is present (version 3.0.3.0). Git 2.50.1.windows.1. No `pdflatex`/`latexmk`.
- The AA228 final-project page recommends biblatex, pgfplots and tikz (optional), and accepts the AAAI/AIAA/NeurIPS/IEEE templates. — [AA228 Final Project](https://aa228.stanford.edu/final-project/)
- POMDPTools depends on UnicodePlots (terminal plots), and `HistoryRecorder` histories can be iterated as `(s, b, a, r, sp, o)` tuples, which is useful for plotting belief trajectories. — [POMDPTools Project.toml](https://github.com/JuliaPOMDP/POMDPs.jl/blob/master/lib/POMDPTools/Project.toml), [POMCPOW README example](https://github.com/JuliaPOMDP/POMCPOW.jl)
- POMDPs.jl FAQ: save policies with JLD2. Reproducibility depends on passing the `rng` through. — [POMDPs.jl FAQ](https://juliapomdp.github.io/POMDPs.jl/stable/faq/)

### Inferences
- Belief-simplex plot: the hidden health is 3-valued {healthy, regression, critical}, so the marginal health belief at a given stage is a point on a 2-simplex. A ternary plot of the SARSOP action regions (colour = argmax over alpha vectors restricted to that stage) is a natural paper figure. Compute it in Julia by gridding the simplex and calling `action(policy, DiscreteBelief(...))`, export to CSV, and draw with mpltern or TernaryDiagrams.jl/PGFPlotsX.
- Reproducibility: commit `Project.toml` and `Manifest.toml` (the Julia environment), and if Python is used for plots, `pyproject.toml` + `uv.lock`. Seed every `Sim` with an explicit `MersenneTwister(seed)` or StableRNG.
- Testing: Test.jl `@testset`s for `has_consistent_distributions`, row-stochastic transition/observation checks, belief-update sanity (posterior moves toward "regression" after a high-error observation), terminal-state behaviour, and that SARSOP's value at b0 ≥ every heuristic's Monte Carlo value (within CI). These tests are a cheap guard against AI-generated modelling bugs.
- Distribution fitting: Distributions.jl `fit_mle(Poisson, data)` / `fit_mle(LogNormal, data)` in Julia, or scipy.stats in Python. The method names are from background knowledge and were not verified in this session.
- LaTeX: no local TeX. Overleaf (which has the course template) avoids installing MiKTeX/TeX Live on Windows.

### Gaps
- Not verified: the actual first-run precompile/TTFX times for POMDPs.jl + Plots/Makie on Windows with Julia 1.13 (the julialang.org 1.9 highlights fetch failed). From background knowledge, native code caching since Julia 1.9 greatly reduced time-to-first-plot, but first-time package precompilation on Windows can still take several minutes. Keep one long-lived REPL session (or use Revise.jl), and don't launch `julia script.jl` repeatedly from an AI assistant's shell.

---

## 9. Known pitfalls

### Takeaway
The main traps: (1) terminal states — POMDPs.jl treats terminal-state value as 0 and stops simulation, but file-based solvers have no terminal concept. (2) Zero-probability observations — `DiscreteUpdater` throws an error when the posterior sums to zero. (3) Discount and horizon mismatches between solvers and the evaluation simulator. (4) SARSOP and the other offline solvers need explicit, enumerable distributions. (5) Short default solver budgets (NativeSARSOP `max_time=1.0`, PBVI `max_iterations=10`). (6) Julia compile latency in a fresh process on Windows.

### Cited Findings
- Terminal states: "the value of a terminal state is always zero", and simulation stops at a terminal state. Terminal *actions* are not supported directly: use a dummy terminal state that `isterminal` recognises, with `transition` going there with probability 1.0. — [POMDPs.jl "Defining POMDPs"](https://juliapomdp.github.io/POMDPs.jl/stable/def_pomdp/), [POMDPs.jl FAQ](https://juliapomdp.github.io/POMDPs.jl/stable/faq/)
- PBVI explicitly removes future value for `isterminal` states in its backup. — [PBVI src/pbvi.jl](https://github.com/JuliaPOMDP/PointBasedValueIteration.jl/blob/master/src/pbvi.jl)
- Zero-probability observations: `DiscreteUpdater` raises `error("Failed discrete belief update: new probabilities sum to zero. b = ... a = ... o = ...")` when `sum(bp) == 0.0`. Normalisation is "only automatically enforced in update(...)". — [POMDPTools discrete.jl](https://github.com/JuliaPOMDP/POMDPs.jl/blob/master/lib/POMDPTools/src/BeliefUpdaters/discrete.jl)
- Inconsistent distributions cause suboptimal policies. Check with `has_consistent_distributions`. — [POMDPs.jl FAQ](https://juliapomdp.github.io/POMDPs.jl/stable/faq/)
- Explicit models: pomdp_py's external solvers require "Enumerable state, action, and observation spaces" and "Explicitly defined probability models for transition, observation, and reward". `to_pomdp_file` assumes reward is independent of the observation, and element names must be strings without spaces. — [pomdp_py existing solvers](https://h2r.github.io/pomdp-py/html/existing_solvers.html), [pomdp_py external solvers](https://h2r.github.io/pomdp-py/html/examples.external_solvers.html)
- `gen` limits solver compatibility because some solvers need explicit transition distributions. — [POMDPs.jl "Defining POMDPs"](https://juliapomdp.github.io/POMDPs.jl/stable/def_pomdp/)
- Reward-version consistency: `reward(m,s,a)` must equal the expectation of `reward(m,s,a,sp)` if both exist. Some non-native solvers use only `(s,a)`. — [POMDPs.jl FAQ](https://juliapomdp.github.io/POMDPs.jl/stable/faq/)
- `RolloutSimulator` and `HistoryRecorder` default to `max_steps=typemax(Int)` and `eps=0.0`, so a model without a reachable terminal state never ends unless `max_steps` is set. — [POMDPTools simulators docs](https://juliapomdp.github.io/POMDPs.jl/stable/POMDPTools/simulators/)
- Solver defaults: NativeSARSOP `max_time=1.0`. PBVI `max_iterations=10`. QMDP README example `max_iterations=20`. — [NativeSARSOP solver.jl](https://github.com/JuliaPOMDP/NativeSARSOP.jl/blob/main/src/solver.jl), [PBVI pbvi.jl](https://github.com/JuliaPOMDP/PointBasedValueIteration.jl/blob/master/src/pbvi.jl), [QMDP.jl README](https://github.com/JuliaPOMDP/QMDP.jl)
- DESPOT/AdaOPS bounds: use `check_terminal` and `consistency_fix_thresh` in `IndependentBounds` for robustness. — [ARDESPOT.jl README](https://github.com/JuliaPOMDP/ARDESPOT.jl), [AdaOPS.jl README](https://github.com/JuliaPOMDP/AdaOPS.jl)
- The AA228 Julia page notes a Windows issue with spaces in file paths for the Jupyter/IJulia setup. — [AA228 Julia page](https://aa228.stanford.edu/julia/)

### Inferences
- **Zero-probability observations:** when discretising Poisson/LogNormal into bins, add a small floor (e.g. 1e-9, then renormalise) so that every bin has positive probability under every state. Make the outermost bins open-ended (≤ x, > y). This also keeps the continuous simulator's binned observations consistent with the discrete model.
- **Terminal handling across solvers:** model RolledBack (and possibly "100% reached") as absorbing states with zero reward *and* mark them `isterminal`. Then file-based SARSOP (POMDPXFiles writes terminal states as self-loops; see below) and the native solvers give the same value. Compare NativeSARSOP vs SARSOP.jl values at b0 as a check.
- **Discount vs horizon:** a rollout ends at a terminal state within at most ~6 progress steps, but `:hold` can loop indefinitely. Use γ<1 (e.g. 0.95–0.99) for solvers, and evaluate with the same γ plus a `max_steps` cap long enough that the truncation error γ^max_steps · R_max is negligible. Report both discounted return and operational metrics (time-to-full-rollout, users exposed to a bad build, false rollback rate), which are easier to compute from `HistoryRecorder` histories.
- **Path with spaces:** this project's notes folder path contains spaces ("Canary rollout POMDP project plan"). Keep the Julia project and any SARSOP temp files in paths without spaces, to be safe with external binaries.
- **Two `SARSOPSolver`s:** use `import` with qualified names when both SARSOP packages are loaded.

- (Verified in source.) POMDPXFiles' writer special-cases terminal states. The transition block has `if isterminal(pomdp, s) # if terminal, just remain in the same state`, and a later block (line ~377) guards on `!isterminal(pomdp, s)`, presumably the reward block. So the C++ SARSOP sees terminal states as absorbing self-loops. Whether their reward is written as 0 depends on that second block, which I haven't read in full. Make terminal rewards zero in the model anyway. — [POMDPXFiles.jl src/writer.jl](https://github.com/JuliaPOMDP/POMDPXFiles.jl/blob/master/src/writer.jl)

### Gaps
- No measured Windows TTFX numbers for Julia 1.13 + POMDPs.jl stack were found.
