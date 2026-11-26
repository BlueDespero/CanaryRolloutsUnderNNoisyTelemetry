# Gemini's third report: checked live (26 Nov 2026)

Input: Gemini's "Third Search Report", which answered `reports/gemini-prompt-3.md`. Gemini
itself found no qualifying source beyond Mozilla Perfherder. I checked the open points
live, without a login.

## Its one Tier A claim: Mozilla Beta and Firefox Android (Zenodo 14642239)

- **The data set is real:**
  - "A Dataset of Performance Measurements and Alerts from Mozilla (Data Artifact)",
    arXiv 2503.16332, DOI 10.1145/3680256.3721973;
  - Zenodo 14642239, CC BY 4.0, one file `mozilla-data.zip` of 1,109,679,153 bytes.
- **It is Perfherder.** We already read Perfherder through its public API, so the 1.1 GB
  zip is not needed.
- **Its "true" class is not ours.** It counts `downstream`, `reassigned`, `improvement`
  and `wontfix` as true. T6 counts only `backedout` and `fixed` as real, against
  `invalid`.
  - A downstream alert repeats an alert already raised on autoland, so it is not an
    independent case.
  - An improvement is not a regression.
- **Live counts by T6's definition**, all frameworks and all time, per repository
  (`/api/performance/alertsummary/?repository=..&status=..`):

  | Repository | backed out | fixed | invalid | untriaged |
  |---|---|---|---|---|
  | autoland (used in T6/T6b) | 39 | 86 | 986 | 1,500 |
  | mozilla-beta | 0 | 0 | 11 | 146 |
  | mozilla-release | 0 | 0 | 2 | 1 |
  | mozilla-central, comm-central | 0 | 0 | 0 | 0 |

  `firefox-android` is no longer listed among the live repositories. The paper's table
  gives it only 12 invalid alerts.
- **Verdict:** nothing new. Beta and Android regressions are triaged on autoland, which
  T6 and T6b already cover.
- **Useful anyway:** the paper is a peer-reviewed citation for the Perfherder data. It is
  added to `paper/refs.bib` as `besbes2025mozilla`, with the venue to be verified, next
  to `data_perfherder`.

## Its Tier B lead: Go

- GitHub search, from 2023 on: 31 golang/go issues labelled Performance with "regression"
  in the title, 21 of them closed as completed.
- Go merges through Gerrit, so reverts can't be found as GitHub pull requests (only 1
  matched).
- Many issues are release-to-release reports, not tied to a dashboard series, and the
  dashboard warns that commits are tested sparsely.
- `perf.golang.org/dashboard/data.json` returned 404, and `perfdata.golang.org` is not
  allowed.
- **Verdict:** fewer than 30 confirmed regressions with a series. It fails Tier B.

## The rest

Gemini's own rejections stand, and none needed a recheck:
- .NET: no public series;
- Lucene: 18 notes in 15 years;
- Elasticsearch: no code-regression notes;
- Tor Metrics: about 10 to 15 bad releases, no denominator;
- Socorro: 6-month retention;
- Microsoft cloud-monitoring: anomalies, not changes;
- Homebrew: rolling aggregates;
- Sentry: needs a token.

## Conclusion after three rounds

Three independent search rounds (ours plus three Gemini rounds), with every candidate
checked live, found no public labelled source beyond the ones the paper already uses:
- Perfherder (T6, T6b);
- Rust (T8);
- MongoDB (T5);
- IBM (T2);
- Nightly crashes (T7);
- GitLab (T4);
- Wikimedia (noise).

Chromium (T9) fell short of its 30-per-class minimum.
