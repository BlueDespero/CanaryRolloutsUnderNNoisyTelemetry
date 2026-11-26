# Prompt for Gemini, round 3

Attach `gemini-search-brief-3.md` and `datasets-checked.md` (both in `reports/`), then
paste everything below the line.

---

I am evaluating detectors that decide whether a newly deployed software change is bad
(roll back) or fine (continue), using noisy telemetry. I need real, public data to test
them on. This is the third search round. The attached brief explains what failed in
rounds 1 and 2. The attached list contains every source already checked: do not suggest
those again.

**Your task:** find public data sets of real software changes, each with a measured
series around the change. Then **verify each one by fetching it**, not by reading about
it.

**A source qualifies if it meets one of two tiers.**

Tier A, both classes:
- a set of changes (commits, builds, deploys or releases), each with a timestamp or a
  position in a series;
- for each change, a public per-commit, per-build or per-window series of a measured
  metric (an error or crash count with its denominator, a latency, or a benchmark time),
  with at least 15 points before the change and 10 after;
- for each change, a label from a human or an outcome:
  - real regression: reverted or backed out, fixed, or confirmed by triage;
  - not real: triaged as noise, invalid, ignored or a false alarm;
- at least 30 changes in each class.

Tier B, real regressions only:
- the same series requirement;
- at least 30 confirmed real regressions in one project, with no noise class needed;
- "confirmed" means reverted or backed out, fixed by a linked change, or bisected to a
  culprit by a person.

**Not acceptable:**
- labels produced by a statistical test or an automatic threshold;
- fault-injection, testbed or synthetic data;
- incident data with no change behind it;
- pass/fail test results instead of a measured value;
- anything behind a login, an API key or OAuth;
- hosts on a port other than 443;
- single files over 100 MB (name the size and I may ask for an exception);
- data that can only be reached by cloning a large repository.

**Error or crash counts with a denominator are the most valuable**, because they behave
like a canary's error rate. Benchmark timing series are the second choice.

**Start with the seven targets in the brief's "Targets to verify" section**:
1. Go: perf.golang.org with reverted regression CLs.
2. .NET: perf-autofiling-issues.
3. Lucene and Elasticsearch nightly benchmark notes.
4. More Mozilla Perfherder frameworks and repositories.
5. Other projects with Perfherder-like sheriffing.
6. Research packages that join reverts with series.
7. Error-rate series around halted releases.

After those, look anywhere else.

**For every candidate, report exactly these fields:**
1. Name and tier (A or B).
2. Labels URL, and whether you fetched it: either the first 200 characters of the
   response, or "not fetched".
3. Series URL, with the same evidence.
4. Label values and counts per class, counted from the data. If you could not count
   them, say so.
5. One concrete example: the change id, its label, the series id, and the number of
   points before and after the change.
6. Licence and download size.
7. The single biggest risk that it fails the criteria.

**Rules:**
- Do not present an unfetched URL as working.
- Do not infer that labels are public because a dashboard is public.
- Do not estimate counts from paper abstracts.
- If nothing qualifies, say so plainly and list what you checked, with one line each on
  why it failed. **Three verified candidates are better than twenty unverified ones.**
- End with a table of everything checked: source, URL, tier, verdict and reason.
