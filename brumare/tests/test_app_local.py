"""Programa para computador: API local por HTTP (com chave) e página offline."""
import json, os, re, sys, urllib.request, urllib.error
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))


def _post(url, nome, args, tok):
    req = urllib.request.Request(url + "/api/" + nome, data=json.dumps({"args": args}).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **({"X-BrUMaRe-Token": tok} if tok else {})})
    return urllib.request.urlopen(req, timeout=10)


def test_api_local_com_chave():
    import brumare_gui as g
    srv, url = g.servidor_local()
    try:
        base = url.split("/index.html")[0]
        assert "#api=" in url
        r = json.load(_post(base, "info", [], g.TOKEN)); assert r["r"]["versao"]
        try:
            _post(base, "info", [], None); assert False, "sem chave deveria ser recusado"
        except urllib.error.HTTPError as e:
            assert e.code == 403
        try:
            _post(base, "_rodar", [], g.TOKEN); assert False
        except urllib.error.HTTPError as e:
            assert e.code == 500
    finally:
        srv.shutdown()


def test_pagina_do_programa_sem_internet():
    web = RAIZ / "brumare_app" / "web" / "index.html"
    if not web.exists():
        return
    html = web.read_text(encoding="utf-8")
    externos = re.findall(r'<(?:script|link|img)[^>]+(?:src|href)="(https?://[^"]+)"', html)
    assert not [u for u in externos if "rel=\"stylesheet\"" in u or u.endswith((".js", ".css"))], externos
    assert "cnpq.br/cvlattesweb" not in html and "X-BrUMaRe-Token" in html
