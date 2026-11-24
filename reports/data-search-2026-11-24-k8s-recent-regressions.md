# Recent Kubernetes regression issues vs. run-to-run noise: check, 2026-11-24

Question: are any of four recent kubernetes/kubernetes issues a real regression visible in the public `kubernetes-ci-logs` scale runs, and how big is it against run-to-run noise? Direct `gh api repos/...` was refused (repository not enabled for the session); the issue text came from `gh api -X GET search/issues -f q='repo:kubernetes/kubernetes is:issue <n>'`. About 2 MB of run data downloaded (40 `started.json`, 32 result files), at most 2 requests per second.

## 1. Issues read

| # | Created | State | What it is | Usable? |
|---|---|---|---|---|
| 144371 | 2026-11-20 | open | gRPC library bump (grpc-go >= 1.77, in Kubernetes 1.36+) zeroes large buffers: CPU on watch receive, GC pauses, watch delay. | No. Watch throughput, no job, no first-bad commit; large-list trigger not shown by the latency files. No run sampled. |
| 144231 | 2026-11-17 | open | Failing test, job `ci-kubernetes-e2e-ec2-scale-performance-5000`: pods DELETE (scope resource) p99 over the 1 s SLO. "Failing since 2026-11-13 07:02:49 UTC". Reported: perc50 31.9 ms, perc90 168.8 ms, perc99 1.519 s, Count 361,517, SlowCount 7,205. No fix as of today. | **Yes, the only one.** |
| 142228 | 2026-09-18, closed 2026-10-27 | closed | Tracker for cutting write-path allocations (an improvement, not a regression). | No. Gains are in allocation counts and benchmarks, not CI latency. |
| 142223 | 2026-09-18 | open | Parent proposal for the same write-throughput work. | No. Same reason. |

## 2. Job and sampling for #144231

Prefix `logs/ci-kubernetes-e2e-ec2-scale-performance-5000/` (the ec2 job is in the same bucket; there is also `...-100`, `-100-1-36`, `-100-1-37`). It holds only **40 runs, 2026-09-23 to 2026-11-23, about one every 2 days**, so I took all of them; 32 have a `APIResponsivenessPrometheus_load_*.json` file (8 runs, e.g. 2111714372639264768 and 2114613410321666048, have no `started.json` or result file). Metric: Verb DELETE, Resource pods, Scope resource, from the `load` file; the Count and SlowCount of build 2121136425117159424 (361,517 and 7,205) equal the issue's, so this is the same series. The p99 in the issue (1.519 s) is lower than the file's Perc99 for that run (3,812 ms); I could not tell why (different file, e.g. `simple_load`, or quantile method), so cite the file value only with that caveat.

- Before (25 runs, 2026-09-23 to 2026-11-11, build IDs 2102654647415083008 ... 2120411640984768512).
- After, from the first failing build (7 runs with files: 2121136425117159424 (11-13), 2121861207492136960 (11-15), 2122223599195525120 (11-16), 2122948397844402176 (11-18), 2123673165937774592 (11-20), 2124397949084504064 (11-22), 2124760339009507328 (11-23)).
- After a fix: none (issue still open), so no third period.

## 3. Numbers (ms; SD = sample SD; MAD-SD = 1.4826 x median absolute deviation)

| Metric | Before median | Before SD | Before MAD-SD | After median | After SD | Effect / SD | Effect / MAD-SD |
|---|---|---|---|---|---|---|---|
| p99 | 739 | 768 | 318 | 3,049 | 987 | 3.0 | 7.3 |
| p90 | 359 | 346 | 188 | 2,008 | 727 | 4.8 | 8.8 |
| p50 | 89 | 156 | 64 | 922 | 379 | 5.3 | 12.9 |
| SlowCount (requests over 1 s) | 34 | 463 | 49 | 4,552 | 2,168 | 9.8 | 92 |

The before-period is **bimodal, not Gaussian**: 5 of 25 runs already had p99 above 1.5 s (e.g. 2,668 ms on 10-11 and 10-12, 3,310 ms on 11-06) with p50 of 300-500 ms, while the typical run has p99 about 400-750 ms and p50 40-90 ms. That inflates the plain SD and shrinks the p99 effect to 3 SD. The sharper signal is the median latency: **no before-run had p50 above 500 ms (max 497 ms) or SlowCount above 1,573; 6 of 7 after-runs had p50 of 830-1,230 ms and SlowCount of 3,700-7,200**. The one good after-run (11-18, p50 52 ms) shows the bad state is not on every run, so it behaves like an intermittent slow mode that became the common one.

## 4. Verdict

A real, large, unfixed, intermittent regression in the 5000-node ec2 job, starting at the 2026-11-13 run: median p50 up about 10x (89 to 922 ms) and p99 up about 4x (739 to 3,049 ms), 3-13 SD depending on metric and SD estimate. It is a **good small real-data illustration of a canary-style decision on noisy telemetry** (before the failing date a few runs already look bad from noise, so a single threshold would false-alarm, as in the project's setting). Limits: only 25 and 7 runs at 2-day spacing; the cause (code change) is not in the issue text, so we cannot say which commit; runs are whole-cluster tests, not canary windows; the job is a different cloud (ec2) from the 100-node GCE job in earlier notes; no fix to show a recovery.

What the student could cite: kubernetes/kubernetes issue #144231 (job and first-failing time 2026-11-13 07:02:49 UTC), the public bucket `kubernetes-ci-logs`, prefix `logs/ci-kubernetes-e2e-ec2-scale-performance-5000/`, file `artifacts/APIResponsivenessPrometheus_load_*.json`, item pods DELETE scope resource, Perc50 and SlowCount, and the table in section 3 (builds listed above). Data is live and the retention window may expire, so save the 32 small files if used (scratch copies are in the session scratchpad `k8s_reg2/L/`).

## Coordinator check (24 Nov)

The pods DELETE values (resource scope) for the last run before the change
(2120411640984768512, 11 Nov) and the first failing run (2121136425117159424,
13 Nov) were re-read from the bucket. Each run has three responsiveness
files: access-tokens (all zero for pods DELETE), load and simple_load.
- load: p50 217 -> 1,050 ms; p99 1,470 -> 3,812 ms. The 3,812 ms matches
  this report.
- simple_load: p99 548 -> 1,519 ms. This is the issue's 1.519 s, so the
  issue quotes the simple_load phase. That explains the mismatch noted
  above; it is not a data error.
Any use must say which phase file the numbers come from.
