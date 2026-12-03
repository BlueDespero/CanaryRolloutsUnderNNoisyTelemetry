# AI-use disclosure: the facts (D75 P8)

This page lists facts for the student's own disclosure paragraph, which the syllabus requires at the end of the paper. It is not that paragraph: under course rule D7 the student writes it. Counts are from `git log` on branch `iter-4` as of 27 Nov 2026; recount at the freeze.

## Tools and what each did

| Tool | Used for | Evidence |
|---|---|---|
| Claude Opus 5.5 (Claude Code, cloud and local sessions) | Research notes and plans, code and tests, running the experiments, figures (including their in-figure text), tables, bibliography checks, critique of drafts against the rubric | 539 of 540 commits carry its `Co-Authored-By` line (the exception is the repository's initial commit); 448 carry a `Claude-Session` link |
| A Sonnet-class Claude model (subagents started by the main sessions) | Literature and data-source searches, related-work checks, research-note drafts, and (27 Nov) role-played undergraduate and PhD readers that tested the figures | Agent calls in the session transcripts, started with the Sonnet model setting |
| Gemini (run by the student) | Three rounds of public-data searching, 26 Nov | Its reports are reviewed in `reports/data-search-2026-11-26-gemini-*.md`; the briefs and prompt are `reports/gemini-search-brief-{2,3}.md` and `reports/gemini-prompt-3.md` |

D59 also named Claude Fable 5.2. No commit or transcript in this repository shows it, so D75 drops it unless the student used it elsewhere.

## What the student wrote

- Every sentence of the paper, captions included, and the disclosure paragraph (course rule D7). The skeleton `paper/main.tex` holds keywords only.
- The project decisions: each user decision is recorded with its date in `docs/decisions.md` (D1-D87).

## How the paper was written (2-4 Dec)

- The student wrote each section in Overleaf, in a separate repository (`BlueDespero/pomdp-canary-paper`, D80), section by section.
- Claude supplied, per section, a "section pack" of facts, sources, plain explanations and pitfalls (`notes/packs/` in the paper repository), and reviewed each draft with comments of the form "you wrote / the issue / what is true", without writing replacement sentences (CLAUDE.md, 2 Dec).
- Claude fixed formatting directly in `main.tex` (LaTeX markup, math notation, dashes), moved the reward table to `tables/reward.tex`, and supplied equations and tables as LaTeX on request (the reward table, the objective). Commits by "Claude" in the paper repository show each such change.
- The student's questions changed the analysis: their question about the rules' inputs led to D81 (rules on SARSOP's symbols and raw numbers) and the new headline (D84); their worry about the real-data verdict led to D82, D83 and D86; their approval of proposed checks led to D87 (the speed headline in wrong-model worlds).

## What the AI produced and the student reviewed

- All code under `src/` and `scripts/`, and the tests.
- All results under `results/`, with every figure and generated table.
- `paper/refs.bib`, whose entries were checked against Crossref and arXiv on 26 Nov 2026.

## Audit trail

- **Commit credit lines:** `Co-Authored-By: Claude Opus 5.5` and `Claude-Session: <link>`.
- **Transcripts:** export them with `/export` before the freeze (Mon 30 Nov). Local transcripts expire after 30 days unless `cleanupPeriodDays` is raised.
- **Decisions and plans:** `docs/decisions.md`, `docs/plans/`. The pre-registrations were committed before their runs, and their commit hashes are in `docs/analysis-registry.md`.

## Course-specific points to state

- Project 3 needed hand-typed code. Claude produced no code for it (a standing rule in `CLAUDE.md`). The student confirms the separation in their own words.
- The syllabus asks for the disclosure at the end of the paper. Whether it counts toward the 6 pages is staff question 6.
