#!/usr/bin/env python3
"""Atualiza tudo que depende dos sorteios, a partir de cs/sorteios.html.

Você edita só os dois carrosséis de cs/sorteios.html ("Skins em Sorteio Agora" e
"Últimos Ganhadores"). Este script refaz:
  - os cards de meta (cs/sorteios.html e cs/index.html), separados por valor,
    com "Sorteio ativo" ou "Sorteio finalizado" + ganhador;
  - os carrosséis "Sorteios Ativos" e "Últimos Ganhadores" de cs/index.html.

Uso:  python3 scripts/atualizar_sorteios.py
"""
import re
import sys
from pathlib import Path

CS = Path(__file__).resolve().parent.parent / "cs"

# Uma faixa por meta, na ordem dos cards: (valor máximo em US$, texto do card).
# Cada faixa começa acima do máximo da anterior.
FAIXAS = [
    (150, "Skins até US$ 150"),
    (300, "Skins de US$ 150 a 300"),
    (500, "Skins de US$ 300 a 500"),
    (650, "Skins de US$ 500 a 650"),
]

# Seu link de indicação: abre ao clicar na skin, no nome ou em "Sorteio ativo".
LINK = "https://csgo-skins.com/?ref=BHS"


def link(conteudo, classe="skin-link"):
    return f'<a class="{classe}" href="{LINK}" target="_blank" rel="noopener">{conteudo}</a>'


def com_links(carrossel):
    """Põe o link na imagem e no nome de cada skin, sem duplicar o que já tem."""
    carrossel = re.sub(r'<a class="skin-link"[^>]*>(.*?)</a>', r"\1", carrossel, flags=re.S)
    carrossel = re.sub(r'(<div class="slide-img-wrap">)(<img [^>]*>)(</div>)',
                       lambda m: m[1] + link(m[2]) + m[3], carrossel)
    return re.sub(r"<h4>(.*?)</h4>", lambda m: f"<h4>{link(m[1])}</h4>", carrossel)


def ler(arquivo):
    with open(arquivo, encoding="utf-8", newline="") as f:
        return f.read()


def trilho(html, ancora):
    """Início e fim do conteúdo do primeiro .carousel-track depois de `ancora`."""
    abre = '<div class="carousel-track">'
    inicio = html.index(abre, html.index(ancora)) + len(abre)
    nivel = 1
    for tag in re.finditer(r"<div\b|</div>", html[inicio:]):
        nivel += -1 if tag.group() == "</div>" else 1
        if nivel == 0:
            return inicio, inicio + tag.start()
    sys.exit(f"Carrossel sem fechamento depois de {ancora}")


def achar(padrao, texto, campo):
    m = re.search(padrao, texto, re.S)
    if not m:
        sys.exit(f"Não achei {campo} neste item:\n{texto}")
    return m.groups()


def skins(conteudo, finalizado):
    lista = []
    for bloco in conteudo.split('<div class="carousel-slide">')[1:]:
        img, nome = achar(r'<img src="(img/skins/[^"]+)" alt="([^"]+)"', bloco, "a imagem")
        (preco,) = achar(r"US\$ ([\d.]+,\d\d)</b>", bloco, "o preço")
        skin = {"img": img, "nome": nome, "preco": preco,
                "valor": float(preco.replace(".", "").replace(",", ".")),
                "finalizado": finalizado}
        if finalizado:
            skin["ganhador"], skin["data"] = achar(
                r'class="slide-winner">.*?<b>(.*?)</b><small>(.*?)</small>', bloco, "o ganhador")
        lista.append(skin)
    return lista


def card(rotulo, itens):
    linhas = [f'<div class="milestone-prize">{rotulo}</div>']
    if not itens:
        return linhas + ['<p class="tier-empty">Skins em breve</p>']
    linhas += ['<div class="carousel-multi tier-carousel" data-carousel data-step="page" data-interval="5000">',
               '<div class="carousel-viewport">', '<div class="carousel-track">']
    for s in itens:
        imagem = f'<img src="{s["img"]}" alt="{s["nome"]}" loading="lazy">'
        linhas += ['<div class="carousel-slide">',
                   f'  <div class="slide-img-wrap">{link(imagem)}</div>',
                   f'  <h4>{link(s["nome"])}</h4>',
                   f'  <p class="slide-meta"><b>US$ {s["preco"]}</b></p>']
        if s["finalizado"]:
            linhas += ['  <span class="tier-status done">Sorteio finalizado</span>',
                       f'  <p class="tier-winner">Ganhador<b>{s["ganhador"]}</b><small>{s["data"]}</small></p>']
        else:
            linhas += ['  ' + link("Sorteio ativo", "tier-status live")]
        linhas += ['</div>']
    linhas += ['</div>', '</div>']
    if len(itens) > 3:
        linhas += ['<div class="carousel-controls">', '<div class="carousel-dots"></div>', '<div class="carousel-nav">',
                   '<button class="carousel-arrow" type="button" data-prev aria-label="Anterior"><i class="fa-solid fa-chevron-left"></i></button>',
                   '<button class="carousel-arrow" type="button" data-next aria-label="Próximo"><i class="fa-solid fa-chevron-right"></i></button>',
                   '</div>', '</div>']
    return linhas + ['</div>']


def metas(html, cards):
    """Troca o miolo de cada card de meta (entre o número e o selo)."""
    nl = "\r\n" if "\r\n" in html else "\n"
    padrao = re.compile(r'(<div class="milestone-num">[^<]*</div>\s*?\n([ \t]*))(.*?)(\r?\n[ \t]*<span class="milestone-status)', re.S)
    fila = iter(cards)
    html, total = padrao.subn(
        lambda m: m[1] + (nl + m[2]).join(next(fila)) + m[4], html)
    if total != len(FAIXAS):
        sys.exit(f"Esperava {len(FAIXAS)} cards de meta, achei {total}")
    return html


def main():
    sorteios = ler(CS / "sorteios.html")
    inicio = ler(CS / "index.html")

    for ancora in ('id="ativos"', 'id="ganhadores"'):
        a, b = trilho(sorteios, ancora)
        sorteios = sorteios[:a] + com_links(sorteios[a:b]) + sorteios[b:]

    a, b = trilho(sorteios, 'id="ativos"')
    ativos = sorteios[a:b]
    a, b = trilho(sorteios, 'id="ganhadores"')
    ganhadores = sorteios[a:b]
    todas = skins(ativos, False) + skins(ganhadores, True)

    cards, minimo = [], 0
    for maximo, rotulo in FAIXAS:
        cards.append(card(rotulo, [s for s in todas if minimo < s["valor"] <= maximo]))
        minimo = maximo
    for s in todas:
        if s["valor"] > minimo:
            print(f'Aviso: {s["nome"]} (US$ {s["preco"]}) passa de US$ {minimo} e ficou fora das metas.')

    for ancora, conteudo in (('id="ativos-inicio"', ativos), ('id="ganhadores-inicio"', ganhadores)):
        a, b = trilho(inicio, ancora)
        inicio = inicio[:a] + conteudo + inicio[b:]

    # Só grava depois de tudo ter sido lido sem erro.
    for nome, html in (("sorteios.html", metas(sorteios, cards)), ("index.html", metas(inicio, cards))):
        with open(CS / nome, "w", encoding="utf-8", newline="") as f:
            f.write(html)
    print(f"Pronto: {len(todas)} skins distribuídas nas metas.")


if __name__ == "__main__":
    main()
