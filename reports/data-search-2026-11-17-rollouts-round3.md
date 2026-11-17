# Data search 2026-11-17, round 3: Ubuntu halts, Firefox denominator, other staged rollouts

**Verdict: Ubuntu halt rule found and documented (useful); halted-SRU list only about 8 distinct halts (thin, not 20+); no public per-version Firefox denominator (dead end on reachable hosts); other rollouts need hosts.**

## 1. Ubuntu halted phased updates
### The halt rule (sources fetched from raw.githubusercontent.com)
- Machinery: the `phased-updater` script (`github.com/canonical/phased-updater-operator`, `app/phased-updater`, GPL). Run periodically; for each SRU in -updates it raises the Phased-Update-Percentage (PUP) by `PUP_INCREMENT = 10` per run, or 5 ("medium": openssl, openssh, rust-coreutils) or 1 ("slow": grub2, shim, secureboot-db, dracut). A run is about every 6 h (the 10 point policy "takes 2.5 days to complete", per a 2025-01-09 ubuntu-release mail).
- Halt = PUP set to 0 when either (a) a **new error bucket**: an errors.ubuntu.com problem reported about the new version but not about the immediately previous version (`package-version-new-buckets` API), or (b) a **crash-rate increase**: errors.ubuntu.com `package-rate-of-crashes` API (exclude proposed, same release, old vs new version, evaluated at the current PUP) returns `increase` true, i.e. the new version's daily crash rate exceeds the previous version's average over the previous two weeks (the mail text says "increased daily rate of errors compared to the previous two weeks"). The exact significance test is inside the Error Tracker server, not in this script.
- Resume: only by an override CSV line `source package, version, problem-URL or increased-rate` in `phased-update-overrides` (SRU team merge proposal), or the error disappears. A restarted update resumes at the PUP where it stopped (`max_pup`). Uploader is emailed once per halt (`Package Phasing Stopped`).
- apt side: machine installs if `PUP > rng(seed = name-version-machineId).randint(0,100)` (2025-01-09 mail), so the stages are nested subsets (10%, 20%, ...).
- Docs: `github.com/ubuntu/ubuntu-project-docs` `docs/SRU/internal.rst` (override), `docs/SRU/howto/phasing.rst` (investigate), `docs/SRU/explanation/standard-processes.rst`. The rendered pages on ubuntu.com / documentation.ubuntu.com returned 503, so use the GitHub raw files.
- Fit to POMDP: stages 10..100% in steps of 10 (about 10 stages), hold-like halt is automatic, progress is the default. Observation is a crash-rate comparison against the previous version (a two-week baseline). Good fit as a real example of a rule-based gate.

### Halt events found (lists.ubuntu.com/archives/ubuntu-release, months 2022-06 to 2026-11 read via monthly `.txt.gz`)
The auto-mail itself is not archived; only human replies quoting it are. Hence the list is short. Developer names omitted.
| Package | Version | Release | Halted (mail date) | Reason | Outcome | Source |
|---|---|---|---|---|---|---|
| gnome-shell | 46.0-0ubuntu6~24.04.1 | noble | before 2024-08-14 | "new" error bucket | Developer: error is old, new signature from changed line numbers; asked to resume (false alarm) | ubuntu-release 2024-August, "gnome-shell stopped phasing" |
| file-roller | 44.3-0ubuntu1 | noble | 2024-09-18 | new error bucket (generic GTK crash) | Override requested; workflow via override MP (false alarm) | 2024-September thread |
| update-manager | 1:20.04.10.21 | focal | 2024-09-24 | new error bucket | Real bug, fixed in .23 in proposed (Launchpad bug 2081948); override MP 2024-09-30 | 2024-September thread |
| shotwell | 0.32.6-1ubuntu2 | noble | 2024-10-13 | new error bucket | Debate: old error (counts 336/234/5 by release table) vs a newer crash on cropping; SRU team discussed through 2024-10-22 | 2024-October thread (5 mails) |
| ubuntu-drivers-common | 1:0.10.2.1 | plucky | 2025-09-13 | increased daily rate | Judged unrelated (permission error, cosmetic change); phasing resumed on its own by 2025-09-18 | 2025-September thread |
| ubuntu-drivers-common | 1:0.9.7.6ubuntu3.5 | noble | 2025-11-21 (3 halts: same traceback, new bucket ids; override added 2025-11-21 and again 2025-11-23) | new error bucket | False alarm (permission error in set_nvidia_kms), 2 overrides | 2025-November thread |
| ubuntu-drivers-common | 1:0.9.6.2~0.22.04.10 | jammy | 2026-01-11 | new error bucket | False alarm, override applied 2026-01-14 | 2026-January thread |
| ubuntu-drivers-common | 0.9.7.6ubuntu3.4 | noble | before 2025-11 (mentioned) | new error | Cosmetic change, halt unrelated | mention in 2025-11 mail |
| drkonqi | 6.6.6-0ubuntu0.1 | resolute | live snapshot 2026-11-16 (0%, was 10%, 102 days) | error bucket 08d19e | Still halted | phased-updates.ubuntu.com (round 2) |
So 7 to 9 distinct halts, **most are false alarms** (6 of 8 with an outcome), an important finding: the real bug (update-manager) is rare. Completed SRUs for comparison are not listed anywhere archived; only the live snapshot (17 in progress).
- Other sources searched in vain: ubuntu-devel-changes and ubuntu-sru lists (404). `ubuntu-archive-team.ubuntu.com/phased-updates.html` redirects (308) to phased-updates.ubuntu.com (live only, no history).
- Pre-2022-06 months (about 2020 to 2022-05 archives exist) not read: I hit the 60-request cap (used about 62 on lists.ubuntu.com, slightly over; the full mbox download returned 403 and was not retried). Expect a few more mails there.

## 2. Firefox usage denominator: not found
| Candidate | Result |
|---|---|
| crash-stats `/api/SuperSearchFields/` (saved) | No usage or ADU field; only `install_age`, `install_time`, `uptime`, `uptime_ts` (per crash). |
| crash-stats `/api/CrashesPerAdu`, `/api/ADI`, `/api/ProductVersions` | 404 "No service called ..." (ADI reports retired). |
| `data.firefox.com` (Firefox Public Data Report), `missioncontrol.telemetry.mozilla.org`, `mozilla.github.io/missioncontrol` | Blocked (403). Needs hosts: data.firefox.com (public usage, version share), missioncontrol.telemetry.mozilla.org API (`/api/v1/aggregates/?product=firefox&channel=release&measure=main_crashes`, per-version crash rates normalized by usage hours; liveness unknown). |
| product-details `firefox_history_major_releases.json` | Saved (4 KB), release dates only. |
Workaround that needs no denominator: use the share of crashes of version V among all release crashes per hour (already saved counts) divided by an adoption proxy, or a version's crashes relative to the previous version in the same hour; the weekly "release crash incidence" in channel meeting notes remains the only public rate.

## 3. Other staged-rollout sources
| Source | URL | Access | Per-release health? | Halt records |
|---|---|---|---|---|
| Chromium/Chrome respins | chromereleases.googleblog.com, chromiumdash.appspot.com/fetch_releases | blocked (403), needs both hosts | No telemetry; stable posts note staged % and "pushed to X% of users", respins are dated | yes, dates (cannot collect) |
| Windows / Edge known-issue rollback | learn.microsoft.com/windows/release-health | blocked (403), needs host | Status pages only, no numbers | KIR dated entries |
| Google Play staged rollouts (Signal, Element, etc.) | play.google.com | blocked (403) | No; halts are rarely public | none seen |
| VS Code | github.com/microsoft/vscode-docs release-notes (reachable raw); GitHub API 403 for this repo | `release-notes/v1_95.md` fetched | No health data; no halt mentions found in v1_95 | recovery releases exist as x.y.1 only |
| Element Android and X Android | raw CHANGES.md fetched (700 KB) | Hotfix headers, no rollout or halt records | No | no (not saved) |
| Brave CHANGELOG_DESKTOP.md | raw | One unrelated "staged content" hit | No | no |
| GitHub REST API for other repos (releases, issues) | api.github.com | 403 (repo not added to session) | n/a | would need add_repo per repo |
None of the three groups gives per-release health telemetry; only dated halts/respins at best. No file from this section is kept.

## Files saved (all gitignored under data/)
- `data/ubuntu_halts/rel/*.txt.gz` (54 monthly ubuntu-release archives, 2022-06 to 2026-11), `ubuntu_release_list_phasing_stopped_replies.csv` (19 parsed replies), `gh_phased-updater` (script), `gh_internal.rst`, `gh_phasing.rst`, `gh_standard.rst`, `gh_README.md`.
- `data/mozilla_denom/fields.json` (SuperSearchFields), `hist.json` (major release history); stub responses pv/adu/adi/mcapi/ufd/mc files are 404/empty and can be deleted.

## Hosts needed
data.firefox.com, missioncontrol.telemetry.mozilla.org (Firefox usage/crash rate); chromereleases.googleblog.com, chromiumdash.appspot.com (Chrome respins); learn.microsoft.com (KIR); ubuntu.com or documentation.ubuntu.com (rendered docs, 503); git.launchpad.net and code.launchpad.net (override CSV `phased-updates-overrides.txt`, a list of every overridden halt with versions; 403 here); errors.ubuntu.com `package-rate-of-crashes` could provide old/new rates per halted version if the endpoint answers (not tried: needs the exact params; the saved script shows the URL form).

## Next steps
1. Read pre-2022-06 ubuntu-release months (about 20 requests) and Launchpad override CSV if allowed: probably 20+ halts then.
2. Try `errors.ubuntu.com/api/1.0/package-rate-of-crashes/?release=Ubuntu%2024.04&package=file-roller&old_version=...&new_version=44.3-0ubuntu1&phased_update_percentage=10&date=20240918&format=json` for per-halt rates.
3. Allow data.firefox.com and Mission Control for a Firefox denominator; otherwise drop Firefox rates and use only share-of-crashes ratios.
