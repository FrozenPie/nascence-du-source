"""Watch for model replies cut off by a token cap (data/llm_json_salvage.jsonl, written by model_client.extract_json).
Prints per-caller counts and how many replies sat near the cap (chars >= 0.8 * max_tokens * 3.5).
Usage: python scripts/salvage_watch.py [hours=24]   Exit 1 if any caller has >= 3 near-cap cuts (so it can gate a check)."""
import json, sys, time
from collections import Counter
from pathlib import Path

hours = float(sys.argv[1]) if len(sys.argv) > 1 else 24.0
path = Path(__file__).resolve().parent.parent / "data" / "llm_json_salvage.jsonl"
rows = []
if path.exists():
    for line in path.open(encoding="utf-8", errors="replace"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("ts", 0) >= time.time() - hours * 3600:
            rows.append(r)
total, near = Counter(), Counter()
for r in rows:
    k = f'{r.get("by","?")} {r.get("fn","")}'.strip()
    total[k] += 1
    mt = r.get("max_tokens") or 0
    if mt and r.get("chars", 0) >= 0.8 * mt * 3.5:
        near[k] += 1
print(f"{len(rows)} salvaged replies in the last {hours:g} h")
for k, n in total.most_common(15):
    print(f"  {n:4d}  near-cap {near[k]:3d}  {k}")
sys.exit(1 if any(v >= 3 for v in near.values()) else 0)
