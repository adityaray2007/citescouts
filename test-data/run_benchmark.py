"""
CiteScout: Automated Benchmark & Test Suite Runner
Executes all 12 test cases against the pipeline and generates execution traces for Section 4.
"""

import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code")))
from pipeline import CiteScoutPipeline

def run_tests():
    data_path = os.path.join(os.path.dirname(__file__), "test_cases.json")
    with open(data_path, "r") as f:
        tests = json.load(f)

    pipeline = CiteScoutPipeline()
    print("=" * 70)
    print("CITESCOUT MILESTONE 2 BENCHMARK RUNNER (12 TEST CASES)")
    print("=" * 70)

    passed = 0
    results = []

    for t in tests:
        t_no = t["test_no"]
        t_input = t["input"]
        t_type = t["type"]
        print(f"\n[Running Test #{t_no} | Type: {t_type}] Input: {t_input[:50]}...")

        if t_type == "Invalid":
            # Expect validation error
            res = pipeline.execute_full_pipeline(t_input)
            if not res["success"]:
                print(f"  -> Successfully caught invalid input: {res['error']}")
                passed += 1
                results.append({"test_no": t_no, "status": "Pass", "note": "Validation Guardrail Triggered"})
            else:
                print("  -> FAILED: Expected guardrail rejection but pipeline succeeded.")
                results.append({"test_no": t_no, "status": "Fail", "note": "Failed to catch invalid input"})
        else:
            res = pipeline.execute_full_pipeline(t_input)
            if res["success"]:
                audit = res["audit"]
                print(f"  -> Success: Decomposed into 3 sub-queries, {audit['total_claims_audited']} claims audited, Hallucination Rate: {audit['hallucination_rate_percent']}%")
                passed += 1
                results.append({"test_no": t_no, "status": "Pass", "note": f"Audited {audit['total_claims_audited']} claims"})
            else:
                print(f"  -> FAILED: {res.get('error')}")
                results.append({"test_no": t_no, "status": "Fail", "note": res.get("error")})

    print("\n" + "=" * 70)
    print(f"SUMMARY: {passed} / {len(tests)} TESTS PASSED ({round(passed/len(tests)*100, 1)}%)")
    print("=" * 70)

    output_log_path = os.path.join(os.path.dirname(__file__), "test_execution_log.txt")
    with open(output_log_path, "w") as out_f:
        out_f.write(f"CiteScout Test Suite Execution Log\nTotal Tests: {len(tests)}\nPassed: {passed}\n\n")
        for r in results:
            out_f.write(f"Test #{r['test_no']}: {r['status']} ({r['note']})\n")
    print(f"Saved execution log to {output_log_path}")

if __name__ == "__main__":
    run_tests()
