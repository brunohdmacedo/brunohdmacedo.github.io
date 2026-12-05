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


class _Silencioso(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".mjs": "text/javascript",
                      ".wasm": "application/wasm", ".json": "application/json", ".svg": "image/svg+xml", ".jxl": "image/jxl", ".webp": "image/webp"}

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def servidor_local(porta=0):
    """Serve brumare_app/web em 127.0.0.1 (só esta máquina). Devolve (servidor, url)."""
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", porta), functools.partial(_Silencioso, directory=web_dir()))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/index.html"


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


class Api:
    """Funções chamadas pela página (window.pywebview.api.*)."""
    def __init__(self):
        self.trabalhos, self._trava, self.janela = {}, threading.Lock(), None

    # -- identificação e diagnóstico
    def info(self):
        return {"versao": brumare.VERSAO, "nome": brumare.NOME, "desktop": True, "log": LOG, "dados": DADOS}

    def diagnostico(self):
        return diagnostico_dict()

    # -- arquivos
    def escolher_pasta(self):
        import webview
        c = cfg_ler(); r = self.janela.create_file_dialog(webview.FOLDER_DIALOG, directory=c.get("ultima_pasta", ""))
        return list(r) if r else []

    def escolher_arquivos(self):
        import webview
        c = cfg_ler(); r = self.janela.create_file_dialog(webview.OPEN_DIALOG, directory=c.get("ultima_pasta", ""), allow_multiple=True)
        return list(r) if r else []

    def salvar(self, nome, b64):
        """Salvamento nativo: 'Salvar como', lembrando a última pasta."""
        import webview
        c = cfg_ler(); pasta = c.get("pasta_salvar") or os.path.join(os.path.expanduser("~"), "Downloads")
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
                        seed = alvo if os.path.isdir(alvo) else os.path.splitext(alvo)[0]
                        argv = [seed]
                        if o.get("elementos"): argv += ["-e", o["elementos"]]
                        if o.get("emin") not in (None, ""): argv += ["--emin", str(o["emin"])]
                        if o.get("emax") not in (None, ""): argv += ["--emax", str(o["emax"])]
                        if o.get("zona_brillouin"): argv += ["--zona-brillouin"]
                        if o.get("ef_zero"): argv += ["--ef-zero"]
                        if o.get("gap_corr") and o["gap_corr"] != "nenhuma": argv += ["--gap-corr", o["gap_corr"]] + (["--gap-ref", str(o["gap_ref"])] if o.get("gap_ref") else [])
                    if o.get("formatos"): argv += ["--format", ",".join(o["formatos"])]
                    if o.get("dpi"): argv += ["--dpi", str(o["dpi"])]
                    out = os.path.join(saida_raiz, os.path.splitext(os.path.basename(alvo.rstrip("/\\")))[0] + "_brumare") if saida_raiz else ""
                    if out: argv += ["--outdir", out]
                    t.linhas.append(f"▶ brumare {' '.join(argv)}"); log.info("análise: %s", argv)
                    with contextlib.redirect_stdout(_Fila(t)), contextlib.redirect_stderr(_Fila(t)):
                        brumare.main(argv)
                    t.saida = out or (os.path.join(pasta, (os.path.splitext(nome)[0] if nome else os.path.basename(pasta)) + "_plots"))
                t.estado = "ok"; t.linhas.append(f"✔ concluído em {time.time() - t.inicio:.1f} s")
            except SystemExit as e:
                t.estado = "ok" if not e.code else "erro"; t.erro = "" if not e.code else f"código {e.code}"
            except Exception as e:
                t.estado, t.erro = "erro", f"{type(e).__name__}: {e}"; t.linhas.append("✖ " + t.erro)
                log.error("análise falhou:\n%s", traceback.format_exc())

    def progresso(self, tid, desde=0):
        t = self.trabalhos.get(tid)
        if not t:
            return {"estado": "desconhecido", "linhas": [], "n": 0}
        return {"estado": t.estado, "linhas": t.linhas[desde:], "n": len(t.linhas), "saida": t.saida, "erro": t.erro, "tempo": round(time.time() - t.inicio, 1)}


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
        url += f"?lang={idioma}"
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


def janela(debug=False, idioma=None):
    import webview
    if sys.platform.startswith("win") and not webview2_instalado():
        raise RuntimeError("o Microsoft Edge WebView2 Runtime não está instalado (baixe em go.microsoft.com/fwlink/p/?LinkId=2124703)")
    api = Api(); srv, url = servidor_local()
    if idioma:
        url += f"?lang={idioma}"
    W, H, maxi = tamanho_janela(webview)
    webview.settings["ALLOW_DOWNLOADS"] = True
    webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True
    api.janela = webview.create_window(f"{TITULO} · bandas, DOS, densidade, defeitos e zona de Brillouin", url=url, js_api=api,
                                       width=W, height=H, min_size=(640, 480), maximized=maxi, text_select=True)
    log.info("janela nativa: %s (%s)", url, sys.platform)
    gui = "edgechromium" if sys.platform.startswith("win") else None
    webview.start(gui=gui, private_mode=False, storage_path=os.path.join(DADOS, "webview"), icon=icone(), debug=debug)
    srv.shutdown()


def main(argv=None):
    p = argparse.ArgumentParser(prog="brumare-gui", description=f"{TITULO}: interface do site numa janela nativa, com análise local completa.")
    p.add_argument("--navegador", action="store_true", help="abrir no navegador padrão em vez da janela nativa")
    p.add_argument("--porta", type=int, default=0, help="porta local para o modo navegador (padrão: livre)")
    p.add_argument("--debug", action="store_true", help="ferramentas de desenvolvedor na janela")
    p.add_argument("--diagnostico", action="store_true", help="versões, dependências e pastas usadas")
    p.add_argument("--autoteste", action="store_true", help="verifica a instalação sem abrir janela")
    p.add_argument("--sobre", action="store_true", help="autor, links e como citar")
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
    log.info("início %s em %s, Python %s, frozen=%s", TITULO, platform.platform(), platform.python_version(), getattr(sys, "frozen", False))
    if a.navegador:
        return no_navegador(a.porta, idioma=a.idioma)
    if sys.platform.startswith("win"):
        try:
            import ctypes; ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    try:
        janela(a.debug, a.idioma)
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
