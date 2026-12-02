"""Raw-number SPRT and CUSUM (decision D81, item 4)."""

import numpy as np

from canary import simulate as sim
from canary.models import canary as cm
from canary.models import observation as obs
from canary.rawfilter import RawCusum, RawSprt, log_likelihood


def _params():
    tel = obs.TelemetryParams(latency_drift=0.0344, error_rate_cv=0.46)
    return cm.CanaryParams(telemetry=tel, prior=cm.split_prior(0.05, 0.3))


def _ratio(pol, params, model, stage, errors, shift):
    pol.reset(model)
    pol.stage = stage
    pol.see_telemetry(obs.Telemetry(params.telemetry.n_requests(params.stages[stage]), errors, shift))
    return pol.log_ratio(0, 0)


def test_ratio_matches_the_mixture_of_densities():
    params = _params()
    model = cm.canary_pomdp(params)
    pol = RawSprt(params=params)
    r = _ratio(pol, params, model, 3, 12, 0.03)
    ll = log_likelihood(params.telemetry, params.stages[3], 12, 0.03)[:, 0]
    w = pol.bad_weights
    want = np.log(w[0] * np.exp(ll[1]) + w[1] * np.exp(ll[2])) - ll[0]
    assert np.isclose(r, want)


def test_ratio_signs():
    params = _params()
    model = cm.canary_pomdp(params)
    pol = RawSprt(params=params)
    n = params.telemetry.n_requests(params.stages[4])
    assert _ratio(pol, params, model, 4, round(0.001 * n), 0.0) < 0  # looks healthy
    assert _ratio(pol, params, model, 4, round(0.05 * n), 0.69) > 5  # looks critical


def test_raw_rules_run_and_catch_critical_bugs():
    params = _params()
    model = cm.canary_pomdp(params)
    for pol in (RawSprt(alpha=0.001, beta=0.8, params=params), RawCusum(h=5.0, params=params)):
        eps = sim.run(model, params, pol, 60, 7)
        crit = [e for e in eps if e.health == cm.HEALTH.index("critical")]
        assert all(e.outcome == "rollback" for e in crit)
        healthy = [e for e in eps if e.health == 0]
        assert np.mean([e.outcome == "complete" for e in healthy]) > 0.9
