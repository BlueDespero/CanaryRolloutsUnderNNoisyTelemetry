# Data search 2026-11-24: public telemetry around known bad releases

Scope: public per-window telemetry (errors, latency, crashes) around a known bad release during a staged rollout or canary. Searched web only; nothing downloaded; no one contacted. Leads already in `reports/data-search-log.md` (Firefox, GitLab, Wikimedia, IBM, IPFS, Ubuntu, distro updates, status pages, SAP, MongoDB, NAB, RCAEval) were not repeated.

## Result

No new source with a canary split and a labelled bad release was found. The searches mostly returned vendor docs, news and tutorials.

## Leads

- **AIOps Challenge 2020 dataset (NetManAIOps)**: https://github.com/NetManAIOps/AIOps-Challenge-2020-Data
  - Contents: real production microservice data (China Mobile Zhejiang), a failure log with time, fault type and localisation, plus daily metric and trace files. Stage Two data not listed as available.
  - Canary split: none. Change or deployment events: not described. Labelled failures: yes, with times.
  - Time resolution: daily files; metric granularity not checked.
  - Size and licence: not checked (repo page only). Needs a licence check before use.
  - Verdict: possible source of real fault times, but no canary-vs-control view, so weak for our model.
- **Tianchi RCA100 (2025)**: 103 fault events injected on the OpenTelemetry Demo on Alibaba Cloud ACK; six modalities; about 3.4 GB; CC BY-NC-SA 4.0. Source: reported in the search snippet of https://arxiv.org/pdf/2606.29193 (not opened).
  - Verdict: fault injection, not real deployments. Over the 100 MB limit, so not downloaded. Not useful for release labels.
- **Chrome 79 Android rollout halt (Dec 2019)**: news coverage only, e.g. https://www.techspot.com/news/83208-google-stops-chrome-79-rollout-android-after-bug.html and https://www.itpro.com/mobile/google-android/354345/chrome-updates-on-android-paused-after-discovery-of-data-eating-bug.
  - A real bad staged release, with the statement that under 15% of devices took the faulty version despite a 50% rollout. Schedule described as 1%, 5%, 10%, 50%, 100% (secondhand).
  - No per-window data. Its numbers would make a good anecdote, but not a dataset. Chrome release-health or Android Vitals public pages were not found.
- **Steam patch rollbacks (Yakuza 0 PC Patch 1, Peak July update, Hunt: Showdown 1896 2.4, Resident Evil Village)**: e.g. https://pcgamer.com/yakuza-0-rolls-back-first-pc-patch-as-players-continue-to-report-crashes and https://steamdb.info/patchnotes/ pages.
  - Real bad releases that were rolled back, with dates. No crash or error metrics published; SteamDB is patch-note history only.
  - Verdict: useful as labelled examples (event list only), not telemetry.
- **mastodon.social status history (Atom feed)**: https://status.mastodon.social/en-us/history.atom
  - Public incident history; some degraded-performance entries. Release link not confirmed in snippets. Likely a small event list with times, no per-version metrics.
  - Verdict: low; would need a per-incident read to tell if any were release-caused.

## Dead ends (do not repeat)

- Generic search for public staged-rollout or canary datasets on Zenodo, Kaggle or GitHub: only vendor docs (Google CAS, LaunchDarkly, Datadog, Flagger tutorials). The Flagger/UCI "canary rollback" blog post is a demo, not data.
- Steam: no public crash-rate series before and after a rollback.
- Home Assistant: rollback guidance and community Grafana dashboards only. No release-regression metrics.
- Mastodon: the search found a DDoS outage (Buffer write-up, April 2026) and no release regression.
- Change-event AIOps datasets: none beyond the general challenge datasets above.

## Next steps (for the owner to decide)

1. Check the AIOps 2020 licence and file sizes before any download.
2. If a per-release status feed is needed, the mastodon.social Atom feed could be read, but expect the same text-only value as GitHub and Atlassian histories already logged.
3. No new fetch is recommended from this round.
