# Data search 2026-11-24: canary-vs-baseline offset for healthy releases

Goal: public measurements of canary-vs-baseline (or canary-vs-production) latency or error-rate differences for healthy releases, to calibrate a "same-age baseline" or offset term.

Result: no public dataset or published number was found. Every hit is design guidance, vendor docs or generic A/A-testing material. Nothing downloaded; web search and reading only.

## Leads (new this session)

- **Spinnaker canary best practices (baseline design)**: https://spinnaker.io/guides/user/canary/best-practices/ . Guidance to compare the canary with a baseline deployed at the same time, same version and config, same instance count and traffic. No numbers. Licence: Apache-2.0 docs. Use: justifies the same-age baseline design, not an offset value.
- **Spinnaker "How canary judgment works"**: https://spinnaker.io/guides/user/canary/judge . Describes NetflixACAJudge with per-metric canary/baseline ratio (meanRatio). No published healthy-release ratios. Use: defines the effect-size statistic we could report.
- **Netflix/Google Kayenta announcement (Google Cloud blog)**: https://cloud.google.com/blog/products/gcp/introducing-kayenta-an-open-automated-canary-analysis-tool-from-google-and-netflix . Says baseline and canary each get about 3 instances and canary gets a small share (e.g. 1%); a fresh baseline limits startup and system differences. No measured offsets.
- **Google Cloud "Canary analysis: lessons learned" (Google and Waze)**: https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze . Lists sources of canary-vs-production skew: cache warm-up, heap size, load-balancer algorithm. Qualitative only. Use: supports a fixed offset term, with no size.
- **SRE Workbook ch. 16, Canarying Releases**: https://sre.google/workbook/canarying-releases/ . Frames canarying as A/B testing. Worked comparison numbers not visible in the search excerpt; the full chapter was not read (fetch needed). Licence: CC BY-NC-ND. Lead: worth a full read for any example table.
- **Google CAS paper / PDF**: https://research.google/pubs/canary-analysis-service/ and https://sre.google/static/pdf/canary_analysis.pdf . Already described in the log as description-only; the PDF link is new but not opened. Could hold a worked example; check before dismissing.
- **Microsoft Research A/A' experiment (same build under two labels)**: https://www.microsoft.com/en-us/research/?p=770860 . A/A test with an identical build under a second label: about 30% of metrics moved significantly before filtering, and about the significance level after filtering. Build comparison, not canary, and no canary numbers, but it is a published same-build offset check and a concrete example of selection bias. Useful as a citation for a same-build control.
- **Flagger latency threshold guidance (secondary blogs)**: https://oneuptime.com/blog/post/2026-03-13-how-to-implement-automated-rollback-based-on-latency-with-flagger/view . Suggests thresholds such as p95 within +10% and p99 within +20% of baseline; a Flagger example rolls back above 1.5x primary p99. These are chosen thresholds, not measured offsets. Low reliability (secondary blog, unverified).
- **GrowthBook A/A tests**: https://docs.growthbook.io/kb/experiments/aa-tests . Multiple-metric false-positive arithmetic (2 metrics about 19%, 5 about 41% at alpha 0.05). Useful for the multiple-metric note, not a canary offset.
- **Spotify Confidence A/A glossary**: https://confidence.spotify.com/glossary/aa-testing . Advises several A/A tests to check the false-positive rate. Method reference only.

## Dead ends (do not repeat)

- Generic search for canary-vs-baseline latency or error offsets on healthy releases, with Kayenta, Argo Rollouts and Flagger terms: only tooling docs and secondary blogs. The LoadFocus "4% higher average latency" anecdote compares two different versions, so it does not help.
- Searches for same-version canary-vs-production false-positive rates: none published. Only general A/A material.
- SREcon search for same-version latency gaps: no hits.
- Netflix Tech Blog original Kayenta post: not returned by search; not read directly.

## Assessment

- None of these gives a number for a healthy-release offset. The Wikimedia 6-8% canary slowdown remains the only measured offset in our data.
- Design lessons we can cite: compare against a same-time baseline on the same version (Spinnaker, Google, Kayenta); expect systematic canary-vs-production skew from warm-up and heap size (Google, Waze); report effect sizes as ratios (Spinnaker meanRatio).
- Best next step for a number: fetch the full SRE Workbook ch. 16 and the CAS PDF (both public, both free to read); both were not opened in this session.
