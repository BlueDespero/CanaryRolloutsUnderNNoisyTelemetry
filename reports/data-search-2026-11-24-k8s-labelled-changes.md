# Labelled real changes vs false alarms in Kubernetes CI, 2026-11-24

Question: inside the retained `kubernetes-ci-logs` window (about 2026-08-25 to now), how many real bad changes visible in run-level performance results, and how many documented false alarms, can be found? Method: GitHub issue search (unauthenticated `search/issues`, 5 searches, 10 s apart; the query must contain `is:issue`; direct repo API calls such as issue comments were refused, so only issue bodies were read, not comment threads). No bucket downloads were needed for new items (see section 2). Scratch search results: `scratchpad/k8s_reg3/s1.json` to `s5.json`.

Searches: `repo:kubernetes/kubernetes is:issue label:sig/scalability created:>2026-08-20` (19 hits); the same with `"scale-performance"` (4 hits); with `label:kind/failing-test performance` (2 hits); `repo:kubernetes/perf-tests is:issue created:>2026-08-20 regression` (1 hit) and without the word (7 hits).

## 1. Issues table

| # | Created | Job | Metric | Label | Evidence |
|---|---|---|---|---|---|
| 144231 | 2026-11-17 | ec2-scale-performance-5000 | pods DELETE p99 (SLO 1 s) | **real** | Failing since 2026-11-13; before/after runs already analysed (p50 89 to 922 ms, p99 739 to 3,049 ms from `load` file; the issue's 1.519 s is the `simple_load` file). Open, no fix. See `data-search-2026-11-24-k8s-recent-regressions.md`. |
| 142672 | 2026-10-05 (closed same day) | ec2-scale-performance-5000 | none (job did not run) | **false alarm (infra)** | Error "could not find kubetest2 deployer kops"; test tooling, not the code under test. |
| 142560 | 2026-09-30 (closed same day) | gce-scale-performance-100 | none (job did not run) | **false alarm (infra)** | "unknown flag --metadata": a kubetest2 change in the test infra (kops PR 18802) plus two cached image versions on Prow workers; passing and failing runs interleaved. Labelled `kind/flake`. |
| 143229 | 2026-10-20, closed 10-27 | ec2-scale-correctness-2000 | pass/fail of two correctness tests | false alarm (infra/config) | New job that never passed: load-balancer instance cap and a topology-hints assertion at 2000 nodes. Correctness, not latency. |
| 142757 | 2026-10-06, closed 10-08 | presubmit 5000-node GCE | POST services throughput, 34 s timeouts | unclear | Real scalability limit (lock contention in ClusterIP allocation, fix PR 142758 merged) but it appeared when the test was changed from 15.6 to 100 QPS, so it is a load change, not a code regression. Evidence is a presubmit run, not a periodic series. |
| 144371 | 2026-11-20 | none named | watch throughput, CPU, GC | unclear | Library bump suspected; no job or first-bad commit (already judged unusable). |
| 144414 | 2026-11-23 | none named (5000-node scale-up, 4 runs) | not-ready taint removal 17-25 s p99 | unclear | Design flaws in a controller, not a before/after change; no CI series named. |
| 143854, 142892, 143137, 143067, 142803, 142062, 142223, 142228 | Sep-Nov | none | write throughput, watch lag, memory, allocations | not a regression | Improvement proposals and benchmarks (142892 compares 0 vs 50k idle watchers, a design comparison, not a change over time). |
| 144003, 142423, 142362, 142282, 142880 | Sep-Nov | assorted | none | not relevant | Tooling or cluster-creation failures, metrics requests. |
| perf-tests 4515, 4520, 4489, 4490, 4449, 4431, 4506 | Oct | PerfDash, ClusterLoader2 | measurement distortions, test runtime | not a regression | 4515 describes metric-collection errors (a measurement-side false signal in PerfDash, not a flagged run); 4431 is a test-runtime reduction plan. |

## 2. Before/after for new regressions

None qualified. Of the 26 distinct issues, only #144231 names a job, a metric and a date of change with usable runs. The other candidates either name no job (144371, 144414), compare designs (142892), or changed the test load (142757). So no new runs were downloaded (0 MB this session); the only before/after set remains #144231 (25 before, 7 after runs, numbers in the earlier report). That report also says which phase file each number comes from.

## 3. False alarms

Documented false alarms for the same jobs in this window: 2 flagged-then-judged-infra issues (142560 on gce-scale-performance-100, 142672 on ec2-scale-performance-5000), plus 143229 on a sibling ec2 correctness job. All three are "job did not run or correctness test failed", not "latency metric flagged then judged noise". I found no issue where a latency or throughput regression was reported and then closed as run-to-run noise. The per-run noise evidence is instead in the earlier report: 5 of 25 pre-change ec2 runs already had p99 above 1.5 s without any logged cause (undocumented noise, not a labelled false alarm).

## 4. Verdict

A labelled set of **real vs false alarm performance changes does not exist** here. There is exactly one real, documented, run-visible regression (#144231, unfixed) and no documented noise-type false alarm on a latency metric; the documented false alarms are infrastructure failures with no telemetry to score. What can be cited: #144231 as one real example, and #142560, #142672 as examples of non-code failures that a gate must not read as a bad release. Next if the student wants more: widen the window to older retained jobs via TestGrid or perfdash, which are outside this bucket, or read comment threads (needs repo API access, which was refused).
