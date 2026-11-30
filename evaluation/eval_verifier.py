"""Score the verifier on hand-labelled claim/evidence pairs. ok = should pass, bad = should be flagged."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "code"))
from engine import verify  # noqa: E402

data = json.loads((HERE / "verifier_cases.json").read_text())
claims = [{"id": f"C{i}", "text": c["claim"], "evidence": data["evidence"][c["ev"]]}
          for i, c in enumerate(data["cases"], 1)]
got = verify.judge(claims, cache="--fresh" not in sys.argv)
rows, right = [], 0
for i, c in enumerate(data["cases"], 1):
    v = got[f"C{i}"]
    correct = v["verdict"] != "NOT_CHECKED" and (v["verdict"] == "SUPPORTED") == (c["label"] == "ok")
    right += correct
    rows.append({**c, "verdict": v["verdict"], "reason": v["reason"], "correct": correct})
    print("PASS" if correct else "MISS", c["label"], v["verdict"], "|", c["claim"], "" if correct else f"| {v['reason']}")
print(f"{right}/{len(rows)} correct")
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results" / "verifier.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
