# Histórico de versões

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
