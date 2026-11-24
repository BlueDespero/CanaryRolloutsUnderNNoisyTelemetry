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

# (name, command after "uv run python", log name, re-solves outside the cache?)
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
NOISE = ("UV_NATIVE_TLS", "RuntimeWarning", "np.nanmedian(")


def main() -> None:
    cal = os.environ.get("CANARY_CALIBRATION")
    if cal not in ("iter5", "iter5r"):
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r")
    names = [s[0] for s in STEPS]
    parser = argparse.ArgumentParser()
    parser.add_argument("--analysis-only", action="store_true", help="skip steps that re-solve outside the cache")
    parser.add_argument("--fresh", action="store_true", help="ignore the done-markers")
    parser.add_argument("--only", nargs="*", choices=names)
    parser.add_argument("--skip", nargs="*", choices=names, default=[])
    args = parser.parse_args()
    env = {**os.environ, "CANARY_SOLUTION_CACHE": os.environ.get("CANARY_SOLUTION_CACHE", ".cache/solutions")}
    marks = ROOT / ".cache" / "run_all" / cal
    marks.mkdir(parents=True, exist_ok=True)
    results = ROOT / "results" / cal
    sys.stdout.reconfigure(line_buffering=True)
    for name, cmd, log, solves in STEPS:
        if (args.only and name not in args.only) or name in args.skip or (args.analysis_only and solves):
            continue
        done = marks / f"{name}.done"
        if done.exists() and not args.fresh:
            print(f"{name}: done earlier, skipped")
            continue
        t0 = time.time()
        print(f"{name}: start {time.strftime('%a %d %b %H:%M:%S')}")
        raw = marks / f"{name}.raw.log"
        with raw.open("w") as f:
            code = subprocess.call(PY + [c.format(cal=cal) for c in cmd], cwd=ROOT, env=env, stdout=f,
                                   stderr=subprocess.STDOUT)
        lines = [ln for ln in raw.read_text(errors="replace").splitlines() if not any(n in ln for n in NOISE)]
        if log not in ("stats", "tables", "figures", "paper_tables"):
            (results / f"{log}_log.txt").write_text("\n".join(lines) + "\n")
        minutes = (time.time() - t0) / 60
        if code != 0:
            print("\n".join(lines[-20:]))
            raise SystemExit(f"{name}: failed (exit {code}) after {minutes:.1f} min; see {raw}")
        done.write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {minutes:.1f} min\n")
        print(f"{name}: done in {minutes:.1f} min")


if __name__ == "__main__":
    main()
