# Data search log

Every public data source checked for this project, so no search revisits one. Add a row whenever a source is checked, useful or not. Sources described in `reports/Canary rollout data sources.md` count as checked too.

**What we are looking for, in order of value:**
1. Real **canary-vs-control (or canary-vs-main) telemetry**: request counts, error counts or 5xx, and latency, split by new vs old version, with deployment times.
2. Real deployments **labelled good or bad** (rolled back, incident, blocker), with their timing.
3. Real **healthy production telemetry** at minute or 5-minute resolution: error counts with request volume, and latency, to measure noise and over-dispersion.
4. Real **fault effect sizes**: how much a buggy release moves error rate and latency.

**Rules:** only intentionally public data (published datasets, public dashboards and APIs). Never use accidentally exposed servers. No personal data.

| Source | URL | Checked | Kind (1–4) | Access | Verdict |
|---|---|---|---|---|---|
| RCAEval RE3 (Online Boutique code-level faults) | github.com/phamquiluan/RCAEval | 2026-11-12 | 4 | Hugging Face Parquet, MIT | Used: fault visibility and onset |
| Zenodo 13305663 (Online Boutique runs) | zenodo.org/records/13305663 | 2026-11-12 | 3, 4 | Zip, CC BY 4.0 | Used: healthy noise, drift |
| NASA-HTTP 1995 logs | ita.ee.lbl.gov/html/contrib/NASA-HTTP.html | 2026-11-12 | 3 | Free | Used: 5xx over-dispersion |
| Wikimedia train-stats | train.db (Wikimedia releng) | 2026-11-12 | 2 | SQLite, public | Used: blocker timing |
| Wikimedia public Grafana / Thanos | grafana.wikimedia.org | 2026-11-13 | 1, 3 | Anonymous Grafana API; `release="canary"` vs `"main"` for mw-web, mw-api-ext, mw-api-int, … | **Very promising**; feasibility check pending |
| GitLab.com public dashboards | dashboards.gitlab.com | 2026-11-13 | 1 | No DNS record; handbook says the metrics require a @gitlab.com login | Not public any more |
| GitLab production incident tracker | gitlab.com/gitlab-com/gl-infra/production | 2026-11-13 (not opened) | 2 | Public issues | Candidate for change-caused incident labels |
| OpenStreetMap Grafana | prometheus.openstreetmap.org | 2026-11-13 | 3 | Public Grafana 13.3 | No canary split; spare healthy noise only |
| Wikimedia Cloud Grafana | grafana.wmcloud.org | 2026-11-13 | 3 | Public | No canary split |
| Prometheus official demo | prometheus.demo.prometheus.io | 2026-11-13 | — | Public | Synthetic traffic: not useful |
| PromLabs demo | demo.promlabs.com | 2026-11-13 | — | Public | Synthetic traffic: not useful |
| Fedora / KDE / Debian monitoring | grafana.fedoraproject.org, grafana.kde.org, monitoring.debian.org | 2026-11-13 | — | Not reachable | — |
| Mozilla performance time series dataset (Besbes et al.) | zenodo.org/records/14642238 (page shows DOI 10.5281/zenodo.15465568, v5) | 2026-11-13 | 4, 2 | Zenodo, CC BY 4.0; timeseries-data.zip 543 MB, alerts_data.csv 17 MB, bugs_data.csv; May 2023 to May 2024 | Useful: licence confirmed; alert triage and effect sizes (CI, not production) |
| AnoMod Zenodo record | zenodo.org/records/18342898 | 2026-11-13 | 4 | CC BY 4.0, AnoMod.zip 202 MB; SocialNetwork + TrainTicket; Prometheus, API status codes; case count not stated | Useful (already known); licence and size confirmed; arXiv page gives no download link |
| LO2v2 microservice logs and metrics | zenodo.org/records/18937117 (LO2: arXiv 2504.12067) | 2026-11-13 | 3, 4 | Zenodo, CC BY 4.0; 485 metrics, over 45M metric files; erroneous vs correct API calls | Candidate: labelled error calls; heavy, lab-generated |
| GitHub Status API | githubstatus.com/api/v2/incidents.json | 2026-11-13 | 2 | Public JSON, no auth; incident times and update text | Useful: dated incident text naming config/code rollbacks; recent history only |
| Cloudflare Status API | cloudflarestatus.com/api/v2/incidents.json | 2026-11-13 | 2 | Public JSON; about 42 incidents Oct 29 to Nov 12 | Weak: no rollback wording in sample |
| Google Cloud status incidents.json | status.cloud.google.com/incidents.json | 2026-11-13 | 2 | Public JSON, HTTP 200, 292 KB | Useful: structured incident history with timings |
| TU Delft thesis: Google status incident reports | repository.tudelft.nl/record/uuid:78d9705c-5eb1-4434-a0cd-8e780ed82481 | 2026-11-13 | 2 | Thesis; 979 incidents, 258 Google-authored, cause labels; scraper reportedly public | Candidate: data release not confirmed |
| CSE3000 change-induced incident poster | cse3000-research-project.github.io | 2026-11-13 | 2 | Poster: 348 reports, 53.82% change-caused; data said to be released | Candidate: not verified |
| Statuspage feeds: Python, Matrix | status.python.org, status.matrix.org /api/v2/incidents.json | 2026-11-13 | 2 | HTTP 200 only, not read | Low value: sparse |
| Fastly status | fastlystatus.com/api/v2/incidents.json | 2026-11-13 | 2 | HTTP 302 | Not usable as is |
| Let's Encrypt status | letsencrypt.status.io | 2026-11-13 | 2 | HTTP 200 page only | Low value |
| Azure status RSS | azure.status.microsoft/en-us/status/feed/ | 2026-11-13 | 2 | HTTP 200, current incidents only | Low value: no history |
| Mozilla crash-stats SuperSearch API | crash-stats.mozilla.org/api/SuperSearch/ | 2026-11-13 | 1 (weak), 3, 4 | Anonymous JSON; facets by version, date histogram; terms unstated | Useful: per-version crash counts for staged releases; no usage denominator |
| Mozilla Mission Control | missioncontrol.telemetry.mozilla.org | 2026-11-13 | 1 | HTTP 301; liveness unconfirmed | Unclear; sources dated 2017 to 2018 |
| Mozilla Treeherder performance API | treeherder.mozilla.org/api/performance/ | 2026-11-13 | 3, 4 | Public JSON, HTTP 200 | Same CI data as the Perfherder sets; live access |
| Chromium Dash fetch_releases | chromiumdash.appspot.com/fetch_releases | 2026-11-13 | 2 | Public JSON | Release metadata only |
| Wikimedia SAL | sal.toolforge.org | 2026-11-13 | 2 | Public HTML; JSON not confirmed | Candidate: timed deploy and revert entries; likely overlaps train-stats |
| danluu/post-mortems | github.com/danluu/post-mortems | 2026-11-13 | 2 | Public repo of links with summaries, no licence stated | Low: text only |
| Hugging Face dataset search "incident" | huggingface.co/api/datasets?search=incident | 2026-11-13 | 2 | Public API | Nothing relevant |
| Web searches: deployment/rollback event datasets; canary-vs-control public telemetry | web search | 2026-11-13 | 1, 2 | None found | Dead end |
| Wikimedia Grafana: Thanos query_range, mw-web envoy metrics (raw, 5m, 1h datasources) | grafana.wikimedia.org/api/datasources/proxy/uid/{000000026,P1B4DE8CFE4C343FA,PA7DE9A562EF40E24}/api/v1/ | 2026-11-13 | 1, 3 | Anonymous; ~40 GETs | **Used**: canary (ingress_https_canary, ~1.2% of requests) vs main per 5-min window; retention about 13 months (default) / 5m and 1h to at least Nov 2025; see `reports/wikimedia-feasibility.md` |
| Wikimedia Grafana annotations API | grafana.wikimedia.org/api/annotations | 2026-11-13 | 2 | Anonymous JSON | Alert state changes only, no deployment annotations |
| Wikimedia SAL (HTML day pages) | sal.toolforge.org/production?d=YYYY-MM-DD | 2026-11-13 | 2 | Public HTML, 200; /api/v1 path gives 404 | Useful: timestamped "scap sync-world" and helmfile entries (deploys, backports, reverts) by hand-parsing |
