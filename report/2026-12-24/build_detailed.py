"""Assemble Part II of the detailed report from the three chapters, lint it, write the AI twin.
Run from the repo root:  .venv/bin/python report/2026-12-24/build_detailed.py
Reads  studies_{A,B,C,D}.json, part_{A,B,C,D}.tex, mad_btc_macros.tex, detail_{A,B,C,D}_macros.tex
Writes part_verdicts.tex (verdict table), mad_btc_report_detailed.md (twin for AI readers), lint report on stdout.
Exit code 1 if a blocking lint rule fails."""
import json, re, subprocess, sys, pathlib
D = pathlib.Path(__file__).parent
ROOT = D.parent.parent
studies = []
for c in "ABCD":
    studies += json.load(open(D / f"studies_{c}.json"))

def esc(t): return t.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")

# 1. verdict table
rows = []
for s in studies:
    rows.append(f"\\ref{{st:{s['id']}}} & {esc(s['title'])} & {esc(s['verdict'])} & {esc(s['verdict_line'])} \\\\")
tab = ("\\subsection*{Verdict table of all studies}\n\\small\\renewcommand{\\arraystretch}{1.1}\n"
       "\\begin{longtable}{@{}p{1.1cm}p{4.3cm}p{2.1cm}p{6.6cm}@{}}\\toprule\nId & Study & Verdict & In one line \\\\\\midrule\\endhead\n"
       + "\n".join(rows) + "\n\\bottomrule\\end{longtable}\\normalsize\n")
# \ref prints a number; show the id text instead
tab = re.sub(r"\\ref\{st:([^}]+)\}", lambda m: "\\hyperref[st:%s]{%s}" % (m.group(1), m.group(1).split('-')[0]), tab)
(D / "part_verdicts.tex").write_text(tab)

# 2. lint
errs = []; warns = []
macros = {}
for f in ["mad_btc_macros.tex"] + [f"detail_{c}_macros.tex" for c in "ABCD"]:
    for m in re.finditer(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}\s*(?:%.*)?$", (D / f).read_text(), re.M):
        macros[m.group(1)] = m.group(2)
prose = ""
for c in "ABCD":
    t = (D / f"part_{c}.tex").read_text()
    t = re.sub(r"(?<!\\)%.*", "", t)
    prose += t
used = set(re.findall(r"\\([A-Za-z]+)", prose + (D / "mad_btc_report.tex").read_text() + (D / "part_verdicts.tex").read_text()))
for c in "ABCD":
    for m in re.finditer(r"\\newcommand\{\\(d%s[A-Za-z]+)\}" % c.lower(), (D / f"detail_{c}_macros.tex").read_text()):
        if m.group(1) not in used: warns.append(f"macro defined, never used: {m.group(1)}")
strip = re.sub(r"\\(includegraphics|label|ref|hyperref|input|rows|texttt|code|resizebox|cite|begin|end)(\[[^\]]*\])?(\{[^}]*\})+", " ", prose)
strip = re.sub(r"\$[^$]*\$", " ", strip)
strip = re.sub(r"\\[A-Za-z]+\{\}", " ", strip)
strip = re.sub(r"\\[A-Za-z]+", " ", strip)
for ln, line in enumerate(strip.splitlines(), 1):
    for m in re.finditer(r"\d+[.,]\d+|\d\s*(\\,)?\s*\\?%|\bp\s*[=<]\s*\d", line):
        warns.append(f"typed number in prose (formula or column spec: check) (stripped line {ln}): ...{line[max(0,m.start()-30):m.end()+20].strip()}...")
for m in re.finditer(r"\\ref\{(st:[^}]+)\}", prose):
    if m.group(1)[3:] not in {s['id'] for s in studies}: errs.append(f"unknown study ref {m.group(1)}")
for s in studies:
    for f in s.get("result_files", []):
        if "not versioned" not in f and not (ROOT / "src/meta_labeling/results" / f).exists() and not (ROOT / f).exists():
            errs.append(f"{s['id']}: result file missing: {f}")
    if f"\\label{{st:{s['id']}}}" not in prose: errs.append(f"{s['id']}: no \\label in part files")
    if s["verdict"] == "no information" and not s.get("criteria"): errs.append(f"{s['id']}: 'no information' without criteria")
log = (ROOT / "RESEARCH_LOG.md").read_text()
print(f"{len(studies)} studies, {len(macros)} macros, {len(errs)} blocking, {len(warns)} warnings (unused macros, numbers inside formulas)")
for e in errs: print("LINT", e)


# 3. AI twin: expand macros, pandoc to GitHub markdown
def expand(t):
    for _ in range(3):
        t = re.sub(r"\\([A-Za-z]+)\{\}", lambda m: macros.get(m.group(1), m.group(0)), t)
        t = re.sub(r"\\([A-Za-z]+)(?![A-Za-z{])\s?", lambda m: macros.get(m.group(1), m.group(0)) if m.group(1) in macros else m.group(0), t)
    return t
body = expand(prose)
def inline(m):
    f = D / m.group(2)
    if not f.suffix: f = f.with_suffix(".tex")
    return f.read_text() if f.exists() else ""
body = re.sub(r"\\(rows|input)\{([^}]*)\}", inline, body)
body = re.sub(r"\\resizebox\{[^}]*\}\{[^}]*\}\{", "{", body)
tmp = D / "_twin.tex"
tmp.write_text("\\documentclass{article}\\usepackage{booktabs}\\newcommand{\\verdictcard}[3]{\\par\\textbf{Verdict card.} Question: #1 Verdict: #2 Decision: #3\\par}\\newcommand{\\emp}[1]{\\emph{#1}}\\begin{document}\n" + body + "\n\\end{document}")
res = subprocess.run(["pandoc", "-f", "latex", "-t", "gfm", "--wrap=none", str(tmp)], capture_output=True, text=True)
tmp.unlink()
head = ("# MAD_BTC detailed record (AI twin of mad_btc_report_detailed.pdf)\n\n"
        "Data cutoff 2026-12-24. One block per study, stable ids. Numbers are the values of the macros of the PDF. "
        "Source of truth: `report/2026-12-24/build_report.py` and `build_detail_{A,B,C,D}.py`; `studies_*.json` hold the registry.\n\n"
        "## Study index\n\n" + "\n".join(f"- `{s['id']}` {s['title']} — **{s['verdict']}**: {s['verdict_line']} (decision: {s.get('decision','')})" for s in studies) + "\n\n")
(D / "mad_btc_report_detailed.md").write_text(head + res.stdout)
if res.returncode: print("pandoc:", res.stderr[:300])
sys.exit(1 if errs else 0)
