"""Iteration 5 test T4: real canary false-alarm share (GitLab.com) beside the simulated one (D54).

Real: of GitLab.com's user-facing canary alerts 2019-2026
(``data/gitlab/canary_issues_classified.csv``, rule-based classification, see
``reports/data-search-2026-11-17-gitlab.md``), the share NOT caused by a change, per year
and overall, as a range: "unknown" counted as not change-caused (upper end) and as
change-caused (lower end).

Simulated, per policy at each main scenario of the given results folder: the share of
rollbacks that hit healthy releases,
    P(healthy) x rollback rate(healthy) / sum over health h of P(h) x rollback rate(h).
(A rollback is the simulated counterpart of an alert that drained the canary.)

Writes <results>/gitlab_false_alarms.csv. No pass/fail (preregistration T4).
Usage: uv run python scripts/gitlab_false_alarms.py [--results results/iter5]
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
HEALTH = ("healthy", "regression", "critical", "silent")


def real_shares() -> pd.DataFrame:
    c = pd.read_csv(DATA / "gitlab" / "canary_issues_classified.csv")
    c = c[c.kind == "user_facing_alert"]
    rows = []
    for year, g in [*c.groupby("year"), ("all", c)]:
        n = len(g)
        change, unknown = (g.cause_class == "change").sum(), (g.cause_class == "unknown").sum()
        rows.append({"source": "GitLab.com canary alerts", "year": year, "alerts": n,
                     "false_alarm_share_low": (n - change - unknown) / n,
                     "false_alarm_share_high": (n - change) / n})
    return pd.DataFrame(rows)


def simulated_shares(results: Path) -> pd.DataFrame:
    table = pd.read_csv(results / "sweep_table.csv")
    checks = json.loads((results / "sweep_checks.json").read_text())
    rows = []
    for c in (c for c in checks if c["varied"] == "main"):
        t = table[(table.varied == "main") & (table.drift == c["drift"])]
        prior = c.get("prior") or _prior(c)
        for r in t.itertuples(index=False):
            rb = [getattr(r, f"{h}_rollback_rate", 0.0) for h in HEALTH]
            total = sum(p * x for p, x in zip(prior, rb))
            rows.append({"source": "simulated", "main_drift": c["drift"], "policy": r.policy,
                         "false_alarm_share": prior[0] * rb[0] / total if total > 0 else float("nan"),
                         "healthy_rolled_back": rb[0]})
    return pd.DataFrame(rows)


def _prior(c: dict) -> tuple[float, ...]:
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from run_iter2 import MAIN, realistic_params

    knobs = {k: c.get(k, MAIN[k]) for k in MAIN}
    return realistic_params(**knobs).prior


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default=str(ROOT / "results" / "iter5"))
    d = Path(parser.parse_args().results)
    out = pd.concat([real_shares(), simulated_shares(d)], ignore_index=True)
    out.to_csv(d / "gitlab_false_alarms.csv", index=False, float_format="%.4g")
    print(out.to_string())


if __name__ == "__main__":
    main()
