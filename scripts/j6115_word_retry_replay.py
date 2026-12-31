"""J-6115 replay: which logged zero-hit librarian asks does the word-heading retry answer?

Read-only. Reads data/librarian_log.jsonl (argument 1) and the catalogue CSV. For each n_hits==0 row
with headings: what today's code (headings, then first segments) finds, and, when that is nothing,
what the word retry finds. Writes per-row titles for hand-checking. No model calls.
Run from the tree under test; argument 2 is the output dir (default docs/lab/J-6115_data).
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import librarian, library_hand  # noqa: E402

log = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:/Nascence/data/librarian_log.jsonl")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs" / "lab" / "J-6115_data"
out.mkdir(parents=True, exist_ok=True)
random.seed(6115)
_CACHE = list(library_hand._rows())
library_hand._rows = lambda: iter(_CACHE)
rows = [json.loads(line) for line in open(log, encoding="utf-8") if line.strip()]
zero = [r for r in rows if r.get("n_hits", 0) == 0 and r.get("subjects")]
res = []
for r in zero:
    s = r["subjects"]
    if library_hand.search_by_subjects(s, 8, "distinct") or library_hand.search_by_subjects(
            librarian.normalise_headings(s), 8, "distinct"):
        continue
    words = librarian.word_headings(s)
    hits = library_hand.search_by_subjects(words, 8, "distinct", True) if words else []
    res.append({"ts": r["ts"], "question": r["question"], "subjects": s, "words": words,
                "titles": [h["title"] for h in hits], "heads": [sorted(
                    library_hand._head_segments(h["subjects"]).intersection(words)) for h in hits]})
since = 1795224540  # 2026-11-21 14:29 NZ, the start of the F-7088 window
summary = {"log_rows": len(rows), "zero_hit_with_headings": len(zero),
           "still_zero_on_todays_code": len(res),
           "answered_by_word_retry": sum(1 for x in res if x["titles"]),
           "since_1121_still_zero": sum(1 for x in res if x["ts"] >= since),
           "since_1121_answered": sum(1 for x in res if x["ts"] >= since and x["titles"])}
(out / "replay.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in res) + "\n",
                                  encoding="utf-8")
(out / "replay_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(json.dumps(summary))
