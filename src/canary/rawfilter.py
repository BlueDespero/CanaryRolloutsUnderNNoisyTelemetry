"""Belief updates from a window's raw numbers instead of its symbol (decision D76, item 1; post hoc).

The symbol filter (:mod:`canary.belief`) updates with P(symbol | state): each window is
first reduced to one of 10-17 symbols. Here the belief is updated with the density of the
window's actual numbers under the same model (:mod:`canary.models.observation`), with no
new parameters:

* **latency:** the mean log-latency shift x is Normal(delta_h + ln(1 + offset_k), se^2),
  se = ``latency_se(n)``; the check variant (``tail="t3"``) uses a Student-t with 3
  degrees of freedom and the same scale, for outlier-prone real series;
* **errors:** P(K = k) for the over-dispersed Binomial, integrated over the per-window
  rate variation on the same grid as the symbol model.

Signals not in ``channels`` are left out (a test's evidence view, D71). The prediction
step uses the model's transitions, so an onset hazard (D69) applies as in the symbol
filter. A policy then acts on this belief with SARSOP's alpha vectors, which were solved
for the symbol model: the plan is not re-optimised for raw numbers.

Unlike the symbol model, whose observation table has a floor, the raw update has none: one
window far in a Normal tail can drive a state's probability to exactly zero, and it never
recovers. This is the model's own likelihood (no new parameters, as pre-registered), and it
is one reason the raw filter is over-confident on real data (results/iter5r_findings.md §11).

State layout: health-major, ``(health * K + k) * C + stage`` with K offsets (K = 1 for the
28-state models, as :func:`canary.models.canary.state_index`; K = 2 for D61's offset model).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import stats
from scipy.special import logsumexp

from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import (
    AlphaVectorPolicy,
    BeliefThreshold,
    CusumPolicy,
    SprtPolicy,
    terminal_index,
)

CHANNELS = {"full": ("errors", "latency"), "latency": ("latency",), "error": ("errors",)}
_LOG_ZW = np.log(obs._Z_W)


def log_likelihood(tel: obs.TelemetryParams, share: float, errors: int, shift: float,
                   channels=("errors", "latency"), offsets=(0.0,), tail: str = "normal") -> np.ndarray:
    """log density of one window's numbers for each (health, offset), shape (health, len(offsets))."""
    if not (np.isfinite(errors) and np.isfinite(shift)):
        raise ValueError(f"window numbers must be finite, got errors={errors}, shift={shift}")
    n = tel.n_requests(share)
    ll = np.zeros((len(cm.HEALTH), len(offsets)))
    if "errors" in channels:
        p = np.asarray(tel.error_rate, float)
        s = tel.error_rate_cv
        if s == 0:
            lp = stats.binom.logpmf(errors, n, p)
        else:
            rates = np.clip(p[:, None] * np.exp(-s**2 / 2 + s * obs._Z), 1e-300, 1.0)
            lp = logsumexp(stats.binom.logpmf(errors, n, rates) + _LOG_ZW, axis=1)
        ll += lp[:, None]
    if "latency" in channels:
        se = tel.latency_se(n)
        mu = tel.delta[:, None] + np.log1p(np.asarray(offsets, float))[None, :]
        if tail == "normal":
            ll += stats.norm.logpdf(shift, mu, se)
        elif tail == "t3":
            ll += stats.t.logpdf(shift, 3, loc=mu, scale=se)
        else:
            raise ValueError(f"unknown tail {tail!r}")
    return ll


def state_log_likelihood(params: cm.CanaryParams, tel_obs: obs.Telemetry, live_stages, channels, offsets,
                         tail: str) -> np.ndarray:
    """log density for every state; terminal stages (and stages not listed) get -inf."""
    C, K = cm.n_stages(params), len(offsets)
    out = np.full(len(cm.HEALTH) * K * C, -np.inf)
    for c in live_stages:
        ll = log_likelihood(params.telemetry, params.stages[c], tel_obs.errors, tel_obs.latency_shift,
                            channels, offsets, tail)
        for h in range(len(cm.HEALTH)):
            for k in range(K):
                out[(h * K + k) * C + c] = ll[h, k]
    return out


def update(model, b: np.ndarray, action: int, log_lik: np.ndarray) -> np.ndarray:
    """Predict through ``model.T[action]``, weight by exp(log_lik), normalise (AFDM eq. 19.7, densities for O)."""
    pred = b @ model.T[action]
    with np.errstate(divide="ignore"):
        w = np.log(pred) + log_lik
    top = w.max()
    if not np.isfinite(top):  # no state can produce these numbers: keep the prediction
        return pred / pred.sum()
    post = np.exp(w - top)
    return post / post.sum()


class _RawMixin:
    """Swaps the symbol update for the raw-number update whenever raw telemetry was seen."""

    def reset(self, model) -> None:
        super().reset(model)
        self.tel = None

    def see_telemetry(self, telemetry) -> None:
        self.tel = telemetry

    def observe(self, action: int, observation: int) -> None:
        if self.tel is None or observation == terminal_index(self.model):
            super().observe(action, observation)
        else:
            C, K = cm.n_stages(self.params), len(self.offsets)
            pred = self.b @ self.model.T[action]
            live = [c for c in range(len(self.params.stages))
                    if pred.reshape(len(cm.HEALTH) * K, C)[:, c].sum() > 0]
            ll = state_log_likelihood(self.params, self.tel, live, CHANNELS[self.view], self.offsets, self.tail)
            self.b = update(self.model, self.b, action, ll)
        self.tel = None


@dataclass
class RawAlphaPolicy(_RawMixin, AlphaVectorPolicy):
    """SARSOP's alpha vectors acting on the raw-number belief."""

    params: cm.CanaryParams | None = None  # the replayer sets each window's calibrated params
    view: str = "full"
    offsets: tuple = field(default=(0.0,))
    tail: str = "normal"


@dataclass
class RawBeliefThreshold(_RawMixin, BeliefThreshold):
    """B7's rule on the raw-number belief (item 3's dial)."""

    params: cm.CanaryParams | None = None
    view: str = "full"
    offsets: tuple = field(default=(0.0,))
    tail: str = "normal"


class _RawRatioMixin:
    """SPRT/CUSUM evidence from a window's raw numbers instead of its symbol (decision D81, item 4).

    The window's log likelihood ratio is log p(errors, shift | bad) - log p(errors, shift | healthy),
    with "bad" the prior mix of regression and critical as in :class:`~canary.policies.SprtPolicy`,
    and the densities of :func:`log_likelihood` (no floor). The error part depends only on the
    integer count, so it is cached per (stage, count, calibration). Without raw telemetry (the terminal
    symbol) the symbol rule's behaviour is kept.
    """

    def reset(self, model) -> None:
        super().reset(model)
        self.tel = None
        if not hasattr(self, "_err_cache"):
            self._err_cache = {}

    def see_telemetry(self, telemetry) -> None:
        self.tel = telemetry

    def _error_ll(self, stage: int, errors: int) -> np.ndarray:
        tel = self.params.telemetry
        # the key includes the calibration, so a replay that changes params per window stays correct
        key = (stage, int(errors), tel.requests_per_window, tuple(tel.error_rate), tel.error_rate_cv)
        if key not in self._err_cache:
            self._err_cache[key] = log_likelihood(tel, self.params.stages[stage], int(errors), 0.0,
                                                  channels=("errors",))[:, 0]
        return self._err_cache[key]

    def log_ratio(self, action: int, observation: int) -> float:
        if self.tel is None:
            return super().log_ratio(action, observation)
        tel, t = self.params.telemetry, self.tel
        self.tel = None
        se = tel.latency_se(tel.n_requests(self.params.stages[self.stage]))
        ll = self._error_ll(self.stage, t.errors) + stats.norm.logpdf(t.latency_shift, tel.delta, se)
        bad = [cm.HEALTH.index("regression"), cm.HEALTH.index("critical")]
        with np.errstate(divide="ignore"):
            lw = np.log(self.bad_weights)
        return float(logsumexp(ll[bad] + lw) - ll[cm.HEALTH.index("healthy")])


@dataclass
class RawSprt(_RawRatioMixin, SprtPolicy):
    """B6 on raw numbers (D81 item 4)."""

    params: cm.CanaryParams | None = None


@dataclass
class RawCusum(_RawRatioMixin, CusumPolicy):
    """B8 on raw numbers (D81 item 4)."""

    params: cm.CanaryParams | None = None
