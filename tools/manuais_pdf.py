#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Gera os três manuais em PDF (usuário, funcionamento, como foi feito) a partir de docs/manuais/*.md (pandoc + XeLaTeX)."""
import os, re, shutil, subprocess, sys, tempfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, "docs", "manuais")
MANUAIS = [("manual-usuario", "Manual do usuário", "Instalação e uso no site, no Windows, no Linux, no macOS e na linha de comando"),
           ("manual-funcionamento", "Manual de funcionamento", "Arquitetura, componentes, compilação para Windows, testes e manutenção"),
           ("manual-como-foi-feito", "Como o BrUMaRe foi feito", "História, decisões, uso de IA e como continuar o projeto")]


def versao():
    return re.search(r'^VERSAO = "(.+)"', open(os.path.join(RAIZ, "brumare.py"), encoding="utf-8").read(), re.M).group(1)


def gerar(nome, tit, sub):
    tmp = tempfile.mkdtemp(prefix="man_")
    for pasta in (os.path.join(RAIZ, "assets"), os.path.join(RAIZ, "docs", "manual", "img"), os.path.join(RAIZ, "docs", "img")):   # imagens do cabeçalho e da capa
        for x in os.listdir(pasta) if os.path.isdir(pasta) else []:
            if x.endswith(".png"):
                shutil.copy(os.path.join(pasta, x), tmp); os.makedirs(os.path.join(tmp, "img"), exist_ok=True); shutil.copy(os.path.join(pasta, x), os.path.join(tmp, "img"))
    pre = open(os.path.join(RAIZ, "docs", "manual", "preambulo.tex"), encoding="utf-8").read()
    pre = re.sub(r"\\renewcommand\{\\maketitle\}\{.*", "", pre, flags=re.S)
    pre = pre.replace("{\\titulofonte\\small Manual do autor}", "{\\titulofonte\\small " + tit + "}")
    pre = pre.replace("\\fancyhead[R]{\\small\\color{gray}BrUMaRe e brunohdmacedo.tech}", "\\fancyhead[R]{\\small\\color{gray}BrUMaRe " + versao() + "}")
    pre = pre.replace("Path=./fonts/", "Path=" + os.path.join(RAIZ, "docs", "manual", "fonts") + "/")
    capa = ("\\renewcommand{\\maketitle}{\\begin{titlepage}\\centering\\vspace*{0.6cm}"
            "\\includegraphics[width=0.62\\linewidth]{" + os.path.join(RAIZ, "assets", "brumare-logo-vertical-claro.png") + "}\\par\\vspace{1.0cm}"
            "{\\titulofonte\\fontsize{26}{32}\\selectfont " + tit + "\\par}\\vspace{0.4cm}{\\normalsize " + sub + "\\par}\\vspace{1.0cm}"
            "{\\large Bruno Henrique Dourado Macedo\\footnote{Agradecimento a Benedet, R. O. --- sem ela, isso nunca teria acontecido.}\\par}\\vspace{0.2cm}"
            "{\\small PPGFISA, UNILA · Foz do Iguaçu · \\url{https://brunohdmacedo.tech/brumare/}\\par}\\vfill"
            "\\begin{minipage}{0.82\\linewidth}\\centering\\small\\itshape «Scientia, bonum commune generis humani, ab hominibus nata est ut universam naturam describeret: "
            "quod ab omnibus creatur, omnibus reddendum est. Docere est liberare; discere ius est, non privilegium. Ab unoquoque secundum facultates suas, unicuique "
            "secundum necessitates suas --- sic et scientia.»\\\\[4pt]\\upshape --- Bruno Macedo\\end{minipage}\\par\\vspace{0.8cm}"
            "{\\small\\color{gray}Versão " + versao() + " · GPL-3.0-or-later\\par}\\end{titlepage}}\n")
    open(os.path.join(tmp, "pre.tex"), "w", encoding="utf-8").write(pre + capa)
    tex = os.path.join(tmp, nome + ".tex")
    subprocess.run(["pandoc", os.path.join(D, nome + ".md"), "-f", "markdown", "-s", "-o", tex, "--toc", "--toc-depth=1", "--include-in-header=pre.tex",
                    "-V", "fontfamily=fontspec", "-V", "lang=pt-BR", "-V", "documentclass=article", "-V", "fontsize=10pt", "-V", "colorlinks=true",
                    "-V", "linkcolor=ciano", "-V", "urlcolor=ciano", "-V", "toc-title=Sumário", "-M", f"title={tit}"], cwd=tmp, check=True)
    for _ in range(2):
        subprocess.run(["xelatex", "-interaction=nonstopmode", os.path.basename(tex)], cwd=tmp, capture_output=True, text=True)
    log = open(tex[:-4] + ".log", encoding="utf-8", errors="replace").read(); pdf = tex[:-4] + ".pdf"
    erros = [l for l in log.splitlines() if l.startswith("!")]
    if erros or not os.path.exists(pdf):
        sys.exit(f"ERRO em {nome} ({tmp}): " + " | ".join(erros)[:500])
    shutil.copy(pdf, D)
    n = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1)
    print(f"  {nome}.pdf: {n} páginas, {len([l for l in log.splitlines() if 'Overfull \\\\hbox' in l])} linhas estouradas, 0 erros")


if __name__ == "__main__":
    for m in MANUAIS:
        gerar(*m)
