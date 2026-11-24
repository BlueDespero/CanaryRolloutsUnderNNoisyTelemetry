# Data search 2026-11-24: share of regressions not found by telemetry

## Question

What share of release regressions are "silent", meaning found by people (users, QA, developers reading the product) rather than by crash, error or performance telemetry?

## Method

Mozilla Bugzilla REST (`https://bugzilla.mozilla.org/rest/bug`), product Firefox, `count_only=1` queries only (no bug bodies downloaded). Window: `creation_ts` from 2025-01-01 up to 2026-11-24. Population: keyword `regression` AND `regressed_by` non-empty. Telemetry-found proxy: `cf_crash_signature` non-empty, or keyword `crash`, or keyword `perf-alert`. Everything else is the "no telemetry label" complement.

## Query URLs and counts

Base prefix `B = https://bugzilla.mozilla.org/rest/bug?product=Firefox&keywords=regression&f3=regressed_by&o3=isnotempty&f1=creation_ts&o1=greaterthan&v1=2025-01-01&f2=creation_ts&o2=lessthan&v2=2026-11-24&count_only=1`

| Query | Count |
|---|---|
| Firefox, keyword regression, window (no regressed_by filter) | 2,255 |
| Base B (regression + regressed_by set) | 2,133 |
| B + cf_crash_signature non-empty (`f4=cf_crash_signature&o4=isnotempty`) | 21 (1.0%) |
| B + keyword perf-alert (`keywords_type=allwords&f4=keywords&o4=substring&v4=perf-alert`) | 166 (7.8%) |
| B + keyword crash (regression bugs with keyword crash) | 14 (0.7%) |
| B + OR group (crash signature OR keyword crash OR keyword perf-alert; `f10=OP&j10=OR ... f13=CP`) | 188 (8.8%) |
| B minus the OR group (`o11=isempty`, `nowords crash,perf-alert`) | 1,945 (91.2%) |
| Regression bugs with keyword `crash`, regressed_by set (no regression keyword needed) | 13 |
| Whiteboard `[qa-found]` substring, Firefox, window | 25 (none in the regression set) |
| Whiteboard `regressionwindow-wanted`, Firefox regression set | 0 |
| cf_has_str not `---` (regression set) | 337 of 2,255; not informative as a found-by field |

Sanity: the regression keyword spans all products (12,455 bugs in the window), so the Firefox filter matters.

## Shares

- Telemetry-labelled (proxy): 188 of 2,133 = 8.8%.
- No telemetry label: 1,945 of 2,133 = 91.2%.

## Published figures checked

- NeuBird "2026 State of Production Reliability" (vendor survey, about 1,000 practitioners, search snippet only, report not opened): about 40% of incidents found by customers before the engineering team knew. Also 78% had at least one incident with no alert firing.
- TechBeacon article (vendor blog, anecdote from one content provider): monitoring tools caught about 45%, customers about 55%. Described by the author as a single anecdote.
- Ganatra et al. 2023 (Microsoft, monitoring gaps across about 1,000 incidents, https://jonathanmace.github.io/papers/ganatra2023detection.pdf): snippet gives no customer-first share. Not verified.
- Mozilla 2010 security-fix analysis and Mantyla 2013 ICSM paper on Firefox rapid releases: describe testers and community testing, no telemetry-vs-user split.
- arXiv and web searches for "regressions detected by users" or "customer-reported incidents percentage": no paper with the figure.

## Not checked

- bmo.readthedocs.io (Bugzilla API docs) returned HTTP 403 at CONNECT. Not worked around; field names come from the live API responses.
- Treeherder API was blocked on 2026-11-24 per the existing log.
- Crash-stats was reachable only for the bare API root in an earlier check (not used here).

## Caveats

1. The complement is "no telemetry label", not "found by people". Many untagged regressions were found by developers, tests, fuzzers, bisects or QA. Bugzilla does not record the discovery route in a usable field, so user-found share cannot be read from it.
2. Crash signature and perf-alert keywords are applied by triage, unevenly. Some telemetry-found regressions carry neither, which inflates the complement.
3. Bugs, not releases. A regression bug is not a bad release; one release can spawn several bugs, and most regression bugs are not in a canary.
4. No denominator for healthy releases.
5. The vendor shares (about 40%, 55%) are survey or anecdote and measure production incidents, not Firefox regressions.

## Verdict

Bugzilla gives an upper bound of about 91% on regressions with no telemetry label, but it cannot tell user-found from developer-found, so it is not a silent share. The only published number near the question is the NeuBird survey (about 40% customer-first for incidents, unverified). Best estimate for the project: about 40% of production incidents are first reported by customers (vendor survey), with an unknown share for release regressions. The main caveat is that the figure is a vendor survey about incidents, not regressions. Do not cite the 91% as a silent share.

No files were committed. No personal data recorded.
