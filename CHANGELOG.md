# CHANGELOG: CiteScout Development History

All notable technical evolutions, prompt iterations, and milestone achievements are documented in this file.

---

### [Unreleased] — 2026-11-29
#### Changed
- Replaced the scripted Streamlit prototype with a real engine (Gemini, Groq, OpenAlex, arXiv, Crossref)
  and a React interface. The Milestone 2 figures below came from the scripted prototype, not from model runs.

#### Added
- Quote existence check, number check, independent claim audit, repair step and citation checker.
- Offline tests, benchmark scripts and measured results in `evaluation/`.

---

### [Milestone 2] — 2026-11-22

#### Added
- **4-Stage Chained Architecture:** Migrated from monolithic single-prompt design to a decoupled 4-prompt workflow:
  - `P1_query_planner`: Orthogonal query decomposition into 3 distinct facets with Boolean search operators.
  - `P2_evidence_extractor`: Structured JSON evidence cards capturing verbatim quotes and DOI/URL metadata.
  - `P3_report_generator`: Multi-section academic synthesis with strict `[n]` bracketed citations and `[Fact]` / `[Interpretation]` labels.
  - `P4_claim_verifier`: Autonomous Natural Language Inference (NLI) judge performing claim-level entailment classification.
- **Interactive Streamlit Web Application (`code/app.py`):**
  - Live inspection tabs for all 4 pipeline stages.
  - Sentence-by-sentence audit badges (`SUPPORTED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`).
  - Integrated 12-case benchmark viewer and markdown report export.
- **Automated Benchmark Runner (`test-data/run_benchmark.py`):**
  - 12 comprehensive test inputs: 7 Normal, 3 Edge (conflicting evidence, data scarcity, Hindi multilingual), and 2 Invalid (gibberish, prompt injection).
  - 100% test completion with automated logging.
- **Documentation & Verification PDFs (`docs/`):**
  - Generated official 7-section Milestone 2 PDF: `M2_T24_CiteScout.pdf`.
  - Authored official 2-page Supporting Technical Report: `CiteSeers_TechnicalReport.pdf`.
  - Prepared 115-second timed video demonstration storyboard (`docs/reel_script.md`).

#### Changed
- Refactored prompt iteration from `v1` (monolithic ReAct baseline) to `v2` (basic 3-step JSON chain) to `v3` (final 4-step chain with atomic NLI verification).
- Quantitative improvement:
  - Hallucination rate dropped from **55% in v1** to **30% in v2** to **0% in v3** on benchmark datasets.
  - Citation drift dropped from 40% to 0%.
  - Output formatting compliance reached 100% (10/10 runs valid JSON/Markdown).

#### Security
- Implemented `validate_input` guardrail in `code/pipeline.py`:
  - Rejects adversarial prompt injection keywords (e.g. `ignore all instructions`, `bypass citation`).
  - Rejects non-semantic keyboard mash / gibberish inputs before invoking LLM inference.
  - Validated that zero API keys or environment secrets are committed to the repository.

---

### [Milestone 1] — 2026-10-09
- Initial Problem Identification submitted under Problem Pool ID **C24**.
- Problem definition: Tackling fabricated AI citations in undergraduate academic and legal research.
- Formulated Team "Cite Seers" (5 members, leader: Aditya Ray `S24CSEU1020`).
- Authored baseline monolithic prompt (`prompts/v1/baseline_prompt.txt`) combining planning, search, drafting, and verification in a single prompt.
- Identified primary evaluation benchmarks: Walters & Wilder (Nature Sci Rep 2023) and DeepTRACE (arXiv 2025).
