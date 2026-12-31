"""J-4415: backfill-measure recurrence of graded-ok multi-hand sequences from a hands_trace.jsonl (read-only).
Usage: python scripts/skill_recipe_recurrence.py [path]  -- prints a summary only."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import skill_recipes_shadow as s  # noqa: E402

p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data" / "hands_trace.jsonl"
rows, total, multi = [], 0, 0
for l in open(p, encoding="utf-8"):
    try:
        r = json.loads(l)
    except Exception:
        continue
    total += 1
    if len(r.get("hands") or []) >= 2:
        multi += 1
    rec = s.build_recipe(r.get("hands"), r.get("location", ""), r.get("act_kind", ""))
    if rec:
        rows.append(rec)
print({"trace_rows": total, "multi_hand_rows": multi, **s.recurrence(rows)})
