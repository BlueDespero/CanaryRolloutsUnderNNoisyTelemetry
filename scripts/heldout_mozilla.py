"""Decision D75, held-out test T6h (pre-registered in docs/plans/d75-heldout-mozilla.md).

Mozilla Perfherder alerts from 22 May 2023 to 8 May 2024 (Besbes et al. 2025, Zenodo
14642239, CC BY 4.0). T6 and T6b used 25 Nov 2025 to 25 Nov 2026, so the periods do not
overlap.

- Repository: autoland.
- Frameworks: those of T6 and T6b.
- Real cases: summaries backed out (8) or fixed (7). Noise cases: invalid (3).
- Each case is replayed with T6's code, unchanged: segments, the full T6 policy set with
  the D71 latency-only correction, and D74's onset SARSOP (q 0.002, check q 0.0002).

Subcommands:
- ``convert``: reads the zip into data/perfherder/t6h/ (summaries.json, series/) in T6's
  layout. Only the columns named in the plan are read. Names and e-mail addresses in the
  source are never loaded.
- ``replay``: writes results/<cal>/heldout_t6h_{runs,summary,decisions}.csv (and _qcheck).

Usage: CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/heldout_mozilla.py
       convert|replay
"""

from __future__ import annotations

import argparse
import io
import json
import os
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
ZIP = DATA_DIR / "besbes" / "mozilla-data.zip"
OUT = DATA_DIR / "perfherder" / "t6h"
ALERTS = "mozilla-data/data/curated_alerts_data.csv"
FRAMEWORKS = {1: "talos", 2: "build_metrics", 4: "awsy", 12: "devtools", 13: "browsertime", 15: "mozperftest"}
POSITIVE, NEGATIVE = (8, 7), 3
BEFORE, AFTER = 72 * 3600, 48 * 3600
ALERT_COLS = ["alert_summary_id", "alert_summary_status", "alert_summary_framework", "alert_summary_repository",
              "push_timestamp", "signature_id", "single_alert_id", "single_alert_status", "single_alert_is_regression",
              "single_alert_series_signature_suite", "single_alert_amount_pct"]
SERIES_COLS = ["push_timestamp", "value", "revision", "lower_is_better", "test", "machine_platform"]
SEED_T6H = 76
MARGIN = 0.05  # non-inferiority margin on the wrong-flag share (plan, secondary)


def _ts(x) -> float:
    return pd.Timestamp(x).tz_localize("UTC").timestamp() if pd.Timestamp(x).tzinfo is None else pd.Timestamp(x).timestamp()


def pick_alerts(alerts: pd.DataFrame) -> pd.DataFrame:
    """One alert per summary, as T6's ``pick_alert``: the lowest-id regression alert (noise: alert status invalid)."""
    a = alerts[alerts.single_alert_is_regression.astype(str).str.lower().isin(["true", "1", "1.0"])]
    neg = a.alert_summary_status == NEGATIVE
    a = a[~neg | (a.single_alert_status == NEGATIVE)]
    return a.sort_values("single_alert_id").drop_duplicates("alert_summary_id")


def cmd_convert() -> None:
    z = zipfile.ZipFile(ZIP)
    alerts = pd.read_csv(io.BytesIO(z.read(ALERTS)), usecols=ALERT_COLS, low_memory=False)
    alerts = alerts[(alerts.alert_summary_repository == "autoland")
                    & alerts.alert_summary_framework.isin(FRAMEWORKS)
                    & alerts.alert_summary_status.isin([*POSITIVE, NEGATIVE])]
    n_summaries = alerts.alert_summary_id.nunique()
    picked = pick_alerts(alerts)
    files = {}
    for name in z.namelist():
        parts = name.split("/")
        if len(parts) == 5 and parts[2] == "all-datasets" and parts[3].startswith("autoland") \
                and name.endswith("_timeseries_data.csv"):
            files[int(parts[4].split("_")[0])] = name
    (OUT / "series").mkdir(parents=True, exist_ok=True)
    kept, no_series = [], 0
    for r in picked.itertuples(index=False):
        sig = int(r.signature_id)
        if sig not in files:
            no_series += 1
            continue
        t0 = _ts(r.push_timestamp)
        s = pd.read_csv(io.BytesIO(z.read(files[sig])), usecols=lambda c: c in SERIES_COLS, low_memory=False)
        s["t"] = [_ts(x) for x in s.push_timestamp]
        s = s[(s.t >= t0 - BEFORE) & (s.t <= t0 + AFTER)]
        push = pd.factorize(s.revision)[0]
        pts = [[float(t), int(p), float(v)] for t, p, v in zip(s.t, push, s.value)]
        status = int(r.alert_summary_status)
        lib = bool(str(s.lower_is_better.iloc[0]).lower() in ("true", "1", "1.0")) if len(s) else True
        kept.append({"summary_id": int(r.alert_summary_id), "framework": FRAMEWORKS[int(r.alert_summary_framework)],
                     "summary_status": status, "label": "bad" if status in POSITIVE else "noise",
                     "push_timestamp": t0, "alert_id": int(r.single_alert_id), "signature_id": sig,
                     "suite": r.single_alert_series_signature_suite, "lower_is_better": lib,
                     "alert_pct": None if pd.isna(r.single_alert_amount_pct) else float(r.single_alert_amount_pct)})
        (OUT / "series" / f"{int(r.alert_summary_id)}.json").write_text(json.dumps(pts))
    index = {"kept": kept, "dropped_no_alert": int(n_summaries - len(picked)), "dropped_no_series": no_series,
             "source": "Zenodo 14642239 (Besbes et al. 2025), curated_alerts_data.csv + all-datasets/autoland*"}
    (OUT / "summaries.json").write_text(json.dumps(index, indent=1))
    lab = pd.Series([k["label"] for k in kept]).value_counts().to_dict()
    print(f"T6h: {n_summaries} labelled summaries, {len(picked)} with a usable alert, {len(kept)} with a series "
          f"({lab}); {no_series} without a series file")


def cmd_replay() -> None:
    import latency_only as lo
    import perfherder_test as t6
    from kayenta_benchmark import policies
    from onset_real import Q_CHECK, Q_MAIN, onset_policies
    from run_iter2 import CAL_RESULTS, FROM_CHANGE

    t6.DATA = OUT
    t6.SEED = SEED_T6H  # the plan's bootstrap seed for this test
    original, dropped = t6.replay_all(policies)
    corrected, _ = t6.replay_all(lo.corrected_policies)
    base = lo.merge(original, corrected)
    print(f"dropped by the segment filters (per class): {dropped}", flush=True)
    if FROM_CHANGE:  # D96: the fixed-health SARSOP only
        base.to_csv(CAL_RESULTS / "heldout_t6h_runs.csv", index=False, float_format="%.6g")
        t6.summarise(base, "heldout_t6h_static")
        path = CAL_RESULTS / "heldout_t6h_static_decisions.csv"
        dec = pd.read_csv(path)
        dec["margin_verdict"] = np.where((dec.detected_diff_lo > 0) & (dec.wrong_flag_diff_hi <= MARGIN),
                                         "better with a margin", "not shown")
        dec.to_csv(path, index=False, float_format="%.4g")
        return
    for q in (Q_MAIN, Q_CHECK):
        onset, _ = t6.replay_all(onset_policies("latency", q))
        onset = onset.assign(policy=onset.policy.replace({"SARSOP": "SARSOP onset"}))
        runs = pd.concat([base, onset], ignore_index=True)
        prefix = "heldout_t6h" + ("" if q == Q_MAIN else "_qcheck")
        runs.to_csv(CAL_RESULTS / f"{prefix}_runs.csv", index=False, float_format="%.6g")
        print(f"\n=== {prefix}: static SARSOP as 'SARSOP' ===", flush=True)
        t6.summarise(runs[runs.policy != "SARSOP onset"], prefix + "_static")
        print(f"\n=== {prefix}: onset SARSOP (q {q:g}) as 'SARSOP' ===", flush=True)
        t6.summarise(runs[runs.policy != "SARSOP"].assign(policy=lambda d: d.policy.replace({"SARSOP onset": "SARSOP"})),
                     prefix + "_onset")
        # the plan's secondary verdict: detection interval above 0 and wrong-flag upper end <= +5 points
        for variant in ("static", "onset"):
            path = CAL_RESULTS / f"{prefix}_{variant}_decisions.csv"
            dec = pd.read_csv(path)
            dec["margin_verdict"] = np.where((dec.detected_diff_lo > 0) & (dec.wrong_flag_diff_hi <= MARGIN),
                                             "better with a margin", "not shown")
            dec.to_csv(path, index=False, float_format="%.4g")
            for r in dec[dec.rule.str.contains("SPRT")].itertuples():
                print(f"{prefix} {variant} vs {r.rule} drift {r.main_drift:g}: detection {r.detected_diff:+.3f} "
                      f"[{r.detected_diff_lo:+.3f}, {r.detected_diff_hi:+.3f}], wrong flags {r.wrong_flag_diff:+.3f} "
                      f"[{r.wrong_flag_diff_lo:+.3f}, {r.wrong_flag_diff_hi:+.3f}]: {r.verdict}; {r.margin_verdict}",
                      flush=True)


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    commands = {"convert": cmd_convert, "replay": cmd_replay}
    parser.add_argument("command", choices=list(commands))
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
