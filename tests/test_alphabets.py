"""Tuned observation alphabets (decision D35): more or moved flag levels."""

from dataclasses import replace

import numpy as np
import pytest

from canary import simulate as sim
from canary.models import canary as cm
from canary.models import observation as obs
from canary.policies import FixedSchedule, FlaggerThreshold
from canary.solvers import sarsop
from canary.static_policies import FlaggerStatic, KayentaScore

NOISY = replace(obs.TelemetryParams(), latency_drift=0.10, error_rate_cv=0.5)
FOUR = replace(NOISY, flag_alphas=(0.2, NOISY.alpha))  # a "slight" level below elevated
MOVED = replace(NOISY, flag_alphas=(0.1,))  # the elevated line moved down


def test_default_alphabet_is_the_single_alpha():
    explicit = replace(NOISY, flag_alphas=(NOISY.alpha,))
    for share in (0.01, 0.25):
        np.testing.assert_array_equal(obs.symbol_probabilities(NOISY, share),
                                      obs.symbol_probabilities(explicit, share))
    assert obs.symbol_names(NOISY) == obs.SYMBOLS


@pytest.mark.parametrize("bad", [(0.0228, 0.2), (0.1, 0.1), (), (1.5,)])
def test_flag_alphas_must_be_strictly_decreasing_probabilities(bad):
    with pytest.raises(ValueError):
        replace(NOISY, flag_alphas=bad)


def test_shapes_and_names():
    assert FOUR.n_levels == 4 and FOUR.n_symbols == 16
    assert MOVED.n_levels == 3 and MOVED.n_symbols == 9
    assert obs.level_names(FOUR) == ("normal", "slight", "elevated", "severe")
    P = obs.symbol_probabilities(FOUR, 0.05)
    assert P.shape == (4, 16)
    np.testing.assert_allclose(P.sum(axis=1), 1.0)


@pytest.mark.parametrize("share", [0.01, 0.10, 0.50])
def test_four_levels_coarsen_to_the_default_alphabet(share):
    # Merging "normal" and "slight" must give back the default alphabet exactly, so the
    # finer alphabet carries at least the default's information.
    err4, lat4 = obs.channel_probabilities(FOUR, share)
    err3, lat3 = obs.channel_probabilities(NOISY, share)
    merge = lambda x: np.column_stack([x[:, 0] + x[:, 1], x[:, 2], x[:, 3]])
    np.testing.assert_allclose(merge(err4), err3, atol=1e-12)
    np.testing.assert_allclose(merge(lat4), lat3, atol=1e-12)
    prior = np.array([0.85, 0.11, 0.04, 0.0])
    assert (obs.mutual_information(prior, obs.symbol_probabilities(FOUR, share))
            >= obs.mutual_information(prior, obs.symbol_probabilities(NOISY, share)) - 1e-12)


def test_loose_flag_is_calibrated_on_healthy_latency():
    _, lat = obs.channel_probabilities(FOUR, 0.05)
    assert 1 - lat[0, 0] == pytest.approx(0.2, abs=1e-9)  # P(reach the loosest cut-off | healthy)


@pytest.mark.parametrize("params", [FOUR, MOVED], ids=["four", "moved"])
def test_classify_matches_symbol_probabilities(params):
    share, n = 0.05, 20_000
    rng = np.random.default_rng(5)
    P = obs.symbol_probabilities(params, share)
    for h in (0, 1, 2):
        counts = np.zeros(params.n_symbols)
        for _ in range(n):
            errors, shift = obs.sample_window(params, share, h, rng)
            counts[obs.classify(params, share, errors, shift)] += 1
        np.testing.assert_allclose(counts / n, P[h], atol=0.012)


def test_model_with_a_tuned_alphabet():
    params = replace(cm.CanaryParams(), telemetry=FOUR, prior=cm.split_prior(0.15, 0.3))
    model = cm.canary_pomdp(params)
    model.validate()
    assert len(model.observations) == 17 and model.observations[-1] == "terminal"
    assert cm.terminal_symbol(params) == 16
    s_done = cm.state_index(params, 0, cm.done_stage(params))
    assert model.O[0, s_done, 16] == 1.0


def test_alphabet_changes_symbols_but_not_telemetry_or_rewards():
    # Common random numbers: the raw windows, and so every raw-telemetry rule's episodes,
    # are identical whichever alphabet the assumed model uses.
    base = replace(cm.CanaryParams(), telemetry=NOISY, prior=cm.split_prior(0.15, 0.3))
    tuned = replace(base, telemetry=FOUR)
    m_base, m_tuned = cm.canary_pomdp(base), cm.canary_pomdp(tuned)
    np.testing.assert_array_equal(m_base.R, m_tuned.R)
    for pol in (FixedSchedule(windows=2), FlaggerStatic()):
        a = sim.run(m_base, base, pol, 5, seed=11)
        b = sim.run(m_tuned, tuned, pol, 5, seed=11)
        assert [(e.ret, e.steps, e.outcome) for e in a] == [(e.ret, e.steps, e.outcome) for e in b]


@pytest.mark.parametrize("policy", [FlaggerThreshold(), KayentaScore()], ids=["B1", "Kayenta"])
def test_symbol_layout_rules_refuse_other_alphabets(policy):
    params = replace(cm.CanaryParams(), telemetry=FOUR)
    with pytest.raises(ValueError, match="9-symbol"):
        policy.reset(cm.canary_pomdp(params))


def test_alphabet_candidates_shortlist_by_information():
    from canary.experiment import ALPHABETS_PER_SHAPE, alphabet_candidates, mean_information, with_alphabet

    params = replace(cm.CanaryParams(), telemetry=NOISY, prior=cm.split_prior(0.15, 0.3))
    cands = alphabet_candidates(params)
    assert cands[0]["flag_alphas"] is None and cands[0]["shape"] == "default"
    assert len(cands) == 1 + 2 * ALPHABETS_PER_SHAPE  # D47: iteration 3's protocol
    assert all(c["flag_alphas"] is None or c["flag_alphas"][0] <= 0.4 for c in cands)  # its five levels only
    import canary.experiment as ex
    try:  # D43's wider shortlist adds the next looser line per shape
        ex.ADD_NEXT_LOOSER = True
        wide = alphabet_candidates(params)
    finally:
        ex.ADD_NEXT_LOOSER = False
    assert len(wide) == 1 + 2 * (ALPHABETS_PER_SHAPE + 1)
    for shape in ("slight level", "moved line"):
        lines = [c["flag_alphas"][0] for c in wide if c["shape"] == shape]
        assert lines[-1] > max(lines[:-1])  # the added line is looser than the shortlist
    slight = [c for c in cands if c["shape"] == "slight level"]
    assert all(len(c["flag_alphas"]) == 2 and c["flag_alphas"][1] == NOISY.alpha for c in slight)
    # A slight level can only add information to the default alphabet.
    assert all(c["information_bits"] >= cands[0]["information_bits"] - 1e-12 for c in slight)
    for c in cands:
        assert c["information_bits"] == pytest.approx(mean_information(with_alphabet(params, c["flag_alphas"])))


@pytest.fixture
def no_sarsop(monkeypatch):
    """BAWS stands in for SARSOP (as in test_misspecification), so this runs without the binary."""
    from canary.solvers.baws import baws

    def fake_solve(model, precision=1e-4, timeout=60.0):
        q = baws(model)
        v = q.value(model.b0)
        return sarsop.SarsopResult(policy=q, lower=v, upper=v, converged=True, seconds=0.0, log="")

    monkeypatch.setattr(sarsop, "solve", fake_solve)


def test_scenario_tunes_sarsops_alphabet_and_reports_the_fixed_one(no_sarsop):
    from canary.experiment import FIXED_SARSOP, run_scenario, solve_scenario

    params = replace(cm.CanaryParams(), telemetry=NOISY, prior=cm.split_prior(0.15, 0.3))
    sol = solve_scenario(params, n_tune=2)
    assert len(sol.alphabets) == 5 and sum(a["chosen"] for a in sol.alphabets) == 1
    chosen = next(a for a in sol.alphabets if a["chosen"])
    assert chosen["tuning_return"] == max(a["tuning_return"] for a in sol.alphabets)
    assert sol.sarsop_params.telemetry.flag_alphas == chosen["flag_alphas"]
    assert sol.sarsop_model.O.shape[2] == sol.sarsop_params.telemetry.n_symbols + 1
    rows, checks = run_scenario(params, {"case": "test"}, n_tune=2, n_eval=5, solution=sol)
    names = [r["policy"] for r in rows]
    assert names[0] == "SARSOP" and FIXED_SARSOP in names
    assert checks["sarsop_n_symbols"] == sol.sarsop_params.telemetry.n_symbols
    with pytest.raises(ValueError, match="default alphabet"):
        solve_scenario(replace(params, telemetry=FOUR), n_tune=2)


def test_without_alphabet_tuning_both_sarsop_rows_agree(no_sarsop):
    from canary.experiment import run_scenario

    params = replace(cm.CanaryParams(), telemetry=NOISY, prior=cm.split_prior(0.15, 0.3))
    _, checks = run_scenario(params, {"case": "test"}, n_tune=2, n_eval=5, tune_alphabet=False)
    assert checks["tuned_minus_fixed_sarsop"] == 0.0 and checks["alphabet_candidates"] == []


def test_solutions_are_cached_on_disk_when_asked(no_sarsop, monkeypatch, tmp_path):
    from canary import experiment as ex

    params = replace(cm.CanaryParams(), telemetry=NOISY, prior=cm.split_prior(0.15, 0.3))
    monkeypatch.setenv("CANARY_SOLUTION_CACHE", str(tmp_path))
    first = ex.solve_scenario(params, n_tune=2)
    assert len(list(tmp_path.glob("*.pkl"))) == 1

    def boom(*args, **kwargs):
        raise AssertionError("a cached solution must not be re-solved")

    monkeypatch.setattr(ex, "_solve_scenario", boom)
    again = ex.solve_scenario(params, n_tune=2)
    assert again.params == first.params and again.alphabets == first.alphabets
    with pytest.raises(AssertionError, match="re-solved"):
        ex.solve_scenario(params, n_tune=3)  # a different key is solved afresh


def test_flag_alphas_from_json_lists_stay_hashable():
    tel = replace(NOISY, flag_alphas=[0.3, 0.0228])  # as read back from sweep_checks.json
    assert tel.flag_alphas == (0.3, 0.0228)
    assert obs.thresholds(tel, 0.05) == obs.thresholds(replace(NOISY, flag_alphas=(0.3, 0.0228)), 0.05)


def test_sprt_grid_skips_settings_that_roll_back_without_evidence():
    from canary.experiment import GRID, configurations
    from canary.policies import SprtPolicy

    settings = [s for s, _ in configurations(GRID["B6 SPRT"])]
    assert settings and all(s["alpha"] + s["beta"] < 1 for s in settings)
    with pytest.raises(ValueError, match="alpha \\+ beta"):
        SprtPolicy(alpha=0.05, beta=0.95)
