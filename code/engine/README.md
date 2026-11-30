# CiteScout engine

Real model calls and real literature search. The older `code/pipeline.py` and `code/app.py` are a
scripted simulation and are not used by this engine.

## Run

    python3 -m venv .venv
    .venv/bin/pip install -r code/engine/requirements.txt
    # .env in the project root:  GEMINI_API_KEY=...  GROQ_API_KEY=...  (optional OPENALEX_API_KEY=...)
    .venv/bin/uvicorn engine.api:app --app-dir code --port 8000
    .venv/bin/pytest                                  # offline tests, no quota used
    .venv/bin/python evaluation/live_run.py "your question"

## Pipeline

guard (code) → plan (Gemini) → search OpenAlex, arXiv, Crossref → extract quotes (Gemini) →
confirm each quote exists in its abstract (code) → reflect and search again, at most twice →
write from confirmed quotes (Gemini) → audit (Groq, plus a number check in code) →
repair once, re-audit, remove what still fails → references built from API metadata, never by a model.

## API

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/research` `{question, fresh}` | Server-sent events: `stage`, `result`, then `done` or `error` |
| POST | `/api/check-citations` `{text}` | Check pasted text and its references |
| POST | `/api/verify-claim` `{claim, evidence}` | Judge one claim ("try to fool it") |
| GET | `/api/runs`, `/api/runs/{id}` | Saved runs |
| GET | `/api/health` | Models, calls used today, daily caps |

## Cost safety

Free tiers only. The code refuses calls beyond 300 Gemini and 600 Groq per day
(`CITESCOUT_GEMINI_CAP`, `CITESCOUT_GROQ_CAP`). Responses are cached in `.cache/`.
Free-tier Gemini content may be used by Google, so do not enter personal data.
