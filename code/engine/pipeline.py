"""The research pipeline. `run()` yields progress events and finishes with a `done` or `error` event."""
import datetime as dt
import json
import uuid

from . import config, llm, search, textcheck, verify

PROMPT = verify.PROMPT


def event(kind, stage, message, **data):
    return {"type": kind, "stage": stage, "message": message, "data": data}


def _plan(question, cache):
    plan = llm.ask_json("gemini", PROMPT("p1_planner.txt"), json.dumps({"question": question},
                        ensure_ascii=False), 0.2, cache)
    if plan.get("is_research_question") is not True:
        return plan
    subs = [s for s in plan.get("sub_questions", [])
            if isinstance(s, dict) and s.get("question") and s.get("query")][:3]
    if not subs:
        raise llm.LLMError("The planner returned no sub-questions.")
    for i, s in enumerate(subs, 1):
        s["id"] = i
    plan["sub_questions"] = subs
    return plan


def _extract(sub, sources, cache):
    """Return (accepted, rejected). A quote is accepted only if code finds it in that source."""
    listing = "\n\n".join(f"[{s['sid']}] {s['title']}\nABSTRACT: {s['abstract']}" for s in sources)
    reply = llm.ask_json("gemini", PROMPT("p2_extractor.txt"),
                         f"Sub-question: {sub['question']}\n\nSources:\n{listing}", 0.1, cache)
    by_id = {s["sid"]: s for s in sources}
    accepted, rejected = [], []
    for f in reply.get("findings", [])[:4]:
        if not isinstance(f, dict):
            continue
        src = by_id.get(str(f.get("source_id", "")).strip("[]"))
        quote = str(f.get("quote", ""))
        item = {"sub_question": sub["id"], "source_id": f.get("source_id"), "quote": quote,
                "statement": str(f.get("statement", ""))}
        if src and textcheck.quote_in_source(quote, src["abstract"]):
            accepted.append({**item, "source_id": src["sid"]})
        else:
            rejected.append({**item, "reason": "Quote not found word for word in the source."})
    return accepted, rejected


def _clean_report(draft, evidence):
    claims, sections = [], []
    for section in draft.get("sections", []):
        ids = []
        for s in section.get("sentences", []):
            text = str(s.get("text", "")).strip()
            if not text:
                continue
            claim = {"id": f"C{len(claims) + 1}", "text": text,
                     "type": "interpretation" if s.get("type") == "interpretation" else "fact",
                     "evidence_ids": [e for e in dict.fromkeys(s.get("evidence_ids", [])) if e in evidence]}
            claims.append(claim)
            ids.append(claim["id"])
        if ids:
            sections.append({"heading": str(section.get("heading", "Findings")), "claim_ids": ids})
    return sections, claims


def _evidence_text(claim, evidence, sources):
    """Each quote with its paper's title, so the judge can see what the quote is actually about."""
    return "\n".join(f"From \"{sources[evidence[e]['source_id']]['title']}\": {evidence[e]['quote']}"
                     for e in claim["evidence_ids"])


def _verify(claims, evidence, sources, cache):
    results = verify.judge([{"id": c["id"], "text": c["text"], "evidence": _evidence_text(c, evidence, sources)}
                            for c in claims], cache)
    for c in claims:
        c.update(results[c["id"]])


def _repair(bad, evidence, sources, cache):
    payload = [{"id": c["id"], "claim": c["text"], "problem": c["reason"],
                "evidence": _evidence_text(c, evidence, sources)} for c in bad]
    reply = llm.ask_json("gemini", PROMPT("p6_repair.txt"),
                         json.dumps({"claims": payload}, ensure_ascii=False), 0.0, cache)
    return {r.get("id"): str(r.get("text", "")).strip() for r in reply.get("claims", []) if isinstance(r, dict)}


STANCES = ("yes", "no", "partly", "mixed", "false_premise", "summary", "insufficient")
NO_ANSWER = "The papers found do not settle this question."
OPEN_WORDS = ("why", "how", "what", "when", "where", "which", "who")


def _fit_stance(question, stance):
    """A why or how question cannot be answered Yes or No. A "no" there means its premise is wrong."""
    if question.lower().split()[0] in OPEN_WORDS and stance in ("yes", "no"):
        return "false_premise" if stance == "no" else "summary"
    return stance


def _short_answer(question, draft, evidence, sources, cache):
    """The direct answer is audited like any claim. If it does not pass, no answer is claimed."""
    raw = draft.get("answer") if isinstance(draft.get("answer"), dict) else {}
    stance = str(raw.get("stance", "")).lower()
    stance = _fit_stance(question, stance)
    answer = {"id": "A", "stance": stance if stance in STANCES else "insufficient",
              "text": str(raw.get("text", "")).strip(), "type": "answer",
              "evidence_ids": [e for e in dict.fromkeys(raw.get("evidence_ids", [])) if e in evidence],
              "citations": [], "reason": "", "missing_numbers": []}
    if answer["stance"] == "insufficient" or not answer["text"]:
        return {**answer, "stance": "insufficient", "text": answer["text"] or NO_ANSWER,
                "evidence_ids": [], "verdict": "NOT_APPLICABLE"}
    result = verify.judge([{"id": "A", "text": answer["text"], "evidence": _evidence_text(answer, evidence, sources),
                            "context": {"question": question, "stance": answer["stance"]}}], cache)["A"]
    answer.update(result)
    if answer["verdict"] == "SUPPORTED":
        return answer
    failed = {"text": answer["text"], "stance": answer["stance"], "verdict": answer["verdict"],
              "reason": answer["reason"]}
    unchecked = answer["verdict"] == "NOT_CHECKED"
    return {**answer, "stance": "not_checked" if unchecked else "insufficient", "evidence_ids": [],
            "text": "The checker could not be reached, so no short answer is given." if unchecked else NO_ANSWER,
            "original": failed}


def _references(sections, claims, evidence, sources, answer=None):
    """Number sources in order of first use. References come from API metadata, never from a model."""
    by_claim = {c["id"]: c for c in claims}
    numbers = {}

    def cite(c):
        c["citations"] = sorted({numbers.setdefault(evidence[e]["source_id"], len(numbers) + 1)
                                 for e in c["evidence_ids"]})

    if answer:
        cite(answer)
    for section in sections:
        for cid in section["claim_ids"]:
            cite(by_claim[cid])
    return [{"n": n, **{k: sources[sid][k] for k in
             ("sid", "title", "authors", "year", "url", "doi", "provider")}}
            for sid, n in numbers.items()]


def to_markdown(result):
    by_claim = {c["id"]: c for c in result["claims"]}
    out = [f"# {result['question']}", ""]
    answer = result.get("answer")
    if answer:
        label = answer["stance"].replace("_", " ")
        tags = "".join(f"[{n}]" for n in answer["citations"])
        out += [f"**Short answer ({label}):** {answer['text']} {tags}", ""]
    for section in result["sections"]:
        out.append(f"## {section['heading']}")
        for cid in section["claim_ids"]:
            c = by_claim[cid]
            tags = "".join(f"[{n}]" for n in c["citations"])
            out.append(f"- {c['text']} {tags} *({c['type']}, {c['verdict'].replace('_', ' ').lower()})*")
        out.append("")
    if result["gaps"]:
        out += ["## Not covered by the evidence"] + [f"- {g}" for g in result["gaps"]] + [""]
    out.append("## References")
    for r in result["references"]:
        out.append(f"[{r['n']}] {', '.join(r['authors'][:3]) or 'Unknown'} ({r['year']}). {r['title']}. {r['url']}")
    out += ["", "_Based on abstracts only. Automated verdicts can be wrong; check the sources._"]
    return "\n".join(out)


def save_run(result):
    config.RUNS_DIR.mkdir(exist_ok=True)
    (config.RUNS_DIR / f"{result['id']}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))


def run(question, cache=True):
    try:
        yield from _run(question.strip(), cache)
    except llm.LLMError as e:
        yield event("error", "model", str(e))
    except Exception as e:
        yield event("error", "internal", f"The run failed unexpectedly ({type(e).__name__}: {e}).")


def _run(question, cache):
    started = dt.datetime.now(dt.timezone.utc)
    refusal = textcheck.guard(question)
    if refusal:
        yield event("error", "guard", refusal)
        return

    yield event("stage", "plan", "Planning sub-questions")
    plan = _plan(question, cache)
    if plan.get("is_research_question") is not True:
        yield event("error", "guard", plan.get("reason") or "This is not a research question.")
        return
    subs = plan["sub_questions"]
    yield event("result", "plan", f"{len(subs)} sub-questions", sub_questions=subs)

    sources, evidence, rejected, trace, warnings = {}, {}, [], [], []
    key_to_sid = {}
    for sub in subs:
        query, tried, titles = sub["query"], [], []
        for attempt in range(config.MAX_REFLECTIONS + 1):
            tried.append(query)
            yield event("stage", "search", f"Searching: {query}", sub_question=sub["id"])
            found, errors = search.search(query, sub["question"])
            warnings += [e for e in errors if e not in warnings]
            batch = []
            for s in found:
                key = s["doi"] or textcheck.normalize(s["title"])
                sid = key_to_sid.setdefault(key, f"S{len(key_to_sid) + 1}")
                sources.setdefault(sid, {**s, "sid": sid})
                batch.append(sources[sid])
            titles += [s["title"] for s in batch]
            yield event("result", "search", f"{len(batch)} sources with abstracts",
                        sub_question=sub["id"], sources=batch)
            accepted = []
            if batch:
                yield event("stage", "extract", "Reading sources and checking quotes", sub_question=sub["id"])
                accepted, bad = _extract(sub, batch, cache)
                rejected += bad
                for a in accepted:
                    eid = f"E{len(evidence) + 1}"
                    evidence[eid] = {**a, "eid": eid}
                yield event("result", "extract", f"{len(accepted)} quotes confirmed, {len(bad)} rejected",
                            sub_question=sub["id"], evidence=list(evidence.values())[len(evidence) - len(accepted):],
                            rejected=bad)
            trace.append({"sub_question": sub["id"], "query": query, "sources": len(batch),
                          "quotes": len(accepted)})
            if accepted or attempt == config.MAX_REFLECTIONS:
                break
            step = llm.ask_json("gemini", PROMPT("p5_reflector.txt"), json.dumps(
                {"sub_question": sub["question"], "queries_tried": tried, "titles_found": titles[:10]},
                ensure_ascii=False), 0.3, cache)
            yield event("result", "reflect", step.get("thought", "Reconsidering the search"),
                        sub_question=sub["id"], action=step.get("action"), query=step.get("query"))
            trace.append({"sub_question": sub["id"], "thought": step.get("thought"), "action": step.get("action")})
            query = str(step.get("query") or "").strip()
            if step.get("action") != "search" or not query or query in tried:
                break

    result = {"id": uuid.uuid4().hex[:12], "question": question, "created": started.isoformat(),
              "models": {"writer": config.WRITER_MODEL, "judge": config.JUDGE_MODEL},
              "plan": plan, "trace": trace, "warnings": warnings, "sources": sources,
              "evidence": evidence, "rejected_quotes": rejected, "sections": [], "claims": [],
              "removed_claims": [], "gaps": [], "references": []}

    if evidence:
        yield event("stage", "write", "Writing from confirmed quotes only")
        cards = [{"id": e, "source": v["source_id"], "quote": v["quote"]} for e, v in evidence.items()]
        draft = llm.ask_json("gemini", PROMPT("p3_writer.txt"), json.dumps(
            {"question": question, "language": plan.get("language", "English"), "evidence": cards},
            ensure_ascii=False), 0.3, cache)
        sections, claims = _clean_report(draft, evidence)
        result["gaps"] = [str(g) for g in draft.get("gaps", [])]
        yield event("result", "write", f"{len(claims)} claims drafted")

        yield event("stage", "verify", f"Auditing {len(claims)} claims with a second model")
        _verify(claims, evidence, sources, cache)
        draft_verdicts = [c["verdict"] for c in claims]
        yield event("result", "verify", "Audit complete",
                    verdicts={c["id"]: c["verdict"] for c in claims})

        bad = [c for c in claims if c["verdict"] in ("PARTIALLY_SUPPORTED", "UNSUPPORTED")]
        if bad:
            yield event("stage", "repair", f"Repairing {len(bad)} claims")
            fixes = _repair(bad, evidence, sources, cache)
            retry = []
            for c in bad:
                c["original"] = {"text": c["text"], "verdict": c["verdict"], "reason": c["reason"]}
                if fixes.get(c["id"]):
                    c["text"] = fixes[c["id"]]
                    retry.append(c)
            _verify(retry, evidence, sources, cache)
            keep = [c for c in claims if c["verdict"] in ("SUPPORTED", "NOT_CHECKED")]
            result["removed_claims"] = [c for c in claims if c not in keep]
            repaired = sum(1 for c in keep if "original" in c)
            kept_ids = {c["id"] for c in keep}
            claims = keep
            sections = [s for s in ({**s, "claim_ids": [i for i in s["claim_ids"] if i in kept_ids]}
                                    for s in sections) if s["claim_ids"]]
            yield event("result", "repair", f"{repaired} repaired, {len(result['removed_claims'])} removed")
        else:
            repaired = 0
        yield event("stage", "verify", "Checking the short answer")
        answer = _short_answer(question, draft, evidence, sources, cache)
        result.update(sections=sections, claims=claims, answer=answer,
                      references=_references(sections, claims, evidence, sources, answer))
    else:
        draft_verdicts, repaired = [], 0
        result["gaps"] = ["No relevant evidence was found in OpenAlex, arXiv or Crossref abstracts."]
        result["answer"] = {"id": "A", "stance": "insufficient", "text": NO_ANSWER, "type": "answer",
                            "evidence_ids": [], "citations": [], "reason": "", "verdict": "NOT_APPLICABLE"}

    result["metrics"] = {
        "sources_read": len(sources),
        "quotes_confirmed": len(evidence),
        "quotes_rejected": len(rejected),
        "draft_claims": len(draft_verdicts),
        "draft_supported": draft_verdicts.count("SUPPORTED"),
        "draft_partial": draft_verdicts.count("PARTIALLY_SUPPORTED"),
        "draft_unsupported": draft_verdicts.count("UNSUPPORTED"),
        "not_checked": draft_verdicts.count("NOT_CHECKED"),
        "repaired": repaired,
        "removed": len(result["removed_claims"]),
        "final_claims": len(result["claims"]),
        "seconds": round((dt.datetime.now(dt.timezone.utc) - started).total_seconds(), 1),
    }
    result["markdown"] = to_markdown(result)
    save_run(result)
    yield event("done", "done", "Finished", result=result)


def research(question, cache=True):
    """Blocking helper: returns the final event."""
    last = None
    for last in run(question, cache):
        pass
    return last
