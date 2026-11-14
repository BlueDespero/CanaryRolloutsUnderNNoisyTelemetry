from dataclasses import replace

import numpy as np
import pytest

from canary.experiment import reachable_belief
from canary.models import canary as cm


def test_split_prior_keeps_the_default_iteration_1_prior():
    assert np.allclose(cm.split_prior(0.15), cm.CanaryParams().prior)


def test_split_prior_puts_silent_share_on_the_silent_state():
    healthy, reg, crit, silent = cm.split_prior(0.2, silent_share=0.25)
    assert np.isclose(healthy + reg + crit + silent, 1.0)
    assert np.isclose(silent, 0.05) and np.isclose(reg / crit, 0.11 / 0.04)


def test_reachable_belief_keeps_the_prior_silent_to_healthy_ratio():
    params = replace(cm.CanaryParams(), prior=cm.split_prior(0.15, 0.3))
    b = reachable_belief(params, 0, (1.0, 0.0, 0.0))
    healthy = b[cm.state_index(params, 0, 0)]
    silent = b[cm.state_index(params, 3, 0)]
    assert np.isclose(silent / healthy, params.prior[3] / params.prior[0])


def test_reachable_belief_refuses_a_visible_silent_state():
    base = cm.CanaryParams()
    tel = replace(base.telemetry, error_rate=(0.001, 0.003, 0.05, 0.0012))
    params = replace(base, telemetry=tel, prior=cm.split_prior(0.15, 0.3))
    with pytest.raises(ValueError, match="silent"):
        reachable_belief(params, 0, (1.0, 0.0, 0.0))


def test_every_grid_configuration_is_named_after_its_family():
    from canary.experiment import GRID, configurations, family

    for name, fam in GRID.items():
        configs = list(configurations(fam))
        assert configs
        assert all(family(pol.name) == name for _, pol in configs)
