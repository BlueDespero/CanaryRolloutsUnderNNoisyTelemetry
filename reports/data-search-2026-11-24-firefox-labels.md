# Data search 2026-11-24: rollout history of Firefox desktop majors 140.0-159.0

Source: Mozilla channel meeting notes (wiki.mozilla.org/Firefox/Channels/Meetings/YYYY-MM-DD, fetched 2026-11-24), release dates and dot-release dates from product-details.mozilla.org (firefox_history_major_releases.json, firefox_history_stability_releases.json). Only desktop rollout statements are used. Android and iOS lines are ignored unless noted. ESR releases (for example 140.1.0, 153.1.0) are not counted as dot releases.

## Labels used

- GOOD: normal rollout (25% then 100%, or 100% directly), no unplanned dot release with a stated crash reason.
- WATCH: a crash- or incident-driven dot release, or an unplanned dot release whose cause the notes do not state, but the rollout was not held at 0% or 25%. Also used for a bump to 100% that was delayed by a few days.
- BAD-HELD: rollout held or throttled because of a problem (at 0%, or stuck at 25% with a stated incident or crash). Where the notes do not show how the hold ended, this is said in the row.

Labels are ours, from the wording of the meeting notes. They are not an official Mozilla classification.

## Table

Dot releases are the M.0.y releases from product-details that fall within 21 days of the major. "Reason" is the stated reason in the meeting notes, or "not stated" / "not read".

| Major | Release date | Rollout steps (meeting notes) | Dot releases within 3 weeks (reason) | Label | Evidence (quote, URL) |
|---|---|---|---|---|---|
| 140.0 | 2025-06-24 | "Desktop 140.0 rollout never bumped to 100% and remained throttled at 0%" (06-26) | 140.0.1 06-26, unplanned, "in response to a crash in 140.0" (startup crash from third-party DLL injection); 140.0.2 06-27, unplanned, reason not read; 140.0.4 07-08 | BAD-HELD | "rollout never bumped to 100% and remained throttled at 0%"; "This was an unplanned release in response to a crash in 140.0". https://wiki.mozilla.org/Firefox/Channels/Meetings/2025-06-26 |
| 141.0 | 2025-07-22 | Live at 100% on 07-24 (desktop 141.0 "live @ 100% rollout") | 141.0.2 08-05 planned; 141.0.3 08-07, unplanned at 25%, reason not stated ("No concerns" after completion) | WATCH | "Desktop 141.0.3 ... unplanned dot release live @ 25% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2025-08-07 |
| 142.0 | 2025-08-19 | Live at 100% on 08-21 (the iOS 142.0 pause is iOS-only and not used) | 142.0.1 08-27, planned | GOOD | "Desktop 142.0 and Android Fenix/Focus 142.0 live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2025-08-21 |
| 143.0 | 2025-09-16 | "Desktop 143.0 currently throttled @ 0% rollout" (09-18); the notes say "incident under investigation, updates not unthrottled because of this" | 143.0.1 09-19 (reason not read); 143.0.3 09-30 planned, 100% on 10-02; 143.0.4 10-03 (Android bugs) | BAD-HELD | "Desktop 143.0 currently throttled @ 0% rollout"; "incident under investigation, updates not unthrottled because of this". https://wiki.mozilla.org/Firefox/Channels/Meetings/2025-09-18 |
| 144.0 | 2025-10-14 | Live at 100% on 10-16 | 144.0.2 10-28, planned | GOOD | "Desktop 144.0 and Android Fenix/Focus 144.0 live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2025-10-16 |
| 145.0 | 2025-11-11 | Live at 100% on 11-13 | 145.0.1 11-18 unplanned, 100% on 11-20, reason not stated; 145.0.2 11-25 planned | WATCH | "Desktop and Android Fenix/Focus 145.0.1 unplanned release live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2025-11-20 |
| 146.0 | 2025-12-09 | Live at 100% on 12-11 | 146.0.1 12-18, planned, at 25% | GOOD | "Desktop and Android Fenix/Focus 146.0.1 planned release live @ 25% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2025-12-18 |
| 147.0 | 2026-01-13 | Release GREEN (01-08). On 01-15: "haven't been bumped to 100% yet, hopefully today still"; top crash "#8 and #18 startup crash in content processes" | 147.0.1 01-16 (GREEN); 147.0.2 01-27, unplanned at 100% on 01-22 with "several active incidents in progress"; 147.0.3 02-04 | WATCH | "Desktop 147.0 and Android Fenix/Focus 147.0 haven't been bumped to 100% yet". "Desktop and Android Fenix/Focus 147.0.2 unplanned dot release live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-01-15 ; https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-01-22 |
| 148.0 | 2026-02-24 | Live at 100% on 02-26 | 148.0.2 03-10, planned, 100% on 03-12 | GOOD | "Desktop 148.0 and Android Fenix/Focus 148.0 live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-02-26 |
| 149.0 | 2026-03-24 | Live at 100% on 03-26 | 149.0.2 04-07, planned | GOOD | "Desktop 149.0 and Android Fenix/Focus 149.0 live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-03-26 |
| 150.0 | 2026-04-21 | Live at 100% on 04-23 | 150.0.1 04-28 planned, 100%; 150.0.2 05-07 planned at 25%; 150.0.3 05-12 unplanned, 100% on 05-14, reason not stated | WATCH | "Desktop 150.0.3 and Android Fenix/Focus 150.0.3 unplanned dot release live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-05-14 |
| 151.0 | 2026-05-19 | "Desktop 151.0 remained throttled @ 0% rollout" (05-21) | 151.0.1 05-21, unplanned at 25%, "shipped to address a top crash and an incident fix"; 151.0.2 to 151.0.4 planned | BAD-HELD | "Desktop 151.0 remained throttled @ 0% rollout"; "This was shipped to address a top crash and an incident fix". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-05-21 |
| 152.0 | 2026-06-16 | The desktop 152.0 step was not found in the notes read (06-11: "RC 152.0 - status YELLOW for Fenix"). On 06-18: "Desktop 152.0.1 and Android Fenix/Focus 152.0.1 live @ 25% rollout", then "Bumping to 100% today" | 152.0.1 06-18 at 25%; 152.0.2 06-23 planned; 152.0.3 06-25 unplanned at 25% (100% for users on 152.0.2), reason not stated; 152.0.4 06-30; 152.0.5 07-07. Notes on 06-25: "Planning to build a 152.1.1 dot release ASAP with various fixes for the freezes" | WATCH | "Desktop 152.0.3 unplanned release live @ 25% rollout (100% for users on 152.0.2)"; "various fixes for the freezes". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-06-18 ; https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-06-25 |
| 153.0 | 2026-07-21 | "Desktop 153.0 is live @ 25% rollout due to a desktop startup crash on some upgrades that we are watching" (07-23). "153.0.1 desktop/Android rolled out at 100%" (07-30) | 153.0.1 07-28, the fix for the startup crash (release notes: "Windows startup crash after an incomplete update"); 153.0.3 08-04; 153.0.4 08-11 | BAD-HELD | "Desktop 153.0 is live @ 25% rollout due to a desktop startup crash"; "153.0.1 desktop/Android rolled out at 100%". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-07-23 ; https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-07-30 ; https://www.firefox.com/firefox/153.0.1/releasenotes/ |
| 154.0 | 2026-08-18 | "Desktop 154.0 and Android Fenix/Focus 154.0 live @ 25% rollout" (08-20). "Holding Desktop until mitigation for incidents are complete" (Android to 100% that day). No desktop 100% step found in the 08-27 notes | 154.0.1 08-25 (desktop scope not read); no other desktop dot release found within 3 weeks in the notes | BAD-HELD (hold found; end not found) | "Holding Desktop until mitigation for incidents are complete and will rollout android to 100% today." https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-08-20 |
| 155.0 | 2026-09-01 | "Desktop 155.0 and Android Fenix/Focus 155.0 live @ 25% rollout" (09-03). The same note says "Unthrottling blocked on at least" bug 2011747 | 155.0.1 09-04 (reason not read); the notes after 09-03 do not mention desktop unthrottling. Bug 2011747 is "content with 'backdrop-filter' fails to render if ancestor has a 'drop-shadow' or 'blur' filter applied", status RESOLVED FIXED, last changed 2026-09-03 (Bugzilla REST) | BAD-HELD (hold found; end not found) | "Unthrottling blocked on at least https://bugzilla.mozilla.org/show_bug.cgi?id=2011747". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-09-03 |
| 156.0 | 2026-09-15 | Live at 100% on 09-17 | 156.0.1 09-22, planned, 100% on 09-24 | GOOD | "Desktop 156.0 and Android Fenix/Focus 156.0 live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-09-17 |
| 157.0 | 2026-09-29 | Desktop 157.0 step not found in the notes read (provisional GOOD) | 157.0.1 10-06, planned, 100% on 10-08 | GOOD (provisional) | "Desktop 157.0.1 and Android Fenix/Focus 157.0.1 planned release live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-10-08 |
| 158.0 | 2026-10-13 | "Desktop 158.0 and Android Fenix/Focus 158.0 is still at 25%" (10-15); "Pending incident investigation and crash investigation" | 158.0.1 10-20 (100% on 10-22, planned); 158.0.2 Android only; unplanned ESR 153.5.1 and 115.43.1 on 10-22. 10-22 notes mention a "security incident" and "this is part of the incident but not the full fix" | BAD-HELD | "Desktop 158.0 and Android Fenix/Focus 158.0 is still at 25%"; "Pending incident investigation and crash investigation". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-10-15 ; https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-10-22 |
| 159.0 | 2026-10-27 | Live at 100% on 10-29 | 159.0.1 11-03, planned, 100% on 11-05 | GOOD | "Desktop 159.0 and Android Fenix/Focus 159.0 live @ 100% rollout". https://wiki.mozilla.org/Firefox/Channels/Meetings/2026-10-29 |

Release dates (product-details.mozilla.org): 140.0 06-24, 141.0 07-22, 142.0 08-19, 143.0 09-16, 144.0 10-14, 145.0 11-11, 146.0 12-09, 147.0 01-13, 148.0 02-24, 149.0 03-24, 150.0 04-21, 151.0 05-19, 152.0 06-16, 153.0 07-21, 154.0 08-18, 155.0 09-01, 156.0 09-15, 157.0 09-29, 158.0 10-13, 159.0 10-27.

## Note on the T3 good set (152.0-159.0)

Not clean GOOD:
- 152.0: WATCH. Dot releases 152.0.1 (at 25%) and 152.0.3 (unplanned, at 25%) went out within a week. The notes say "Planning to build a 152.1.1 dot release ASAP with various fixes for the freezes". The cause of the 152.0.3 release is not stated.
- 153.0: BAD-HELD. "Desktop 153.0 is live @ 25% rollout due to a desktop startup crash on some upgrades that we are watching" (2026-07-23). Desktop went to 100% only with 153.0.1 (2026-07-30). This is the clearest held-back good-set candidate, and T3 counts it as GOOD.
- 154.0: BAD-HELD (hold found, end not found). "Holding Desktop until mitigation for incidents are complete" (2026-08-20). The notes read do not show when desktop reached 100%.
- 155.0: BAD-HELD (hold found, end not found). "Unthrottling blocked on at least" bug 2011747 (2026-09-03). Bug 2011747 is a rendering bug, marked FIXED the same day. No later unthrottle line was found.
- 158.0: BAD-HELD. "Desktop 158.0 ... is still at 25%" with "Pending incident investigation and crash investigation" (2026-10-15). 158.0.1 went to 100% on 10-22.
- 156.0, 157.0 (provisional), 159.0: GOOD. The 157.0 desktop rollout step was not found in the notes read.

Outside the good set, for reference: 140.0, 143.0 and 151.0 are BAD-HELD (throttled at 0%). 147.0, 150.0, 141.0 and 145.0 are WATCH (unplanned dot releases; cause not stated in the notes read, except 147.0 which had a delayed bump and incident fixes).

## Limits
- Only the desktop lines of the meeting notes were read, filtered by keyword. Some dot-release reasons (140.0.2, 143.0.1, 154.0.1, 155.0.1, 157.0 rollout) were not read. The Bugzilla records for the crash fixes were not checked beyond bug 2011747 and bug 2056660 (startup crash, RESOLVED).
- "Throttled" and "held" are the notes' own words. The notes do not give the rollout percentage history of each stage. Labels are a reading of that wording, not an official classification.

## Coordinator check (24 Nov)

The four quotes for 153.0, 154.0, 155.0 and 158.0 were re-read from the raw
wiki text of the 2026-07-23, 2026-08-20, 2026-09-03 and 2026-10-15 meeting
pages and match. In the committed T3 result (results/iter5/firefox_replay.csv,
first main drift) none of these four was flagged by SARSOP or the tuned SPRT;
SARSOP flagged 152.0 (WATCH) and the SPRT flagged 152.0 and 157.0. Whether
T3 changes is the user's decision; the pre-registered T3 stays as it is.
