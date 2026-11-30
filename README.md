

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/UI-React-000000.svg)](https://react.dev/)
[![Course](https://img.shields.io/badge/Course-SCSE4041%20Prompt%20Engineering-green.svg)]()
[![Milestone](https://img.shields.io/badge/Milestone-2%20Submission-orange.svg)]()

> **SCSE4041 Mini Project — Milestone 2**  
> **Team Name:** Cite Seers  
> **Team ID:** T24  
> **Problem Pool ID:** C24 (Research Assistant & Citation Verification)  
> **Faculty Supervisor:** Dr. Sonal Kukreja Bhardwaj  
> **Batch:** B13-B24, Semester V  
> **Institution:** School of Computer Science Engineering and Technology (SCSET), Bennett University  

---

## 👥 Team Members & Contributions
* **Aditya Ray** (`S24CSEU1020`) — *Team Lead & Architecture*: Designed P1 Query Planner, P4 NLI Verifier prompt, pipeline chaining logic, and Streamlit execution runner. (20%)
* **Himanshu Shekhar** (`S24CSEU1016`) — *Evidence Extraction & Grounding*: Engineered P2 Evidence Extractor, source metadata bindings, and empirical data extraction cards. (20%)
* **Prashan Mishra** (`S24CSEU1011`) — *Report Generation & Citation Discipline*: Developed P3 Report Synthesizer prompt, few-shot bracketed citation rules, and Fact/Interpretation schema. (20%)
* **Aayushman Mathpati** (`S24CSEU1033`) — *Verification Logic & NLI Entailment*: Implemented claim atomization logic, entailment classification rubric, and hallucination calculation. (20%)
* **Shantanu Kumar** (`S24CSEU1041`) — *Benchmarking & Testing*: Formulated the 12-case test suite (7 normal, 3 edge, 2 invalid), edge-case validation, and prompt iteration logs. (20%)

---           

## What CiteScout does

CiteScout researches a question in published papers and keeps only claims a source can back up. It also
checks the citations in any pasted chatbot answer. Models read and write; code and a second model check them.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r code/engine/requirements.txt
npm --prefix frontend install
npm --prefix frontend run build
.venv/bin/uvicorn engine.api:app --app-dir code --port 8000
```

Then open http://localhost:8000. Put free-tier keys in a `.env` file first (it is Git-ignored):

```
GEMINI_API_KEY=...
GROQ_API_KEY=...
```

While editing the interface, keep the API running and also run `npm --prefix frontend run dev`
(http://localhost:5173). Offline tests: `.venv/bin/pytest`.

## Layout

```text
code/engine/     pipeline, citation checker, API, prompts
code/tests/      offline tests
frontend/        React interface
evaluation/      benchmark scripts, measured results and known limits
prompts/         earlier prompt versions (v1, v2, final)
test-data/       Milestone 2 test records
docs/            Milestone 2 documents
```

## About the Milestone 2 material

The files in `docs/` and `test-data/` are kept as submitted. They describe an earlier prototype whose
Streamlit app returned scripted answers and made no model calls. That app has been removed and replaced by
the engine above. Current measured results are in [evaluation/README.md](evaluation/README.md).

## Deploying to Vercel (free Hobby plan)

Run these from the project root. `.vercelignore` keeps `.env` and local data out of the upload.

```bash
npx vercel link
npx vercel env add GEMINI_API_KEY production
npx vercel env add GROQ_API_KEY production
npx vercel --prod
```

Vercel builds the frontend itself, so a GitHub import works too: add the two keys as environment variables there. On the hosted site the Library shows only the runs in `samples/runs/`, new runs and the cache are kept temporarily, and the daily call caps are only approximate.
