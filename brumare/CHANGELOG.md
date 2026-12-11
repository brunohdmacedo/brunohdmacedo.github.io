# Histórico de versões

## 3.0.6 — dezembro de 2026
- A página aparece antes das bibliotecas de gráficos (3,5 MB): Plotly e JSZip carregam com "defer" e, se o CDN falhar, vendor/reserva.js usa o segundo CDN ou as cópias de vendor/ (também abrindo o index.html direto do disco). Com o CDN fora do ar, no teste de celular do Lighthouse, a primeira pintura caiu de 17,0 s para 6,6 s.
- Fontes JetBrains Mono e Space Grotesk em WOFF2 só com os caracteres usados: 187 KB → 59 KB e 137 KB → 40 KB.
- Acessibilidade: contraste do tema claro dentro do WCAG AA (ciano, âmbar, botão ⚙ Controles, rodapé); links no meio do texto sublinhados; a área de arrastar arquivos tem o nome acessível igual ao texto que aparece.
- Site: a cópia do BrUMaRe leva as fontes e a reserva local do Plotly/JSZip (fim dos erros 404 em /brumare/vendor/).

## 3.0.5 — dezembro de 2026
- Foto do autor igual à do GitHub na aba Sobre (página, programa local e executável) e no painel 👤, com nome e vínculo; sem internet, ficam as iniciais.

## 3.0.4 — dezembro de 2026
- Menu igual no site brunohdmacedo.tech e no BrUMaRe (página, tutoriais e programa local): Início, Sobre, Pesquisa, Laboratório, BrUMaRe, Tutorial, Trajetória, Produção, GitHub e Contato, cada página com sua cor e seu ícone.
- BrUMaRe no menu com as cores do logo (Br, UM, a, Re), nos temas escuro e claro.
- Menu definido num só lugar (tools/menu.py, cópia em site/tools/menu_comum.py).

## 3.0.3 — dezembro de 2026
- Controles (Dados, janela, projeção…) num painel flutuante aberto pelo botão "⚙ Controles": a tela fica para os resultados.
- Botão 👤 ao lado da troca de tema abre um painel flutuante com visualizações, acessos e downloads (contadores públicos e downloads das versões no GitHub), o contato por e-mail e "Salvar na nuvem".
- Salvar na nuvem: os gráficos desenhados e um resumo vão para o Google Drive ou o OneDrive do usuário depois do login, cifrados no próprio computador com AES-256-GCM (chave PBKDF2-SHA-256 de uma senha só do usuário); também dá para salvar o arquivo cifrado no computador e abri-lo de volta.
- Contato: formulário que abre o e-mail do usuário já preenchido.

## 3.0.2 — dezembro de 2026
- Todos os programas da lista da 3.0.1: OpenMX (.out, .BANDDAT1/2, .DOS.Tetrahedron/.Gaussian), DFTB+ (band.out, detailed.out, geo_end.gen, dp_dos), CRYSTAL (saídas do SCF e do properties, BAND.DAT, DOSS.DAT, fort.25), WIEN2k (.struct, .scf, .energy, .spaghetti_ene, .klist_band, .dos1ev), GPAW (.gpw em tar e .gpw2/ULM, lidos sem o GPAW instalado, também na página), Wannier90 (.win, _band.dat, _band.kpt, .eig, -dos.dat, .wout), NWChem, Psi4 e xtb (moléculas).
- DOS do programa: a DOS que o próprio programa escreve (ABINIT _DOS, FHI-aims KS_DOS_total, Elk/exciting TDOS.OUT, OpenMX, DFTB+, CRYSTAL, Wannier90) aparece como curva tracejada ao lado da DOS do BrUMaRe, sem reescala; a linha de comando grava dos_programa.dat.
- Rótulos do caminho escritos pelo programa também no OpenMX (Band.kpath), no CRYSTAL (BAND) e no Wannier90 (kpoint_path).
- PDOS do WIEN2k (.dos*ev) e spin do OpenMX, WIEN2k, GPAW, NWChem e Psi4; spinores do OpenMX (NC) e do WIEN2k (energyso).
- Moléculas com números diferentes de orbitais nos dois spins (ex.: NWPW só com os ocupados) sem erro: o gap fica indefinido quando faltam os vazios.
- Citação (.bib) com OpenMX, DFTB+, CRYSTAL, WIEN2k, GPAW, Wannier90, NWChem, Psi4 e xtb.
- Testes com arquivos reais de todos os novos programas, conferindo valores com as saídas (gap do xtb, VBM do CRYSTAL, fort.25 contra DOSS.DAT) e a página contra o Python (136 testes).

## 3.0.1 — dezembro de 2026
- Novos programas: CP2K (.bs, .pdos, .out), ABINIT (.abo, um cálculo por dataset), FHI-aims (band*.out, control.in, geometry.in, saída e PDOS), Elk e exciting (EIGVAL.OUT, bandstructure.dat, PDOS_S*_A*.OUT, INFO.OUT, input.xml), Gaussian (.log, .fchk) e Molden.
- Um cálculo por pasta: a página e a linha de comando (brumare pasta/) reconhecem os arquivos pelo nome e pelo conteúdo.
- Rótulos de alta simetria escritos pelo próprio programa (CP2K, FHI-aims, exciting) no lugar dos automáticos.
- E_F sempre o do programa: FHI-aims soma o μ às bandas (que vêm como E − μ); Elk/exciting somam o EFERMI.OUT; ABINIT usa o do SCF no dataset de bandas.
- Spin colinear do Elk/exciting separado em up e down; spin–órbita (ocupação 1 por banda) contado certo nos gaps.
- Citação (.bib) com CP2K, ABINIT, FHI-aims, exciting, Elk, Gaussian e Molden.
- Testes com arquivos reais dos próprios programas e de bibliotecas abertas (tests/data/programas), conferindo os gaps com os das saídas e a página contra o Python (110 testes).

## 2.0.3 — dezembro de 2026
- Correção: o programa para computador não abria a janela no Windows (travava no WebView2 via pythonnet, sem erro).
- Janela nova: o Edge (Windows) ou o Chrome/Chromium (Linux) em modo aplicativo, sem barra de endereço; pywebview fica de reserva e o navegador padrão por último.
- Tudo local: páginas, bibliotecas e análise em Python servidas em 127.0.0.1, com chave de acesso; nenhum pedido à internet, nem a foto da aba Sobre.
- Versão de computador com cara de programa: selo "programa local · sem internet", menu só com BrUMaRe e Tutorial; links da internet abrem no navegador do sistema.
- Análise local: resultados ao lado dos arquivos (nunca na pasta do programa); janelas de abrir e salvar do próprio sistema.
- Windows portátil: na primeira vez oferece criar atalhos (ou `BrUMaRe.exe --atalhos`); o .zip portátil é o download recomendado.
- `--teste-janela` e `--motor auto|app|webview`; o GitHub testa a janela de verdade antes de publicar. Registro mais completo em brumare.log.

## 2.0.2 — dezembro de 2026
- Correção: no console do Windows (cp1252), o autoteste e o programa para computador paravam ao escrever planos como (1̄10).
- Publicação em um passo: Actions → "Publicar versão" pergunta a versão e publica PyPI, .exe e Release juntos.
- Release no GitHub com instalador, versão portátil (.zip), .whl e .tar.gz, e as notas do CHANGELOG.
- PyPI: versão já publicada é pulada em vez de dar erro 400.

## 2.0.1 — dezembro de 2026
- Caixa "Nível de Fermi em 0 eV" nas abas de bandas e DOS; desmarcada, sem ajuste (`--ef-zero` na linha de comando).
- Todos os gaps no topo das abas de bandas e DOS: efetivo (E_N+1 − E_N), total, direto mínimo, matriz hospedeira (E_CBM − E_VBM), puro e corrigido.
- Gap da matriz hospedeira pelas projeções (bandas com > 20 % no dopante = níveis de defeito), com a lista dos níveis no gap; também na Análise, na Comparação e no resumo.txt.
- Nova aba "Δρ em 2D e 3D": planos marcados ou digitados, ex. (110) e (-110), uma figura grande por plano.
- Abas em quatro grupos: eletrônica | estrutura e densidade | defeito e comparação | Análise, Teoria e Sobre (separadas, no fim).
- Gráfico de deslocamentos ao lado das opções da aba Defeito; opções 3D da Comparação numa coluna própria.
- Análise: coluna de rótulos sem quebra letra a letra; malha do SCF indicada como malha, não como caminho k.
- Visual do site: cores, fontes locais, cabeçalho, topo com bandas animadas; logos anteriores animadas (polvo e M) e descrição em forma de terminal.
- Correção: figuras de Δρ com muitos planos estouravam a pilha do JavaScript.
- Web, programa para computador, .exe e linha de comando na mesma versão.
- Histórico de todas as versões: `brumare --log` (ou `--log 1.3`) e aba Sobre.

## 1.52.00 — dezembro de 2026
Revisão com dados reais de MgH₂ puro e MgH₂:Cu (CASTEP), com foco em rigor físico.
- **Malha do SCF não vira "estrutura de bandas":** um .bands com os k-pontos da malha Monkhorst-Pack (não um caminho) é detectado (Python: `eh_malha`; página: `isMeshK`). As bandas, Bandas + DOS e bandas projetadas não são desenhadas; a DOS, o gap na malha e E_F continuam. Massas efetivas não são calculadas na malha.
- **Gap total com spin:** passa a ser min(CBM) − max(VBM) nas energias absolutas dos dois spins. Antes usava E − E_F de cada spin, o que dava gap negativo quando E_F↑ ≠ E_F↓ (momento de spin fixo; MgH₂:Cu: −0,017 eV → 0,367 eV).
- **Polarização em E_F:** "não definida" quando E_F está no gap dos dois spins (N(E_F) viria só do alargamento σ).
- **Massas efetivas:** valores acima de 5 mₑ são marcados como banda plana (nível localizado do defeito ou banda dobrada da supercélula), não massa de portador livre.
- **Δρ com rigor:** a diferença de densidade só é calculada com a mesma célula (|ΔL|/L ≤ 10⁻³); posições atômicas diferentes (> 0,02 Å fora do sítio do defeito) geram aviso explícito; a mesma densidade dos dois lados é recusada. `--diff-forcar` / "Forçar com células diferentes" calcula mesmo assim, marcado como não recomendado.
- **Separação dos cálculos pelo conteúdo:** uma densidade cujo número de elétrons não bate com o .bands do mesmo nome vira um cálculo separado, com aviso (ex.: a densidade de MgH₂:Cu salva como `mgh2.den_fmt`). Defeito, referência e Δρ são escolhidos pela composição (MgH₂:Cu × MgH₂) e as legendas usam a composição.
- **Referências:** `--gerar-referencias` também escreve `<seed>_densidade` (single point do próprio defeito para gravar a densidade) e fixa `SPIN` no .param (spin do cálculo original no defeito; 0 no hospedeiro).
- Abas Bandas/DOS escolhem por padrão o cálculo com caminho e projeções; a comparação usa ρ(defeito) − ρ(puro) como a aba de Δρ.
- Δρ: duas densidades idênticas (ex.: o .den_fmt e um CHGCAR convertido dele) são recusadas, e a aba lista os cálculos carregados sem densidade (ex.: MgH₂:Cu só com bandas).
- Arquivos carregados depois completam o cálculo de mesmo nome (ex.: `mgh2Cu.den_fmt` num segundo envio vai para `mgh2Cu`, com a estrutura dele) em vez de criar "mgh2Cu (2)" sem estrutura; `seed_CHGCAR` e `seed.CHGCAR` são reconhecidos (página e Python, que também lê CHGCAR sem nome padrão, como a saída do den2vasp); arquivos ignorados aparecem no aviso.
- Δρ bloqueada mostra o botão "Mostrar mesmo assim (prévia)"; figuras forçadas levam a marca "PRÉVIA" (página e Python).
- Comparação: DOS e bandas de cálculos com E_F↑ ≠ E_F↓ num eixo comum aos dois spins (antes cada spin era deslocado pelo seu E_F); malha do SCF fora do painel de bandas.
- Novas traduções (6 idiomas); `tools/densidade_teste.py` (par sintético só para o CI do Windows); 83 testes.

## 1.51.00 — dezembro de 2026
- **Diferença de densidade pronta para artigo:** Δρ = ρ(defeito) − ρ(puro) (ou o sentido inverso, `--diff-sign`) em mapas 2D nos planos (110) e (1̄10) que passam pelo defeito e em 3D (isosuperfícies ±iso e os mesmos planos coloridos por Δρ). Mesma escala de cor nos dois planos, contornos geométricos (cheio +, tracejado −), átomos do plano com rótulos da 1.ª camada, eixos em Å com as direções cristalográficas, painel (a)–(d) para artigo.
- Linha de comando: `brumare seed --puro puro.den_fmt` gera tudo em PNG/TIFF a 600 dpi, PDF e SVG, os dados de cada plano (.dat), malhas das isosuperfícies (.obj para Blender/ParaView), cena 3D interativa (.html), Δρ em CHGCAR para o VESTA e uma legenda sugerida em português e inglês. Opções `--diff-planes`, `--diff-lim`, `--diff-iso`, `--diff-box`, `--diff-janela`, `--diff-escala symlog`, `--diff-cmap`, `--diff-rotulos`, `--diff-elev/--diff-azim`, `--diff-dpi`, `--diff-formatos`.
- Site e programa: novo bloco "Figura para artigo (2D + 3D)" na aba de diferença de densidade, com os mesmos planos, escala e contornos, e exportação PNG 4× + SVG. O sentido padrão passa a ser ρ(defeito) − ρ(puro), igual ao Python.
- Cada plano sai em figura própria (2D e 3D) com cores azul–branco–vermelho vivas (padrão `vivo`; também bwr, RdBu, coolwarm), controle de contraste (`--diff-contraste` / menu *Contraste*) e, no site, botões PNG de alta resolução (escala 5), SVG e JPG em cada figura.
- Autoteste do programa instalado verifica as figuras 2D/3D; novo teste automatizado com Δρ conhecido (81 testes).

## 1.50.01 — novembro de 2026
- **Programa para Windows refeito e testado:** compilação em pasta (PyInstaller --onedir) com pythonnet/WebView2; autoteste e análises reais executados no próprio Windows do GitHub antes de gerar o instalador; registro de erros (`brumare.log`) e mensagens na tela; alternativa automática pelo navegador se faltar o WebView2.
- **Aba "Análise local"** (só no programa instalado, Windows, Linux e macOS): motor Python completo direto do disco, lotes de pastas, vários formatos, pastas recentes, "Salvar como" nativo e diagnóstico (`--diagnostico`, `--autoteste`).
- **Identificação pelo conteúdo:** cada cálculo é nomeado pelos átomos da célula (MgH₂:Ni, MgH₂:Cu, Fe₂O₃), com defeito provável em supercélulas; arquivos com o mesmo nome em pastas diferentes nunca se sobrescrevem; títulos automáticos nas figuras.
- **Nova identidade visual:** o polvo dentro da bruma, cada braço uma aplicação do sistema.

## 1.3.0 — novembro de 2026
- **Aba Zona de Brillouin** (site, aplicativo e `--zona-brillouin` na linha de comando): 1.ª zona por construção de Wigner–Seitz, tipo de rede pela forma da zona com tolerância de simetria, pontos e caminhos de Setyawan–Curtarolo, malhas Monkhorst–Pack e entradas prontas para CASTEP, VASP, Quantum ESPRESSO e SIESTA.
- **Simetria e estruturas:** grupo espacial, Wyckoff e células padronizadas pelo moyo (spglib) no site e no Python; leitura de CIF, POSCAR, .cell, XSF, QE e XYZ; biblioteca com 51 materiais da literatura; busca no COD; todas as 14 redes de Bravais (25 casos de Setyawan–Curtarolo), conferidas ponto a ponto contra o pymatgen.
- **Interface modernizada:** abas com ícones, notificações, tela de boas-vindas e atalhos de teclado (tecla ?).
- **PDF de teoria completa** (`docs/teoria/teoria-brumare.pdf`).
- **Bader com refinamento das bordas** (near-grid; Tang, Sanville e Henkelman, 2009): diferença média para o pybader cai de 0,013 para 0,0008 e por átomo. Na linha de comando é o padrão; o navegador mantém a atribuição on-grid, mais rápida.
- **Correção do gap:** tesoura (Δ informado ou gap de referência) e modelo empírico PBE → G₀W₀ (Morales-García, Valero e Illas, 2017), no site, no aplicativo e na linha de comando.
- **Nível de Fermi:** energias originais por padrão, com linha traço-ponto e valor de E_F; a opção E − E_F continua disponível.
- **Quantum ESPRESSO e ORCA:** leitura de `data-file-schema.xml` e de saídas `.out` (moléculas, com gap HOMO–LUMO e cálculos com spin).
- **Formatos de figura:** PNG, JPG, JXL (JPEG XL, sem perdas idêntico ao PNG), WEBP, SVG e "todos" (.zip); `--format` aceita vários e `--qualidade` ajusta JPG/WEBP/JXL.
- **Seis idiomas:** interface, tutorial (página e PDF), portfólio e ajuda `-h` em português, inglês, espanhol, francês, italiano e latim.
- **Testes automatizados** (pytest, 80 testes) e **comparação com pymatgen, sumo, sisl, cclib e pybader** (`tools/comparar_ferramentas.py`), executados por integração contínua.
- Nome oficial **BrUMaRe** (Brillouin-zone Utilities for Materials Research) e nova logo.

## 1.2.0
- Aplicativo de computador (mesma interface do site, offline), instalador para Windows e pacote `pip install brumare`.
- Leitura de VASP e SIESTA; comparação entre cálculos de programas diferentes; citação automática (.bib).

## 1.1.0 e anteriores
- Ferramenta web e script Python para CASTEP: bandas, DOS, PDOS, bandas projetadas, defeitos, termodinâmica e densidade de carga.
