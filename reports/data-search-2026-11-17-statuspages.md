# Statuspage-format histories across companies, 2026-11-17

Dedupe: extends `data-search-2026-11-17-status-histories.md` (GitHub, Atlassian). Same keyword rubric would have been reused unchanged (script `classify.py` in scratchpad `search_status/`).

## Result in one line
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
