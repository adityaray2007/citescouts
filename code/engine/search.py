"""Literature search over OpenAlex, arXiv and Crossref (free; no personal data sent)."""
import hashlib
import html
import json
import os
import re
import threading
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

import httpx

from . import config, textcheck

UA = {"User-Agent": "CiteScout-research-prototype/1.0"}
MIN_ABSTRACT = 200
_arxiv_lock = threading.Lock()
_arxiv_last = [0.0]


def _get(url, params=None):
    headers = dict(UA)
    key = os.getenv("OPENALEX_API_KEY")  # optional, free; avoids anonymous throttling
    if key and url.startswith("https://api.openalex.org/"):
        headers["Authorization"] = f"Bearer {key}"
    r = httpx.get(url, params=params, headers=headers, timeout=30, follow_redirects=True)
    wait = r.headers.get("retry-after", "")
    if r.status_code == 429 and wait.isdigit() and int(wait) <= 10:
        time.sleep(int(wait) + 1)
        r = httpx.get(url, params=params, headers=headers, timeout=30, follow_redirects=True)
    r.raise_for_status()
    return r


def _clean(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text or ""))).strip()


def _source(title, authors, year, url, abstract, doi, provider):
    return {"title": _clean(title), "authors": authors[:6], "year": year, "url": url,
            "abstract": _clean(abstract)[:2500], "doi": (doi or "").lower() or None,
            "provider": provider}


def _openalex_abstract(index):
    if not index:
        return ""
    words = sorted((pos, w) for w, positions in index.items() for pos in positions)
    return " ".join(w for _, w in words)


def _from_openalex(w):
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    return _source(w.get("title") or "",
                   [a["author"]["display_name"] for a in w.get("authorships", [])],
                   w.get("publication_year"), w.get("doi") or w.get("id"),
                   _openalex_abstract(w.get("abstract_inverted_index")), doi, "OpenAlex")


OPENALEX_FIELDS = "id,doi,title,publication_year,authorships,abstract_inverted_index,is_retracted"


def openalex(query, n=8):
    data = _get("https://api.openalex.org/works",
                {"search": query, "per-page": n, "filter": "has_abstract:true,is_retracted:false",
                 "select": OPENALEX_FIELDS}).json()
    return [_from_openalex(w) for w in data.get("results", [])]


ATOM = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}


def _arxiv_entries(params):
    with _arxiv_lock:  # arXiv asks for one request every 3 seconds
        wait = _arxiv_last[0] + 3 - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        try:
            r = _get("https://export.arxiv.org/api/query", params)
        finally:
            _arxiv_last[0] = time.monotonic()
    out = []
    for e in ET.fromstring(r.content).findall("a:entry", ATOM):
        link = e.findtext("a:id", "", ATOM).replace("http://", "https://")
        title = e.findtext("a:title", "", ATOM)
        if not title or "/abs/" not in link:
            continue
        out.append(_source(title, [a.findtext("a:name", "", ATOM) for a in e.findall("a:author", ATOM)],
                           int(e.findtext("a:published", "0000", ATOM)[:4]) or None, link,
                           e.findtext("a:summary", "", ATOM), e.findtext("x:doi", None, ATOM), "arXiv"))
    return out


def arxiv(query, n=6):
    terms = list(dict.fromkeys(w for w in re.findall(r"[A-Za-z0-9]+", query)
                               if w.lower() not in textcheck.STOP))[:5]
    return _arxiv_entries({"search_query": " AND ".join(f"all:{t}" for t in terms),
                           "max_results": n, "sortBy": "relevance"})


def _from_crossref(it):
    year = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
    return _source((it.get("title") or [""])[0],
                   [" ".join(filter(None, [a.get("given"), a.get("family")])) or a.get("name", "")
                    for a in it.get("author", [])],
                   year, it.get("URL"), it.get("abstract", ""), it.get("DOI"), "Crossref")


def crossref(query, n=6):
    data = _get("https://api.crossref.org/works",
                {"query": query, "rows": n, "filter": "has-abstract:true"}).json()
    return [_from_crossref(i) for i in data["message"]["items"]]


PROVIDERS = {"OpenAlex": openalex, "arXiv": arxiv, "Crossref": crossref}


def _cached(kind, key, make):
    path = config.CACHE_DIR / kind / (hashlib.sha256(key.encode()).hexdigest() + ".json")
    if path.exists():
        return json.loads(path.read_text())
    value, keep = make()
    if keep:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))
    return value


def search(query, question="", limit=config.SOURCES_PER_SUBQUESTION):
    """Return (sources, errors). Sources need a usable abstract and are de-duplicated and ranked."""
    def run():
        found, errors = [], []

        def one(item):
            name, fn = item
            try:
                return name, fn(query), None
            except Exception as e:  # one provider failing must not stop the run
                return name, [], f"{name} unavailable ({type(e).__name__})"

        with ThreadPoolExecutor(3) as pool:
            for _, results, error in pool.map(one, PROVIDERS.items()):
                if error:
                    errors.append(error)
                for rank, s in enumerate(results):
                    text = f"{s['title']} {s['abstract']}"
                    kw = textcheck.keywords(f"{query} {question}")
                    overlap = len(kw & textcheck.keywords(text)) / (len(kw) or 1)
                    s["score"] = round(overlap + 0.3 / (rank + 1), 4)
                    found.append(s)
        seen, unique = set(), []
        for s in sorted(found, key=lambda s: -s["score"]):
            title = textcheck.normalize(s["title"])
            if len(s["abstract"]) < MIN_ABSTRACT or title in seen or (s["doi"] and s["doi"] in seen):
                continue
            seen.update({title, s["doi"]} - {None})
            unique.append(s)
        return [unique, errors], bool(unique) and not errors

    sources, errors = _cached("search", f"{query}|{question}", run)
    return sources[:limit], errors


# ---- lookups used by the citation checker ----

def lookup_doi(doi):
    """Return the record for a DOI, or None if no registry knows it. Raises if registries are down."""
    doi = doi.strip().rstrip(".").lower()
    m = re.match(r"10\.48550/arxiv\.(.+)", doi)
    if m:
        return lookup_arxiv(m.group(1))
    record = None
    try:
        record = _from_crossref(_get(f"https://api.crossref.org/works/{quote(doi, safe='')}").json()["message"])
    except httpx.HTTPStatusError as e:
        if e.response.status_code != 404:
            raise
    try:
        w = _from_openalex(_get(f"https://api.openalex.org/works/doi:{quote(doi, safe='/')}",
                                {"select": OPENALEX_FIELDS}).json())
    except httpx.HTTPStatusError as e:
        if e.response.status_code != 404:
            raise
    except httpx.HTTPError:
        if record is None:
            raise
    else:
        if record is None:
            record = w
        elif len(w["abstract"]) > len(record["abstract"]):
            record["abstract"] = w["abstract"]
    return record


def lookup_arxiv(arxiv_id):
    hits = _arxiv_entries({"id_list": re.sub(r"v\d+$", "", arxiv_id.strip())})
    return hits[0] if hits else None


def lookup_title(title):
    """Best title match across providers, or None."""
    best, best_score, failures = None, 0.0, 0
    for fn in (openalex, crossref, arxiv):
        try:
            for s in fn(re.sub(r"[^\w\s-]", " ", title), 5):
                score = textcheck.similarity(title, s["title"])
                if score > best_score:
                    best, best_score = s, score
        except Exception:
            failures += 1
        if best_score >= 0.8:
            break
    if best_score < 0.6:
        if failures:
            raise httpx.HTTPError("search providers unavailable")
        return None
    return best
