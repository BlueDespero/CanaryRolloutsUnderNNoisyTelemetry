# Justifying the prior and reward/cost parameters of the canary-rollout POMDP

Conventions. **[S]** = sourced fact (URL given). **[D]** = derivation (arithmetic shown, from [S] inputs plus stated assumptions). **[F]** = free design choice: not determined by evidence, must be swept. AFDM = Kochenderfer, Wheeler, Wray, *Algorithms for Decision Making* (local `docs/dm.pdf`, PDF page = printed page + 22). DMU15 = Kochenderfer 2015 (https://web.stanford.edu/group/sisl/public/dmu.pdf, PDF page = printed + 26). Draft values under review are from the Iteration 1 "Parameters" section of the plan (`ticklish-waddling-hopper.md`).

## Summary: normalisation scheme, parameter table and recommended changes

### Takeaway
Do the accounting in one physical unit, the **full-outage minute (FOM)**: one minute in which 100% of the service's requests fail. A 99.9% / 30-day SLO allows 43.2 FOM, so every cost is also "percent of the monthly error budget". Then divide everything by the cost of a critical release reaching 100% (DMU15 §3.1.6 normalisation, worst outcome = −1). Done this way, the per-step exposure coefficient, the residual-exposure charge and the regression:critical ratio stop being free numbers. They follow from three physical inputs: the excess failure fraction per health state, the time-to-mitigate at 100%, and the step length Δ. The draft's **+1 healthy reward is the main inconsistency**. Under the draft structure (+1 on completion, 0 on rollback), a false rollback effectively costs 1.01, the same as shipping a critical bug, so the "−0.01" is cosmetic. The **regression = −0.3** value is defensible only if regressions are mitigated within about 4 hours. Linear error-budget accounting with realistic slow detection gives roughly 2–4× the critical cost.

### Unit system (recommended)
- **Physical unit [D].** 1 FOM = 1 minute × 100% of requests failing. Budget of a 99.9% / 30-day SLO = 0.001 × 30 × 24 × 60 = **43.2 FOM** ([SRE Workbook, Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/): "a 100% outage would consume 140% of the 30-day budget in that hour", i.e. 60/43.2 = 1.39).
- **Exposure cost of one step [D].** cost(h, c) = share_c × s_h × Δ FOM. Here s_h is the *excess* failing-request fraction of health state h over healthy. This is the Google SRE Workbook's "impact proportional to canary fraction × failure rate" (see the existing note `canary_domain_and_baselines.md`, line 45).
- **Dollar bridge [S, survey, order of magnitude].** 1 FOM ≈ $5,000–5,600. ITIC 2024: one hour of downtime costs > $300,000 for > 90% of mid-size and large firms, i.e. ≥ $5,000/min ([ITIC 2024 Part 1](https://itic-corp.com/?p=3152)). Gartner (Lerner, 16 Jul 2014): $5,600/min, an average extrapolated from surveys; widely re-cited ([Atlassian](https://www.atlassian.com/incident-management/kpis/cost-of-downtime)) and called an "urban legend" by EMA ([EMA](https://www.enterprisemanagement.com/product/the-modern-it-outage-costs-causes-and-cures/)). Use dollars **only** to place engineer-time costs (false rollback, hold) on the same axis. Never present them as measured.
- **Solver scale [D].** Divide every FOM figure by C_crit = s_crit × T_crit,100 (the FOM burned by a critical release that reaches 100%), so that critical-at-100% = −1, as in DMU15 §3.1.6 ("The highest cost outcome is collision, and so we set U(c1) = −1 and normalize the other utilities with respect to this outcome"). Positive rescaling leaves the optimal policy unchanged: utility is "unique up to a positive affine transformation" (AFDM §6.2, p. 113). **Caution (mine):** with absorbing terminals, *adding* a constant to every per-step reward is **not** policy-preserving, because it changes how attractive termination is. Only multiply.

### Baseline numbers used below (all labelled)
- Δ = 10 min **[F, justified below]**.
- Excess failure fractions from the plan's telemetry: s_crit = 5% − 0.1% = 0.049 and s_reg = 0.5% − 0.1% = 0.004 **[F, plan assumptions]**.
- T_crit,100 = 60 min to mitigate a critical at 100% **[S-anchored]**: incident.io median P1 MTTR is 45–60 min (from the existing report) and DORA's elite failed-deployment recovery time is < 1 h ([Octopus summary of DORA 2024](https://octopus.com/blog/2024-devops-performance-clusters)).
- ⇒ C_crit = 0.049 × 60 = **2.94 FOM** (6.8% of a monthly 99.9% budget, ≈ $15k at $5k/FOM).

### Parameter table

| Parameter | Draft | Recommended baseline | Unit / normalisation | Derivation chain | Key sources | Confidence | Sweep |
|---|---|---|---|---|---|---|---|
| Step length Δ | 5–15 min | **10 min** | minutes | Between Argo's 5 m metric interval and Kayenta's 60 m; long enough that a 1% stage sees ≳10³ requests at R≈10⁵/window; shorter than the Workbook's fastest page window (1 h) | Flagger 1 m default; Argo 5 m; Kayenta 60 m × 3; AWS ≥1 h one-box bake | Medium | {5, 15, 60} min (R scales with Δ) |
| Prior P(H,R,C) at 1% | 0.85/0.11/0.04 | **keep 0.85/0.11/0.04** | probability | P(bad)=1−(1−p)^k; p≈0.1–0.2% (Meta) ⇒ k≈80–160 changes; between DORA elite 5% and high 20% | Meta 400K diffs; IBM 2.1%; DORA 2024; Wikimedia 49.4% | Low–medium (definition-dependent) | P(bad) ∈ {0.02, 0.05, 0.15, 0.25, 0.5} |
| Critical share of bad, q = P(C)/P(bad) | 0.27 | **0.27 (keep)** | fraction | Teams: 1 sev-0 + ~30% sev-1, rest sev-2 among 152 high-sev incidents ⇒ ≈0.3 *of incident-grade* bad changes; the share of all bad releases is lower (sub-incident regressions never get a sev) | Teams SoCC'22 (secondary); Perfherder | Low | q ∈ {0.1, 0.27, 0.5} |
| Critical reaches 100% | −1 | **−1 (anchor)** | ≡ C_crit = s_c·T_c FOM | 0.049 × 60 = 2.94 FOM | DMU15 §3.1.6; incident.io; DORA | Anchor (definitional) | via s_c ∈ {0.05, 0.2, 1}, T_c ∈ {30, 60, 175} min |
| Regression reaches 100%, ρ = C_R/C_C | −0.3 | **−1.0** (i.e. ρ = 1) | normalised | ρ = (s_r·T_r)/(s_c·T_c) = 0.0816·T_r/T_c; T_r = 18 h (time for burn rate 4 to trip the 10%/3-day ticket alert) + ticket response ⇒ ρ ≈ 2–4 under linear accounting; ρ = 0.3 ⇔ T_r ≈ 3.7 h or convex severity | SRE Workbook Table 5-6 | Low (T_r and linearity unknown) | ρ ∈ {0.1, 0.3, 1, 3} |
| Healthy completion V | +1 | **+0.25** | normalised (≈0.74 FOM) | Revealed preference: V ≥ (P_R·ρ + P_C)/P_H = 0.09 (ρ=0.3) – 0.18 (ρ=1); error-budget equilibrium: ≈ 0.7×43.2 FOM / deploys-per-month ⇒ 0.1–0.34; A/B data: only ~1/3 of shipped ideas improve metrics ⇒ V ≪ C_crit | SRE book ch. 3; Kohavi | Low (free, bounded) | V ∈ {0.05, 0.1, 0.25, 0.5, 1} |
| False-rollback extra cost F | −0.01 | **−0.03** on top of forfeiting V (effective FR cost = V + F ≈ 0.28) | normalised | 2–4 engineer-hours × ~$75–150/h ≈ $150–600 ⇒ 0.03–0.12 FOM ⇒ 0.01–0.04 | Ubuntu false-halt mechanism; DORA lead time | Medium on order of magnitude | F ∈ {0.003, 0.03, 0.1} |
| Hold / delay per step h | −0.002 | **−0.002 (keep) if γ ≥ 0.995**; otherwise drop it and let γ carry delay | normalised per Δ | Attended rollout: 10 min × ~$130–150/h ≈ $25 ⇒ 0.005 FOM ⇒ 0.0017; an automated pipeline is lower; Amazon's multi-day bakes imply h ≲ 2×10⁻⁴ for that org | AWS Builders' Library | Medium (order of magnitude) | h ∈ {0, 2e-4, 2e-3, 1e-2} |
| Per-step exposure k·share·s_h | k free | **k = Δ / C_crit = 10/2.94 = 3.4 per unit s** | normalised per step | critical: 0.167·share (1%: 0.0017; 50%: 0.083); regression: 0.0136·share | SRE Workbook (∝ traffic) | High in form, medium in scale | follows s_h, Δ |
| Residual exposure after rollback | 2 steps if c ≥ 25% | **share_c·s_h·T_rb at every stage, T_rb = 5 min (0.5 step)** | normalised | Automated traffic-shift rollback takes seconds to minutes; incident MTTR (45–60 min) applies to *human-detected* incidents, not to a controller's own rollback; proportional-to-share removes the need for an arbitrary 25% cut-off | Flagger: rollback = route traffic to primary | Medium | T_rb ∈ {0, 5, 30} min |
| Discount γ | ≈0.95 (plan report) | **0.995** (effective horizon 200 steps ≈ 33 h) + `max_steps` | per Δ | With terminal V, γ adds an implicit delay cost (1−γ)·V per step: 0.05 at γ=0.95, V=1 (25× h); 0.00125 at γ=0.995, V=0.25 (≈ h). Keep implicit ≲ explicit, or make γ the only delay cost | AFDM §7.1; SSP (no source fetched) | Medium (reasoned) | γ ∈ {0.95, 0.99, 0.995, 0.999} |
| Stages | {1,5,10,25,50,100} | **keep** | share | Precedents bracket it | Apple, Uber, Slack, Flagger, AWS | High | optional {1,10,50,100} ablation |

### Recommended changes (with reasons)
1. **Healthy completion +1 → +0.25, and say what V means.** Under the draft structure, rolling back a healthy release forfeits V, so the *effective* false-rollback cost is V + F = 1.01, equal to a critical escape. That contradicts the 100:1–1000:1 asymmetry the plan cites. V is bounded below by revealed preference (≈0.1–0.2) and is ≪ 1 by the A/B-testing evidence. Sweep it, because it is the least determined parameter.
2. **Regression −0.3 → derive ρ = (s_r·T_r)/(s_c·T_c) and sweep ρ ∈ {0.1, 0.3, 1, 3}, baseline 1.** Linear error-budget accounting says a slow-burning regression that ships can burn *more* budget than a critical one, because it is detected far later. The draft −0.3 is the special case T_r ≈ 3.7 h.
3. **Residual exposure: drop the "2 steps if ≥ 25%" rule.** Replace it with share × s_h × T_rb at all stages. The incident.io MTTR the earlier report used measures human incident response, not a canary controller's automated traffic shift.
4. **Per-step exposure: fix k = Δ / C_crit** so that k is not a free knob. It is consistent with the terminal cost by construction: critical-at-100% = T_c/Δ = 6 steps of full-share exposure.
5. **False rollback −0.01 → −0.03 explicit**, and report the effective cost V + F.
6. **γ: raise to ≥ 0.99 (baseline 0.995), or set h = 0 and let γ alone carry delay. Never use both at γ = 0.95 with V = 1**, which makes delay cost 25× the stated hold cost.
7. **Critical severity s_c = 0.05 vs cost surveys.** The surveys price *full* outages. With s_c = 0.05, C_crit is ≈ $15k, not the $300k–$800k of ITIC and PagerDuty. Either state that the model's "critical" is a 5%-error partial outage, or sweep s_c ∈ {0.05, 0.2, 1}. Note that this also changes the observation model, which makes detection easier.
8. **Prior:** keep the values, but restate them as "a bundle of ~80–160 changes at p ≈ 0.1–0.2%", widen the sweep to include 0.02 and 0.5, and state that the 0.27 critical share is an upper-ish value taken from incident-grade data.

### Gaps
- No published dollar or FOM value of a deployment or feature was found (see Q2). V stays a bounded free parameter.
- No source measures time-to-detect for sub-incident regressions vs critical bugs. T_r is derived from SRE Workbook alert policy, not measured.

## Q1. Prior P(healthy / regression / critical)

### Takeaway
The draft prior 0.85/0.11/0.04 can stay. Restate it as "a deployment bundle of about 80–160 changes at a per-change bad rate of 0.1–0.2%". That puts P(bad) = 0.15 between DORA's elite (5%) and high (20%) change-failure tiers. The 27% critical share is an incident-grade figure, so it probably overstates the critical share among *all* bad releases.

### Cited Findings
- DORA 2024 clusters, change failure rate / failed-deployment recovery time: elite 5% / < 1 h; high 20% / < 1 day; medium 10% / < 1 day; low 40% / 1 week–1 month. Lead time is < 1 day for elite and 1–6 months for low. Elite is < 20% of organisations — [Octopus summary of DORA 2024](https://octopus.com/blog/2024-devops-performance-clusters). The 2024 report notes the medium/high CFR inversion and a change to how the CFR question was answered — [InfoQ](https://www.infoq.com/news/2024/11/2024-dora-report/); primary: [DORA 2024 PDF](https://services.google.com/fh/files/misc/2024_final_dora_report.pdf) (not opened).
- DORA definition: change fail rate = "The ratio of deployments that require immediate intervention following a deployment" — [dora.dev four keys](https://dora.dev/guides/dora-metrics-four-keys/).
- Meta: "several hundred SEV-causing diffs" among 400K diffs — [Mockus et al., ESEM 2026](https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.93/LIPIcs.ESEM.2026.93.pdf) (via the existing data-sources report).
- IBM: "only 2.1% of the changes are marked as problematic" — [IBM blog](https://www.ibm.com/blog/?p=442493) (via the existing report).
- Wikimedia: 49.4% of trains needed a rollback (existing report; train ≈ 340 patches).
- Teams (152 high-severity incidents): 1 sev-0, ~30% sev-1, the rest sev-2. The summary is an AI-generated talk transcript with internal inconsistencies — [Satarin talk summary](https://asatarin.github.io/talks/2023-01-how-to-fight-incidents); [SoCC'22 summary](https://systemsdistributed.substack.com/p/how-to-fight-production-incidents).

### Inferences
- **[D] Bundle model.** P(bad) = 1 − (1 − p)^k. For P(bad) = 0.15, k = ln(0.85)/ln(1 − p): p = 0.001 ⇒ k = 162; p = 0.002 ⇒ k = 81; p = 0.021 (IBM, which includes non-incident "problematic" changes) ⇒ k = 7.7. Meta's "several hundred / 400K" means p ∈ [0.0005, 0.00225] for 200–900 SEV diffs.
- **[D] Sweep points as bundle sizes.** At p = 0.002: P(bad) = 0.02 ⇔ k ≈ 10; 0.05 ⇔ 26; 0.25 ⇔ 144; 0.5 ⇔ 346 (Wikimedia train).
- **[D/F] Split.** q = P(C)/P(bad) ≈ 0.3 among incident-grade bad changes (Teams). Many perf/error regressions never become sev incidents; Mozilla alone triaged 17,989 perf alerts (existing report). So q over all bad releases is likely < 0.3. Keep 0.04/0.11 (q = 0.27) as a slightly pessimistic baseline and sweep q ∈ {0.1, 0.27, 0.5}.
- The prior's *meaning* has to match the cost model. "Regression" = small excess error/latency (s_r ≈ 0.4%) that does not page; "critical" = page-worthy (s_c ≥ 5%). The Teams sev split is the best available proxy for that page/no-page boundary.

### Gaps
- No source gives P(severity | bad release) for sub-incident regressions.
- The DORA tiers come from a vendor summary; the primary PDF was not opened.

## Q2. Value of shipping a healthy release (V)

### Takeaway
No published method values one deployment in dollars. V is a free parameter, but bounded. Revealed preference (organisations deploy despite P(bad)) gives V ≳ 0.1–0.2 in critical-normalised units. Error-budget equilibrium gives about 0.1–0.34. A/B-testing evidence (most shipped ideas do not move metrics) argues V ≪ C_crit. Baseline 0.25; sweep 0.05–1.

### Cited Findings
- Error budgets as the velocity-reliability exchange rate: "As long as the uptime measured is above the SLO… new releases can be pushed"; releases halt when the budget is spent — [SRE book ch. 3](https://sre.google/sre-book/embracing-risk/). Cost/benefit example: 99.9% → 99.99% is worth 0.09% of revenue — same source.
- Only about one third of ideas tested at Microsoft improved the metrics they were designed to improve; a third were flat and a third negative. Bing is lower, and Kohavi's range is 60–90% of ideas failing, domain-dependent — [Kohavi et al. 2012 RecSys slides](https://ai.stanford.edu/%7Eronnyk/2012-09ACMRecSysNR.pdf); [Bing blog 2013](https://blogs.bing.com/search-quality-insights/2013/08/08/large-scale-experimentation-at-bing).
- Cost of Delay (Reinertsen, *Principles of Product Development Flow*, 2009) is the economic value of completing work sooner rather than later. The maxim is "If you only quantify one thing, quantify the cost of delay" (wording varies by secondary source). Intuitive CoD estimates reportedly differ by up to 50:1 — [Wikipedia: Cost of delay](https://wikipedia.com/wiki/Cost_of_delay); [ProductPlan](https://productplan.com/glossary/cost-of-delay/). WSJF = CoD / job duration — [Learningloop](https://learningloop.io/glossary/cost-of-delay). No numeric CoD per deployment was found.
- AWS accepts ≥ 1 h bake after each one-box stage, ≥ 12 h after the first regional wave, and 4–5 business days to reach all Regions — [AWS Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments).

### Inferences
- **[D] Revealed-preference lower bound.** An organisation that deploys at all (even on a fixed schedule) must have V·P_H ≥ P_R·C_R + P_C·C_C + E[exposure]. Normalised (C_C = 1) with the baseline prior: V ≥ (0.11ρ + 0.04)/0.85, i.e. 0.086 at ρ = 0.3 and 0.18 at ρ = 1. With a canary the realised losses are smaller, so this bound is loose but a bound all the same.
- **[D] Error-budget equilibrium.** If an organisation spends roughly its whole budget (43.2 FOM/month) and about 70% of outages are change-induced (Google, existing notes), the expected failure cost per deploy is 0.7 × 43.2 / N. For N = 30 deploys/month that is 1.0 FOM = 0.34 normalised; for N = 100 it is 0.3 FOM = 0.10. Marginal value ≥ marginal cost puts V around this order.
- **[D] Upper-side argument.** If V were ≥ C_crit, holding would rarely pay and organisations would not accept AWS-style multi-day bakes. The A/B data says the average shipped change has modest value. Hence V ∈ [0.05, 1], baseline 0.25 **[F]**.
- **Structural point (important).** With the draft's terminal structure (+V at 100%-healthy, 0 at RolledBack), a false rollback forfeits V. So V *is* the dominant false-rollback cost, and it also sets the implicit delay cost (1 − γ)·V when γ < 1. An equivalent, arguably cleaner alternative is a pure-cost (stochastic-shortest-path style) model: 0 at completion, rollback-of-healthy cost F + CoD·T_redeploy, explicit per-step delay h. Either way, report the *effective* false-rollback cost.

### Gaps
- No public per-deployment or per-feature dollar value or CoD figure was found (a search for the Black Swan Farming / Maersk CoD case study returned nothing usable).

## Q3. Cost of critical and regression releases reaching 100%; regression:critical ratio

### Takeaway
In FOM, C(h at 100%) = s_h × T_h (excess failure fraction × time until mitigated). Critical bugs page within minutes and are mitigated in about an hour; slow regressions burn below paging thresholds for many hours. So ρ = (s_r T_r)/(s_c T_c) = 0.0816 · T_r/T_c with the plan's error rates. That gives ρ ≈ 0.3 if T_r ≈ 3.7 h, and ρ ≈ 2–4 if detection waits for the SRE Workbook's slow-burn ticket alert. Linear accounting cannot justify −0.3 without a stated detection time. Severity-convex cost (reputation, SLA cliffs) is the argument for ρ < 1. Sweep ρ.

### Cited Findings
- SRE Workbook Table 5-6: 2% budget in 1 h (burn rate 14.4) → page; 5% in 6 h (burn rate 6) → page; 10% in 3 days (burn rate 1) → ticket. "A constant 0.1% error rate uses exactly all of the error budget: a burn rate of 1." Burn rate 1,000 (100% errors) exhausts a 99.9% budget in 43 minutes — [SRE Workbook, Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/).
- ITIC 2024: > $300k/h for > 90% of mid-size and large firms; 41% put it at $1M–$5M+ per hour. A web poll of > 1,000 firms (Nov 2023–Mar 2024), respondents' estimates, excluding litigation — [ITIC 2024 Part 1](https://itic-corp.com/?p=3152); [Part 2 PDF mirror](https://calyptix.com/wp-content/uploads/ITIC-2024-Hourly-Cost-of-Downtime-Survey-Results-Part-2.pdf).
- Gartner 2014: $5,600/min average (secondary attribution; disputed) — [Atlassian](https://www.atlassian.com/incident-management/kpis/cost-of-downtime); [EMA critique](https://www.enterprisemanagement.com/product/the-modern-it-outage-costs-causes-and-cures/).
- PagerDuty: a customer-impacting incident costs "nearly $800,000", with average resolution ≈ 175 min — [PagerDuty](https://www.pagerduty.com/resources/learn/cost-of-downtime/) (via the existing report).
- incident.io: median P1 MTTR 45–60 min — [incident.io](https://incident.io/blog/pagerduty-mttr-benchmarks-alternatives) (via the existing report). DORA elite recovery < 1 h, high/medium < 1 day — [Octopus/DORA 2024](https://octopus.com/blog/2024-devops-performance-clusters).
- Meta: SEV-related operating cost fell 47% when SEVs fell 52%, so cost is roughly linear in incident count — [Mockus et al., TOSEM 2025](https://doi.org/10.1145/3722216) (via the existing report).
- Teams: the time to detect code bugs is larger than for other causes (talk summary; check the paper) — [Satarin](https://asatarin.github.io/talks/2023-01-how-to-fight-incidents).

### Inferences
- **[D] Critical.** s_c = 0.049, burn rate 49 at 99.9%: it trips the 1 h/2% page as soon as the short window fills (minutes), then mitigation takes ≈ 60 min. C_C = 0.049 × 60 = 2.94 FOM = 6.8% of the monthly budget ≈ $15k. If "critical" means a full outage (s_c = 1), C_C = 60 FOM ≈ $300k, which matches ITIC/PagerDuty. That is the case for a s_c sweep.
- **[D] Regression.** s_r = 0.004, burn rate 4: below both page thresholds (14.4 and 6). The 3-day/10% ticket needs 0.1 × 43,200 / 4 = 1,080 min = 18 h of burning. Add a ticket response of 6–24 h and T_r ≈ 24–42 h. Then C_R = 0.004 × 1,440–2,520 = 5.8–10 FOM, so ρ ≈ 2.0–3.4. ρ = 0.3 requires T_r = 0.3 × 2.94/0.004 = 220 min ≈ 3.7 h.
- **[F] Convexity.** Surveys price whole outages; a 0.4% partial degradation may carry little business cost beyond budget burn. A cost ∝ s^α with α > 1 would push ρ down. α is unsourced, so present ρ as a swept parameter {0.1, 0.3, 1, 3} with baseline 1, and say which regime each end represents (convex/fast detection vs linear/slow detection).
- The terminal cost is consistent with per-step exposure: critical-at-100% = T_c/Δ = 6 steps at full share.

### Gaps
- No measured TTD/TTM by severity was found. The Teams paper may have it; its summary does not.

## Q4. Per-step exposure and residual exposure after rollback

### Takeaway
Exposure per step = share_c × s_h × Δ FOM, normalised by C_C, which gives k = Δ/C_C. Residual exposure after an automated rollback is the traffic-shift/drain time (seconds to minutes), not the 45–60 min human MTTR. Charge share_c × s_h × T_rb at every stage with T_rb ≈ 5 min, swept 0–30 min.

### Cited Findings
- Impact ∝ canary fraction × failure rate (SRE Workbook ch. 16, Canarying Releases) — [SRE Workbook](https://sre.google/workbook/canarying-releases/) (quoted in the existing domain note).
- Flagger rollback: when the failed-check counter reaches the threshold, it routes all traffic to primary and scales the canary to zero; time to rollback = interval × threshold — [Flagger deployment strategies](https://docs.flagger.app/usage/deployment-strategies).
- Client software: a Play "halt" stops new installs but existing users keep the version; Apple offers only pause — [Play Console Help](https://support.google.com/googleplay/android-developer/answer/6346149); [Apple](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases/).

### Inferences
- **[D] Normalised exposure per step (Δ = 10, C_C = 2.94).** Critical: 0.167 × share, i.e. 1%: 0.0017; 5%: 0.0083; 10%: 0.017; 25%: 0.042; 50%: 0.083. Regression: 0.0136 × share, i.e. 50%: 0.0068.
- **[D] Ratio check vs the plan's "100:1–1000:1".** One critical step at 1% (0.0017) is about the size of one hold step (0.002). At 50% it is about 40×. Critical-at-100% / hold = 500. That is consistent with the cited range.
- **[D/F] Residual exposure.** The detection lag is already paid inside the policy's own steps, because the policy chooses when to roll back. After the decision, only execution time remains (mesh weight shift ≈ seconds; pod replacement ≈ minutes). T_rb = 5 min ⇒ residual = 0.5 step of exposure, at most 0.042 for a critical at 50%. For client-side or stateful changes (caches, data written), use a larger T_rb (30 min or more) as a sensitivity case. The earlier report's MTTR-based "1–3 steps" conflated incident response with controller rollback.

### Gaps
- No source measures rollback execution time for mesh-based canaries (it is an inference from the mechanism).

## Q5. False-rollback and hold costs

### Takeaway
F (explicit) ≈ 0.01–0.04 normalised (a few engineer-hours). But the dominant false-rollback cost is the forfeited or delayed V. The hold cost h ≈ 0.002 per 10-min step matches one attended engineer at ≈ $5k/FOM. For a fully automated pipeline it is smaller (≲ 2×10⁻⁴ if AWS-style multi-day bakes are rational). The draft's h is defensible for attended rollouts.

### Cited Findings
- Ubuntu phased updater: halts on an increased crash rate or new error buckets. A documented false-halt mechanism exists: errors are compared only against the immediately preceding version, so a short-lived predecessor makes old errors look new — [Ubuntu phased updates](https://ubuntu.com/project/docs/how-ubuntu-is-made/concepts/phased-updates/); [Ubuntu SRU phasing](https://ubuntu.com/project/docs/SRU/howto/phasing/) (via the existing report).
- DORA 2024 elite lead time < 1 day; low 1–6 months — [Octopus/DORA 2024](https://octopus.com/blog/2024-devops-performance-clusters). This sets the redeploy delay after a false rollback.
- Perfherder: about 18% of triaged alerts were false (existing report), an anchor for how often detectors cry wolf.

### Inferences
- **[D/F] F.** Investigation plus redeploy ≈ 2–4 engineer-hours. At an **assumed** loaded cost of $75–150/h (no wage source fetched; label as an assumption) that is $150–600 = 0.03–0.12 FOM = 0.01–0.04 normalised. Baseline 0.03.
- **[D] Effective false-rollback cost.** With terminal V: V + F = 0.28 at baseline, vs 1.01 in the draft. Critical:false-rollback ≈ 3.6:1 effective, or 33:1 on F alone. The "100:1–1000:1" ratio from the earlier report compares a critical *step at 100%* in dollars ($75k–250k at Δ = 15) with F in dollars. It applies to F, not to V + F.
- **[D] h.** One attended engineer for 10 min at ~$150/h is $25 = 0.005 FOM = 0.0017 normalised, so 0.002 is fine. If the rollout is unattended, h is pipeline occupancy plus CoD. AWS's ~5 days ≈ 720 steps suggests h ≤ P(bad)·C_C / 720 ≈ 2×10⁻⁴ for organisations with that risk posture. Sweep {0, 2e-4, 2e-3, 1e-2}.

### Gaps
- No measured cost of a false rollback, and no measured false-rollback rate of production canary tools.

## Q6. Decision-step duration and discount factor

### Takeaway
Use Δ = 10 min (sweep 5/15/60, scaling R with Δ). γ has two roles: a numerical requirement of discounted solvers, and an implicit delay cost (1 − γ)·V per step. Choose γ so that the implicit cost does not swamp the explicit h: γ = 0.995 at V = 0.25 gives 0.00125 ≈ h. Alternatively set h = 0 and let γ alone be the CoD, but not both at γ = 0.95.

### Cited Findings
- Flagger interval default 60 s (podinfo example: 1 m, threshold 10); Argo background analysis `interval: 5m`; Kayenta suggested lifetime 3 h with 60-minute intervals (3 runs) and ≥ 50 points per run; AWS ≥ 1 h one-box bake and a minimum data-point count; Ubuntu checks every 6 h; Apple advances one stage per day — [Flagger](https://docs.flagger.app/usage/how-it-works); [Argo Analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/); [Spinnaker canary best practices](https://spinnaker.io/docs/guides/user/canary/best-practices/); [AWS Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments); [Ubuntu](https://ubuntu.com/project/docs/how-ubuntu-is-made/concepts/phased-updates/); [Apple](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases/).
- AFDM §7.1: discounted return eq. (7.2); stationary policies can account for time by putting time in the state (p. 135). App. F.8 footnote: terminal rewards can be included by putting the horizon in the state — AFDM, `docs/dm.pdf` (from `textbook_methods.md`; pages not re-read here because PDF rendering was unavailable).
- Crying baby: the infinite-horizon solution never sings, but finite-horizon versions do, so information-gathering actions depend on horizon/discount — AFDM App. F.7, Figure 20.3 (from `textbook_methods.md`).

### Inferences
- **[D] Δ.** At 1% stage and R = 10⁵ requests per window, n = 1,000. Healthy expects 1 error and critical 50. A 1-minute window (R ≈ 10⁴, n = 100) would leave regression (0.5 vs 0.1 errors) nearly invisible. 10 min sits inside the 5–60 min band of the per-interval analysers (Argo, Kayenta) and below the Workbook's fastest 1 h page window.
- **[D] γ.** The effective horizon 1/(1 − γ) should comfortably exceed the typical episode length (6 stages, with holds ≈ 10–30 steps). γ = 0.95 gives 20 steps (≈ 3.3 h), too short and comparable to the episode. γ = 0.995 gives 200 steps (≈ 33 h). Higher γ slows SARSOP's convergence, so check solve time at 0.999 as a sensitivity case.
- **[D] Delay double-counting.** With V = 1 and γ = 0.95, the implicit per-step delay cost is 0.05, 25× the stated h = 0.002. The policy's speed would then be governed by γ, not by the stated hold cost. Also, a discounted escape at step t costs γ^t, so low γ makes late escapes look cheaper, an artefact.
- **[F, reasoned] Undiscounted alternative.** All non-hold policies terminate, and h > 0 makes "hold forever" infinitely costly. The undiscounted total-cost (stochastic-shortest-path) formulation is therefore well posed, and for the paper it is the most interpretable ("expected error-budget minutes + delay"). SARSOP is a discounted solver, so approximate it with γ → 1 (0.995–0.999) and report that U is nearly insensitive to γ in that range. No SSP source was fetched; cite Bertsekas if used.

### Gaps
- AFDM pages on discounting were not re-read in this session (PDF rendering unavailable); the citations rely on `textbook_methods.md`.

## Q7. Stage set {1, 5, 10, 25, 50, 100}

### Takeaway
The stage set is well bracketed by published ladders; keep it.

### Cited Findings
- Apple: 1, 2, 5, 10, 20, 50, 100% over seven days — [Apple](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases/).
- Uber: 1, 5, 20, 50, 100% — [Zhao et al., arXiv:1905.10493](https://arxiv.org/abs/1905.10493).
- Slack: about 2% canary, then 10, 25, 50, 75, 100% — [Slack Engineering](https://slack.engineering/deploys-at-slack/).
- Flagger example `stepWeights: [1, 2, 10, 80]` — [Flagger](https://docs.flagger.app/usage/deployment-strategies).
- AWS one-box serves "at most ten percent" of requests — [AWS Builders' Library](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments).
- Ubuntu: 10% start, +10% per 6 h — [Ubuntu](https://ubuntu.com/project/docs/how-ubuntu-is-made/concepts/phased-updates/).

### Inferences
- The geometric-ish 1 → 5 → 10 → 25 → 50 grows exposure about 2–5× per stage, like Apple's and Uber's ladders. An ablation with {1, 10, 50, 100} tests whether the POMDP's advantage depends on fine stage granularity.

### Gaps
- None material.

## Q8. Scalar reward vs multi-objective presentation

### Takeaway
Solve with the scalar, normalised reward (DMU15 §3.1.6 additive decomposition). Present results as a Pareto front of (expected steps to 100% for healthy releases, expected error budget burned in FOM), sweeping the weights. That is AFDM §14.4 Example 14.5, with the tuned baselines' threshold sweeps on the same axes. This also turns the least-justified parameters (V, h, ρ) from claims into axes.

### Cited Findings
- DMU15 §3.1.6: additive multi-attribute utility U = Σ U(x_i) under preference-independence assumptions; normalise the worst outcome (collision) to −1 and express the others relative to it — [DMU15](https://web.stanford.edu/group/sisl/public/dmu.pdf), pp. 61–63.
- DMU15 §10.5.3: ACAS X design parameters (e.g. offline cost of alert) were tuned against weighted multiple metrics; "the various metrics must be weighted together appropriately" — [DMU15](https://web.stanford.edu/group/sisl/public/dmu.pdf), pp. 271–272.
- AFDM §6.2–6.3 (pp. 112–114): utility is unique up to a positive affine transformation; elicitation by lottery indifference. AFDM §14.4 (pp. 289–292): trade analysis and the Pareto frontier; Example 14.5 sweeps λ with collision cost −λ and alert-change cost −(1 − λ), comparing optimal-policy curves with threshold-policy curves — AFDM, `docs/dm.pdf` (via `textbook_methods.md`). AFDM has no CMDP or CVaR treatment (same note).

### Inferences
- **[D] Recommended presentation.** Two physical axes: time (steps or minutes to 100%, healthy releases) and risk (expected FOM burned, or % of monthly budget). Sweep a single λ weighting the delay terms (h, and V's delay) against the exposure terms. Plot the POMDP frontier and each baseline's threshold sweep, then mark the baseline-λ point. Separately, report the false-rollback rate as a third metric in the tables.
- A lottery-elicitation sentence (AFDM §6.3) can justify V: "an SRE indifferent between shipping a healthy release for sure and a lottery…". This is optional and not sourced data.

### Gaps
- No textbook treatment of constrained formulations (e.g. "minimise time subject to budget ≤ X"). The Pareto sweep is the course-sanctioned substitute.
