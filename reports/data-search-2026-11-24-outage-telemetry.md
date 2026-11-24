# Data search 2026-11-24: external outage telemetry around bad rollouts

Goal: public, external time series (measured from outside the company) covering a documented bad code or config rollout, where the post-mortem says the change went out in stages or was rolled back.

**Bottom line.** Nothing reachable in this session gives per-window error or latency telemetry around a documented staged rollout. The three sources that fit the goal best (IODA, RIPE RIS/Atlas, Cloudflare Radar) are blocked here by the agent proxy's egress policy (HTTP 403 "no rule or network setting allows this host"). I did not work around the block. Their fit is assessed from their public documentation and from what they measure, not from data pulled here.

## Best leads (ranked)

1. **IODA (Georgia Tech, Internet Outage Detection and Analysis), API v2.** Links: api.ioda.inetintel.cc.gatech.edu. Measures country, region and AS-level signals (BGP-visible prefixes, active probing, darknet) at 5-minute to 1-hour resolution. Covers major outages such as the Facebook/Meta BGP outage of 4 Oct 2021. Staged exposure: **no**. The change was a backbone config push, not a staged canary, and IODA sees the whole network, not a canary slice. Access: public API, no token expected (not verified here, since the host is blocked). Verdict: **Candidate, blocked here.** Use: as external evidence that a bad push reached users; it cannot give a canary-vs-control split.
2. **GitLab production incident tracker (public issues, reached via the API).** Link: gitlab.com/gitlab-com/gl-infra/production; API `gitlab.com/api/v4/projects/gitlab-com%2Fgl-infra%2Fproduction/issues`. Works anonymously in this session (HTTP 200, no token). About 10 incidents or changes name a canary or rollback with dates, for example 2019-01-08 "Rollback Canary to 11.6.3" (issue 646), 2024-12-09 "Staging Canary deploys failing" (18967), 2025-06-06 "High error rate on Production Canary" (19957), 2025-09-11 "New traffic causing poor canary performance" (20516), 2026-04-23 "JS bundle missing (in canary)" (21873). Text is in the issue descriptions. Descriptions give no numbers or chart links (checked 3 in detail; the 2025-06-06 description is an empty template). Earlier log notes "detection to drain 2-14 min" from web fetches. Staged exposure: **partly** (canary stage and drain times). Telemetry: **none**; the public dashboards are login-gated (see log). Verdict: **Candidate**, for labelled timings only. It would support the timing of a canary drain, not the error curve.
3. **RIPE RIS and RIPE Atlas (BGP updates and probe measurements).** Links: data.ris.ripe.net, ris-live.ripe.net, atlas.ripe.net, stat.ripe.net. Public and free, no token for RIS archives (from docs, not verified here). All four hosts are proxy-blocked here. Staged exposure: **no**. BGP config pushes are rarely staged, so they cannot give a canary split; they could support an external timeline like IODA. Verdict: **Candidate, blocked here**; low fit for this project.

## Checked, not usable

| Source | Result |
|---|---|
| Cloudflare Radar (radar.cloudflare.com, api.radar.cloudflare.com) | Proxy-blocked (403). Its API needs a Cloudflare token for most endpoints (from memory of its docs, unverified here). Not requested. |
| Cloudflare blog post-mortems (blog.cloudflare.com) | Blocked, so no post-mortem text read. The rollout wording in them is unverified. |
| Cloudflare status incidents (www.cloudflarestatus.com/api/v2/incidents.json) | HTTP 200. 50 incidents, 11 to 24 Nov 2026. Only 2 mention rollback or staged wording (2026-11-19 Access issue; 2026-11-14 R2 errors). No telemetry. Verdict: weak. The bare host cloudflarestatus.com is refused; `www.` works. |
| Facebook engineering outage post (engineering.fb.com) | Blocked. |
| Internet Archive / Wayback (archive.org, web.archive.org) | Blocked. Status-page history could not be pulled. |
| ThousandEyes outage pages, Catchpoint | Blocked. |
| Fastly status, Atlassian, statuspage.io, metastatus | Blocked or refused. |
| OpenAI status feed (status.openai.com/api/v2/incidents.json) | HTTP 200, 25 incidents (23 Oct to 23 Nov 2026). None mention rollback, canary or percentages. Dead end. |
| GitHub status history (www.githubstatus.com/history.json) | Already logged (698 incidents; change-caused 40-46%). Reachable again. |
| Zenodo API | Intermittent in this session (HTTP 000 or 500), so not a reliable source today. |
| GitHub repository search ("cloudflare outage", "IODA outage", "canary rollback dataset", "status page incident history dataset") | Mostly unrelated repos or demos (a Cloudflare outage tracker by Git history, a React demo). No public outage time series found. Dead end. |
| arXiv export API (export.arxiv.org) | Refused. arxiv.org itself is reachable. |
| OSF, figshare, DOI resolver, data.gov, CAIDA | Refused by the proxy. |

## What to do next

- **Lift the proxy block for api.ioda.inetintel.cc.gatech.edu and data.ris.ripe.net** if the project needs external BGP or outage evidence. The owner would have to approve the host; I did not ask. This does not give a canary split either way.
- **Accept the existing internal dataset.** Nothing here beats the Wikimedia canary data already in use. The GitLab incident list is a source of canary-drain timings (for the "detection to drain" timing in the paper) and of labelled bad-canary events for the alert-noise or time-to-rollback discussion.
- **Do not rely on post-mortem charts.** None of the reachable post-mortems gave digitisable per-minute error rates.

Log rows are appended to `reports/data-search-log.md` for each source above.
