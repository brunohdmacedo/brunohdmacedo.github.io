#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Logo do BrUMaRe 1.50: um polvo dentro da bruma, estilo sci-fi/cyberpunk.
Cada braço termina num nó com uma aplicação do sistema. Gera SVG, PNG (16–1024), ICO, JXL e a imagem de compartilhamento.
    python3 tools/logo_polvo.py   ->   assets/  (mesmos nomes da identidade anterior)"""
import math, os, random, subprocess
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, "assets")
CY, VI, AM, VE = "#4FE3C1", "#9B6BFF", "#F5B544", "#00FF9C"
APPS = ["bandas", "dos", "densidade", "defeito", "zona", "simetria", "comparacao", "exportar"]

ICONES = {                                      # desenhos de 24x24 centrados em 0,0
    "bandas": "M-8 4 C-4 -6 0 -6 4 0 S8 6 9 4 M-8 -3 C-4 4 0 4 4 -2 S8 -6 9 -4",
    "dos": "M-8 7 V2 M-4 7 V-5 M0 7 V-1 M4 7 V-8 M8 7 V0",
    "densidade": "M0 -8 C6 -2 7 2 7 4 A7 7 0 0 1 -7 4 C-7 2 -6 -2 0 -8 Z",
    "defeito": "M0 -8 L7 -4 V4 L0 8 L-7 4 V-4 Z M0 -2 V2",
    "zona": "M0 -8 L7 -4 V4 L0 8 L-7 4 V-4 Z M0 -8 V8 M-7 -4 L7 4 M7 -4 L-7 4",
    "simetria": "M0 -8 V8 M-8 0 H8 M-5.5 -5.5 L5.5 5.5 M5.5 -5.5 L-5.5 5.5",
    "comparacao": "M-8 6 L-3 -2 L1 2 L8 -6 M-8 -2 L-3 4 L2 -4 L8 2",
    "exportar": "M-5 -8 H3 L7 -4 V8 H-5 Z M3 -8 V-4 H7 M-2 2 H4 M-2 5 H4",
}


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def polvo(cx=256, cy=300, s=1.0, icones=True, ventosas=True, eixo=0):
    """Desenha o polvo (cabeça + 8 braços); devolve o SVG do grupo."""
    g, defs = [], []
    hx, hy = cx, cy - 72 * s
    braco = []
    for i in range(8):
        a = math.radians([224, 196, 168, 140, 40, 12, -16, -44][i])   # quatro braços de cada lado, todos visíveis
        base = (cx + (i - 3.5) * 13 * s, cy - 18 * s)
        R = 178 * s; tip = (cx + R * math.cos(a), cy - R * math.sin(a) * 0.82 + 30 * s)
        c1 = (base[0] + (i - 3.5) * 10 * s, base[1] + 70 * s)
        lado = -1 if i < 4 else 1
        c2 = (tip[0] - lado * 60 * s * math.sin(a) - 30 * s * math.cos(a), tip[1] + 55 * s)
        braco.append((base, c1, c2, tip))
    for i, (p0, p1, p2, p3) in enumerate(braco):
        d = f"M{p0[0]:.1f},{p0[1]:.1f} C{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}"
        g.append(f'<path d="{d}" fill="none" stroke="#0B1117" stroke-width="{17 * s:.1f}" stroke-linecap="round"/>')
        g.append(f'<path d="{d}" fill="none" stroke="url(#gb)" stroke-width="{10 * s:.1f}" stroke-linecap="round" filter="url(#brilho)"/>')
        g.append(f'<path d="{d}" fill="none" stroke="#E9FFF8" stroke-opacity=".55" stroke-width="{2.2 * s:.1f}" stroke-linecap="round"/>')
        if ventosas:
            for t in (0.3, 0.45, 0.6, 0.74, 0.86):
                x, y = bez(p0, p1, p2, p3, t); g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{(2.6 - 1.2 * t) * s:.1f}" fill="{CY}" opacity=".8"/>')
        if icones:
            x, y = p3; r = 21 * s
            g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#070B10" stroke="url(#gb)" stroke-width="{2.6 * s:.1f}" filter="url(#brilho)"/>')
            g.append(f'<path transform="translate({x:.1f},{y:.1f}) scale({s * 0.95:.2f})" d="{ICONES[APPS[i]]}" fill="none" stroke="{CY if i % 2 == 0 else VI}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            x, y = p3; g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6 * s:.1f}" fill="{CY if i % 2 == 0 else VI}" filter="url(#brilho)"/>')
    w, h = 92 * s, 104 * s                                    # cabeça (manto) com circuito e olhos de visor
    cab = (f"M{hx - w:.1f},{hy + 22 * s:.1f} C{hx - w:.1f},{hy - h:.1f} {hx + w:.1f},{hy - h:.1f} {hx + w:.1f},{hy + 22 * s:.1f} "
           f"C{hx + w * .9:.1f},{hy + 62 * s:.1f} {hx - w * .9:.1f},{hy + 62 * s:.1f} {hx - w:.1f},{hy + 22 * s:.1f} Z")
    g.append(f'<path d="{cab}" fill="url(#gc)" stroke="url(#gb)" stroke-width="{4 * s:.1f}" filter="url(#brilho)"/>')
    for k, (dx, dy, L) in enumerate([(-50, -30, 34), (0, -64, 30), (44, -38, 28), (-22, -50, 22)]):
        x0, y0 = hx + dx * s, hy + dy * s
        g.append(f'<path d="M{x0:.1f},{y0:.1f} h{(L if k % 2 == 0 else -L) * s:.1f} v{14 * s:.1f}" fill="none" stroke="{CY}" stroke-opacity=".55" stroke-width="{2 * s:.1f}"/>'
                 f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="{3 * s:.1f}" fill="{CY}" opacity=".8"/>')
    g.append(f'<rect x="{hx - 64 * s:.1f}" y="{hy - 2 * s:.1f}" width="{128 * s:.1f}" height="{30 * s:.1f}" rx="{15 * s:.1f}" fill="#04070A" stroke="{VI}" stroke-width="{2 * s:.1f}"/>')
    for ox in (-30, 30):
        g.append(f'<ellipse cx="{hx + ox * s:.1f}" cy="{hy + 13 * s:.1f}" rx="{17 * s:.1f}" ry="{8 * s:.1f}" fill="{AM}" filter="url(#brilho2)"/>'
                 f'<ellipse cx="{hx + ox * s + 5 * s:.1f}" cy="{hy + 11 * s:.1f}" rx="{4 * s:.1f}" ry="{2.4 * s:.1f}" fill="#FFF6DA"/>')
    return "\n".join(g)


def defs(s=1.0):
    return f"""<defs>
  <linearGradient id="gb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CY}"/><stop offset=".55" stop-color="#5FB8FF"/><stop offset="1" stop-color="{VI}"/></linearGradient>
  <radialGradient id="gc" cx=".45" cy=".35" r=".8"><stop offset="0" stop-color="#1B3A44"/><stop offset=".6" stop-color="#0E1A24"/><stop offset="1" stop-color="#090F16"/></radialGradient>
  <radialGradient id="neb" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{CY}" stop-opacity=".30"/><stop offset=".5" stop-color="{VI}" stop-opacity=".16"/><stop offset="1" stop-color="{VI}" stop-opacity="0"/></radialGradient>
  <radialGradient id="fundo" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#0D1A22"/><stop offset="1" stop-color="#03060A"/></radialGradient>
  <filter id="brilho" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="{2.4 * s:.2f}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="brilho2" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="{3.5 * s:.2f}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="nevoa" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{18 * s:.1f}"/></filter>
  <clipPath id="cq"><rect x="0" y="0" width="512" height="512" rx="112"/></clipPath>
</defs>"""


def chuva(seed=7, cols=18, opac=.32):
    random.seed(seed); sim = "ΓkEρψ01ΔΣΩλ∇ħ"
    out = []
    for c in range(cols):
        x = 14 + c * 28.5; y0 = random.uniform(-200, 120); n = random.randint(6, 13)
        for j in range(n):
            o = opac * (j / n) ** 1.6 * (1.6 if j == n - 1 else 1)
            out.append(f'<text x="{x:.1f}" y="{y0 + j * 24:.1f}" font-family="DejaVu Sans Mono, monospace" font-size="17" fill="{VE}" fill-opacity="{min(o, .9):.2f}">{random.choice(sim)}</text>')
    return "\n".join(out)


def simbolo(completo=True):
    """Ícone quadrado 512x512 (completo: bruma + chuva + ícones; simples: legível em 16–48 px)."""
    corpo = [f'<rect width="512" height="512" rx="112" fill="url(#fundo)"/>', '<g clip-path="url(#cq)">']
    if completo:
        corpo.append(chuva())
    corpo += ['<ellipse cx="256" cy="250" rx="240" ry="200" fill="url(#neb)" filter="url(#nevoa)"/>',
              '<ellipse cx="170" cy="380" rx="150" ry="70" fill="#9B6BFF" fill-opacity=".10" filter="url(#nevoa)"/>',
              '<ellipse cx="350" cy="370" rx="150" ry="70" fill="#4FE3C1" fill-opacity=".10" filter="url(#nevoa)"/>',
              polvo(256, 292, 1.0 if completo else 1.12, icones=completo, ventosas=completo), "</g>",
              '<rect x="3" y="3" width="506" height="506" rx="110" fill="none" stroke="url(#gb)" stroke-opacity=".55" stroke-width="3"/>']
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512"><title>BrUMaRe</title>{defs()}{"".join(corpo)}</svg>'


def logo(tema="escuro", vertical=False):
    fg, sub, bg = ("#E8FFF8", "#7FD9C4", "#05080C") if tema == "escuro" else ("#0B1A18", "#2C7A69", "#F3FAF8")
    sim = simbolo(True).split(">", 1)[1].rsplit("</svg>", 1)[0]
    if vertical:
        W, H = 760, 900
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><title>BrUMaRe</title>'
                f'<rect width="{W}" height="{H}" fill="{bg}"/><g transform="translate(124,40)">{sim}</g>'
                f'<text x="{W / 2}" y="680" text-anchor="middle" font-family="Space Grotesk, DejaVu Sans, sans-serif" font-weight="700" font-size="118" fill="{fg}" letter-spacing="2">BrUMa<tspan fill="{AM}">Re</tspan></text>'
                f'<text x="{W / 2}" y="740" text-anchor="middle" font-family="JetBrains Mono, DejaVu Sans Mono, monospace" font-size="27" fill="{sub}">Brillouin-zone Utilities for Materials Research</text>'
                f'<text x="{W / 2}" y="790" text-anchor="middle" font-family="JetBrains Mono, DejaVu Sans Mono, monospace" font-size="22" fill="{sub}" fill-opacity=".8">bandas · DOS · densidade · defeitos · zona de Brillouin</text></svg>')
    W, H = 1640, 560
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><title>BrUMaRe</title>'
            f'<rect width="{W}" height="{H}" fill="{bg}"/><g transform="translate(24,24)">{sim}</g>'
            f'<text x="590" y="300" font-family="Space Grotesk, DejaVu Sans, sans-serif" font-weight="700" font-size="170" fill="{fg}" letter-spacing="3">BrUMa<tspan fill="{AM}">Re</tspan></text>'
            f'<text x="598" y="372" font-family="JetBrains Mono, DejaVu Sans Mono, monospace" font-size="30" fill="{sub}">Brillouin-zone Utilities for Materials Research</text>'
            f'<text x="598" y="422" font-family="JetBrains Mono, DejaVu Sans Mono, monospace" font-size="24" fill="{sub}" fill-opacity=".8">bandas · DOS · densidade · defeitos · zona de Brillouin</text></svg>')


def main():
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import imagecodecs, numpy as np
    os.makedirs(OUT, exist_ok=True)
    arqs = {"brumare-mark.svg": simbolo(True), "brumare-mark-pequeno.svg": simbolo(False),
            "brumare-logo-escuro.svg": logo("escuro"), "brumare-logo-claro.svg": logo("claro"),
            "brumare-logo-vertical-escuro.svg": logo("escuro", True), "brumare-logo-vertical-claro.svg": logo("claro", True)}
    for n, t in arqs.items():
        open(os.path.join(OUT, n), "w", encoding="utf-8").write(t)
    fontes = os.path.join(RAIZ, "vendor", "fonts")
    css = (f"<style>@font-face{{font-family:'Space Grotesk';src:url('file://{fontes}/SpaceGrotesk.ttf')}}"
           f"@font-face{{font-family:'JetBrains Mono';src:url('file://{fontes}/JetBrainsMono.ttf')}}body{{margin:0;background:transparent}}</style>")
    with sync_playwright() as p:
        b = p.chromium.launch()
        def png(svg_txt, w, h, dest, transp=True):
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.set_content(f"<html><head>{css}</head><body><div style='width:{w}px;height:{h}px'>{svg_txt.replace('<svg ', f'<svg style=\"width:{w}px;height:{h}px\" ', 1)}</div></body></html>")
            pg.wait_for_timeout(400); pg.screenshot(path=dest, omit_background=transp); pg.close()
        for s in (16, 24, 32, 48, 64, 128, 256, 512, 1024):
            png(arqs["brumare-mark-pequeno.svg" if s <= 48 else "brumare-mark.svg"], s, s, os.path.join(OUT, f"brumare-{s}.png"))
        for n, (w, h) in {"brumare-logo-escuro": (1640, 560), "brumare-logo-claro": (1640, 560), "brumare-logo-vertical-escuro": (760, 900), "brumare-logo-vertical-claro": (760, 900)}.items():
            png(arqs[n + ".svg"], w, h, os.path.join(OUT, n + ".png"), False)
        og = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">{defs()}<rect width="1200" height="630" fill="#03060A"/>'
              f'<g opacity=".7" transform="scale(2.4,1.3)">{chuva(11, 18, .22)}</g><ellipse cx="300" cy="320" rx="330" ry="260" fill="url(#neb)" filter="url(#nevoa)"/>'
              f'<g transform="translate(40,60) scale(1.0)">{polvo(256, 292, 1.0)}</g>'
              f'<text x="610" y="300" font-family="Space Grotesk, sans-serif" font-weight="700" font-size="120" fill="#E8FFF8">BrUMa<tspan fill="{AM}">Re</tspan></text>'
              f'<text x="614" y="360" font-family="JetBrains Mono, monospace" font-size="25" fill="#7FD9C4">Brillouin-zone Utilities for Materials Research</text>'
              f'<text x="614" y="420" font-family="JetBrains Mono, monospace" font-size="22" fill="#7FD9C4" fill-opacity=".85">CASTEP · VASP · SIESTA · Quantum ESPRESSO · ORCA</text>'
              f'<text x="614" y="560" font-family="JetBrains Mono, monospace" font-size="22" fill="{CY}">brunohdmacedo.tech/brumare</text></svg>')
        png(og, 1200, 630, os.path.join(OUT, "brumare-og.png"), False); b.close()
    Image.open(os.path.join(OUT, "brumare-256.png")).save(os.path.join(OUT, "brumare.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    for f in os.listdir(OUT):
        if f.endswith(".png") and f.startswith("brumare"):
            a = np.asarray(Image.open(os.path.join(OUT, f)).convert("RGBA"))
            open(os.path.join(OUT, f[:-4] + ".jxl"), "wb").write(imagecodecs.jpegxl_encode(a, lossless=True))
    for d in (os.path.join(RAIZ, "docs", "img", "brumare-logo-claro.png"), os.path.join(RAIZ, "docs", "teoria", "logo.png"),
              os.path.join(RAIZ, "docs", "artigo", "fig", "logo.png"), os.path.join(RAIZ, "docs", "overleaf-brumare", "figures", "logo.png")):
        if os.path.isdir(os.path.dirname(d)):
            Image.open(os.path.join(OUT, "brumare-logo-claro.png")).save(d)
    print("logo do polvo gerada em", OUT)


if __name__ == "__main__":
    main()
