"""J-5624: the journal grounding shadow grades sources with the author's date labels, text whole. No model, temp log."""
import asyncio
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import journal_grounding_shadow as gs, journal_rollup as jr, left_lane, memory_levels as ml

TS = time.mktime(datetime(2026, 11, 16, 12).timetuple())
LONG = "I walked the shore. " * 200
seen, rows = [], []


async def fake_grade(gist, sources):
    seen.append(list(sources))
    return {"faithful": 1.0, "feedback": "", "invented": ["Mon Nov 16"]}


left_lane.grade_gist_faithfulness = fake_grade
ml._in_wider_store = lambda term: False
gs._LOG = Path(tempfile.mkdtemp()) / "log.jsonl"
gs._sl.append = lambda path, row: rows.append(row)
gs._fetch_cap = lambda wid, stream: ("f1", "On Mon Nov 16 I walked the shore.")
srcs = [("a", TS, LONG), ("b", TS + 60, LONG + "x"), ("c", TS + 120, "short")]
jr._week_sources = lambda s, e: (srcs, [])

asyncio.run(gs.grade_week("2026-W47", "did"))
assert seen[0] == [f"Mon Nov 16: {t}" for _f, _t, t in srcs], "full set labelled and whole"
assert len(seen[1]) == 2 and all(x.startswith("Mon Nov 16: ") for x in seen[1]), "shown subset labelled"
assert rows[0]["source_labels"] == "author" and rows[0]["invented_genuine"] == []
assert rows[0]["shown_invented_genuine"] == []


class _Conn:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def execute(self, *a): return self
    def fetchone(self): return {"fragment_id": "m1", "content": "[my moon — 2026-11-09] The week of Mon Nov 16."}


from core.memory import store
store._connect = lambda: _Conn()
jr.moon_bounds = lambda mid: (0.0, 1.0)
jr._moon_sources = lambda s, e: ([("a", TS, LONG)], [])
seen.clear()
asyncio.run(gs.grade_moon("2026-11-09", "did"))
assert seen[0] == [f"week of Mon Nov 16: {LONG}"]
assert rows[1]["source_labels"] == "author"
print("PASS")
