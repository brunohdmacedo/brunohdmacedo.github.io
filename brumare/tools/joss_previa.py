#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Prévia em PDF do artigo do JOSS (paper.md + paper.bib) com pandoc + XeLaTeX. O PDF oficial é gerado pelo próprio JOSS."""
import os, re, shutil, subprocess, sys, tempfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "docs", "submissoes", "joss")
tmp = tempfile.mkdtemp(prefix="joss_")
for f in os.listdir(J):
    if f.endswith((".md", ".bib", ".png")): shutil.copy(os.path.join(J, f), tmp)
md = open(os.path.join(tmp, "paper.md"), encoding="utf-8").read()
meta, corpo = md.split("---", 2)[1:]
titulo = re.search(r"^title:\s*'(.+)'", meta, re.M).group(1)
pre = r"""\usepackage{fontspec}\setmainfont{TeX Gyre Termes}\setmonofont{DejaVu Sans Mono}[Scale=0.85]
\usepackage[a4paper,margin=2.3cm]{geometry}\usepackage{xcolor}\definecolor{joss}{HTML}{0A8F78}
\usepackage{fancyhdr}\pagestyle{fancy}\fancyhf{}\fancyhead[L]{\small\color{gray}Prévia para o Journal of Open Source Software}\fancyhead[R]{\small\color{gray}BrUMaRe}\fancyfoot[C]{\thepage}
"""
open(os.path.join(tmp, "pre.tex"), "w", encoding="utf-8").write(pre)
cab = (f"---\ntitle: '{titulo}'\nauthor: 'Bruno Henrique Dourado Macedo · PPGFISA, UNILA, Foz do Iguaçu, Brazil'\n"
       f"date: '{re.search(r'^date:\s*(.+)$', meta, re.M).group(1)}'\nbibliography: paper.bib\nlink-citations: true\n---\n")
open(os.path.join(tmp, "p.md"), "w", encoding="utf-8").write(cab + corpo)
subprocess.run(["pandoc", "p.md", "--citeproc", "-s", "-o", "paper.tex", "--include-in-header=pre.tex", "-V", "documentclass=article", "-V", "fontsize=10pt",
                "-V", "colorlinks=true", "-V", "linkcolor=joss", "-V", "urlcolor=joss", "-V", "citecolor=joss"], cwd=tmp, check=True)
s = open(os.path.join(tmp, "paper.tex"), encoding="utf-8").read()
s = re.sub(r"\\usepackage\{lmodern\}\n?", "", s); open(os.path.join(tmp, "paper.tex"), "w", encoding="utf-8").write(s)
for _ in range(2):
    subprocess.run(["xelatex", "-interaction=nonstopmode", "paper.tex"], cwd=tmp, capture_output=True)
log = open(os.path.join(tmp, "paper.log"), encoding="utf-8", errors="replace").read()
erros = [l for l in log.splitlines() if l.startswith("!")]
if erros or not os.path.exists(os.path.join(tmp, "paper.pdf")):
    sys.exit(f"erro ({tmp}): {erros[:3]}")
shutil.copy(os.path.join(tmp, "paper.pdf"), os.path.join(J, "paper-previa.pdf"))
n = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", os.path.join(tmp, "paper.pdf")], capture_output=True, text=True).stdout).group(1)
print(f"prévia do JOSS: {n} páginas, 0 erros -> {J}/paper-previa.pdf")
