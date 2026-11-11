# Publicly observable staged-rollout schedules, gates and outcomes

Research date: 2026-11-11. Only sources not already in `research_notes/Canary rollout POMDP project plan/canary_domain_and_baselines.md` or the plan report are listed. Already covered there and NOT repeated: Google SRE Workbook/CAS, Kayenta/Spinnaker judge defaults, Argo Rollouts, Flagger, AWS CodeDeploy, Amazon Builders' Library one-box/waves/bake times, Azure SDP + Azure DevOps tiers, Gandalf, Google Cloud Deploy, LaunchDarkly guarded rollouts, Meta Configerator/Gatekeeper, Uber 1/5/20/50/100, Wikimedia train-stats, Mozilla `telemetry.socorro_crash` dataset. Pages marked "fetched" were read in this session.

## 1. Mobile, browser and OS staged rollouts with public schedules and data

### Takeaway
Three platforms publish fixed, numeric schedules that are directly usable as stage grids: Apple phased release (1/2/5/10/20/50/100 % over 7 days, one stage per day), Ubuntu phased SRUs (10 % start, +10 % every 6 h, ~54 h to 100 %, automatic drop to 0 % on crash regression), and Slack (canary ~2 %, then 10/25/50/75/100 %). Ubuntu is the only one with a public, machine-generated, per-package report of current phase percentage and automatic halts driven by a crash-rate signal, i.e. a real "progress / halt" controller with public outcomes. Firefox (Balrog) uses a manually set throttle, typically 25 % for ~24 h, and its weekly public channel-meeting notes record per-version rollout % , halts and crash incidence. Google Play and Chrome are manual / undisclosed-percentage.

### Cited Findings

**Apple App Store phased release (fetched)**
- Fixed 7-day schedule, cumulative share of auto-update users: day 1 = 1 %, day 2 = 2 %, day 3 = 5 %, day 4 = 10 %, day 5 = 20 %, day 6 = 50 %, day 7 = 100 %. — [Apple, Release a version update in phases](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases/)
- Pause: up to 30 days total, unlimited number of pauses; resuming continues from the day it left off; developer can "Release to All Users" at any time. Only auto-update users are sampled at random; manual downloads are never capped. There is no "rollback" action (only pause; to restart a controlled rollout you must submit a new version). — [same](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases/)

**Google Play staged rollouts (fetched)**
- Developer-chosen arbitrary percentage, raised manually ("Update rollout"); no recommended or fixed steps; no automatic halting documented. Halt stops new users getting the version but users who already have it keep it; resume can set a new percentage and reaches the same user set. Users chosen at random per rollout; country targeting possible. — [Play Console Help, Release app updates with staged rollouts](https://support.google.com/googleplay/android-developer/answer/6346149)
- Halt is not a rollback; to stop the version for users who already received it the release must be deactivated (practitioner discussion, not official docs). — [fastlane discussion #21991](https://fr.github.com/fastlane/fastlane/discussions/21991); [aso.dev, Google Play rollout](https://aso.dev/google-play/rollout/) [secondary]
- Twitch (2017) used Play staged rollouts as an A/B test and reported loss of control over the split and that it "may take several days for users to update" — evidence that exposure lags the nominal percentage. — [Twitch blog, A/B testing using Google's staged rollouts](https://blog.twitch.com/en/2017/01/12/a-b-testing-using-googles-staged-rollouts-ea860727f8b2/) [not fetched; from search snippet]

**Ubuntu phased Stable Release Updates (SRUs) — the best public "outcome" source (fetched)**
- Schedule: Phased-Update-Percentage starts at 10 %; a job runs every 6 hours, checks for regressions, and if none raises the percentage by 10 %; full rollout ≈ 54 hours. On a detected regression the percentage is set to 0 % so apt stops installing it. — [Ubuntu project docs, Phased updates](https://ubuntu.com/project/docs/how-ubuntu-is-made/concepts/phased-updates/); 54 h also in [Ubuntu packaging guide, SRUs](https://canonical-ubuntu-packaging-guide.readthedocs-hosted.com/en/latest/explanation/stable-release-updates)
- Halt criteria (two): "an increased rate of crashes" for the package, or an error seen only in the SRU'd version (new Error Tracker bucket). The phased-updater checks only whether the error was reported against the immediately preceding version, so short-lived predecessors produce false "new error" halts; humans (SRU team) can override a halt. — [phased-updates.ubuntu.com](https://phased-updates.ubuntu.com/); [Investigate a halted phased update](https://ubuntu.com/project/docs/SRU/howto/phasing/)
- Live report (generated 2026-11-10 19:48 UTC): 13 packages across jammy/noble/resolute/stonking; 12 phasing at 20–30 %; 1 halted (drkonqi 6.6.6-0ubuntu0.1 on resolute, 0 % "was 10 %", one error ID, 96 days). Columns: Package, Version, Update Percentage, Rate Increase, Errors, Days. No JSON/CSV feed or history archive is linked. — [phased-updates.ubuntu.com](https://phased-updates.ubuntu.com/)
- Older report location (generated e.g. 2024-11-21) and the controller source: — [ubuntu-archive-team.ubuntu.com/phased-updates.html](https://ubuntu-archive-team.ubuntu.com/phased-updates.html); [`phased-updater` in ubuntu-archive-tools](https://git.launchpad.net/ubuntu-archive-tools/tree/phased-updater) (returned HTTP 504 in this session); background post by Brian Murray (archived) [murraytwins.com](https://web.archive.org/web/20210507035933/http://www.murraytwins.com/blog/?p=127)
- Scheme dates from Ubuntu 13.04 (2013). — [ADMIN Magazine, Phased Updates for Ubuntu 13.04](https://www.admin-magazine.com/News/Phased-Updates-for-Ubuntu-13.04) [secondary]

**Firefox / Mozilla (Balrog throttle) (fetched)**
- 2016 process: release managers set a throttle of 25 % of update requests, wait ~24 h, then set the rate (it is "tuned over time"); decisions were manual, crash data not yet automated; planned Balrog Agent would schedule rate changes and possibly cut off on crash spikes. — [Ben Hearsum, Streamlining throttled rollout of Firefox releases (2016-02-19)](https://hearsum.ca/posts/streamlining-throttled-rollout-of-firefox-releases/)
- Current practice visible in public weekly channel-meeting notes (2026-05-21 example): Desktop 151.0 "remained throttled @ 0 % rollout"; unplanned 151.0.1 at 25 % general (100 % for users already on 151.0) to fix a top crash, "bump to 100 % … pending stability"; Desktop 152.0b1 at 50 %; Fenix 152.0b1 rollout halted due to an incident; Android 152.0b2 at 99 % pending QA. Crash incidence (% of users crashing): Nightly 3.09 %, Beta 2.15 %, Release 1.04 % (−0.05 pp week on week). — [Mozilla wiki, Firefox Channel Meeting 2026-05-21](https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-05-21)
- Search snippets describe the current desktop release-day recipe as 25 % for 24 h via a Balrog scheduled change, with signoff revocable to stop a release. — [Mozilla wiki, Release Days (archive)](https://wiki.mozilla.org/RelManArchive/Release_Days) [not fetched; verify]

**Chrome (fetched)**
- Since Chrome 110 (2023) an "Early Stable" goes to "a small percentage of users" one week before general Stable (Chrome 110: Beta 12 Jan, Early Stable 1 Feb, Stable 7 Feb 2023); purpose: catch showstoppers "while the impact is relatively small". No percentage published. — [Chrome for Developers, Change in release schedule from Chrome 110](https://developer.chrome.com/blog/early-stable)
- A 0.25 % figure circulates only in a community forum post (unofficial; not used). — [search result, GrapheneOS forum](https://discuss.grapheneos.org/d/25807-vanadium-version-14007339350-released)

**Windows Update for Business (search snippets only)**
- Gradual rollout of feature updates in 5 waves, optionally ML-ordered ("intelligent") or random; "safeguard holds" pause deployment when quality/compatibility diagnostic data from unmanaged devices show issues. Microsoft Learn notes gradual rollout was to be retired after 14 Oct 2025. — [Microsoft Learn, Windows update rollout options](https://learn.microsoft.com/mem/intune/protect/windows-update-rollout-options); [Tech Community, Gradual rollouts with WUfB deployment service](https://techcommunity.microsoft.com/t5/windows-it-pro-blog/gradual-rollouts-with-the-windows-update-for-business-deployment/ba-p/3263847)

### Inferences
- Apple's 1/2/5/10/20/50/100 is a strong published precedent for the project's 1/5/10/25/50/100 grid (roughly geometric, starting at 1 %). Ubuntu's 10-step linear schedule and Slack's 10/25/50/75/100 bracket it.
- Ubuntu's phased-updater is a real automated progress/rollback (to 0 %) controller with a fixed 6 h analysis interval and a crash-rate gate, a near-exact public analogue of baseline B1/B3 ("progress every interval unless alarm"). Its known false-halt mode (comparison only against the immediately preceding version) is a concrete example of a false-rollback mechanism worth citing.
- Mobile/app-store "halt" differs from server "rollback": already-updated users keep the bad version, so the residual-exposure cost after rollback assumed in the plan is real and larger for client software.
- Mozilla's weekly notes give per-release decisions (throttle, bump, halt) alongside a crash-incidence metric; scraping several months of them would yield a small, honest labelled history of hold/progress/halt decisions. Not done here.

### Gaps
- The exact Ubuntu "increased rate of crashes" test (statistic, threshold, minimum counts) could not be read: the Launchpad git server timed out (HTTP 504) for `phased-updater`, and `wiki.ubuntu.com/ErrorTracker/PhasedUpdates` and `wiki.ubuntu.com/StableReleaseUpdates` returned 404. Retry `git clone https://git.launchpad.net/ubuntu-archive-tools` later.
- No public history/archive of Ubuntu halts was found (the report shows only current state). The Wayback Machine snapshots of `ubuntu-archive-team.ubuntu.com/phased-updates.html` are a possible way to reconstruct halt frequency; not attempted.
- Google Play, Chrome, Android OTA: no official percentages or halt statistics found. Android OTA phased rollout policy was not investigated.

## 2. Company engineering practices with numbers (beyond those already noted)

### Takeaway
Slack is the one new company source with an explicit percentage ladder; its gate is human judgement ("charts stable, no outstanding alerts") with immediate rollback on an error spike. No new primary numbers were found for Meta Conveyor or LinkedIn in this pass.

### Cited Findings
- Slack (2020, updated 2022): ~12 scheduled deploys/day; pipeline release branch → staging (no public traffic) → dogfood (internal workspaces) → canary ≈ 2 % of production traffic → 10 %, 25 %, 50 %, 75 %, 100 %. Advance if "the charts remain stable" and "no outstanding alerts"; on "a spike in errors" roll back immediately to the previous build, then investigate. No step durations given. — [Slack Engineering, Deploys at Slack](https://slack.engineering/deploys-at-slack/)
- A podcast episode reports that Slack later fully automated deploy gating with z-score anomaly detection (not fetched; title only). — [Engineering Enablement podcast, Sean McIlroy (Slack)](https://engineering-enablement.transistor.fm/episodes/how-slack-fully-automates-deploys-and-anomaly-detection-with-z-scores-sean-mcllroy-slack)

### Inferences
- Slack's 2 % → 10 → 25 → 50 → 75 → 100 is a second published ladder close to the project's grid, and its z-score gate (if confirmed) matches the plan's z-statistic observation alphabet.

### Gaps
- Meta Conveyor, LinkedIn and Netflix (beyond Kayenta) stage numbers were not found in this session's budget.

## 3. Mining studies of rollout configs and datasets of rollout outcomes

### Takeaway
No empirical study mining Argo Rollouts / Flagger manifests from GitHub and no MSR study of Google Play staged-rollout halts were found. The closest academic app-store work is about release frequency, not staged rollout.

### Cited Findings
- Domínguez-Álvarez & Gorla, "Release practices for iOS and Android apps" (WAMA 2019): top apps release more often on Android than iOS; platforms often not aligned. No staged-rollout data reported in the abstract. — [ACM DL](https://dl.acm.org/doi/abs/10.1145/3340496.3342762); follow-up survey [arXiv:1910.08876](https://arxiv.org/pdf/1910.08876)
- Only practitioner comparisons of Flagger vs Argo config patterns exist (stepWeight/interval/maxWeight vs setWeight/pause), no corpus statistics. — e.g. [Buoyant, Flagger vs Argo Rollouts](https://buoyant.io/blog/flagger-vs-argo-rollouts-for-progressive-delivery-on-linkerd)

### Inferences
- The only public, automated, outcome-bearing rollout record found is Ubuntu's phased-updates report (current state only), plus Mozilla's weekly notes (manual decisions). The Wikimedia train-stats (already noted) remains the best numerical outcome dataset.

### Gaps
- A GitHub code search for `kind: Rollout` / `kind: Canary` manifests to tabulate real step weights and pauses was not run (would need `gh search code` with auth); this is a feasible DIY mini-corpus if needed.
- No empirical rate of halted Google Play or Apple phased releases exists publicly as far as this search found.
