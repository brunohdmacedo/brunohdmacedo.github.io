#!/usr/bin/env python3
"""Grava data/github.json com o perfil e os repositórios públicos de brunohdmacedo (API do GitHub).

    GITHUB_TOKEN=... python scripts/atualizar_github.py

Sem token também funciona (limite de 60 consultas por hora). Rodado toda semana por .github/workflows/github.yml.
"""
import datetime, json, os, pathlib, urllib.request

USUARIO = "brunohdmacedo"
SAIDA = pathlib.Path(__file__).resolve().parents[1] / "data" / "github.json"


def api(caminho):
    req = urllib.request.Request("https://api.github.com" + caminho, headers={"Accept": "application/vnd.github+json", "User-Agent": "brunohdmacedo.tech"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    p = api(f"/users/{USUARIO}")
    repos, pag = [], 1
    while True:
        lote = api(f"/users/{USUARIO}/repos?per_page=100&type=owner&sort=created&page={pag}")
        repos += lote
        if len(lote) < 100:
            break
        pag += 1
    lic = lambda r: (r.get("license") or {}).get("spdx_id") or ""
    dados = {
        "atualizado": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "fonte": "arquivo",
        "perfil": {"nome": p.get("name"), "bio": p.get("bio"), "foto": p.get("avatar_url"), "repos": p.get("public_repos"),
                   "seguidores": p.get("followers"), "seguindo": p.get("following"), "desde": p.get("created_at")},
        "repos": [{"nome": r["name"], "url": r["html_url"], "descricao": r.get("description") or "", "fork": r.get("fork", False),
                   "arquivado": r.get("archived", False), "criado": r.get("created_at"), "atualizado": r.get("pushed_at") or r.get("updated_at"),
                   "linguagem": r.get("language") or "", "estrelas": r.get("stargazers_count", 0), "forks": r.get("forks_count", 0),
                   "topicos": r.get("topics") or [], "site": r.get("homepage") or "", "licenca": "" if lic(r) == "NOASSERTION" else lic(r)}
                  for r in repos],
    }
    SAIDA.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(repos)} repositórios gravados em {SAIDA}")


if __name__ == "__main__":
    main()
