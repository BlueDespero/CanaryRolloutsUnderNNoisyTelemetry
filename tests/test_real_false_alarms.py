from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from canary import real_windows as rw
from canary.experiment import GRID, configurations, defaults
from canary.models import canary as cm
from canary.models import observation as obs
from canary.static_policies import ArgoStatic, CodeDeployAlarm, FlaggerStatic, SloBurnRate

# The main scenario's monitoring (scripts/run_iter2.py MAIN, drift 0.05 of decision D34).
BASE = cm.CanaryParams(prior=cm.split_prior(0.15, 0.3),
                       telemetry=replace(obs.TelemetryParams(), latency_drift=0.05, error_rate_cv=0.5))


def frame(n: int, errors: int = 0, shift: float = 0.0, rate: float = 1e-3, incident: bool = False) -> pd.DataFrame:
    return pd.DataFrame({"time": [0], "requests": [n], "errors": [errors], "latency_shift": [shift],
                         "baseline_rate": [rate], "incident": [incident]})


def test_wikimedia_window_conversion():
    week = pd.DataFrame({
        "req_canary": [1000.4, 2000.0, 500.0, np.nan],
        "req_main": [1e5, 2e5, 1e5, 1e5],
        "err5_canary": [2.6, 0.0, 1.0, 0.0],
        "err5_main": [10.0, 40.0, 50.0, 1.0],
        "lat_sum_canary": [220_000.0, 300_000.0, 100_000.0, 1.0],
        "lat_cnt_canary": [1000.0, 2000.0, 500.0, 1.0],
        "lat_sum_main": [2e7, 3e7, 2e7, 1.0],
        "lat_cnt_main": [1e5, 2e5, 1e5, 1.0],
    }, index=[0, 300, 600, 900])
    w = rw.wikimedia_windows(week)
    assert list(w.time) == [0, 300, 600]  # the row with a missing value is dropped
    assert list(w.requests) == [1000, 2000, 500]
    assert list(w.errors) == [3, 0, 1]
    # canary mean 220 ms vs main 200 ms; 150 vs 150; 200 vs 200
    assert w.latency_shift.to_numpy() == pytest.approx([np.log(220 / 200), 0.0, 0.0])
    assert w.baseline_rate.to_numpy() == pytest.approx([1e-4, 2e-4, 5e-4])  # main's 5xx rate
    assert list(w.incident) == [False, False, True]  # main rate in its top 5%
    t = rw.to_telemetry(w.iloc[0])
    assert (t.requests, t.errors) == (1000, 3) and t.latency_ratio == pytest.approx(1.1)


def test_nasa_baseline_is_trailing_and_excludes_the_window():
    minutes = pd.date_range("1995-07-01", periods=2 * 24 * 60, freq="min")
    errors = np.zeros(len(minutes), int)
    errors[-1] = 5  # only the very last minute has errors
    m = pd.DataFrame({"minute": minutes.strftime("%d/%b/%Y:%H:%M"), "requests": 10, "errors_5xx": errors})
    w = rw.nasa_windows(m, trailing_hours=24)
    assert len(w) == 24 * 12  # the first day has no full history
    assert (w.requests == 50).all() and (w.latency_shift == 0).all()
    assert w.errors.iloc[-1] == 5
    assert w.baseline_rate.iloc[-1] == rw.RATE_FLOOR  # the window's own errors are not its baseline


def test_simulated_any_flag_rate_is_about_two_alphas():
    """A calibrated healthy window is flagged about 1 - (1 - alpha)^2 = 4.5% of the time.

    Latency is flagged with probability alpha exactly; errors with at most alpha, since
    the error threshold is an integer count.
    """
    n, rate, draws = 20_000, 1e-3, 40
    windows = pd.concat([frame(n, rate=rate)] * 500, ignore_index=True)
    real, sim = rw.window_features(windows, BASE, draws, np.random.default_rng(3003))
    tel = rw.calibrate(BASE, n, rate).telemetry
    errors, latency = obs.channel_probabilities(tel, BASE.stages[0])
    alpha = tel.alpha
    expected = 1 - errors[0, 0] * latency[0, 0]
    assert latency[0, 0] == pytest.approx(1 - alpha)
    assert alpha < expected <= 1 - (1 - alpha) ** 2 + 1e-12
    got = (sim.symbol != 0).mean()
    assert got == pytest.approx(expected, abs=4 * np.sqrt(expected * (1 - expected) / len(sim.symbol)))
    assert 0.03 < got < 0.05


def test_incident_windows_are_excluded_from_the_healthy_rate():
    quiet = pd.concat([frame(10_000)] * 38, ignore_index=True)
    loud = pd.concat([frame(10_000, errors=900, shift=1.0, incident=True)] * 2, ignore_index=True)
    rates = rw.false_alarm_rates(pd.concat([quiet, loud], ignore_index=True), BASE, 5,
                                 np.random.default_rng(0))
    anyflag = rates[rates.test == "any flag"].set_index("window_kind")
    assert anyflag.loc["healthy", "n_windows"] == 38 and anyflag.loc["healthy", "real_rate"] == 0
    assert anyflag.loc["incident", "n_windows"] == 2 and anyflag.loc["incident", "real_rate"] == 1


def test_mark_incidents_takes_the_top_five_percent():
    b = np.arange(100.0)
    assert rw.mark_incidents(b).sum() == 5
    assert list(rw.mark_incidents(np.r_[np.zeros(98), 1.0, 2.0])) == [False] * 98 + [True, True]


def test_gate_copies_match_passes_check():
    """The vectorised gate tests agree with each policy's own passes_check / act."""
    rng = np.random.default_rng(1)
    req = rng.integers(1, 100_000, 400)
    err = np.minimum(rng.binomial(req, rng.choice([1e-4, 1e-3, 5e-3, 0.02, 0.1], 400)), req)
    shift = rng.normal(0, 0.5, 400)
    f = rw.Features(req.astype(float), err.astype(float), shift, np.zeros(400, int), np.zeros(400))
    windows = [obs.Telemetry(int(r), int(e), float(x)) for r, e, x in zip(req, err, shift)]
    static = (FlaggerStatic, ArgoStatic, CodeDeployAlarm, SloBurnRate)
    policies = [p for fam in GRID.values() for _, p in configurations(fam)] + defaults()
    checked = 0
    for p in policies:
        if not isinstance(p, static):
            continue
        _, tests = rw.gate_tests(p)
        fails = np.array([not p.passes_check(w) for w in windows])
        key = "burn>=hold" if isinstance(p, SloBurnRate) else "window fails"
        assert (tests[key](f) == fails).all(), p.name
        if isinstance(p, SloBurnRate):
            p.reset(None)
            rollback = []
            for w in windows:
                p.see_telemetry(w)
                rollback.append(p.act(0) == cm.ROLLBACK)
            assert (tests["burn>=rollback"](f) == np.array(rollback)).all(), p.name
        checked += 1
    assert checked > 100


def test_symbol_rules_fire_on_the_expected_symbols():
    f = rw.Features(np.ones(9), np.zeros(9), np.zeros(9), np.arange(9), np.zeros(9))
    by_key = {(t.family, t.setting, t.test): t for t in rw.window_tests()}
    anyflag = np.arange(9) != 0
    both = (np.arange(9) // 3 > 0) & (np.arange(9) % 3 > 0)
    assert (by_key["B1 flagger", "any (k, N)", "window fails"].fires(f) == anyflag).all()
    assert (by_key["Kayenta score", "fail<75.0", "score<fail (rollback)"].fires(f) == anyflag).all()
    assert (by_key["Kayenta score", "fail<25.0", "score<fail (rollback)"].fires(f) == both).all()
    assert by_key["Kayenta score", "fail<75.0", "score<fail (rollback)"].is_default
    assert by_key["Flagger static", "success>=0.99, latency<=1.5x (any threshold)", "window fails"].is_default


def test_calibration_scales_bad_error_rates_with_the_baseline():
    # Decision D39: regression and critical keep their ratio to healthy (3x, 50x).
    base = cm.CanaryParams()
    cal = rw.calibrate(base, 50_000, 2e-5)
    p = cal.telemetry.error_rate
    assert p[0] == p[3] == pytest.approx(2e-5)
    assert p[1] / p[0] == pytest.approx(base.telemetry.error_rate[1] / base.telemetry.error_rate[0])
    assert p[2] / p[0] == pytest.approx(base.telemetry.error_rate[2] / base.telemetry.error_rate[0])
    assert cal.telemetry.n_requests(cal.share) == 50_000


def test_tuned_alphabet_loosest_flag_fires_at_its_alpha_in_simulation():
    # A healthy calibrated window reaches a latency cut-off at alpha = 0.3 about 30% of the time.
    windows = pd.concat([frame(50_000, errors=2, shift=0.0, rate=4e-5)] * 30, ignore_index=True)
    out = rw.alphabet_rates(windows, BASE, (0.3, 0.0228), draws=400, rng=np.random.default_rng(1))
    lat = out[(out.window_kind == "healthy") & (out.test == "latency at loosest flag")].iloc[0]
    assert lat.sim_rate == pytest.approx(0.3, abs=0.02)
    assert lat.real_rate == 0.0  # the real windows have no latency shift at all


def test_alphabet_rates_ignore_latency_without_latency_data():
    # alpha 0.5 puts the latency cut-off at exactly 0, the constant shift of error-only sources.
    windows = pd.concat([frame(50_000, errors=0, shift=0.0, rate=4e-5)] * 20, ignore_index=True)
    out = rw.alphabet_rates(windows, BASE, (0.5, 0.0228), draws=50, rng=np.random.default_rng(2), has_latency=False)
    any_row = out[(out.window_kind == "healthy") & (out.test == "any channel at loosest flag")].iloc[0]
    assert any_row.real_rate == 0.0 and any_row.sim_rate < 0.6


def test_block_bootstrap_widens_the_interval_for_runs_of_alarms():
    from canary.real_windows import block_bootstrap_means
    rng = np.random.default_rng(0)
    n = 2400
    iid = rng.random(n) < 0.2
    sticky = np.zeros(n, bool)  # a persistent on/off chain: alarms come in long runs
    for i in range(1, n):
        flip = rng.random() < (0.02 if sticky[i - 1] else 0.005)
        sticky[i] = sticky[i - 1] != flip
    binomial = lambda x: np.sqrt(x.mean() * (1 - x.mean()) / n)  # noqa: E731
    se_iid, se_sticky = block_bootstrap_means(iid).std(), block_bootstrap_means(sticky).std()
    assert abs(se_iid - binomial(iid)) < 0.3 * binomial(iid)  # independent windows: about binomial
    assert se_sticky > 2 * binomial(sticky)  # correlated windows: much wider


def test_block_bootstrap_of_too_few_windows_is_the_plain_rate():
    from canary.real_windows import block_bootstrap_means
    x = np.array([True, False, True])
    assert np.allclose(block_bootstrap_means(x), 2 / 3)
