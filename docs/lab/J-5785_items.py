"""J-5785: build about 40 real follow_line claim+grounds+why items (whole text) from the shadow log. Read-only."""
import json, sqlite3
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent / "J-5785_data"; OUT.mkdir(exist_ok=True)
rows = [json.loads(l) for l in (ROOT / "data/logs/follow_line_shadow.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
items, seen, skipped = [], set(), 0
db = sqlite3.connect((ROOT / "data/memory/nascence.db").as_uri() + "?mode=ro", uri=True)


def whole(fid):
    """The log keeps 120 characters of each ground, so the whole text is read back from his memory (read-only)."""
    row = db.execute("select content from memory_fragments where fragment_id=?", (fid,)).fetchone()
    return row[0] if row else None
for r in reversed(rows):
    c = r.get("cargo") or {}
    g, why, j = c.get("grounds"), c.get("why") or {}, r.get("judged") or {}
    if r.get("kind") != "would_return" or not g or not why.get("text") or r.get("q_id") in seen:
        continue
    if str(j.get("a_how", "")) not in ("agreed", "tiebreak"):
        continue                                            # rows the live panel actually ruled on
    parts = why.get("parts") or []
    wtext, idx = (parts[0]["text"], parts[0].get("grounds")) if parts and parts[0].get("text") else (why["text"], None)
    ap = j.get("a_parts") or []
    pairs = [(i, x) for i, x in enumerate(g, 1) if not idx or i in idx]
    if not pairs:
        continue
    pairs = [(i, {**x, "text": whole(x.get("fragment_id"))}) for i, x in pairs]
    if any(x["text"] is None for _, x in pairs) or sum(len(x["text"]) for _, x in pairs) > 18000:
        skipped += 1
        continue                                            # never cut: an item that cannot go whole is left out
    seen.add(r["q_id"])
    items.append({"q_id": r["q_id"], "ts": r["ts"], "claim": r["q"], "why": wtext,
                  "grounds": "\n".join(f"[{i}] ({x.get('origin','')}) {x.get('text','')}" for i, x in pairs),
                  "panel": (ap[0]["a"] if ap else j.get("a")), "return_text": r.get("return_text", "")})
    if len(items) == 40:
        break
(OUT / "items.json").write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
import collections
print("skipped", skipped); print(len(items), collections.Counter(i["panel"] for i in items), "max chars", max(len(i["grounds"]) for i in items),
      "with did-not-settle", sum("did not settle" in i["return_text"] for i in items), "empty ground text", sum(") \n" in i["grounds"] for i in items))
