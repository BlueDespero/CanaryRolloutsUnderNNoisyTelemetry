# Reproducing the paper's results (D75 P6)

Every number, table and figure in the paper comes from the repository at the tag `paper-freeze`, with calibration `iter5r`. This page lists the steps in order, with their commands. The run times were measured on a 4-CPU cloud container.

## 1. Environment

- Python 3.12 with `uv`: `uv sync` installs the locked dependencies (`uv.lock`).
- **SARSOP:** `uv run python scripts/fetch_sarsop.py` downloads the prebuilt SARSOP_jll v0.96.1 binary into `tools/sarsop/`.
  - Linux x86-64 tarball: sha256 `be0a25e2222016ceed5f6455e0eb9f8de6d20bd6e1bbb1e9b92717f3bfc59a5c`. Windows builds are pinned in the script too.
  - The binary is run as a subprocess and is not redistributed (mixed Apache-2.0, zlib and GPL-2.0 licence).
  - Check: `uv run pytest`. All tests must pass. The SARSOP tests reproduce Tiger (19.371 at gamma 0.95) and skip if the binary is missing.
- **Seeds:**
  - Simulation: tuning seed 1001 and evaluation seed 2002 (`canary.experiment`). 200 tuning and 1,500 evaluation episodes per true health, with common random numbers across policies.
  - Bootstraps: seed 68 (D68-D72), 74 (D74), 75 (D75 analyses) and 76 (T6h), each with 2,000 resamples.
- **SARSOP stopping and repeatability (D76 item 6):**
  - SARSOP is deterministic. A solve that stops at its target gap gives the same policy on any machine; `tests/test_sarsop.py::test_a_solve_stopped_at_its_target_gap_repeats_exactly` checks this.
  - A solve stopped by its time limit (pomdpsol counts CPU seconds: 900, or 3,600 for D75 #3 and the D76 backstop) stops at a machine-dependent iteration, so a fresh re-solve can differ slightly.
  - `results/iter5r/solution_manifest.csv` (`scripts/solution_manifest.py`) lists every cached policy with a SHA-256 of its alpha vectors, its bounds and how it stopped: 601 of 712 stopped at their target gap, 111 at their time limit. The freeze check ends with `solution_manifest.py --check`, which fails if any cached policy differs.
  - The paper uses the cached solutions; see section 3.

## 2. Data (needs network; about 4 GB in `data/`, 3 GB of it the MongoDB archive)

| Data | Command | Used by |
|---|---|---|
| Noise-fit and realism sources (Zenodo 13305663, NASA-HTTP, RCAEval, Wikimedia train-stats) | `uv run python scripts/fetch_data.py` | fit, T1 |
| Wikimedia canary weeks | `uv run python scripts/wikimedia_canary.py` | T1 |
| IBM incidents (Zenodo 14062900) | in `fetch_data.py` | T2 |
| MongoDB CI (Zenodo 5138516, 3.07 GB archive; read in place) | see `docs/decisions.md` D60 | T5 |
| Mozilla Perfherder (live API, 2025-26) | `uv run python scripts/perfherder_fetch.py`, then with `PERFHERDER_SET=t6b` | T6, T6b |
| Mozilla 2023-24 (Zenodo 14642239, 1.1 GB) | download `mozilla-data.zip` into `data/besbes/`, then `uv run python scripts/heldout_mozilla.py convert` | T6h |
| Firefox Nightly crashes (crash-stats, Bugzilla) | `uv run python scripts/nightly_crash_fetch.py` | T7 |
| Rust compiler perf (perf.rust-lang.org) | `uv run python scripts/rust_perf_fetch.py` | T8 |
| .NET auto-filed issues (GitHub search; needs `gh`) | `uv run python scripts/dotnet_noise.py` | alert-noise row |

The live APIs move. A later download of T6, T6b, T7 or T8 can differ from the one used here: Perfherder serves alerts only for roughly the last 15 months. The case lists used are under `data/` and are not in git.

## 3. Results, tables and figures

Run everything with the solution caches on (`CANARY_SOLUTION_CACHE=.cache/solutions`, plus the per-analysis caches under `.cache/`):

```
CANARY_CALIBRATION=iter5r uv run python scripts/run_all.py --fresh --posthoc
```

The steps run in order:
1. the main simulation (sweep, misspecification, CUSUM);
2. the pre-registered real-data tests T1-T4;
3. the value ceiling, distilled table, policy structure and tuning seeds;
4. the price sweep and Pareto points;
5. the post hoc analyses D61-D76 (`--posthoc`);
6. the statistics, tables, figures and the paper's tables and figure copies.

**Freeze check (D59):**

```
CANARY_CALIBRATION=iter5r uv run python scripts/run_all.py --fresh --analysis-only --posthoc
git status   # must show no changed results
```

`--analysis-only` skips the tuning-seed re-solves. Each step resumes after a restart.

**Approximate run times on 4 CPUs (estimates):**
- headline SARSOP solve: 4-6 s;
- IBM-calibrated solve: 308 s;
- price sweep: about 1 h on 3 workers;
- each latency-only onset solve: 900 s (time limit);
- D75 offset+onset trial: up to 1 h.
- D76 (all on 4 CPUs): solves about 2.5 h, because four latency-only solves run to the 3,600 CPU-second backstop; real-test traces about 1 h; IBM replay about 4 h; injection about 1 h. The IBM, injection and offset+onset replays reuse their `.cache` results when the policy fingerprint matches, so the freeze check takes minutes for them.
- Run jobs longer than 2 hours detached (`nohup ... &`), and do not overload the CPUs while SARSOP runs: its time limit counts CPU seconds, and our wrapper stops it at twice that in wall-clock time.

The tables in `paper/tables/` are written by `scripts/paper_tables.py` (model, ladder, realdata, realdata_appendix) and `scripts/reviewer_tables.py` (per1000, compute). The figures come from `scripts/make_figures.py` into `figures/paper/iter5r/`, and `paper_tables.py` copies them into `paper/figures/`.

## 4. Where each analysis is planned and recorded

- **Pre-registrations and plans:** `docs/plans/`. Their commit ids are in `docs/analysis-registry.md`, which also gives each result's status (pre-registered, planned or post hoc).
- **Decisions:** `docs/decisions.md` (D1-D76).
- **Findings:** `results/iter5r_findings.md`.
