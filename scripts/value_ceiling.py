"""Decision D57: how much of the attainable value each policy captures, and how much evidence each alphabet keeps.

Three reference values for each iteration 5 main scenario, computed exactly by dynamic
programming on the stage chain (health is fixed within a rollout, so with the health
known or unknowable the problem is an MDP over stages):

* **blind**: the best plan that ignores telemetry (the stage is still observed). With no
  evidence the health belief stays at the prior, so this is the stage-chain MDP with the
  prior-weighted reward. It is the floor any monitor must beat.
* **visible oracle**: told whether the release has a *visible* bug (regression or
  critical) and which, but not whether a healthy-looking release is silently bad, as no
  telemetry can be. Visible bugs are solved as MDPs; healthy and silent share one
  stage-chain MDP with their prior-weighted reward. No telemetry policy can beat it.
* **full information**: the health, silent bugs included, is known before the first
  action. QMDP's value at the start belief is lower than this: it takes the best single
  first action for the average state, then assumes the state is revealed (AFDM §21.1).
* **SARSOP upper bound** (D101): SARSOP's own bound at the start belief, the most any
  policy reading SARSOP's symbol set can earn with the health hidden. The paper's ladder
  figure uses it as 100%, since the two oracles describe a scenario that cannot happen.

Each policy's "share of the attainable gain" is (its return - blind) / (visible - blind),
from its evaluation-seed return in ``results/iter5/sweep_table.csv`` (CUSUM from
``cusum_table.csv``). Returns are Monte Carlo on raw telemetry, the references exact, so
a share carries the policy's standard error / (visible - blind).

The evidence table gives, per stage, the expected log likelihood ratio of one window for
"mild bug" (regression) against "healthy" (the Kullback-Leibler divergence, in nats),
from the raw telemetry (Monte Carlo) and from SARSOP's tuned alphabet and the default 9
symbols (exact). It shows how much evidence discretising keeps.

Writes results/iter5/value_ceiling.csv and results/iter5/evidence_per_window.csv.
Usage: CANARY_CALIBRATION=iter5 CANARY_SOLUTION_CACHE=.cache/solutions uv run python scripts/value_ceiling.py
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd
from run_iter2 import CAL_RESULTS, ITER5_FAMILY, MAIN, MAIN_DRIFTS, realistic_params
from scipy import stats

from canary import experiment as ex
from canary.models import canary as cm
from canary.models import observation as obs

ROOT = Path(__file__).resolve().parent.parent
RES = CAL_RESULTS  # results/iter5 or results/iter5r (D58)
OUTAGE_MIN_PER_100 = 0.049 * 60 * 100  # one score unit in outage-equivalent minutes per 100 releases (D9)
REG = cm.HEALTH.index("regression")
N_MC = 40_000  # raw-telemetry windows per stage for the evidence table


def stage_chain_value(model, params, weights: np.ndarray) -> float:
    """Value at stage 0 of the stage-chain MDP whose reward is the ``weights``-mixture of the healths'."""
    C = cm.n_stages(params)
    blocks = [slice(h * C, (h + 1) * C) for h in range(len(cm.HEALTH))]
    T = model.T[:, blocks[0], blocks[0]]
    for b in blocks[1:]:  # health is static: every health moves through the stages alike
        assert np.allclose(model.T[:, b, b], T)
    R = sum(w * model.R[b] for w, b in zip(weights, blocks) if w > 0)  # [stage, action]
    V = np.zeros(C)
    for _ in range(200_000):
        Q = R + model.gamma * np.einsum("asz,z->sa", T, V)
        V_new = Q.max(axis=1)
        if np.max(np.abs(V_new - V)) < 1e-13:
            break
        V = V_new
    return float(V_new[0])


def references(sol) -> dict[str, float]:
    model, params = sol.model, sol.params
    prior = np.asarray(params.prior, float)
    one = np.eye(len(cm.HEALTH))
    per_health = [stage_chain_value(model, params, one[h]) for h in range(len(cm.HEALTH))]
    looks_healthy = np.array([prior[h] if cm.HEALTH[h] in ("healthy", "silent") else 0.0
                              for h in range(len(cm.HEALTH))])
    visible = (looks_healthy.sum() * stage_chain_value(model, params, looks_healthy / looks_healthy.sum())
               + sum(prior[h] * per_health[h] for h in range(len(cm.HEALTH)) if looks_healthy[h] == 0))
    return {"blind": stage_chain_value(model, params, prior), "visible_oracle": visible,
            "full_information": float(prior @ per_health), "qmdp_at_b0": float(sol.qmdp.value(sol.sarsop_model.b0)),
            "sarsop_lower_bound": float(sol.sarsop.lower),
            # D101: the ceiling with the health kept hidden, for any policy on SARSOP's symbol set
            "sarsop_upper_bound": float(sol.sarsop.upper)}


def policy_returns(drift: float) -> pd.DataFrame:
    sweep = pd.read_csv(RES / "sweep_table.csv")
    t = sweep[(sweep.varied == "main") & np.isclose(sweep.drift, drift)][["policy", "return", "return_se"]]
    cusum = pd.read_csv(RES / "cusum_table.csv")
    c = cusum[np.isclose(cusum.main_drift, drift) & cusum.policy.str.startswith("B8")][["policy", "return", "return_se"]]
    return pd.concat([t, c], ignore_index=True)


def _err_pmf(tel, n: int, rate: float, k: np.ndarray) -> np.ndarray:
    """P(k errors) when the window's rate varies log-normally around ``rate`` (as obs.sample_window)."""
    z = np.linspace(-8, 8, 1601)
    w = stats.norm.pdf(z)
    w /= w.sum()
    s = tel.error_rate_cv
    rates = np.clip(rate * np.exp(-s**2 / 2 + s * z), 0, 1)
    return (stats.binom.pmf(k[:, None], n, rates[None, :]) * w).sum(axis=1)


def evidence(sol, drift: float) -> list[dict]:
    rows = []
    rng = np.random.default_rng(57)
    tel = sol.params.telemetry
    for c, share in enumerate(sol.params.stages):
        n = tel.n_requests(share)
        P_tuned = obs.symbol_probabilities(sol.sarsop_params.telemetry, share)
        P_fixed = obs.symbol_probabilities(tel, share)

        def kl(P):
            m = P[REG] > 0
            return float(np.sum(P[REG][m] * np.log(P[REG][m] / np.maximum(P[0][m], 1e-300))))

        draws = [obs.sample_window(tel, share, REG, rng) for _ in range(N_MC)]
        k = np.array([d[0] for d in draws])
        x = np.array([d[1] for d in draws])
        se = tel.latency_se(n)
        llr = (np.log(_err_pmf(tel, n, tel.error_rate[REG], k)) - np.log(_err_pmf(tel, n, tel.error_rate[0], k))
               + stats.norm.logpdf(x, tel.delta[REG], se) - stats.norm.logpdf(x, 0.0, se))
        raw = float(llr.mean())
        rows.append({"main_drift": drift, "stage": f"{share:.0%}", "requests_per_window": n,
                     "raw_nats": raw, "raw_nats_se": float(llr.std(ddof=1) / np.sqrt(N_MC)),
                     "tuned_nats": kl(P_tuned), "tuned_symbols": P_tuned.shape[1],
                     "fixed_nats": kl(P_fixed), "fixed_symbols": P_fixed.shape[1],
                     "tuned_share_of_raw": kl(P_tuned) / raw, "fixed_share_of_raw": kl(P_fixed) / raw})
    return rows


def main() -> None:
    if not ITER5_FAMILY or not os.environ.get("CANARY_SOLUTION_CACHE"):
        raise SystemExit("set CANARY_CALIBRATION=iter5 or iter5r and CANARY_SOLUTION_CACHE (reuses the iteration 5 solutions)")
    out, ev = [], []
    for drift in MAIN_DRIFTS:
        sol = ex.solve_scenario(realistic_params(**dict(MAIN, drift=drift)), n_tune=200)
        ref = references(sol)
        span = ref["visible_oracle"] - ref["blind"]
        print(f"\ndrift {drift:g}: blind {ref['blind']:.5f}  visible oracle {ref['visible_oracle']:.5f}  "
              f"full information {ref['full_information']:.5f}  (QMDP at b0 {ref['qmdp_at_b0']:.5f}, "
              f"SARSOP lower bound {ref['sarsop_lower_bound']:.5f})")
        for name, value in ref.items():
            out.append({"main_drift": drift, "row": name, "kind": "reference", "return": value, "return_se": 0.0})
        for r in policy_returns(drift).itertuples():
            share = (r._2 - ref["blind"]) / span
            out.append({"main_drift": drift, "row": r.policy, "kind": "policy", "return": r._2,
                        "return_se": r.return_se})
            out[-1].update({"share_of_attainable_gain": share, "share_se": r.return_se / span,
                            "gap_to_visible_oracle_min_per_100": (ref["visible_oracle"] - r._2) * OUTAGE_MIN_PER_100,
                            "gain_over_blind_min_per_100": (r._2 - ref["blind"]) * OUTAGE_MIN_PER_100})
        pols = pd.DataFrame([o for o in out if o["main_drift"] == drift and o["kind"] == "policy"])
        for o in pols.sort_values("return", ascending=False).itertuples():
            print(f"  {o.row:<62} {o._4:.5f}  share {o.share_of_attainable_gain:6.1%}  "
                  f"gap to oracle {o.gap_to_visible_oracle_min_per_100:6.2f} outage-min/100")
        ev += evidence(sol, drift)
    pd.DataFrame(out).to_csv(RES / "value_ceiling.csv", index=False, float_format="%.6g")
    evd = pd.DataFrame(ev)
    evd.to_csv(RES / "evidence_per_window.csv", index=False, float_format="%.5g")
    print("\nEvidence per window, mild bug vs healthy (nats):")
    print(evd[["main_drift", "stage", "raw_nats", "tuned_nats", "fixed_nats", "tuned_share_of_raw",
               "fixed_share_of_raw"]].to_string(index=False, float_format="%.3f"))


if __name__ == "__main__":
    main()
