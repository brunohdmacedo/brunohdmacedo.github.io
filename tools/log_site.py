"""Histórico do site: lê _fontes/log.txt (o log escrito à mão) e o transforma nos dados da página log.html.

Formato do log.txt (o mesmo do arquivo original):

    2026-12-10 — Título da mudança          (data: AAAA-MM-DD, AAAA-MM, "AAAA-MM a AAAA-MM" ou AAAA)
    ------------------------------
    Frase opcional de introdução.
    - item, que pode continuar
      na linha de baixo com dois espaços
      · subitem
        com continuação

Tudo antes da primeira data é a nota do topo. Para escolher o tipo de um item, comece com [design],
[desempenho], [acessibilidade], [conteudo], [dados], [infra] ou [brumare]; sem isso o tipo é deduzido do texto.
"""
import re
import unicodedata

CATEGORIAS = {"desempenho": "Desempenho", "acessibilidade": "Acessibilidade", "design": "Design", "conteudo": "Conteúdo",
              "dados": "Dados automáticos", "infra": "Infraestrutura", "brumare": "BrUMaRe"}
_DATA = re.compile(r"^(\d{4}(?:-\d{2}(?:-\d{2})?)?(?:\s+a\s+\d{4}(?:-\d{2})?)?)\s+[—–-]\s+(.+)$")
_REGRAS = [
    ("acessibilidade", r"acessib|contraste|wcag|leitor(es)? de tela|nome acessivel|ordem dos titulos|\baria\b"),
    ("dados", r"citac|orcid|openalex|google academico|scholar|publicac|producao|github actions|data/|dados de|downloads"),
    ("desempenho", r"desempenho|fonte(s)? servidas|woff2|defer|cpu|bateria|kb\b|pre-carreg|pre-carrega|lighthouse|imagens?:|quadros por segundo|service worker|cache"),
    ("infra", r"dominio|cname|sitemap|robots|workflow|servidor|search console|commit|manifesto|gerador|montar_site|404|redireciona|ads\.txt"),
    ("design", r"menu|tema|estilo|css|carrossel|animac|logo|favicon|celular|impressao|pagina inicial|layout|fundo|folha|cores?|icone|snake"),
    ("brumare", r"brumare|bruma/|plotly"),
]


def _sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()


def categoria(texto):
    m = re.match(r"\[(\w+)\]\s*", texto)
    if m and m.group(1) in CATEGORIAS:
        return m.group(1), texto[m.end():]
    t = _sem_acento(texto)
    if re.match(r"\W*(brumare|bruma/)", t):
        return "brumare", texto
    for cat, rx in _REGRAS:
        if re.search(rx, t):
            return cat, texto
    return "conteudo", texto


def _ordem(rotulo):
    """Chave de ordenação: a data mais recente do rótulo (2026-05 a 2026-08 → 2026-08-99)."""
    partes = re.findall(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", rotulo)
    d = partes[-1]
    return d + ("-99-99" if len(d) == 4 else "-99" if len(d) == 7 else "")


def ler_log(texto):
    linhas = texto.replace("\r\n", "\n").split("\n")
    nota, entradas, atual, item = [], [], None, None
    i = 0
    while i < len(linhas):
        l = linhas[i].rstrip()
        prox = linhas[i + 1].strip() if i + 1 < len(linhas) else ""
        m = _DATA.match(l)
        if m and prox and set(prox) <= set("-=—"):
            atual = {"data": _ordem(m.group(1)), "rotulo": m.group(1), "titulo": m.group(2).strip(), "intro": "", "itens": []}
            entradas.append(atual)
            item = None
            i += 2
            continue
        i += 1
        if atual is None:
            if prox and set(prox) <= set("="):          # título do arquivo, sublinhado com ====
                continue
            if l and not set(l.strip()) <= set("=-"):
                nota.append(l.strip())
            elif not l and nota and nota[-1] != "":
                nota.append("")
            continue
        if not l.strip():
            continue
        if l.startswith("- "):
            item = {"cat": "", "texto": l[2:].strip(), "sub": []}
            atual["itens"].append(item)
        elif l.lstrip().startswith("· ") and item is not None:
            item["sub"].append(l.lstrip()[2:].strip())
        elif item is not None and l.startswith("  "):
            if item["sub"] and l.startswith("    "):
                item["sub"][-1] += " " + l.strip()
            else:
                item["texto"] += " " + l.strip()
        else:
            atual["intro"] = (atual["intro"] + " " + l.strip()).strip()
    # o tipo é decidido com o texto inteiro do item (e dos subitens, se o item sozinho não disser)
    for e in entradas:
        for it in e["itens"]:
            it["cat"], it["texto"] = categoria(it["texto"])
            if it["cat"] == "conteudo" and it["sub"]:
                it["cat"] = categoria(" ".join(it["sub"]))[0]
    paragrafos = [p.strip() for p in " ".join(x if x else "\n" for x in nota).split("\n") if p.strip()]
    entradas.sort(key=lambda e: e["data"], reverse=True)
    return {"nota": paragrafos, "categorias": CATEGORIAS, "entradas": entradas}
