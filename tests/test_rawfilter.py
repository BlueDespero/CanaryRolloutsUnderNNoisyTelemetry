"""D76 item 1: the raw-number filter and the replayer's trace."""

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from canary import belief as bayes
from canary import rawfilter as rf
from canary import replay
from canary import simulate as sim
from canary.models import canary as cm
from canary.models import observation as obs
from canary.models import onset as on
from canary.policies import AlphaVectorPolicy, BeliefThreshold, p_bad
from canary.solvers.qmdp import qmdp

P = replace(cm.CanaryParams(), prior=cm.split_prior(0.05, 0.3),
            telemetry=replace(obs.TelemetryParams(), latency_drift=0.03, error_rate_cv=0.5))
STAGE = 2


def windows(errors, shift, n=3000, rate=0.001):
    k = np.asarray(errors)
    return pd.DataFrame({"time": np.arange(len(k)) * 300, "requests": n, "errors": k,
                         "latency_shift": np.broadcast_to(np.asarray(shift, float), k.shape),
                         "baseline_rate": rate})


def test_update_with_symbol_likelihoods_is_the_symbol_filter():
    m = on.onset_pomdp(P, 0.01)
    b = m.b0.copy()
    for a, o in [(cm.PROGRESS, 0), (cm.HOLD, 4), (cm.PROGRESS, 1)]:
        with np.errstate(divide="ignore"):
            got = rf.update(m, b, a, np.log(m.O[a, :, o]))
        want = bayes.update(m, b, a, o)
        np.testing.assert_allclose(got, want, atol=1e-12)
        b = want


def test_error_likelihood_is_a_distribution():
    tel = replace(P.telemetry, requests_per_window=2000)
    share = 1.0
    ks = np.arange(0, 2000)
    total = np.exp([rf.log_likelihood(tel, share, int(k), 0.0, ("errors",))[:, 0] for k in ks]).sum(axis=0)
    np.testing.assert_allclose(total, 1.0, atol=1e-6)


def test_offsets_shift_the_latency_mean():
    tel = P.telemetry
    ll = rf.log_likelihood(tel, 0.1, 3, np.log(1.05), ("latency",), offsets=(0.0, 0.05))
    assert ll[0, 1] > ll[0, 0]  # healthy with a +5% offset explains a +5% window best
    assert ll[0, 1] == pytest.approx(ll[1, 0])  # same mean as the +5% regression without offset


def test_trace_reproduces_run_and_raw_filter_reacts():
    model = cm.canary_pomdp(P)
    alphas = qmdp(model)
    r = replay.Replayer(P, STAGE)
    # A critical failure from window 3. (After many calm windows the static model cannot
    # recover a bad belief: the D68 diagnostic that motivated the onset model.)
    w = windows([3] * 3 + [150] * 10, [0.0] * 3 + [0.7] * 10)
    for pol in (AlphaVectorPolicy(alphas), rf.RawAlphaPolicy(alphas, view="full")):
        pb, rb = r.trace(pol, w)
        assert replay.first_true(rb) == r.run(pol, w)
        assert pb[-1] > 0.99 and pb[2] < 0.5
    pb, _ = r.trace(BeliefThreshold(theta=0.5), w)
    assert len(pb) == len(w) + 1


def test_raw_policy_runs_in_the_simulator():
    model = cm.canary_pomdp(P)
    pol = rf.RawBeliefThreshold(theta=0.5, params=P, view="full")  # QMDP over-holds: too slow here
    eps = sim.run(model, P, pol, 20, 7)
    assert len(eps) == 20 * len(cm.HEALTH)
    assert 0.0 <= p_bad(pol.b) <= 1.0
