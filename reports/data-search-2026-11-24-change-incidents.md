# Change-caused incidents: public counts (search of 2026-11-24)

**Question.** Share of deployments that cause an incident or rollback, share of incidents that are change-caused, how long detection and rollback take, and share of bad changes missed by automated monitoring. Best leads first.

**Method.** Anonymous gitlab.com API (no token), raw.githubusercontent.com, and the status-history numbers already logged on 17 Nov. Counts come from labels and keyword rules, so each one is a rough first pass. Scripts and raw pages are in the session scratchpad (`gl/`, `pm/`), not in the repo. Nothing was committed.

## 1. GitLab.com production incidents, by root-cause label (Candidate, best lead)

- **Source:** `gitlab.com/gitlab-com/gl-infra/production` issues, `/api/v4/projects/gitlab-com%2Fgl-infra%2Fproduction/issues?labels=<label>&state=all`. Label list endpoint returns 401 anonymously, so label names come from issue data.
- **Query:** issues carrying any of 7 `RootCause::` labels (Software-Change, Config-Change, Feature-Flag, Saturation, External-Dependency, Indeterminate; a set of 1,957 unique issues, 2020 to 2026). Fetched 2026-11-24.
- **Count:** change-caused = labels Software-Change, Config-Change or Feature-Flag: **912 of 1,957 = 46.6%**.
- **By year (change share of labelled issues, n):** 2020 46% (59); 2021 34% (708); 2022 47% (401); 2023 52% (397); 2024 63% (258); 2025 65% (74); 2026 63% (60).
- **Caveats:** (a) label use changed over time, so the 2021 dip and the later rise may partly reflect labelling habits; (b) Saturation (687 issues) is the largest non-change class; (c) the 303 issues with the `outage` label are almost all 2016 to 2018 and carry no RootCause label, so they are not used here; (d) the `RootCause` set is a labelled subset, not every incident.
- **Detection (automation vs human):** issues with an automated alert label (`a:...`, e.g. `component_saturation_slo_out_of_bounds`): **13.2% of change-caused** vs 16.7% of other labelled issues. Almost all carry `Source::IMA::IncidentDeclare` (89.5% of change-caused), which is a manual declaration, so this label does not show who first noticed the problem. **No clean automation-vs-human split is available from labels.**
- **Rollback and detection time:** not in labels. The earlier 17 Nov text reading gave detection-to-drain of 2 to 14 min in 4 cases (n=4, not usable as a median).
- **Deploy blocks:** 445 issues carry `Deploys-blocked-gprd` or `-gstg`; 346 of them are change-caused (meaning of the label not read; probably the deploy was halted during the incident).
- **Licence / terms:** public project data, read anonymously through the public API. GitLab's terms apply; no licence file was checked for issue text. Used for counts only; no names, no quotes.
- **Verdict: Usable (counts only), with the caveats above.** Best source for change share over time.

## 2. GitHub status history, change-caused incidents (already logged 17 Nov, reused, not recounted)

- **Source:** `www.githubstatus.com/history.json?page=N`, 698 incidents, Jun 2023 to Nov 2026.
- **Change share:** 320 of 698 = 45.8% (loose keyword rule), 40.5% (strict rule). Matches GitLab's 46.6%.
- **Detection:** stated only in 10% of texts; among change incidents, 41 of 320 say automated monitoring, 5 customer reports.
- **Duration:** median change-caused incident 68 min (created to resolved, status-page times; the 77 min figure in the 17 Nov note uses the stated window). Mean 155 min, a heavy tail.
- **Verdict: Usable.** Best source for duration.

## 3. danluu/post-mortems, list README (Candidate, weak)

- **Source:** `raw.githubusercontent.com/danluu/post-mortems/master/README.md` (96 KB, HTTP 200). Repo licence not checked.
- **Query:** 259 bullet entries (lines of 40+ chars starting with a bullet or link). Keyword rules on each entry's one-line summary: deploy, rollback, revert, config change, bad push, release, upgrade: **49 entries (19%)** match the strict rule. Explicit detection phrases ("found by customers", "caught by monitoring"): **0 entries**.
- **Caveat:** entries are one-line summaries; counts are not per-entry checked, and the list is a convenience sample, not a random set. No detection or minute data.
- **Verdict: Candidate for a qualitative note only** (examples of config-push outages). Not usable for a rate.

## 4. icco/postmortems (postmortems.app) (Dead end for now, blocked)

- **Source:** `github.com/icco/postmortems` README (6.7 KB, HTTP 200). It says JSON metadata with categories and time data is at `postmortems.app/output/`.
- **Result:** `postmortems.app` refused the connection with HTTP 403 from the agent proxy (two attempts). Not worked around. Host would need allowing.
- **Verdict: Blocked.** Re-check if `postmortems.app` is allowed; that would give structured categories and times.

## 5. Already logged, not re-checked

- Teams SoCC '22 (17% of incidents lacked monitors or telemetry; 22.4% of mitigations were rollbacks), Meta arXiv 2608.20513 (1% canary, 2.7% false health-check alarms), Prime Video arXiv 2607.06766 (about 5% of commits flagged), Microsoft GenAI arXiv 2504.08865 (humans detect 38% of GenAI incidents vs 14% elsewhere). See `reports/data-search-2026-11-17-incident-stats.md`.
- Slack's "73% of incidents change-triggered" claim: still unverified, do not use.

## Blocked or not reached this round

- `postmortems.app` (403). Cloudflare blog (403, see the log). GitLab labels endpoint (401 anonymous). No token requested.

## What this gives the model

- **P(bad release) / change share:** 40 to 47% of public incidents are change-caused (GitHub, GitLab). That is a share of incidents, not of releases. A per-release rate needs a release count, which none of these sources gives; Meta (5.4%) and Prime Video (about 5% of commits) remain the per-change rates.
- **Automated vs human detection:** no clean number. Teams: 17% of incidents had no monitor or poor telemetry. Microsoft GenAI: humans detect 38%. GitLab labels cannot separate these.
- **Minutes:** change-caused outages median 68 min (GitHub). Matches the 60-minute assumption; the mean is far higher, so a sweep at 90 and 150 min stays justified.
