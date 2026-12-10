#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2025-2026 Bruno Henrique Dourado Macedo
# BrUMaRe: Brillouin-zone Utilities for Materials Research - https://github.com/brunohdmacedo/brumare
"""BrUMaRe para computador (Windows .exe, Linux e macOS).

A interface do site numa janela nativa, sem internet, com recursos que só um programa local pode ter:
  * aba "Análise local": o motor Python completo (Bader refinado, simetria, zona de Brillouin,
    vários formatos de figura, lotes de pastas) lendo direto do disco, sem limite de memória do navegador;
  * salvamento nativo ("Salvar como") de figuras e dados; pastas recentes; painel de diagnóstico;
  * registro de erros em brumare.log e mensagens na tela em vez de falhas silenciosas.

    brumare-gui                  janela nativa (Edge WebView2 no Windows; Qt/GTK no Linux; WebKit no macOS)
    brumare-gui --navegador      a mesma interface no navegador padrão (servida em 127.0.0.1)
    brumare-gui --diagnostico    versões, motor gráfico, dependências e pastas usadas
    brumare-gui --autoteste      verifica a instalação sem abrir janela (código de saída 0 = tudo certo)
"""
import argparse, base64, contextlib, functools, http.server, io, json, logging, os, platform, queue, subprocess, sys, threading, time, traceback, urllib.request, webbrowser

BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import brumare  # noqa: E402
from brumare_app import web_dir  # noqa: E402

TITULO = f"{brumare.NOME} {brumare.VERSAO}"
DADOS = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "BrUMaRe" if sys.platform.startswith("win") else ".brumare")
os.makedirs(DADOS, exist_ok=True)
LOG = os.path.join(DADOS, "brumare.log")
logging.basicConfig(filename=LOG, level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8")
log = logging.getLogger("brumare")
logging.getLogger("pywebview").setLevel(logging.DEBUG)     # erros da janela nativa (WebView2, pythonnet) também vão para o registro
try:                                                       # queda nativa (DLL, .NET): o rastro fica no registro
    import faulthandler
    _FH = open(LOG, "a", encoding="utf-8"); faulthandler.enable(_FH)
except Exception:
    pass
ESPERA_JANELA = 40                                         # s até a janela nativa carregar; depois disso, abre no navegador
CONFIG = os.path.join(DADOS, "config.json")


def aviso(titulo, texto):
    """Mensagem visível mesmo no .exe sem console."""
    log.warning("%s: %s", titulo, texto)
    try:
        if sys.platform.startswith("win"):
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, texto, titulo, 0x40)
            return
    except Exception:
        pass
    print(f"\n[{titulo}] {texto}\n", file=sys.stderr)


def _excecao(tipo, valor, tb):
    log.error("erro não tratado:\n%s", "".join(traceback.format_exception(tipo, valor, tb)))
    aviso(f"{TITULO}: erro", f"{tipo.__name__}: {valor}\n\nDetalhes em:\n{LOG}")
sys.excepthook = _excecao


def cfg_ler():
    try:
        return json.load(open(CONFIG, encoding="utf-8"))
    except Exception:
        return {"recentes": [], "ultima_pasta": os.path.expanduser("~")}


def cfg_gravar(c):
    try:
        json.dump(c, open(CONFIG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception as e:
        log.warning("config: %s", e)


def icone():
    for p in (os.path.join(BASE, "assets", "brumare-256.png"), os.path.join(web_dir(), "assets", "brumare-512.png")):
        if os.path.isfile(p):
            return p
    return None


TOKEN = base64.urlsafe_b64encode(os.urandom(18)).decode().rstrip("=")   # só a janela aberta por este processo conhece
VIVO = {"t": 0.0}                                                         # último sinal de vida da página


class _Silencioso(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".mjs": "text/javascript",
                      ".wasm": "application/wasm", ".json": "application/json", ".svg": "image/svg+xml", ".jxl": "image/jxl", ".webp": "image/webp"}

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_OPTIONS(self):                       # sem CORS: outras páginas não falam com a API local
        self.send_response(403); self.end_headers()

    def do_POST(self):
        """API local: POST /api/<função> {"args": [...]} com o cabeçalho X-BrUMaRe-Token. Tudo roda nesta máquina."""
        nome = self.path.split("?")[0].rsplit("/", 1)[-1]
        if not self.path.startswith("/api/") or self.headers.get("X-BrUMaRe-Token") != TOKEN:
            self.send_response(403); self.end_headers(); return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            args = (json.loads(self.rfile.read(n) or b"{}") or {}).get("args") or []
            if nome == "vivo":
                VIVO["t"] = time.time(); r = True
            elif nome.startswith("_") or not callable(getattr(API, nome, None)):
                raise AttributeError(f"função desconhecida: {nome}")
            else:
                r = getattr(API, nome)(*args)
            corpo = json.dumps({"r": r}, ensure_ascii=False).encode("utf-8"); self.send_response(200)
        except Exception as e:
            log.error("API %s falhou:\n%s", nome, traceback.format_exc())
            corpo = json.dumps({"erro": f"{type(e).__name__}: {e}"}, ensure_ascii=False).encode("utf-8"); self.send_response(500)
        self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(corpo)))
        self.end_headers(); self.wfile.write(corpo)


def servidor_local(porta=0):
    """Serve brumare_app/web em 127.0.0.1 (só esta máquina). Devolve (servidor, url)."""
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", porta), functools.partial(_Silencioso, directory=web_dir()))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/index.html#api={TOKEN}"


def webview2_instalado():
    """Windows: o runtime Edge WebView2 está presente? (chave de registro oficial)."""
    if not sys.platform.startswith("win"):
        return True
    try:
        import winreg
        guid = r"{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
        for raiz, sub in ((winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{guid}"),
                          (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{guid}"),
                          (winreg.HKEY_CURRENT_USER, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{guid}")):
            try:
                with winreg.OpenKey(raiz, sub) as k:
                    v, _ = winreg.QueryValueEx(k, "pv")
                    if v and v != "0.0.0.0":
                        return True
            except OSError:
                continue
    except Exception:
        return True
    return False


# ---------------------------------------------------------------- análise local (motor Python completo)
class Trabalho:
    def __init__(self):
        self.linhas, self.estado, self.saida, self.erro, self.inicio = [], "rodando", "", "", time.time()


class _Fila(io.TextIOBase):
    def __init__(self, t):
        self.t = t

    def write(self, s):
        for l in s.splitlines():
            if l.strip():
                self.t.linhas.append(l)
        return len(s)


_TK_TRAVA = threading.Lock()


def _tk_dialogo(tipo, inicial="", nome=""):
    """Janela de 'abrir pasta', 'abrir arquivos' ou 'salvar como' do próprio sistema, via Tk (sem pywebview)."""
    res = {}

    def f():
        import tkinter as tk
        from tkinter import filedialog
        r = tk.Tk(); r.withdraw()
        try:
            r.attributes("-topmost", True); r.update()
            ini = inicial if inicial and os.path.isdir(inicial) else None
            if tipo == "pasta":
                v = filedialog.askdirectory(parent=r, initialdir=ini, mustexist=True, title=f"{TITULO}: escolher pasta"); res["v"] = [v] if v else []
            elif tipo == "arquivos":
                res["v"] = list(filedialog.askopenfilenames(parent=r, initialdir=ini, title=f"{TITULO}: escolher arquivos"))
            else:
                res["v"] = filedialog.asksaveasfilename(parent=r, initialdir=ini, initialfile=nome, title=f"{TITULO}: salvar como") or ""
        finally:
            r.destroy()
    with _TK_TRAVA:
        t = threading.Thread(target=f, daemon=True); t.start(); t.join()
    return res.get("v", [] if tipo != "salvar" else "")


class Api:
    """Funções chamadas pela página (window.pywebview.api.*), pela ponte do pywebview ou por HTTP local (/api/...)."""
    def __init__(self):
        self.trabalhos, self._trava, self.janela = {}, threading.Lock(), None

    # -- identificação e diagnóstico
    def info(self):
        return {"versao": brumare.VERSAO, "nome": brumare.NOME, "desktop": True, "log": LOG, "dados": DADOS}

    def diagnostico(self):
        return diagnostico_dict()

    # -- arquivos
    def escolher_pasta(self):
        c = cfg_ler()
        if self.janela is None:
            return _tk_dialogo("pasta", c.get("ultima_pasta", ""))
        import webview
        r = self.janela.create_file_dialog(webview.FOLDER_DIALOG, directory=c.get("ultima_pasta", ""))
        return list(r) if r else []

    def escolher_arquivos(self):
        c = cfg_ler()
        if self.janela is None:
            return _tk_dialogo("arquivos", c.get("ultima_pasta", ""))
        import webview
        r = self.janela.create_file_dialog(webview.OPEN_DIALOG, directory=c.get("ultima_pasta", ""), allow_multiple=True)
        return list(r) if r else []

    def salvar(self, nome, b64):
        """Salvamento nativo: 'Salvar como', lembrando a última pasta."""
        c = cfg_ler(); pasta = c.get("pasta_salvar") or os.path.join(os.path.expanduser("~"), "Downloads")
        if self.janela is None:
            r = _tk_dialogo("salvar", pasta, nome)
        else:
            import webview
            r = self.janela.create_file_dialog(webview.SAVE_DIALOG, directory=pasta if os.path.isdir(pasta) else "", save_filename=nome)
        if not r:
            return ""
        dest = r if isinstance(r, str) else r[0]
        with open(dest, "wb") as f:
            f.write(base64.b64decode(b64))
        c["pasta_salvar"] = os.path.dirname(dest); cfg_gravar(c); log.info("salvo: %s", dest)
        return dest

    def recentes(self):
        return [p for p in cfg_ler().get("recentes", []) if os.path.exists(p)]

    def abrir_pasta(self, caminho):
        try:
            if sys.platform.startswith("win"):
                os.startfile(caminho)  # noqa
            elif sys.platform == "darwin":
                subprocess.Popen(["open", caminho])
            else:
                subprocess.Popen(["xdg-open", caminho])
            return True
        except Exception as e:
            log.warning("abrir pasta: %s", e); return False

    # -- análise
    def analisar(self, alvos, opcoes):
        """Roda o motor da linha de comando (brumare.main) para cada alvo, num processo de fundo."""
        if self._trava.locked():
            return {"erro": "Já há uma análise em andamento. Aguarde terminar."}
        tid = str(int(time.time() * 1000)); t = self.trabalhos[tid] = Trabalho()
        c = cfg_ler(); c["recentes"] = ([a for a in alvos] + [r for r in c.get("recentes", []) if r not in alvos])[:10]
        c["ultima_pasta"] = os.path.dirname(alvos[0]) if alvos else c.get("ultima_pasta"); cfg_gravar(c)
        threading.Thread(target=self._rodar, args=(t, list(alvos), dict(opcoes or {})), daemon=True).start()
        return {"id": tid}

    def _rodar(self, t, alvos, o):
        with self._trava:
            saida_raiz = o.get("saida") or ""
            try:
                for alvo in alvos:
                    alvo = os.path.abspath(alvo)
                    pasta, nome = (alvo, None) if os.path.isdir(alvo) else (os.path.dirname(alvo), os.path.basename(alvo))
                    ext = os.path.splitext(nome or "")[1].lower()
                    argv = []
                    if ext in (".cif", ".vasp", ".xsf", ".xyz", ".extxyz", ".pwi") or (nome or "").upper() in ("POSCAR", "CONTCAR"):
                        argv = ["--estrutura", alvo]
                    else:
                        try:                                 # .abo, .log, .fchk, .molden, saída do ORCA, vasprun.xml: o próprio arquivo
                            direto = brumare.detect_code(alvo) in ("novo", "orca", "qe", "vasp")
                        except Exception:
                            direto = False
                        seed = alvo if os.path.isdir(alvo) or direto else os.path.splitext(alvo)[0]
                        argv = [seed]
                        if o.get("elementos"): argv += ["-e", o["elementos"]]
                        if o.get("emin") not in (None, ""): argv += ["--emin", str(o["emin"])]
                        if o.get("emax") not in (None, ""): argv += ["--emax", str(o["emax"])]
                        if o.get("zona_brillouin"): argv += ["--zona-brillouin"]
                        if o.get("ef_zero"): argv += ["--ef-zero"]
                        if o.get("gap_corr") and o["gap_corr"] != "nenhuma": argv += ["--gap-corr", o["gap_corr"]] + (["--gap-ref", str(o["gap_ref"])] if o.get("gap_ref") else [])
                    if o.get("formatos"): argv += ["--format", ",".join(o["formatos"])]
                    if o.get("dpi"): argv += ["--dpi", str(o["dpi"])]
                    out = (os.path.join(saida_raiz, os.path.splitext(os.path.basename(alvo.rstrip("/\\")))[0] + "_brumare") if saida_raiz
                           else os.path.splitext(alvo.rstrip("/\\"))[0] + "_plots")      # ao lado dos arquivos, nunca na pasta do programa
                    argv += ["--outdir", out]
                    t.linhas.append(f"▶ brumare {' '.join(argv)}"); log.info("análise: %s", argv)
                    with contextlib.redirect_stdout(_Fila(t)), contextlib.redirect_stderr(_Fila(t)):
                        brumare.main(argv)
                    t.saida = out
                t.estado = "ok"; t.linhas.append(f"✔ concluído em {time.time() - t.inicio:.1f} s")
            except SystemExit as e:
                t.estado = "ok" if not e.code else "erro"; t.erro = "" if not e.code else f"código {e.code}"
            except Exception as e:
                t.estado, t.erro = "erro", f"{type(e).__name__}: {e}"; t.linhas.append("✖ " + t.erro)
                log.error("análise falhou:\n%s", traceback.format_exc())

    def abrir_url(self, url):
        """Links da internet saem da janela do programa e abrem no navegador do sistema."""
        if isinstance(url, str) and url.startswith(("https://", "http://")) and "127.0.0.1" not in url.split("/")[2]:
            webbrowser.open(url); return True
        return False

    def vivo(self):
        VIVO["t"] = time.time(); return True

    def progresso(self, tid, desde=0):
        t = self.trabalhos.get(tid)
        if not t:
            return {"estado": "desconhecido", "linhas": [], "n": 0}
        return {"estado": t.estado, "linhas": t.linhas[desde:], "n": len(t.linhas), "saida": t.saida, "erro": t.erro, "tempo": round(time.time() - t.inicio, 1)}


API = Api()


# ---------------------------------------------------------------- diagnóstico e autoteste
def diagnostico_dict():
    d = {"BrUMaRe": brumare.VERSAO, "Python": platform.python_version(), "Sistema": f"{platform.system()} {platform.release()} ({platform.machine()})",
         "Executável": "sim (.exe)" if getattr(sys, "frozen", False) else "não (Python)", "Interface": web_dir(), "Registro": LOG}
    for m in ("numpy", "matplotlib", "scipy", "skimage", "webview", "moyopy", "imagecodecs", "PIL"):
        try:
            mod = __import__(m); d[m] = getattr(mod, "__version__", "ok")
        except Exception as e:
            d[m] = f"ausente ({type(e).__name__})"
    d["WebView2"] = ("presente" if webview2_instalado() else "AUSENTE: instale o Microsoft Edge WebView2 Runtime") if sys.platform.startswith("win") else "não se aplica"
    return d


def _autoteste_diferenca(pasta):
    """Rutilo 2x2x2 sintetico: Delta rho gaussiano no sitio central; gera as figuras para artigo e confere os arquivos."""
    import numpy as np
    a_, c_, u = 4.50, 3.01, 0.304
    base = [("Mg", 0, 0, 0), ("Mg", .5, .5, .5), ("H", u, u, 0), ("H", 1 - u, 1 - u, 0), ("H", .5 + u, .5 - u, .5), ("H", .5 - u, .5 + u, .5)]
    f, sp = [], []
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for s_, x, y, z in base:
                    f.append([(x + i) / 2, (y + j) / 2, (z + k) / 2]); sp.append(s_)
    sp[6 * 7 + 1] = "Fe"                      # Mg do sitio (3/4, 3/4, 3/4) da supercelula vira Fe
    L = np.diag([2 * a_, 2 * a_, 2 * c_]); f = np.array(f); cnt, lab = {}, []
    for s_ in sp:
        cnt[s_] = cnt.get(s_, 0) + 1; lab.append(f"{s_}{cnt[s_]}")
    st = dict(lat=L, f=f, sp=sp, label=lab, count=cnt, V=float(np.linalg.det(L)), masses={}, castep=dict(E={}, forces=None, info={}), name="autoteste")
    n = [36, 36, 24]; G = dict(lat=L, n=n, V=st["V"])
    fr = np.indices(n).reshape(3, -1).T / np.array(n) - f[sp.index("Fe")]; fr -= np.round(fr)
    arr = (0.3 * np.exp(-np.linalg.norm(fr @ L, axis=1) ** 2 / 0.5)).reshape(n)
    A = argparse.Namespace(hkl_base="base", diff_planes="1 1 0; -1 1 0", diff_formatos="png", diff_dpi=100, diff_passo=0.08, rmax_diff=4.0)
    out = lambda nm: os.path.join(pasta, f"autoteste_{nm}")
    brumare.diff_figures("autoteste", A, G, st, arr, out, 1.0)
    return all(os.path.isfile(out(f"diferenca_{x}")) for x in ("figura_artigo.png", "plano_110.png", "plano_m110.png", "3d_planos.png", "legenda.txt"))


def autoteste():
    """Verificação sem janela (usada no GitHub Actions do Windows). Devolve 0 se tudo funcionar."""
    ok = True
    def chk(nome, cond, extra=""):
        nonlocal ok; ok &= bool(cond); linha = f"  [{'OK' if cond else 'FALHOU'}] {nome}{(': ' + extra) if extra else ''}"
        print(linha); log.info("autoteste %s", linha.strip())          # no .exe sem console, o registro mostra o resultado
    print(f"Autoteste do {TITULO}")
    chk("interface presente", os.path.isfile(os.path.join(web_dir(), "index.html")), web_dir())
    srv, url = servidor_local()
    try:
        for rel in ("index.html", "vendor/brumare-moyo.js", "vendor/brumare-jxl.js"):
            try:
                n = len(urllib.request.urlopen(url.replace("index.html", rel), timeout=10).read()); chk(f"servidor local entrega {rel}", n > 1000, f"{n} bytes")
            except Exception as e:
                chk(f"servidor local entrega {rel}", False, str(e))
    finally:
        srv.shutdown()
    try:
        Z = brumare.bz_compute(brumare.bz_rede_texto("fcc 5.431")); chk("motor de análise (zona de Brillouin CFC: 14 faces)", len(Z["faces"]) == 14)
    except Exception as e:
        chk("motor de análise", False, str(e))
    try:
        import moyopy  # noqa
        st = dict(lat=brumare.bz_lat_par(5.431, 5.431, 5.431, 90, 90, 90), f=[[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0], [.25, .25, .25], [.25, .75, .75], [.75, .25, .75], [.75, .75, .25]], sp=["Si"] * 8)
        chk("simetria (Si = grupo 227)", brumare.simetria(st)["numero"] == 227)
    except Exception as e:
        chk("simetria (moyopy)", False, str(e))
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig = plt.figure(); b = io.BytesIO(); fig.savefig(b, format="png"); plt.close(fig); chk("figuras (matplotlib)", b.tell() > 100)
    except Exception as e:
        chk("figuras (matplotlib)", False, str(e))
    try:
        import tempfile
        chk("diferença de densidade: figuras 2D (110)/(1̄10) e 3D", _autoteste_diferenca(tempfile.mkdtemp(prefix="brumare_dif_")))
    except Exception as e:
        chk("diferença de densidade: figuras 2D e 3D", False, f"{type(e).__name__}: {e}")
    try:
        import webview  # noqa
        chk("janela nativa (pywebview)", True, getattr(webview, "__version__", "ok"))
    except Exception as e:
        chk("janela nativa (pywebview)", False, str(e))
    if sys.platform.startswith("win"):
        print(f"  [INFO] WebView2: {'presente' if webview2_instalado() else 'ausente (o programa abrirá no navegador)'}")
    print("RESULTADO:", "tudo certo" if ok else "há falhas (veja acima)"); log.info("autoteste: %s", "tudo certo" if ok else "FALHAS")
    return 0 if ok else 1


# ---------------------------------------------------------------- janela e navegador
def tamanho_janela(webview):
    try:
        sc = webview.screens[0]; sw, sh = int(sc.width), int(sc.height)
    except Exception:
        return 1440, 920, False
    return max(800, min(int(sw * 0.85), 2560)), max(600, min(int(sh * 0.88), 1600)), sw <= 1366


def no_navegador(porta=0, motivo="", idioma=None):
    srv, url = servidor_local(porta)
    if idioma:
        url = url.replace("index.html#", f"index.html?lang={idioma}#")
    log.info("modo navegador: %s (%s)", url, motivo)
    if motivo:
        aviso(TITULO, f"Abrindo no navegador padrão.\n\nMotivo: {motivo}\n\nEndereço: {url}")
    webbrowser.open(url)
    try:
        import tkinter as tk
        r = tk.Tk(); r.title(TITULO)
        tk.Label(r, text=f"O {brumare.NOME} está aberto no navegador:\n{url}\n\nFeche esta janela para encerrar.", padx=24, pady=18).pack()
        tk.Button(r, text="Abrir de novo no navegador", command=lambda: webbrowser.open(url)).pack(pady=(0, 6))
        tk.Button(r, text="Encerrar", command=r.destroy).pack(pady=(0, 16)); r.mainloop()
    except Exception:
        print(f" {TITULO}: {url}\n Pressione Ctrl+C para encerrar.")
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
    srv.shutdown()


def _mensagem(texto):
    """Caixa de mensagem que funciona fora da linha principal (Windows) ou só registra."""
    log.info("mensagem: %s", texto.replace("\n", " "))
    if sys.platform.startswith("win"):
        try:
            import ctypes; ctypes.windll.user32.MessageBoxW(0, texto, TITULO, 0x40 | 0x40000)
        except Exception:
            pass


def criar_atalhos(perguntar=False):
    """Windows, versão portátil: atalhos do BrUMaRe no menu Iniciar e na Área de Trabalho (sem instalador)."""
    if not (sys.platform.startswith("win") and getattr(sys, "frozen", False)):
        print("Atalhos: só no BrUMaRe.exe para Windows."); return 1
    exe = sys.executable
    if perguntar:
        c = cfg_ler()
        if c.get("atalhos_perguntado") or "Program Files" in exe:
            return 0
        c["atalhos_perguntado"] = True; cfg_gravar(c)
        import ctypes
        if ctypes.windll.user32.MessageBoxW(0, f"Criar atalhos do {brumare.NOME} no menu Iniciar e na Área de Trabalho?\n\n{exe}", TITULO, 0x04 | 0x20 | 0x40000) != 6:
            return 0
    ps = ("$s=New-Object -ComObject WScript.Shell; foreach($d in @([Environment]::GetFolderPath('Programs'),[Environment]::GetFolderPath('Desktop'))){"
          f"$l=$s.CreateShortcut((Join-Path $d 'BrUMaRe.lnk'));$l.TargetPath='{exe}';$l.WorkingDirectory='{os.path.dirname(exe)}';$l.IconLocation='{exe},0';$l.Save()}}")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], creationflags=0x08000000, capture_output=True, text=True)
    log.info("atalhos: código %s %s", r.returncode, (r.stderr or "").strip()[:300]); return r.returncode


def _app_navegadores():
    """Edge, Chrome ou Chromium instalados: abrem a interface como janela própria (--app), sem barra de endereço."""
    achados = []
    if sys.platform.startswith("win"):
        try:
            import winreg
            for exe in ("msedge.exe", "chrome.exe"):
                for raiz in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                    try:
                        with winreg.OpenKey(raiz, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{exe}") as k:
                            achados.append(winreg.QueryValueEx(k, "")[0])
                    except OSError:
                        pass
        except Exception:
            pass
        for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
            if base:
                achados += [os.path.join(base, r"Microsoft\Edge\Application\msedge.exe"), os.path.join(base, r"Google\Chrome\Application\chrome.exe")]
    elif sys.platform == "darwin":
        achados += ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                    "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    else:
        import shutil
        achados += [shutil.which(n) for n in ("microsoft-edge", "microsoft-edge-stable", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "brave-browser")]
    vistos = []
    for a in achados:
        if a and os.path.isfile(a) and a not in vistos:
            vistos.append(a)
    return vistos


def _tamanho_tela():
    try:
        if sys.platform.startswith("win"):
            import ctypes; u = ctypes.windll.user32; sw, sh = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
        else:
            import tkinter as tk; r = tk.Tk(); r.withdraw(); sw, sh = r.winfo_screenwidth(), r.winfo_screenheight(); r.destroy()
        return max(800, min(int(sw * 0.85), 2560)), max(600, min(int(sh * 0.88), 1600))
    except Exception:
        return 1440, 920


def janela_app(exe, debug=False, idioma=None, teste=False):
    """Interface numa janela própria do Edge/Chrome (modo aplicativo), servida por este processo em 127.0.0.1.
    Tudo é local: páginas, bibliotecas e a análise em Python. Encerra quando a janela fecha."""
    srv, url = servidor_local()
    if idioma:
        url = url.replace("index.html#", f"index.html?lang={idioma}#")
    W, H = _tamanho_tela()
    perfil = os.path.join(DADOS, "janela")
    cmd = [exe, f"--app={url}", f"--user-data-dir={perfil}", "--no-first-run", "--no-default-browser-check",
           f"--window-size={W},{H}", "--disable-features=Translate,msEdgeSidebarV2", "--disable-sync"]
    if not sys.platform.startswith("win") and os.geteuid() == 0:
        cmd.append("--no-sandbox")
    if teste:
        cmd.append("--headless=new")
    log.info("janela (modo aplicativo): %s", " ".join(cmd[:2]))
    VIVO["t"] = 0.0; t0 = time.time()
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while time.time() - t0 < (60 if teste else 45):             # a página carregou? (ela avisa a cada 5 s)
        if VIVO["t"]:
            break
        if proc.poll() is not None and time.time() - t0 > 15:
            break
        time.sleep(0.25)
    if not VIVO["t"]:
        log.error("a janela %s não carregou a interface", os.path.basename(exe))
        try:
            proc.terminate()
        except Exception:
            pass
        srv.shutdown(); return 3
    log.info("janela carregou a interface (%.1f s)", time.time() - t0)
    if teste:
        proc.terminate(); srv.shutdown(); return 0
    while True:                                                 # fica vivo enquanto a janela estiver aberta
        time.sleep(2)
        if proc.poll() is not None and time.time() - VIVO["t"] > 15:
            break
        if proc.poll() is None and time.time() - VIVO["t"] > 120:  # página parada há 2 min com o processo vivo: segue esperando
            pass
    log.info("janela fechada"); srv.shutdown(); return 0


def janela(debug=False, idioma=None, teste=False, motor="auto"):
    """Abre a interface local. Ordem: Edge/Chrome em modo aplicativo → pywebview → navegador padrão."""
    erros = []
    if motor in ("auto", "app"):
        for exe in _app_navegadores():
            try:
                r = janela_app(exe, debug, idioma, teste)
                if r == 0:
                    return 0
                erros.append(f"{os.path.basename(exe)}: não carregou")
            except Exception as e:
                log.error("modo aplicativo (%s) falhou:\n%s", exe, traceback.format_exc()); erros.append(f"{os.path.basename(exe)}: {e}")
        if motor == "app":
            raise RuntimeError("; ".join(erros) or "Edge, Chrome ou Chromium não encontrados")
    if motor in ("auto", "webview"):
        try:
            r = janela_pywebview(debug, idioma, teste)
            if r == 0:
                return 0
            erros.append(f"pywebview: código {r}")
        except Exception as e:
            log.error("pywebview falhou:\n%s", traceback.format_exc()); erros.append(f"pywebview: {type(e).__name__}: {e}")
    raise RuntimeError("; ".join(erros) or "nenhuma janela disponível")


def janela_pywebview(debug=False, idioma=None, teste=False):
    import webview
    if sys.platform.startswith("win") and not webview2_instalado():
        raise RuntimeError("o Microsoft Edge WebView2 Runtime não está instalado (baixe em go.microsoft.com/fwlink/p/?LinkId=2124703)")
    api = API; srv, url = servidor_local()
    if idioma:
        url = url.replace("index.html#", f"index.html?lang={idioma}#")
    W, H, maxi = tamanho_janela(webview)
    webview.settings["ALLOW_DOWNLOADS"] = True
    webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True
    api.janela = webview.create_window(f"{TITULO} · bandas, DOS, densidade, defeitos e zona de Brillouin", url=url, js_api=api,
                                       width=W, height=H, min_size=(640, 480), maximized=maxi, text_select=True)
    log.info("janela nativa: %s (%s)", url, sys.platform)
    carregou = threading.Event()

    def ao_carregar():
        if not carregou.is_set():
            carregou.set(); log.info("janela nativa carregou a interface")
            if teste:
                threading.Timer(2.0, api.janela.destroy).start()
    api.janela.events.loaded += ao_carregar

    def vigia():                                   # a janela não apareceu: não deixar o usuário sem nada
        if carregou.wait(60 if teste else ESPERA_JANELA):
            return
        log.error("a janela nativa não carregou em %s s (WebView2 bloqueado ou travado)", 60 if teste else ESPERA_JANELA)
        if teste:
            os._exit(3)
        webbrowser.open(url)
        _mensagem(f"A janela do {brumare.NOME} não abriu neste computador, então ele foi aberto no navegador:\n{url}\n\n"
                  f"Deixe esta mensagem aberta enquanto usa o programa. Clique em OK para encerrar.\n\nRegistro: {LOG}")
        os._exit(0)
    threading.Thread(target=vigia, daemon=True).start()
    gui = "edgechromium" if sys.platform.startswith("win") else None
    webview.start(gui=gui, private_mode=False, storage_path=os.path.join(DADOS, "webview"), icon=icone(), debug=debug)
    log.info("janela nativa fechada (carregou=%s)", carregou.is_set())
    if not carregou.is_set():                      # start() voltou sem nunca mostrar a interface
        if teste:
            return 3
        log.error("webview.start terminou sem mostrar a janela; abrindo no navegador")
        srv.shutdown()
        raise RuntimeError("a janela nativa fechou sem carregar a interface")
    srv.shutdown()
    return 0


def main(argv=None):
    for _s in (sys.stdout, sys.stderr):           # console do Windows (cp1252): nunca quebrar por acento ou (1̄10)
        try:
            _s.reconfigure(errors="replace")
        except Exception:
            pass
    p = argparse.ArgumentParser(prog="brumare-gui", description=f"{TITULO}: interface do site numa janela nativa, com análise local completa.")
    p.add_argument("--navegador", action="store_true", help="abrir no navegador padrão em vez da janela nativa")
    p.add_argument("--porta", type=int, default=0, help="porta local para o modo navegador (padrão: livre)")
    p.add_argument("--debug", action="store_true", help="ferramentas de desenvolvedor na janela")
    p.add_argument("--diagnostico", action="store_true", help="versões, dependências e pastas usadas")
    p.add_argument("--autoteste", action="store_true", help="verifica a instalação sem abrir janela")
    p.add_argument("--teste-janela", action="store_true", help="abre a janela, espera a interface carregar e fecha (código 0 = ok)")
    p.add_argument("--motor", choices=["auto", "app", "webview"], default=os.environ.get("BRUMARE_MOTOR", "auto"),
                   help="janela: auto (Edge/Chrome em modo aplicativo, senão pywebview), app ou webview")
    p.add_argument("--sobre", action="store_true", help="autor, links e como citar")
    p.add_argument("--atalhos", action="store_true", help="Windows (versão portátil): cria atalhos no menu Iniciar e na Área de Trabalho")
    p.add_argument("--idioma", "--lang", choices=["pt", "en", "es", "fr", "it", "la"], help="idioma da interface")
    p.add_argument("--versao", "--version", action="version", version=TITULO)
    a = p.parse_args(argv)
    if a.idioma:
        brumare.LANG["v"] = a.idioma
    if a.sobre:
        print(brumare.sobre_texto()); return 0
    if a.diagnostico:
        for k, v in diagnostico_dict().items():
            print(f"  {k:<12} {v}")
        return 0
    if a.autoteste:
        return autoteste()
    if a.atalhos:
        return criar_atalhos()
    if a.teste_janela:
        log.info("teste da janela nativa %s", TITULO)
        try:
            r = janela(False, a.idioma, teste=True, motor=a.motor)
        except Exception:
            log.error("teste da janela falhou:\n%s", traceback.format_exc()); r = 2
        print("janela nativa:", "ok" if r == 0 else f"FALHOU ({r}); veja {LOG}")
        return r
    log.info("início %s em %s, Python %s, frozen=%s", TITULO, platform.platform(), platform.python_version(), getattr(sys, "frozen", False))
    if a.navegador:
        return no_navegador(a.porta, idioma=a.idioma)
    if sys.platform.startswith("win"):
        try:
            import ctypes; ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    try:
        threading.Thread(target=lambda: (time.sleep(6), criar_atalhos(perguntar=True)), daemon=True).start() if sys.platform.startswith("win") else None
        janela(a.debug, a.idioma, motor=a.motor)
    except Exception as e:
        log.error("janela nativa falhou:\n%s", traceback.format_exc())
        no_navegador(a.porta, motivo=f"janela nativa indisponível ({type(e).__name__}: {e})", idioma=a.idioma)
    return 0


if sys.stdout is None:                                   # .exe sem console: saída e erros vão para o registro
    sys.stdout = _Fila(Trabalho()) if False else open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

if __name__ == "__main__":
    try:
        sys.exit(main() or 0)
    except BrokenPipeError:
        pass
