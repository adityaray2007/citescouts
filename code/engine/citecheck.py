"""Check someone else's citations: does the source exist, is it the one named, does it say that?"""
import json
import re

from . import llm, search, textcheck, verify

MAX_CHARS = 6000
MAX_ITEMS = 12
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"'<>\]]+")
ARXIV_RE = re.compile(r"(?:arxiv(?:\.org/(?:abs|pdf)/|:\s*|\.))(\d{4}\.\d{4,5})", re.I)


def identifiers(item, text):
    """Take DOI / arXiv id from the reference, but only if it really occurs in the pasted text."""
    blob = " ".join(str(item.get(k) or "") for k in ("reference", "doi", "arxiv_id", "url"))
    doi = DOI_RE.search(blob)
    doi = doi.group(0).rstrip(".,;)") if doi else None
    nature = re.search(r"nature\.com/articles/(s\d{5}-\d{3}-\d{5}-[\w])", blob)
    arx = ARXIV_RE.search(blob)
    arx = arx.group(1) if arx else (str(item.get("arxiv_id") or "") or None)
    low = text.lower()
    doi = doi if doi and doi.lower() in low else None
    if not doi and nature and nature.group(0).lower() in low:
        doi = "10.1038/" + nature.group(1)
    return doi, (arx if arx and arx in text else None)


def fill_fields(item):
    """Read title / authors / year from the reference text when the parser left them empty."""
    ref = re.sub(r"https?://\S+|\bdoi:\s*\S+|\barxiv:\s*\S+", " ", str(item.get("reference", "")), flags=re.I)
    found = {}
    apa = re.match(r"\s*(?:\[\d+\]\s*)?(.+?)\s*\((\d{4})[a-z]?\)\.?\s*(.*)", ref, re.S)
    quoted = re.search(r"[\"“]([^\"”]{15,})[\"”]", ref)
    if apa:
        found = {"authors": apa.group(1), "year": apa.group(2),
                 "title": re.split(r"(?<=[a-z\)])[.?!](?:\s|$)", apa.group(3).strip())[0]}
    if quoted:
        found["title"] = quoted.group(1).rstrip(".,")
    for k, v in found.items():
        if not item.get(k) and len(str(v).split()) >= (3 if k == "title" else 1):
            item[k] = v
    return item


def _names(item, record):
    """Does the cited title / author list agree with the real record?"""
    problems = []
    title = item.get("title")
    if title:
        a, b = textcheck.keywords(title), textcheck.keywords(record["title"])
        if a and len(a & b) / len(a) < 0.6:
            problems.append(f"The identifier belongs to a different title: \"{record['title']}\".")
    authors = str(item.get("authors") or "")
    if authors and record["authors"]:
        surnames = {textcheck.normalize(n).split()[-1] for n in record["authors"] if n.strip()}
        if not any(re.search(rf"(?<!\w){re.escape(s)}(?!\w)", textcheck.normalize(authors)) for s in surnames):
            problems.append(f"Authors do not match. The record lists: {', '.join(record['authors'][:3])}.")
    year = re.search(r"\d{4}", str(item.get("year") or ""))
    if year and record["year"] and abs(int(year.group(0)) - record["year"]) > 1:
        problems.append(f"Year does not match. The record says {record['year']}.")
    return problems


def resolve(item, text):
    """Return (status, record, problems). status: FOUND, MISMATCH, NOT_FOUND, CANNOT_CHECK."""
    item = fill_fields(item)
    doi, arx = identifiers(item, text)
    try:
        record = search.lookup_doi(doi) if doi else search.lookup_arxiv(arx) if arx else None
        if (doi or arx) and record is None:
            return "NOT_FOUND", None, [f"No registry has {'DOI ' + doi if doi else 'arXiv:' + arx}."]
        if not (doi or arx):
            if not item.get("title"):
                return "CANNOT_CHECK", None, ["No DOI, arXiv id or title to look up."]
            record = search.lookup_title(item["title"])
            if record is None:
                return "NOT_FOUND", None, ["No paper with this title was found. It may be a web page, "
                                           "book or ruling that these indexes do not cover."]
    except Exception as e:
        return "CANNOT_CHECK", None, [f"Lookup services failed ({type(e).__name__})."]
    problems = _names(item, record)
    if not problems and not (item.get("title") or item.get("authors")):
        return "FOUND", record, ["Only the identifier was checked: no title or authors were readable."]
    return ("MISMATCH" if problems else "FOUND"), record, problems


def judge_claims(results, cache=True):
    """A claim citing several sources is judged once, against all of them together."""
    groups = {}
    for r in results:
        if r["claim"]:
            groups.setdefault(textcheck.normalize(r["claim"]), []).append(r)
    judgeable = []
    for rows in groups.values():
        records = {r["record"]["title"]: r["record"] for r in rows
                   if r["record"] and len(r["record"]["abstract"]) >= search.MIN_ABSTRACT}
        if not records:
            for r in rows:
                if r["record"]:
                    r["reason"] = "No abstract is available to compare against."
            continue
        share = verify.MAX_EVIDENCE // len(records)
        evidence = "\n\n".join(f"{rec['title']}. {rec['abstract']}"[:share] for rec in records.values())
        judgeable.append({"id": rows[0]["id"], "text": rows[0]["claim"], "evidence": evidence})
    verdicts = verify.judge(judgeable, cache)
    for rows in groups.values():
        v = verdicts.get(rows[0]["id"])
        if not v:
            continue
        if v["verdict"] in ("PARTIALLY_SUPPORTED", "UNSUPPORTED"):
            v = {**v, "reason": v["reason"] + " (Compared with abstracts only; the full paper may say more.)"}
        for r in rows:
            r.update(v)


def check(text, cache=True):
    text = text.strip()
    if not text:
        raise ValueError("Paste some text with citations.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"Text is too long (limit {MAX_CHARS} characters).")
    parsed = llm.ask_json("gemini", verify.PROMPT("p7_citation_parser.txt"),
                          json.dumps({"pasted_text": text}, ensure_ascii=False), 0.0, cache)
    items = [i for i in parsed.get("items", []) if isinstance(i, dict) and i.get("reference")]
    results, seen = [], {}
    for n, item in enumerate(items[:MAX_ITEMS], 1):
        key = json.dumps([item.get(k) for k in ("reference", "title", "doi")])
        if key not in seen:
            seen[key] = resolve(item, text)
        status, record, problems = seen[key]
        results.append({"id": f"C{n}", "claim": item.get("claim"), "reference": item["reference"],
                        "source_status": status, "problems": problems, "record": record,
                        "verdict": "NOT_CHECKED", "reason": "The source could not be confirmed."})
    judge_claims(results, cache)
    return {"items": results, "truncated": len(items) > MAX_ITEMS}
