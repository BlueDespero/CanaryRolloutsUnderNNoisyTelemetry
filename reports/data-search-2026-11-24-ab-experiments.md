# Data search 2026-11-24: public A/B and A/A experiment data

Goal: per-interval (daily or hourly) control and treatment metric values from online controlled experiments, ideally with A/A tests, to measure how far two groups on the same code drift apart. No file over 100 MB was downloaded; the one large file found (2.3 GB) was described from its metadata only.

## Ranked leads

1. **ASOS Digital Experiments Dataset** (Liu, Cardoso, Couturier, McCoy; arXiv 2111.10198, NeurIPS 2021 Datasets track). Link: https://osf.io/64jsb/ (paper: https://arxiv.org/abs/2111.10198).
   - Measures: four decision metrics (binary, count, real-valued) for 78 real experiments with 2 to 5 variants each. Checkpoints are daily or 12-hourly, cumulative from experiment start, so per-interval values come from differencing.
   - A/A: not stated in the paper. The text does not mention A/A or null-only experiments. Treat as unknown until the datasheet is read.
   - Size: not checked (host blocked). Licence: not checked.
   - Host: osf.io, **blocked here** (CONNECT 403). Not worked around.
   - Verdict: **Candidate, best lead.** Only publicly listed dataset that the paper's own survey marks as time-granular and real. Once reachable, compute the spread of control-minus-treatment differences per daily checkpoint as a share of each metric's mean. Those spreads are the A/B-style noise floor for healthy groups, though not guaranteed A/A.
   - Note: the survey says the results are not representative of ASOS and are for methods research only.

2. **arXiv 2610.09023** (Costa et al., "Evaluating Change Point Detection Methods for Software Performance Regression Analysis"). Link: https://arxiv.org/abs/2610.09023. Replication package: https://doi.org/10.5281/zenodo.18889836 (Zenodo record 18889836, CC BY 4.0).
   - Measures: about 1,500 real performance time series from GraalVM, MongoDB and SAP HANA, with expert-labelled "suspected performance change" points. Labelling is per benchmark run, not per canary.
   - A/A or null: not in the sense of two groups on the same code. Some series are presumably stable, so the labels can give stable-versus-changed counts.
   - Size: the package is **2,286.5 MB**, so not downloaded. Metadata only.
   - Verdict: **Candidate (kind 2, labelled alerts).** Useful for a false-alarm base rate on labelled series; not an A/B source. The GraalVM and MongoDB series are the usable parts.

3. **arXiv 2301.03034** (Hunter, Fleming et al., DataStax). Link: https://arxiv.org/abs/2301.03034. It cites the MongoDB Performance Test Result Dataset on Zenodo ([13] in the paper) and the paper says it is publicly available. The Zenodo record was not fetched (Zenodo API timed out twice).
   - Measures: CI performance test results over time, with change points flagged by MongoDB's team.
   - Verdict: **Candidate (kind 2).** Check the Zenodo record size before any download. Hunter's paper says the dataset is public, not that it is labelled per canary.

## Also checked (dead ends or unreachable)

- **Upworthy Research Archive**: 32,487 experiments, CC BY 4.0. The official host is OSF (https://osf.io/jd64p/), **blocked here**. Dataverse is not the host. Verdict: **Dead end for this purpose.** The ASOS survey says it reports overall results only, not time-granular. Mentioned for completeness.
- **Criteo uplift and Hillstrom (MineThatData)**: criteo.com and minethatdata.com both blocked (CONNECT 403). Verdict: **Dead end.** Single-snapshot uplift data, not interval series, and no A/A.
- **Yahoo! R6 / R6B**: research.yahoo.com and webscope.sandbox.yahoo.com blocked. Verdict: **Dead end.** Bandit click logs, not experiment interval series.
- **Open Bandit Dataset (ZOZOTOWN)**: github.com (zozotech repo) returns 403 here; open.obp.ai blocked. PyPI `obp` is reachable but that is the code, not the data. Verdict: **Dead end.** Per-impression bandit logs, no interval arms, no A/A.
- **Expedia / Booking published A/A results**: a web search found only papers and books. No public per-interval A/A data located. Verdict: **Dead end.**
- **Microsoft ExP A/A papers**: already logged (A/A' same-build experiment). No public data.
- **Zenodo keyword search for A/A and online-experiment datasets**: the API timed out on the A/A query, and the "A/B test dataset" query returned unrelated records (code metrics, social network graphs). Verdict: **Dead end**, but re-try later since the API is slow.
- **Kaggle** (A/B and synthetic datasets, e.g. "Ad A/B Testing" and "Synthetical A/B-Tests" from the ASOS survey): kaggle.com blocked. The Synthetical set has no interval data per the survey anyway.
- **Dataverse, UCI, Hugging Face**: blocked (CONNECT 403).

## What the project can compute once a lead opens

- From ASOS (if reachable): per-checkpoint control-minus-treatment differences, as a share of the metric mean, across the 78 experiments. The spread gives a drift scale to compare with the calibrated noise, subject to the caveat that these are not confirmed A/A.
- From arXiv 2610.09023 (if its data is used): the fraction of stable labelled series that a CPD method flags, as a false-alarm rate per series.

## Log entries

Appended to `reports/data-search-log.md`. The arXiv rows that the log marked "host did not resolve" are now resolved here (both reachable via curl).
