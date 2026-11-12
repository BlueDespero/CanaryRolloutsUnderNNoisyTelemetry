# Data search, 2026-11-13: new sources

Short result: no new canary-vs-control source beyond the Wikimedia Grafana already logged. New finds are labels (status-page incidents) and weak per-version stability data. "Verified" means I fetched it this session; "read-only" means search snippets or paper text.

## Ranked finds

1. **Mozilla crash-stats SuperSearch API** (kind 1 weak, 3, 4). Verified: anonymous JSON; one request with `_facets=version` returned crash totals by Firefox version (159.0.1: 107,481; 159.0: 80,521; 160.0: 15,022). https://crash-stats.mozilla.org/api/ . Licence: not stated (docs ask only for a User-Agent). Use: crash counts per version and date (`_histogram.date`) for staged releases, new vs previous version. Gap: no usage denominator; reports are opt-in. Effort: a few hours.
2. **Mozilla performance time series dataset** (kind 4, 2). Verified: CC BY 4.0, timeseries zip 543 MB, alerts CSV 17 MB, bugs CSV, scripts, May 2023 to May 2024. https://zenodo.org/records/14642238 (record shows DOI 10.5281/zenodo.15465568). Use: real regression magnitudes and triage labels; CI benchmarks, not production. May overlap the Perfherder set already listed. Effort: half a day.
3. **Status-page incident feeds: GitHub, Google Cloud, Cloudflare** (kind 2). Verified: public JSON with start and resolve times and update text. GitHub's sample describes a config change rolled back twice, the bad code being redeployed after the first rollback. https://www.githubstatus.com/api/v2/incidents.json ; https://status.cloud.google.com/incidents.json (292 KB) ; https://www.cloudflarestatus.com/api/v2/incidents.json (no rollback wording in the part read). Use: change-caused incident labels and time to mitigate (residual exposure after rollback). No telemetry; only recent history; no licence stated. Effort: hours.
4. **AnoMod** (kind 4). Verified: CC BY 4.0, 202 MB, Prometheus metrics, API status codes, code-level faults. https://zenodo.org/records/18342898 . Unverified: case count, whether status counts are aggregated. https://arxiv.org/abs/2601.22881 gives no download link. Effort: half a day.
5. **LO2 / LO2v2** (kind 3, 4). Verified via Zenodo API listing: CC BY 4.0, 485 metrics, over 45M metric files, correct vs erroneous API calls. https://zenodo.org/records/18937117 ; paper https://arxiv.org/pdf/2504.12067 . Lab-generated and large; check size first. Effort: a day.
6. **TU Delft change-to-incident thesis** (kind 2). Read-only: 979 Google status incidents, 258 Google-authored, MTTR by cause (version incompatibility 69.8 h, code defects 54.0 h). https://repository.tudelft.nl/record/uuid:78d9705c-5eb1-4434-a0cd-8e780ed82481 . Data release not confirmed. Related poster (348 reports, 53.82% change-caused): https://cse3000-research-project.github.io/static/cf8ee39be4901ce377eb5ab974a2b7ef/poster.pdf .
7. **Mozilla Treeherder performance API** (kind 3, 4). Verified HTTP 200: https://treeherder.mozilla.org/api/performance/ . Live access to the same CI data as item 2.

## Not useful or unconfirmed
Fastly (302), Python, Matrix, Let's Encrypt, Azure RSS (no history), Chromium Dash (release metadata only), Mission Control (301, liveness unconfirmed), danluu/post-mortems (text), Hugging Face "incident" search, rollback-dataset searches (none found). Wikimedia SAL (https://sal.toolforge.org) loads as HTML; JSON unconfirmed; likely overlaps train-stats.

## Conclusion
The only real canary-vs-control split remains Wikimedia Grafana. Finish that feasibility check first; use items 1 and 3 for cheap per-version and labelled evidence.
