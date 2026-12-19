# Relatório de Mudanças e Guia de Continuidade — `brunohdmacedo.github.io` (`brunohdmacedo.tech`)

> **Última atualização:** 18/12/2026  
> **Pasta local do repositório:** `/Users/brunomacedo/Documents/GitHub/brunohdmacedo.github.io`  
> **Uso:** Arquivo de handoff para continuar o trabalho em outro chat a partir exatamente do estado atual.

---

## 1. Contexto Rápido do Repositório & Git

- **Domínio:** `https://brunohdmacedo.tech` (GitHub Pages via `.github/workflows/static.yml`, que publica `.` inteiro).
- **Gerador do portfólio principal:** edite sempre os arquivos em `_fontes/` (`layout.html`, `paginas/*.html`, `i18n.tsv`, `log.txt`) e rode:
  ```bash
  python3 -B tools/montar_site.py --checar
  ```
  *(Use sempre `-B` para não recriar `tools/__pycache__/`.)*
- **Estado do Git no momento deste relatório:**
  - `HEAD` local: `d3e260b` (`versão 3.0.7`, 15/12/2026)
  - `origin/main` remoto: `88f62d3` (**5 commits à frente do `HEAD` local**: exclusão de `bruma/` e `castep/` + 3 atualizações automáticas de `data/citacoes.json` até 17/12/2026)
  - **Nenhum commit ou push foi feito automaticamente** — todas as mudanças abaixo estão *unstaged* no working tree.

---

## 2. O que JÁ foi feito no Site Principal (`brunohdmacedo.tech`)

### A) Alterações pré-existentes preservadas localmente
- **BrUMaRe atualizado localmente para 3.4.4** em `brumare/` (`index.html`, `tutorial*.html`, `CITATION.cff`, `brumare.bib`, `brumare-tutorial.tex`, `brumare/vendor/LEIAME.md` e `brumare/vendor/licencas/`).
- **Página Software** (`_fontes/paginas/software.html`, `software.html`, `assets/site.css`, `assets/js/site.js`, `_fontes/i18n.tsv`): guia de primeira abertura para Windows e macOS (`xattr -cr`) com botão Copiar em PT/EN/ES.
- **Histórico atualizado** em `_fontes/log.txt` e `data/log.json`.

### B) Auditoria e limpeza aplicada
- **Removidos:**
  - `bader.p` (~5,58 MB — arquivo sobrando de cálculo Bader)
  - `PUBLICAR.txt`, `.DS_Store`, `tools/__pycache__/`
  - **8 workflows quebrados/modelos em `.github/workflows/`:** `gatsby.yml`, `jekyll-docker.yml`, `jekyll-gh-pages.yml`, `jekyll.yml`, `nextjs.yml`, `npm-publish.yml`, `npm-publish-github-packages.yml`, `windows.yml`
  - **6 imagens órfãs em `assets/img/`:** `7.jpeg`, `7.jxl`, `og.png`, `tcc.jxl`, `ml.webp`, `ml.jxl`
- **Criado / atualizado:**
  - `.gitignore` (`.DS_Store`, `__pycache__/`, `*.py[cod]`)
  - Hash do Service Worker atualizado em `sw.js` via `python3 -B tools/montar_site.py`.
- **Mantidos intactos (por decisão explícita do dono):**
  - `cs/` inteiro (redesignado — ver seção 3)
  - `robenedet/` inteiro (linkado por `capivatech/index.html`)
  - `capivatech/`, `brumare/`, `_fontes/`, `tools/`, `data/`, `scripts/`, `assets/` (arquivos ativos) e os 4 workflows ativos (`static.yml`, `citacoes.yml`, `github.yml`, `snake.yml`).

---

## 3. O que JÁ foi feito no Site `cs/` (Redesign Avengers: Doomsday × X-Men '97 × CS2)

Todo o subsite `cs/` foi reestruturado em um único design system dinâmico, profissional e com a identidade do canal **`youtube.com/@brunohdmacedo`**:

### A) Nova Logo Oficial (SVG Vetorial)
- `cs/img/logo-bhs-doomsday.svg` — escudo chanfrado em titânio estilo armadura *Avengers: Doomsday*, brilho esmeralda (`#00FF85`), corte diagonal ouro *X-Men '97* (`#FFD60A`), asas CT (azul) / TR (laranja), textura *halftone* e monograma **BHS** sem erros de grafia (a logo antiga tinha `"GAMPLAY"`).
- `cs/img/logo-bhs-mark.svg` — brasão hexagonal vetorial usado como `favicon` e no *Corner Box* do cabeçalho em todas as páginas.

### B) CSS e JS Unificados (sem duplicação)
- `cs/style.css` — paleta unificada (Obsidian Titanium `#06090F` / `#101827`, Doomsday Emerald `#00FF85`, X-Men Gold `#FFD60A`, CT Optic Blue `#00A6FF`/`#00E5FF`, Marvel Red `#E62429`, TR Orange `#FF5E00`), bordas cel-shaded de nanquim, barra de progresso de scroll (`#scroll-progress`), reflexo metálico no hover, layout responsivo e suporte a `prefers-reduced-motion`.
- `cs/main.js` — motor único atendendo as 3 páginas:
  - barra de progresso de scroll;
  - canvas com hexágonos esmeralda + feixes cinéticos (pausa fora da tela e em Modo Calmo);
  - cópia universal (`[data-copy]`) com explosões HQ + toast;
  - contadores animados (`[data-count]`);
  - motor universal de carrosséis (`[data-carousel]`) sem scripts inline;
  - **Sala de Perigo Tática** (`index.html`: seletor de mapas Mirage, Inferno, Dust 2, Anubis + comandos CS2);
  - **Dossiê Tático Interativo da ECLYPSE** (`eclypse.html`);
  - abas de mídia com carregamento sob demanda dos iframes e `parent=brunohdmacedo.tech` corrigido na Twitch;
  - **Modo Calmo (`FX`)** persistido em `localStorage`.
- **Duplicados removidos dentro de `cs/`:** `cs/css/`, `cs/js/` e `cs/particles.js`.

### C) As 3 Páginas Oficiais Unificadas
1. `cs/index.html` — Hub principal `BHS CS2 · @brunohdmacedo` (Hero CT/TR + nova logo, Sagas do Canal, Sorteios & Metas, Cofre de Cupons + 4 Parceiros com vídeos/GIFs locais, Preview ECLYPSE, Sala de Perigo Tática, Vídeos/Shorts/Lives em abas e Redes Sociais).
2. `cs/sorteios.html` — Central de Sorteios no mesmo layout (Metas 1K→10K, banner local `img/sorteio.webp` substituindo URL expirável do Facebook, Carrossel 1 CSGO-SKINS com as 4 skins e links 3D, Carrossel 2 Gleam com as 2 skins e links 3D, Passo a Passo, 2 widgets Gleam `#gleam` preservados, Parceiros e Ganhadores `MrB1SK3L4` e `nordeste_12`).
3. `cs/eclypse.html` — Página do time no mesmo layout usando `capatime.webp` e `capatime2.webp` (corrigindo o `banner.jpg` quebrado), Filosofia, Estatísticas animadas (`50+`, `75%`, `15`, `100%`), Parceiros, Redes Sociais e **Line-up + Dossiê Interativo** calibrado conforme pedido:

| Jogador | Função | Barra no Card | Mira | Tática | Clutch | Utilitário |
|---|---|---:|---:|---:|---:|---:|
| **Snowy** | Rifler · Star *(melhor do time)* | **96%** | 96 | 92 | 95 | 92 |
| **BHS** | IGL / Rifler *(um pouco acima dos demais)* | **90%** | 87 | 95 | 89 | 92 |
| **E-BOLA** | AWPer | **87%** | 89 | 85 | 87 | 85 |
| **JLDourado** | Entry Fragger | **87%** | 89 | 84 | 86 | 86 |
| **Bills** | Support / Rising | **86%** | 85 | 86 | 85 | 89 |

### D) Validações já executadas
- `0` links internos quebrados em `cs/index.html`, `cs/sorteios.html`, `cs/eclypse.html` e `cs/style.css`.
- `0` referências legadas (`@CanaldoBHS`, `fbcdn.net`, `banner.jpg`, `img/favicon.png`).
- `node --check cs/main.js` passou sem erros.

---

## 4. O que AINDA falta fazer (Backlog para o Próximo Chat)

### Prioridade Alta — Site Principal (`brunohdmacedo.tech`)
1. **Restaurar `data/github.json`:** foi zerado por acidente no commit `d3e260b` (`{"atualizado": null, "fonte": "vazio", "perfil": {}, "repos": []}`). Restaurar do commit `7f3741b` (ou rodar manualmente o workflow **Atualizar GitHub** após o push).
2. **Atualizar versão (`3.0.7` → `3.4.4`) e programas (`4–5` → `21`) do BrUMaRe** nas páginas do portfólio:
   - `_fontes/paginas/inicio.html` (linhas 32 e 58)
   - `_fontes/paginas/software.html` (linhas 41 e 43)
   - `_fontes/paginas/producao.html` (linha 11)
   - `_fontes/paginas/sobre.html`
   - `_fontes/i18n.tsv` (linhas 46, 51, 74, 318, 367)
   - `tools/montar_site.py` (linha 38 — descrição meta)
   - `capivatech/index.html` (linhas 128, 168, 186)
   - Rodar `python3 -B tools/montar_site.py --checar` após editar.
3. **Gerar ícones ausentes em `brumare/assets/`:** `brumare/index.html` e `brumare/tutorial*.html` referenciam `assets/brumare-64.png` e `assets/brumare-256.png`, que ainda não existem em `brumare/assets/` (gerar a partir de `brumare/assets/brumare-512.png`).
4. **Sincronizar com `origin/main`, commitar e publicar:**
   - Integrar os 5 commits de `origin/main` (`88f62d3`) **mantendo o `data/citacoes.json` mais recente do remoto (17/12)** e mantendo `bruma/` e `castep/` removidos.
   - Fazer commit e `git push`, conferindo o deploy no GitHub Actions (`static.yml`).

### Melhorias Futuras Opcionais
5. **Site `cs/` — Automação de vídeos do YouTube:** criar script Python + GitHub Action lendo o feed RSS de `youtube.com/@brunohdmacedo` para atualizar automaticamente os últimos vídeos e Shorts em `cs/videos.json`.
6. **Site `cs/` — Logo raster opcional:** se desejar uma versão ilustrada PNG/WebP além da SVG atual (`cs/img/logo-bhs-doomsday.svg`), gerar via `image-generator` quando o servidor não estiver em HTTP 503.
7. **Limpezas opcionais:** avaliar remoção de `ads.txt` (se não usar AdSense), `CITACOES.md`, e arquivos legados dentro de `brumare/` (`bruma-logo-claro.*`, `manual-brumare.pdf`, `vendor/fonts/SpaceGrotesk.woff2`).

---

## 5. Regras e Cuidados para o Próximo Chat

- **NÃO remover `cs/` nem `robenedet/`** — o dono quer ambos mantidos no repositório.
- **Sempre editar `_fontes/`** para mudanças nas páginas principais do portfólio e regerar com `python3 -B tools/montar_site.py --checar`.
- **Não sobrescrever `data/citacoes.json` do `origin/main`** com uma cópia mais antiga ao sincronizar.
- **Antes de publicar (`git push`):** lembre que `static.yml` publica a raiz `.` inteira — se não quiser que este arquivo fique acessível em `https://brunohdmacedo.tech/RELATORIO_MUDANCAS.md`, adicione-o ao `.gitignore` ou remova-o quando terminar as próximas mudanças.
