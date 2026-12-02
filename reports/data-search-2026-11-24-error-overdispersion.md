# Error-rate overdispersion search, 2026-11-24

**Question.** Is the telemetry model's wobble s = 0.46 (log-scale SD of a per-window multiplier on the error probability, so a Binomial(n, p x w) count) typical of production error rates, beyond pure binomial noise (s = 0)?

**Bottom line.** No published or public source found in this pass reports a dispersion for production HTTP 5xx or request-failure counts that can be converted to s. The only quantitative anchor we hold is our own Wikimedia calibration (calm-window Pearson dispersion about 1.3 to 1.4, from `reports/wikimedia-feasibility.md`). The verdict on s = 0.46 therefore rests on that anchor, not on external literature.

## Conversion used

Model: the per-window rate is p x w with w log-normal, log-SD s. Then

- CV of the multiplier: CV = sqrt(exp(s^2) - 1). For s = 0.46: exp(0.2116) - 1 = 0.2357, so **CV = 0.485** (about ±48% in the rate, one SD).
- Equivalent Gamma-mixing shape for a Negative Binomial: k = 1/CV^2 = **4.24**.
- Count dispersion (variance / mean) for a window with mean mu expected errors: 1 + mu x CV^2 = 1 + 0.236 mu.

| Expected errors per window (mu) | Dispersion implied by s = 0.46 |
|---|---|
| 0.5 | 1.12 |
| 1 | 1.24 |
| 2 | 1.47 |
| 5 | 2.18 |
| 10 | 3.36 |
| 20 | 5.71 |

Reverse conversion: a calm-window dispersion D implies CV^2 = (D - 1)/mu. Our Wikimedia calm-window value of 1.3 to 1.4 gives CV^2 = 0.3/mu to 0.4/mu. At mu = 1 that is CV = 0.55 to 0.63, i.e. s about 0.5 to 0.6, so s = 0.46 is at the lower end of what that anchor implies at small counts, and below it at larger counts. Note that Wikimedia's pooled dispersion of 482 is driven by shared outage minutes, which a per-window wobble does not model. (Caveat: this inference treats the whole excess variance as a multiplicative wobble on p, which is an assumption.)

## Sources checked in this pass

### 1. Our Wikimedia calibration (already in repo; internal anchor, not external)
- **Dispersion:** Pearson dispersion of canary 5xx: about 1.3 to 1.4 in calm windows; 482 over all windows, driven by incidents shared by both fleets (`reports/wikimedia-feasibility.md`).
- **Converted:** s about 0.5 to 0.6 at mu = 1 error per window; lower at larger mu. Consistent with s = 0.46 only at small counts.
- **Setting:** Wikimedia production canary and main pods, 5-minute windows.
- **Verdict:** s = 0.46 is **typical** for small-count windows, slightly **low** at larger counts. This is the only quantitative anchor.

### 2. Koide, IBM Research report rt0428 (2001), "Poisson traffic model" on a real HTTP access log
- **Dispersion:** The search snippet says the variance-to-mean ratio of request counts **increases** with the counting interval on a real HTTP server log, and that the memoryless Poisson assumption fails for real Internet traffic. No numerical value was seen.
- **Setting:** 2001 HTTP server access log, request counts per interval.
- **Link:** https://dominoweb.draco.res.ibm.com/reports/rt0428.pdf
- **Verdict:** Direction supports overdispersion (ratio above 1, growing with window length). **Not read in full; no number, so no verdict on s.** Worth reading the PDF if the paper cites it.

### 3. Koizumi, Matsushima, Hirasawa, "Bayesian Forecasting of WWW Traffic on the Time Varying Poisson Model" (arXiv 0906.3923, 2009)
- Read the arXiv abstract page via curl (HTTP 200). The abstract models arrival counts as a time-varying Poisson; the snippet's "k" is not a negative binomial dispersion of error counts.
- **Verdict:** **Not usable** for s. Do not cite its k as a dispersion.

### 4. Hazelton, "Network tomography for integer-valued traffic" (arXiv 1501.02514, 2015)
- Read the abstract (HTTP 200). Link-traffic inference, not web error counts. The dispersion value seen in a search snippet (1.92) was not checked against the paper.
- **Verdict:** **Not usable.**

### 5. FineServe, LLM serving workloads (arXiv 2607.19349)
- Uses an NB distribution for over-dispersed millisecond arrival counts. Snippet only; no dispersion value seen; LLM request arrivals, not errors.
- **Verdict:** Method precedent only. Not usable for s.

### 6. SRE on low-traffic burn-rate noise (Google SRE Workbook ch. 5 "Alerting on SLOs"; practitioner blogs: Pydantic, Nobl9, OneUptime, incident.io)
- Qualitative: a few failed requests in a quiet minute can cross a 0.1% threshold; advice to pair short and long windows, widen windows at low traffic, and add minimum-volume guards. Snippets only; no dispersion numbers. The Workbook's own burn-rate example was reported (in one snippet) as inconsistent, which I did not verify.
- **Verdict:** Supports that short-window error ratios are noisy at low traffic, which is consistent with a visible wobble. **No quantitative s.**

### 7. Netflix sequential canary paper (arXiv 2205.14762) and Airbnb safeguards post
- Qualitative: repeated looks at a canary inflate false positives; sequential tests recommended. No measured A/A false-alarm rate and no dispersion in the snippets. Not read in full.
- **Verdict:** No quantitative s. Useful for the false-alarm argument, not for the noise model.

### 8. Generic NB and beta-binomial method references (UVA library NB guide; Cambio overdispersion notes; Wikipedia beta-binomial; Rodriguez GLM notes already in repo)
- Method only. Confirms the Pearson dispersion check and that a NB with large shape k approaches Poisson. Nothing about HTTP errors.
- **Verdict:** Method references. Not evidence on s.

### 9. Public datasets not fetched in this pass
- **WorldCup98 per-minute 5xx dispersion:** no published figure found. The search turned up only a 2004 ISSRE paper on response-code shares. Computing it ourselves from the binary logs is the only route; the repo already lists WorldCup98 as the candidate.
- **ClarkNet and Calgary HTTP logs:** appear in `reports/Canary rollout data sources.md` as candidates for error-count dispersion; not yet in the data-search log and not fetched here. Sizes and status-code fields not checked.
- **NASA-HTTP 1995:** already logged and used (5xx over-dispersion).

## Recommendation (for the student to decide)

1. Keep s = 0.46 as the working value. It is consistent with our only measured anchor at small counts, and no external source contradicts it.
2. Present it in the paper as "calibrated on Wikimedia calm windows; no published production dispersion found" rather than "typical of the literature."
3. If a stronger external check is wanted, compute the per-minute 5xx dispersion on WorldCup98 (binary, public, 1998) or ClarkNet, and report it next to the Wikimedia value. This is a short job and would give a second independent anchor. Not done here.
4. Read the Koide IBM report in full if the paper cites overdispersion of web traffic.

No files were committed. Log rows appended to `reports/data-search-log.md`.
