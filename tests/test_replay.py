"""Replay at a fixed stage: a policy must alarm on an obvious failure and stay quiet on calm windows."""

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from canary import replay
from canary.models import canary as cm
from canary.policies import BeliefThreshold, SprtPolicy
from canary.static_policies import FlaggerStatic

P = replace(cm.CanaryParams(), prior=cm.split_prior(0.05, 0.3))
STAGE = 2  # 10%


def windows(errors, n=3000, shift=0.0, rate=0.001):
    k = np.asarray(errors)
    shift = np.broadcast_to(np.asarray(shift, float), k.shape)
    return pd.DataFrame({"time": np.arange(len(k)) * 300, "requests": n, "errors": k,
                         "latency_shift": shift, "baseline_rate": rate, "incident": False})


@pytest.mark.parametrize("policy", [SprtPolicy(alpha=0.01, beta=0.2), BeliefThreshold(theta=0.9),
                                    FlaggerStatic(min_success=0.99, threshold=2)])
def test_alarms_on_a_critical_failure_and_not_on_calm_windows(policy):
    r = replay.Replayer(P, STAGE)
    calm = windows([3] * 30)  # 3 errors in 3,000 requests = the 0.1% baseline
    assert r.run(policy, calm) is None
    # A critical bug as the model knows it (5% errors, twice the latency), present from the
    # first window: health is static within a rollout, as in the model.
    broken = windows([150] * 10, shift=np.log(2))
    first = r.run(policy, broken)
    assert first is not None and first <= 2


def test_a_failure_starting_late_is_slow_for_a_static_health_belief():
    # The model assumes health never changes during a rollout: after ten calm windows the
    # belief rules a bug out almost completely, so a failure that starts later takes about as
    # many windows to show (iteration 5 finding; the IBM replay reports both start points).
    r = replay.Replayer(P, STAGE)
    late = windows([3] * 10 + [150] * 20, shift=[0.0] * 10 + [np.log(2)] * 20)
    first = r.run(BeliefThreshold(theta=0.9), late)
    assert first is not None and first >= 15
    assert r.run(SprtPolicy(alpha=0.01, beta=0.2), late) <= 13  # SPRT restarts its sum after "progress"


def test_the_belief_stays_at_the_fixed_stage():
    r = replay.Replayer(P, STAGE)
    pol = BeliefThreshold(theta=0.99)
    r.run(pol, windows([3] * 5))
    C = cm.n_stages(P)
    on_stage = [h * C + STAGE for h in range(4)]
    assert pol.b[on_stage].sum() == pytest.approx(1.0)


def test_alarm_time_is_the_end_of_the_window_seen():
    t = np.array([0.0, 300.0, 600.0])
    assert replay.first_alarm_times(t, 1) == 600.0
    assert replay.first_alarm_times(t, -1) == 0.0
    assert replay.first_alarm_times(t, None) is None
