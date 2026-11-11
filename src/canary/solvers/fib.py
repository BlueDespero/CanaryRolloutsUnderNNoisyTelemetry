"""Fast informed bound (AFDM §21.2, Alg. 21.3)."""

from __future__ import annotations

import numpy as np

from canary.pomdp import TabularPOMDP
from canary.solvers.alpha import AlphaVectors


def fib(model: TabularPOMDP, tol: float = 1e-10, max_iter: int = 100_000) -> AlphaVectors:
    """Upper bound that accounts for the next observation; tighter than QMDP.

    alpha_a(s) = R(s,a) + γ Σ_o max_a' Σ_s' O(o|a,s') T(s'|s,a) alpha_a'(s')
    """
    M = np.einsum("ast,ato->aost", model.T, model.O)  # M[a,o,s,s'] = T(s'|s,a) O(o|a,s')
    alphas = np.zeros((model.n_actions, model.n_states))
    for _ in range(max_iter):
        backed = np.einsum("aost,kt->aosk", M, alphas)  # value of following alpha_k next
        alphas_next = model.R.T + model.gamma * backed.max(axis=-1).sum(axis=1)
        if np.abs(alphas_next - alphas).max() < tol:
            alphas = alphas_next
            break
        alphas = alphas_next
    else:
        raise RuntimeError("FIB did not converge")
    return AlphaVectors(alphas=alphas, actions=np.arange(model.n_actions))
