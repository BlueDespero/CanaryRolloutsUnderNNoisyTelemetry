"""Iteration 3, step 5: how often each rule's window test fires on real healthy windows.

For every 5-minute window of real telemetry (Wikimedia canary vs main, Zenodo, NASA)
and every window test of every baseline family's tuning grid and documented default
(``canary.real_windows.window_tests``), count how often the test fires, and compare
with simulated healthy windows that have the same request count and baseline error
rate, drawn from the main scenario's noise model (``obs.sample_window``, both main
drift values of decision D34: 0.05 and 0.10, error-rate variation 0.5). Incident
windows are reported separately. Definitions and every approximation are in the
docstring of ``src/canary/real_windows.py`` and in the notes file this script writes.

Also measures, from the Wikimedia weeks, the SD of the canary-minus-main latency
difference and the Pearson dispersion of canary 5xx (healthy and incident windows).

Reads the cached datasets only (no network): data/wikimedia/week_{a,b}.csv,
data/zenodo_ob/extracted, data/nasa/*.gz, data/wikimedia/train.db. Set
CANARY_DATA_DIR if data/ lives elsewhere.

If the iteration 3 sweep has run (results/iter3/sweep_checks.json), SARSOP's tuned
alphabet of each main scenario (decision D35) is checked too: how often its loosest
("slight") flag fires on real vs simulated healthy windows.

Writes results/iter3/real_false_alarms.csv and results/iter3/real_false_alarms_notes.md.
Usage: uv run python scripts/real_false_alarms.py   (about 3 minutes on 2 CPUs)
"""

from __future__ import annotations

import math
import os
import sqlite3
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import realism_check as rc
from run_iter2 import CAL_RESULTS, CALIBRATION, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params

from canary import real_windows as rw

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("CANARY_DATA_DIR", ROOT / "data"))
# Output folder; CANARY_RESULTS_DIR=results/iter4 for the iteration 4 rerun.
# iter5 calibration (D54, test T1): results and alphabets in results/iter5, test weeks C+D only.
ITER5 = ITER5_FAMILY
OUT = Path(os.environ.get("CANARY_RESULTS_DIR", (CAL_RESULTS if ITER5 else ROOT / "results" / "iter3")))
# Sweep whose tuned SARSOP alphabets are checked: the headline's (D47) unless
# CANARY_ALPHABETS_DIR names another, e.g. results/iter4 for the D43 alphabets.
ALPHABETS_FROM = Path(os.environ.get("CANARY_ALPHABETS_DIR", (CAL_RESULTS if ITER5 else ROOT / "results" / "iter3")))
SEED = 3003
DRIFTS = MAIN_DRIFTS  # both main scenarios (decisions D34, D54)
DRAWS = 20  # simulated healthy windows per real window ...
MIN_SIM = 40_000  # ... raised so every source has at least this many simulated windows
WEEKS = ("week_c", "week_d") if ITER5 else ("week_a", "week_b", "week_c", "week_d")  # iter5: test weeks only
WIKI = tuple(f"wikimedia_{w}" for w in WEEKS)
SOURCES = (*WIKI, "zenodo", "nasa")
HAS_LATENCY = {**{w: True for w in WIKI}, "zenodo": True, "nasa": False}
# Each source's random stream, fixed by name so a missing optional week shifts no other
# source's draws (the first four keep the streams of the original run).
STREAM = {"wikimedia_week_a": 0, "wikimedia_week_b": 1, "zenodo": 2, "nasa": 3,
          "wikimedia_week_c": 4, "wikimedia_week_d": 5}


def load_sources() -> dict[str, pd.DataFrame]:
    rc.DATA = DATA
    if ITER5:  # test T1: only the held-out weeks (preregistration section 2)
        return {f"wikimedia_{w}": rw.wikimedia_windows(pd.read_csv(DATA / "wikimedia" / f"{w}.csv", index_col=0))
                for w in WEEKS}
    weeks = {}
    for week in WEEKS:
        path = DATA / "wikimedia" / f"{week}.csv"
        if not path.exists():
            if week in ("week_a", "week_b"):
                sys.exit(f"{path} missing: run scripts/wikimedia_canary.py once (or set CANARY_DATA_DIR)")
            continue  # extra weeks (14 Nov search, D44) are optional
        weeks[f"wikimedia_{week}"] = rw.wikimedia_windows(pd.read_csv(path, index_col=0))
    # Table order: the original four sources first, extra weeks after them.
    first = {k: weeks.pop(k) for k in ("wikimedia_week_a", "wikimedia_week_b")}
    return {**first, "zenodo": rw.zenodo_windows(rc.zenodo_minutes()), "nasa": rw.nasa_windows(rc.nasa()), **weeks}


def draws_for(windows: pd.DataFrame) -> int:
    return max(DRAWS, math.ceil(MIN_SIM / len(windows)))


def tuned_alphabets() -> dict[float, tuple[float, ...]]:
    """SARSOP's tuned alphabet per main drift, from the headline sweep (D35, D47), if it has run."""
    path = ALPHABETS_FROM / "sweep_checks.json"
    if not path.exists():
        return {}
    import json

    out = {}
    for c in json.loads(path.read_text()):
        if c.get("varied") == "main" and c.get("sarsop_alphabet"):
            alphas = tuple(c["sarsop_alphabet"])
            if alphas != (realistic_params(**MAIN).telemetry.alpha,):  # the default needs no extra rows
                out[float(c["drift"])] = alphas
    return out


def run_drift(drift: float, sources: dict[str, pd.DataFrame],
              alphabet: tuple[float, ...] | None = None) -> tuple[pd.DataFrame, dict[str, int]]:
    """Every source's rates for one main scenario; also the number of calibration bins per source.

    ``alphabet``: SARSOP's tuned alphabet for this main scenario, whose loosest flag is
    checked as well (``rw.alphabet_rates``).
    """
    base = realistic_params(**dict(MAIN, drift=drift))
    cache: dict = {}
    tables, n_bins = [], {}
    for name, windows in sources.items():
        before = len(cache)
        i = STREAM[name]
        rng = np.random.default_rng([SEED, i])  # same draws for both drifts (common random numbers)
        t = rw.false_alarm_rates(windows, base, draws_for(windows), rng, HAS_LATENCY[name], cache)
        if alphabet is not None:
            extra = rw.alphabet_rates(windows, base, alphabet, draws_for(windows),
                                      np.random.default_rng([SEED, i, 1]), HAS_LATENCY[name], cache)
            t = pd.concat([t, extra], ignore_index=True)
        n_bins[name] = len(set(zip(*rw.bins(windows))))
        t.insert(0, "main_drift", drift)
        t.insert(0, "source", name)
        t["sim_draws"] = draws_for(windows)
        tables.append(t)
        print(f"  drift {drift}: {name} done ({len(cache) - before} new calibrations)", flush=True)
    return pd.concat(tables, ignore_index=True), n_bins


def noise_parameters(sources: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Canary-minus-main latency SD and canary 5xx dispersion per Wikimedia week and window kind."""
    rows = []
    for name in (w for w in WIKI if w in sources):
        w = sources[name]
        for kind, mask in (("all", np.ones(len(w), bool)), ("healthy", ~w.incident.to_numpy()),
                           ("incident", w.incident.to_numpy())):
            s = w[mask]
            x, t = s.latency_shift.to_numpy(), s.time.to_numpy()
            consecutive = np.diff(t) == rw.WINDOW_SECONDS  # first differences of adjacent windows only
            d = np.diff(x)[consecutive]
            rows.append({
                "source": name, "window_kind": kind, "n_windows": len(s),
                "mean_log_lat_diff": x.mean(),
                "sd_log_lat_diff": x.std(ddof=1),
                "sd_log_lat_diff_robust": 1.4826 * np.median(np.abs(x - np.median(x))),
                "sd_log_lat_diff_detrended": d.std(ddof=1) / np.sqrt(2), "n_adjacent_pairs": int(consecutive.sum()),
                "canary_5xx_rate": s.errors.sum() / s.requests.sum(),
                "canary_5xx_per_window": s.errors.mean(),
                "windows_zero_5xx": float((s.errors == 0).mean()),
                "dispersion_canary_5xx": rc.pearson_dispersion(s.errors, s.requests),
            })
    return pd.DataFrame(rows)


def blocker_overlap(sources: dict[str, pd.DataFrame]) -> str:
    """Do Wikimedia release blockers (train.db) fall inside the canary weeks?"""
    path = DATA / "wikimedia" / "train.db"
    if not path.exists():
        return "train.db not found; not checked"
    with sqlite3.connect(path) as c:
        lo, hi = c.execute("select min(blocked), max(blocked) from blocker").fetchone()
    t0 = min(sources[s].time.min() for s in WIKI if s in sources)
    t1 = max(sources[s].time.max() for s in WIKI if s in sources)
    with sqlite3.connect(path) as c:
        inside = c.execute("select count(*) from blocker where blocked between ? and ?", (int(t0), int(t1))).fetchone()[0]
    day = lambda s: pd.Timestamp(int(s), unit="s").strftime("%Y-%m-%d")  # noqa: E731
    return (f"blockers in train.db span {day(lo)} to {day(hi)}; the canary weeks span {day(t0)} to {day(t1)}; "
            f"{inside} blockers fall inside, so no window is labelled by a blocker")


def headline(table: pd.DataFrame) -> pd.DataFrame:
    """Healthy windows: each family's documented default and the 'any flag' symbol test."""
    h = table[(table.window_kind == "healthy")
              & (table.is_default | (table.test == "any flag") | (table.test == "SPRT LLR>0")
                 | (table.family == "SARSOP tuned alphabet"))].copy()
    h["rule"] = h.family + ": " + h.test
    h["real vs sim"] = [f"{r:.2%} vs {s:.2%}" for r, s in zip(h.real_rate, h.sim_rate)]
    out = h.pivot_table(index="rule", columns=["source", "main_drift"], values="real vs sim", aggfunc="first")
    return out[[c for s in SOURCES for c in out.columns if c[0] == s]]  # missing sources drop out


def fmt(x: float, digits: int = 4) -> str:
    return f"{x:.{digits}g}"


def write_notes(path: Path, sources, n_bins, noise, overlap: str, runtime: float) -> None:
    base = realistic_params(**MAIN)
    tel = base.telemetry
    L = ["# Real-data false alarms: sources, definitions, approximations", "",
         f"Generated by `scripts/real_false_alarms.py`; table in `{OUT.relative_to(ROOT)}/real_false_alarms.csv`. "
         "Factual list only.", "",
         "## Run", "",
         f"- Seed {SEED} (one stream per source, `default_rng([{SEED}, source index])`; the same draws for both drifts).",
         f"- Simulated healthy windows per real window: max({DRAWS}, ceil({MIN_SIM:,} / windows)): "
         + ", ".join(f"{s} {draws_for(sources[s])}" for s in SOURCES if s in sources) + ".",
         f"- Main scenarios (decision D34; D54 calibration {CALIBRATION}): latency drift tau in {list(DRIFTS)}, "
         f"error-rate variation (log-sd) {MAIN['error_cv']}; P(bad) {MAIN['p_bad']} with silent share {MAIN['silent_share']} "
         f"(prior {tuple(round(p, 4) for p in base.prior)}).",
         f"- Runtime {runtime:.0f} s (2 processes, one per drift).",
         "- Standard errors (`real_se`, `sim_se`) are binomial and treat windows as independent; adjacent "
         "real windows are autocorrelated, so `real_se` is a lower bound. `real_se_block` and the ratio's "
         "95% interval (`ratio_lo`, `ratio_hi`) come from a moving-block bootstrap of the real windows "
         "(blocks of 12 windows = 1 hour, 2,000 resamples; decision D57).", "",
         "## Data sources", ""]
    for s in (s for s in SOURCES if s in sources):
        w = sources[s]
        L.append(f"- **{s}**: {len(w):,} windows ({(~w.incident).sum():,} healthy, {w.incident.sum():,} incident); "
                 f"requests per window median {fmt(w.requests.median())} (min {fmt(w.requests.min())}, "
                 f"max {fmt(w.requests.max())}); baseline error rate median {fmt(w.baseline_rate.median())}, "
                 f"{(w.baseline_rate <= rw.RATE_FLOOR).mean():.1%} of windows at the floor {rw.RATE_FLOOR:g}; "
                 f"calibration bins {n_bins[s]}.")
    L += [
        "- Wikimedia: `data/wikimedia/week_a.csv` (29 Oct to 5 Nov 2026), `week_b.csv` (5 to 12 Nov 2026) and, "
        "if present, `week_c.csv` (9 to 16 Sep 2026) and `week_d.csv` (11 to 18 Mar 2026, both fetched 14 Nov, D44), "
        "MediaWiki mw-web ingress, release canary (about 1.2% of traffic) vs main, Envoy counters "
        "(`reports/wikimedia-feasibility.md`). Cached files only; no new queries.",
        "- Zenodo 13305663 Online Boutique: per-second frontend load, 5xx and latency of each run before the "
        "fault injection (`realism_check.zenodo_minutes`: runs with at least 20 healthy minutes; runs without an "
        "error column skipped).",
        "- NASA-HTTP July and August 1995 access logs: per-minute requests and 5xx (`realism_check.nasa`).",
        f"- Wikimedia release blockers: {overlap}.", "",
        "## Windows and baselines", "",
        "- Wikimedia: one row per 5-minute window. requests = round(canary requests), errors = round(canary 5xx) "
        "(Prometheus `increase()` gives non-integer counts). latency_shift = log(canary mean latency) - "
        "log(main mean latency) in the same window. Baseline error rate = main's 5xx rate in the same window.",
        "- Zenodo: per-minute sums of the per-second samples; baseline = the run's first 10 healthy minutes "
        "(error rate = 5xx / requests over them; latency = mean of the per-minute mean log latency); the "
        "remaining minutes cut into full 5-minute windows. latency_shift = window mean of per-minute mean log "
        "latency - baseline. Latency is the per-second frontend latency (`frontend_latency`, or "
        "`frontend_latency-50`, a median, in runs without the first), not per request. "
        + (f"{sources['zenodo'].time.str.split('#').str[0].nunique()} runs contribute windows."
           if "zenodo" in sources else "(Not used in this run.)"),
        "- NASA: 5-minute sums of per-minute counts on a complete time grid. Baseline error rate = pooled 5xx "
        "rate over the previous 24 hours (window excluded); the first 24 hours and windows with no requests "
        "are dropped. No latency in the logs: latency_shift = 0 in real and simulated windows, so every NASA "
        "row measures the error channel only and the 'latency flag' row is omitted.",
        f"- Baseline error rates of 0 are floored at {rw.RATE_FLOOR:g} (realism_check's floor).",
        "",
        "## Incident windows", "",
        f"- Incident = baseline error rate >= its {1 - rw.INCIDENT_TOP:.0%} quantile within the source (each "
        "Wikimedia week separately), as `scripts/wikimedia_canary.py` defines calm windows; if that quantile is 0, "
        "every window with a positive baseline. Wikimedia: main's same-window 5xx rate; Zenodo: the run's "
        "baseline rate (whole runs); NASA: the trailing-24-hour rate.",
        "- Incident windows appear only in rows with window_kind = incident.", "",
        "## Monitoring calibrated to each window", "",
        f"- Main scenario telemetry (`scripts/run_iter2.py` MAIN), stage share {base.stages[0]} (the model's 1% "
        "stage; the Wikimedia canary serves about 1.2%), requests_per_window = n / share so the stage serves "
        f"the window's n. Healthy and silent error rate = the window's baseline; regression and critical error "
        f"rates scaled with it at the main scenario's ratios ({tel.error_rate[1] / tel.error_rate[0]:g}x and "
        f"{tel.error_rate[2] / tel.error_rate[0]:g}x; decision D39); latency effects {tel.latency_increase[1:3]} "
        f"as in the main scenario; sigma_log {tel.sigma_log}, alpha "
        f"{tel.alpha}, observation floor {base.obs_floor}.",
        f"- n rounded on a log grid of step {rw.N_STEP} (within about +-{rw.N_STEP / 2:.0%}) and the baseline "
        f"rate on a log grid of step {rw.RATE_STEP} (within about +-{rw.RATE_STEP / 2:.1%}). Thresholds and "
        "simulated windows use the rounded n and rate; the static gates on real windows use the real n and "
        "errors, and real windows are classified with the rounded bin's thresholds.",
        "- Simulated window: `obs.sample_window(calibrated, share, healthy)`: error count from the over-dispersed "
        "Binomial at the baseline rate, latency shift = drift + per-request sampling noise around 0.", "",
        "## Window tests (column `test`)", "",
        "- Flagger static, Argo static, CodeDeploy alarm: 'window fails' = not passes_check(window). Settings "
        "differing only in the counter (threshold, failureLimit, bake windows) share one row.",
        "- SLO burn rate: 'burn>=hold' (= not passes_check: the gate holds or rolls back) and 'burn>=rollback', "
        "burn = window error rate / (1 - SLO).",
        "- B1 flagger: 'window fails' = the symbol is counted as a failed check (any flag), for every (k, N).",
        "- Kayenta score: 'score<fail (rollback)' after one window: any flag at fail<75, both signals flagged "
        "at fail<25.",
        "- symbols (B1, Kayenta, B6 SPRT, B7, SARSOP): 'any flag' (symbol not err-normal/lat-normal), "
        "'error flag', 'latency flag', from `obs.classify` with the calibrated thresholds.",
        "- B6 SPRT: 'SPRT LLR>0' = log P(symbol | bad) - log P(symbol | healthy) > 0, bad = regression and "
        "critical weighted by the prior (0.7 : 0.3), from the floored observation table of a one-stage model "
        "built from the calibrated parameters (`SprtPolicy.log_ratio`); per setting 'LLR>=upper (one-window "
        "rollback)' = that LLR >= log((1 - beta) / alpha).",
        "- B0 fixed schedule never rolls back; B7 and SARSOP act on the belief, which the symbol rows cover.",
        "- is_default = the row's window test is the one of the family's documented default "
        "(`experiment.defaults()`).",
        "- ratio = real_rate / sim_rate (inf if sim_rate is 0 and real_rate is not; empty if both are 0).", "",
        "## Approximations", "",
        "- Wikimedia latency: log of mean latency per fleet, not mean of log latency per request.",
        "- Zenodo latency: per-second (sometimes median) latency samples, not per request.",
        "- The Wikimedia canary is a fixed ~1.2% fleet slice running the next build or config; main is the same "
        "code most of the time, so the windows are treated as healthy apart from the incident rule.",
        "- Zenodo and NASA have no control group: their baselines are estimated from the same series' past.",
        "- Rounding of n and baseline rate for the threshold cache (above).",
        "- Wikimedia 5xx are Envoy-observed response codes at the ingress (overload 503/504 not separated "
        "from code 500s).", "",
        "## Measured noise of the canary-minus-main difference (Wikimedia)", "",
        "SD of the log mean latency difference: raw, robust (1.4826 x MAD) and detrended (SD of first "
        "differences of adjacent windows / sqrt 2). Pearson dispersion of canary 5xx (rounded counts) against "
        "Binomial at the pooled rate of the windows in the row (`realism_check.pearson_dispersion`).", "",
        "| source | windows | n | mean diff | SD raw | SD robust | SD detrended | 5xx rate | 5xx per window | "
        "zero-5xx windows | dispersion |",
        "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in noise.itertuples():
        L.append(f"| {r.source} | {r.window_kind} | {r.n_windows} | {r.mean_log_lat_diff:.4f} | "
                 f"{r.sd_log_lat_diff:.4f} | {r.sd_log_lat_diff_robust:.4f} | {r.sd_log_lat_diff_detrended:.4f} | "
                 f"{r.canary_5xx_rate:.3g} | {r.canary_5xx_per_window:.3g} | {r.windows_zero_5xx:.1%} | "
                 f"{r.dispersion_canary_5xx:.3g} |")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    start = time.time()
    sources = load_sources()
    for name, w in sources.items():
        print(f"{name}: {len(w)} windows ({w.incident.sum()} incident)")
    alphabets = tuned_alphabets()
    print(f"SARSOP's tuned alphabets from the sweep: {alphabets or 'none (sweep not run, or default chosen)'}")
    with ProcessPoolExecutor(max_workers=len(DRIFTS)) as pool:
        results = list(pool.map(run_drift, DRIFTS, [sources] * len(DRIFTS), [alphabets.get(d) for d in DRIFTS]))
    table = pd.concat([t for t, _ in results], ignore_index=True)
    n_bins = results[0][1]
    OUT.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT / "real_false_alarms.csv", index=False, float_format="%.6g")
    noise = noise_parameters(sources)
    runtime = time.time() - start
    write_notes(OUT / "real_false_alarms_notes.md", sources, n_bins, noise, blocker_overlap(sources), runtime)

    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 60)
    print("\nHealthy windows, real vs simulated firing rate (documented defaults and symbol tests):")
    print(headline(table).to_string())
    print("\nCanary-minus-main noise (Wikimedia):")
    print(noise.round(4).to_string(index=False))
    far = table[(table.window_kind == "healthy") & (table.real_rate + table.sim_rate > 0)
                & ((table.ratio > 3) | (table.ratio < 1 / 3))]
    print(f"\n{len(far)} of {(table.window_kind == 'healthy').sum()} healthy rows have real/sim outside [1/3, 3] "
          f"(or one rate 0). Runtime {runtime:.0f} s.")
    print(f"Wrote {OUT / 'real_false_alarms.csv'} and {OUT / 'real_false_alarms_notes.md'}")


if __name__ == "__main__":
    main()
