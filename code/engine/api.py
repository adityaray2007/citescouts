"""HTTP API for the React app. Run: uvicorn engine.api:app --app-dir code --port 8000"""
import json
import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from . import citecheck, config, llm, pipeline, verify

app = FastAPI(title="CiteScout API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    fresh: bool = False


class Text(BaseModel):
    text: str = Field(min_length=1, max_length=citecheck.MAX_CHARS)


class Claim(BaseModel):
    claim: str = Field(min_length=1, max_length=1000)
    evidence: str = Field(min_length=1, max_length=3000)


@app.get("/api/health")
def health():
    return {"ok": True, "models": {"writer": config.WRITER_MODEL, "judge": config.JUDGE_MODEL},
            "usage_today": llm.usage_today(), "daily_cap": config.DAILY_CAP}


@app.post("/api/research")
def research(body: Question):
    def stream():
        for ev in pipeline.run(body.question, cache=not body.fresh):
            yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"
    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache"})


@app.post("/api/verify-claim")
def verify_claim(body: Claim):
    """The 'try to fool it' endpoint."""
    return verify.judge([{"id": "C1", "text": body.claim, "evidence": body.evidence}])["C1"]


@app.post("/api/check-citations")
def check_citations(body: Text):
    try:
        return citecheck.check(body.text)
    except ValueError as e:
        raise HTTPException(422, str(e))
    except llm.LLMError as e:
        raise HTTPException(503, str(e))


@app.get("/api/runs")
def runs():
    # The hosted site lists only the shipped examples, so visitors never see each other's questions.
    folder = config.SAMPLES_DIR if config.HOSTED else config.RUNS_DIR
    found = [json.loads(path.read_text()) for path in folder.glob("*.json")]
    found.sort(key=lambda r: r["created"], reverse=True)
    return [{k: r[k] for k in ("id", "question", "created", "metrics")} for r in found[:30]]


@app.get("/api/runs/{run_id}")
def saved_run(run_id: str):
    if re.fullmatch(r"[0-9a-f]{12}", run_id):
        for folder in (config.RUNS_DIR, config.SAMPLES_DIR):
            path = folder / f"{run_id}.json"
            if path.exists():
                return json.loads(path.read_text())
    raise HTTPException(404, "Run not found")


PROMPT_STEPS = {"plan": "p1_planner.txt", "extract": "p2_extractor.txt", "write": "p3_writer.txt",
                "verify": "p4_verifier.txt", "reflect": "p5_reflector.txt", "repair": "p6_repair.txt",
                "parse": "p7_citation_parser.txt"}


@app.get("/api/prompts")
def prompts():
    """The prompts the engine actually sends, for the How it works page."""
    return {step: (config.PROMPTS / name).read_text() for step, name in PROMPT_STEPS.items()}


@app.get("/api/evaluation")
def evaluation():
    """Measured results saved by the scripts in evaluation/. Nothing here is typed in by hand."""
    folder = config.ROOT / "evaluation" / "results"

    def load(name):
        path = folder / name
        return json.loads(path.read_text()) if path.exists() else None

    bench = load("benchmark.json") or []
    return {"benchmark": [{k: r.get(k) for k in ("question", "baseline", "pipeline")} for r in bench],
            "verifier": load("verifier.json"), "citations": load("citation_check.json")}


# Serve the built React app (frontend/dist) from the same server. Must stay the last route.
DIST = config.ROOT / "frontend" / "dist"


@app.get("/{path:path}", include_in_schema=False)
def web(path: str):
    if path.startswith("api/") or not DIST.exists():
        raise HTTPException(404, "Not found")
    file = (DIST / path).resolve()
    if path and file.is_file() and file.is_relative_to(DIST.resolve()):
        return FileResponse(file)
    return FileResponse(DIST / "index.html")
