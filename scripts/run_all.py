"""Every iteration 5-style result, table and figure for one calibration, in order (D58, D59).

Runs the steps below one after another, most important first, for
``CANARY_CALIBRATION`` (iter5 or iter5r), with the solution cache on. A finished step
leaves a marker in ``.cache/run_all/<calibration>/``, so after a container restart the same
command resumes where it stopped. Each step's output (without uv's and NumPy's warnings)
is saved to ``results/<calibration>/<log name>_log.txt``.

* ``--analysis-only``: the freeze check (D59, "regenerate on the tag"): skip the step that
  re-solves SARSOP outside the cache (tuning seeds); every other step reuses saved solutions,
  so its tables and figures must come out as committed.
* ``--fresh``: ignore the markers and run every step again.
* ``--only NAME ...`` / ``--skip NAME ...``: run a subset (names below).
* ``--posthoc``: also run the post hoc analyses D61-D86 (``POSTHOC``, before the stats,
  tables and figures). They read the solution caches (.cache/offset, .cache/onset,
  .cache/onset_real, .cache/latency_only, .cache/offset_onset, ...) and the data in data/.
  A resumable step's checkpoint file is set aside first, so the step regenerates it rather
  than skipping finished work. If the step fails, the checkpoint is restored. With
  ``--analysis-only`` this is the full freeze check (D75 P6): ``git status`` must show no
  changed results.
  Not included, because they need the network: ``dotnet_noise.py`` (GitHub search) and the
  ``*_fetch.py`` data downloads (see paper/REPRODUCE.md).

Usage:
  CANARY_CALIBRATION=iter5r uv run python scripts/run_all.py [--analysis-only] [--fresh]
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = ["uv", "run", "python"]

# (name, command after "uv run python", log name or None, re-solves outside the cache?[, extra env, checkpoints])
STEPS = [
    ("sweep", ["scripts/run_iter2.py", "--name", "{cal}/sweep", "--workers", "3"], "sweep", False),
    ("misspec", ["scripts/run_iter3.py", "--workers", "3"], "misspec", False),
    ("cusum", ["scripts/cusum.py"], "cusum", False),
    ("t1_real_false_alarms", ["scripts/real_false_alarms.py"], "real_false_alarms", False),
    ("t2_ibm", ["scripts/ibm_incidents.py"], "ibm_incidents", False),
    ("t3_firefox", ["scripts/firefox_replay.py"], "firefox_replay", False),
    ("t4_gitlab", ["scripts/gitlab_false_alarms.py", "--results", "results/{cal}"], "gitlab_false_alarms", False),
    ("value_ceiling", ["scripts/value_ceiling.py"], "value_ceiling", False),
    ("distill", ["scripts/distill_policy.py"], "distilled", False),
    ("policy_structure", ["scripts/policy_structure.py"], "policy_structure", False),
    ("tuning_seeds", ["scripts/tuning_seeds.py", "--workers", "4"], "tuning_seeds", True),
    ("costs", ["scripts/run_iter4.py", "costs", "--workers", "3"], "costs", False),
    ("pareto", ["scripts/run_iter4.py", "pareto", "--workers", "3"], "pareto", False),
    ("pareto_weights", ["scripts/run_iter4.py", "pareto", "--workers", "3",
                        "--weights", "4.25,4.5,4.75,5.25,5.5,5.75"], "pareto_weights", False),
    ("stats", ["scripts/paper_stats.py"], "stats", False),
    ("tables", ["scripts/iter3_tables.py", "--dir", "results/{cal}"], "tables", False),
    ("figures", ["scripts/make_figures.py"], "figures", False),
    ("paper_tables", ["scripts/paper_tables.py"], "paper_tables", False),
]
# Post hoc analyses (D61-D86), in dependency order. Log name None: the step's committed log is
# left alone (the scripts write their own CSVs); checkpoints are set aside before the step.
POSTHOC = [
    ("d64_common_practice", ["scripts/common_practice.py"], None, False),
    ("d62_low_prior", ["scripts/low_prior.py"], None, False),
    ("d61_offset", ["scripts/offset_model.py"], None, False),
    ("d68_solve", ["scripts/fair_tests.py", "solve"], None, False),
    ("d68_ibm", ["scripts/fair_tests.py", "ibm"], None, False, {}, ["fair_tests_ibm_runs.csv"]),
    ("d68_wiki", ["scripts/fair_tests.py", "wiki"], None, False),
    ("d68_summary", ["scripts/fair_tests.py", "summary"], None, False),
    ("d68_curves_solve", ["scripts/fair_tests.py", "curves-solve"], None, False),
    ("d68_curves", ["scripts/fair_tests.py", "curves"], None, False, {}, ["fair_tests_curves_runs.csv"]),
    ("d68_curves_summary", ["scripts/fair_tests.py", "curves-summary"], None, False),
    ("e1_solve", ["scripts/onset_model.py", "solve"], None, False),
    ("e1_ibm", ["scripts/onset_model.py", "ibm"], None, False, {}, ["onset_ibm_runs.csv"]),
    ("e1_sim", ["scripts/onset_model.py", "sim"], None, False),
    ("e1_summary", ["scripts/onset_model.py", "summary"], None, False),
    ("e2_kayenta", ["scripts/kayenta_benchmark.py"], None, False),
    ("e3_stage_run", ["scripts/stage_robustness.py", "run"], None, False, {}, ["stage_ibm_runs.csv"]),
    ("e3_stage_summary", ["scripts/stage_robustness.py", "summary"], None, False),
    ("t6_perfherder", ["scripts/perfherder_test.py"], None, False),
    ("d71_latency_only", ["scripts/latency_only.py"], None, False),
    ("t6b_perfherder", ["scripts/perfherder_t6b.py"], None, False, {"PERFHERDER_SET": "t6b"}),
    ("t7_nightly", ["scripts/nightly_crash_test.py"], None, False),
    ("t8_rust", ["scripts/series_tests.py", "t8"], None, False),
    ("t5_mongodb", ["scripts/mongodb_alert_noise.py"], None, False),
    ("d66_k8s", ["scripts/k8s_regression.py", "--offline"], None, False),
    ("d69_reviewer_tables", ["scripts/reviewer_tables.py"], None, False),
    ("d74_solve", ["scripts/onset_real.py", "solve"], None, False),
    ("d74_replay", ["scripts/onset_real.py", "replay"], None, False),
    ("d74_curves", ["scripts/onset_real.py", "curves"], None, False, {}, ["curves_mozilla_runs.csv"]),
    ("d74_pooled", ["scripts/pooled_real.py"], None, False),
    ("d75_loo", ["scripts/pooled_real.py", "--loo"], None, False),
    ("d75_t6h_convert", ["scripts/heldout_mozilla.py", "convert"], None, False),
    ("d75_t6h_replay", ["scripts/heldout_mozilla.py", "replay"], None, False),
    ("d75_evidence_audit", ["scripts/evidence_audit.py"], None, False),
    ("d75_curves_solve", ["scripts/d75_curves.py", "solve"], None, False),
    ("d75_curves_replay", ["scripts/d75_curves.py", "replay"], None, False, {}, ["curves2_mozilla_runs.csv"]),
    ("d75_curves_analyse", ["scripts/d75_curves.py", "analyse"], None, False),
    ("d75_worked_example", ["scripts/worked_example.py"], None, False),
    ("d75_offset_onset_summary", ["scripts/offset_onset.py", "summary"], None, False),
    ("d76_solve", ["scripts/d76_solve.py"], None, False),
    ("d76_traces", ["scripts/d76_real.py", "traces"], None, False, {}, ["d76_case_traces.csv"]),
    ("d76_pooled", ["scripts/d76_real.py", "pooled"], None, False),
    ("d76_auc", ["scripts/d76_real.py", "auc"], None, False),
    ("d76_dial", ["scripts/d76_real.py", "dial"], None, False),
    ("d76_ibm_replay", ["scripts/d76_ibm.py", "replay"], None, False),
    ("d76_ibm_summary", ["scripts/d76_ibm.py", "summary"], None, False),
    ("d76_sim", ["scripts/d76_sim.py"], None, False),
    ("d76_inject", ["scripts/d76_inject.py"], None, False),
    ("d77_heldout_budget", ["scripts/heldout_budget.py"], "heldout_budget", False),
    ("d77_stage_thresholds", ["scripts/stage_thresholds.py"], "stage_thresholds", False),
    ("d81_rules_tuned_symbols", ["scripts/rules_tuned_symbols.py"], "rules_tuned_symbols", False),
    ("d81_frontier", ["scripts/frontier.py"], None, False),  # resumes from .cache/frontier; delete it for a fresh run
    ("d81_frontier_tables", ["scripts/frontier_tables.py"], None, False),
    ("d83_calibrated_solve", ["scripts/calibrated_real.py", "solve"], None, False),
    ("d83_calibrated_run", ["scripts/calibrated_real.py", "run"], None, False),
    ("d83_calibrated_analyse", ["scripts/calibrated_real.py", "analyse"], None, False),
    ("d86_heavytail_solve", ["scripts/heavytail_real.py", "solve"], None, False),
    ("d86_heavytail_run", ["scripts/heavytail_real.py", "run"], None, False),
    ("d86_heavytail_analyse", ["scripts/heavytail_real.py", "analyse"], None, False),
    ("d87_frontier_worlds", ["scripts/frontier_worlds.py"], None, False),
    ("d87_frontier_worlds_describe", ["scripts/frontier_worlds.py", "describe"], None, False),
    ("d76_manifest_check", ["scripts/solution_manifest.py", "--check"], None, False),
]
NOISE = ("UV_NATIVE_TLS", "RuntimeWarning", "np.nanmedian(")


def main() -> None:
    cal = os.environ.get("CANARY_CALIBRATION")
    if cal not in ("iter5", "iter5r"):
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r")
    names = [s[0] for s in STEPS + POSTHOC]
    parser = argparse.ArgumentParser()
    parser.add_argument("--analysis-only", action="store_true", help="skip steps that re-solve outside the cache")
    parser.add_argument("--fresh", action="store_true", help="ignore the done-markers")
    parser.add_argument("--posthoc", action="store_true", help="also run the post hoc analyses D61-D86")
    parser.add_argument("--only", nargs="*", choices=names)
    parser.add_argument("--skip", nargs="*", choices=names, default=[])
    args = parser.parse_args()
    env = {**os.environ, "CANARY_SOLUTION_CACHE": os.environ.get("CANARY_SOLUTION_CACHE", ".cache/solutions")}
    marks = ROOT / ".cache" / "run_all" / cal
    marks.mkdir(parents=True, exist_ok=True)
    results = ROOT / "results" / cal
    sys.stdout.reconfigure(line_buffering=True)
    steps = STEPS
    if args.posthoc:  # before the stats, tables and figures, which read their results
        at = next(i for i, s in enumerate(STEPS) if s[0] == "stats")
        steps = STEPS[:at] + POSTHOC + STEPS[at:]
    for name, cmd, log, solves, *extra in steps:
        step_env = {**env, **(extra[0] if extra else {})}
        checkpoints = [results / c for c in (extra[1] if len(extra) > 1 else [])]
        if (args.only and name not in args.only) or name in args.skip or (args.analysis_only and solves):
            continue
        done = marks / f"{name}.done"
        if done.exists() and not args.fresh:
            print(f"{name}: done earlier, skipped")
            continue
        t0 = time.time()
        print(f"{name}: start {time.strftime('%a %d %b %H:%M:%S')}")
        raw = marks / f"{name}.raw.log"
        aside = [c.with_suffix(c.suffix + ".aside") for c in checkpoints]
        for c, a in zip(checkpoints, aside):
            if c.exists():
                c.rename(a)
        with raw.open("w") as f:
            code = subprocess.call(PY + [c.format(cal=cal) for c in cmd], cwd=ROOT, env=step_env, stdout=f,
                                   stderr=subprocess.STDOUT)
        for c, a in zip(checkpoints, aside):
            if code != 0 and a.exists():
                a.replace(c)  # failed: put the committed checkpoint back
            elif a.exists():
                a.unlink()
        lines = [ln for ln in raw.read_text(errors="replace").splitlines() if not any(n in ln for n in NOISE)]
        if log is not None and log not in ("stats", "tables", "figures", "paper_tables"):
            (results / f"{log}_log.txt").write_text("\n".join(lines) + "\n")
        minutes = (time.time() - t0) / 60
        if code != 0:
            print("\n".join(lines[-20:]))
            raise SystemExit(f"{name}: failed (exit {code}) after {minutes:.1f} min; see {raw}")
        done.write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {minutes:.1f} min\n")
        print(f"{name}: done in {minutes:.1f} min")


if __name__ == "__main__":
    main()
