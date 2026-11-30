"""Claim verification: an independent model verdict, then code checks that can only lower it."""
import json

from . import config, llm, textcheck

PROMPT = lambda name: (config.PROMPTS / name).read_text()
MAX_EVIDENCE = 6000  # characters per claim
MAX_BATCH_CHARS = 10000  # keeps one judge call inside the per-minute token limit
VERDICTS = ("SUPPORTED", "PARTIALLY_SUPPORTED", "UNSUPPORTED")


def apply_number_check(claim, evidence, verdict, reason):
    missing = textcheck.unsupported_numbers(claim, evidence)
    if missing and verdict != "UNSUPPORTED":
        return "UNSUPPORTED", f"Number(s) {', '.join(missing)} do not appear in the cited evidence.", missing
    return verdict, reason, missing


def judge(claims, cache=True):
    """claims: [{id, text, evidence}] -> {id: {verdict, reason, missing_numbers}}.

    If the judge cannot be reached the verdict is NOT_CHECKED. It is never assumed to be supported.
    """
    out = {}
    todo = []
    for c in claims:
        if not c["evidence"].strip():
            out[c["id"]] = {"verdict": "UNSUPPORTED", "reason": "No evidence is cited.", "missing_numbers": []}
        else:
            todo.append(c)
    batches, size = [], 0
    for c in todo:
        n = min(len(c["evidence"]), MAX_EVIDENCE) + len(c["text"])
        if not batches or len(batches[-1]) >= config.JUDGE_BATCH or size + n > MAX_BATCH_CHARS:
            batches.append([])
            size = 0
        batches[-1].append(c)
        size += n
    for batch in batches:
        got, error = {}, "The judge model did not return a verdict."
        try:
            reply = llm.ask_json("groq", PROMPT("p4_verifier.txt"), json.dumps(
                {"claims": [{"id": c["id"], "claim": c["text"], "evidence": c["evidence"][:MAX_EVIDENCE], **c.get("context", {})}
                            for c in batch]}, ensure_ascii=False), cache=cache)
            got = {v.get("id"): v for v in reply.get("verdicts", []) if isinstance(v, dict)}
        except llm.LLMError as e:
            error = str(e)
        for c in batch:
            v = got.get(c["id"], {})
            verdict = str(v.get("verdict", "")).upper()
            if verdict not in VERDICTS:
                out[c["id"]] = {"verdict": "NOT_CHECKED", "reason": error, "missing_numbers": []}
                continue
            verdict, reason, missing = apply_number_check(c["text"], c["evidence"], verdict, v.get("reason", ""))
            out[c["id"]] = {"verdict": verdict, "reason": reason, "missing_numbers": missing}
    return out
