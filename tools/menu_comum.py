"""Menu comum do site brunohdmacedo.tech e do BrUMaRe: mesmas páginas, na mesma ordem, cada uma com cor e ícone.
O BrUMaRe aparece com as cores do logo (Br, UM, a, Re). Uma cópia deste arquivo fica em site/tools/menu_comum.py.

    python tools/menu.py      # aplica no index.html e nos tutorial*.html do BrUMaRe
"""
import os
import re

SITE = "https://brunohdmacedo.tech/"
# chave, rótulo, endereço no site, cor, ícone (traços SVG em 24x24)
ITENS = [
    ("inicio", "Início", "index.html", "#2dd4bf", '<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>'),
    ("sobre", "Sobre", "sobre.html", "#60a5fa", '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>'),
    ("pesquisa", "Pesquisa", "pesquisa.html", "#a78bfa", '<ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(120 12 12)"/><circle cx="12" cy="12" r="1.4"/>'),
    ("laboratorio", "Laboratório", "laboratorio.html", "#34d399", '<path d="M9 3h6M10 3v6L4.6 18.8A1.5 1.5 0 0 0 5.9 21h12.2a1.5 1.5 0 0 0 1.3-2.2L14 9V3"/><path d="M7.2 15h9.6"/>'),
    ("brumare", "BrUMaRe", "brumare/", "#9A6BFF", '<path d="M3 8c3 4 6 4 9 0s6-4 9 0"/><path d="M3 17c3-4 6-4 9 0s6 4 9 0"/>'),
    ("tutorial", "Tutorial", "brumare/tutorial.html", "#fbbf24", '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>'),
    ("capivatex", "CapivaTeX", "capivatex/", "#22c55e", '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/>'),
    ("engfisica", "EngFísica", "engfisica/", "#38bdf8", '<ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(30 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(-30 12 12)"/><circle cx="12" cy="12" r="1.6"/>'),
    ("trajetoria", "Trajetória", "trajetoria.html", "#f472b6", '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"/>'),
    ("producao", "Produção", "producao.html", "#fb923c", '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>'),
    ("github", "GitHub", "github.html", "#94a3b8", '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>'),
    ("contato", "Contato", "contato.html", "#f87171", '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>'),
]
NOME_BRUMARE = ('<span class="mb" translate="no"><span class="mb-br">Br</span><span class="mb-um">UM</span>'
                '<span class="mb-a">a</span><span class="mb-re">Re</span></span>')

# CSS comum: o seletor do contêiner muda entre o site (.nav) e o aplicativo (#links)
CSS = """
{C} a.mi{display:inline-flex;align-items:center;gap:6px}
{C} a.mi svg{width:15px;height:15px;flex:none;color:var(--mc);fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;opacity:.95}
{C} a.mi:hover svg,{C} a.mi[aria-current="page"] svg{opacity:1;filter:drop-shadow(0 0 5px color-mix(in srgb,var(--mc) 55%,transparent))}
{C} a.mi[aria-current="page"]{text-decoration-color:var(--mc)!important}
{C} a.mi[aria-current="page"]::after{border-bottom-color:var(--mc)!important}
.mb{font-weight:700;letter-spacing:.01em}.mb-br{color:#fff}.mb-um{color:#9A6BFF}.mb-a{color:#FF4D5E}.mb-re{color:#FF9A3C}
:root[data-theme="light"] .mb-br,:root[data-tema="claro"] .mb-br{color:#151a22}
:root[data-theme="light"] .mb-um,:root[data-tema="claro"] .mb-um{color:#6A3FE0}
:root[data-theme="light"] .mb-a,:root[data-tema="claro"] .mb-a{color:#D92D45}
:root[data-theme="light"] .mb-re,:root[data-tema="claro"] .mb-re{color:#D9691A}
@media (prefers-color-scheme:light){:root:not([data-theme]):not([data-tema]) .mb-br{color:#151a22}:root:not([data-theme]):not([data-tema]) .mb-um{color:#6A3FE0}
:root:not([data-theme]):not([data-tema]) .mb-a{color:#D92D45}:root:not([data-theme]):not([data-tema]) .mb-re{color:#D9691A}}
"""


def link(chave, href, atual, ind="    "):
    _, rot, _, cor, ico = next(i for i in ITENS if i[0] == chave)
    on = chave == atual
    txt = NOME_BRUMARE if chave == "brumare" else rot
    cls = "mi on" if on else "mi"
    cur = ' aria-current="page"' if on else ""
    return (f'{ind}<a class="{cls}" href="{href}"{cur} style="--mc:{cor}"><svg viewBox="0 0 24 24" aria-hidden="true">{ico}</svg>'
            f'{txt}</a>')


def menu_app(atual, tutorial_href="tutorial.html"):
    """Links do cabeçalho do BrUMaRe (página e tutoriais)."""
    out = []
    for chave, _r, arq, _c, _i in ITENS:
        href = "./" if chave == "brumare" else tutorial_href if chave == "tutorial" else SITE + ("" if arq == "index.html" else arq)
        out.append(link(chave, href, atual))
    return "\n".join(out)


def aplicar_app(raiz):
    css = "<style id=\"menu-comum\">" + CSS.replace("{C}", "#links") + "#links{gap:18px}@media(max-width:1400px){.links{display:none!important}header.o .links{display:flex!important;position:absolute;top:64px;left:0;right:0;flex-direction:column;background:var(--bg2);padding:16px 28px;gap:14px;border-bottom:1px solid var(--line)}.bur{display:inline-grid!important}}</style>"
    for nome in sorted(os.listdir(raiz)):
        if not re.match(r"(index|tutorial(\.\w\w)?)\.html$", nome):
            continue
        p = os.path.join(raiz, nome)
        h = open(p, encoding="utf-8").read()
        atual = "brumare" if nome == "index.html" else "tutorial"
        th = re.search(r'<a class="on" href="([^"]+)" aria-current="page">Tutorial</a>', h) or re.search(r'href="(tutorial[^"]*\.html)"[^>]*>(?:<svg[^>]*>.*?</svg>)?Tutorial</a>', h)
        tref = th.group(1) if th else "tutorial.html"
        h = re.sub(r'(<div class="links" id="links">\n).*?(\n  </div>)', lambda m: m.group(1) + menu_app(atual, tref) + m.group(2), h, count=1, flags=re.S)
        h = re.sub(r'<style id="menu-comum">.*?</style>', "", h, flags=re.S)
        h = h.replace("</head>", css + "\n</head>", 1)
        open(p, "w", encoding="utf-8").write(h)
        print("menu:", nome)


if __name__ == "__main__":
    aplicar_app(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
