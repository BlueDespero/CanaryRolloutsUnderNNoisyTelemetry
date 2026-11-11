# Telemetry / observation-model parameter justification for the canary POMDP

Researched 2026-11-11/12. Builds on `research_notes/Canary rollout POMDP project plan/telemetry_data_and_modelling.md` and `reports/Canary rollout data sources.md`. These notes don't repeat those sources; they cite them where relevant.

Labels used throughout:
- **[sourced]**: a fact taken from the linked source.
- **[derived]**: arithmetic shown here, from sourced or stated inputs.
- **[assumption]**: a modelling choice with a sweep range. Never presented as measured.

The numerical results come from two scripts, which can be rerun with `uv run --no-project --with numpy --with scipy python -I <script>`:
- `C:\Users\cezar\AppData\Local\Temp\claude\a0115671c57a7622\b3ba5792-41ee-4635-b6ff-32d0badfae54\scratchpad\obs\obs_calc.py`
- `C:\Users\cezar\AppData\Local\Temp\claude\a0115671c57a7622\b3ba5792-41ee-4635-b6ff-32d0badfae54\scratchpad\obs\obs_calc2.py`

They are exact Binomial calculations for errors and Normal calculations for mean log-latency, with prior (0.85, 0.11, 0.04). They are not in the repo; copy them into `scripts/` if they are to be kept.

## Summary table (recommended Iteration-1 values)

| Parameter | Draft | Recommended | Basis | Confidence | Sweep |
|---|---|---|---|---|---|
| Decision window W | (implicit) | 5 min | Argo Rollouts example analysis interval and Prometheus window are both 5m; Flagger metric interval is 1m; SRE workbook example canary lasts 30 min [sourced] | Medium | 1, 5, 15 min |
| Service rate λ | (implicit) | 100 req/s | RCAEval demo load 10–200 req/s [sourced]; Wikipedia 2008 about 50,000 req/s at the edge [sourced, dated]. 100 req/s is an assumed mid-size service | Low (assumption) | 10, 30, 100, 300, 1000 req/s |
| R = λ·W | 1e5 | **3e4** (100 req/s × 300 s) | [derived]. The draft 1e5 equals 333 req/s at 5 min. It makes the 1% stage conclusive (see below) | Medium (as a design choice) | 1e4, 3e4, 1e5 |
| Baseline 5xx p0 | 0.1% | 0.1% (keep) | Below the Flagger default 99% success gate and the Google SRE 99.9% SLO example; Wikimedia SLO 98.5% is a ceiling [sourced]. No public measured per-request rate [gap] | Low | 0.02%, 0.1%, 0.5% |
| Regression error rate | 0.5% (×5) | **0.3% (×3)** | [assumption]. Chosen so the 1% stage is informative but not conclusive. ×2–×10 grid from earlier notes | Low | ×2, ×3, ×5, ×10 |
| Critical error rate | 5% (×50) | 5% (keep, as a conservative lower bound) | SRE workbook defect example fails 20% of requests; Cloudflare 2019 lost 80% of traffic (global 502s) [sourced]. 5% sits at the mild end | Medium | 5%, 20%, 50% |
| σ_log (per-request) | 0.5 | **1.0** | [derived] from p99/p50 ratios: σ = ln(p99/p50)/2.326. A ratio of 3 gives σ 0.47, 10 gives 0.99, and 100 gives 1.98 (Tail at Scale example). Production tails are heavy, so 0.5 is optimistic | Low–medium | 0.5, 1.0, 1.5 |
| Regression latency shift | +10% | **+5%** (δ = ln 1.05 = 0.049) | SRE workbook uses "10% longer" as its example of a subtle regression; Kayenta's example `allowedIncrease` 1.1 treats ≤10% as tolerated [sourced]. +5% at σ = 1 keeps 1% inconclusive | Low | +5%, +10%, +20% |
| Critical latency shift | +100% | +100% (keep) | Kayenta example `criticalIncrease` 1.5; SRE workbook "10 times the latency" example [sourced]; RCAEval memory fault gave +170% at the faulty service (earlier own analysis) | Medium | +50%, +100%, ×10 |
| Window drift τ (new) | none | 0 in the planning model, 0.02 in the evaluation simulator | [assumption]. Window-level noise on mean log-latency that does not shrink with n. Earlier own analysis found healthy baselines shift a lot between runs in RCAEval | Low | 0, 0.01, 0.02, 0.05 |
| Bins | z {<2, 2–4, >4} per signal | **{normal: p > 0.0228; elevated: flagged, magnitude below the midpoint; severe: flagged, magnitude at or above the midpoint}** | Draft z>4 saturates, so regression and critical merge at high n (shown below) [derived]. Kayenta classifies by effect-size ratio, not by z [sourced] | High (that the draft must change) | Cuts at z 1.64/2/2.33; 3–4 bins |
| n_min (no data) | unspecified | Not needed for errors if exact Binomial p-values are used. Use a no-data symbol only if n_c < 50 (about 30 s of traffic at 1% and 100 req/s) | [derived] below | Medium | 20, 50, 100 |
| Errors ⟂ latency given h | yes | Yes in the planning model; correlated through shared drift in the evaluation simulator | [assumption + reasoning] | Medium | correlation 0, 0.3, 0.6 |

## Window length, request rate and R

### Takeaway
R = λ·W. No source gives a canonical rate for a "canary-using service"; the cited rates range from about 10 req/s (demo benchmarks) to 50,000 req/s (Wikipedia's edge in 2008). For tools, 1-minute and 5-minute analysis windows are the norm. The R that makes the 1% stage "informative but not conclusive" depends on σ_log and the effect sizes. With σ = 1, regression ×3 and +5%, R ≈ 3e4 (100 req/s for 5 min) gives a 1% detection probability of about 18% per window and about 71% at 5%. The draft R = 1e5 with σ = 0.5 detects a regression with probability 1.000 at 1% in one window, which makes "hold" pointless.

### Cited Findings
- Flagger's builtin metrics use `interval: 1m`, `request-success-rate` `thresholdRange.min: 99` ("non 5xx responses", percent) and `request-duration` P99 `max: 500` ms. The docs say nothing about minimum request counts or no-data handling — [Flagger metrics docs](https://docs.flagger.app/usage/metrics)
- The Argo Rollouts example AnalysisTemplate:
  - uses `interval: 5m`, `successCondition: result[0] >= 0.95` and `failureLimit: 3`;
  - computes the success rate with `irate(...[5m])`;
  - pairs it with canary steps setWeight 20/40/60/80, each followed by `pause: {duration: 10m}`.

  — [Argo Rollouts analysis docs](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)
- The Google SRE workbook's timeline example is "A canary is deployed to 5% of the population; the canary duration is 30 minutes". It also says "Terminating a canary deployment after receiving just a handful of queries doesn't provide a useful signal" and "make sure the intervals of your metrics are either the same as or less than your canary duration". It gives no numeric sample-size rule — [SRE Workbook, Canarying Releases](https://sre.google/workbook/canarying-releases/)
- RCAEval generated load at "10–200 requests per second across all services" — [RCAEval arXiv 2412.17015](https://arxiv.org/html/2412.17015v5) (via earlier notes)
- In 2008 a Wikipedia performance engineer reported 50,000 HTTP requests per second, 200 application servers and 70 Squid cache servers. This is dated — [Data Center Knowledge 2008](https://www.datacenterknowledge.com/archives/2008/06/24/a-look-inside-wikipedias-infrastructure)
- A 2019 SREcon deck lists about 17 billion pageviews per month and about 350k database qps for Wikimedia (search snippet; not read in full) — [SREcon19 EMEA slides](https://www.usenix.net/sites/default/files/conference/protected-files/srecon19emea_slides_mouzeli.pdf)
- No current Wikimedia appserver request rate was readable; the Grafana "Appserver RED k8s" dashboard holds it — [Phabricator T416540](https://phabricator.wikimedia.org/T416540)
- Netflix's sequential test detected a PlayDelay regression after about 65 s and a play-start failure bug in about 11 s. These are high-traffic services — [arXiv 2205.14762](https://ar5iv.labs.arxiv.org/html/2205.14762) (via earlier notes)

### Inferences
- **[derived] R for each window and rate:**

  | λ (req/s) | 1 min | 5 min | 15 min |
  |---|---|---|---|
  | 10 | 600 | 3,000 | 9,000 |
  | 100 | 6,000 | 30,000 | 90,000 |
  | 333 | 2e4 | 1e5 | 3e5 |
  | 1,000 | 6e4 | 3e5 | 9e5 |

  The draft R = 1e5 corresponds to 333 req/s with 5-min windows, a plausible mid-size service. It is not "wrong" as traffic. It is wrong in combination with σ = 0.5 and a +10% shift, because that combination makes the 1% stage conclusive.
- **[derived] Required canary requests per window (closed form, Normal approximation):**
  - Latency, for E[z] = 2: n = (2σ/δ)². With δ = ln 1.10 = 0.095, n = 110 at σ = 0.5 and 440 at σ = 1.0. With δ = ln 1.05 = 0.049, n = 420 at σ = 0.5 and 1,680 at σ = 1.0.
  - Errors, for E[z] = 2: n = 4·p0/(p_r − p0)². With p0 = 0.1%: n = 4,000 for p_r = 0.2%, 1,000 for p_r = 0.3%, and 250 for p_r = 0.5%.
  - The 1% stage is "informative but not conclusive" when n_c = 0.01·R sits below these n, so that E[z] is roughly 0.5–1.5. Higher stages then cross z = 2 (5–10%) and z = 4 (25%+).
  - With σ = 1, δ = ln 1.05 and p_r = 0.3%, that gives 0.01·R ≈ 300, so **R ≈ 3e4**.
- **[derived] Worked per-stage detection probabilities.** "det" is P(at least one signal is flagged, p ≤ 0.0228) in one window. FA is the same for a healthy release. Error bins use exact Binomial p-values.

  | Config | Stage | n_c | FA | det regression | det critical | I(H;O) bits (H = 0.735) |
  |---|---|---|---|---|---|---|
  | **Draft** R 1e5, σ 0.5, ×5, +10% | 1% | 1,000 | 0.041 | **1.000** | 1.000 | 0.685 |
  | | 5% | 5,000 | 0.036 | 1.000 | 1.000 | 0.612 (saturated bins) |
  | **Recommended** R 3e4, σ 1, ×3, +5% | 1% | 300 | 0.026 | **0.179** | 1.000 | 0.270 |
  | | 5% | 1,500 | 0.041 | 0.711 | 1.000 | 0.452 |
  | | 10% | 3,000 | 0.034 | 0.919 | 1.000 | 0.591 |
  | | 25% | 7,500 | 0.044 | 1.000 | 1.000 | 0.713 |
  | | 50% | 15,000 | 0.042 | 1.000 | 1.000 | 0.731 |
  | Recommended at R 1e4 | 1% / 5% / 10% / 25% | 100 / 500 / 1e3 / 2.5e3 | about 0.03 | 0.100 / 0.338 / 0.562 / 0.875 | 1.000 | 0.250 / 0.307 / 0.383 / 0.554 |
  | Recommended at R 1e5 | 1% / 5% / 10% | 1e3 / 5e3 / 1e4 | about 0.04 | 0.562 / 0.991 / 1.000 | 1.000 | 0.383 / 0.674 / 0.726 |
  | Recommended + τ 0.02 in truth (planning model unaware) | 1% / 10% / 50% / 100% | 300 / 3e3 / 1.5e4 / 3e4 | 0.033 / 0.100 / 0.240 / 0.305 | 0.192 / 0.895 / 1.000 / 1.000 | 1.000 | — |

- **[derived] Posterior after one "all normal" window.** Draft at 1%: (1.000, 0.000, 0.000). One quiet window is conclusive, so hold has no value. Recommended: (0.915, 0.085, 0.000) at 1%, (0.974, 0.026, 0.000) at 5% and (0.993, 0.007, 0.000) at 10%. Holding or advancing to 5% is a real trade-off.
- **[derived] Critical faults are caught in one window at every stage under every configuration tried.** The P-matrix difference between policies will come entirely from regressions. This is realistic: Netflix's crash-type bug was caught in 11 s. It does mean "critical" mainly tests whether a policy rolls back immediately. To make critical non-trivial, a sweep point with critical at +20% latency and ×5 errors, or a latent-onset critical, would be needed **[assumption]**.
- **[derived] Hold versus progress.** At 1% (recommended), holding 6 windows gives P(regression flagged at least once) ≥ 0.9. Over those 6 windows, a healthy release raises at least one flag with probability 0.305. Advancing to 5% gets 0.81 detection in a single window at 5× the exposure. That is the value-of-information trade-off the POMDP should resolve and QMDP cannot. With the draft values, every stage has detection probability 1.0, so the trade-off vanishes. That would trip the plan's early-warning check "Does SARSOP's policy ever hold?".
- **Recommendation:** treat R as the main difficulty knob, and report results at R ∈ {1e4, 3e4, 1e5} with 3e4 as the headline. Express R in the paper as "100 req/s service, 5-min windows".

### Gaps
- No public source gives request rates for typical canaried mid-size services, so the 100 req/s figure is an assumption.
- I could not read a current Wikimedia appserver rate.
- I did not find Netflix's or Google's per-service QPS.

## Baseline 5xx rate

### Takeaway
Keep p0 = 0.1% as an assumption, swept over 0.02%–0.5%. It is consistent with every gate and SLO found, all of which are ceilings rather than measurements. Real healthy windows in demo benchmarks show near-zero errors.

### Cited Findings
- Flagger's default gate requires a ≥99% non-5xx success rate (so 5xx ≤ 1%) per 1-minute interval — [Flagger metrics](https://docs.flagger.app/usage/metrics)
- The Argo example requires a ≥95% success rate — [Argo Rollouts analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)
- A Wikimedia Pyrra SLO targets 98.5% over 4 weeks — [Wikimedia Pyrra config](https://doc.wikimedia.org/puppet/puppet_classes/profile_3A_3Apyrra_3A_3Afilesystem_3A_3Aslos_3A_3Aabstract_wikipedia.html) (via the data-sources report)
- The SRE workbook recommends excluding 4xx from canary evaluation and calls HTTP return codes and latency the best canary metrics. Its footnote: a canary fraction equal to (actual availability − SLO) can run non-stop — [SRE Workbook](https://sre.google/workbook/canarying-releases/)
- **[own analysis, earlier notes]** RCAEval Online Boutique healthy `frontend_error` was 0 in 99.72–100% of 1-s samples — [Zenodo 13305663](https://zenodo.org/records/13305663)

### Inferences
- **[derived]** At p0 = 0.1% and n_c = 300, the expected number of healthy errors is 0.3 per window, so P(0 errors) = 0.741. The error signal at 1% is mostly a "0 vs ≥3 errors" test (with exact p-values, the flag threshold is k ≥ 3 at n = 300). That is realistic and good: it makes low stages weakly informative.
- If p0 were 0.01%, n_c·p0 would be 0.03 and any single error would be significant. The error signal would then become a near-binary "any error" detector with very low false-alarm rate. This regime suits services with very clean baselines, and is one reason to sweep p0.
- Express regression and critical as multiplicative effects on p0 (regression ×k) **or** as absolute rates (critical fixed at 5–20%). A critical bug breaks a code path regardless of baseline, so absolute is more natural for critical **[assumption]**.

### Gaps
- No public per-request production 5xx rate was found. NASA-HTTP or WorldCup98 (1990s static servers) remain the only fit sources; that is Iteration 2 work.

## Regression and critical effect sizes (errors and latency)

### Takeaway
The best citable anchors are Kayenta's documented example ratio thresholds:
- `allowedIncrease` 1.1, so a ≤10% increase is tolerated, i.e. not "High";
- `criticalIncrease` 1.5, so ≥50% fails the canary.

The SRE workbook's own examples are "10% longer", "20% errors" and "10 times the latency". These support:
- **regression = a subtle change at or below the tool's tolerance band:** latency +5–10%, errors ×2–×5;
- **critical = a large change:** latency ≥ +50–100%, errors 5–100%.

The draft's critical values (5%, +100%) are defensible. Its regression values are on the easy side given the other parameters.

### Cited Findings
- Kayenta canary config:
  - `effectSize.allowedIncrease` defaults to 1.0 ("ratio threshold for High classification") and `criticalIncrease` defaults to 1.0. The documented example uses `"allowedIncrease": 1.1`, `"criticalIncrease": 1.5`, `"critical": true`.
  - `outliers.outlierFactor` defaults to 3.0 (IQR multiplier).
  - `nanStrategy` defaults to `remove`.

  — [Spinnaker canary-config](https://spinnaker.io/docs/guides/user/canary/config/canary-config/)
- The Kayenta judge uses Mann-Whitney U with a 98% CI and a tolerance of ±0.25×|Hodges-Lehmann estimate| — [Spinnaker judge](https://spinnaker.io/docs/guides/user/canary/judge) (via earlier notes)
- SRE workbook examples:
  - the sample app is made to "return errors for 20% of requests" and "5% of requests take at least two seconds";
  - "we serve 20% errors for 5% of traffic, resulting in a 1% overall error rate";
  - "what if a request takes 10% longer, or the system requires 10% more memory?" versus "10 times the latency".

  — [SRE Workbook](https://sre.google/workbook/canarying-releases/)
- Cloudflare, 2 July 2019:
  - a WAF rule change was pushed globally "without a staged rollout";
  - customers saw "a 502 error page when visiting any Cloudflare domain";
  - "we had lost 80% of our traffic";
  - the first page came 3 minutes after the deploy, and the outage lasted 27 minutes.

  This is a real "critical" example: an error rate near 100% on affected paths — [Cloudflare blog](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/)
- Netflix PlayDelay regression: median +11 to +255 ms and p75 +51 to +635 ms at 0.99 confidence — [arXiv 2205.14762](https://ar5iv.labs.arxiv.org/html/2205.14762) (via earlier notes)
- Perfherder (Mozilla CI):
  - triggers alerts with a two-sample t-test comparing at least 12 preceding revisions against the current one plus up to 11 subsequent ones, and fires if the magnitude passes a fixed threshold;
  - Table 1: of 3,912 alert summaries, 2,203 (56.31%) were true, 488 (12.47%) false and 1,221 (31.21%) uncertain;
  - the paper reports **no magnitude distribution**; the CSVs on Zenodo would be needed.

  — [arXiv 2503.16332](https://arxiv.org/html/2503.16332v1)
- **[own analysis, earlier notes]** RCAEval memory stress gave adservice latency +170% and frontend +30%; CPU stress gave +1% — [Zenodo 13305663](https://zenodo.org/records/13305663)

### Inferences
- **Regression:**
  - +10% is the canonical example of a subtle regression (SRE workbook) and sits exactly at Kayenta's example tolerance (1.1). It is therefore a sensible "regression" magnitude in *intent*.
  - Under σ = 0.5 and R = 1e5 it gives latency z ≈ 6 at 1% (0.0953·√1000/0.5). That makes the regression obvious at the first stage, which is unrealistic given that real tools treat ≤10% as within tolerance.
  - So either keep +10% and raise σ to 1.0–1.5 and/or cut R, or use +5% with σ = 1.0.
  - The recommendation is +5% with σ = 1.0 and R = 3e4, with a sweep over +5/+10/+20%.
- **Regression errors:** ×3 (0.3%) is preferred over ×5 for the same reason. Sweep ×2–×10.
- **Critical:** keep 5% and +100%; add a 20% sweep point (the SRE example). A higher critical rate only makes critical easier, and it is already detected at 1% with probability 1.0.

### Gaps
- No public distribution of production regression magnitudes was found. The Perfherder magnitudes require downloading the Zenodo CSVs (Iteration 2).
- I did not open the Uber paper (arXiv 1905.10493) or AnoMod in this pass.

## σ_log of per-request latency, and using mean log-latency rather than p99

### Takeaway
No source reports a fitted σ for production web latency. Derive it from p99/p50 ratios: σ = ln(p99/p50)/z_0.99, where z_0.99 = 2.326. A ratio of 3× gives σ 0.47, 5× gives 0.69, 10× gives 0.99, and Dean–Barroso's 10 ms/1 s example gives 1.98. Recommend **σ = 1.0** as the default, swept over {0.5, 1.0, 1.5}.

Use mean log-latency, which is a sufficient statistic for a log-normal location shift, not p99. The SE of p99 is about 6× worse.

### Cited Findings
- Mielke argues ERP response times are generically log-normal. The abstract gives no fitted σ — [arXiv cs/0404035](https://arxiv.org/abs/cs/0404035)
- Hoverfly derives log-normal μ and σ from the median and mean of production response times. The formulas follow from median = e^μ and mean = e^(μ+σ²/2) — [Hoverfly log-normal delays](https://docs.hoverfly.io/en/latest/pages/tutorials/basic/delays/lognormal/lognormal.html)
- Tail at Scale: "10 ms typical, 1 s p99" server example — [Acolyer summary](https://blog.acolyer.org/2015/01/15/the-tail-at-scale/) (via earlier notes)
- The Flagger default p99 gate is 500 ms — [Flagger metrics](https://docs.flagger.app/usage/metrics)
- Mixed evidence on whether latency is log-normal (mixtures, phase-type distributions) — see `telemetry_data_and_modelling.md` §3

### Inferences
- **[derived]** σ = ln(r)/2.326: r = 2 → 0.30, r = 3 → 0.47, r = 5 → 0.69, r = 10 → 0.99, r = 100 → 1.98.
  - A service with p50 = 100 ms and p99 = 500 ms (Flagger's default gate) implies σ ≈ 0.69 if p50 ≈ 100 ms. That p50 is an assumption.
  - A heavy-tailed service gives σ ≥ 1.
  - Draft σ = 0.5 corresponds to p99/p50 ≈ 3.2, a light tail.
- **[derived]** SE of mean log-latency = σ/√n. For a log-normal, the p99 sample SE ≈ 597/√n ms against the median's 63/√n ms at median 100 ms and σ 0.5 (earlier notes). Mean log-latency is the MLE of the location shift and the right planning statistic. Mixtures and heavy tails make the real per-request σ of log-latency larger, and the mean-of-log more robust than p99.
- Larger σ is the cleanest lever to make detection hard without changing the effect sizes.

### Gaps
- No measured σ. Fit it on Alibaba v2021 `rt` or Azure Functions 2021 durations in Iteration 2.

## Bin thresholds and number of bins

### Takeaway
z = 2 for "elevated" is conventional and close to Kayenta's 98% CI (z = 2.33). **The draft's z > 4 "severe" bin is the wrong design**: z grows with √n, so at 5%+ the regression also lands in z > 4. Regression and critical then become indistinguishable, and I(H;O) plateaus at 0.610 bits instead of H = 0.735.

Fix: flag on a p-value, then split flagged windows by **estimated effect magnitude**:
- errors: p̂ ≥ √(p_r·p_c), the geometric midpoint;
- latency: δ̂ ≥ (δ_r + δ_c)/2.

This mirrors Kayenta's `allowedIncrease` / `criticalIncrease` ratio split. It restores I(H;O) to 0.731 at 50%. Keep 3 levels per signal: 9 symbols, plus a no-data symbol if needed.

### Cited Findings
- Kayenta classifies High/Low by a 98% CI outside a tolerance band and uses separate effect-size ratios for High and critical — [Spinnaker judge](https://spinnaker.io/docs/guides/user/canary/judge); [canary-config](https://spinnaker.io/docs/guides/user/canary/config/canary-config/)
- Likelihood-ratio quantisers are optimal for Ali-Silvey distance and decentralised detection — [Tsitsiklis 1993, MIT DSpace](https://dspace.mit.edu/handle/1721.1/3163?show=full) (via earlier notes)
- Hoey & Poupart: observations that induce the same conditional plans can be merged without loss — [IJCAI 2005](https://mlanthology.org/ijcai/2005/hoey2005ijcai-solving) (via earlier notes)

### Inferences
- **[derived]** One-sided tails: P(z ≥ 2) = 0.0228 and P(z ≥ 4) = 3.17e-5. A two-sided 98% CI corresponds to z = 2.326.
- **[derived] Saturation evidence:**
  - With draft z-bins at R 1e5, P(severe | regression) = 0.98 at 1% and 1.00 at 5%+, the same as for critical.
  - With recommended parameters, P(severe | regression) = 0.003 / 0.057 / 0.205 / 0.823 / 0.999 at 1/5/10/25/50%.
  - With magnitude-gated bins, P(severe | regression) ≤ 0.013 at every stage and P(severe | critical) = 1.000.
- **[derived] Mutual information against bins per signal**, recommended parameters, equally spaced z cuts:

  | Stage | 2 bins | 3 bins | 4 bins | 6 bins | 61 bins (reference) |
  |---|---|---|---|---|---|
  | 1% | 0.268 | 0.289 | 0.320 | 0.320 | 0.334 |
  | 5% | 0.389 | 0.472 | 0.523 | 0.532 | 0.556 |
  | 10% | 0.495 | 0.592 | 0.629 | 0.654 | 0.668 |

  So 3 bins capture about 85–89% of the fine-grained information and 4 bins about 94–96%. This uses z-cut bins, which saturate at higher stages; magnitude-gated 3-bin symbols reach 0.713–0.731 at 25–50%.
- **Recommended procedure:** compute I(H;O | c) for candidate cut sets at each stage. Choose the smallest alphabet with ≥90% of the 61-bin reference at the 1–10% stages, where decisions are hard. Report the table above in the paper.
- **Use exact Binomial tail p-values, not the Normal z, for errors.** At small n_c·p0, the Normal z is badly miscalibrated:
  - at n = 10, a single error gives z = 9.9;
  - at n = 100, P(z ≥ 2 | healthy) is 0.095 rather than 0.023.

  Exact-p bins keep the false-alarm rate at or below the nominal level (0.0036–0.0175 for n = 50–500).

### Gaps
- No source prescribes the number of bins. The I(H;O) procedure is the defensible substitute.

## No-data threshold n_min

### Takeaway
With exact p-value bins, the error signal is well defined at any n ≥ 1. It is simply weak, because P(0 errors) is high under all non-critical states, and the Bayes update handles that correctly. A "no-data" symbol is only needed:
- when the window has so few requests that latency is uninformative and errors cannot reach significance (n_c < 50, exact flag threshold k ≥ 2), or
- for modelling dropped telemetry.

Set n_min = 50, swept over 20–100. With R = 3e4 and stages ≥ 1% (n_c ≥ 300), the no-data symbol never occurs in the planning model. Keep it for the low-traffic sweep (R = 1e4 at 1% gives n_c = 100) and for evaluation with telemetry dropouts.

### Cited Findings
- Kayenta fails a run on 50% Nodata, and its `nanStrategy` defaults to `remove` — [Spinnaker judge](https://spinnaker.io/docs/guides/user/canary/judge); [canary-config](https://spinnaker.io/docs/guides/user/canary/config/canary-config/)
- Flagger's docs say nothing about no-data behaviour — [Flagger metrics](https://docs.flagger.app/usage/metrics)
- SRE workbook: "just a handful of queries doesn't provide a useful signal" — [SRE Workbook](https://sre.google/workbook/canarying-releases/)

### Inferences
- **[derived]** For p0 = 0.1%, the exact threshold k for p ≤ 0.0228 is 1 at n = 10–20, 2 at n = 50–200 and 3 at n = 300–500.
- **[derived]** P(0 errors) for healthy / regression (0.3%) / critical (5%):
  - n = 50: 0.951 / 0.861 / 0.077;
  - n = 100: 0.905 / 0.740 / 0.006.

  Even at n = 50 a critical fault is visible. n_min therefore matters little for critical and is mainly a fidelity choice.
- **[derived]** Latency SE at σ = 1: 0.14 at n = 50 and 0.10 at n = 100. Only critical (δ = 0.69) is detectable there.

### Gaps
- No industry tool documents a minimum request count that I could find.

## Conditional independence of errors and latency

### Takeaway
Assume conditional independence given h in the planning model. It is the standard naive factorisation and keeps O analytic. Real windows violate it in two ways, both left to the evaluation simulator:
- shared window-level drift (load or incidents move both signals);
- mechanism coupling (timeouts are both slow and errors; fail-fast errors are fast and pull mean latency down).

### Cited Findings
- SRE workbook: canary and control share backends, so a failing check is not always the canary's fault — [SRE Workbook](https://sre.google/workbook/canarying-releases/)
- **[own analysis, earlier notes]** RCAEval latency lag-1 autocorrelation is 0.98–0.997 at 1 s, and baselines shift run-to-run — [Zenodo 13305663](https://zenodo.org/records/13305663)

### Inferences
- **[assumption]** Evaluation simulator: a shared window effect ε_t ~ AR(1) with ρ ≈ 0.7–0.9 at 5-min windows, adding τ·ε_t to log-latency and a multiplicative Gamma factor (NB shape k) to the error rate, with correlation 0–0.6 between them.
- **[derived] Why τ matters.** If the truth has τ = 0.02 (2% window-level drift in mean log-latency) and the planning z uses σ/√n only, the healthy false-alarm rate climbs with stage: 0.033 at 1%, 0.100 at 10%, 0.240 at 50% and 0.305 at 100%. Holding no longer helps, because the noise doesn't average down within a window.
  - If the drift is real, the planning model should use SE = √(σ²/n + τ²). Equivalently, cap |z| at about δ/τ.
  - Canary-minus-control differencing removes the shared part of the drift, so τ is only the canary-specific residual.
  - This is the strongest reason the draft's "knowable" 1% stage is unrealistic: real canary analysis is noise-floor-limited, not √n-limited.
- **Over-dispersion.** Per-window error counts are expected to be NB/Beta-Binomial. Wikimedia rollback counts show dispersion ≈ 1.4 (earlier notes), and Netflix declines Poisson assumptions. Iteration 1 can use the Binomial. If counts are over-dispersed, inflating the error-z variance by the dispersion factor φ (sweep 1, 1.5, 3) is the cheap planning-side correction. Fit φ on NASA-HTTP in Iteration 2.

### Gaps
- No public measurement of error–latency correlation in canary windows. No measured τ for canary-minus-control.

## Overall verdict on detection difficulty

### Takeaway
**The draft values make the problem trivial.** Regression detection probability is 1.000 at 1% in one window, a single quiet window yields posterior (1, 0, 0), and the z > 4 bin cannot tell regression from critical. This would trip the plan's "does SARSOP ever hold?" and "policies tie" early-warning checks.

The recommended set gives per-window regression detection of 0.18 → 0.71 → 0.92 → 1.0 across stages 1/5/10/25%, with false-alarm rates of 0.026–0.044. That is a genuine hold-versus-progress trade-off:
- R = 3e4 (100 req/s × 5 min);
- σ_log = 1.0;
- p = 0.1% / 0.3% / 5%;
- δ = +5% / +100%;
- exact-p flags with magnitude-gated severe bins.

### Cited Findings
- See the sections above; all numbers are [derived] from the scripts named at the top.

### Inferences
- **Sweep axes that move difficulty most:** R (or λ), σ_log and the regression multiplier. Report policy-gap curves against R ∈ {1e4, 3e4, 1e5}, so the paper can show where the POMDP advantage appears and vanishes. "Too easy" is R ≥ 1e5 with σ 0.5. "Too hard" is R ≤ 1e4, where even 25% detects only 0.875.
- Critical stays trivially detectable at every stage under every setting tried. Mention this honestly, or add a latent-onset critical.

### Gaps
- All "difficulty" conclusions are conditional on the i.i.d. planning model. The evaluation with τ, φ and AR(1) is untested here.
