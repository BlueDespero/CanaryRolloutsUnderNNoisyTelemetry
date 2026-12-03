"""Replay a policy over a sequence of real telemetry windows at a fixed stage (iteration 5, T2/T3).

Pre-registered in ``docs/plans/iteration-5-preregistration.md`` section 5. A policy
watches a real canary window by window; the stage is held fixed (a real stand-in canary
does not move through our stages), so every action except rollback means "keep
watching", and the policy is told it held (its belief stays at that stage). The first
rollback is the alarm.

Each window is judged with monitoring calibrated to it, as in the real false-alarm check
(:mod:`canary.real_windows`, decision D39): the stage serves the window's request count,
the healthy and silent error rates are the window's baseline (the control's rate), and the
regression and critical rates keep their ratio to healthy. Request counts and baselines
are rounded on the same log grids (:func:`real_windows.bins`) so models can be cached.
Belief-tracking policies (SARSOP, B7) and SPRT read evidence through ``self.model``, so
each window's calibrated model is put there before the window's observation. The window
gates (Flagger, Argo, CodeDeploy, SLO burn rate) judge the raw telemetry, as in production.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from canary import real_windows as rw
from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import (
    AlphaVectorPolicy,
    CusumPolicy,
    Policy,
    SprtPolicy,
    _BeliefTracking,
    p_bad,
)
from canary.rawfilter import _RawMixin, _RawRatioMixin


class Replayer:
    """Calibrated models per (request bin, baseline bin) for one scenario and alphabet."""

    def __init__(self, params: cm.CanaryParams, stage: int):
        self.params, self.stage = params, stage
        self.share = params.stages[stage]
        self._cache: dict[tuple[int, float], tuple[cm.CanaryParams, object]] = {}

    def calibrated(self, n: int, rate: float) -> tuple[cm.CanaryParams, object]:
        """Params and model whose fixed stage serves ``n`` requests at healthy rate ``rate``."""
        key = (int(n), float(rate))
        if key not in self._cache:
            tel = rw.calibrated_telemetry(self.params.telemetry, self.share, n, rate)
            params = replace(self.params, telemetry=tel)
            self._cache[key] = (params, self.build_model(params))
        return self._cache[key]

    def build_model(self, params: cm.CanaryParams):
        """The POMDP a belief policy filters with; subclasses swap in another model (e.g. D61's offset model)."""
        return cm.canary_pomdp(params)

    def symbol(self, params: cm.CanaryParams, errors: int, latency_shift: float) -> int:
        """The observation symbol of one window; subclasses may map it (e.g. D71's latency-only view)."""
        return obs.classify(params.telemetry, self.share, errors, latency_shift)

    def start_belief(self, params: cm.CanaryParams) -> np.ndarray:
        """A belief policy's belief before the first window: the prior at the fixed stage."""
        return cm.belief(params, self.stage, params.prior)

    def run(self, policy: Policy, windows: pd.DataFrame) -> int | None:
        """Index of the window after which the policy first rolls back, or None.

        ``windows`` has the columns of :mod:`canary.real_windows` (requests, errors,
        latency_shift, baseline_rate). The policy decides before each window from the
        windows already seen; an alarm "after window i" means it rolled back once window i
        was observed (index -1: before any window).
        """
        n_bin, r_bin = rw.bins(windows)
        params0, model0 = self.calibrated(int(n_bin[0]), float(r_bin[0]))
        policy.reset(model0)
        if isinstance(policy, _BeliefTracking):
            policy.b = self.start_belief(params0)
        for i, w in enumerate(windows.itertuples(index=False)):
            a = policy.act(self.stage)
            if a == cm.ROLLBACK:
                return i - 1
            params, model = self.calibrated(int(n_bin[i]), float(r_bin[i]))
            if isinstance(policy, (_BeliefTracking, SprtPolicy)):
                policy.model = model
            if isinstance(policy, (_RawMixin, _RawRatioMixin)):  # D76: the raw-number filter needs the window's calibration
                policy.params = params
            o = self.symbol(params, int(w.errors), float(w.latency_shift))
            policy.see_telemetry(obs.Telemetry(int(w.requests), int(w.errors), float(w.latency_shift)))
            # The stage stays fixed. A belief policy is told it held (its health belief stays
            # at this stage). SPRT's "progress" starts a new test (sum back to 0) without the
            # stage change; CUSUM keeps its sum. The window gates and counters take their real
            # action, whose only effect is to reset their pass counters, as on a real stage change.
            if isinstance(policy, _BeliefTracking):
                a = cm.HOLD
            elif isinstance(policy, CusumPolicy):
                # CUSUM's sum carries over stage changes; only its bake count restarts.
                if a == cm.PROGRESS:
                    policy.seen = 0
                a = cm.HOLD
            elif isinstance(policy, SprtPolicy):
                if a == cm.PROGRESS:
                    policy.llr = 0.0
                a = cm.HOLD
            policy.observe(a, o)
        return len(windows) - 1 if policy.act(self.stage) == cm.ROLLBACK else None

    def trace(self, policy: _BeliefTracking, windows: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        """P(bad) and "the policy would roll back" before the first window and after each one (length n + 1).

        The belief policy is always told it held, as in :meth:`run`, and never stops, so
        one pass gives the alarm of every threshold on P(bad) (D76 item 3) and, for an
        alpha-vector policy, :meth:`run`'s alarm: the first True at position j means an
        alarm after window j - 1.
        """
        n_bin, r_bin = rw.bins(windows)
        params0, model0 = self.calibrated(int(n_bin[0]), float(r_bin[0]))
        policy.reset(model0)
        policy.b = self.start_belief(params0)
        alpha = isinstance(policy, AlphaVectorPolicy)
        pb, rb = [p_bad(policy.b)], [alpha and policy.act(self.stage) == cm.ROLLBACK]
        for i, w in enumerate(windows.itertuples(index=False)):
            params, model = self.calibrated(int(n_bin[i]), float(r_bin[i]))
            policy.model = model
            if isinstance(policy, (_RawMixin, _RawRatioMixin)):
                policy.params = params
            o = self.symbol(params, int(w.errors), float(w.latency_shift))
            policy.see_telemetry(obs.Telemetry(int(w.requests), int(w.errors), float(w.latency_shift)))
            policy.observe(cm.HOLD, o)
            pb.append(p_bad(policy.b))
            rb.append(alpha and policy.act(self.stage) == cm.ROLLBACK)
        return np.array(pb), np.array(rb, dtype=bool)


def first_true(flags: np.ndarray) -> int | None:
    """:meth:`Replayer.run`'s alarm index from a trace's flags: first True at j -> j - 1; None if never."""
    hit = np.flatnonzero(flags)
    return int(hit[0]) - 1 if len(hit) else None


def first_alarm_times(times: np.ndarray, index: int | None) -> float | None:
    """Unix time of the end of the window after which the alarm came (None: no alarm)."""
    if index is None:
        return None
    if index < 0:
        return float(times[0])
    return float(times[index]) + 300.0
