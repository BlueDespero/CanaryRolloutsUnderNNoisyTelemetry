# Is the simulator realistic? Findings from public data (12 Nov 2026)

Produced by `uv run python scripts/fetch_data.py` then `uv run python scripts/realism_check.py`; tables in `results/realism/`. **The question:** is the Iteration 1 tie (all sensible policies catch every bad release) an artifact of an unrealistically clean simulator, and is "latent onset" supported by data or would it only make results look better?

## 1. Real code-level faults are either loud or invisible on user-facing metrics

The data is RCAEval RE3, 30 code-level faults: wrong return values, missing exception handling and similar bugs, in Online Boutique at about 5 req/s ([RCAEval](https://github.com/phamquiluan/RCAEval), MIT).

| Frontend signal after injection | Cases | Fault types |
|---|---|---|
| Errors jump to 11–79% within 22–35 s | 6 (20%) | cartservice f1, currencyservice f1 |
| Tail latency only (p90 up 10%+, errors and p50 flat) | 3 (10%) | adservice f5 |
| p50 moves 10%+ | 3, overlapping the above | currencyservice f1 (faster failures) |
| **No visible change in frontend errors, p50 or p90** | **21 (70%)** | adservice f3/f4, emailservice f1–f5 |

**Implications for the model:**
- **Loud faults behave like our "critical":** they are caught in the first window.
- **Most faults look like nothing:** our model has none of them. It assumes every bad release shifts the monitored metrics, and that is why every policy catches every bad release.
- **The moderate, detectable-by-25% "regression" type we modelled barely appears** in this benchmark.
- **Onset is fast:** visible faults appear 22–35 s after injection, well inside one 5-minute window. RE3 gives no evidence of faults that hide for several windows and then appear. Caveats: synthetic load, only 12 minutes recorded after injection, no memory-leak-type faults.
- **This matches incident studies:** only 55–62% of incidents are first caught by monitors (Teams; GenAI service).

## 2. Real windows are much noisier than the model's sampling noise

The data is the healthy minutes of the Zenodo Online Boutique runs, 50 runs with ≥ 20 healthy minutes (CC BY 4.0).

- **Normal runs** (median latency about 0.25 s, about 3,100 requests/min): the minute-to-minute spread of mean log latency is **0.04–0.18 (median ≈ 0.12)**. The model assumes only per-request sampling noise, σ/√n ≈ 1/√3100 ≈ **0.02**. Real windows drift 2–9× more, which is enough to hide a +5% (0.049) latency regression completely.
- **About 30 runs sit in a degraded regime:** latency about 10× higher (2.5–3 s) with a minute-to-minute spread of about 0.7. This is environment noise unrelated to any release, the kind of confounder the proposal mentions.
- **Autocorrelation of minute means is low** (median lag-1 ≈ 0.12), so windows of ≥ 1 minute are close to independent once drift is accounted for.
- **Healthy error counts are mostly zero.** In the 13 runs with any errors (rate about 3e-5), the Pearson dispersion of per-minute counts is about 2× Binomial (one run with a burst reaches about 1,500×). At about 0.1 errors per minute this mainly reflects errors arriving in pairs. Read as per-window rate variation, it implies a log-sd of 1.5–1.8, but that reading is unreliable at such low counts.

## 3. Real 5xx counts are over-dispersed

NASA-HTTP 1995 gives 81,396 minutes at about 43 requests/min and a 5xx rate of 3e-5. The Pearson dispersion of per-minute 5xx counts, each minute compared with its own request volume, is **4.3× Binomial**. An earlier version reported 8.8×, from a variance ratio that mixed traffic-volume swings into the figure (corrected after code review). A Binomial error model with a known rate understates false alarms and overstates how informative a single window is.

## 4. Real bad releases are often found hours after exposure

Wikimedia train-stats gives 329 blockers raised while a train was at group 0, the test wikis.

- **The median blocker came 17.7 h after the group was reached** (IQR 4.4–25 h). Detection of real release problems is slow and largely human-driven, not caught by the first metric window.
- **Group 1 and 2 timestamps are inconsistent** (negative delays), so only group 0 is used.
- **This is consistent with low observability and does not by itself prove delayed onset.**

## Conclusions

1. **The simulator is unrealistically easy, in two specific ways:**
   - every bad release visibly shifts the metrics;
   - windows carry only sampling noise around a perfectly known baseline.
   Both make detection near-certain by 25%, so the Iteration 1 tie is at least partly an artifact of these assumptions.
2. **Latent onset at the window scale is *not* supported by the fault-injection data.** Adding it would be a modelling choice the data cannot back, so it should not be the main fix. Wikimedia's hours-scale detection is compatible with it, but it is equally explained by low observability.
3. **Data-backed changes for Iteration 2:**
   - **Low-observability bad releases:** a share of bad releases, about 70% in RE3, with no visible effect on errors or median latency, and part with tail-only effects.
   - **Window-level drift:** log-latency drift τ ≈ 0.1 (range 0.04–0.18).
   - **Over-dispersed error counts:** about 2–4× Binomial. Modelled as per-window error-rate variation, main value 0.5 and swept up to 1.5, because the data cannot calibrate it reliably.
   - **A cost for keeping a suspected-bad release in flight,** agreed with the user.
4. **What this means for the results:** silent faults cannot be caught by any telemetry policy, so they lower every policy's return equally. They also make a quiet window weaker evidence of health. Drift and over-dispersion hurt per-window static thresholds through false alarms more than a policy that accumulates evidence across windows, which is the realistic mechanism by which belief tracking could help. If the POMDP still ties after these changes, that is an honest result to report.

## Caveats

- RE3 runs at about 5 req/s on a demo application with synthetic load and covers one application.
- Zenodo latency is a per-second aggregate scraped every 5 s, not per-request data.
- NASA is 1995 static-file traffic, whose 5xx errors are mostly overload.
- No public dataset has a real canary-vs-control split, so whether drift is shared with the control group (and so cancels in a comparison) is unknown and must be swept.
