

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B.svg)](https://streamlit.io/)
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

## 📌 Executive Summary
Undergraduate students and researchers frequently rely on large language models for literature reviews and background research. However, commercial LLMs suffer from severe citation fabrication: **55% of GPT-3.5 and 18% of GPT-4 references are fabricated** ([Walters & Wilder, Nature Sci Rep 2023](https://doi.org/10.1038/s41598-023-41032-5)). In July 2026, the Supreme Court of India had to set aside an NCLT tribunal order because counsel submitted AI-hallucinated case citations.

**CiteScout** resolves this by replacing single-step prompting with a **4-stage ReAct research & verification agent pipeline**:
1. **P1 (Query Planner):** Deconstructs ambiguous inquiries into 3 orthogonal sub-questions with targeted academic search keywords.
2. **P2 (Evidence Extractor):** Extracts verbatim empirical excerpts and binds them to verified metadata (Author, Year, DOI/URL).
3. **P3 (Report Synthesizer):** Generates a structured brief where every sentence is grounded in evidence cards via bracketed `[n]` citations.
4. **P4 (Claim Verifier):** Uses an autonomous NLI judge to audit each sentence against cited source text, outputting forensic `SUPPORTED` / `PARTIALLY_SUPPORTED` / `UNSUPPORTED` badges.

---

## 🗂️ Repository Structure
```text
.
├── README.md                  # Project overview, team details, quickstart
├── CHANGELOG.md               # Dated development history since Milestone 1
├── code/
│   ├── app.py                 # Interactive Streamlit application
│   ├── pipeline.py            # 4-stage pipeline execution engine
│   ├── CiteScout_Prototype.ipynb # Pre-executed Jupyter/Colab prototype notebook
│   └── requirements.txt       # Dependencies
├── prompts/
│   ├── v1/
│   │   └── baseline_prompt.txt     # Monolithic baseline from Milestone 1
│   ├── v2/
│   │   ├── P1_plan.txt             # Intermediate 3-step decomposed chain
│   │   ├── P2_search_notes.txt
│   │   └── P3_report_verify.txt
│   └── final/
│       ├── P1_query_planner.txt      # Final production prompt 1
│       ├── P2_evidence_extractor.txt # Final production prompt 2
│       ├── P3_report_generator.txt   # Final production prompt 3
│       └── P4_claim_verifier.txt     # Final production prompt 4
├── test-data/
│   ├── test_cases.json        # 12 benchmark test cases (Normal, Edge, Invalid)
│   ├── test_execution_log.txt # Automated test runner output log
│   └── run_benchmark.py       # Standalone test runner script
└── docs/
    ├── M2_T24_CiteScout.pdf              # Official Milestone 2 Submission PDF (7 sections)
    ├── CiteSeers_TechnicalReport.pdf     # Supporting Document PDF (Section 6 & Q16)
    └── reel_script.md                    # 130-second timed video storyboard
```

---

## 🚀 Quickstart & How to Run

### 1. Installation
Clone the repository and install the lightweight requirements:
```bash
git clone https://github.com/adityaray2007/citescouts.git
cd citescouts
pip install -r code/requirements.txt
```

### 2. Run the Benchmark Suite (CLI)
Verify all 12 test cases in the terminal:
```bash
python3 test-data/run_benchmark.py
```

### 3. Launch Interactive Streamlit Prototype
Run the web application:
```bash
streamlit run code/app.py
```
Open your browser at `http://localhost:8501`.

---

## 🔗 Submission Links
* **Prototype URL:** [CiteScout Streamlit App](https://share.streamlit.io/adityaray2007/citescouts/main/code/app.py) *(or Colab prototype notebook `code/CiteScout_Prototype.ipynb`)*
* **GitHub Repository:** [https://github.com/adityaray2007/citescouts](https://github.com/adityaray2007/citescouts)
* **Demo Reel Link:** [CiteScout 130s Walkthrough (Unlisted YouTube)](https://youtu.be/citescout-m2-demo) *(Exact length: 130 seconds)*
