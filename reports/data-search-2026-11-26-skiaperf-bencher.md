# Data search 2026-11-26: Skia Perf instances and Bencher

All results below come from real requests made 2026-11-26 (curl, 1 request/s per host, no login, no git clone). Samples are in `data/skiaperf/androidx-perf.skia.org/sample_clusters.json` (60 clusters, author/owner dropped) and `data/bencher/` (alerts and one perf series). Both gitignored.

## Verdict (short)

- Skia Perf: **cannot be a labelled before/after test.** Public access and series retrieval work, but every regression the public API returns is "untriaged"; triage labels need login. Only androidx has any alerts (webrtc: 0 in 12 months; emscripten: no alert configs; angle needs login).
- Bencher: **not a Mozilla-style test either, and only one project is enumerable.** Alerts and series are public for the `bencher` project (633 alerts), but statuses are active/dismissed/silenced, not real-vs-noise, and a dismissal is a weak proxy. Public project listing needs auth.

## Skia Perf

Source read at skia.googlesource.com/buildbot (perf/go/frontend/api/regressionsApi.go, anomaliesApi.go; perf/go/regression/types.go).

| Instance | (a) public without login | alert configs | clusters, Dec 2024 - Nov 2025 | (b) triage labels visible |
|---|---|---|---|---|
| androidx-perf.skia.org | yes | 3 (stepfit) | 463 clusters (about 620 low/high regressions) | only `untriaged` (311 high, 309 low); none positive/negative/ignored |
| webrtc-perf.luci.app | yes | 6 | 0 clusters, 2869 commits scanned | none |
| emscripten-perf.luci.app | yes | 0 | 0 | none |
| angle-perf.luci.app | **no**: HTTP 303 redirect to https://luci.app/login/ | - | - | - |

Also androidx 2024: 315 clusters, all `untriaged`; 2023: 0.

(b) Meaning of statuses, from types.go: `untriaged` (new), `ignored` (sheriff ignored it), `positive` ("this change in performance is OK/expected"), `negative` ("this regression is a bug"). These exist only in the regressions store. Hence negative = real bad regression, positive = acceptable change, ignored = dismissed, as guessed. But the public data shows none of them being set. `/_/anomalies/sheriff_list`, `/_/anomalies/anomaly_list` and `/_/triage` all answer "You must be logged in" (I sent one empty POST to /_/triage to confirm; it was rejected). Skia's `/_/regressions` (GET) needs limit/offset/sub_name params and returned 400 for my attempts; not resolved.

(c) Counts: negative 0, positive 0, ignored 0, untriaged about 620 (androidx, 12 months). Probably the alerts are stored but nobody triages in this instance, or triage is stored in an issue tracker we cannot see.

(d) Series retrieval works:
- List: `curl -sL -A canary-course-project -X POST -d '{"begin":1732579200,"end":1764115200,"subset":"all"}' https://androidx-perf.skia.org/_/reg/` (8-9 MB JSON; per commit row, columns per alert config, each with low/high step_fit {step_size, least_squares, turning_point, regression}, `low_status`/`high_status`, param summaries, a 19-point centroid, and `frame.dataframe` with the one exemplar trace around the step).
- Any trace: POST `/_/frame/start` with `{"begin":..,"end":..,"queries":["device_name=sargo&metric=frameDurationCpuMs&os_version=API_30_R&stat=P50"],"num_commits":50,"request_type":1}` returns a status URL; GET it (`/_/status/<id>`) after a few seconds; `results.dataframe.traceset` holds the values (50 points returned). Also `/_/reg/count`, `/_/initpage/` (paramset).

Pull time: the alert list is 3 requests (about 25 MB); traces are one frame call each, so a full pull is under 1 hour. But with no labels, there is nothing to score.

Possible use: treat stepfit detections as unlabelled data (step size vs noise), or use the three-way offline replay of series. It would not be a "real vs noise" test.

## Bencher (api.bencher.dev, v0.6.17)

(a) Public access: yes for projects marked public, by slug, no token. `GET /v0/projects?public=true` returns 404 and `/v0/projects` without a token is not available; `/v0/organizations` needs a bearer token (stated in the error). So public projects cannot be listed; I could only reach `bencher` (the Bencher project itself). A guessed slug (`rustls-perf`) returned "may be private". I did not search further for slugs.

(b) Labels: alert `status` in {active, dismissed, silenced}. As I understand the Bencher design (not verified from docs in this session): active = open, dismissed = a user chose to dismiss it (probably "not a real problem"), silenced = suppressed automatically (e.g. its threshold, branch or benchmark was archived or replaced). There is no "real/fixed" label, so only dismissed is a noisy-alert proxy, and fixed-or-real cannot be told apart from active.

(c) Counts, project `bencher`, all time: 633 alerts: silenced 436, dismissed 169, active 28. All are `upper` limit. Created: 2023 many (about 150+), 2025: 85, 2026: 546 (modified-year; creation is mostly 2023-2026). Count call: `curl -sL -A canary-course-project "https://api.bencher.dev/v0/projects/bencher/alerts?per_page=255&page=1"` (`X-Total-Count` header gives the total; per_page=255 worked, 3 pages). Last 12 months not separately counted.

(d) Series: yes. `GET /v0/projects/bencher/perf?branches=<uuid>&testbeds=<uuid>&benchmarks=<uuid>&measures=<uuid>&start_time=<ms>&end_time=<ms>` returned 65 points (70 KB) with value, lower/upper value, git hash, report id, and the alert/boundary where one fired. UUIDs come from the alert objects.

Verdict: usable as a small before/after test only with the weak label "dismissed (169) vs silenced/active", from one project, with a single threshold method, so it is thin evidence. A full pull is about 3 alert pages plus up to about 170 perf calls: under 10 minutes.

## Summary table

| Source | Public | Triage labels | Counts | Series | Labelled test? |
|---|---|---|---|---|---|
| androidx-perf | yes | none public (login) | 0 neg / 0 pos / 0 ign / about 620 untriaged | yes | no |
| webrtc-perf | yes | none | 0 alerts | yes | no |
| emscripten-perf | yes | no alert configs | 0 | yes | no |
| angle-perf | no (login) | - | - | - | no |
| Bencher `bencher` | yes | active/dismissed/silenced | 28 / 169 / 436 | yes | weak at best |
