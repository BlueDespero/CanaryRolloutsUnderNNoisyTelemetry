# Broad data search, 2026-11-14

Sources not in `reports/data-search-log.md`. Searched with web search; most pages were seen only as search snippets because `arxiv.org` and `zenodo.org` did not resolve from this session (DNS failure, so those records are unverified). Nothing was downloaded.

Kinds: 1 = canary vs control telemetry, 2 = labelled good/bad deployments, 3 = healthy production telemetry, 4 = fault effect sizes.

| Source | URL | Checked (2026-11-14) | Kind (1–4) | Access | Verdict |
|---|---|---|---|---|---|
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

## Searches that found nothing useful (do not repeat)

- "canary release dataset zenodo deployment telemetry error rate latency": only OpenTelemetry tutorials and blog posts.
- "change-induced incident dataset deployment labels public artifact release engineering paper": only related papers with restricted data.
- "Azure public trace deployment events incident dataset": no Azure deployment or incident trace.
- "Alibaba cluster trace fault injection dataset deployment": production traces only; no injected faults.
- "public Grafana dashboard canary release version metrics open source": only tooling guides, no live public canary dashboard.
- "Kubernetes release blocker issues dataset rollback history": no curated dataset.
- "online controlled experiment dataset A/B test error rate latency guardrail": only vendor blogs and LLM A/B pages; no downloadable data.

## Not checked

- arxiv.org and zenodo.org did not resolve from this session, so the Prime Video, bank and Zenodo records are judged from search snippets. Allow these hosts in the session network settings to verify them.
