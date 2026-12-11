#!/usr/bin/env python3
"""Registro automático do histórico do site (data/log-auto.json).

Roda em cada publicação (.github/workflows/static.yml), antes de enviar o site. Olha os commits feitos
DEPOIS da última mudança em _fontes/log.txt (o log escrito à mão) e escreve, para cada dia, o que mudou e
em que parte do site. As atualizações automáticas de dados (citações, GitHub) ficam agrupadas por mês.
Nada é inventado: a mensagem do commit é usada quando diz algo; se for genérica ("Add files via upload"),
a entrada lista os arquivos alterados.

    python scripts/atualizar_log.py          # precisa do histórico completo (git clone sem --depth)
"""
import collections, json, pathlib, re, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "data" / "log-auto.json"
GENERICA = re.compile(r"^(add files via upload|update [\w./ -]+|create [\w./ -]+|delete [\w./ -]+|merge .*|initial commit|\.)$", re.I)
BOT = re.compile(r"github-actions|\[bot\]", re.I)
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
PAGINAS = {"index": "Início", "inicio": "Início", "sobre": "Sobre", "pesquisa": "Pesquisa", "laboratorio": "Laboratório",
           "software": "Software", "trajetoria": "Trajetória", "producao": "Produção", "github": "GitHub", "contato": "Contato",
           "log": "Histórico", "404": "página 404", "erro": "página 404"}


def git(*args):
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout


def area(caminho):
    """(tipo, descrição) da parte do site que um arquivo representa."""
    nome = pathlib.PurePosixPath(caminho)
    base = nome.stem
    if caminho.startswith("brumare/"):
        return "brumare", "BrUMaRe"
    if caminho.startswith(".github/workflows/"):
        return "infra", "automação (" + base + ")"
    if caminho.startswith("data/"):
        return "dados", "dados (" + nome.name + ")"
    if caminho.startswith("assets/fonts/"):
        return "desempenho", "fontes"
    if caminho.startswith("assets/img/"):
        return "design", "imagens"
    if caminho.endswith(".css"):
        return "design", "estilos"
    if caminho.startswith("assets/js/"):
        return "design", "script " + nome.name
    if caminho.startswith("_fontes/paginas/") or (caminho.endswith(".html") and "/" not in caminho):
        return "conteudo", "página " + PAGINAS.get(base, base)
    if caminho in ("_fontes/i18n.tsv",):
        return "conteudo", "traduções"
    if caminho in ("_fontes/log.txt",):
        return "conteudo", "histórico"
    if caminho.startswith(("tools/", "scripts/")) or caminho in ("sw.js", "sitemap.xml", "robots.txt", "CNAME", "site.webmanifest"):
        return "infra", nome.name
    return "conteudo", nome.name


def main():
    try:
        base = git("log", "-1", "--format=%H", "--", "_fontes/log.txt").strip()
    except subprocess.CalledProcessError:
        base = ""
    faixa = [base + "..HEAD"] if base else []
    try:
        bruto = git("log", *faixa, "--no-merges", "--date=short", "--name-only", "--format=@@%H|%ad|%an|%s")
    except subprocess.CalledProcessError as e:
        print("git log falhou:", e, file=sys.stderr)
        bruto = ""
    commits = []
    for bloco in bruto.split("@@")[1:]:
        cab, *arqs = bloco.strip().split("\n")
        h, data, autor, assunto = cab.split("|", 3)
        commits.append({"h": h, "data": data, "autor": autor, "assunto": assunto.strip(), "arquivos": [a for a in arqs if a.strip()]})

    por_dia = collections.OrderedDict()
    dados_mes = collections.OrderedDict()
    for c in commits:
        so_dados = c["arquivos"] and all(a.startswith("data/") for a in c["arquivos"])
        if BOT.search(c["autor"]) or so_dados:
            dados_mes.setdefault(c["data"][:7], []).append(c)
            continue
        por_dia.setdefault(c["data"], []).append(c)

    entradas = []
    for dia, lista in por_dia.items():
        itens, vistos = [], set()
        for c in lista:
            areas = collections.OrderedDict()
            for a in c["arquivos"]:
                t, d = area(a)
                areas.setdefault(d, t)
            tipos = collections.Counter(areas.values())
            cat = tipos.most_common(1)[0][0] if tipos else "conteudo"
            partes = list(areas)
            onde = ", ".join(partes[:6]) + (f" e mais {len(partes) - 6}" if len(partes) > 6 else "")
            if GENERICA.match(c["assunto"]):
                texto = ("Atualizado: " + onde + ".") if onde else None
            else:
                texto = c["assunto"].rstrip(".") + "." + ((" Partes: " + onde + ".") if onde else "")
            if texto and texto not in vistos:
                vistos.add(texto)
                itens.append({"cat": cat, "texto": texto, "sub": [], "commit": c["h"][:7]})
        if itens:
            entradas.append({"data": dia, "rotulo": dia, "titulo": "Atualizações do dia", "intro": "", "itens": itens, "auto": True})
    for mes, lista in dados_mes.items():
        quais = sorted({area(a)[1] for c in lista for a in c["arquivos"]}) or ["dados"]
        a, m = mes.split("-")
        entradas.append({"data": mes + "-98", "rotulo": mes, "titulo": f"Dados automáticos de {MESES[int(m) - 1]} de {a}", "intro": "",
                         "itens": [{"cat": "dados", "texto": (f"{len(lista)} atualizações automáticas: " if len(lista) > 1 else "1 atualização automática: ") + ", ".join(quais) + ".", "sub": []}],
                         "auto": True})
    entradas.sort(key=lambda e: e["data"], reverse=True)
    SAIDA.write_text(json.dumps({"base": base[:7], "entradas": entradas}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(entradas)} entradas automáticas ({len(commits)} commits depois do log escrito à mão)")


if __name__ == "__main__":
    main()
