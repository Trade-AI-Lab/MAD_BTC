---
name: report-detailed
description: Write the long, detailed version of a research report (study-by-study record with protocol, pre-registered criteria, doubts, errors and decisions) on top of the short /report format, from the same macros and figures. Use when the owner wants "the long version with the details and the questioning", the complexity of the 2026-10-25 MAD_BTC report, or asks for both a short and a detailed PDF. Needs the /report skill (herc_llm/.claude/skills/report) for the short part; read it first.
---

# /report-detailed — short report + detailed record, one source

Why: the short /report format (one question per section, <= 10 pages of body) answers "what holds?" but drops the path: why each test was run, what was feared, what was pre-registered, what went wrong. The 2026-10-25 MAD_BTC report (52 pages) has that path and the owner values it. Keep both, without writing numbers twice.

## Principle: one source, two layers

One folder `report/<date>/`, one numbers script, one macros file, one `.tex` with a switch:

```latex
\newif\ifdetailed \detailedtrue   % \detailedfalse for the short PDF
...
\ifdetailed \input{part_detailed} \fi
```
Build two PDFs: `mad_btc_report.pdf` (short, `\detailedfalse`) and `mad_btc_report_detailed.pdf` (`\detailedtrue`), e.g. with `latexmk -pdf -jobname=... "\def\detailedtrue{}..."` or two thin wrapper files that set the switch and `\input` the body. Layer 1 follows /report unchanged (body <= 10 pages, `resume`, `modeemploi`, `idee` -> figure -> `analyse`, `retenir`). Layer 2 is added after the conclusion and before the appendix.

Rules shared by both layers:
- No number typed in the `.tex`: every figure comes from `build_report.py` macros (`\newcommand` per number), tables from `tables/*.tex` fragments written by the script. A number in layer 2 that is not in the macros file is a defect.
- Old report text is raw material: port its prose and tables, replace each hard-coded number by a macro (grep the number in `results/`), and drop anything the results files no longer support.
- Same colour code, same boxes (`cours.sty`), net beside gross, measured vs estimated stated, control at the same risk.

## Layer 2: "Detailed record" (one section per study, in the order the studies were run)

Each study section has the same eight parts, as `\paragraph{}` or a small `description` list, so the reader can skim:
1. **Question and why now** — what result or doubt triggered it (quote the owner's request in plain words, with the date).
2. **Data and protocol** — universe, period, features, costs, cut-offs, seeds; one line of "what was NOT used" (leakage guard).
3. **Pre-registered criteria** — copied from the script header, with the threshold; say if a criterion was written after seeing data (then label the result a hypothesis).
4. **Results** — main table (macros), the figure of layer 1 if any, plus per-year / per-coin / per-seed tables where the old report had them.
5. **Doubts** — what could make the result an artefact (survivorship, overlap of trades, trial count, bull-heavy sample, correlated weeks); which control answered each doubt and its number.
6. **What we got wrong** — errors found on the way (inflated DSR, wrong group, leakage fixed), each with before/after number.
7. **Decision** — kept / dropped / frozen / watch-only, and the file or freeze it created.
8. **Open** — what this test cannot tell and what would.

Fixed chapters at the end of layer 2 (from the old report, rewritten with macros): data and conventions; the metrics (with formulas and a hand-checked example); synthesis table of everything tested; "Tested, with no curve in the table"; techniques to retain and to drop; per-asset and year-by-year tables; the five freezes one by one with their verdict rule; "What we got wrong and caveats" (global list); "Should the strategy be kept?" (watch-only, stop rule, small amount that can be lost); "What could still be studied"; "How to reproduce" (table: script, input, output, runtime).

## Procedure

1. Read `/report` (SKILL.md, `cours.sty`, `template.tex`) and the latest short report of the project.
2. List the studies from `RESEARCH_LOG.md` (one `###` entry = one candidate section); for each, locate its script header (pre-registered criteria) and its `results/*.json`.
3. Extend `build_report.py` with the macros and fragment tables layer 2 needs. Never edit result files or frozen scripts.
4. Write `part_detailed.tex` (study sections as above) and gate it with `\ifdetailed`.
5. Build both PDFs twice; `grep -c '^!'` = 0, no undefined reference, no overfull > 1 pt. Render pages (`pdftoppm -r 55`) and read them; fix float gaps with `[H]`, `\FloatBarrier`, `\needspace`.
6. Reread by a fresh Haiku agent (short and detailed versions separately: list sentences to simplify, non-shared words; apply without changing numbers/labels/citations), then comprehension test on `resume` + conclusion only.
7. Add a log entry; commit `.tex`, macros, script, tables, figures, `cours.sty`, both PDFs (not build files); never push unless told.
8. Hand-over message starts with one line naming the audience; give both PDF paths and page counts, unchecked references, warnings left.

## Length and style

No page limit for layer 2 (the old report had 52 pages in all); the short layer keeps its 10-page body. Prefer tables and per-study boxes to long prose. Every doubt is paired with the control that answered it; every claim of "no information" gives the p-value and the threshold. Wording stays plain and cognate-friendly (the owner is French; avoid idioms and phrasal verbs).
