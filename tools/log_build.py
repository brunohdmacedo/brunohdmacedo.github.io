#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Gera o histórico de versões curto (brumare --log e aba Sobre) a partir do CHANGELOG.md.

    python3 tools/log_build.py

Cada versão vira uma lista de frases curtas: o título em negrito de cada item ou, sem título, a
primeira frase. O resultado é gravado em brumare.py (HISTORICO) e em index.html (const HISTORICO),
entre os marcadores "# <historico>" / "/* <historico> */". Rode depois de editar o CHANGELOG.md
(o tools/versao.py já roda este script).
"""
import json, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


SEP = r"(?<!\bex\.)(?<!\be\.g\.)(?<!\bp\.)(?<=[.;])\s"   # fim de frase, sem cortar "ex." nem "e.g."


def curto(item, lim=170):
    t = item.strip()
    inteiro = re.sub(r"\*\*|`", "", t)
    if len(inteiro) <= lim:
        return inteiro.rstrip(".")
    m = re.match(r"\*\*(.+?)\*\*\s*(.*)", t)
    if m:
        tit, resto = m.group(1).rstrip(":").strip(), m.group(2)
        primeira = re.split(SEP, resto, maxsplit=1)[0].rstrip(".;")
        t = f"{tit}: {primeira}" if primeira else tit
    else:
        t = re.split(SEP, t, maxsplit=1)[0].rstrip(".;")
    t = re.sub(r"\*\*|`", "", t)
    if len(t) > lim:
        t = t[:lim].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return t


def historico():
    txt = open(os.path.join(RAIZ, "CHANGELOG.md"), encoding="utf-8").read()
    out = []
    for bloco in re.split(r"^## ", txt, flags=re.M)[1:]:
        cab, *linhas = bloco.splitlines()
        ver, _, data = cab.partition(" — ")
        itens = [curto(l[2:]) for l in linhas if l.startswith("- ")]
        if itens:
            out.append({"versao": ver.strip(), "data": data.strip(), "itens": itens})
    return out


def gravar(H):
    py = os.path.join(RAIZ, "brumare.py"); s = open(py, encoding="utf-8").read()
    novo = "# <historico> gerado por tools/log_build.py a partir do CHANGELOG.md: não edite à mão\nHISTORICO = " + \
        json.dumps(H, ensure_ascii=False, indent=1) + "\n# </historico>"
    s = re.sub(r"# <historico>.*?# </historico>", lambda m: novo, s, flags=re.S)
    open(py, "w", encoding="utf-8").write(s)
    ix = os.path.join(RAIZ, "index.html"); s = open(ix, encoding="utf-8").read()
    novo = "/* <historico> gerado por tools/log_build.py a partir do CHANGELOG.md */ const HISTORICO = " + json.dumps(H, ensure_ascii=False) + "; /* </historico> */"
    s = re.sub(r"/\* <historico>.*?/\* </historico> \*/", lambda m: novo, s, flags=re.S)
    open(ix, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    H = historico(); gravar(H)
    print(f"histórico: {len(H)} versões, {sum(len(v['itens']) for v in H)} itens")
