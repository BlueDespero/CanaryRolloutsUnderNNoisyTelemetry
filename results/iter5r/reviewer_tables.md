# Reviewer tables (D69, from committed results)

## Per 1,000 releases (main scenario, 5% bad releases)

| main_drift | policy | healthy_rolled_back_share | mild_bugs_shipped_share | healthy_rolled_back_per_1000 | mild_bugs_shipped_per_1000 | minutes_to_ship | outage_minutes_per_1000 | behind_sarsop_outage_min_per_1000 | sarsop_time_saving |
|---|---|---|---|---|---|---|---|---|---|
| 0.0344 | belief threshold B7 | 0.004 | 0.3467 | 3.8 | 8.898 | 24.98 | 70.78 | 25.67 | -0.02775 |
| 0.0344 | CUSUM, tuned | 0.002 | 0.08533 | 1.9 | 2.19 | 31.38 | 50.97 | 13.84 | 0.1818 |
| 0.0344 | SPRT, tuned | 0.002 | 0.052 | 1.9 | 1.335 | 33.01 | 48.45 | 14.17 | 0.2221 |
| 0.0344 | SARSOP on the default 9 symbols | 0.00067 | 0.04733 | 0.6365 | 1.215 | 27.04 | 48.6 | 4.792 | 0.05054 |
| 0.0344 | SARSOP on its tuned symbols | 0 | 0.01933 | 0 | 0.4961 | 25.68 | 46.34 | 0 | 0 |
| 0.0344 | SARSOP as a points table | 0 | 0.024 | 0 | 0.616 | 25.57 | 46.7 | 0.2881 | -0.004299 |
| 0.0688 | belief threshold B7 | 0.00467 | 0.3667 | 4.436 | 9.411 | 24.98 | 72.23 | 26.67 | -0.04644 |
| 0.0688 | CUSUM, tuned | 0.002 | 0.1133 | 1.9 | 2.909 | 32.3 | 53.12 | 16.74 | 0.1906 |
| 0.0688 | SPRT, tuned | 0.002 | 0.1093 | 1.9 | 2.806 | 32.61 | 52.83 | 17.14 | 0.1985 |
| 0.0688 | SARSOP on the default 9 symbols | 0.00067 | 0.08467 | 0.6365 | 2.173 | 27.07 | 51.5 | 6.968 | 0.03448 |
| 0.0688 | SARSOP on its tuned symbols | 0 | 0.01867 | 0 | 0.4792 | 26.14 | 46.39 | 0 | 0 |
| 0.0688 | SARSOP as a points table | 0 | 0.034 | 0 | 0.8727 | 25.86 | 47.56 | 0.8144 | -0.01083 |
| 0.0344 | Argo static | 0.00533 | 0.00733 | 5.063 | 0.1881 | 44.73 | 45.12 | 31.31 | 0.426 |
| 0.0688 | Argo static | 0.00533 | 0.00733 | 5.063 | 0.1881 | 44.73 | 45.12 | 30.37 | 0.4156 |

## Compute (this machine: a cloud container, 4 cores)

| scenario | states | observation_symbols | sarsop_seconds_final_alphabet | solve_and_tune_seconds_total | alpha_vectors | relative_gap | sarsop_us_per_decision | sprt_us_per_decision |
|---|---|---|---|---|---|---|---|---|
| headline, drift 0.0344 | 28 | 17 | 3.557 | 101.1 | 2694 | 0.0004729 | 16.14 | 3.238 |
| headline, drift 0.0688 | 28 | 17 | 6.361 | 108.1 | 3134 | 0.0004693 | 17.88 | 6.253 |
| IBM calibration | 28 | 17 | 307.6 | 1264 | 13094 | 0.0005177 | 196.1 | 3.718 |

Reproduce: `CANARY_CALIBRATION=iter5r uv run python scripts/run_all.py` (every step, resumable; `--analysis-only` regenerates tables and figures from committed results).

## IBM diagnostic: detection without and with the calm warm-up, and delay

| calibration | policy | detected_from_start | detected_with_warmup | kept | median_delay_min |
|---|---|---|---|---|---|
| V0 drift 0.0344 | Argo static (success>=0.999, failureLimit 10) | 0.2971 | 0.2286 | 0.7694 | 38 |
| V0 drift 0.0344 | B0 fixed-schedule (bake 1) | 0 | 0 | nan | nan |
| V0 drift 0.0344 | B1 flagger (k=1, N=3) | 0.5657 | 0.2114 | 0.3737 | 76.25 |
| V0 drift 0.0344 | B6 SPRT (alpha=0.001, beta=0.8) | 0.3429 | 0.09143 | 0.2666 | 96 |
| V0 drift 0.0344 | B7 belief-threshold (theta=0.7) | 0.3429 | 0.08 | 0.2333 | 91.57 |
| V0 drift 0.0344 | B8 CUSUM (h=5, bake 1, clear 0.25) | 0.3543 | 0.09143 | 0.2581 | 93.5 |
| V0 drift 0.0344 | CodeDeploy alarm (bake 1, errors>0.005, latency>1.25x) | 0.6114 | 0.1486 | 0.243 | 41 |
| V0 drift 0.0344 | Flagger static (success>=0.995, latency<=1.05x, threshold 5) | 0.4686 | 0.1829 | 0.3903 | 173.5 |
| V0 drift 0.0344 | Kayenta score (fail<25.0, pass>=95.0) | 0.2857 | 0.08 | 0.28 | 37.5 |
| V0 drift 0.0344 | SARSOP | 0.2343 | 0.08 | 0.3414 | 54.5 |
| V0 drift 0.0344 | SLO burn rate (SLO 0.999, rollback 6.0x, hold 3.0x) | 0.07429 | 0.06286 | 0.8461 | 413 |
| V2 IBM calibration | Argo static (success>=0.999, failureLimit 10) | 0.2971 | 0.2286 | 0.7694 | 38 |
| V2 IBM calibration | B0 fixed-schedule (bake 1) | 0 | 0 | nan | nan |
| V2 IBM calibration | B1 flagger (k=1, N=3) | 0.2686 | 0.1829 | 0.6809 | 53.81 |
| V2 IBM calibration | B6 SPRT (alpha=0.001, beta=0.8) | 0.1029 | 0.08571 | 0.8329 | 45 |
| V2 IBM calibration | B7 belief-threshold (theta=0.5) | 0.1029 | 0.04 | 0.3887 | 24 |
| V2 IBM calibration | B8 CUSUM (h=5, bake 1, clear 0) | 0.1371 | 0.09714 | 0.7085 | 47.75 |
| V2 IBM calibration | CodeDeploy alarm (bake 1, errors>0.005, latency>3.0x) | 0.16 | 0.1143 | 0.7144 | 90.28 |
| V2 IBM calibration | Flagger static (success>=0.999, latency<=3.0x, threshold 10) | 0.3257 | 0.2229 | 0.6844 | 35 |
| V2 IBM calibration | Kayenta score (fail<25.0, pass>=95.0) | 0.05714 | 0.03429 | 0.6001 | 102 |
| V2 IBM calibration | SARSOP | 0.1257 | 0.04571 | 0.3636 | 57.9 |
| V2 IBM calibration | SLO burn rate (SLO 0.9995, rollback 14.4x, hold 6.0x) | 0.06286 | 0.06286 | 1 | 413 |
