### Flagger (40 sampled files)

| # | Repository | Interval | threshold | maxWeight | stepWeight | Metrics (min / max, interval) | Note |
|---|---|---|---|---|---|---|---|
| F02 | (public repository) | 15s | 10 | not set | not set | error-rate (max 1, 30s); latency (max 500, 30s) |  |
| F04 | (public repository) | 1m | 2 | 80 | 20 | request-success-rate (min 95, 1m) |  |
| F05 | (public repository) | 1m | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 1m); error-rate (max 0.5, 1m) | tutorial-like (5/50/10) |
| F06 | (public repository) | 1m | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 30s); api-response-time (max 0.5, 1m) | tutorial-like (5/50/10) |
| F07 | (public repository) | 45s | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) | tutorial-like (5/50/10) |
| F09 | (public repository) | 10s | 10 | 50 | 5 | request-success-rate (min 99, 1m) |  |
| F11 | (public repository) | 10s | 3 | 50 | 5 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) |  |
| F12 | (public repository) | 1m | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 1m) | tutorial-like (5/50/10) |
| F13 | (public repository) | 30s | 10 | 50 | 10 | success-rate (min 95, default); latency (max 0.5, default) |  |
| F14 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F15 | (public repository) | 1m | 5 | 50 | 10 | success-rate (min 99, 1m); latency (max 500, 1m) | tutorial-like (5/50/10) |
| F17 | (public repository) | 20s | 10 | 50 | 10 | latency (max 0.5, 10s) |  |
| F18 | (public repository) | 15s | 5 | not set | not set | request-success-rate (min 99, 1m); request-duration (max 500, 30s) |  |
| F19 | (public repository) | 20s | 1 | not set | not set | none |  |
| F22 | (public repository) | 1m | 1 | 15 | 5 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) |  |
| F23 | (public repository) | 10s | 10 | 50 | 5 | request-success-rate (min 99, 1m) |  |
| F24 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F25 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F27 | (public repository) | 1m | 5 | not set | not set | success-rate (min 99, 2m); latency-p99 (max 2000, 2m) |  |
| F28 | (public repository) | 10s | 10 | 50 | 5 | request-success-rate (min 99, 1m); request-duration (max 500, 30s); podinfo-prometheus (max 1, 1m) |  |
| F29 | (public repository) | 1m | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 1m) | tutorial-like (5/50/10) |
| F31 | (public repository) | 15s | 2 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 1m) |  |
| F32 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F34 | (public repository) | - | - | - | - | - | Helm template; values not literal |
| F35 | (public repository) | 1m | 5 | 50 | 10 | latency-p95 (max 0.01, 1m) | tutorial-like (5/50/10) |
| F36 | (public repository) | 10s | 10 | 50 | 5 | request-success-rate (min 99, 1m) |  |
| F38 | (public repository) | 45s | 5 | 50 | 10 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) | tutorial-like (5/50/10) |
| F40 | (public repository) | 30s | 5 | 50 | 5 | request-success-rate (min 99, 1m); request-duration (max 500, 30s) |  |

Counts: literal Canary 23, Helm template 5, other (CRD schema or no Canary) 12.

### Argo Rollouts (40 sampled files)

| # | Repository | First setWeight | Weight steps | Pauses (timed total, indefinite) | AnalysisTemplate (interval, count, failureLimit, successCondition) | Note |
|---|---|---|---|---|---|---|
| A01 | (public repository) | 20 | 20, 40, 60, 80 | 1.5 min, 1 indefinite | - |  |
| A03 | (public repository) | - | - | - | - | Helm template or other, not a literal Rollout |
| A04 | (public repository) | 10 | 10, 25, 50, 75, 100 | 30.0 min | 1m, 5, 3, `result < 0.01` |  |
| A05 | (public repository) | 20 | 20, 40, 60, 80 | 4.0 min | - |  |
| A06 | (public repository) | 20 | 20, 50, 80 | 0.2 min, 2 indefinite | - |  |
| A07 | (public repository) | 20 | 20, 60, 100 | 7.0 min | - |  |
| A08 | (public repository) | 30 | 30, 60, 100 | 0.0 min, 3 indefinite | - |  |
| A09 | (public repository) | 5 | 5, 20, 40, 60, 80 | 0.8 min | - |  |
| A10 | (public repository) | 30 | 30, 60, 100 | 0.0 min, 3 indefinite | - |  |
| A11 | (public repository) | 10 | 10, 20, 40, 60, 80 | 12.0 min | 1m, None, 3, `result >= 0.95` |  |
| A12 | (public repository) | 20 | 20, 40, 60, 80 | 1.3 min, 1 indefinite | - |  |
| A13 | (public repository) | 10 | 10 | 0.5 min | 10s, None, 2, `result[0] < 0.05` |  |
| A14 | (public repository) | 20 | 20, 40, 60, 80 | 2.0 min | - |  |
| A15 | (public repository) | 20 | 20, 40, 60, 80 | 4.0 min | - |  |
| A16 | (public repository) | - | - | - | - | Helm template or other, not a literal Rollout |
| A17 | (public repository) | 20 | 20, 40, 60, 80 | 0.5 min, 1 indefinite | - | getting-started copy |
| A18 | (public repository) | 20 | 20, 40, 60, 80 | 0.7 min | - |  |
| A19 | (public repository) | 20 | 20 | 0.0 min | - |  |
| A20 | (public repository) | 30 | 30, 60, 100 | 1.2 min | - |  |
| A21 | (public repository) | 20 | 20, 40, 60, 80 | 1.5 min, 1 indefinite | - |  |
| A22 | (public repository) | 20 | 20 | 0.0 min, 1 indefinite | - |  |
| A23 | (public repository) | 40 | 40, 60, 80 | 0.3 min, 1 indefinite | - |  |
| A24 | (public repository) | 20 | 20, 40, 60, 80 | 3.0 min | - |  |
| A25 | (public repository) | 10 | 10, 25, 50, 100 | 10.0 min | - |  |
| A26 | (public repository) | 20 | 20, 50, 100 | 10.0 min | 30s, 20, 3, `result[0] <= 0` |  |
| A27 | (public repository) | 20 | 20 | 0.0 min, 1 indefinite | - |  |
| A28 | (public repository) | 20 | 20, 40, 60, 80 | 1.3 min | - |  |
| A29 | (public repository) | 20 | 20, 40, 60, 80 | 0.7 min | - |  |
| A30 | (public repository) | 10 | 10, 20, 30, 40, 60, 80 | 1.7 min, 1 indefinite | - |  |
| A31 | (public repository) | 10 | 10, 30, 50 | 3.0 min | 10s, None, 3, `result[0] >= 0.8` |  |
| A32 | (public repository) | 20 | 20, 40, 60, 80, 100 | 4.0 min | 1m, None, 1, `result < 0.05` |  |
| A33 | (public repository) | 25 | 25, 50, 100 | 0.0 min, 2 indefinite | - |  |
| A34 | (public repository) | 20 | 20, 40, 60, 80 | 0.7 min | - |  |
| A35 | (public repository) | 10 | 10, 20, 30, 40, 60, 80 | 1.7 min, 1 indefinite | - |  |
| A36 | (public repository) | 5 | 5, 25, 50, 100 | 11.0 min | - |  |
| A37 | (public repository) | 20 | 20, 50 | 0.2 min, 1 indefinite | - |  |
| A38 | (public repository) | 10 | 10, 20, 60, 80 | 1.7 min | - |  |
| A39 | (public repository) | 20 | 20, 50, 100 | 4.0 min | - |  |
| A40 | (public repository) | 25 | 25, 50, 75 | 4.0 min | - |  |
