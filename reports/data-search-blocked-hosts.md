# Hosts to allow when the user is at a computer

The approval prompt for network changes cannot be answered from the phone
app (24 Nov). These hosts are refused by the network policy (HTTP 403 on
CONNECT) and would unlock the leads below. Ask once, in one request.

| Host | Lead it unlocks | Found in |
|---|---|---|
| sre.google | SRE Workbook ch. 16 and the canary-analysis PDF: possible healthy-canary offset numbers | data-search-2026-11-24-round2-leads.md |
| research.google | Canary Analysis Service paper page | data-search-2026-11-24-round2-leads.md |
| chromium.googlesource.com | Catapult dashboard API docs: export of Chromium perf alerts with triage state | data-search-2026-11-24-round2-leads.md |
| skia.googlesource.com | Skia Perf API docs (same) | data-search-2026-11-24-round2-leads.md |
| api.ioda.inetintel.cc.gatech.edu | IODA outage signals (external evidence only, no staged exposure) | data-search-2026-11-24-outage-telemetry.md |
| osf.io | ASOS Digital Experiments Dataset (78 real A/B tests, daily checkpoints): spread of arm differences as a noise scale | data-search-2026-11-24-ab-experiments.md |

## Downloads over 100 MB that need approval

| Source | Size | Lead | Found in |
|---|---|---|---|
| Zenodo 18889836 (replication package of arXiv 2610.09023, CC BY 4.0) | 2,286.5 MB | about 1,500 labelled performance series (GraalVM, MongoDB, SAP HANA): false-alarm rate of change-point methods on stable series | data-search-2026-11-24-ab-experiments.md |

## More blocked hosts (CI and release gates, 24 Nov)

| Host | Lead it unlocks | Found in |
|---|---|---|
| treeherder.mozilla.org | Mozilla test failures classified intermittent vs fixed by commit; backouts (reachable on 13 Nov, refused on 24 Nov) | data-search-2026-11-24-ci-gates.md |
| sippy.dptools.openshift.org, amd64.ocp.releases.ci.openshift.org | OpenShift payloads accepted or rejected per stage; regression triage | data-search-2026-11-24-ci-gates.md |
| Zenodo 24021904 ("Can LLM and VLM Judges Enhance Automated Canary Analysis?" result data, CC BY 4.0) | 200.4 MB | 180 labelled synthetic fault-injection canary scenarios, Kayenta-style: a second labelled canary benchmark | data-search-2026-11-24-zenodo-sweep.md |

## Engineering blogs (24 Nov, all refused)

netflixtechblog.com, github.blog and 18 other company blogs (full list in
data-search-2026-11-24-eng-blogs.md). Likeliest to hold canary or rollback figures:
netflixtechblog.com and github.blog.
