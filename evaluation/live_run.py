"""Run one or more real questions and print the trail. Usage: python evaluation/live_run.py "question" ..."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))
from engine import llm, pipeline  # noqa: E402

for q in sys.argv[1:]:
    print("=" * 100, f"\nQ: {q}")
    for ev in pipeline.run(q):
        print(f"  [{ev['stage']}] {ev['message']}")
        if ev["type"] == "done":
            r = ev["data"]["result"]
            print(r["markdown"])
            print("WARNINGS:", r["warnings"])
            print("METRICS:", r["metrics"], "| run id", r["id"])
            for c in r["claims"] + r["removed_claims"]:
                if "original" in c:
                    print("  AUDIT", c["id"], c["original"]["verdict"], "->", c["verdict"], "|", c["original"]["text"], "|", c["original"]["reason"])
print("calls used today:", llm.usage_today())
