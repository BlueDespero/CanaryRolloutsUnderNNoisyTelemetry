# Statuspage-format histories across companies, 2026-11-17

Dedupe: extends `data-search-2026-11-17-status-histories.md` (GitHub, Atlassian). Same keyword rubric would have been reused unchanged (script `classify.py` in scratchpad `search_status/`).

## Result in one line (Round 1, superseded by Round 2 below)
Only 2 of 35 probed hosts are reachable: `www.githubstatus.com` and `status.atlassian.com`, both already mined. No new company could be collected; the pooled numbers are therefore GitHub's alone.

## Probe (one `curl` to `https://HOST/history.json`, User-Agent canary-pomdp-research/1.0, no retries; WebFetch tried once on Cloudflare, failed to resolve the host)

| Company | Status host | Format | Reachable | Incidents | Change-caused share | Change median (min) | Rollback share |
|---|---|---|---|---|---|---|---|
| Cloudflare | www.cloudflarestatus.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Discord | discordstatus.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Reddit | www.redditstatus.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Dropbox | status.dropbox.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Twilio | status.twilio.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Zoom | status.zoom.us | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Datadog | status.datadoghq.com | Statuspage | no, server answers `AccessDenied` (proxy tunnel OK; origin refuses this client) | - | - | - | - |
| Sentry | status.sentry.io | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Vercel | www.vercel-status.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Netlify | www.netlifystatus.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Fastly | status.fastly.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| DigitalOcean | status.digitalocean.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Linode/Akamai | status.linode.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| npm | status.npmjs.org | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| PyPI | status.python.org | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Docker | www.dockerstatus.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| CircleCI | status.circleci.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Heroku | status.heroku.com | own/unsure | no, proxy 403 (host not allowed) | - | - | - | - |
| Shopify | www.shopifystatus.com | own/unsure | no, proxy 403 (host not allowed) | - | - | - | - |
| Mailgun | status.mailgun.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| SendGrid | status.sendgrid.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| HashiCorp | status.hashicorp.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Elastic | status.elastic.co | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| MongoDB Atlas | status.cloud.mongodb.com | own/unsure | no, proxy 403 (host not allowed) | - | - | - | - |
| Confluent | status.confluent.io | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| OpenAI | status.openai.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Anthropic | status.anthropic.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Notion | status.notion.so | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Figma | status.figma.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Jira (Atlassian product) | jira-software.status.atlassian.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| Slack | status.slack.com | own | no, proxy 403 (host not allowed) | - | - | - | - |
| Stripe | status.stripe.com | own | no, proxy 403 (host not allowed) | - | - | - | - |
| GitLab | status.gitlab.com | Statuspage | no, proxy 403 (host not allowed) | - | - | - | - |
| GitHub | www.githubstatus.com | Statuspage | yes | 698 | 45.8% loose, 40.5% strict | 68 (status-page times; 77 from stated window) | 21.3% |
| Atlassian (status.atlassian.com) | status.atlassian.com | Statuspage | yes | 25 | 4% (1) | n/a | n/a |

Heroku, Shopify, MongoDB Atlas, Slack, Stripe may not use the Statuspage API; format is unverified because the hosts are blocked.

## Pooled numbers
Pooling across reachable companies equals GitHub (Atlassian's 25 incidents are 18 impact-none and 5 maintenance, unusable). Per-company spread cannot be computed from one company. Change-caused mean 155 vs other 145 min; medians 77 vs 66 (stated-window start/end).

## Hosts needed (one per line, allow them to continue)
```
www.cloudflarestatus.com
discordstatus.com
www.redditstatus.com
status.dropbox.com
status.twilio.com
status.zoom.us
status.sentry.io
www.vercel-status.com
www.netlifystatus.com
status.fastly.com
status.digitalocean.com
status.linode.com
status.npmjs.org
status.python.org
www.dockerstatus.com
status.circleci.com
status.heroku.com
www.shopifystatus.com
status.mailgun.com
status.sendgrid.com
status.hashicorp.com
status.elastic.co
status.cloud.mongodb.com
status.confluent.io
status.openai.com
status.anthropic.com
status.notion.so
status.figma.com
jira-software.status.atlassian.com
status.gitlab.com
```
`status.datadoghq.com` is excluded: the proxy allows it but the origin returns AccessDenied, so allowing hosts does not help. Slack and Stripe (own formats) are excluded. Priority if you approve only a few: www.cloudflarestatus.com, discordstatus.com, www.redditstatus.com, status.digitalocean.com, status.circleci.com, www.netlifystatus.com, status.openai.com, status.npmjs.org.

## Caveats
- No data was collected beyond GitHub; nothing here changes the earlier estimates.
- When hosts are allowed, `/history.json?page=N` (about 14 pages each, under 40 requests) and the existing rubric can be run unchanged.
- Host list is from memory; some names may be wrong or may have moved to other domains.

# Round 2 (hosts approved by the user)

Eight of the nine approved hosts answered. Six use the `/history.json?page=N` format and were paged (39 requests each, 1.2 s apart, up to Mar 2017). Cloudflare (new custom page, no `history.json`) and OpenAI (incident.io page) only offer `/api/v2/incidents.json` with the latest 50 and 25 incidents, so those two are small recent samples. Same rubric as GitHub (`classify.py`, strict version as in the GitHub report). Per-company CSVs (with an extra `strict` column): `data/incidents/<company>/incidents_r2.csv`, raw JSON beside them (gitignored). Script: scratchpad `search_statuspages/classify2.py`.

| Company | Host | Format | Incidents (span) | Change share loose / strict | Change median (min) (n, mean) | Other median (min) | Rollback mentioned |
|---|---|---|---|---|---|---|---|
| GitHub (round 1) | www.githubstatus.com | Statuspage | 698 (2023-26) | 45.8% / 40.7% | 77 (296, 155) | 66 | 21.3% |
| DigitalOcean | status.digitalocean.com | Statuspage | 2125 (2017-26) | 11.2% / 10.5% | 124 (52, 853) | 180 | 1.4% |
| CircleCI | status.circleci.com | Statuspage | 917 (2017-26) | 6.4% / 5.6% | 42 (18, 97) | 67 | 3.6% |
| Netlify | www.netlifystatus.com | Statuspage | 688 (2017-26) | 10.2% / 9.4% | 72 (37, 259) | 55 | 0.7% |
| Discord | discordstatus.com | Statuspage | 618 (2017-26) | 6.6% / 6.0% | 52 (39, 414) | 53 | 2.8% |
| Reddit | www.redditstatus.com | Statuspage | 482 (2017-26) | 0.6% / 0.6% | 51 (3, 65) | 60 | 0.2% |
| npm | status.npmjs.org | Statuspage | 317 (2017-26) | 4.1% / 3.5% | 134 (10, 246) | 151 | 0.3% |
| Cloudflare | www.cloudflarestatus.com | custom, API only latest 50 | 50 (Oct-Nov 2026) | 16.0% / 16.0% | 96 (6, 357) | 79 | 0% |
| OpenAI | status.openai.com | incident.io, API latest 25 | 25 (Oct-Nov 2026) | 0% / 0% | none | 114 | 0% |

Durations are `resolved - created` from the status stamp (minutes; stamps of PDT pages used local time, which does not change a duration except across a clock change). Incidents with no end are dropped from durations; maintenance entries are kept as in the GitHub run (they are 0-7% of rows, DigitalOcean 154 and CircleCI 123; excluding them moves loose shares by under 1 point).

## Pooled numbers

- Six new companies (4,847 incidents): change share 8.2% loose, 7.6% strict; change-caused median 86 min (mean 469) vs other 75 min (mean 340); rollback mentioned 1.7%.
- Seven including GitHub (5,845 incidents): 12.7% loose, 11.5% strict; change median 79 (mean 265) vs other 74 (mean 318); rollback 4.0%. GitHub dominates.
- Spread across the seven history companies: loose 0.6% (Reddit) to 45.8% (GitHub); excluding GitHub 0.6% to 11.2% (median company 6.4%). Change-caused median 42 to 134 min, other 53 to 180 min. Change-caused incidents are not systematically longer: shorter than other in 4 of 7 companies (DigitalOcean, CircleCI, Discord, Reddit, npm are within or below), longer in GitHub and Netlify.

## Why GitHub's 46% should not be compared with these (the main caveat)

`history.json` gives each incident's name plus its last update text only. GitHub writes post-incident summaries ("we deployed a change ... rolled back"), so the keyword rubric finds causes. The others mostly write "A fix has been implemented / this issue is resolved", which names no cause: their classes are mostly `unknown`, so 0.6-11% is a floor on change share, not an estimate. The two numbers bracket truth only as: change share of customer-visible incidents is at least about 6-11% where texts are terse and about 40-46% where the company explains itself. Rollback share shows the same pattern (21% vs under 4%). Full per-incident update texts would need `/api/v2/incidents/<id>.json` (one request per incident, over the 40-request limit), so this was not done. Other caveats: DigitalOcean and Netlify include many long, vague "none"-impact entries; Cloudflare and OpenAI are 2 months of data; companies choose what to post.

## VOID (www.thevoid.community)

The site answers 200 but is a Softr single-page app: the HTML holds no data, `/incidents` and `/data` are 404, `sitemap.xml` lists only report pages (`/report`, `/report-2024`, `/aws-2025-outage-graph`, `release-notes`, `sign-in`). The database sits behind sign-in and loads from Softr/Airtable hosts that are not approved; no CSV/JSON link or public dataset is exposed. `data/incidents/void/` holds only an old 301 stub, no data. Fields and contributing-factor counts remain unknown. To go further, the user would need to read the 2022/2024 VOID reports (PDF links in `/report`, `/report-2024` are inside the app) or approve the Softr data host after inspecting what the page requests.

## What it means for our parameters

- The prior "40-46% of incidents involve a change" holds only for GitHub-style explained incidents; across terse status pages, treat 6-11% as a hard floor and keep the sweep wide (change share 10%, 25%, 45%).
- Duration of change-caused incidents: medians 42-134 min across companies (GitHub 77), consistent with the earlier recommendation to sweep outage cost at 60, 90 and 150 min; the means (65-853) show very heavy tails.
- Rollback timing cannot be calibrated from status pages (under 4% mention one outside GitHub).
