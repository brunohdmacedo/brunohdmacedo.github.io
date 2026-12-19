#!/usr/bin/env python3
"""Monta as páginas do portfólio a partir de _fontes/.

    python tools/montar_site.py            # gera index.html, sobre.html, ... e assets/js/i18n.js
    python tools/montar_site.py --checar   # também lista textos sem tradução em _fontes/i18n.tsv

Para mudar um texto: edite _fontes/paginas/<pagina>.html (português) e a linha correspondente em
_fontes/i18n.tsv (pt ¦ en ¦ es). O cabeçalho, o menu e o rodapé ficam em _fontes/layout.html.
"""
import html
import os
import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
F = RAIZ / "_fontes"

# arquivo, nome interno, rótulo no menu, título da aba, descrição, título do cabeçalho, linha de apoio
PAGINAS = [
    ("index.html", "inicio", "Início", "Bruno H. D. Macedo · física computacional e materiais",
     "Bruno H. D. Macedo: engenheiro físico e mestrando em Física Aplicada (UNILA). DFT, aprendizado de máquina e defeitos em hidretos para armazenamento de hidrogênio.",
     None, None),
    ("sobre.html", "sobre", "Sobre", "Sobre · Bruno H. D. Macedo",
     "Formação, orientação e ferramentas de Bruno H. D. Macedo, engenheiro físico e mestrando em Física Aplicada na UNILA.",
     "Física, computação e dados", "Engenheiro físico pela Universidade Federal da Integração Latino-Americana - UNILA, mestrando em Física Aplicada com bolsa CNPq."),
    ("pesquisa.html", "pesquisa", "Pesquisa", "Pesquisa · Bruno H. D. Macedo",
     "Linhas de pesquisa: defeitos substitucionais no MgH₂ por DFT, aprendizado de máquina para novos materiais e exoplanetas em curvas de luz.",
     "Linhas de pesquisa", "Três frentes ligadas por simulação, dados e física da matéria condensada."),
    ("laboratorio.html", "laboratorio", "Laboratório", "Laboratório · Bruno H. D. Macedo",
     "Simulações interativas de mecânica quântica e matéria condensada: partícula na caixa, hidrogênio, tunelamento, cadeia SSH, superfície de Fermi e trânsito de exoplaneta.",
     "Laboratório", "Simulações que rodam no navegador. Mexa nos controles e veja a física responder."),
    ("software.html", "software", "Software", "Software e projetos · Bruno H. D. Macedo",
     "Software e projetos de Bruno H. D. Macedo: BrUMaRe (bandas, DOS e densidade de carga), CapivaTeX (editor LaTeX livre) e EngFísica Brasil, com versões, sites e downloads para Windows, macOS, Linux e Python.",
     "Software e projetos", "BrUMaRe, CapivaTeX e EngFísica Brasil: sites, versões e downloads."),
    ("trajetoria.html", "trajetoria", "Trajetória", "Trajetória · Bruno H. D. Macedo",
     "Formação, pesquisa, estágio, prêmios, extensão e cursos de Bruno H. D. Macedo.",
     "Trajetória", "Formação, pesquisa, liderança estudantil e reconhecimentos, de 2020 até hoje."),
    ("producao.html", "producao", "Produção", "Produção · Bruno H. D. Macedo",
     "Artigos, trabalhos em congressos, TCC, dataset e software de Bruno H. D. Macedo, com publicações e citações atualizadas todo dia.",
     "Produção científica", "Artigos, congressos, TCC, dataset e software."),
    ("github.html", "github", "GitHub", "GitHub · Bruno H. D. Macedo",
     "Repositórios de Bruno H. D. Macedo no GitHub em linha do tempo, dos mais recentes aos mais antigos, com descrição, linguagem, estrelas e datas.",
     "Repositórios no GitHub", "Todos os projetos públicos, dos mais recentes aos mais antigos."),
    ("contato.html", "contato", "Contato", "Contato · Bruno H. D. Macedo",
     "Contato de Bruno H. D. Macedo: e-mail, Lattes, ORCID, Google Scholar, GitHub e redes.",
     "Vamos conversar?", "Aberto a colaborações em física computacional, ciência de materiais e aprendizado de máquina."),
]
EXTRA = [("log.html", "log", None, "Histórico do site · Bruno H. D. Macedo",
          "Todas as melhorias do site brunohdmacedo.tech desde 2023, em folhas de projeto: desempenho, acessibilidade, design, conteúdo e dados automáticos.",
          "Histórico do site", "Cada mudança desde o primeiro commit, em 2023, desenhada como uma folha de projeto.")]
# 404.html é mantido à parte (página única em pixel art compartilhada por brunohdmacedo.tech, /brumare e /capivatex).

JSONLD = """<script type="application/ld+json">{"@context":"https://schema.org","@type":"Person","name":"Bruno H. D. Macedo","url":"https://brunohdmacedo.tech/","jobTitle":"Engenheiro físico e pesquisador","affiliation":{"@type":"CollegeOrUniversity","name":"Universidade Federal da Integração Latino-Americana (UNILA)"},"sameAs":["http://lattes.cnpq.br/7842985016416991","https://orcid.org/0000-0002-8152-0950","https://scholar.google.com/citations?user=zl-LdTMAAAAJ"],"knowsAbout":["Density Functional Theory","Machine Learning","Materials Science","Hydrogen storage","MgH2"]}</script>"""


def nav_html():
    """Mesmo menu do BrUMaRe (tools/menu_comum.py): mesmas páginas, cor e ícone de cada uma, BrUMaRe com as cores do logo."""
    import menu_comum as M
    return "\n".join(M.link(k, "/brumare/" if k == "brumare" else "/brumare/tutorial.html" if k == "tutorial" else arq, None, "      ")
                     for k, _r, arq, _c, _i in M.ITENS)


def cabecalho(titulo, lead):
    return (f'<header class="cab"><svg class="bandas" aria-hidden="true"></svg><div class="envelope">'
            f'<h1>{titulo}</h1>' + (f'<p class="lead">{lead}</p>' if lead else '') + '</div></header>\n')


def montar():
    layout = (F / "layout.html").read_text(encoding="utf-8")
    for arq, nome, _rot, aba, desc, tit, lead in PAGINAS + EXTRA:
        corpo = (F / "paginas" / f"{nome}.html").read_text(encoding="utf-8")
        if tit:
            corpo = cabecalho(tit, lead) + corpo
        canon = "" if arq == "index.html" else arq
        out = (layout.replace("{{pagina}}", nome).replace("{{titulo_aba}}", html.escape(aba, quote=True))
               .replace("{{descricao}}", html.escape(desc, quote=True)).replace("{{arquivo_canonico}}", canon)
               .replace("{{nav}}", nav_html()).replace("{{conteudo}}", corpo)
               .replace("{{jsonld}}", JSONLD if nome == "inicio" else "")
               .replace("{{base}}", '<base href="/">\n' if nome == "erro" else ""))
        (RAIZ / arq).write_text(out, encoding="utf-8")
    # dicionário de tradução
    dic = {}
    for ln in (F / "i18n.tsv").read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        partes = [p.strip() for p in ln.split("¦")]
        if len(partes) != 3:
            sys.exit(f"linha com {len(partes)} colunas em i18n.tsv: {ln[:80]}")
        dic[partes[0]] = {"en": partes[1], "es": partes[2]}
    motor = (F / "i18n_motor.js").read_text(encoding="utf-8")
    (RAIZ / "assets" / "js" / "i18n.js").write_text(motor.replace("__DICIONARIO__", json.dumps(dic, ensure_ascii=False, separators=(",", ":"))), encoding="utf-8")
    return dic


class Textos(HTMLParser):
    def __init__(self):
        super().__init__(); self.pilha = []; self.textos = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in ("br", "img", "meta", "link", "input", "source", "hr", "path", "circle", "line", "rect", "polygon", "stop", "use", "ellipse", "polyline"):
            self.pilha.append((tag, a.get("translate") == "no" or a.get("lang") == "la"))
        for k in ("aria-label", "title", "placeholder", "alt"):
            if a.get(k):
                self.textos.add(a[k].strip())

    def handle_endtag(self, tag):
        while self.pilha:
            t, _ = self.pilha.pop()
            if t == tag:
                break

    def handle_data(self, d):
        if any(t in ("script", "style", "code", "pre") or no for t, no in self.pilha):
            return
        s = d.strip()
        if s and re.search(r"[A-Za-zÀ-ú]{2,}", s):
            self.textos.add(s)


def checar(dic):
    falta = set()
    for arq, *_ in PAGINAS + EXTRA:
        p = Textos(); p.feed((RAIZ / arq).read_text(encoding="utf-8"))
        falta |= {t for t in p.textos if t not in dic}
    # textos de JavaScript marcados com I18N.t('...') ou t('...')
    for js in (RAIZ / "assets" / "js").glob("*.js"):
        if js.name == "i18n.js":
            continue
        for m in re.finditer(r"\bt\('((?:[^'\\]|\\.)+)'\)", js.read_text(encoding="utf-8")):
            if m.group(1) not in dic:
                falta.add(m.group(1))
    ignorar = {"Bruno H. D. Macedo", "BrUMaRe", "GitHub", "ORCID", "Lattes", "LinkedIn", "YouTube", "Instagram", "Google Scholar", "PT", "EN", "ES", "DFT", "CASTEP"}
    falta = sorted(t for t in falta if t not in ignorar)
    for t in falta:
        print("SEM TRADUÇÃO:", t)
    print(f"{len(dic)} entradas no dicionário; {len(falta)} textos sem tradução.")
    return falta


def log_site():
    """data/log.json a partir de _fontes/log.txt (o histórico escrito à mão), para a página log.html."""
    import json, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import log_site as L
    origem = os.path.join(RAIZ, "_fontes", "log.txt")
    if not os.path.exists(origem):
        return
    d = L.ler_log(open(origem, encoding="utf-8").read())
    with open(os.path.join(RAIZ, "data", "log.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    auto = os.path.join(RAIZ, "data", "log-auto.json")
    if not os.path.exists(auto):                       # preenchido na publicação por scripts/atualizar_log.py
        with open(auto, "w", encoding="utf-8") as f:
            f.write('{"base": "", "entradas": []}\n')
    print(f"histórico: {len(d['entradas'])} folhas, {sum(len(e['itens']) for e in d['entradas'])} mudanças")


def versao_sw():
    """Põe em sw.js uma versão tirada do conteúdo de assets/: cada publicação renova a cópia guardada nos navegadores."""
    import hashlib
    h = hashlib.sha1()
    for raiz, _, arqs in sorted(os.walk(os.path.join(RAIZ, "assets"))):
        for a in sorted(arqs):
            with open(os.path.join(raiz, a), "rb") as f:
                h.update(f.read())
    p = os.path.join(RAIZ, "sw.js")
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        s = re.sub(r"var VERSAO = '[^']*';", "var VERSAO = 'site-" + h.hexdigest()[:10] + "';", s)
        open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    d = montar()
    log_site()
    versao_sw()
    print("páginas montadas:", ", ".join(p[0] for p in PAGINAS + EXTRA))
    if "--checar" in sys.argv:
        checar(d)
