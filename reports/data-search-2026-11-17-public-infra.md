# Data search 2026-11-17: other organisations' public production monitoring

Scope: public production monitoring (other than Wikimedia, GitLab, Firefox) with canary or deploy information. Deduped against `reports/data-search-log.md` and the 2026-11-14 broad dead-end list. Only about 6 requests were sent (zenodo.org; two blocked hosts refused by the proxy); the rest was web search.

## Ranked candidates

| # | Organisation | URL | What is public | Canary / deploy visible | Bad deploys identifiable | Access | Hosts needed | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | IBM Cloud Console (real production) | zenodo.org/records/14062900 (paper arXiv 2411.09047) | 39,365 five-minute windows, about 4.5 months (to mid-2024), request counts, HTTP status codes, response-time min/max/median per location; CC BY 4.0 | No deploys, no canary | No, but ground-truth anomaly windows (`anomaly_windows.csv`, from issue tracker, chat, test log) and planned/unplanned data-centre downtime | Zenodo API works anonymously. Parquet files 2.7 GB each (over the 100 MB limit); csv files are small | none (zenodo.org allowed); the big files need a size waiver | Best new find for kind 3 and 4: real production error and latency per 5-minute window plus incident labels. Not canary |
| 2 | Kubernetes k8s-infra (Prow build cluster) | monitoring-gke.prow.k8s.io, monitoring-eks.prow.k8s.io | Public Grafana for CI job cluster; TestGrid has "canary" CI jobs | Canary here means CI job variants, not user traffic | Not really | Not reachable (proxy refused) | monitoring-gke.prow.k8s.io, monitoring-eks.prow.k8s.io | Weak: CI infrastructure, not a rollout. Check only for healthy noise |
| 3 | Fedora infra | grafana.fedoraproject.org | Unknown | Unknown | Unknown | Proxy refused (already "not reachable" in the log) | grafana.fedoraproject.org | Unverified; low expected value |
| 4 | TUD telemetry dataset | zenodo.org/records/18311353 | Host-level CPU and memory only | No | No | Zenodo | none | Not useful: no error or latency |
| 5 | Grafana "public dashboards" feature in general | grafana.com docs | Mechanism only | Annotations can show deploys if the owner enables them | n/a | n/a | n/a | No directory of production public instances found by search |

Not searched successfully (search returned nothing useful): openSUSE, KDE, GNOME, Debian, PyPI, Read the Docs, Matrix.org, Mastodon, Internet Archive, Codeberg, Sourcehut, NixOS/Hydra, Apache. KDE, Debian and Fedora were already marked unreachable on 2026-11-13.

## Top 3 in detail

1. **IBM Cloud Console anomaly dataset (Zenodo 14062900).** Real production traffic of IBM's cloud console across data centres, one row per 5-minute interval (`interval_start`). Unpivoted file has 413 million rows (location, HTTP status code, request type, aggregates of response time). Labels: 19+ anomaly windows in the first lines of `anomaly_windows.csv` (Feb to May 2024) with source codes 1, 2, 3, plus `location_downtime.csv` for planned downtime (planned downtime is a rough proxy for deploy or maintenance windows). Licence CC BY 4.0. Limits: no version or canary split, so it only supports healthy noise (over-dispersion of error counts), fault effect sizes in real incidents and detection delays against labelled windows. Both parquet files are 2.7 GB, so a direct download is not allowed; the csv labels (a few KB) are fine. Use the paper's Appendix B to see which columns carry error counts, or ask for a size exception.
2. **Kubernetes Prow monitoring.** Per the search result, SIG K8s Infra announced public Grafana dashboards for the build cluster. They show CI jobs, not user-facing rollouts; the "canary" there are canary CI jobs. Only useful as another public Prometheus for noise. Host blocked.
3. **Fedora infra Grafana.** No evidence of an anonymous API; the host is refused. Keep as a low-priority "needs host" item.

## Sources checked and verdicts

| Source | Verdict |
|---|---|
| Zenodo 14062900 (IBM Cloud Console) | Candidate, probed via API, see above |
| Zenodo 12528695 | API call failed (non-JSON, probably missing or restricted record); not read |
| Zenodo 18311353 (TUD telemetry) | Snippet only; host metrics, not useful |
| AnoMod / RCAEval-type lab sets | Already known |
| mooselab/DevOpsDataCollection | Surfaced again by search; still not opened (needs github.com, or use the GitHub tool) |
| arXiv 2601.22881 | Surfaced by search, not opened (arxiv.org not allowed) |
| monitoring-gke.prow.k8s.io / monitoring-eks.prow.k8s.io | Not reachable |
| grafana.fedoraproject.org | Not reachable |
| Web search: public Grafana with anonymous access and deploy annotations | Only how-to guides; no list of real public production instances |
| Web search: Zenodo production deployment telemetry with rollback labels | Nothing with deploys or rollbacks; IBM set is the only production one |

## Hosts needed

- `monitoring-gke.prow.k8s.io`, `monitoring-eks.prow.k8s.io`: to read Kubernetes Prow dashboards and `/api/search` (healthy CI noise only).
- `grafana.fedoraproject.org`: to test for an anonymous Grafana API.
- `arxiv.org` (and `github.com` for mooselab): to read the IBM paper's Appendix B and the DevOps data repo.
- For the IBM data: not a host issue; a waiver for downloading a 2.7 GB parquet, or an HTTP range read of the parquet footer and one column group.

## Next steps

1. Read arXiv 2411.09047 Appendix B (needs arxiv.org) to find which columns give 5xx counts and request counts; then read column subsets of the parquet by range request from Zenodo to stay under 100 MB.
2. Use `anomaly_windows.csv` to measure detection delay and false alarm rates of the simulated policies on real labelled windows (analogous to `real_false_alarms.py`).
3. Allow the Prow and Fedora hosts only if more healthy-noise sources are wanted; do not expect canary data there.
4. Conclusion so far: no other organisation was found that publishes canary-versus-main telemetry like Wikimedia. The 2026-11-14 dead end holds.
