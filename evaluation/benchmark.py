"""Single prompt (Milestone 1 baseline, no search) vs the pipeline.

Both outputs are scored by the same citation checker: each reference is looked up in public registries and
each cited claim is judged against that record's abstract. Raw outputs are saved for hand checking.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "code"))
from engine import citecheck, llm, pipeline  # noqa: E402

citecheck.MAX_ITEMS = 20
citecheck.MAX_CHARS = 12000

QUESTIONS = [
    "How reliable are AI chatbots at citing sources?",
    "Does retrieval-augmented generation reduce hallucinations in large language models?",
    "Effectiveness of carbon taxation on industrial greenhouse gas emissions",
    "Do mRNA vaccines show promise against pancreatic cancer?",
    "Impact of generative AI on academic integrity in higher education",
]


def score(text):
    items = citecheck.check(text)["items"]
    refs = {i["reference"]: i["source_status"] for i in items}
    claims = {i["claim"]: i["verdict"] for i in items if i["claim"]}
    return {"references": len(refs), **{s.lower(): list(refs.values()).count(s) for s in
            ("FOUND", "MISMATCH", "NOT_FOUND", "CANNOT_CHECK")},
            "cited_claims": len(claims),
            **{v.lower(): list(claims.values()).count(v) for v in
               ("SUPPORTED", "PARTIALLY_SUPPORTED", "UNSUPPORTED", "NOT_CHECKED")}}, items


def pipeline_text(result):
    """The report as a reader would paste it, without CiteScout's own labels."""
    claims = {c["id"]: c for c in result["claims"]}
    body = " ".join(f"{claims[i]['text']} " + "".join(f"[{n}]" for n in claims[i]["citations"])
                    for s in result["sections"] for i in s["claim_ids"])
    refs = "\n".join(f"[{r['n']}] {', '.join(r['authors'][:3]) or 'Unknown'} ({r['year']}). {r['title']}. {r['url']}"
                     for r in result["references"])
    return f"{body}\n\nReferences\n{refs}"


baseline_prompt = (HERE.parent / "prompts" / "v1" / "baseline_prompt.txt").read_text()
rows = []
out = HERE / "results"
out.mkdir(exist_ok=True)
rescore = "--rescore" in sys.argv  # reuse saved outputs, only run the checker again
if rescore:
    for row in json.loads((out / "benchmark.json").read_text()):
        row["baseline"], row["baseline_items"] = score(row["baseline_output"][-12000:])
        row["pipeline"], row["pipeline_items"] = score(row["pipeline_output"])
        rows.append(row)
        print(row["question"], "\n  baseline:", row["baseline"], "\n  pipeline:", row["pipeline"], flush=True)
    (out / "benchmark.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
for q in ([] if rescore else QUESTIONS):
    row = {"question": q}
    try:
        text = llm.ask_text(baseline_prompt.replace("{question}", q))
        row["baseline_output"] = text
        row["baseline"], row["baseline_items"] = score(text[-12000:])
    except Exception as e:
        row["baseline_error"] = str(e)
    try:
        ev = pipeline.research(q)
        if ev["type"] != "done":
            raise RuntimeError(ev["message"])
        result = ev["data"]["result"]
        row["pipeline_run"], row["pipeline_metrics"] = result["id"], result["metrics"]
        row["pipeline_output"] = pipeline_text(result)
        row["pipeline"], row["pipeline_items"] = score(row["pipeline_output"])
    except Exception as e:
        row["pipeline_error"] = str(e)
    rows.append(row)
    (out / "benchmark.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    print(q, "\n  baseline:", row.get("baseline", row.get("baseline_error")),
          "\n  pipeline:", row.get("pipeline", row.get("pipeline_error")), flush=True)

for side in ("baseline", "pipeline"):
    done = [r[side] for r in rows if side in r]
    print(side.upper(), "TOTAL over", len(done), "questions:", {k: sum(d[k] for d in done) for k in done[0]} if done else {})
print("calls used today:", llm.usage_today())
