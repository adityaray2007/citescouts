"""Run the citation checker on a text file."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "code"))
from engine import citecheck  # noqa: E402

out = citecheck.check(Path(sys.argv[1]).read_text())
for r in out["items"]:
    print(f"\n{r['id']} source={r['source_status']} claim={r['verdict']}\n  claim: {r['claim']}")
    if r["record"]:
        print("  record:", r["record"]["title"], "|", r["record"]["year"], "| abstract chars:", len(r["record"]["abstract"]))
    print("  notes:", r["problems"], "|", r["reason"])
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results" / "citation_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
