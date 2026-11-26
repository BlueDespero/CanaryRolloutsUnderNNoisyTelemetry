"""Decision D74, part B (post hoc, pre-registered in docs/plans/d74-onset-real-pooled-curves.md).

Pools the four real labelled tests:
- T6 (corrected, D71);
- T6b;
- T7;
- T8.

For each SARSOP variant, it compares SARSOP with each tuned rule present in all four
tests, at each drift. The variants are:
- **static:** each test's registered run;
- **onset:** D74 part A, q 0.002.

Measures:
- the detection share (real regressions flagged at or after the change);
- the wrong-flag share (noise cases flagged at or after the change).

Pooling:
- **Primary, case-weighted:** all cases of the four tests together.
- **Secondary, equal test weights:** the mean of the per-test rates.

The bootstrap resamples cases within each test-by-class stratum (2,000 resamples, seed
74). The D68 rule is applied to the case-weighted pooling.

Writes results/<cal>/pooled_real_rates.csv (per test and pooled) and
pooled_real_decisions.csv (per test and pooled differences, with intervals and verdicts).
Usage: CANARY_CALIBRATION=iter5r uv run python scripts/pooled_real.py
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from fair_tests import REPS, _verdict
from run_iter2 import CAL_RESULTS, MAIN_DRIFTS

SEED_D74 = 74
TESTS = {"T6": "latency_only_t6", "T6b": "perfherder_t6b", "T7": "nightly_crash", "T8": "rust"}
ONSET = {"T6": "onset_real_t6", "T6b": "onset_real_t6b", "T7": "onset_real_t7", "T8": "onset_real_t8"}
POOLED = ("pooled (cases)", "pooled (tests)")


def flags(runs: pd.DataFrame, drift: float) -> tuple[dict, list[str]]:
    """{class: DataFrame of flagged_after (cases x policy)} and the tuned rule names at ``drift``."""
    g = runs[np.isclose(runs.main_drift, drift)]
    piv = g.pivot_table(index="summary_id", columns="policy", values="flagged_after", aggfunc="first").astype(float)
    lab = g.drop_duplicates("summary_id").set_index("summary_id").label
    return ({c: piv.loc[lab[lab == c].index] for c in ("bad", "noise")},
            sorted(g[g.kind == "tuned"].policy.unique()))


def main() -> None:
    rates, decisions = [], []
    for variant, files in (("static", TESTS), ("onset q 0.002", ONSET)):
        runs = {t: pd.read_csv(CAL_RESULTS / f"{f}_runs.csv") for t, f in files.items()}
        for drift in MAIN_DRIFTS:
            per = {t: flags(r, drift) for t, r in runs.items()}
            rules = sorted(set.intersection(*(set(tuned) for _, tuned in per.values())))
            policies = ["SARSOP", *rules]
            rng = np.random.default_rng(SEED_D74)
            # bootstrap indices per test and class, shared by every policy (paired comparison)
            idx = {t: {c: rng.integers(0, len(f[c]), size=(REPS, len(f[c]))) for c in f}
                   for t, (f, _) in per.items()}
            n = {t: {c: len(f[c]) for c in f} for t, (f, _) in per.items()}
            point, boot = {}, {}
            for p in policies:
                for c in ("bad", "noise"):
                    vals = {t: per[t][0][c][p].to_numpy() for t in per}
                    tb = {t: vals[t][idx[t][c]].mean(axis=1) for t in per}
                    tp = {t: vals[t].mean() for t in per}
                    total = sum(n[t][c] for t in per)
                    tp["pooled (cases)"] = sum(vals[t].sum() for t in per) / total
                    tb["pooled (cases)"] = sum(tb[t] * n[t][c] for t in per) / total
                    tp["pooled (tests)"] = np.mean([tp[t] for t in per])
                    tb["pooled (tests)"] = np.mean([tb[t] for t in per], axis=0)
                    for t in (*per, *POOLED):
                        point[p, c, t], boot[p, c, t] = tp[t], tb[t]
            for t in (*per, *POOLED):
                for p in policies:
                    rates.append({"variant": variant, "main_drift": drift, "test": t, "policy": p,
                                  "detected_share": point[p, "bad", t], "wrong_flag_share": point[p, "noise", t],
                                  "n_bad": sum(n[x]["bad"] for x in per) if t in POOLED else n[t]["bad"],
                                  "n_noise": sum(n[x]["noise"] for x in per) if t in POOLED else n[t]["noise"]})
                for r in rules:
                    dd = point["SARSOP", "bad", t] - point[r, "bad", t]
                    dw = point["SARSOP", "noise", t] - point[r, "noise", t]
                    d_lo, d_hi = np.quantile(boot["SARSOP", "bad", t] - boot[r, "bad", t], [0.025, 0.975])
                    w_lo, w_hi = np.quantile(boot["SARSOP", "noise", t] - boot[r, "noise", t], [0.025, 0.975])
                    decisions.append({"variant": variant, "main_drift": drift, "test": t, "rule": r,
                                      "detected_diff": dd, "detected_diff_lo": d_lo, "detected_diff_hi": d_hi,
                                      "wrong_flag_diff": dw, "wrong_flag_diff_lo": w_lo, "wrong_flag_diff_hi": w_hi,
                                      "verdict": _verdict(d_lo, d_hi, w_lo, w_hi, dd, dw)})
    pd.DataFrame(rates).to_csv(CAL_RESULTS / "pooled_real_rates.csv", index=False, float_format="%.4g")
    dec = pd.DataFrame(decisions)
    dec.to_csv(CAL_RESULTS / "pooled_real_decisions.csv", index=False, float_format="%.4g")
    r = pd.DataFrame(rates)
    for (variant, drift), g in dec[dec.test == "pooled (cases)"].groupby(["variant", "main_drift"]):
        me = r[(r.variant == variant) & np.isclose(r.main_drift, drift) & (r.test == "pooled (cases)")
               & (r.policy == "SARSOP")].iloc[0]
        c = g.verdict.value_counts()
        print(f"{variant:<14} drift {drift:g}: SARSOP {me.detected_share:.1%} of {me.n_bad} regressions, "
              f"{me.wrong_flag_share:.1%} of {me.n_noise} noise cases; better than {c.get('SARSOP better', 0)}, "
              f"rule better {c.get('rule better', 0)}, no clear difference {c.get('no clear difference', 0)} "
              f"(of {len(g)} tuned rules)")
        for row in g.itertuples():
            print(f"    {row.rule[:52]:<52} detection {row.detected_diff:+.3f} [{row.detected_diff_lo:+.3f}, "
                  f"{row.detected_diff_hi:+.3f}]  wrong flags {row.wrong_flag_diff:+.3f} [{row.wrong_flag_diff_lo:+.3f},"
                  f" {row.wrong_flag_diff_hi:+.3f}]  {row.verdict}")


if __name__ == "__main__":
    main()
