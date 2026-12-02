# Analysis registry: what was fixed before seeing results (D69, T1)

One line per result in the paper or its candidates. It answers the reviewer question "how
much of this was decided after seeing the data?" The commit ids let anyone check that a plan
was committed before the run it governs.

Status values:
- **Pre-registered:** the test, its data and its measure were committed before the data
  was looked at or the run was made.
- **Planned:** written down before running, but after earlier results had been seen.
- **Post hoc:** decided after seeing the result it responds to. Labelled as such wherever
  it appears.

| Result | Status | Written down before running | Decision | Results |
|---|---|---|---|---|
| Iteration 5 noise fit (drift 0.0373, iter5) | Pre-registered | `docs/plans/iteration-5-preregistration.md`, 0ecb7f8 (17 Nov 12:39), before the fit 6e212d6 (12:42) | D54 | `results/iter5/` |
| **Headline calibration iter5r** (drift 0.0344 from adjacent windows) | Post hoc: refit after a code review; iter5 kept as the pre-registered robustness check, with the same headline (+1.43 vs +1.42) | — | D56, D58 | `results/iter5r/`, `results/iter5r_findings.md` §1 |
| Headline margins, scorecard, ablation ladder, value ceiling, distilled table, tuning seeds | Planned | D57 plan (18 Nov) | D57 | `results/iter5r/stats*.csv`, `value_ceiling.csv` |
| CUSUM baseline (B8) | Planned (added after the review of iteration 4, before its run) | D57 plan | D57 | `cusum_*` |
| One-knob sweep (24 scenarios) | Pre-specified in code before iteration 5 | `scripts/run_iter2.py` sweeps | D34, D54 | `sweep_table.csv` |
| Wrong-model worlds: 13 of 14 (26 of the 28 margins, each world at both drifts) | Pre-registered | `docs/plans/iteration-3.md`, d24f43d (13 Nov 08:13), before the first results f0b2f9e (14 Nov) | D28, D36 | `misspec_table.csv` |
| Wrong-model world: canary 5.3% slower for every release (2 margins) | Post hoc | — | D37 | same |
| Price sweep (18), speed vs harm (Pareto) | Planned | `docs/plans/iteration-4.md` | D48-D50 | `costs_table.csv`, `pareto_points.csv` |
| T1 Wikimedia real/simulated flag rates | Pre-registered | iteration 5 pre-registration | D54 | `real_false_alarms.csv` |
| T2 IBM incidents, 90-minute warm-up segments | Pre-registered | iteration 5 pre-registration | D54 | `ibm_incidents_*` |
| T2 IBM, segments from the incident start | Post hoc | — | D55 | same |
| T3 Firefox 151.0 | Pre-registered, exploratory | iteration 5 pre-registration | D54 | `firefox_replay.csv` |
| T3 relabel (153.0, 154.0, 155.0, 158.0 as bad) | Post hoc | — | D63 | `firefox_replay_relabel.csv` |
| T4 GitLab canary alerts | Pre-registered | iteration 5 pre-registration | D54 | `gitlab_false_alarms.csv` |
| T5 MongoDB alert noise | Pre-registered | `docs/plans/t5-mongodb-preregistration.md`, 228e918 (24 Nov 09:25), before the run 9b4d08d (09:27) | D60 | `results/t5_mongodb/` |
| Rust perf triage noise share | Post hoc | — | D65 | `results/rustc_triage/` |
| .NET auto-filed issues noise share | Post hoc; counting rules fixed before counting | `docs/plans/dotnet-noise-definitions.md`, e568d92 | D65 | `results/dotnet_noise/` |
| Kubernetes #144231 figure | Post hoc illustration | — | D66 | `results/k8s_regression/` |
| Offset-aware model (56 states) | Post hoc | — | D61 | `offset_model.csv` |
| P(bad) = 1% | Post hoc | — | D62 | `low_prior_table.csv` |
| Flagger default at threshold 5 | Post hoc | — | D64 | `common_practice.csv` |
| IBM fair tests V1-V3, operating curves, Wikimedia check | Post hoc, written down first | `docs/plans/real-data-fair-tests.md`, ce490c0 (25 Nov 12:47) | D68 | `fair_tests_*` |
| Onset model (E1), Kayenta-benchmark simulator (E2), IBM at 5% and 25% stages (E3) | Post hoc, written down first | `docs/plans/reviewer-batch-preregistration.md`, 6c8d88c (25 Nov 22:12) | D69 | `onset_*`, `kayenta_benchmark_*`, `stage_ibm_*` |
| Per-1,000 table, compute table, IBM warm-up diagnostic, figure audit | Descriptive, from committed results | — | D69 | `reviewer_tables.md`, `figure_audit.txt` |
| T6 Mozilla Perfherder (talos, browsertime) | Post hoc, written down first | `docs/plans/t6-perfherder-preregistration.md`, 1a6b656 (25 Nov 22:57) | D70 | `perfherder_*` |
| T6 and E2 latency-only correction | Deviation, written down first after seeing T6 | `docs/plans/latency-only-correction.md`, 7ec3fe4 (25 Nov 23:19) | D71 | `latency_only_*` |
| T6b Perfherder, four more suites | Post hoc, written down first | `docs/plans/t6b-perfherder-more-frameworks.md`, 5cf1213 (25 Nov 23:58) | D72 | `perfherder_t6b_*` |
| T7 Firefox Nightly crash regressions | Post hoc, written down first (technical addendum before any result) | `docs/plans/t7-nightly-crash-preregistration.md`, 17ed947 (26 Nov 00:00) | D72 | `nightly_crash_*` |
| T8 Rust compiler; T9 Chromium (not completed) | Post hoc, written down first | `docs/plans/t8-t9-rust-chromium-preregistration.md`, cbd3b31 (26 Nov 01:45) | D73 | `rust_*`, `chromium_*` |
| Onset SARSOP on T6-T8, pooled real-data analysis, matched curves on Mozilla | Post hoc, written down first | `docs/plans/d74-onset-real-pooled-curves.md`, be4d21a (26 Nov 07:25) | D74 | `onset_real_*`, `pooled_real_*`, `curves_mozilla_*`, `realdata_forest` |
| T6h Mozilla 2023-24, held out (onset and static SARSOP against the tuned rules) | Pre-registered: data period disjoint from T6/T6b and unseen; plan committed after a format check, before any segment or replay | `docs/plans/d75-heldout-mozilla.md`, 0a90cdb (26 Nov) | D75 | `heldout_t6h_*` |
| Threshold-free AUC audit, GLR rule, leave-one-test-out pooling, SARSOP prior curve, cross-fitted budgets, worked example, offset+onset model | Post hoc, written down first | `docs/plans/d75-analyses.md`, 6ddc8ee (26 Nov) | D75 | `evidence_auc_*`, `pooled_real_loo*`, `curves2_mozilla_*`, `worked_example*`, `offset_onset_*` |
| Raw-number filter, fine alphabet, offset+onset on Mozilla/Rust, threshold dial and price sweep, injected regressions | Post hoc, written down first (15% and 20% injection budgets added after the first run, plan addendum) | `docs/plans/d76-analyses.md`, fd80faf (26 Nov 20:40) | D76 | `d76_*` |
| Solver bounds figure, per-stage belief rules (ladder confound check), held-out matched budgets (chosen on T6+T6b, scored on T6h) | Post hoc, written down first | `docs/decisions.md` D77, 7aa2333 (30 Nov) | D77 | `bounds.pdf`, `stage_thresholds*`, `heldout_budget_*` |
