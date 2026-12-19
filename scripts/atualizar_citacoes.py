#!/usr/bin/env python3
"""Atualiza a página Produção: publicações, citações e software.

Fontes (cada uma é opcional; se uma falhar, ficam os dados da última execução):
  - ORCID (API pública): lista de trabalhos, tipo, ano, revista/evento, DOI;
  - OpenAlex: citações por trabalho;
  - Google Acadêmico via SerpApi (SERPAPI_KEY e SERPAPI_AUTHOR_ID): totais do perfil
    (citações, índice h, i10) e citações por trabalho;
  - GitHub: versão, data e downloads da última versão do BrUMaRe, do CapivaTeX e do EngFísica Brasil.

Grava data/citacoes.json. Rodado todo dia por .github/workflows/citacoes.yml.
Trabalhos que não devem aparecer no site: um título ou DOI por linha em data/producao-ignorar.txt.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "citacoes.json"
ORCID = os.getenv("ORCID", "0000-0002-8152-0950")
SERPAPI_KEY = os.getenv("SERPAPI_KEY", "").strip()
SERPAPI_AUTHOR_ID = os.getenv("SERPAPI_AUTHOR_ID", "").strip()
OPENALEX_MAILTO = os.getenv("OPENALEX_MAILTO", "").strip()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
SOFTWARE_REPOS = {"brumare": "brunohdmacedo/brumare", "capivatex": "brunohdmacedo/capivatex", "engfisica": "brunohdmacedo/engfisica"}
IGNORE_FILE = ROOT / "data" / "producao-ignorar.txt"

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "PortfolioCitationUpdater/1.0 (academic portfolio; mailto: "
                  + (OPENALEX_MAILTO or "not-provided") + ")"
})


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def normalize_doi(value: str | None) -> str:
    if not value:
        return ""
    value = value.strip().lower()
    value = re.sub(r"^https?://(dx\.)?doi\.org/", "", value)
    return value.strip()


def normalize_title(value: str | None) -> str:
    if not value:
        return ""
    value = unicodedata.normalize("NFKD", value)
    value = "".join(c for c in value if not unicodedata.combining(c))
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def load_previous() -> dict[str, Any]:
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (json.JSONDecodeError, OSError):
            pass
    return {
        "schema_version": 2,
        "orcid": ORCID,
        "updated_at": None,
        "sources": {},
        "metrics": {},
        "publications": [],
        "warnings": [],
    }


def get_json(url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    response = SESSION.get(url, params=params, timeout=45)
    response.raise_for_status()
    return response.json()


def fetch_openalex() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Obtém os trabalhos associados ao ORCID usando a API pública do OpenAlex."""
    url = "https://api.openalex.org/works"
    params = {
        "filter": f"authorships.author.orcid:https://orcid.org/{ORCID}",
        "per-page": 200,
        "sort": "publication_date:desc",
    }
    if OPENALEX_MAILTO:
        params["mailto"] = OPENALEX_MAILTO

    works: list[dict[str, Any]] = []
    cursor = "*"
    while cursor:
        page_params = dict(params)
        page_params["cursor"] = cursor
        payload = get_json(url, page_params)
        results = payload.get("results", [])
        works.extend(results)
        cursor = payload.get("meta", {}).get("next_cursor")
        if not results or len(works) >= 2000:
            break

    publications = []
    for work in works:
        doi = normalize_doi(work.get("doi"))
        title = work.get("title") or ""
        if not title:
            continue
        publications.append({
            "openalex_id": work.get("id"),
            "doi": doi or None,
            "title": title,
            "year": work.get("publication_year"),
            "type": work.get("type"),
            "url": work.get("doi") or work.get("id"),
            "cited_by_count": int(work.get("cited_by_count") or 0),
        })

    author_info = {
        "works_found": len(publications),
        "orcid": ORCID,
        "status": "ok",
    }
    return publications, author_info


def fetch_scholar() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Consulta perfil público do Google Scholar via SerpApi, se configurado."""
    if not SERPAPI_KEY:
        raise RuntimeError("SERPAPI_KEY não configurada; fonte opcional ignorada.")
    if not SERPAPI_AUTHOR_ID:
        raise RuntimeError(
            "SERPAPI_AUTHOR_ID não configurado. Informe o ID do perfil público do Google Acadêmico."
        )

    payload = get_json("https://serpapi.com/search.json", {
        "engine": "google_scholar_author",
        "author_id": SERPAPI_AUTHOR_ID,
        "api_key": SERPAPI_KEY,
        "hl": "pt-br",
    })
    articles = payload.get("articles", [])
    publications = []
    for article in articles:
        cited = article.get("cited_by") or {}
        publications.append({
            "title": article.get("title") or "",
            "year": article.get("year"),
            "venue": article.get("publication") or "",
            "authors": article.get("authors") or "",
            "url": article.get("link"),
            "cited_by_count": int(cited.get("value") or 0),
            "scholar_url": cited.get("link"),
        })
    if not publications:
        raise RuntimeError("SerpApi não retornou artigos para o perfil informado.")
    perfil: dict[str, Any] = {}
    for linha in (payload.get("cited_by") or {}).get("table") or []:
        for chave, valor in linha.items():          # {"citations": {"all": 12, "since_2021": 10}}, {"h_index": {...}}, ...
            if isinstance(valor, dict) and "all" in valor:
                perfil[chave] = int(valor.get("all") or 0)
    return publications, {"status": "ok", "works_found": len(publications), "profile": perfil}


ORCID_TIPOS = {
    "journal-article": "art", "magazine-article": "art", "newspaper-article": "art", "review": "art", "preprint": "art",
    "book": "art", "book-chapter": "art",
    "conference-paper": "cong", "conference-abstract": "cong", "conference-poster": "cong", "conference-presentation": "cong",
    "lecture-speech": "cong",
    "dissertation-thesis": "tcc", "supervised-student-publication": "tcc",
    "data-set": "dados", "software": "soft",
}


def tipo_por_texto(venue: str, title: str) -> str:
    """Tipo do trabalho quando a fonte não informa (Google Acadêmico)."""
    t = normalize_title(venue + " " + title)
    if re.search(r"\b(dataset|mendeley data|zenodo|data set)\b", t):
        return "dados"
    if re.search(r"\b(trabalho de conclusao|tcc|monografia|dissertacao|tese|thesis)\b", t):
        return "tcc"
    if re.search(r"\b(anais|semana|siepe|eicti|encontro|congresso|conference|proceedings|simposio|symposium|escola|workshop|jornada|seminario)\b", t):
        return "cong"
    if re.search(r"\b(software|github)\b", t):
        return "soft"
    return "art"


def fetch_orcid() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Trabalhos do registro público do ORCID (o que o autor cadastrou lá)."""
    response = SESSION.get(f"https://pub.orcid.org/v3.0/{ORCID}/works",
                           headers={"Accept": "application/json"}, timeout=45)
    response.raise_for_status()
    payload = response.json()
    works = []
    for group in payload.get("group") or []:
        summaries = group.get("work-summary") or []
        if not summaries:
            continue
        w = summaries[0]                                  # a versão preferida pelo autor vem primeiro
        title = (((w.get("title") or {}).get("title") or {}).get("value") or "").strip()
        if not title:
            continue
        doi = ""
        for ext in ((w.get("external-ids") or {}).get("external-id") or []):
            if (ext.get("external-id-type") or "").lower() == "doi":
                doi = normalize_doi(ext.get("external-id-value"))
                break
        year = (((w.get("publication-date") or {}).get("year") or {}) or {}).get("value")
        works.append({
            "title": title,
            "year": int(year) if year and str(year).isdigit() else None,
            "type": ORCID_TIPOS.get(w.get("type") or "", "art"),
            "venue": ((w.get("journal-title") or {}) or {}).get("value") or "",
            "doi": doi or None,
            "url": ("https://doi.org/" + doi) if doi else ((w.get("url") or {}) or {}).get("value"),
        })
    return works, {"status": "ok", "works_found": len(works)}


def fetch_software() -> dict[str, Any]:
    """Última versão publicada e downloads de cada software (API do GitHub)."""
    headers = {"Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = "Bearer " + GITHUB_TOKEN
    out: dict[str, Any] = {}
    for nome, repo in SOFTWARE_REPOS.items():
        try:
            info = get_json_h(f"https://api.github.com/repos/{repo}", headers)
            releases = get_json_h(f"https://api.github.com/repos/{repo}/releases?per_page=100", headers)
        except Exception as exc:                      # um repositório que falha não derruba os outros
            print(f"aviso: {repo}: {exc}")
            continue
        ultima = next((x for x in releases if not x.get("draft") and not x.get("prerelease")), None) if isinstance(releases, list) else None
        downloads = sum(a.get("download_count") or 0 for x in (releases if isinstance(releases, list) else [])
                        for a in x.get("assets") or [])
        out[nome] = {
            "repo": repo,
            "version": (ultima or {}).get("tag_name", "").lstrip("v") or None,
            "released_at": (ultima or {}).get("published_at"),
            "downloads": downloads,
            "stars": info.get("stargazers_count"),
            "url": info.get("html_url"),
        }
    return out


def get_json_h(url: str, headers: dict[str, str]) -> Any:
    response = SESSION.get(url, headers=headers, timeout=45)
    response.raise_for_status()
    return response.json()


def parecido(a: str, b: str) -> bool:
    """Mesmo trabalho com pequenas diferenças de título (acentos, pontuação, subtítulo)."""
    a, b = normalize_title(a), normalize_title(b)
    if not a or not b:
        return False
    if a == b or a.startswith(b[:60]) or b.startswith(a[:60]):
        return True
    ta, tb = set(a.split()), set(b.split())
    return len(ta & tb) / max(1, len(ta | tb)) >= 0.8


def ignorados() -> list[str]:
    if not IGNORE_FILE.exists():
        return []
    return [l.strip() for l in IGNORE_FILE.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.lstrip().startswith("#")]


def juntar(orcid: list[dict[str, Any]], openalex: list[dict[str, Any]],
           scholar: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Uma lista só, sem repetir trabalhos que aparecem em mais de uma fonte."""
    works: list[dict[str, Any]] = []

    def achar(item: dict[str, Any]) -> dict[str, Any] | None:
        doi = normalize_doi(item.get("doi"))
        for w in works:
            if doi and w.get("doi") and normalize_doi(w["doi"]) == doi:
                return w
            if parecido(w["title"], item.get("title") or ""):
                return w
        return None

    for fonte, lista in (("orcid", orcid), ("openalex", openalex), ("google_scholar", scholar)):
        for item in lista:
            w = achar(item)
            if w is None:
                w = {"title": item.get("title"), "year": item.get("year"), "type": item.get("type"),
                     "venue": item.get("venue") or "", "authors": item.get("authors") or "",
                     "doi": item.get("doi"), "url": item.get("url"), "sources": [], "citations": {}}
                works.append(w)
            for k in ("year", "venue", "authors", "doi", "url"):
                if not w.get(k) and item.get(k):
                    w[k] = item[k]
            if fonte != "orcid":
                w["citations"][fonte] = int(item.get("cited_by_count") or 0)
            if fonte not in w["sources"]:
                w["sources"].append(fonte)
    for w in works:
        try:
            w["year"] = int(str(w.get("year"))[:4]) if w.get("year") else None
        except ValueError:
            w["year"] = None
        if w.get("type") not in ORCID_TIPOS.values():
            w["type"] = tipo_por_texto(w.get("venue") or "", w.get("title") or "")
    pular = ignorados()
    works = [w for w in works if not any(parecido(w["title"], x) or normalize_doi(x) == normalize_doi(w.get("doi")) for x in pular)]
    works.sort(key=lambda w: (-(w.get("year") or 0), normalize_title(w["title"])))
    return works


def match_scholar(openalex_items: list[dict[str, Any]],
                  scholar_items: list[dict[str, Any]]) -> dict[str, int]:
    """Associa os registros pelo título normalizado; não inventa correspondências."""
    index = {normalize_title(item["title"]): item for item in scholar_items if item.get("title")}
    matched: dict[str, int] = {}
    for item in openalex_items:
        key = normalize_title(item.get("title"))
        candidate = index.get(key)
        if candidate:
            matched[key] = int(candidate.get("cited_by_count") or 0)
    return matched


def h_index(values: list[int]) -> int:
    ordered = sorted((max(0, int(v)) for v in values), reverse=True)
    return sum(1 for position, citations in enumerate(ordered, start=1)
               if citations >= position)


def main() -> int:
    previous = load_previous()
    warnings: list[str] = []
    publications = previous.get("publications", [])
    sources = previous.get("sources", {})

    # OpenAlex: mantém os dados anteriores caso a consulta falhe.
    try:
        openalex_items, openalex_status = fetch_openalex()
        publications = openalex_items
        sources["openalex"] = {
            **openalex_status,
            "updated_at": now_iso(),
            "total_citations": sum(p["cited_by_count"] for p in publications),
            "h_index": h_index([p["cited_by_count"] for p in publications]),
        }
    except Exception as exc:
        warnings.append(f"OpenAlex: {exc}")
        sources.setdefault("openalex", {"status": "stale"})
        sources["openalex"]["status"] = "stale"

    # Scholar: opcional; se indisponível, mantém os valores anteriores.
    scholar_map: dict[str, int] = {}
    scholar_items: list[dict[str, Any]] = []
    scholar_profile: dict[str, Any] = (sources.get("google_scholar") or {}).get("profile") or {}
    try:
        if SERPAPI_KEY and SERPAPI_AUTHOR_ID:
            scholar_items, scholar_status = fetch_scholar()
            scholar_profile = scholar_status.get("profile") or scholar_profile
            scholar_map = match_scholar(publications, scholar_items)
            sources["google_scholar"] = {
                **scholar_status,
                "updated_at": now_iso(),
                "matched_publications": len(scholar_map),
                "total_citations_matched": sum(scholar_map.values()),
                "h_index_matched": h_index(list(scholar_map.values())),
                "profile": scholar_profile,
            }
        elif SERPAPI_KEY or SERPAPI_AUTHOR_ID:
            raise RuntimeError("Configure SERPAPI_KEY e SERPAPI_AUTHOR_ID juntos.")
        else:
            sources.setdefault("google_scholar", {"status": "not_configured"})
    except Exception as exc:
        warnings.append(f"Google Acadêmico/SerpApi: {exc}")
        sources.setdefault("google_scholar", {"status": "stale"})
        sources["google_scholar"]["status"] = "stale"

    # ORCID: lista de trabalhos cadastrada pelo autor.
    orcid_items = []
    try:
        orcid_items, orcid_status = fetch_orcid()
        sources["orcid"] = {**orcid_status, "updated_at": now_iso()}
    except Exception as exc:
        warnings.append(f"ORCID: {exc}")
        sources.setdefault("orcid", {})["status"] = "stale"

    # Software (GitHub): versão e downloads; mantém o anterior se falhar.
    software = previous.get("software", {})
    try:
        software = fetch_software()
        sources["github"] = {"status": "ok", "updated_at": now_iso()}
    except Exception as exc:
        warnings.append(f"GitHub: {exc}")
        sources.setdefault("github", {})["status"] = "stale"

    # Lista única de trabalhos; se nenhuma fonte respondeu, fica a anterior.
    if orcid_items or scholar_items or publications:
        works = juntar(orcid_items, publications, scholar_items)
        if not orcid_items and not scholar_items:      # fonte faltou nesta execução: guarda o que já se sabia
            antigos = previous.get("works", [])
            for a in antigos:
                if not any(parecido(a["title"], w["title"]) for w in works):
                    works.append(a)
    else:
        works = previous.get("works", [])

    # Preserva contagens Scholar anteriores por DOI/título se a fonte falhar.
    old_by_key = {}
    for item in previous.get("publications", []):
        old_by_key[normalize_doi(item.get("doi")) or normalize_title(item.get("title"))] = item

    for item in publications:
        key = normalize_doi(item.get("doi")) or normalize_title(item.get("title"))
        old = old_by_key.get(key, {})
        title_key = normalize_title(item.get("title"))
        item["citations"] = {
            "openalex": int(item.get("cited_by_count") or 0),
            "google_scholar": scholar_map.get(
                title_key, (old.get("citations") or {}).get("google_scholar")
            ),
        }

    openalex_values = [int(p.get("citations", {}).get("openalex") or 0)
                       for p in publications]
    scholar_values = [p["citations"]["google_scholar"]
                      for p in publications
                      if p.get("citations", {}).get("google_scholar") is not None]

    output = {
        "schema_version": 1,
        "orcid": ORCID,
        "updated_at": now_iso(),
        "sources": sources,
        "metrics": {
            "publications": len(publications),
            "openalex": {
                "total_citations": sum(openalex_values),
                "h_index": h_index(openalex_values),
            },
            "google_scholar": {
                "matched_publications": len(scholar_values),
                # totais do perfil do Google Acadêmico (todos os trabalhos), quando a SerpApi responde
                "total_citations": scholar_profile.get("citations", sum(scholar_values) if scholar_values else None),
                "h_index": scholar_profile.get("h_index", h_index(scholar_values) if scholar_values else None),
                "i10_index": scholar_profile.get("i10_index"),
            },
            "works": len(works),
        },
        "publications": publications,
        "works": works,
        "software": software,
        "warnings": warnings,
    }

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")
    print(f"Arquivo atualizado: {DATA_FILE}")
    print(f"Publicações: {len(publications)}")
    print(f"Citações OpenAlex: {sum(openalex_values)} | índice h: {h_index(openalex_values)}")
    if warnings:
        print("Avisos:")
        for warning in warnings:
            print(f"- {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
