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
| Flagger Grafana canary dashboard (grafana.com 15158) | grafana.com/grafana/dashboards/15158 | 2026-11-14 (listing only) | 1 (dashboard template, no data) | Public dashboard JSON | Candidate: a dashboard for canary vs primary (RED/USE), but it needs a live Prometheus; no public data behind it |
| Zenodo 7615394 (Eadro traces, metrics, logs, ICSE 2023) | zenodo.org/records/7615394 | 2026-11-14 (snippet only, page unreachable) | 3, 4 | Zenodo; licence not seen | Candidate: labelled microservice fault injections with metrics; lab-generated, no deployments |
| Zenodo 14010282 (Cloud Incident Reports, VU Amsterdam, 2016–2024) | zenodo.org/records/14010282 | 2026-11-14 (snippet only, page unreachable) | 2 | Zenodo; under review at time of record | Candidate: incident reports across providers; change labels unverified |
| Prime Video deployment-risk paper (arXiv 2607.06766) | arxiv.org/abs/2607.06766 | 2026-11-14 (snippet only, page unreachable) | 2 | Paper; 377 change-induced incident reports traced to code reviews; no public release seen | Candidate: closest topic match; data not confirmed public, so check its data-availability section |
| Bank change-incident paper (arXiv 2604.13462, ICSE-SEIP '26) | arxiv.org/abs/2604.13462 | 2026-11-14 (snippet only) | 2 | Paper; CC BY 4.0 for the paper; data confidential, aggregate only | Not useful: data not public |
| ApacheJIT (arXiv 2203.00101) | arxiv.org/abs/2203.00101 | 2026-11-14 (snippet only) | 2 (indirect) | Public dataset of about 106k Apache revisions, SZZ-labelled bug-inducing changes | Useful as a labelling template only: not deployments, no telemetry |
| Microsoft Cloud Incidents Dataset (TIB) | service.tib.eu/ldmservice/dataset/microsoft-cloud-incidents-dataset | 2026-11-14 (snippet only) | 2 | TIB listing with BibTeX; licence and size not seen | Candidate: Exchange, Outlook, Teams incidents with severity and time-to-mitigate; no change labels or telemetry seen |
| Azure Public Dataset (GitHub) | github.com/Azure/AzurePublicDataset | 2026-11-14 (snippet only) | 3 (VM utilisation) | Public GitHub, open licence | Not useful: VM and LLM workload traces, no deployments or error and latency split by version |
| Alibaba clusterdata | github.com/alibaba/clusterdata | 2026-11-14 (snippet only) | 3 | Public; 2021 and 2022 microservice traces, sampled 0.5% | Not useful: production traces, no faults, no versions; data-quality issues reported (Huye et al., ICPE '24) |
| AIOps Challenge 2023 dataset | (official challenge page not located) | 2026-11-14 (secondhand description only) | 3, 4 | Unknown | Candidate: 80 annotated cascading faults with metrics, logs and traces; sources disagree on size; find the official record first |
| mooselab DevOpsDataCollection | github.com/mooselab/DevOpsDataCollection | 2026-11-14 (link seen, not opened) | 2 (possible) | Public GitHub | Candidate: DevOps data collection, possibly change records; not opened |
| multi-source-observability-dataset | github.com/snedelkoski/multi-source-observability-dataset | 2026-11-14 (link seen, not opened) | 3, 4 | Public GitHub | Candidate: lab fault data; overlaps with Zenodo 7615394 and AnoMod |
| Zenodo 3484801 (OpenStack traces, logs, metrics) | zenodo.org/records/3484801 | 2026-11-14 (snippet only) | 3 | Zenodo | Low: OpenStack lab traces, no deployment labels |
| Kubernetes release-blocker tracking | git.k8s.io/sig-release (release-blocker label) | 2026-11-14 (handbook text only) | 2 | Public GitHub labels, queryable through the API | Candidate: blocker timing per release; needs building from the API, no curated dataset found |
| Wikitech incidents 2026 | wikitech.wikimedia.org/wiki/Incidents/2026 | 2026-11-14 | 2 | Blocked by this environment's network allowlist | Not read; needs the host allowed (D44) |
| Phabricator train blockers T408272, T413803, T413805, T423914, T430834 | phabricator.wikimedia.org | 2026-11-14 | 2 | Blocked; search snippets only | Two confirmed train rollbacks (late Oct 2025, 4 Feb 2026) without exact times; see `reports/data-search-2026-11-14-bad-releases.md` |
| Wikimedia SAL day pages | sal.toolforge.org/production?d=YYYY-MM-DD | 2026-11-14 | 2 | Blocked by the allowlist this session | Needed for exact deploy and revert times |
| Wikimedia status mirrors (Pingoru, isdown, feedbagel) | pingoru.io, isdown.app, feedbagel.com | 2026-11-14 | 2 | Search snippets | Incident dates (2025-12-23, 2026-04-02), no cause |
| Wikimedia Grafana, two more healthy weeks | grafana.wikimedia.org | 2026-11-14 | 1, 3 | 16 anonymous requests | Used: `data/wikimedia/week_c.csv` (9–16 Sep 2026), `week_d.csv` (11–18 Mar 2026) |

**2026-11-14 dead-end searches** (from `reports/data-search-2026-11-14-broad.md`, do not repeat): canary release telemetry on Zenodo; change-induced incident datasets with public data; Azure deployment/incident traces; Alibaba traces with faults; public canary Grafana dashboards in open-source projects; curated Kubernetes release-blocker data; public A/B test datasets with error/latency guardrails.
| SAL, wikiversions entries Oct 2025 to Nov 2026 | sal.toolforge.org/production?q="synchronized wikiversions files"&d=2026-11-14 | 2026-11-15 | 2 | public HTML, 200 | Used: 14 rollbacks with times |
| SAL day pages 2026-02-04/05, 2026-10-06/07/08, 2026-01-27 | sal.toolforge.org/production?d=YYYY-MM-DD | 2026-11-15 | 2 | public HTML, 200 | Used: deploy and revert entries |
| SAL search "Revert", "rollback", "Rolling back", "blocker" | sal.toolforge.org/production?q=... | 2026-11-15 | 2 | public HTML | Used: backport reverts (many), scap rollbacks |
| Phabricator T438219 | phabricator.wikimedia.org/T438219 | 2026-11-15 | 2 | public HTML | Used: full scap log with canary stages |
| Phabricator T413805 | phabricator.wikimedia.org/T413805 | 2026-11-15 | 2 | public HTML | Used: rollback note 10:29:25, OAuth cause |
| Phabricator T405681, T408272, T408280, T413803, T413806, T420482, T423918, T430832, T430834, T430836, T430839, T438218 | phabricator.wikimedia.org/T... | 2026-11-15 | 2 | public HTML | Used: causes and rollback notes (T413806, T430834, T430839, T438218 gave no cause) |
| Wikitech Incidents/2026 | wikitech.wikimedia.org/wiki/Incidents/2026 | 2026-11-15 | 2 | HTTP 404, page has no text | Nothing |
| Wikitech MediaWiki API, pages with prefix Incidents/2026 | wikitech.wikimedia.org/w/api.php?list=allpages | 2026-11-15 | 2 | public JSON | Three pages: 2026-02-23 ml-serve, 2026-05-13 wdqs, 2026-10-21 PHP security update; none read in full, none named as an mw-web deployment by title |
| Wikitech Incidents/2026-10-21 PHP security update | wikitech.wikimedia.org (action=raw) | 2026-11-15 | 2 | public | Empty template, draft status; not usable |
| Grafana Thanos query_range, mw-web envoy canary vs main | grafana.wikimedia.org/api/datasources/proxy/uid/000000026/api/v1/query_range | 2026-11-15 | 1, 3 | anonymous, 20 requests (4 metrics x 5 events) | Used: 5 CSV files |
| Wikimedia Grafana, pod image tags (`kube_pod_container_info`, mw-web) | grafana.wikimedia.org (Thanos uid 000000026) | 2026-11-16 | 1, 2 | anonymous | Used: canary-only phase of 13 bad train deploys is 1-3 minutes (`reports/data-search-2026-11-16-round1.md`) |
| Wikimedia Grafana, envoy canary vs main at 1-minute steps, 13 bad deploys | grafana.wikimedia.org | 2026-11-16 | 1, 3 | anonymous, about 75 requests | Used: 130.6k canary requests, 0 5xx in all canary-only minutes; no separation |
| Grafana dashboards "MediaWiki Deployment Health", "MediaWiki Exceptions Alerts" | grafana.wikimedia.org/api/dashboards/uid/... | 2026-11-16 | 3 | anonymous | Error counters split by server group only, not by canary, version or wiki group |
| Logstash exception count, whole mw-web fleet | grafana.wikimedia.org (`log_mediawiki_servergroup_level_channel_doc_count`) | 2026-11-16 | 1 | anonymous | Used: 2026-10-07 and 2026-09-16 bad deploys visible fleet-wide only after main starts |
| Logstash/OpenSearch dashboards | logstash.wikimedia.org | 2026-11-16 | 1 | needs host (not on allowlist) | Not tried; would show canary exception counts, but the canary-only phase has almost no traffic |

**2026-11-17 searches (D53)**: details in `reports/data-search-2026-11-17-{gitlab,staged-rollouts,public-infra,incident-stats}.md`.
| Source | URL | Checked | Kind (1-4) | Access | Verdict |
|---|---|---|---|---|---|
| IBM Cloud Console anomaly dataset (Zenodo 14062900, CC BY 4.0) | zenodo.org/records/14062900 | 2026-11-17 | 1, 3 | reachable; parquet 2.7 GB each, sorted by time (3,363 row groups of about 40 min, about 0.8 MB each), so time slices can be range-read | Candidate: real production, 7 data centres, 5-minute request counts by status code and latency stats, 25 labelled anomaly windows, 93 downtime windows; no deploys |
| GitLab.com production issues (canary drains, rollbacks) | gitlab.com/gitlab-com/gl-infra/production | 2026-11-17 | 2 | web fetch only; needs host for scripting | Candidate: 8 bad canary events with times, about 14 more leads; detection to drain 2-14 min |
| GitLab public Grafana | dashboards.gitlab.net | 2026-11-17 | 1 | does not resolve; reported login-gated | Not usable |
| Firefox staged rollout, crash-stats | crash-stats.mozilla.org, product-details.mozilla.org, wiki.mozilla.org, bugzilla.mozilla.org | 2026-11-17 | 1, 2 | blocked (needs hosts) | Candidate: 25% then 100% rollout; 4-6 bad releases found from snippets |
| Ubuntu phased updates (automatic halts on crash spikes) | phased-updates.ubuntu.com, errors.ubuntu.com | 2026-11-17 | 1, 2 | blocked (needs hosts) | Candidate: staged rollout with labelled automatic halts |
| Kubernetes Prow Grafana, Fedora Grafana, other OSS infra | monitoring-*.prow.k8s.io, grafana.fedoraproject.org | 2026-11-17 | 3 | refused or nothing usable | Prow is CI only; others not found |
| Production incident statistics (Meta Conveyor OSDI '23, DORA 2024, Gandalf NSDI '20, GitHub availability, Teams SoCC '22) | usenix.org, arxiv.org, github.blog (blocked; snippets) | 2026-11-17 | 2 | snippets only except Gandalf abstract | Used: change failure about 5% (Meta, DORA elite); deploy outages 31-70 min (GitHub 2025); 17% of incidents lacked monitors (Teams) |
| Mozilla performance time series and alerts (Zenodo 14642238/15465568, CC BY 4.0, arXiv 2503.16332) | zenodo.org/records/15465568 | 2026-11-17 | 1, 2 | reachable; alerts 17 MB fetched, series 543 MB not | Used: 3,912 alert groups with human verdicts; 18.1% of triaged groups were noise (CI, not production) |
| SAP performance-regression data set | github.com/SAP/performance-regression-data-set | 2026-11-17 | 1 | github.com reachable (not opened yet) | Candidate: versioned performance measurements for regression-detection research |
| Uber microservice traces, "The Tale of Errors in Microservices" (SIGMETRICS 2025; Zenodo 13947828, superseded by 13947827 / 13952896; CC BY 4.0) | zenodo.org/records/13947828 | 2026-11-17 | 3 | reachable; about 90 pieces of 231 MB plus a 13.9 GB file | Not used: production traces with error tags but no deploy labels; tens of GB; would only add error burstiness |
| ASOS online-experiment dataset (arXiv 2111.10198, OSF) | osf.io | 2026-11-17 | 2 (indirect) | not checked (host) | Not useful: decision metrics of 70+ A/B tests, no latency or error guardrails reported |
| Kayenta/Spinnaker canary false-positive studies | spinnaker.io, launchdarkly.com, cloud.google.com | 2026-11-17 | 2 | search only | No published false-positive rates; practitioner notes only (too many metrics cause false failures; at least 50 points per metric) |

**2026-11-17 status histories** (`reports/data-search-2026-11-17-status-histories.md`):
| Source | URL | Checked | Kind | Access | Verdict |
|---|---|---|---|---|---|
| GitHub status history | www.githubstatus.com/history.json?page=N | 2026-11-17 | 2 | public JSON, 14 pages | Used: 698 incidents Jun 2023 to Nov 2026; change-caused 40-46%, median 77 min |
| Atlassian status | status.atlassian.com/history.json | 2026-11-17 | 2 | public JSON | Not useful: 25 incidents, mostly maintenance |
| The VOID | thevoid.community | 2026-11-17 | 2 | needs host www.thevoid.community | Not read |

**2026-11-17 dead-end searches (Claude, D53 goal; do not repeat):** public canary-vs-baseline telemetry datasets (vendor blogs only); Kubernetes deployment datasets with rollback labels (none); MSR datasets of GitHub deployment statuses (none; the API keeps statuses only 90 days); mobile staged-rollout halt datasets (vendor blogs only; one unverified "320 releases, 77.5% clean" claim).
| Microsoft cloud-monitoring-dataset | github.com/microsoft/cloud-monitoring-dataset | 2026-11-17 | 3, 4 (generic) | MIT; 9.9 MB; 67 production series hourly/minute, 299 labelled segments | Fetched to `data/cloud-monitoring-dataset/`; not canary or errors; sanity check only |
| Numenta NAB | github.com/numenta/NAB | 2026-11-17 | 3, 4 (generic) | MIT-style; data 9.3 MB | Fetched to `data/NAB/`; one real latency series with 3 windows |
| AIOps 2018 KPI | github.com/NetManAIOps/KPI-Anomaly-Detection | 2026-11-17 | 3, 4 (generic) | MIT; anonymous KPIs, 1 and 5 min, 933 segments | Train file in `data/KPI-Anomaly-Detection/`; meanings hidden |
| mooselab DevOpsDataCollection | github.com/mooselab/DevOpsDataCollection | 2026-11-17 | — | README of links only | Fetched README; no data; nothing new of value |
| ChronoGraph | arxiv.org/abs/2509.04449, github.com/bit-ml/ChronoGraph | 2026-11-17 | 3 | Apache-2.0; 708 services, 30-min, 17 labels; Git LFS 1.8 GB + 3 x 1.1 GB | Not fetched (size); edge files have 5xx, latency but coarse |
| LEMMA-RCA | arxiv.org/abs/2406.05375, zenodo.org/records/20516735 | 2026-11-17 | 4 | CC BY(-NC)-ND; data on www.lemmarca.info (blocked), 765 GB | Not fetched; lab-like microservice faults |
**More 2026-11-17 dead ends (Claude):** arXiv/ACM canary-analysis or safe-deployment papers with released data (Google CAS in ACM Queue, Gandalf NSDI '20, Upwork, Airbnb, Uber ML rollouts: descriptions only, no data). One extra statistic, from a blog (secondary): CloudKitchens reports that "well over 75%" of its outages were triggered by bad deployments (techblog.cloudkitchens.com, "Deployment Confidence in Era of AI Coding").
| Ubuntu SRU regression rate (bugs tagged regression-update / SRUs published) | api.launchpad.net (bug search by tag), documentation.ubuntu.com/project/SRU | 2026-11-17 | 2 | needs hosts api.launchpad.net, launchpad.net | Lead: no published rate; countable per year from Launchpad, a real per-update bad rate to set beside our 5% |
| Fedora Bodhi update outcomes (unpushed after negative karma, regressions) | bodhi.fedoraproject.org/updates/ (JSON API) | 2026-11-17 | 2 | needs host bodhi.fedoraproject.org | Lead: per-update outcome counts; only old 2010 statistics and an unmaintained tool (taskmetrics) found |
| Cloud Uptime Archive (Zenodo 14712442, MIT, 2025) | zenodo.org/records/14712442 | 2026-11-17 | 2 (durations only) | reachable; about 2 MB of per-service CSV/parquet | Not used: outage start, end and severity for about 35 services (operator and user reports), no causes, so deploy-caused outages cannot be separated |
| OpenRCA (Microsoft) | github.com/microsoft/OpenRCA | 2026-11-17 | 4 | 64 GB on Google Drive | Not used: root-cause benchmark, provenance unverified, no canary split |
| Per-endpoint Train-Ticket dataset (Zenodo 24097673, CC BY 4.0) | zenodo.org/records/24097673 | 2026-11-17 | 3, 4 (lab) | reachable | Not used: lab fault injection, overlaps RCAEval and AnoMod |
**2026-11-17 dead ends, broad round 2:** per-version crash/ANR open datasets (vendor dashboards only); feature-flag/experiment guardrail data; Huawei/Alibaba/Tencent change datasets; CrUX (no errors, aggregates only); radar.cloudflare.com and har.fyi refused by the proxy.
| SAP performance-regression-data-set (small 2021, large 2022) | github.com/SAP/performance-regression-data-set | 2026-11-17 | 3, 4 (weak) | Public GitHub, CC BY 4.0; small 0.28 MB (25 labelled series), large 1.68 GB (7,522 series, no labels, not downloaded) | Used: `data/sap_hana_small/`; healthy build-to-build wobble (stable 0.5-1.2%, noisy 3-22%) and 5 regression steps (+9% to +68%); test-rig timings, no base rate, see `reports/data-search-2026-11-17-github-leads.md` |
| mooselab DevOpsDataCollection | github.com/mooselab/DevOpsDataCollection | 2026-11-17 | — | Public GitHub; README index only, no data, no licence file | Not useful: index of other datasets; new pointers (IBM Zenodo 14062900, ICPE 2022 MongoDB challenge, ICPE 2023 JMH, NAB) not opened |
| MongoDB Performance Test Result Dataset (ICPE 2022 data challenge, Zenodo 5138516, CC BY 4.0) | zenodo.org/records/5138516 | 2026-11-17 | 2, 3, 4 (CI, not traffic) | reachable; one 3.07 GB tgz (needs the user's approval, over 100 MB) | Lead: CI performance results with detected change points and triage decisions; could give a real "share of automated alerts that were noise" beside T4; not downloaded |
| IBM Cloud Console anomaly dataset (Zenodo 14062900) | zenodo.org/records/14062900 | 2026-11-17 | 1-3 | already in use | Same dataset as `data/ibm/` (T2 and the noise fit); mooselab pointer adds nothing new |
| Chromium perf sheriffing docs | chromium.googlesource.com/chromium/src/+/refs/heads/main/docs/speed/perf_regression_sheriffing.md | 2026-11-24 | 2 | public docs | Process only; "Invalid" alert state exists; no public dump found |
| Chromeperf / Skia Perf anomaly API | skia.googlesource.com/buildbot/+/main/perf/ | 2026-11-24 | 2 | public code refs | No documented open endpoint for triage state; check Catapult API README and Skia API.md |
| ICPE 2022 triage papers and replication repo (Bauer et al.; Chen et al.) | research.spec.org/icpe_proceedings/2022/companion/p29.pdf; github.com/DescartesResearch/ICPE_DATA_CHALLENGE22 (not opened) | 2026-11-24 | 2 | papers public; repo size and licence unknown | Candidate: labelled MongoDB change-point triage with classifier; same data as Zenodo 5138516 |
| Pinterest deployment validation talk | infoq.com (host does not resolve here) | 2026-11-24 | 2 | not read | Candidate: engineers label flagged canaries real vs false positive; no rates in snippet |
| Go perf dashboard / golang perf-regression label | go.dev/wiki/PerformanceMonitoring; github golang/go (not queried) | 2026-11-24 | 2 | public wiki | Dead end: dashboard unmaintained; no labelled dataset |
| arXiv 2610.09023 (CPD methods for perf regression) | arxiv.org/pdf/2610.09023 | 2026-11-24 (snippet only) | 2, 4 | arXiv | Candidate: check data-availability section |
| arXiv 2301.03034 (Hunter, DataStax CPD) | arxiv.org/pdf/2301.03034 | 2026-11-24 (snippet only) | 2 | arXiv | Candidate: check for a data release |
| Netflix / Spotify / Meta canary precision figures | web search | 2026-11-24 | 2 | none found | Dead end: no published false-positive rates |
| AIOps Challenge 2020 data (NetManAIOps) | github.com/NetManAIOps/AIOps-Challenge-2020-Data | 2026-11-24 | 3, 4 | Public GitHub; licence and size not checked; Stage Two not listed | Candidate: real production failure log with times; no canary split or deploy labels |
| Tianchi RCA100 (Alibaba OpenTelemetry Demo faults) | arxiv.org/pdf/2606.29193 (snippet) | 2026-11-24 | 4 | about 3.4 GB, CC BY-NC-SA 4.0; over 100 MB, not downloaded | Not useful: chaos-injected faults, no real releases |
| Chrome 79 Android rollout halt (Dec 2019) | techspot.com, itpro.com (news) | 2026-11-24 | 2 | News only | Anecdote: bad staged release, under 15% of devices reached; no per-window data |
| Steam patch rollbacks (Yakuza 0, Peak, Hunt: Showdown 1896, RE Village) | pcgamer.com, steamdb.info/patchnotes | 2026-11-24 | 2 | Public web, text and patch notes | Labelled bad releases with dates; no crash or error metrics |
| mastodon.social status history (Atom) | status.mastodon.social/en-us/history.atom | 2026-11-24 | 2 | Public feed | Low: incident list, release cause not confirmed |
| Web searches: staged-rollout canary datasets; Steam crash-rate datasets; Home Assistant regression metrics; Mastodon release regressions; AIOps change-event datasets; Chrome/Android crash dashboards | web search | 2026-11-24 | 1, 2 | None found | Dead ends (see reports/data-search-2026-11-24-bad-releases.md) |
| Spinnaker canary best practices (baseline design) | spinnaker.io/guides/user/canary/best-practices/ | 2026-11-24 | 2 (design only) | public docs, Apache-2.0 | Used as citation: same-time, same-version baseline; no offset numbers |
| Spinnaker canary judgment (NetflixACAJudge, meanRatio) | spinnaker.io/guides/user/canary/judge | 2026-11-24 | 2 (design only) | public docs | Effect-size definition only; no healthy-release ratios |
| Kayenta announcement (Google Cloud blog) | cloud.google.com/blog/products/gcp/introducing-kayenta-an-open-automated-canary-analysis-tool-from-google-and-netflix | 2026-11-24 | 1 (design only) | public blog | Baseline of about 3 instances, 1% canary share; no measured offsets |
| Google/Waze canary lessons learned | cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze | 2026-11-24 | 1 (qualitative) | public blog | Lists canary-vs-production skew sources (warm-up, heap, LB); no sizes |
| SRE Workbook ch. 16 Canarying Releases | sre.google/workbook/canarying-releases/ | 2026-11-24 | 1 | public, CC BY-NC-ND; snippet only | Candidate: full chapter not read; check for worked comparison numbers |
| Google CAS paper and PDF | research.google/pubs/canary-analysis-service/ ; sre.google/static/pdf/canary_analysis.pdf | 2026-11-24 | 1 | public; PDF link not opened | Candidate: check PDF for worked example before dismissing |
| Microsoft Research A/A' same-build experiment | microsoft.com/en-us/research/?p=770860 | 2026-11-24 | 1 (indirect) | public web page | Same build under two labels: about 30% of metrics moved before filtering; not canary; citation for same-build control |
| Flagger latency thresholds (secondary blogs) | oneuptime.com (Flagger latency rollback guide) | 2026-11-24 | 1 (thresholds only) | public, unverified | Chosen thresholds (p95 +10%, p99 +20%), not measured offsets; low reliability |
| GrowthBook and Spotify A/A testing docs | docs.growthbook.io/kb/experiments/aa-tests ; confidence.spotify.com/glossary/aa-testing | 2026-11-24 | — | public docs | Multiple-metric false-positive arithmetic only; no canary data |
| Web searches: canary-vs-baseline offset, same-version canary latency, SREcon, Kayenta A/A rates | web search | 2026-11-24 | 1 | none found | Dead end: no published healthy-release offset or canary false-positive rate |
| Google SRE Workbook ch. 16 "Canarying Releases" | sre.google/workbook/canarying-releases/ | 2026-11-24 | 1 | Host did not resolve (blocked) | Unverified: re-check once sre.google is allowed |
| Google Canary Analysis Service paper and page | sre.google/static/pdf/canary_analysis.pdf; research.google/pubs/canary-analysis-service/ | 2026-11-24 | 1 | Hosts did not resolve (blocked) | Unverified: re-check once sre.google and research.google are allowed |
| Chromeperf (Catapult dashboard) and Skia Perf alert export | chromium.googlesource.com/catapult/+/HEAD/dashboard/; skia.googlesource.com/buildbot/+/main/perf/ | 2026-11-24 | 2 | Hosts did not resolve (blocked); endpoints and login status unknown | Unverified: re-check once both hosts are allowed |
| arXiv 2610.09023 (change-point detection) and arXiv 2301.03034 (Hunter) | arxiv.org/abs/2610.09023; arxiv.org/abs/2301.03034 | 2026-11-24 | 4 | Host did not resolve (blocked) | Unverified: re-check once arxiv.org is allowed |
| ICPE_DATA_CHALLENGE22 (README and file listing only) | github.com/DescartesResearch/ICPE_DATA_CHALLENGE22 | 2026-11-24 | 4 | GitHub, no LICENSE file found, 11 commits, no sizes shown | Citation only: licence unknown; data and triage labels not opened (pre-registration) |
| dotnet/perf-autofiling-issues (bot-filed .NET regressions; Noise / Look Again labels) | github.com/dotnet/perf-autofiling-issues | 2026-11-24 | 2, 3 | GitHub search counts; 28,786 regression issues, 3,407 labelled Noise (11.8%; 25.7% of closed); licence unread | **Usable** for noise share; Noise origin (bot vs triager) unknown; see `reports/data-search-2026-11-24-perf-triage.md` |
| rust-lang/rust perf-regression PRs | github.com/rust-lang/rust (labels perf-regression, perf-regression-triaged) | 2026-11-24 | 2, 3 | GitHub search counts; 3,750 labelled, 1,927 triaged; no real/noise label | Candidate: noise needs triage-comment reading |
| rust-lang/rustc-perf triage folder | github.com/rust-lang/rustc-perf/triage | 2026-11-24 | 2 | tree page HTTP 403; repo contents not enabled for session | Candidate, blocked here: needs add_repo |
| speed.python.org, LLVM compile-time tracker | speed.python.org, llvm-compile-time-tracker.com | 2026-11-24 | 3 | proxy CONNECT 403 | Dead end here |
| Go, PyPy, V8/WebKit, Julia Nanosoldier, Kubernetes perf-tests | (listed in brief) | 2026-11-24 | 2, 3 | not opened | Not checked this session |
| IODA public API (outage signals, country and AS level) | api.ioda.inetintel.cc.gatech.edu | 2026-11-24 | 3, 4 | Proxy-blocked (403) this session; public API, no token expected (unverified) | Candidate, blocked: no canary split; Facebook 2021 BGP push was not staged |
| RIPE RIS, RIPE Atlas, RIPE Stat | data.ris.ripe.net, ris-live.ripe.net, atlas.ripe.net, stat.ripe.net | 2026-11-24 | 2, 3 | Proxy-blocked (403) this session | Candidate, blocked: BGP pushes are rarely staged, low fit |
| Cloudflare Radar (site and API) | radar.cloudflare.com, api.radar.cloudflare.com | 2026-11-24 | 3 | Proxy-blocked (403); API likely needs a token (unverified) | Blocked; not requested (token) |
| Cloudflare blog post-mortems | blog.cloudflare.com | 2026-11-24 | 2 | Proxy-blocked (403) | Not read |
| Facebook engineering outage post (2021) | engineering.fb.com | 2026-11-24 | 2 | Proxy-blocked (403) | Not read |
| Internet Archive / Wayback status pages | archive.org, web.archive.org | 2026-11-24 | 2 | Proxy-blocked (403) | Not read |
| ThousandEyes outage pages, Catchpoint | thousandeyes.com, catchpoint.com | 2026-11-24 | 3 | Proxy-blocked (403) | Not read |
| Cloudflare status incidents (www.) | www.cloudflarestatus.com/api/v2/incidents.json | 2026-11-24 | 2 | Public JSON, 200, 50 incidents (11 to 24 Nov 2026) | Weak: 2 with rollback wording, no telemetry |
| GitLab production incident issues (API) | gitlab.com/api/v4/projects/gitlab-com%2Fgl-infra%2Fproduction/issues | 2026-11-24 | 2 | Public API, anonymous, 200; 144 issues via search | Candidate: about 10 canary or rollback incidents with dates (e.g. 19957, 20516, 21873); text only, no numbers or charts |
| OpenAI status feed | status.openai.com/api/v2/incidents.json | 2026-11-24 | 2 | Public JSON, 200, 25 incidents | Dead end: no rollback or canary wording |
| GitHub repo search (outage, rollback, canary datasets) | api.github.com via gh | 2026-11-24 | 2, 3, 4 | Public API | Dead end: demos and unrelated repos only |
| arXiv export API; OSF, figshare, DOI, data.gov, CAIDA | export.arxiv.org and others | 2026-11-24 | — | Refused by the proxy | Not reachable |
| ASOS Digital Experiments Dataset (OSF 64jsb; arXiv 2111.10198) | osf.io/64jsb | 2026-11-24 | 2 | OSF blocked (CONNECT 403); daily/12-hourly cumulative checkpoints, 78 real A/B experiments, A/A not stated | Candidate, best lead: see data-search-2026-11-24-ab-experiments.md |
| arXiv 2610.09023 replication package (CPD, labelled perf series) | zenodo.org/records/18889836 | 2026-11-24 | 2, 4 | arXiv reachable; Zenodo 2,286.5 MB, CC BY 4.0, not downloaded | Candidate (labelled alerts, not A/B) |
| arXiv 2301.03034 Hunter; MongoDB perf dataset on Zenodo | arxiv.org/abs/2301.03034 | 2026-11-24 | 2 | arXiv reachable; Zenodo record not fetched (timeouts) | Candidate: check Zenodo size before any download |
| Upworthy Research Archive | osf.io/jd64p | 2026-11-24 | 2 (indirect) | OSF blocked; CC BY 4.0; overall results only per ASOS survey | Dead end for per-interval data |
| Criteo uplift; Hillstrom (MineThatData) | criteo.com; minethatdata.com | 2026-11-24 | — | both blocked (CONNECT 403) | Dead end: single snapshot, no A/A |
| Yahoo! R6 / R6B | research.yahoo.com; webscope.sandbox.yahoo.com | 2026-11-24 | — | both blocked (CONNECT 403) | Dead end: bandit logs |
| Open Bandit Dataset (ZOZOTOWN) | github.com/zozotech/open-bandit-pipeline; open.obp.ai | 2026-11-24 | — | GitHub 403; open.obp.ai blocked; PyPI obp reachable (code only) | Dead end: impression-level bandit logs |
| Expedia / Booking published A/A results | web search | 2026-11-24 | 1 | none public per-interval found | Dead end |
| Kaggle A/B sets (Ad A/B Testing; Synthetical A/B-Tests) | kaggle.com | 2026-11-24 | — | kaggle.com blocked | Dead end: synthetic or overall-only per ASOS survey |
| Bugzilla REST (rollout, halt, staged, paused, Play Store, percent rollout queries; Firefox for Android, iOS, Focus, Thunderbird) | bugzilla.mozilla.org/rest/bug | 2026-11-24 | 2 | Public JSON, no auth, 200 | Dead end: halts absent; "rollout" hits are Nimbus experiments |
| GitHub issue search for halted or paused staged rollouts (16 phrasings, is:issue) | api.github.com via gh search/issues | 2026-11-24 | 2 | Public search; totals 2 to 1,596 per phrase | Dead end: infrastructure and plan issues; no per-stage numbers |
| Open-source mobile app repos (Signal, Element, Wikipedia, DuckDuckGo, Bitwarden, Tusky, Organic Maps, Home Assistant, Nextcloud, Fenix, Mastodon, Thunderbird Android) | github.com via gh search | 2026-11-24 | 2 | Search works; repo reads refused (403, not enabled for session) | Dead end: general bugs only; Nextcloud #12065 is a proposal |
| Nextcloud Android #12065 (incremental Play rollouts) | github.com/nextcloud/android/issues/12065 | 2026-11-24 | 2 | Read via search body only (repo read refused) | Proposal, no data |
| Google Play and App Store staged-rollout records | play.google.com; apps.apple.com | 2026-11-24 | 2 | Play blocked (403); rollout percentages not public | Dead end |
| Kubernetes CI triage data (failure_data.json, history/) | storage.googleapis.com/k8s-triage/failure_data.json | 2026-11-24 | 2, 3 | Public GCS JSON, 200; 6.58 MB downloaded to scratchpad; 296,824 runs, 2026-11-10 to 11-24 | Usable: run outcomes; FAILURE 5.1%; pass-after-fail 50% (periodic) and 60% (PR), a loose proxy only; no noise label |
| Zenodo 10531160 (Flaky and True Failures Logs, 230,439 test failures) | zenodo.org/records/10531160 | 2026-11-24 | 3, 4 | CC BY 4.0; 5 archives under 5 MB sampled; labels FLAKY and KILLED | Candidate: 3,766 FLAKY vs 831 KILLED rows (about 82% flaky); KILLED meaning to verify; test-level, not gate |
| Zenodo 5014076, 13912487, 10639030 (other flaky-test datasets) | zenodo.org/records/5014076 etc. | 2026-11-24 | 3 | 175 MB, 0.3 MB, 534 MB files | 13912487 small but not opened; the other two over the limit |
| OpenShift release controller and Sippy | sippy.dptools.openshift.org; mirror.openshift.com | 2026-11-24 | 2 | Sippy CONNECT 403; mirror not reachable | Blocked; retry in a later session |
| Mozilla Treeherder API (intermittent and backout labels) | treeherder.mozilla.org/api/ | 2026-11-24 | 2, 3 | CONNECT 403 this session (200 on 2026-11-13) | Blocked this session; retry |
| Kubernetes TestGrid and Prow | testgrid.k8s.io; prow.k8s.io | 2026-11-24 | 2 | CONNECT 403 | Blocked |
| Chromium LUCI (ci.chromium.org) | ci.chromium.org | 2026-11-24 | 2 | CONNECT 403 | Blocked |
