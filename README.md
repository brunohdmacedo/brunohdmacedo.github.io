# brunohdmacedo.tech

Portfólio de **Bruno Macedo** (Engenharia Física e mestrado em Física Aplicada, UNILA) e página do **BrUMaRe**, publicados pelo GitHub Pages.

## Estrutura

```
index.html sobre.html pesquisa.html laboratorio.html
software.html trajetoria.html producao.html contato.html 404.html
                        páginas geradas: não edite à mão, edite _fontes/
_fontes/layout.html     cabeçalho, menu, rodapé (frase em latim e agradecimento)
_fontes/paginas/        o conteúdo de cada página, em português
_fontes/i18n.tsv        traduções  pt ¦ en ¦ es  (uma linha por texto)
_fontes/i18n_motor.js   troca de idioma no navegador
tools/montar_site.py    junta tudo e gera as páginas e assets/js/i18n.js
assets/site.css         estilo (tema escuro e claro)
assets/js/site.js       navegação sem recarregar, tema, idioma, filtros, citações, diagrama de bandas dos cabeçalhos
assets/js/campo.js      densidade do MgH₂ com dopante na página inicial (ilustração qualitativa)
assets/js/cristal.js    supercélula 3D de MgH₂ na página de pesquisa
assets/js/lab.js        as seis simulações do Laboratório
assets/img/             fotos (WebP/JPEG e JXL)
brumare/                BrUMaRe: ferramenta, tutoriais, PDFs, teoria e módulos (vendor/)
bruma/  castep/         redirecionamentos dos endereços antigos para /brumare/
cs/  capivatech/  robenedet/
data/citacoes.json      citações (atualizado automaticamente)
data/github.json        repositórios do GitHub (atualizado toda semana por scripts/atualizar_github.py)
scripts/                atualizador de citações
.github/workflows/      static.yml (publicação), citacoes.yml (citações, toda segunda-feira)
CNAME · robots.txt · sitemap.xml · ads.txt · googleea98cecbf58918b7.html
```

## Mudar um texto

1. Edite `_fontes/paginas/<página>.html`.
2. Se o texto é novo, acrescente a linha em `_fontes/i18n.tsv` com inglês e espanhol.
3. Rode `python tools/montar_site.py --checar`: ele gera as páginas e lista o que ficou sem tradução (nomes próprios e títulos de artigos ficam como estão, de propósito).
4. Faça commit das fontes e das páginas geradas.

Para ver no computador: `python -m http.server` na pasta e abra http://localhost:8000. Aberto direto do arquivo (file://) o site funciona, mas a navegação sem recarregar fica desligada.

## Manutenção

- **BrUMaRe:** gerado a partir do repositório do programa (`tools/copiar_para_site.sh`); não edite `brumare/` à mão.
- **Citações:** `citacoes.yml` usa os segredos `SERPAPI_KEY` e `SERPAPI_AUTHOR_ID` (opcionais) e grava `data/citacoes.json`; o `static.yml` republica em seguida. Detalhes em `CITACOES.md`.
- **Idiomas:** o portfólio está em português, inglês e espanhol. Os tutoriais do BrUMaRe têm também francês, italiano e latim.
- **Acessibilidade:** as animações param com "reduzir movimento" do sistema; tudo funciona com teclado.
