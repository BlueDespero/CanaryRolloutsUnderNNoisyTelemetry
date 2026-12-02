# Rust compiler perf triage: share of flagged regressions judged noise (2025 sample, checked 2026-11-24)

Question: of the regressions the Rust perf bot flags automatically (compile-time instruction counts per merged PR), how many did the human triager write off as noise? This is a CI benchmark flag, not live canary telemetry; use it only as another real-world "share of automated alerts judged noise" next to MongoDB (55 %) and GitLab (27-67 %).

## Rules (written before classifying; not changed afterwards)

Sample, fixed in advance: every entry under the `#### Regressions` heading (an entry starts at a line with "(Comparison Link)") in the weekly triage files dated 2025-01-01 to 2025-12-31. Improvements, Mixed and artifact-size sections are not part of the sample. The note is the text under the entry's table (the PR title is excluded, URLs are removed). Classes are assigned by the first matching rule, case-insensitive, in this order:
1. NOISE: note contains noise, noisy, spurious, bimodal, flaky, artefact/artifact, blip, "not a real regression", "not real" or "false positive". (Blip and false positive were added as synonyms before reading any note.)
2. REAL-ACCEPTED: expected, worth it, worth the, acceptable, justified, trade-off/tradeoff, accepted, intentional, deliberate, necessary, outweigh, small cost, price for, not worth, "nothing to be done / we can do".
3. REAL-FIXED/OPEN: fix, revert, investigat, follow-up, caused by, looking into, opened an issue, reported, will be, mitigat, improve, "regression was", "regression in", due to, resolved, addressed, WIP.
4. UNCLEAR: anything else, or no note.
Noise share = NOISE / (NOISE + REAL-ACCEPTED + REAL-FIXED/OPEN). Range: UNCLEAR counted as noise (upper) or as real (lower). Wilson 95 % interval on the noise share. Examples: 10 per class, every k-th entry in file order.

## Files read

52 weekly files (all weeks of 2025; dates were found by trying the Tuesday grid from 2025-01-07, then the neighbouring days of missing weeks, in both `triage/YYYY-MM-DD.md` and `triage/2025/YYYY-MM-DD.md`; flat names up to 2025-06-09, `2025/` from 2025-06-17). 49 of them have regression entries. About 300 KB downloaded, about 270 requests at under 2 per second, no clone. The README index (200) gave no file list. Scripts and data: scratchpad `rustc_triage/` (rows.json holds every entry, class and matched phrase).

## Counts (128 regression entries)

| Class | Entries | Share of all |
|---|---|---|
| NOISE | 36 | 28.1 % |
| REAL-ACCEPTED | 32 | 25.0 % |
| REAL-FIXED/OPEN | 41 | 32.0 % |
| UNCLEAR | 19 | 14.8 % |

Noise share, UNCLEAR dropped: 36 / 109 = **33.0 %**, Wilson 95 % interval **24.9 % to 42.3 %**.
Range with UNCLEAR as real (lower): 36 / 128 = 28.1 %. With UNCLEAR as noise (upper): 55 / 128 = 43.0 % (Wilson 34.7 % to 51.6 %).

Entries are not independent: rollups and repeat flags of the same benchmark (for example `clap_derive` bimodality appears twice in one week) cluster, so the interval is somewhat too narrow.

## Examples (PR number, verdict phrase)

NOISE: #135268 "probably just noise"; #140580 "within noise"; #140705 "nalgebra bimodality, returned to previous state"; #140932 "Noise"; #140466 "probably just spurious"; #144019 "Noise"; #144393 "match-stress noise"; #145773 "looks like noise"; #147186 "clap_derive bimodal noise"; #147231 "clap_derive bimodal noise".

REAL-ACCEPTED: #135384 "small chaotic effect is expected"; #136641 "changes are expected"; #137152 "perf tradeoff is worth it"; #140557 "worth it" (type-system code); #138677 "author justified the regression"; #143645 "slight regressions are expected"; #140399 "deemed acceptable for the time being"; #137229 "perf impact was to be expected"; #146919 "necessary regression for correctness"; #146186 "Unexpected regression from updating cc-rs" (misclassified, see caveats).

REAL-FIXED/OPEN: #134082 "not big enough to demand an investigation" (matched "investigat"; arguably accepted); #136918 "caused by #136829, continuing discussion"; #138267 "caused by #136127, a fix is in progress"; #129827 "Reverted in #139130"; #138845 "might be due to some underlying perf instability" (arguably noise); #140252 "caused by new assert, fixed"; #138164 "regression was fixed"; #143731 "caused by #136906, continuing discussion"; #148188 "opportunity for improvements" (weak match); #149462 "due to ongoing work to support open APIs".

UNCLEAR: #135438 "offending PR, working with the author"; #136135 (no note); #134248, #134424, #136352 (only a link to a PR comment); #138083 "agree to tackle perf once the refactor is done"; #138548 "not clear which PR is the culprit"; #138629 (explanation without a verdict word); #123239 "perf regression reversed in #140406"; #140023 "plausibly real but small".

## Caveats

- Keyword rules, applied mechanically and not corrected. Known errors seen when reading the examples: "unexpected" matches "expected" (2 entries counted REAL-ACCEPTED only because of it); "not worth investigating" is REAL-ACCEPTED in 1 entry but REAL-FIXED/OPEN in #134082; "improve", "due to" and "reported" are weak REAL-FIXED/OPEN triggers; "reversed" is not matched by "revert". Because NOISE is checked first, a note with both noise and a fix counts as noise (2 such entries). Negations ("not noise") are not handled.
- A note often only links to a PR comment with the real verdict (3 in the examples), so some UNCLEAR entries hide a verdict.
- Instruction counts are near-deterministic, so "noise" here is mostly bimodal benchmarks and infrastructure blips, not timing jitter; the share is not comparable one-to-one with request-level alert noise.
- One triager's judgement per entry, no second labeller, no agreement measure. Triager and author names were dropped.
- Sample is the whole 2025 population of logged entries (a census, so the Wilson interval is a measure of labelling and week-to-week variation rather than sampling from a larger set). The earlier keyword-only read (13-24 %) used 30 files from 2020-2026 and a different rule; this one is stricter on rules and wider on coverage.
- Licence of triage logs not stated; cite, do not copy.
