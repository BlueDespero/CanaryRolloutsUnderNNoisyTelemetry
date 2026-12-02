"""Assemble the T9 Chromium data set (D73, docs/plans/t8-t9-rust-chromium-preregistration.md).

Lists 2024 non-improvement alerts of chromeperf.appspot.com with bug_id = -2 ("ignored")
and with a positive bug_id ("bug"), draws up to 150 per class with random.Random(73) over
the list sorted by (date, test, bot, start_revision) BEFORE any series is fetched, then
fetches each series (revision, avg) from start_revision-4000 to start_revision+2000.
Mapping alert -> timeseries2: test_suite = testsuite, bot = "<master>:<bot>",
measurement = first "/" segment of test, case = the rest (none if no "/");
if that fails, retry once with measurement = whole test and no case.
Plain standard library, 1 request per second, each failing request retried at most twice.
Writes data/chromium_t9/index.json and series/<id>.json (no person fields).
Usage: python scripts/chromium_fetch.py [--out DIR] [--list-only]
"""
import argparse, json, os, random, ssl, sys, time, urllib.parse, urllib.request

BASE = "https://chromeperf.appspot.com/api/"
MONTHS = [f"2024-{m:02d}-01T00:00:00" for m in range(1, 13)] + ["2025-01-01T00:00:00"]
_last = [0.0]


def post(path, params, retries=2):
    ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt") if os.path.exists("/root/.ccr/ca-bundle.crt") else None
    url = BASE + path + "?" + urllib.parse.urlencode(params, safe=":?/")
    err = None
    for _ in range(retries + 1):
        wait = 1.05 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            req = urllib.request.Request(url, data=b"", method="POST", headers={"User-Agent": "canary-course-project"})
            with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
                return json.loads(r.read()), None
        except Exception as e:
            err = f"{type(e).__name__}: {e}"[:200]
    return None, err


def list_alerts(extra):
    seen = {}
    for a, b in zip(MONTHS, MONTHS[1:]):
        cur = None
        while True:
            p = dict(min_timestamp=a, max_timestamp=b, limit=1000, is_improvement="false", **extra)
            if cur:
                p["cursor"] = cur
            d, err = post("alerts", p)
            if d is None:
                print("list failed", a, err, file=sys.stderr)
                break
            for x in d["anomalies"]:
                if not x["improvement"]:
                    seen[(x["key"])] = x
            cur = d.get("next_cursor")
            if not cur or not d["anomalies"]:
                break
        print("listed", a[:7], len(seen), flush=True)
    return list(seen.values())


def fetch_series(x):
    s = x["start_revision"]
    t = x["test"]
    meas, _, case = t.partition("/")
    tries = [dict(measurement=meas, **({"case": case} if case else {}))]
    if case:
        tries.append(dict(measurement=t))
    err = None
    for cols in ("revision,avg", "revision,avg,std"):
        for m in tries:
            p = dict(test_suite=x["testsuite"], bot=f"{x['master']}:{x['bot']}", columns=cols,
                     min_revision=s - 4000, max_revision=s + 2000, **m)
            d, err = post("timeseries2", p, retries=2 if cols == "revision,avg" and m is tries[0] else 0)
            if d and d.get("data"):
                return [row[:2] for row in d["data"]], None
            err = err or "empty or missing data"
    return None, err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/chromium_t9")
    ap.add_argument("--list-only", action="store_true")
    ap.add_argument("--retry-failed", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out + "/series", exist_ok=True)
    if a.retry_failed:
        index = json.load(open(a.out + "/index.json"))
        for r in index:
            if r["series_ok"]:
                continue
            x = dict(test=r["test"], testsuite=r["testsuite"], master=r["master"], bot=r["bot"], start_revision=r["start_revision"])
            data, err = fetch_series(x)
            r["series_ok"], r["error"] = bool(data), err
            if data:
                json.dump(data, open(f"{a.out}/series/{r['id']}.json", "w"))
        json.dump(index, open(a.out + "/index.json", "w"), indent=1)
        for cls in ("ignored", "bug"):
            c = [r for r in index if r["class"] == cls]
            print(cls, "series_ok", sum(r["series_ok"] for r in c), "failed", sum(not r["series_ok"] for r in c))
        return
    classes = {"ignored": list_alerts({"bug_id": -2}), "bug": None}
    allr = list_alerts({})
    classes["bug"] = [x for x in allr if (x["bug_id"] or 0) > 0]
    index, counts = [], {}
    for cls, lst in classes.items():
        lst = sorted(lst, key=lambda x: (x["date"], x["test"], x["bot"], x["start_revision"]))
        samp = random.Random(73).sample(lst, 150) if len(lst) > 150 else lst
        counts[cls] = dict(listed=len(lst), sampled=len(samp))
        for i, x in enumerate(samp):
            index.append(dict(id=f"{cls}_{i:03d}", **{"class": cls}, date=x["date"], master=x["master"], bot=x["bot"],
                              testsuite=x["testsuite"], test=x["test"], units=x["units"], start_revision=x["start_revision"],
                              end_revision=x["end_revision"], median_before=x["median_before_anomaly"],
                              median_after=x["median_after_anomaly"], percent_changed=x["percent_changed"],
                              series_ok=False, error=None))
    json.dump(index, open(a.out + "/index.json", "w"), indent=1)
    print(counts, flush=True)
    if a.list_only:
        return
    for k, r in enumerate(index):
        x = dict(test=r["test"], testsuite=r["testsuite"], master=r["master"], bot=r["bot"], start_revision=r["start_revision"])
        data, err = fetch_series(x)
        if data:
            json.dump(data, open(f"{a.out}/series/{r['id']}.json", "w"))
            r["series_ok"] = True
        else:
            r["error"] = err
        if k % 20 == 0:
            json.dump(index, open(a.out + "/index.json", "w"), indent=1)
            print("series", k, flush=True)
    json.dump(index, open(a.out + "/index.json", "w"), indent=1)
    for cls in classes:
        c = [r for r in index if r["class"] == cls]
        counts[cls].update(series_ok=sum(r["series_ok"] for r in c), failed=sum(not r["series_ok"] for r in c))
    print("FINAL", counts)


main()
