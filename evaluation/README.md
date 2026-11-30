# Measured results (29 November 2026)

Models: `gemini-3.5-flash-lite` (writer), `openai/gpt-oss-120b` on Groq (judge).

## Offline tests
29 passed (`pytest`). Models and search are faked in these.

## Verifier on hand-labelled cases (`eval_verifier.py`)
17 of 18 correct. The set is small and written by the developer; 16 of the cases are easy to moderate.
The miss: a quote from a carbon **trading** paper was accepted as support for a claim about carbon **taxation**.

## Citation checker (`check_citations.py sample_citations.txt`)
Five references taken from the earlier project material plus one invented one:
1 confirmed and supported, 3 flagged as wrong paper / wrong authors, 1 DOI not found.

## Benchmark: single prompt vs pipeline (5 questions, one run each, `benchmark.py`)

| | Single prompt (v1, no search) | Pipeline |
|---|---|---|
| References listed | 15 | 32 |
| Confirmed in a registry | 2 | 32 |
| Identifier not found | 2 | 0 |
| Could not be checked (no identifier, web or placeholder link) | 11 | 0 |
| Cited claims | 16 | 43 |
| Judged supported | 0 | 41 |
| Judged partial or unsupported | 3 | 2 |
| Could not be judged | 13 | 0 |

Read with care:
- "Could not be checked" does not mean fake. 6 of the baseline's 15 references were `example.com` links.
- The baseline had no search tool, so this compares a whole system with a bare prompt, not prompts alone.
- Pipeline references come from registry metadata, so finding them again is expected by design.
- The judge model also audits inside the pipeline, which favours the pipeline. Hand-check a sample.
- Measured before the last two verifier changes (paper title shown to judge, subject-mismatch rule).
- Five questions and one run each is too few for a percentage claim.

## Iteration log (observed today)

| Problem seen | Change | Result |
|---|---|---|
| Correct Hindi claim flagged: the 4 in "जीपीटी-4" read as a quantity | Number check ignores digits attached to names | Unit test passes |
| Citation parser returned a bare list and crashed the checker | Accept list replies | Unit test passes |
| Parser left title and authors empty, so wrong-paper DOIs showed as found | Read them from the reference text in code | 3 mismatches now caught |
| Claim citing two papers was judged against each alone | Judge once against all cited abstracts | Unit test passes |
| Carbon trading quote accepted for a carbon taxation claim | Give judge the title; add subject-mismatch rule | **Still fails** |
| OpenAlex throttled keyless searches | Short retry only; optional free key; other indexes carry on | Runs still finish |

## Known limits
- Abstracts only, not full papers.
- Search quality varies: some sources are low-quality repository or student items, and some are only loosely relevant.
- Court rulings, news and web pages are not covered.
- Hindi output can contain stray characters from other scripts (seen once).
- A "supported" verdict means supported by the quoted text, not that the finding is true.
