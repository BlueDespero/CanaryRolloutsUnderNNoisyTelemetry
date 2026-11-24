# Paper package (D59)

Upload this folder to Overleaf as a new project. `main.tex` is a skeleton only: headings, page budgets, keyword placeholders (`\note{...}`, shown in red) and figure and table environments. The prose, captions included, is yours (course rule, D7). Before submitting, set `\finaltrue`: the build then fails on any `\note` left in.

- `tables/*.tex` and `figures/*.pdf` are generated: `CANARY_CALIBRATION=iter5r uv run python scripts/paper_tables.py` (after `scripts/make_figures.py`). Don't edit them by hand; regenerate.
- `refs.bib`: entries marked UNVERIFIED, and the standard references marked "from memory", need a check against the publisher before submission.
- The section plan with the numbers for each section: `reports/Canary POMDP paper template.md`.
- Until the iter5r rerun finishes (D58), tables and figures here come from the pre-registered iter5 results.
