# Gemini's 22 dataset suggestions, checked (26 Nov 2026)

The user passed on a list of 22 sources from another assistant
(`reports/datasets-checked.md` was its input). Its claims were checked before any use.

| Id | Source | Fit for a labelled before/after test | Checked |
|---|---|---|---|
| D13-D16 | Skia Perf: AndroidX, ANGLE, WebRTC, Emscripten | Strong if triage labels are public (same shape as Perfherder) | hosts allowed 26 Nov; verification running (`data-search-2026-11-26-skiaperf-bencher.md`) |
| D17 | Bencher public projects (alerts active/dismissed) | Strong if alerts and series are public | same |
| D10 | ChronoGraph (Bitdefender production: 5xx, latency, 17 incident windows) | Medium: incidents, not releases (like IBM T2), but has real error counts | node_features.json is a 1.79 GB Git LFS object, over the 100 MB limit; needs the user's approval |
| D11 | AIClusterKPI (Kuaishou, 4.6 MB) | Weak: infrastructure faults, not changes; the claimed benign-noise labels are not in the description | Zenodo record exists (CC BY 4.0) |
| D12 | DejaVu dataset C (bank DB failures) | Weak: failures, not changes | Zenodo record exists |
| D01-D07 | openQA, NixOS Hydra, LKFT, KernelCI, FreeBSD CI, Ubuntu autopkgtest, syzbot | Poor: pass/fail outcomes and crash bisections, not noisy telemetry | not pursued |
| D08 | Thunderbird crash-stats | Poor: same method and 6-month retention as T7, very few cases | not pursued |
| D09 | EventADL | 126.7 MB, over the limit; config-event anomalies | not pursued |
| D18-D20 | Julia Nanosoldier, Linux 0-day/LKP, GHC | Labels only in prose; need git clones of large repositories | not pursued |
| D21 | PerformanceEvolution | Release-level, few cases | not pursued |
| D22 | OpenBenchmarking | No labels | not pursued |
