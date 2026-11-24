# Data search, round 2 leads (2026-11-24)

Five leads from an earlier web search, checked on 2026-11-24. Only lead 5 could be read. The session network blocked sre.google, research.google, arxiv.org, chromium.googlesource.com and skia.googlesource.com (DNS failure, `getaddrinfo ENOTFOUND`). Per the rules, those were not worked around. Each blocked lead is therefore unverified, and the verdict says so. Allowing those hosts in the session network settings would let them be re-checked.

No data files were opened, downloaded or summarised. No triage labels were read (lead 5 pre-registration respected).

## Lead 1: Google SRE Workbook ch. 16, "Canarying Releases"

- Link: https://sre.google/workbook/canarying-releases/
- Status: **not read**. `sre.google` did not resolve from this session.
- Numbers found: none (page not read).
- Licence / size: not checked.
- **Verdict: Unverified (host blocked).** Re-check once `sre.google` is allowed. This is the most likely source of a worked example for healthy-canary deviation.

## Lead 2: Google Canary Analysis Service (paper and research page)

- Links: https://sre.google/static/pdf/canary_analysis.pdf and https://research.google/pubs/canary-analysis-service/
- Status: **not read**. Both `sre.google` and `research.google` did not resolve.
- Numbers found: none (pages not read). No false-positive or false-negative rates were obtained.
- Licence / size: not checked.
- **Verdict: Unverified (host blocked).** Same re-check needed. The PDF is the paper the request names, so it is the priority once the host is allowed.

## Lead 3: Chromium perf anomaly triage export (Catapult / Chromeperf, Skia Perf)

- Links: https://chromium.googlesource.com/catapult/+/HEAD/dashboard/ and https://skia.googlesource.com/buildbot/+/main/perf/
- Status: **not read**. Both `chromium.googlesource.com` and `skia.googlesource.com` did not resolve.
- Endpoint, login requirement and size: **not established**. I have not verified whether either API exposes triage state (Invalid, Ignored, bug filed) without authentication. Any endpoint name I could give from memory would be unverified, so none is given.
- **Verdict: Unverified (host blocked).** Next step: allow both hosts, then read the Catapult dashboard docs and the Skia Perf docs.

## Lead 4: arXiv 2610.09023 (change-point detection) and arXiv 2301.03034 (Hunter, DataStax)

- Links: https://arxiv.org/abs/2610.09023 and https://arxiv.org/abs/2301.03034
- Status: **not read**. `arxiv.org` did not resolve.
- Dataset with labelled true/false regression alerts: **unknown** for both papers.
- Licence / size: not checked.
- **Verdict: Unverified (host blocked).** Re-check once `arxiv.org` is allowed. Hunter's paper is a citation candidate for change-point detection on performance metrics, whatever its data situation.

## Lead 5: github.com/DescartesResearch/ICPE_DATA_CHALLENGE22 (README and file listing only)

- Link: https://github.com/DescartesResearch/ICPE_DATA_CHALLENGE22
- Read: README and the top-level listing only. No data files opened or summarised, no triage labels read.
- What it contains (README): R source code (the `R/` folder) and results (the `Output/` folder) for change-point detection in the ICPE Data Challenge 2022. Two demos: classification of change points, and detection of change points.
- R requirements from the README: R 4.0.0 or later; tsfeatures 1.0.2 or later; caret 6.0 or later; randomForest 4.6 or later.
- Top-level files: `Output/`, `R/`, `README.md`. No sizes shown on the page.
- Licence: **none found.** No LICENSE file is listed on the repository page, so the reuse terms are unknown. Treat the contents as all-rights-reserved until the owners say otherwise.
- Repository size: not shown. The page reports 11 commits.
- **Verdict: Citation only.** The data challenge can be cited as a source for change-point detection on a public challenge dataset. It cannot be used as a data source until the licence is clarified. Its triage labels (the MongoDB labels) stay unread under the pre-registration, so nothing from them is used here.

## Summary of numbers

No real numbers were obtained for healthy-canary deviation, canary false-positive or false-negative rates, or triage-state export. The four unverified leads all need their hosts allowed before they can be read.

## Access note (coordinator, 24 Nov)

The proxy refuses sre.google, research.google, chromium.googlesource.com and
skia.googlesource.com (HTTP 403 on CONNECT). Allowing them was proposed on
24 Nov while the user was on a phone, where the approval cannot be given; it
is queued until they are at a computer, and later rounds skip leads 1-3 until
then. arxiv.org is allowed and
answers to curl; the fetch tool's failure on it was a fetch-tool issue, so
lead 4 can be re-checked with curl.
