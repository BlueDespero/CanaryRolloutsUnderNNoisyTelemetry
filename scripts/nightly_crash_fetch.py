"""Decision D72, T7: assemble the pre-registered Nightly crash data set.

Follows docs/plans/t7-nightly-crash-preregistration.md.
- Cases come from Bugzilla: keywords topcrash and regression, created from 1 Jan 2024 to
  20 Nov 2026, with regressed_by and a crash signature.
- The landing time is the regressor's cf_last_resolved.
- Crash counts per Nightly build and UTC day come from crash-stats SuperSearch:
  - all signatures;
  - the case signature;
  - the control signature (the most frequent other signature in the window that is not
    in the case list).
- crash-stats keeps about six months of reports. Older cases have no data and fall
  under the plan's volume rule (at least 20 reports).

Keeps no people fields: Bugzilla is asked only for id, creation time, regressed_by and
signature. At most one request per second per host.
Writes data/nightly_crash/ (gitignored): cases.json and series/<bug>.json.
Usage: uv run python scripts/nightly_crash_fetch.py
"""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "nightly_crash"
BZ = "https://bugzilla.mozilla.org/rest/bug"
CS = "https://crash-stats.mozilla.org/api/SuperSearch/"
_last: dict[str, float] = {}


def get(url: str):
    host = urllib.parse.urlparse(url).netloc
    wait = 1.0 - (time.monotonic() - _last.get(host, 0.0))
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": "canary-course-project (research; 1 req/s)"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                _last[host] = time.monotonic()
                return json.loads(r.read())
        except Exception:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    return None


def parse_time(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def build_time(build_id: int) -> datetime:
    return datetime.strptime(str(build_id), "%Y%m%d%H%M%S").replace(tzinfo=UTC)


def first_signature(field: str) -> str | None:
    m = re.search(r"\[@\s*(.*?)\s*\]", field or "")
    return m.group(1) if m else None


def per_build(t0: datetime, t1: datetime, signature: str | None = None) -> dict[str, dict[str, int]]:
    """Crash reports per Nightly build id and UTC day in [t0, t1), optionally for one signature."""
    q = [("product", "Firefox"), ("release_channel", "nightly"), ("_results_number", "0"),
         ("date", f">={t0:%Y-%m-%d}"), ("date", f"<{t1:%Y-%m-%d}"), ("_aggs.build_id", "_histogram.date"),
         ("_facets_size", "400")]
    if signature:
        q.append(("signature", f"={signature}"))
    data = get(f"{CS}?{urllib.parse.urlencode(q)}")
    out: dict[str, dict[str, int]] = {}
    for b in data.get("facets", {}).get("build_id", []):
        out[str(b["term"])] = {d["term"][:10]: d["count"] for d in b.get("facets", {}).get("histogram_date", [])}
    return out


def top_signatures(t0: datetime, t1: datetime, n: int = 20) -> list[str]:
    q = [("product", "Firefox"), ("release_channel", "nightly"), ("_results_number", "0"),
         ("date", f">={t0:%Y-%m-%d}"), ("date", f"<{t1:%Y-%m-%d}"), ("_facets", "signature"),
         ("_facets_size", str(n))]
    return [f["term"] for f in get(f"{CS}?{urllib.parse.urlencode(q)}").get("facets", {}).get("signature", [])]


def main() -> None:
    (OUT / "series").mkdir(parents=True, exist_ok=True)
    cases_path = OUT / "cases.json"
    if cases_path.exists():
        cases = json.loads(cases_path.read_text())
    else:
        q = {"keywords": "topcrash,regression", "keywords_type": "allwords", "creation_time": "2024-01-01",
             "include_fields": "id,creation_time,regressed_by,cf_crash_signature", "limit": "1000"}
        bugs = get(f"{BZ}?{urllib.parse.urlencode(q)}")["bugs"]
        bugs = [b for b in bugs if b["creation_time"] < "2026-11-21" and b["regressed_by"] and b["cf_crash_signature"]]
        regressors = sorted({b["regressed_by"][0] for b in bugs})
        landed = {}
        for i in range(0, len(regressors), 100):
            ids = ",".join(map(str, regressors[i:i + 100]))
            for r in get(f"{BZ}?id={ids}&include_fields=id,cf_last_resolved")["bugs"]:
                landed[r["id"]] = r.get("cf_last_resolved")
        cases = [{"bug": b["id"], "signature": first_signature(b["cf_crash_signature"]),
                  "regressor": b["regressed_by"][0], "landed": landed.get(b["regressed_by"][0])}
                 for b in bugs]
        cases = [c for c in cases if c["signature"] and c["landed"]]
        cases_path.write_text(json.dumps(cases, indent=1))
        print(f"{len(bugs)} candidate bugs, {len(cases)} with a signature and a resolved regressor", flush=True)
    case_sigs = {c["signature"] for c in cases}
    retention = datetime.now(UTC) - timedelta(days=175)
    for c in cases:
        path = OUT / "series" / f"{c['bug']}.json"
        if path.exists():
            continue
        landed = parse_time(c["landed"])
        t0, t1 = landed - timedelta(days=8), landed + timedelta(days=10)
        if t0 < retention:
            path.write_text(json.dumps({"skipped": "before crash-stats retention"}))
            continue
        total = per_build(t0, t1)
        builds = sorted(b for b in total if build_time(int(b)) > landed)
        first_bad = builds[0] if builds else None
        control = next((s for s in top_signatures(t0, t1) if s != c["signature"] and s not in case_sigs), None)
        rec = {"first_bad_build": first_bad, "control_signature": control, "total": total,
               "case": per_build(t0, t1, c["signature"]),
               "control": per_build(t0, t1, control) if control else {}}
        path.write_text(json.dumps(rec))
        print(f"bug {c['bug']}: first bad build {first_bad}, {sum(map(sum, (d.values() for d in rec['case'].values())))} "
              f"case reports", flush=True)
    print("done")


if __name__ == "__main__":
    main()
