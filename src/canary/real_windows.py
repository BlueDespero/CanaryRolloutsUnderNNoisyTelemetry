"""Real telemetry windows and each rule's per-window test (iteration 3 plan, step 5).

Every rule decides window by window. This module asks, for one 5-minute window of
real (presumably healthy) telemetry, whether a rule's window test *fires*, and how
often the same test fires on a simulated healthy window with the same request count
and baseline error rate. A rule whose real rate is far from its simulated one shows
where the simulator's noise model is unrealistic.

**Windows.** A window frame has one row per 5-minute window and the columns
``time``, ``requests`` (n), ``errors`` (5xx count), ``latency_shift`` (log latency
relative to the baseline), ``baseline_rate`` (the healthy error rate the error test
compares with, floored at :data:`RATE_FLOOR`) and ``incident`` (bool). The builders
below turn each public dataset into that frame:

* :func:`wikimedia_windows`: canary vs main fleet in the same window;
* :func:`zenodo_windows`: no control group, baseline from the run's first 10 minutes;
* :func:`nasa_windows`: no control group and no latency, trailing 24-hour baseline.

**Incident windows** (:func:`mark_incidents`) are those whose *baseline* error rate is
in the top 5% of the source's windows. For Wikimedia the baseline is main's 5xx rate,
the rule ``scripts/wikimedia_canary.py`` uses. They are reported apart from the
healthy windows, never mixed into the healthy rate.

**Monitoring calibrated to each window** (:func:`calibrate`). The model's main
scenario serves 0.01 x 3e4 = 300 requests at its 1% stage; a real window has its own
n and baseline. Each window is judged with the main scenario's telemetry parameters
(drift, error-rate variation, latency effects), except that the 1% stage serves
exactly n requests, the healthy (and silent) error rate is the window's baseline,
and the regression and critical error rates keep their ratio to healthy (3x and 50x
in the main scenario; decision D39). With absolute bad rates (0.3%, 5%) against real
baselines of 0.001-0.016%, any quiet window was overwhelming evidence of health. To keep the threshold cache small, n is rounded on a log grid of
step :data:`N_STEP` and the baseline on a log grid of step :data:`RATE_STEP`
(:func:`log_bin`); thresholds and simulated draws use the rounded values, while the
real window's own n and errors are what the rules see.

**Window tests** (:func:`window_tests`), what "fires" means, by rule:

* static gates (Flagger static, Argo static, CodeDeploy alarm) - "window fails":
  ``not passes_check(window)`` on raw telemetry. Only the knobs that enter
  ``passes_check`` matter, so settings that differ only in the counter (Flagger's
  threshold, Argo's failureLimit, CodeDeploy's bake windows) share one row.
* SLO burn rate - "burn>=hold" (the gate holds or rolls back) and "burn>=rollback".
* B1 Flagger counter - "window fails": the window's symbol counts as a failed check
  (any flag), the same for every (k, N).
* Kayenta score - "score<fail (rollback)": the one-window score is below
  ``fail_below`` (any flag at the default 75, both signals flagged at 25).
* every symbol or belief rule (B1, Kayenta, B6 SPRT, B7, SARSOP) - "any flag", "error
  flag", "latency flag": the window's symbol (:func:`canary.models.observation.classify`)
  is not err-normal/lat-normal, or that channel is flagged.
* B6 SPRT - "SPRT LLR>0": the window's log-likelihood ratio, bad (prior-weighted
  regression + critical) over healthy from the floored observation table at the stage,
  is positive, i.e. the window pushes towards "bad"; and per setting "LLR>=upper
  (one-window rollback)": one window alone reaches the rollback limit.

B0 (fixed schedule) never rolls back and B7 (belief threshold) has no per-window test
of its own beyond the symbol; both are covered by the symbol rows.

The B1, Kayenta and SPRT tests are computed by running the policies themselves; the
static gates' tests are vectorised copies of ``passes_check`` that
``tests/test_real_false_alarms.py`` checks against the originals for every grid
setting. Thresholds always come from :func:`canary.models.observation.thresholds`,
so a change to the observation cut-offs (decision D35) is picked up on a rerun.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from canary.experiment import GRID, configurations, defaults
from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import FlaggerThreshold, SprtPolicy
from canary.static_policies import ArgoStatic, CodeDeployAlarm, FlaggerStatic, KayentaScore, SloBurnRate

RATE_FLOOR = 1e-6  # baseline error rate used when the estimate is 0 (realism_check's floor)
N_STEP = 0.02  # log-grid step for the request count: thresholds at n within about +-1%
RATE_STEP = 0.05  # log-grid step for the baseline error rate: within about +-2.5%
INCIDENT_TOP = 0.05  # share of windows with the highest baseline error rate
WINDOW_SECONDS = 300
COLUMNS = ("time", "requests", "errors", "latency_shift", "baseline_rate", "incident")


# --------------------------------------------------------------------------- windows


def mark_incidents(baseline: pd.Series | np.ndarray, top: float = INCIDENT_TOP) -> np.ndarray:
    """True for windows whose baseline error rate is in the top ``top`` share.

    Same rule as ``scripts/wikimedia_canary.py`` (calm = rate below its 95th
    percentile). If that percentile is 0, every window with a positive rate counts.
    """
    b = np.asarray(baseline, float)
    q = np.nanquantile(b, 1 - top)
    return b >= q if q > 0 else b > 0


def wikimedia_windows(frame: pd.DataFrame) -> pd.DataFrame:
    """Canary windows from a Wikimedia week (``data/wikimedia/week_*.csv``).

    Columns ``req_``, ``err5_``, ``lat_sum_``, ``lat_cnt_`` x ``canary``/``main``, one row
    per 5-minute window, indexed by Unix time. The canary is the window; main, the old
    version serving the rest of the traffic in the same window, is its baseline:

    * requests = canary requests, errors = canary 5xx (both rounded: Prometheus
      ``increase()`` extrapolates at window edges and returns non-integer counts);
    * latency_shift = log(canary mean latency) - log(main mean latency). This is the
      log of the mean latency; the model's shift is the mean of log latency per request
      (an approximation: the two agree only if both fleets' latency distributions have
      the same shape);
    * baseline_rate = main's 5xx rate in the window (floored at :data:`RATE_FLOOR`).

    Windows with a missing value or no requests or latency samples are dropped, as in
    ``scripts/wikimedia_canary.py``.
    """
    w = frame.dropna()
    w = w[(w.req_canary > 0) & (w.req_main > 0) & (w.lat_cnt_canary > 0) & (w.lat_cnt_main > 0)]
    main_rate = w.err5_main / w.req_main
    out = pd.DataFrame({
        "time": w.index.astype(np.int64),
        "requests": w.req_canary.round().astype(np.int64).to_numpy(),
        "errors": w.err5_canary.round().astype(np.int64).to_numpy(),
        "latency_shift": (np.log(w.lat_sum_canary / w.lat_cnt_canary)
                          - np.log(w.lat_sum_main / w.lat_cnt_main)).to_numpy(),
        "baseline_rate": np.maximum(main_rate.to_numpy(), RATE_FLOOR),
        "incident": mark_incidents(main_rate),
    })
    return out[out.requests > 0].reset_index(drop=True)


def zenodo_windows(runs: Iterable[tuple[str, bool, pd.DataFrame]], baseline_minutes: int = 10) -> pd.DataFrame:
    """5-minute windows from Zenodo's healthy minutes (``realism_check.zenodo_minutes``).

    There is no control group, so the baseline is estimated as ``realism_check``
    does: from the run's first ``baseline_minutes`` healthy minutes. The following
    minutes are cut into full 5-minute windows (a trailing partial window is
    dropped). Per window: requests and errors are the summed per-second load and
    5xx (rounded); latency_shift is the window's mean of the per-minute mean log
    latency minus the baseline minutes' mean (log of per-second frontend latency,
    p50 in some runs, not per request). baseline_rate = errors / requests over the
    baseline minutes. Runs without an error column are skipped. ``time`` is
    ``run#window``.
    """
    rows = []
    for run, has_errors, g in runs:
        if not has_errors:
            continue
        base, rest = g.iloc[:baseline_minutes], g.iloc[baseline_minutes:]
        rate = base.err.sum() / base.load.sum() if base.load.sum() > 0 else 0.0
        lat0 = base.lat.mean()
        for i in range(len(rest) // 5):
            win = rest.iloc[5 * i: 5 * i + 5]
            rows.append({"time": f"{run}#{i}", "requests": int(round(win.load.sum())),
                         "errors": int(round(win.err.sum())), "latency_shift": win.lat.mean() - lat0,
                         "raw_baseline": rate})
    w = pd.DataFrame(rows)
    w = w[(w.requests > 0) & w.latency_shift.notna()].reset_index(drop=True)
    w["baseline_rate"] = np.maximum(w.raw_baseline, RATE_FLOOR)
    w["incident"] = mark_incidents(w.raw_baseline)
    return w[list(COLUMNS)]


def nasa_windows(minutes: pd.DataFrame, trailing_hours: float = 24.0) -> pd.DataFrame:
    """5-minute windows from NASA-HTTP per-minute counts (``realism_check.nasa``).

    Columns ``minute`` ("01/Jul/1995:00:00", server local time), ``requests`` and
    ``errors_5xx``. Minutes are summed into 5-minute windows on a complete time grid
    (missing minutes count as 0 requests). There is no control group and no latency:
    latency_shift is 0. The baseline is the pooled 5xx rate of the previous
    ``trailing_hours`` (the window itself excluded); a trailing hour holds only about
    0.1 expected errors at this traffic, too few to estimate a rate. Windows with no
    requests, and the first ``trailing_hours`` (incomplete history), are dropped.
    """
    t = pd.to_datetime(minutes.minute, format="%d/%b/%Y:%H:%M")
    per = pd.DataFrame({"requests": minutes.requests.to_numpy(), "errors": minutes.errors_5xx.to_numpy()},
                       index=t.dt.floor("5min").to_numpy()).groupby(level=0).sum()
    grid = pd.date_range(per.index.min(), per.index.max(), freq="5min")
    per = per.reindex(grid, fill_value=0)
    k = int(round(trailing_hours * 3600 / WINDOW_SECONDS))
    trail = per.rolling(k, min_periods=k).sum().shift(1)
    raw = trail.errors / trail.requests
    w = pd.DataFrame({"time": per.index.astype(str), "requests": per.requests.to_numpy(),
                      "errors": per.errors.to_numpy(), "latency_shift": 0.0, "raw_baseline": raw.to_numpy()})
    w = w[(w.requests > 0) & np.isfinite(w.raw_baseline)].reset_index(drop=True)
    w["baseline_rate"] = np.maximum(w.raw_baseline, RATE_FLOOR)
    w["incident"] = mark_incidents(w.raw_baseline)
    return w[list(COLUMNS)]


def to_telemetry(row) -> obs.Telemetry:
    """One window-frame row as the raw telemetry a rule sees."""
    return obs.Telemetry(int(row.requests), int(row.errors), float(row.latency_shift))


# ---------------------------------------------------------------------- calibration


def log_bin(x, step: float) -> np.ndarray:
    """Round positive values to the nearest point of a log grid with the given step."""
    return np.exp(np.round(np.log(np.asarray(x, float)) / step) * step)


@dataclass(frozen=True)
class Calibration:
    """Monitoring of one (n, baseline) bin: telemetry parameters and SPRT's per-symbol LLR."""

    telemetry: obs.TelemetryParams
    share: float
    llr: np.ndarray  # log P(symbol | bad) - log P(symbol | healthy), shape (9,)


def calibrated_telemetry(tel: obs.TelemetryParams, share: float, n: int, rate: float) -> obs.TelemetryParams:
    """``tel`` with a stage of ``share`` serving ``n`` requests at healthy error rate ``rate``.

    The healthy and silent error rates become ``rate``; the regression and critical rates
    keep their ratios to healthy (decision D39, capped at 1). Used by the real false-alarm
    check (:func:`calibrate`) and the replay (:mod:`canary.replay`).
    """
    p = tel.error_rate
    scale = rate / p[0]
    out = replace(tel, requests_per_window=n / share,
                  error_rate=(rate, min(p[1] * scale, 1.0), min(p[2] * scale, 1.0), rate))
    if out.n_requests(share) != n:  # pragma: no cover - float round-trip guard
        raise ValueError(f"calibration gives {out.n_requests(share)} requests, not {n}")
    return out


def calibrate(base: cm.CanaryParams, n: int, rate: float) -> Calibration:
    """The base scenario's monitoring, with its first stage serving n requests at ``rate``.

    The healthy and silent error rates become ``rate``; the regression and critical
    error rates are scaled with it, keeping the base scenario's ratios to healthy
    (decision D39). Drift, error-rate variation and latency effects stay the base
    scenario's. The
    LLR comes from :meth:`SprtPolicy.log_ratio` on a one-stage model built from these
    parameters, i.e. the floored observation table the planning model would use.
    """
    share = base.stages[0]
    tel = calibrated_telemetry(base.telemetry, share, n, rate)
    model = cm.canary_pomdp(replace(base, telemetry=tel, stages=(share,)))
    sprt = SprtPolicy()
    sprt.reset(model)
    sprt.stage = 0
    llr = np.array([sprt.log_ratio(cm.HOLD, o) for o in range(len(obs.SYMBOLS))])
    return Calibration(tel, share, llr)


def bins(windows: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Each window's rounded request count and baseline rate (the calibration key)."""
    n = np.maximum(np.round(log_bin(windows.requests.to_numpy(), N_STEP)).astype(np.int64), 1)
    return n, log_bin(windows.baseline_rate.to_numpy(), RATE_STEP)


# ----------------------------------------------------------------------- features


@dataclass
class Features:
    """What the window tests look at, one entry per window (real or simulated)."""

    requests: np.ndarray
    errors: np.ndarray
    shift: np.ndarray
    symbol: np.ndarray
    llr: np.ndarray

    @property
    def error_rate(self) -> np.ndarray:  # as Telemetry.error_rate
        return np.where(self.requests > 0, self.errors / np.maximum(self.requests, 1), 0.0)

    @property
    def latency_ratio(self) -> np.ndarray:  # as Telemetry.latency_ratio
        return np.exp(self.shift)


def window_features(windows: pd.DataFrame, base: cm.CanaryParams, draws: int, rng: np.random.Generator,
                    has_latency: bool = True, cache: dict | None = None) -> tuple[Features, Features]:
    """Features of the real windows and of ``draws`` simulated healthy windows per real one.

    Simulated window j of real window i is ``obs.sample_window`` (health = healthy)
    from window i's calibration; it sits at index i * draws + j. Without latency
    data the simulated shift is set to 0 like the real one, so both measure the
    error channel only.
    """
    cache = {} if cache is None else cache
    n_bin, r_bin = bins(windows)
    m = len(windows)
    real = {k: np.zeros(m) for k in ("symbol", "llr")}
    sim = {k: np.zeros(m * draws) for k in ("requests", "errors", "shift", "symbol", "llr")}
    errors, shifts = windows.errors.to_numpy(), windows.latency_shift.to_numpy()
    for i in range(m):
        key = (int(n_bin[i]), float(r_bin[i]))
        if key not in cache:
            cache[key] = calibrate(base, *key)
        cal = cache[key]
        s = obs.classify(cal.telemetry, cal.share, int(errors[i]), float(shifts[i]))
        real["symbol"][i], real["llr"][i] = s, cal.llr[s]
        for j in range(i * draws, (i + 1) * draws):
            e, x = obs.sample_window(cal.telemetry, cal.share, 0, rng)
            x = x if has_latency else 0.0
            s = obs.classify(cal.telemetry, cal.share, e, x)
            sim["requests"][j], sim["errors"][j], sim["shift"][j] = key[0], e, x
            sim["symbol"][j], sim["llr"][j] = s, cal.llr[s]
    real_f = Features(windows.requests.to_numpy(float), errors.astype(float), shifts.astype(float),
                      real["symbol"].astype(int), real["llr"])
    sim_f = Features(sim["requests"], sim["errors"], sim["shift"], sim["symbol"].astype(int), sim["llr"])
    return real_f, sim_f


# -------------------------------------------------------------------- window tests


@dataclass(frozen=True)
class WindowTest:
    family: str
    setting: str
    is_default: bool
    test: str
    fires: Callable[[Features], np.ndarray]
    uses_errors: bool = True  # False: latency only, meaningless without latency data


def _symbol_lookup(policy, fired: Callable[[object], bool]) -> np.ndarray:
    """Run a symbol policy on each symbol alone: does that one window make it fire?"""
    table = np.zeros(len(obs.SYMBOLS), bool)
    for o in range(len(obs.SYMBOLS)):
        policy.reset(None)
        policy.observe(cm.HOLD, o)
        table[o] = fired(policy)
    return table


def gate_tests(policy) -> tuple[str, dict[str, Callable[[Features], np.ndarray]]] | None:
    """(readable setting, {test name: fires}) for one configured rule; None if it has no window test.

    The static gates' functions are vectorised copies of ``passes_check`` (and of
    the burn-rate gate's ``act``); keep them in step with ``static_policies.py``.
    """
    p = policy
    if isinstance(p, FlaggerStatic):
        return (f"success>={p.min_success}, latency<={p.max_latency_ratio}x (any threshold)",
                {"window fails": lambda f: ~((1 - f.error_rate >= p.min_success)
                                             & (f.latency_ratio <= p.max_latency_ratio))})
    if isinstance(p, ArgoStatic):
        return (f"success>={p.min_success} (any failureLimit)",
                {"window fails": lambda f: ~(1 - f.error_rate >= p.min_success)})
    if isinstance(p, CodeDeployAlarm):
        return (f"errors>{p.max_error_rate} or latency>{p.max_latency_ratio}x (any bake)",
                {"window fails": lambda f: ~((f.error_rate <= p.max_error_rate)
                                             & (f.latency_ratio <= p.max_latency_ratio))})
    if isinstance(p, SloBurnRate):
        return (f"SLO {p.slo}, rollback {p.rollback_burn}x, hold {p.hold_burn}x",
                {"burn>=hold": lambda f: f.error_rate / (1 - p.slo) >= p.hold_burn,
                 "burn>=rollback": lambda f: f.error_rate / (1 - p.slo) >= p.rollback_burn})
    if isinstance(p, KayentaScore):
        table = _symbol_lookup(p, lambda q: q.act(0) == cm.ROLLBACK)
        return f"fail<{p.fail_below}", {"score<fail (rollback)": lambda f: table[f.symbol]}
    if isinstance(p, FlaggerThreshold):
        table = _symbol_lookup(p, lambda q: q.failed > 0)
        return "any (k, N)", {"window fails": lambda f: table[f.symbol]}
    if isinstance(p, SprtPolicy):
        return (f"alpha={p.alpha}, beta={p.beta}",
                {"LLR>=upper (one-window rollback)": lambda f: f.llr >= p.upper})
    return None


FAMILY = {FlaggerThreshold: "B1 flagger", SprtPolicy: "B6 SPRT", FlaggerStatic: "Flagger static",
          ArgoStatic: "Argo static", CodeDeployAlarm: "CodeDeploy alarm", SloBurnRate: "SLO burn rate",
          KayentaScore: "Kayenta score"}
SYMBOL_RULES = "symbols (B1, Kayenta, B6 SPRT, B7, SARSOP)"


def window_tests() -> list[WindowTest]:
    """Every distinct window test of every family's grid and documented default."""
    default_keys = set()
    for p in defaults():
        spec = gate_tests(p)
        if spec is not None:
            default_keys.add((FAMILY[type(p)], spec[0]))
    tests, seen = [], set()
    policies = [pol for fam in GRID.values() for _, pol in configurations(fam)] + defaults()
    for p in policies:
        spec = gate_tests(p)
        if spec is None:
            continue
        family, (setting, fns) = FAMILY[type(p)], spec
        if (family, setting) in seen:
            continue
        seen.add((family, setting))
        for name, fn in fns.items():
            tests.append(WindowTest(family, setting, (family, setting) in default_keys, name, fn))
    err = lambda f: f.symbol // 3 > 0  # noqa: E731
    lat = lambda f: f.symbol % 3 > 0  # noqa: E731
    tests += [
        WindowTest(SYMBOL_RULES, "any", False, "any flag", lambda f: f.symbol != 0),
        WindowTest(SYMBOL_RULES, "any", False, "error flag", err),
        WindowTest(SYMBOL_RULES, "any", False, "latency flag", lat, uses_errors=False),
        WindowTest("B6 SPRT", "any", False, "SPRT LLR>0", lambda f: f.llr > 0),
    ]
    return tests


# ------------------------------------------------------------------------- rates


def _rate(fired: np.ndarray) -> tuple[float, float]:
    r = float(fired.mean())
    return r, float(np.sqrt(r * (1 - r) / len(fired)))


BLOCK_WINDOWS, BOOT_REPS = 12, 2000  # one hour of 5-minute windows (decision D57)


def block_bootstrap_means(fired: np.ndarray, block: int = BLOCK_WINDOWS, reps: int = BOOT_REPS,
                          seed: int = 57) -> np.ndarray:
    """Moving-block bootstrap of the firing rate (Kunsch 1989).

    Neighbouring real windows are correlated (a slow drift or a steady offset fires
    many windows in a row), so the binomial standard error is too small. Resampling
    runs of ``block`` consecutive windows keeps that correlation. Returns ``reps``
    resampled rates; fewer than two blocks' worth of windows returns the plain rate.
    """
    x = np.asarray(fired, float)
    n = len(x)
    if n < 2 * block:
        return np.full(reps, x.mean() if n else np.nan)
    k = int(np.ceil(n / block))
    sums = np.convolve(x, np.ones(block), "valid")  # sum of each run of `block` windows
    starts = np.random.default_rng(seed).integers(0, len(sums), size=(reps, k))
    return sums[starts].sum(axis=1) / (k * block)


def _with_bootstrap(row: dict, fired_real: np.ndarray) -> dict:
    """Add the block-bootstrap standard error and a 95% interval for the real/simulated ratio."""
    boot = block_bootstrap_means(fired_real)
    s = row["sim_rate"]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    row["real_se_block"] = float(boot.std(ddof=1))
    row["ratio_lo"] = lo / s if s > 0 else np.nan
    row["ratio_hi"] = hi / s if s > 0 else np.nan
    return row


def false_alarm_rates(windows: pd.DataFrame, base: cm.CanaryParams, draws: int, rng: np.random.Generator,
                      has_latency: bool = True, cache: dict | None = None) -> pd.DataFrame:
    """Real and simulated firing rate of every window test, healthy and incident windows apart.

    Standard errors are binomial, treating windows (and draws) as independent; the real
    rate also gets a block-bootstrap standard error and the ratio a 95% interval
    (:func:`block_bootstrap_means`), which allow for neighbouring windows being correlated.
    """
    real, sim = window_features(windows, base, draws, rng, has_latency, cache)
    incident = windows.incident.to_numpy(bool)
    rows = []
    for kind, mask in (("healthy", ~incident), ("incident", incident)):
        if not mask.any():
            continue
        sim_mask = np.repeat(mask, draws)
        for t in window_tests():
            if not has_latency and not t.uses_errors:
                continue
            fired = np.asarray(t.fires(real), bool)[mask]
            r, r_se = _rate(fired)
            s, s_se = _rate(np.asarray(t.fires(sim), bool)[sim_mask])
            rows.append(_with_bootstrap(
                {"window_kind": kind, "family": t.family, "setting": t.setting,
                 "is_default": t.is_default, "test": t.test, "n_windows": int(mask.sum()),
                 "real_rate": r, "real_se": r_se, "sim_rate": s, "sim_se": s_se,
                 "ratio": r / s if s > 0 else (np.inf if r > 0 else np.nan)}, fired))
    return pd.DataFrame(rows)


def alphabet_rates(windows: pd.DataFrame, base: cm.CanaryParams, flag_alphas: tuple[float, ...], draws: int,
                   rng: np.random.Generator, has_latency: bool = True, cache: dict | None = None) -> pd.DataFrame:
    """Real vs simulated firing of a tuned SARSOP alphabet's loosest flag (decision D35).

    Same windows, calibration and simulated draws as :func:`false_alarm_rates`, but each
    window is classified with ``flag_alphas`` (e.g. (0.3, 0.0228): a "slight" level that a
    calibrated healthy window reaches 30% of the time per channel). Tests: any channel at
    its loosest flag or above, and each channel alone. A real rate far from the simulated
    one means the tuned alphabet's weak flags are miscalibrated on real data.
    """
    cache = {} if cache is None else cache
    real, sim = window_features(windows, base, draws, rng, has_latency, cache)
    n_bin, r_bin = bins(windows)
    levels = {"real": np.zeros((len(windows), 2), int), "sim": np.zeros((len(windows) * draws, 2), int)}
    for i in range(len(windows)):
        cal = cache[(int(n_bin[i]), float(r_bin[i]))]
        tel = replace(cal.telemetry, flag_alphas=tuple(flag_alphas))
        s = obs.classify(tel, cal.share, int(real.errors[i]), float(real.shift[i]))
        levels["real"][i] = divmod(s, tel.n_levels)
        for j in range(i * draws, (i + 1) * draws):
            s = obs.classify(tel, cal.share, int(sim.errors[j]), float(sim.shift[j]))
            levels["sim"][j] = divmod(s, tel.n_levels)
    # Without latency data the shift is a constant 0, which a loose latency cut-off at or
    # below 0 (alpha >= 0.5) would always "flag": count the error channel only then.
    tests = {"any channel at loosest flag": (lambda L: (L > 0).any(axis=1)) if has_latency else (lambda L: L[:, 0] > 0),
             "error at loosest flag": lambda L: L[:, 0] > 0,
             "latency at loosest flag": lambda L: L[:, 1] > 0}
    incident = windows.incident.to_numpy(bool)
    rows = []
    for kind, mask in (("healthy", ~incident), ("incident", incident)):
        if not mask.any():
            continue
        sim_mask = np.repeat(mask, draws)
        for name, fires in tests.items():
            if name.startswith("latency") and not has_latency:
                continue
            fired = fires(levels["real"])[mask]
            r, r_se = _rate(fired)
            s, s_se = _rate(fires(levels["sim"])[sim_mask])
            rows.append(_with_bootstrap(
                {"window_kind": kind, "family": "SARSOP tuned alphabet", "setting": f"flag_alphas={flag_alphas}",
                 "is_default": False, "test": name, "n_windows": int(mask.sum()),
                 "real_rate": r, "real_se": r_se, "sim_rate": s, "sim_se": s_se,
                 "ratio": r / s if s > 0 else (np.inf if r > 0 else np.nan)}, fired))
    return pd.DataFrame(rows)
