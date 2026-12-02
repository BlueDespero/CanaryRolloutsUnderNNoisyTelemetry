# Incident corpora that can be counted (search of 2026-11-17)

**Method.** Read the three earlier reports first. Fetched two corpora and counted ourselves. Hosts: zenodo.org (API worked), raw.githubusercontent.com and PyPI (worked). Blocked (proxy 403): thevoid.community, status.atlassian.com, githubstatus.com, api.github.com. Data is in `data/incidents/` (gitignored). Note: all corpora below hold only reports that providers chose to publish, so they over-represent big outages. They give shares of *incidents*, not the chance that a release is bad.

## Ranked corpora

| # | Corpus | Size, period | Fields | Licence | Access | Verdict |
|---|---|---|---|---|---|---|
| 1 | Zenodo 14010282 "Cloud Incident Reports" (VU Amsterdam) | 5.8 MB zip. Raw+clean text: AWS 774, Azure 127, GCP 2,186 incidents (2016-2024). Hand-labelled subset: AWS 150, Azure 95, GCP 215 | Labelled subset has start time, end time, symptom class, root-cause class (DEPLOY, CONFIG, OVERLOAD, EXTERNAL, MAINTAIN...). No detection source, no severity | CC BY 4.0 | Fetched OK | Best for duration of change-caused incidents. Root cause is labelled only for Azure (95) and part of GCP (34); AWS has none |
| 2 | incident2chaos corpus (github yogeshramaswamy608/incident2chaos, PyPI incident2chaos 0.1.2, `data/corpus.csv`) | 497 postmortems (491 in scope), AWS 18, Azure 81, GCP 172, Cloudflare 42, GitHub 184; 2011-2026 | Trigger class per report (T1 code deploy, T2 config change, T3 planned operation, T13 operator error...), fault class, evidence quote, date, URL. No durations, no detection | Apache-2.0 (code and corpus as packaged) | Fetched OK | Best for the share of incidents triggered by deploys and config changes. Coded by a model first pass (the `coded_by` column says so), so treat as indicative |
| 3 | Microsoft Cloud Incidents Dataset (TIB listing) | unknown | severity, time-to-mitigate reported in earlier log | not seen | tib.eu not tried; needs host service.tib.eu | Still unread |
| 4 | danluu/post-mortems README | about 256 link lines, about 74 mention deploy, config, rollback or push | Link plus one-line summary; no times | none stated | raw.githubusercontent works | Text only; keyword counts are too crude to use |
| 5 | VOID (Verica Open Incident Database) | thousands of public reports | would give duration, tags | unknown | thevoid.community blocked | Needs host thevoid.community; no data seen |
| 6 | Statuspage JSON feeds (GitHub, Atlassian, Cloudflare) | recent months only | start/resolve times, text | public | githubstatus.com and status.atlassian.com blocked here (Cloudflare was read earlier) | Needs hosts www.githubstatus.com, status.atlassian.com |

## Counts (own computation)

**A. Zenodo 14010282, labelled subset, root-cause class.** Filter: `label_root_cause_category` contains DEPLOY or CONFIG; duration = end minus start, kept if 0 to 48 h.
- Azure (95 post-incident reviews): DEPLOY 33, CONFIG 14, EXTERNAL 15, OVERLOAD 13, OTHERS 10, MAINTAIN 7, UNKNOWN 3. **Deploy or config = 47/95 = 49%.** Median duration, deploy or config: 316 min (n=44); other causes 310 min (n=45). No difference.
- GCP (215 labelled, but only 34 have a root-cause class): DEPLOY 15, CONFIG 7, OTHERS 4, EXTERNAL 4, OVERLOAD 3, MAINTAIN 1. **Deploy or config = 22/34 = 65% of those with a class** (10% of all 215). Median duration deploy or config 188 min (n=16) vs 66 min for all the rest (n=102, mostly unclassified, so not comparable).
- AWS (150): root-cause class empty; median duration of all 133 usable incidents 115 min.
- Caveat: Azure PIRs are written only for larger incidents, so about 5 hours is a severe-incident duration, not a typical bad-deploy duration.

**B. incident2chaos, 491 in-scope reports.** Filter: `trigger_primary` in {T1 code deploy, T2 config change}.
- **T1+T2 = 153/491 = 31%** (T1 alone 68 = 14%, T2 alone 85 = 17%). 87 reports (18%) state no trigger (T99); among the 404 that do, T1+T2 = 38%. T13 operator error is a further 5 (1%); T3 planned operation 84 (17%) could include rollouts.
- By source: Cloudflare 54%, GCP 37%, Azure 30%, GitHub 23%, AWS 17%.

## Use for the model
- Share of serious incidents caused by deploys or config changes: about 30-50% (31% of all, 38% of stated, 49% Azure, 65% of labelled GCP). It agrees with Teams "about 40% code or config".
- Duration of change-caused incidents in public reports: median 3-5 h. These are large incidents; mitigation time in our minutes scale for ordinary bad releases must come from elsewhere (DORA).
- Neither corpus records detection source or severity per incident, so the silent share (0.30) and severity split (q = 0.27) get no new evidence here.

## Hosts needed
thevoid.community (VOID), www.githubstatus.com, status.atlassian.com, service.tib.eu (Microsoft dataset), github.com (full clone of incident2chaos is not needed; PyPI gave the data).
