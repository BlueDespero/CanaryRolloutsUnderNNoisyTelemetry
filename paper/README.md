# Paper

**Final paper:** `main.pdf` (6 pages, IEEE two-column), built from `main.tex`, `refs.bib`,
`tables/` and `figures/`. This is the version submitted on 7 Dec 2026 for Stanford
AA228/CS238 (Decision Making Under Uncertainty), Autumn 2026. Licence: CC BY 4.0
(`LICENSE` in this directory); the code in the rest of the repository is MIT.

The prose is the author's own (course rule); tables and figures were generated from
the committed results by `scripts/paper_tables.py` and `scripts/make_figures.py`
(calibration `iter5r`). The AI use is disclosed at the end of the paper.

To build: any TeX Live with the IEEEtran class, `pdflatex main && bibtex main &&
pdflatex main && pdflatex main`. `main.tex` loads `placeins`, which nothing uses; drop
that line if your installation lacks it.

**Pre-submission notes** (kept as the planning record, not part of the paper):
- `SECTION-PLAN.md`: the section plan used while writing.
- `CLAIMS.md`: what each result supports.
- `NUMBERS.md`: where each number comes from.
- `AI-DISCLOSURE-FACTS.md`: facts behind the AI-use disclosure.
- `REPRODUCE.md`: how to rerun the experiments.
