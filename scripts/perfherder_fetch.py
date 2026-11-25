"""Decision D70, T6: download the pre-registered Mozilla Perfherder data set.

Follows docs/plans/t6-perfherder-preregistration.md exactly:
- Repository: autoland (77). Frameworks: talos (1) and browsertime (13).
- Positives: alert summaries with status 8 (backed out) or 7 (fixed), all time.
- Negatives: summaries with status 3 (invalid) whose push is from 25 Nov 2025 to
  25 Nov 2026.
- Per summary: the regression alert with the lowest id (for invalid summaries, one whose
  alert-level status is also 3).
- Series: its signature's series from 72 h before to 48 h after the alert push.

Only the fields the test needs are kept; no author, assignee, classifier or email field is
stored. Polite: at most one request per second, a descriptive User-Agent, resumable.
Writes data/perfherder/t6/ (gitignored): summaries.json and series/<summary_id>.json.
Usage: [PERFHERDER_SET=t6b] uv run python scripts/perfherder_fetch.py  (t6 by default; t6b = D72's four more suites)
"""

from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETS = {"t6": {1: "talos", 13: "browsertime"},  # D70
        "t6b": {2: "build_metrics", 4: "awsy", 12: "devtools", 15: "mozperftest"}}  # D72
SET = os.environ.get("PERFHERDER_SET", "t6")
OUT = ROOT / "data" / "perfherder" / SET
API = "https://treeherder.mozilla.org/api"
REPO_ID, REPO = 77, "autoland"
FRAMEWORKS = SETS[SET]
POSITIVE, NEGATIVE = (8, 7), 3  # backed out, fixed; invalid
NEG_FROM = datetime(2025, 11, 25, tzinfo=UTC).timestamp()
NEG_TO = datetime(2026, 11, 25, 23, 59, 59, tzinfo=UTC).timestamp()
BEFORE, AFTER = 72 * 3600, 48 * 3600
_last = [0.0]


def get(url: str):
    wait = 1.0 - (time.monotonic() - _last[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": "canary-course-project (research; 1 req/s)"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                _last[0] = time.monotonic()
                return json.loads(r.read())
        except Exception:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    return None


def summaries(framework: int, status: int):
    q = urllib.parse.urlencode({"framework": framework, "repository": REPO_ID, "status": status, "limit": 100})
    url = f"{API}/performance/alertsummary/?{q}"
    while url:
        page = get(url)
        yield from page["results"]
        url = page.get("next")


def pick_alert(summary: dict, negative: bool) -> dict | None:
    alerts = sorted(summary.get("alerts", []), key=lambda a: a["id"])
    for a in alerts:
        if a.get("is_regression") and (not negative or a.get("status") == 3):
            return a
    return None


def main() -> None:
    (OUT / "series").mkdir(parents=True, exist_ok=True)
    index_path = OUT / "summaries.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else None
    if index is None:
        index = {"kept": [], "dropped_no_alert": 0}
        for fw, fw_name in FRAMEWORKS.items():
            for status in (*POSITIVE, NEGATIVE):
                n = 0
                for s in summaries(fw, status):
                    if status == NEGATIVE and not NEG_FROM <= s["push_timestamp"] <= NEG_TO:
                        continue
                    a = pick_alert(s, status == NEGATIVE)
                    if a is None:
                        index["dropped_no_alert"] += 1
                        continue
                    sig = a["series_signature"]
                    index["kept"].append({
                        "summary_id": s["id"], "framework": fw_name, "summary_status": status,
                        "label": "bad" if status in POSITIVE else "noise", "push_id": s["push_id"],
                        "push_timestamp": s["push_timestamp"], "alert_id": a["id"], "signature_id": sig["id"],
                        "suite": sig.get("suite"), "test": sig.get("test"), "platform": sig.get("machine_platform"),
                        "lower_is_better": sig.get("lower_is_better", True), "alert_pct": a.get("amount_pct"),
                        "noise_profile": a.get("noise_profile")})
                    n += 1
                print(f"{fw_name} status {status}: kept {n}", flush=True)
        index_path.write_text(json.dumps(index, indent=1))
    for i, s in enumerate(index["kept"]):
        path = OUT / "series" / f"{s['summary_id']}.json"
        if path.exists():
            continue
        t0 = datetime.fromtimestamp(s["push_timestamp"] - BEFORE, UTC).strftime("%Y-%m-%dT%H:%M:%S")
        t1 = datetime.fromtimestamp(s["push_timestamp"] + AFTER, UTC).strftime("%Y-%m-%dT%H:%M:%S")
        q = urllib.parse.urlencode({"signature_id": s["signature_id"], "start_date": t0, "end_date": t1})
        data = get(f"{API}/project/{REPO}/performance/data/?{q}")
        pts = [[p["push_timestamp"], p["push_id"], p["value"]] for series in data.values() for p in series]
        path.write_text(json.dumps(pts))
        if i % 25 == 0:
            print(f"series {i + 1} of {len(index['kept'])}", flush=True)
    print(f"done: {len(index['kept'])} summaries kept, {index['dropped_no_alert']} without a usable alert")


if __name__ == "__main__":
    main()
