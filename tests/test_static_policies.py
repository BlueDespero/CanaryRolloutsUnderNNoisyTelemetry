import pytest

from canary import simulate as sim
from canary.models import canary as cm
from canary.models.observation import Telemetry
from canary.static_policies import (
    ArgoStatic,
    CodeDeployAlarm,
    FlaggerStatic,
    KayentaScore,
    SloBurnRate,
)

P = cm.CanaryParams()
M = cm.canary_pomdp(P)
QUIET = Telemetry(requests=1000, errors=1, latency_shift=0.0)      # 0.1% errors
LOUD = Telemetry(requests=1000, errors=60, latency_shift=0.7)      # 6% errors, +100% latency


def step(pol, action, w):
    pol.see_telemetry(w)
    pol.observe(action, 0)


def test_flagger_progresses_on_pass_and_rolls_back_at_threshold():
    pol = FlaggerStatic(threshold=2)
    pol.reset(M)
    assert pol.act(0) == cm.HOLD          # no window yet
    step(pol, cm.HOLD, QUIET)
    assert pol.act(0) == cm.PROGRESS
    step(pol, cm.PROGRESS, LOUD)          # first window at the new stage fails
    assert pol.act(1) == cm.HOLD
    step(pol, cm.HOLD, LOUD)
    assert pol.act(1) == cm.ROLLBACK


def test_argo_rolls_back_only_after_exceeding_failure_limit():
    pol = ArgoStatic(failure_limit=1)
    pol.reset(M)
    step(pol, cm.HOLD, LOUD)
    assert pol.act(0) == cm.HOLD
    step(pol, cm.HOLD, LOUD)
    assert pol.act(0) == cm.ROLLBACK


def test_codedeploy_bakes_then_progresses_and_any_alarm_rolls_back():
    pol = CodeDeployAlarm(bake_windows=2)
    pol.reset(M)
    step(pol, cm.HOLD, QUIET)
    assert pol.act(0) == cm.HOLD
    step(pol, cm.HOLD, QUIET)
    assert pol.act(0) == cm.PROGRESS
    step(pol, cm.PROGRESS, LOUD)
    assert pol.act(1) == cm.ROLLBACK


@pytest.mark.parametrize("errors, expected", [(1, cm.PROGRESS), (8, cm.HOLD), (20, cm.ROLLBACK)])
def test_slo_burn_rate_thresholds(errors, expected):
    pol = SloBurnRate()  # SLO 99.9%: burn = error rate / 0.001
    pol.reset(M)
    step(pol, cm.HOLD, Telemetry(1000, errors, 0.0))
    assert pol.act(0) == expected


def test_kayenta_fails_when_one_of_two_metrics_is_high():
    pol = KayentaScore()
    pol.reset(M)
    pol.observe(cm.HOLD, 0)               # both metrics normal -> score 100
    assert pol.act(0) == cm.PROGRESS
    pol.observe(cm.HOLD, 3)               # errors elevated -> score 50 < 75
    assert pol.act(0) == cm.ROLLBACK


@pytest.mark.parametrize("pol", [FlaggerStatic(), CodeDeployAlarm(), SloBurnRate(), KayentaScore()])
def test_gates_ship_healthy_and_stop_critical_releases_in_simulation(pol):
    eps = sim.run(M, P, pol, n=50, seed=5)
    s = sim.summarise(eps, P.prior)
    assert s["escape_rate_critical"] == 0.0
    assert s["healthy_complete_rate"] > 0.5
    assert s["healthy_truncated_rate"] == 0.0


def test_argo_example_threshold_lets_a_5_percent_error_critical_through():
    # Argo's documented example successCondition (>= 95%) sits at the critical
    # release's 5% error rate, so about half its windows pass. This is a real
    # property of that default, which the comparison reports, not a bug.
    s = sim.summarise(sim.run(M, P, ArgoStatic(), n=200, seed=5), P.prior)
    assert s["escape_rate_critical"] > 0.1


def test_static_gates_refuse_to_run_without_raw_telemetry():
    with pytest.raises(ValueError, match="raw telemetry"):
        sim.run(M, P, FlaggerStatic(), n=1, seed=0, observations="model")
