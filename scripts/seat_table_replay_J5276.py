"""Replay the P0 seat table against data/llm_calls.jsonl (read-only). Prints counts and top-N."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import seat_table  # noqa: E402

rep = seat_table.replay()
t = seat_table.build_table()
print(f"table rows {len(t)}; with a seat {sum(1 for r in t.values() if r['seats'])}; mode all inherit")
for k in ("rows", "ok", "ok_ambiguous", "mismatch", "known_drift", "no_seat", "unmapped"):
    print(f"{k}: {rep.get(k, 0)}")
for title, d in (("MISMATCHES", rep["mismatches"]), ("UNMAPPED callers", rep["unmapped_callers"])):
    print(title)
    for k, v in sorted(d.items(), key=lambda x: -x[1])[:15]:
        print(f"  {v:5d} {k}")
sys.exit(0 if rep["mismatch"] == 0 else 1)
