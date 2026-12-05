#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Logo do BrUMaRe, versão plana: polvo cujos braços são curvas de bandas, cruzados pela linha de Fermi.
Três cores (ciano, violeta e âmbar), sem brilhos; nome em curvas (Space Grotesk). Legível de 16 px a cartaz e em cinza.
    python3 tools/logo_polvo_plano.py [pasta_saida]"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "assets")
CI, VI, AM = "#4FE3C1", "#8B7CF6", "#F5B544"
FONTES = os.path.join(RAIZ, "vendor", "fonts")


def _fonte(arq, peso):
    f = TTFont(os.path.join(FONTES, arq))
    return instantiateVariableFont(f, {"wght": peso}) if "fvar" in f else f


SG, JB = _fonte("SpaceGrotesk.ttf", 700), _fonte("JetBrainsMono.ttf", 500)


def curvas(font, s, size, track=0.0):
    gs, cmap, hm, upm = font.getGlyphSet(), font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm
    k = size / upm; d = []; x = 0.0
    for ch in s:
        g = cmap.get(ord(ch))
        if g is None:
            x += size * 0.3; continue
        pen = SVGPathPen(gs); gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, 0))); d.append(pen.getCommands()); x += hm[g][0] * k + track * size
    return " ".join(d), x


def marca(pequena=False):
    """Símbolo 256x256: cabeça + braços-bandas + linha de Fermi."""
    esq = [("M100 110 C76 118 62 102 44 116 S28 150 46 160", VI),          # braços-bandas ondulados, pontas enroladas
           ("M106 116 C92 140 58 130 50 158 S60 198 38 206", CI),
           ("M114 120 C110 150 80 158 82 188 S70 224 56 228", VI),
           ("M122 122 C124 156 102 170 108 200 S100 234 90 240", CI)]
    def espelho(d):                                                    # reflete x -> 256 - x (pares "x y")
        import re
        out, par = [], 0
        for tok in re.findall(r"[MCS]|-?\d+(?:\.\d+)?", d):
            if tok in "MCS":
                out.append(tok); par = 0; continue
            out.append(f"{256 - float(tok):g}" if par % 2 == 0 else tok); par += 1
        return " ".join(out)
    if pequena:     # 16–32 px: 4 braços grossos
        bracos = [esq[1], esq[3], (espelho(esq[1][0]), esq[1][1]), (espelho(esq[3][0]), esq[3][1])]
        w, fer, olho = 15, 9, 10
    else:           # 8 braços: as oito aplicações
        bracos = esq + [(espelho(d), c) for d, c in esq]
        w, fer, olho = 9, 6, 7
    g = [f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' for d, c in bracos]
    cab = '<path d="M80 112 C80 52 176 52 176 112 C176 122 80 122 80 112 Z" fill="' + CI + '"/>'
    olhos = (f'<ellipse cx="110" cy="96" rx="{olho}" ry="{olho * 1.15:.1f}" fill="#0B1412"/>'
             f'<ellipse cx="146" cy="96" rx="{olho}" ry="{olho * 1.15:.1f}" fill="#0B1412"/>')
    fermi = f'<path d="M22 168 H234" stroke="{AM}" stroke-width="{fer}" stroke-linecap="round" stroke-dasharray="{fer * 2} {fer * 1.5:.0f}"/>'
    ponto = f'<circle cx="128" cy="168" r="{fer * 1.7:.1f}" fill="{AM}"/>'                     # o E_F da logo antiga
    return (f'<defs><linearGradient id="bgp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#12201D"/><stop offset="1" stop-color="#080E0D"/></linearGradient>'
            f'<linearGradient id="edp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CI}"/><stop offset="1" stop-color="{VI}"/></linearGradient></defs>'
            f'<rect x="6" y="6" width="244" height="244" rx="56" fill="url(#bgp)" stroke="url(#edp)" stroke-width="7"/>'
            + "".join(g) + fermi + ponto + cab + olhos)


def svg(w, h, corpo, bg=None):
    f = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><title>BrUMaRe</title>{f}{corpo}</svg>'


def logos():
    out = {"brumare-mark.svg": svg(256, 256, marca()), "brumare-mark-pequeno.svg": svg(256, 256, marca(True))}
    for tema, (fg, re_, sub, bg) in {"escuro": ("#E8FFF8", AM, "#7FD9C4", "#070C0B"), "claro": ("#0B1A18", "#B26B00", "#2C7A69", "#F4FAF8")}.items():
        d1, w1 = curvas(SG, "BrUMa", 120); d2, w2 = curvas(SG, "Re", 120); ds, ws = curvas(JB, "Brillouin-zone Utilities for Materials Research", 23)
        W = int(304 + max(w1 + w2, ws) + 40)
        corpo = (f'<g transform="translate(24,24)">{marca()}</g><path transform="translate(304,180)" d="{d1}" fill="{fg}"/>'
                 f'<path transform="translate({304 + w1:.1f},180)" d="{d2}" fill="{re_}"/><path transform="translate(308,226)" d="{ds}" fill="{sub}"/>')
        out[f"brumare-logo-{tema}.svg"] = svg(W, 304, corpo, bg)
        WV = int(max(w1 + w2, ws) + 80)
        corpo_v = (f'<g transform="translate({(WV - 256) / 2:.1f},24)">{marca()}</g><path transform="translate({(WV - w1 - w2) / 2:.1f},400)" d="{d1}" fill="{fg}"/>'
                   f'<path transform="translate({(WV - w1 - w2) / 2 + w1:.1f},400)" d="{d2}" fill="{re_}"/><path transform="translate({(WV - ws) / 2:.1f},444)" d="{ds}" fill="{sub}"/>')
        out[f"brumare-logo-vertical-{tema}.svg"] = svg(WV, 476, corpo_v, bg)
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, t in logos().items():
        open(os.path.join(OUT, n), "w", encoding="utf-8").write(t)
    print("logo plana gerada em", OUT)
