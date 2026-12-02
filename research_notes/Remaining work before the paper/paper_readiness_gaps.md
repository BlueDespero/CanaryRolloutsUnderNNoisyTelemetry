# Paper readiness: what is still missing before the final paper (as of Tue 24 Nov 2026)

Research date: 2026-11-24 (cloud session). Scope: the gap between the finished project (branch `iter-4`, last commit `75a550a`, 18 Nov 13:45 UTC) and a 4–6 page paper due **Fri 4 Dec 2026, 5pm Pacific**, with experiments stopping Fri 27 Nov and the freeze by Sun 29 Nov (D57). The prose must be the student's own (D7). Claude may produce figures, tables, the `.bib` file, a LaTeX skeleton with headings, empty figure/table environments and keyword-only `\note{}` placeholders, and checklists. This file drafts **no** paper prose. Repo files are cited by path; web sources by URL.

**Network status this session** (affects every "verify" item below):
- Reachable: `arxiv.org` (abstract pages, `/bibtex/<id>`, `/html/<id>` full text), `pypi.org`, and the WebSearch tool.
- Blocked (proxy CONNECT refused, or DNS failure in WebFetch): `aa228.stanford.edu` (explicit "403 Forbidden (agent proxy: no rule or network setting allows this host)"), `export.arxiv.org`, `api.crossref.org`, `doi.org`, `dblp.org`, `api.semanticscholar.org`, `ctan.org` and `mirrors.ctan.org`, `www.roboticsproceedings.org`, `neurips.cc` and `proceedings.neurips.cc`, `sre.google`, `www.comp.nus.edu.sg`, `www.overleaf.com`, `pubsonline.informs.org`, `dl.acm.org`, `ieeexplore.ieee.org`, `www.ieee.org`, `ar5iv.labs.arxiv.org`, `www.jstor.org`, `scholar.google.com`; `github.com` returned 403.
- **New since 18 Nov:** arxiv.org now works, so the Meta SHC and Li–Mao–Bojinov full texts were read this session (details in Q2).

## Q1. What exists, what Claude can still produce, and what only the student can do, section by section (and is there any LaTeX or .bib yet?)

### Takeaway
There is **no paper LaTeX and no `.bib` anywhere in the repo**. The only `.tex` files are the status-update skeletons in `docs/status-update/` (jmlr2e class, `\note{}` macro, no bibliography). Every number, figure and decision the paper needs is committed, and a 580-line section-by-section plan exists. What is missing is packaging, which Claude can do in about a day: an IEEEtran skeleton, `refs.bib`, three generated table `.tex` files, figure PDFs with the remaining defects fixed, and disclosure, reproducibility and page-budget checklists. Then comes the student's prose, which is the critical path: an estimated 4,000–4,500 words for a full 6 pages.

### Cited Findings
**Repo state**
- `find . -name "*.tex" -o -name "*.bib"` (excluding `.venv`) returns only `docs/status-update/status_update.tex`, `status_update_long.tex` and two copies under `.claude/worktrees/`. None has a `thebibliography` or `\bibliography`. — [docs/status-update/status_update.tex](docs/status-update/status_update.tex)
- The status-update skeleton already defines the placeholder macro to reuse: `\newcommand{\note}[1]{{\color{gray}\itshape [#1]}}`, on the `jmlr2e` class. — [docs/status-update/status_update.tex](docs/status-update/status_update.tex)
- No commit since 18 Nov. The last two are `9159847` "Fix figure issues found by the content inventory" (13:38) and `75a550a` "Add the section-by-section paper template" (13:45). There is no `paper-freeze` tag yet. — `git log`, `git tag` (repo)
- The plan recommends `\documentclass[conference]{IEEEtran}` with 10 numbered sections. The body runs to 6.0 pp; references, AI disclosure, reproducibility statement and appendix come after it until staff answer Q6. — [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md)
- Switching from the proposal's `jmlr2e` is not yet recorded as a decision. The last decision is D57 (18 Nov); the template report asks for a new entry. — [docs/decisions.md](docs/decisions.md); [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md)
- Open staff questions that change the page plan: Q6 (do references/appendix count?), Q7 (disclosure format), Q8 (how to cite the SARSOP binary), Q9 (Project 3 separation). None is answered. — [docs/staff-questions.md](docs/staff-questions.md)

**The three main-text tables are not available as LaTeX; all source data is**
- No script in `scripts/` or `src/` emits LaTeX. `grep` for `latex|tabular|booktabs` finds nothing beyond a docstring hit in `src/canary/pomdp.py`. `results/iter5/stats.md` and `results/iter5/tables.md` are Markdown only. — repo grep; [results/iter5/stats.md](results/iter5/stats.md); [results/iter5/tables.md](results/iter5/tables.md)
- **Table 1 (tuple and key parameters):** no file holds it. Values are spread over `src/canary/models/canary.py`, `src/canary/models/observation.py`, `scripts/run_iter2.py` and `results/iter5/noise_fit.json`. The template's §2 bullets list every value (|𝒮| = 28, 17 symbols, γ = 0.995, s = 0.4628, τ = 0.0373/0.0746, prior (0.95, 0.0257, 0.0093, 0.015), rewards). It must be built by hand and checked against the code. — [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md) §2
- **Table 2 (ablation ladder):** ready as data in `results/iter5/stats_ladder.csv` (16 rows; columns main_drift, step, policy, return, share_of_attainable_gain, behind_sarsop_min_per_100, healthy_rolled_back, mild_shipped, healthy_never_shipped, minutes_to_ship, harm_min_per_100) and as Markdown in `stats.md` §0. A converter must render QMDP/FIB as "never ships", not the cap artefact "+124.96". — [results/iter5/stats.md](results/iter5/stats.md); [results/iter5/stats_ladder.csv](results/iter5/stats_ladder.csv)
- **Table 3 (real-data T1–T4):** no single source. T1 is in `real_false_alarms.csv` (1,249 lines, with block-bootstrap ratio_lo/ratio_hi) and `tables.md` §4. T2 is in `ibm_incidents_summary.csv` and `stats_ibm.csv` (cluster-bootstrap intervals). T3 is in `firefox_replay.csv`, T4 in `gitlab_false_alarms.csv`. The table is a curated synthesis (assumption | pre-registered criterion | result | meaning), so the "meaning" column is prose the student writes. Claude can fill the numeric cells. — [results/iter5/](results/iter5/); [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md) §6
- **Appendix tables** (main scenario with every baseline, sweep, wrong-model, prices, IBM full, per-symbol points) all exist as Markdown or CSV (`tables.md` §1–3, §5; `stats.md` §3–4; `distilled_tables.csv`; `stats_margins.csv`, 73 lines). — [results/iter5/tables.md](results/iter5/tables.md); [results/iter5/stats.md](results/iter5/stats.md)

**Figures: sizes for the page budget** (MediaBox read from the committed PDFs)
- `model_diagram` 7.30 × 2.59 in; `scorecard` 6.82 × 2.49; `policy_map_row` 7.81 × 2.02. All three are full-width candidates, and at the IEEE text width (~7.16 in, general knowledge, unverified) they scale by 0.98 / 1.05 / 0.92, so they stay legible. `pareto_simple` 3.38 × 2.92 and `margins_forest` 3.73 × 3.81 are single-column candidates (scale 1.04 / 0.94 at a ~3.5 in column). `value_ceiling` 4.33 × 2.42 (column scale 0.81) and `belief_traces_vs_sprt` 6.39 × 2.84 (full width 1.12). — `figures/paper/iter5/*.pdf` (repo)

**AI-disclosure facts already in the repo** (facts only; the student writes the statement)
- Of 263 commits since 11 Nov 2026, 262 carry `Co-Authored-By: Claude Opus 5.5`. — `git log` trailers (repo)
- The status-update kit names "Claude Code (Anthropic; Claude Fable 5.2 and Claude Opus 5.5)". The commit trailers name only Opus 5.5, so the student should state both models, as the kit does. — [docs/status-update-kit.md](docs/status-update-kit.md)
- No exported transcripts are stored in the repo (`docs/transcripts/` and `transcripts/` do not exist). The handover says to `/export` each session; whether the exports exist locally is unknown. — [docs/handover.md](docs/handover.md) §6–7
- Content checklist (tools, purposes per deliverable, what the student did, audit trail, Project 3 separation): template "After the body". — [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md)

**Reproducibility facts already in the repo**
- Python 3.12 via `uv`/`uv.lock`. SARSOP_jll v0.96.1, sha256-pinned, fetched by `scripts/fetch_sarsop.py`. Tiger reproduced (19.3713 / 19.3714). — [docs/handover.md](docs/handover.md) §2
- Pre-registration commit `0ecb7f8` comes before fit commit `6e212d6`. Seeds: tuning 1001, evaluation 2002, extra tuning seeds 3101/4201/5301. 200 tuning and 1,500 evaluation releases per health state. About 12 h of compute for the full rerun. The command list is in CLAUDE.md and the template. — [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md) §4 and "After the body"; [CLAUDE.md](CLAUDE.md)
- Data URLs used by the fetch scripts: grafana.wikimedia.org (query_range API), gitlab.wikimedia.org train-stats `train.db`, huggingface.co RCAEval, zenodo.org record 13305663 (online-boutique), ita.ee.lbl.gov NASA logs. The IBM, IPFS, Mozilla and GitLab-issue sources are not in those scripts; they are in `reports/data-search-*.md`. — `scripts/fetch_data.py`, `scripts/wikimedia_canary.py` (repo)

### Inferences

**Per-section gap list** (✓ ready · C = Claude can still produce · S = student only · V = verify)

| § | Ready now | Claude can still produce | Student only | Verify |
|---|---|---|---|---|
| 0 Title/abstract | Fact menu (4 moves) in template §0 | Word-count check; abstract-vs-paper consistency checklist | Title choice, abstract prose | DORA "elite ≤5%" (secondary) if used |
| 1 Intro | Worked-example numbers (300 req/window, 0.60 vs 3.31 nats); contribution topics | Term list needing one-clause definitions (canary, stage, SLO, Flagger, Argo, Kayenta…) | All prose; contribution bullets worded as claims | Google SRE "70% of outages from changes" (secondary); novelty hedge "to our knowledge" |
| 2 Formulation | Fig. 1 (`model_diagram`, needs 2 nudges); all values | **Table 1 LaTeX** (tuple + 6–8 drivers + source column); full parameter table for Appendix A; check against code | Prose, caption, every "why" clause | AFDM Alg. 19.1 p. 381, eq. 19.7, Ex. 19.9 (`docs/dm.pdf` is **not in this cloud checkout**; needs upload or a local check) |
| 3 Approach | Solver validation numbers; baseline list | Baseline table LaTeX (tool → rule → tuned params → grid) from `static_policies.py` and the template | Prose; the "why a POMDP" argument | SARSOP RSS 2008 DOI; how to cite the binary (staff Q8) |
| 4 Protocol | Fit table; seeds; metric definitions; stats methods | Fit table LaTeX; post-hoc label list | Prose | Holm/TOST/Wilson citations (from memory) |
| 5 Results | Figs. 2–5 PDFs; ladder CSV; margins CSV | **Table 2 LaTeX** from `stats_ladder.csv`; distilled points table LaTeX; figure fixes | Prose, captions, interpretation | — (numbers are committed) |
| 6 Real data | Numbers in template §6 and CSVs | **Table 3 numeric cells** from 4 CSVs | "Meaning" column, prose | Week naming C = Sep, D = Mar; slowdown convention (log difference vs ratio) |
| 7 Limitations | Threat list in template §7 | — | All prose | Google/Waze same-age baseline (host blocked) |
| 8 Related work | 12 ranked refs | **`refs.bib`** (Q2) | Prose, the distinctions | Li–Mao–Bojinov and Meta SHC now readable on arXiv (Q2) |
| 9 Conclusion | Bullet facts | — | Prose | — |
| Disclosure | Facts above | Facts checklist (tool × purpose rows, without wording) | Statement wording | Staff Q7 format |
| Repro | Facts above | Facts checklist; final `paper-freeze` hash | Wording | Repo visibility (not checkable here: GitHub GraphQL blocked) |
| Appendix | All tables as MD/CSV | Appendix table LaTeX | Any text | Staff Q6 |

**Minimal Overleaf-ready package (no prose), as a folder Claude can build:**
1. `main.tex`: `\documentclass[conference]{IEEEtran}`; packages `graphicx`, `booktabs`, `amsmath`, `xcolor`, `hyperref`, `cite` (or biblatex-ieee); the `\note{}` macro plus a **compile guard**, e.g. a `\final` switch that makes `\note` raise an error, so no placeholder reaches the PDF. Then ten `\section`s with page budgets in comments; `figure*`/`figure` environments with `\includegraphics` paths and **empty `\caption{}`** plus `\label`; `\input{tables/...}`; disclosure and reproducibility headings; `\bibliographystyle{IEEEtran}\bibliography{refs}`.
2. `figures/`: the vector PDFs (`model_diagram`, `scorecard`, `pareto_simple`, `margins_forest`, `policy_map_row`; appendix: `pareto`, `value_ceiling`, `belief_traces_vs_sprt`, `information_by_stage`).
3. `tables/`: `params.tex`, `ladder.tex`, `realdata.tex` (numbers only, empty meaning column), plus appendix tables. Ideally generated by a new `scripts/paper_tables.py` reading the CSVs, so a rerun cannot drift from the text.
4. `refs.bib` (Q2).
5. Checklists outside the PDF: numbers to cross-check, post-hoc labels, consistency list (28 states, 17 symbols, "never ships", week C/D), disclosure facts, reproducibility facts.

The IEEEtran class ships with TeX Live and Overleaf (general knowledge), so no class file needs uploading. This is unverified here because ctan.org and overleaf.com are blocked and no LaTeX is installed in this container (`pdflatex` absent; `pdfinfo` present). The page budget therefore cannot be compiled here; the student's first Overleaf compile is the real check.

**Page-budget check (estimate):** IEEE two-column holds about 2 × 9.5 ≈ 19 column-inches per page (general knowledge, unverified). The main figures at their natural scale take about model_diagram 2.5 + scorecard 2.6 + policy_map_row 1.9 (full width, so ×2 column-inches each ≈ 14.0), plus pareto_simple 3.0 and forest 3.6 (column) ≈ 20.6 column-inches; captions add about 2.5, so roughly 1.2 pages. The three tables add about 0.4 pages. Figures and tables total about 1.6 of 6 pages, which matches the template's estimate. That leaves about 4.4 pages of text, roughly 4,000–4,500 words at about 1,000 words per two-column 10 pt page (general estimate). If space is short, policy_map_row is the first figure to move to the appendix; the template already marks §5.5 "if space allows".

**Effort split:** Claude's remaining work is mechanical and fits in Tue–Wed. The student's ~4,000 words of technical prose, at 300–500 polished words per hour plus revision, is roughly 15–25 hours. That is the binding constraint for the 10 days left, Thanksgiving included.

### Gaps
- Whether references, appendix and disclosure count toward 6 pages (staff Q6/Q7): Ed not reachable, so unanswered.
- Exact IEEEtran text dimensions and AAAI's forbidden-package list: general knowledge only (CTAN and the IEEE/AAAI sites are blocked).
- Whether `/export` transcripts exist on the student's laptop: not checkable from the cloud.
- The repo's GitHub visibility (public/private): `gh` GraphQL is blocked in this session.

## Q2. Which key references can become complete BibTeX now, and which references and numbers still need verification?

### Takeaway
Of the 12 ranked references plus the algorithm and statistics citations, **9 can be cited now with metadata checked this session** against arXiv or search-indexed publisher records. Two of them carry a **trap**: the published title (and for Johari, the author list) differs from the arXiv version. These are Johari et al. (*Operations Research* adds Koomen and changes the title) and Daly et al. (the ICPE title differs from arXiv). The classic statistics and POMDP papers (Wald, Page, Holm, Schuirmann, Wilson, Lovejoy, AFDM) can be written from well-known metadata but **were not verified** this session, because DOI, Crossref, dblp and publisher hosts are blocked. The newly readable Meta SHC full text supports the "false positives dominate cost" framing with direct quotes.

### Cited Findings
**Verified this session (arXiv abstract/BibTeX pages or full text, plus search-indexed publisher records)**
- Lindon, Sanden, Shirikian, "Rapid Regression Detection in Software Deployments through Sequential Testing", *Proc. 28th ACM SIGKDD (KDD '22)*. The arXiv page gives DOI 10.1145/3534678.3539099 and journal-ref "KDD 2022". Page numbers not obtained (ACM DL blocked). — [arXiv:2205.14762](https://arxiv.org/abs/2205.14762)
- Johari, Koomen, Pekelis, Walsh, "Always Valid Inference: Continuous Monitoring of A/B Tests", *Operations Research* 70(3):1806–1821, 2022, DOI 10.1287/opre.2021.2135. **The arXiv version is titled "Always Valid Inference: Bringing Sequential Analysis to A/B Testing" and lists only Johari, Pekelis and Walsh**, so do not cite arXiv metadata for the journal paper. — [RePEc/IDEAS record](https://ideas.repec.org/a/inm/oropre/v70y2022i3p1806-1821.html); [INFORMS listing](https://pubsonline.informs.org/doi/fpi/10.1287/opre.2021.2135); [arXiv:1512.04922](https://arxiv.org/abs/1512.04922)
- Zhao, Liu, Deb, "Safely and Quickly Deploying New Features with a Staged Rollout Framework Using Sequential Test and Adaptive Experimental Design", arXiv:1905.10493 (2019, stat.AP). No journal-ref on arXiv, so cite as a preprint. — [arXiv:1905.10493](https://arxiv.org/abs/1905.10493)
- Pritchard, Nagaraju, Fiondella, "Automating Staged Rollout with Reinforcement Learning", arXiv:2204.02189 (2022, cs.SE). No journal-ref, so a preprint. — [arXiv:2204.02189](https://arxiv.org/abs/2204.02189)
- Li, Mao, Bojinov. NeurIPS 2023 title: "Balancing Risk and Reward: A Batched-Bandit Strategy for Automated Phased Release". arXiv title: "...An Automated Phased Release Strategy" (only v1, 16 May 2023). — [NeurIPS 2023 poster page (via search)](https://neurips.cc/virtual/2023/poster/72749); [arXiv:2305.09626](https://arxiv.org/abs/2305.09626)
- Li–Mao–Bojinov content, **now read in full text** (previously snippet-only). They frame phased release as "a constrained batched bandit problem that ensures that our pre-specified experimental budget is not depleted with high probability". Their "adaptive Bayesian approach" sets the maximal treatment units from the posterior and "analytically solves the ramp sizes by inverting probability bounds, eliminating the need for challenging rare-event Monte Carlo simulation". They show that a Thompson-sampling bandit's "budget spent and the aggressiveness of the ramp-up schedule depends on model tuning in a very unpredictable way". — [arXiv HTML 2305.09626v1](https://arxiv.org/html/2305.09626v1)
- KL, Korenkov, Thakore, Hegre, "Making Deployments Safe at Meta: Health Checks for Continuous Change-Safety", arXiv:2608.20513 (20 Aug 2026). Journal-ref "IEEE ISSRE 2026 Industry Track"; "6 pages, 4 figures". — [arXiv:2608.20513](https://arxiv.org/abs/2608.20513)
- Meta SHC content, **now read in full text** (previously "cite no number"):
  - "the dominant operational cost of health checks is not the regressions they catch, but the false positives they raise";
  - "noise caused alert fatigue: when checks fired frequently and most were false, engineers stopped investigating"; "every false positive paused or rolled back a deployment";
  - noise causes include thresholds "set so tight that ordinary fluctuation would breach them" and checks run "on cohorts too small for the underlying metric to have meaningful res[olution]"; some checks "should be skipped on the smallest canary slices, where statistical power is too low";
  - future work: "AI-assisted health check tuning".

  No quantitative false-alarm rate was found in the passages searched. — [arXiv HTML 2608.20513v1](https://arxiv.org/html/2608.20513v1)
- Morato, Papakonstantinou, Andriotis, Nielsen, Rigo, "Optimal Inspection and Maintenance Planning for Deteriorating Structural Components through Dynamic Bayesian Networks and Markov Decision Processes", *Structural Safety* 94 (2022) 102140, DOI 10.1016/j.strusafe.2021.102140. — [arXiv:2009.04547](https://arxiv.org/abs/2009.04547)
- Ong, Png, Hsu, Lee, "Planning under Uncertainty for Robotic Tasks with Mixed Observability", *Int. J. Robotics Research* 29(8):1053–1068, 2010, per dblp via search; an earlier RSS 2009 version is titled "POMDPs for Robotic Tasks with Mixed Observability". DOI not obtained. — [dblp record (via search)](https://dblp.uni-trier.de/rec/journals/ijrr/OngPHL10.html)
- Kurniawati, Hsu, Lee, "SARSOP: Efficient Point-Based POMDP Planning by Approximating Optimally Reachable Belief Spaces", *Robotics: Science and Systems IV*, Zurich, 2008, pp. 336–343 (from other papers' reference lists via search). RSS Test of Time Award 2021. **DOI 10.15607/RSS.2008.IV.009 not confirmed** (roboticsproceedings.org blocked). — [search summary incl. Wikipedia, Hanna Kurniawati](https://en.wikipedia.org/wiki/Hanna_Kurniawati)
- Agarwal, Schwarzer, Castro, Courville, Bellemare, "Deep Reinforcement Learning at the Edge of the Statistical Precipice", NeurIPS 2021 (Outstanding Paper Award per the arXiv comments). — [arXiv:2108.13264](https://arxiv.org/abs/2108.13264)
- Daly, Brown, Ingo, O'Leary, Bradford, ICPE 2020, DOI 10.1145/3358960.3375791. **The arXiv title is "Change Point Detection in Software Performance Testing"**; the earlier notes give the ICPE proceedings title as "The Use of Change Point Detection to Identify Software Performance Regressions in a Continuous Integration System". Use the proceedings title. — [arXiv:2003.00584](https://arxiv.org/abs/2003.00584); [ICPE 2020 PDF (earlier notes)](https://research.spec.org/icpe_proceedings/2020/proceedings/p67.pdf)
- Veeravalli & Banerjee, "Quickest Change Detection", arXiv:1210.5552 (2012). — [arXiv:1210.5552](https://arxiv.org/abs/1210.5552)
- Krishnamurthy, "Structural Results for Partially Observed Markov Decision Processes", arXiv:1512.03873 (2015, math.OC). This is a free tutorial that can stand in for the book's structural chapters. — [arXiv:1512.03873](https://arxiv.org/abs/1512.03873)
- Pham, Zhang, Ha, Salim, Zhang, "RCAEval: A Benchmark for Root Cause Analysis of Microservice Systems with Telemetry Data", arXiv:2412.17015. The peer-reviewed venue was not shown on arXiv. — [arXiv:2412.17015](https://arxiv.org/abs/2412.17015)

**Not verified this session (metadata from general knowledge; hosts blocked)**
- Kochenderfer, Wheeler, Wray, *Algorithms for Decision Making*, MIT Press, 2022. Page and equation numbers (Alg. 19.1 p. 381, eq. 19.7, Ex. 19.9, eq. 14.4) still need checking against `docs/dm.pdf`, **which is not present in this cloud checkout**. — [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md) (verify list)
- Wald 1945 (*Ann. Math. Statist.* 16(2)); Page 1954 "Continuous Inspection Schemes" (*Biometrika* 41); Holm 1979 (*Scand. J. Statist.* 6(2)); Schuirmann 1987 (TOST, *J. Pharmacokinet. Biopharm.* 15(6)); Wilson 1927 (*JASA* 22); Lovejoy 1987 (*Operations Research* 35(5)); Krishnamurthy 2016 book (CUP; 2nd ed. 2025). Volumes and pages are from memory and must be checked.
- Davidovič & Beyer, "Canary Analysis Service", *ACM Queue* 2018; Google SRE Workbook chapters ("Canarying Releases", "Alerting on SLOs"); Flagger, Argo Rollouts, AWS CodeDeploy and Kayenta docs. URLs are in the earlier notes; their pages were not re-fetched (sre.google blocked). — [research_notes/Improving the canary POMDP paper/related_work_and_novelty.md](research_notes/Improving%20the%20canary%20POMDP%20paper/related_work_and_novelty.md)

**Numbers and claims still on the "verify before citing" lists** (unchanged by this session unless noted)
- AA228 spec and rubric wording: 11 Nov copy; aa228.stanford.edu is still blocked (403 confirmed today). — [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md)
- Google SRE "~70% of outages are due to changes"; Workbook 37%/31% split; DORA "elite ≤5%"; Uptime 45–50%: secondary sources, hosts blocked. — [reports/Improving the canary POMDP paper.md](reports/Improving%20the%20canary%20POMDP%20paper.md)
- FBDetect "99.7% false positive rate": snippet only (dl.acm.org blocked).
- Krishnamurthy's structural results and Lovejoy 1987: summaries only. The arXiv tutorial (1512.03873) is now reachable and could be read to verify them; not done this session.
- Google/Waze same-age baseline, Gandalf "stop innocent rollouts", Google "50 time-series points": blocked hosts.
- Rougier et al. and Mensh & Kording rule wording: secondary (writing advice only, not needed in the paper).
- **Resolved today:** Li–Mao–Bojinov's mechanism and Meta SHC's qualitative claims (quotes above). Still unresolved: any SHC or Li *numbers*.

### Inferences
- **A `refs.bib` can be written today.** About 14 entries are trustworthy: the verified ones above, with the published (not arXiv) title and authors for Johari and Daly, and NeurIPS 2023 for Li et al. About 10 more are marked `% UNVERIFIED: check DOI/pages`. Before the paper is final, someone with an unblocked browser (the student on a laptop, or a session with `doi.org`/`api.crossref.org` allowed) should resolve the unverified DOIs.
- **Hosts to allow in the cloud environment** to close the verification list in one pass: `api.crossref.org` (DOIs and pages for every journal entry), `dblp.org`, `www.roboticsproceedings.org` (SARSOP DOI), `aa228.stanford.edu` (rubric), `sre.google`. This is a cheap, concrete need, but per the environment rules it should only be proposed if the student wants Claude to do the verification rather than check by hand.
- The newly readable Meta SHC passages give the paper a peer-reviewed (ISSRE 2026), 2026 source for the claim that false alarms and small-cohort statistical power are the practical pain. That is precisely what SARSOP improves in simulation: 0.0–0.1% wrong rollbacks vs up to 18% for the Kayenta default.

Draft BibTeX (citations are data, not prose; fields marked UNVERIFIED must be checked):

```bibtex
@inproceedings{lindon2022rapid,
  author    = {Lindon, Michael and Sanden, Chris and Shirikian, Vach{\'e}},
  title     = {Rapid Regression Detection in Software Deployments through Sequential Testing},
  booktitle = {Proc. 28th ACM SIGKDD Conf. Knowledge Discovery and Data Mining (KDD '22)},
  year      = {2022},
  doi       = {10.1145/3534678.3539099},
  note      = {arXiv:2205.14762}  % pages UNVERIFIED (ACM DL blocked)
}
@article{johari2022always,
  author  = {Johari, Ramesh and Koomen, Pete and Pekelis, Leonid and Walsh, David},
  title   = {Always Valid Inference: Continuous Monitoring of {A/B} Tests},
  journal = {Operations Research}, volume = {70}, number = {3}, pages = {1806--1821},
  year    = {2022}, doi = {10.1287/opre.2021.2135}
}
@misc{zhao2019staged,
  author = {Zhao, Zhenyu and Liu, Mandie and Deb, Anirban},
  title  = {Safely and Quickly Deploying New Features with a Staged Rollout Framework Using Sequential Test and Adaptive Experimental Design},
  year   = {2019}, eprint = {1905.10493}, archivePrefix = {arXiv}, primaryClass = {stat.AP}
}
@misc{pritchard2022staged,
  author = {Pritchard, Shadow and Nagaraju, Vidhyashree and Fiondella, Lance},
  title  = {Automating Staged Rollout with Reinforcement Learning},
  year   = {2022}, eprint = {2204.02189}, archivePrefix = {arXiv}, primaryClass = {cs.SE}
}
@inproceedings{li2023balancing,
  author    = {Li, Yufan and Mao, Jialiang and Bojinov, Iavor},
  title     = {Balancing Risk and Reward: A Batched-Bandit Strategy for Automated Phased Release},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  year      = {2023}  % volume 36 and pages UNVERIFIED; arXiv:2305.09626 has a different title
}
@inproceedings{kl2026shc,
  author    = {KL, Prakash and Korenkov, Anton and Thakore, Uttam and Hegre, Christopher},
  title     = {Making Deployments Safe at {Meta}: Health Checks for Continuous Change-Safety},
  booktitle = {Proc. IEEE Int. Symp. Software Reliability Engineering (ISSRE), Industry Track},
  year      = {2026}, note = {arXiv:2608.20513}  % pages/DOI UNVERIFIED
}
@article{morato2022inspection,
  author  = {Morato, P. G. and Papakonstantinou, K. G. and Andriotis, C. P. and Nielsen, J. S. and Rigo, P.},
  title   = {Optimal Inspection and Maintenance Planning for Deteriorating Structural Components through Dynamic {B}ayesian Networks and {M}arkov Decision Processes},
  journal = {Structural Safety}, volume = {94}, pages = {102140}, year = {2022},
  doi     = {10.1016/j.strusafe.2021.102140}
}
@inproceedings{kurniawati2008sarsop,
  author    = {Kurniawati, Hanna and Hsu, David and Lee, Wee Sun},
  title     = {{SARSOP}: Efficient Point-Based {POMDP} Planning by Approximating Optimally Reachable Belief Spaces},
  booktitle = {Robotics: Science and Systems IV}, address = {Zurich, Switzerland},
  pages     = {336--343}, year = {2008}  % DOI 10.15607/RSS.2008.IV.009 UNVERIFIED
}
@article{ong2010momdp,
  author  = {Ong, Sylvie C. W. and Png, Shao Wei and Hsu, David and Lee, Wee Sun},
  title   = {Planning under Uncertainty for Robotic Tasks with Mixed Observability},
  journal = {Int. J. Robotics Research}, volume = {29}, number = {8}, pages = {1053--1068},
  year    = {2010}  % DOI UNVERIFIED
}
@inproceedings{agarwal2021precipice,
  author    = {Agarwal, Rishabh and Schwarzer, Max and Castro, Pablo Samuel and Courville, Aaron and Bellemare, Marc G.},
  title     = {Deep Reinforcement Learning at the Edge of the Statistical Precipice},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)}, year = {2021}
}
@inproceedings{daly2020changepoint,
  author    = {Daly, David and Brown, William and Ingo, Henrik and O'Leary, Jim and Bradford, David},
  title     = {The Use of Change Point Detection to Identify Software Performance Regressions in a Continuous Integration System},
  booktitle = {Proc. ACM/SPEC Int. Conf. Performance Engineering (ICPE)},
  year      = {2020}, doi = {10.1145/3358960.3375791}  % pages UNVERIFIED
}
@misc{veeravalli2012qcd,
  author = {Veeravalli, Venugopal V. and Banerjee, Taposh},
  title  = {Quickest Change Detection}, year = {2012},
  eprint = {1210.5552}, archivePrefix = {arXiv}  % published book-chapter version UNVERIFIED
}
@misc{krishnamurthy2015structural,
  author = {Krishnamurthy, Vikram},
  title  = {Structural Results for Partially Observed {M}arkov Decision Processes},
  year   = {2015}, eprint = {1512.03873}, archivePrefix = {arXiv}
}
@misc{pham2025rcaeval,
  author = {Pham, Luan and Zhang, Hongyu and Ha, Huong and Salim, Flora and Zhang, Xiuzhen},
  title  = {{RCAEval}: A Benchmark for Root Cause Analysis of Microservice Systems with Telemetry Data},
  year   = {2025}, eprint = {2412.17015}, archivePrefix = {arXiv}  % venue UNVERIFIED
}
% UNVERIFIED (from memory; check volume/pages/DOI): kochenderfer2022afdm (MIT Press 2022),
% wald1945sprt, page1954cusum, holm1979, schuirmann1987tost, wilson1927, lovejoy1987,
% krishnamurthy2016book (CUP), davidovic2018cas (ACM Queue), beyer2018workbook (O'Reilly),
% @misc tool docs: Flagger, Argo Rollouts, AWS CodeDeploy, Kayenta/Spinnaker (URL + access date),
% @misc software: SARSOP_jll v0.96.1 + APPL; @misc data: Wikimedia Grafana, IBM, IPFS, Mozilla, GitLab, Zenodo, NASA.
```

### Gaps
- Pages and DOIs for KDD '22, NeurIPS 2023, ISSRE 2026, ICPE 2020, IJRR 2010 and RSS 2008: publisher and DOI hosts blocked.
- No numbers from Meta SHC or Li et al. were checked beyond the qualitative quotes; the full texts are now readable but were only keyword-searched.
- AFDM page and equation numbers cannot be checked here (`docs/dm.pdf` is absent from the cloud checkout).
- The citations for the datasets the fetch scripts do not name (IBM incidents, IPFS, Mozilla crash counts, GitLab issues) must be assembled from `reports/data-search-*.md`; not done here.

## Q3. Which figures still have visible problems after the 18 Nov fixes?

### Takeaway
No commit has touched the figures since the 18 Nov fix (`9159847`), so every remaining defect the template lists still stands. Viewing the seven main-text candidates today confirmed them, and two minor new ones turned up: in `value_ceiling`, the dashed 100% line runs through the legend's "drift 0.0746 (noisy)" text; in `pareto_simple`, the Kayenta annotation appears to sit on a frontier segment. None changes a number. About six are plotting nudges Claude can make in `scripts/make_figures.py` in under a day. The rest are caption duties for the student.

### Cited Findings
Viewed today from `figures/paper/iter5/*.png` (repo):
- **model_diagram:**
  - "100%: shipped" touches its box's left edge: **still present**;
  - the "action" label floats mid-figure, away from the curved arrow from the policy box to the 50% stage: **still present**;
  - that arrow also crosses the orange rollback rail;
  - wide aspect 7.30 × 2.59 in, so it needs `figure*`.
- **scorecard:**
  - the row label reads "best tool default: B1 flagger" in lower case: **still present**;
  - the minutes panel has no intervals by design; in the "mild shipped" and harm panels the intervals are hidden behind the markers;
  - the 0.0746 "best default" is B1, not CodeDeploy (+7.34 vs +7.51), which is a caption duty.
- **value_ceiling:**
  - the percentage labels at the bar ends overlap the error-bar caps (e.g. "95%", "94%"): **still present**;
  - the dashed 100% line runs through "100% = an oracle told about every visible bug" and through the legend entry "drift 0.0746 (noisy)": **the legend overlap is new to the list**;
  - the B1 bar reads 23% at 0.0746.
- **margins_forest:**
  - the legend sits on top of the "one knob changed" points between x ≈ 1.2 and 2.0, and its "drift sweep point" marker overlaps a data point: **still present**;
  - the hollow square (post-hoc world, at −0.61 in the wrong-model band) has no legend entry: **still present**;
  - the heading "67 of 72 margins favour SARSOP, 5 ties, no losses" does not say that 2 post-hoc worlds and 2 CUSUM margins are included.
- **pareto_simple:**
  - the "harm from silent bugs alone (no monitor sees them)" label crosses the frontier step line at about 33 min: **still present**;
  - the "Kayenta score default … 18% of healthy releases" annotation appears to overlap a frontier segment at y ≈ 3.55 (minor, new);
  - drift 0.0373 only, which is a caption duty.
- **policy_map_row:**
  - shipping from 50% (only below P(mild) ≈ 0.33%) is invisible, so the healthy corner reads "hold";
  - the 10% stage shows a large hold region, which conflicts with the "never holds at 10%" wording unless qualified "on reached beliefs";
  - both are caption or text duties; the plot itself is clean.
- **belief_traces_vs_sprt:**
  - the titles report medians of 20 releases ("25 min (SARSOP), 30 min (tuned SPRT)"; mild bug: 25 vs 35), not the tables' means over 1,500 (26 vs 33);
  - no drift is stated;
  - both are caption duties.
- Not re-viewed today (appendix or retired), so the issues are carried over from the template: `real_false_alarms` (replace with Table 3), `pareto` (legend entry "SARSOP plus a blind coin-flip rollback" not visibly drawn), `information_by_stage` (bits of mutual information vs the KL-retention numbers quoted in the text). — [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md) "Four figures are fixed; eleven smaller defects remain"
- All generated figures carry Claude-written in-figure titles and annotations. The student must either move that text into their own captions or name it in the AI disclosure; the course rules do not settle this either way (staff Q7). — [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md)

### Inferences
- **Claude plotting fixes (no number changes; one commit, before the 29 Nov figure rerun):**
  1. model_diagram: pad the "100%: shipped" box and move "action" next to its arrow;
  2. scorecard: capitalise "Flagger";
  3. value_ceiling: offset the bar labels and move the legend clear of the 100% line (or demote the figure to the appendix, since Table 2 duplicates it);
  4. margins_forest: put the legend outside the axes, add a square "post hoc" entry, and optionally add "(incl. 2 post-hoc, 2 CUSUM)" to the heading;
  5. pareto_simple: nudge the silent-floor and Kayenta labels;
  6. pareto: drop the undrawn legend entry.
- Stripping the in-figure titles (scorecard panel titles excepted, since they work as axis labels) would shrink the "Claude wrote figure text" disclosure problem. If the student wants that, it should be decided before the 29 Nov rerun.
- **Caption duties for the student** (keywords already in the template): best default at 0.0746; median of 20 vs mean of 1,500; drift stated; "on reached beliefs"; the D50 accounting caveat on the Pareto figure.

### Gaps
- Legibility at print scale was not checked (no LaTeX here). In-figure font sizes after scaling (0.92–1.05 for the main figures) look adequate but need an Overleaf compile to confirm.
- `real_false_alarms`, `pareto` and `information_by_stage` were not re-viewed today.

## Q4. A realistic day-by-day schedule from Tue 24 Nov to Fri 4 Dec

### Takeaway
The student's prose (an estimated 15–25 hours) is the critical path, and Thanksgiving removes roughly one day. So Claude should finish all packaging on Tue–Wed. The student should start with the fact-dense sections (§2–§6) on Wed. Freeze tasks happen Sun 29 Nov. The abstract and intro are written last (Mon 30). A complete draft is due by Wed 2 Dec, leaving Thu 3 for polish and Fri 4 morning for submission, well before 5pm Pacific.

### Cited Findings
- Fixed dates:
  - experiments stop Fri 27 Nov;
  - review, `paper-freeze` tag and figure rerun by Sun 29 Nov (D57; supersedes D54's 30 Nov);
  - merging into `master` needs the user's OK;
  - paper due Fri 4 Dec, 5pm Pacific, with a 72-hour penalty-free grace and then zero;
  - peer reviews due Fri 11 Dec. — [docs/decisions.md](docs/decisions.md) D57; [CLAUDE.md](CLAUDE.md)
- Freeze steps not started: `/code-review`, tag `paper-freeze`, final figures run, merge with the user's OK, `/export`. — [docs/handover.md](docs/handover.md) §4 step 5, §5 step 7
- Open lead needing the user's OK: the MongoDB CI change-point dataset (Zenodo 5138516, a 3.07 GB archive). This would be a new experiment after the 27 Nov cutoff in practice, and it exceeds this session's 100 MB download limit. — [docs/handover.md](docs/handover.md) §5
- Template order: related work goes late (§8); the abstract is checked against the paper ("Does the abstract describe the paper?"). — [reports/Canary POMDP paper template.md](reports/Canary%20POMDP%20paper%20template.md)

### Inferences
Proposed schedule (S = student, C = Claude; hours are estimates):

| Day | Student (S) | Claude (C) |
|---|---|---|
| **Tue 24** | 1–2 h: read `docs/handover.md` and the template report; check Ed for staff Q6–Q9 and any format change; decide IEEE vs AAAI (record as a decision); decide whether in-figure text is stripped or disclosed; say yes/no to the MongoDB lead (recommend no) | Build the Overleaf package: `main.tex` skeleton with `\note{}` keywords and compile guard; `refs.bib` (Q2); a table generator for Tables 1–3 plus appendix tables; disclosure and reproducibility fact checklists |
| **Wed 25** | 3–4 h: first Overleaf compile; write §2 Formulation and §3 Approach (the most fact-dense; Table 1 carries much of it) | The 6 figure fixes (Q3) in `make_figures.py`; re-view each figure; check the Table 1 values against the code; AFDM page/equation check if `dm.pdf` is uploaded |
| **Thu 26 (Thanksgiving)** | Off, or optionally 1–2 h on §4 Protocol | Nothing that needs the user |
| **Fri 27** (last experiment day) | 3–4 h: §5 Results (5.1–5.4) | `/code-review` of `iter-4` (fix-only, no new experiments) |
| **Sat 28** | 3 h: §6 Real data (Table 3's meaning column) and §7 Limitations | Final `make_figures.py` and table regeneration from the frozen results; page-budget measurement on the student's compile |
| **Sun 29 (freeze)** | 2 h: §8 Related work and §9 Conclusion; approve the merge to `master` | Tag `paper-freeze`; merge with OK; remind the student to `/export` transcripts; record the freeze hash for the reproducibility statement |
| **Mon 30** | 2–3 h: Abstract and §1 Introduction (last, so they match the results); contribution bullets with forward references | Critique only: rubric check of the draft (10 criteria), undefined terms, internal labels (D-numbers, "B6", "iter5") left in the text |
| **Tue 1 Dec** | 2–3 h: revise from the critique; write captions | Number audit: every number in the PDF vs `results/iter5/*`; consistency list (28 states, 17 symbols, "never ships", week C = Sep, D = Mar, slowdown convention); post-hoc labels present |
| **Wed 2** | 2 h: AI disclosure, reproducibility statement, appendix decisions; **complete draft** | Reference audit (every `\cite` resolves, no UNVERIFIED left); page count with and without references and appendix |
| **Thu 3** | 1–2 h: final read-aloud polish; switch the compile guard to final | Last check that no `\note` survives, all figures are vector, fonts are embedded (if a PDF is provided) |
| **Fri 4** | Submit by midday Pacific; tag pages on Gradescope if asked (unknown, ~5 min) | — |

- The student total is about 22–30 h over 10 days. That is feasible but tight if Thanksgiving travel takes Wed–Fri; the fallback is to shift §5 to Sat and use the 72-hour grace only as a true emergency.
- If Ed says references and the appendix count toward the 6 pages, cut first `policy_map_row` and the points table (§5.5), then shorten §6 to Table 3 plus a few lines. The page-budget estimate (Q1) leaves no slack for a 6-page cap that includes references.

### Gaps
- The student's real availability over Thanksgiving is unknown; the schedule assumes about 3 h on most days.
- Whether Gradescope requires page tagging, and whether any format or deadline changed since 11 Nov: Ed and Gradescope are not reachable from this session.
