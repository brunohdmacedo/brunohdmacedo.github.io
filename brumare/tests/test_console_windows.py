"""Console do Windows (cp1252): textos com acento e com barra de Miller, como (1̄10), não podem derrubar o programa."""
import os, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _rodar(*args):
    env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
    return subprocess.run([sys.executable, *args], cwd=RAIZ, env=env, capture_output=True, timeout=120)


def test_cli_log_em_cp1252():
    r = _rodar("brumare.py", "--log")
    assert r.returncode == 0, r.stderr.decode("cp1252", "replace")
    assert b"2.0.1" in r.stdout


def test_gui_main_protege_o_console():
    codigo = ("import sys; sys.argv=['brumare_gui.py']; import brumare_gui as g; "
              "[s.reconfigure(errors='strict') for s in (sys.stdout, sys.stderr)]; "
              "import inspect; src = inspect.getsource(g.main); assert 'reconfigure(errors=\"replace\")' in src; "
              "sys.stdout.reconfigure(errors='replace'); print('plano (1\\u030410) ok')")
    r = _rodar("-c", codigo)
    assert r.returncode == 0, r.stderr.decode("cp1252", "replace")
