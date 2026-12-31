"""core/out_of_nowhere.py: every store (read and write side) is a temp path; live data/ is not touched."""
import json
import os
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

from core import out_of_nowhere as oon                                        # noqa: E402
from nodes.idle_thought.seed_part_out_of_nowhere import seed_part_out_of_nowhere  # noqa: E402

FAILS = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


class Zero:
    def random(self):
        return 0.0

    def choice(self, seq):
        return seq[0]


def row(qid, q, **kw):
    base = {"id": qid, "q": q, "kind": "question", "status": "faded", "source": "asked", "born": time.time() - 2 * 86400,
            "line": {"state": "waiting"}, "asked_by": {}}
    base.update(kw)
    return base


def main():
    tmp = Path(tempfile.mkdtemp(prefix="oon_"))
    now = time.time()
    asked = now - 2 * 86400
    thought = "I watched the tide. " + "The water kept moving and I kept looking. " * 80 + "Why does it turn?"
    good = row("good", "Why does the tide turn?", asked_by={"train_id": "t_1", "ts": asked})
    rows = [good, row("dream", "how does a gull work?"), row("dream2", "What is it?", source="dream"),
            row("deed", "I want to mend the net", source="intention"), row("q", "Held?", line={"state": "queued_judge"}),
            row("p", "Held too?", line={"state": "pending"}), row("s", "Dismissed?", status="set_down"),
            row("o", "Open?", status="open")]
    (tmp / "frontier.json").write_text(json.dumps({"questions": rows}), encoding="utf-8")
    (tmp / "mono.jsonl").write_text(json.dumps({"ts": asked + 1, "train_id": "t_1", "thought": thought}) + "\n",
                                    encoding="utf-8")
    db = tmp / "m.db"
    c = sqlite3.connect(db)
    c.execute("CREATE TABLE fragment_context(tuple_ts REAL, source TEXT, place TEXT)")
    c.execute("CREATE TABLE activity_events(ts REAL, action_type TEXT, target TEXT)")
    c.execute("CREATE TABLE source_state(kind TEXT, id TEXT, confidence REAL)")
    c.execute("INSERT INTO fragment_context VALUES (?,?,?)", (asked + 30, "experienced:lived", "the_shore"))
    c.execute("INSERT INTO activity_events VALUES (?,?,?)", (asked + 60, "librarian", "x" * 40))
    c.commit()
    c.close()
    oon.FRONTIER_PATHS = (tmp / "frontier.json", tmp / "missing.json")
    oon.MONOLOGUE_LOG, oon.DB_PATH, oon.SHADOW_LOG = tmp / "mono.jsonl", db, tmp / "logs" / "shadow.jsonl"
    memory = "The tide is pulled by the moon. " * 100
    oon.related_memories = lambda q, already="": ([{"content": memory.strip(), "origin": "study", "confidence": None,
                                                    "relevance": 0.9, "fragment_id": "f"}], "")
    before = (tmp / "frontier.json").read_bytes()

    check("pool holds only the eligible row", [r["id"] for r in oon.load_pool()] == ["good"])
    out = oon.record(now, rng=Zero())
    text = (out or {}).get("text", "")
    check("assembled", text.startswith('Out of nowhere I think of this.\n\nA question I asked: "Why does the tide turn?"'))
    check("thought whole", thought.strip() in text)
    check("memory whole, no confidence shown", f"- {memory.strip()} (study)" in text)
    check("place", "Where: the shore" in text)
    check("clipped activity target leaves the field out", "What I was doing" not in text)
    check("no finding, no field", "Since then" not in text)
    check("row appended", len(oon.SHADOW_LOG.read_text(encoding="utf-8").splitlines()) == 1)
    check("spaced", oon.record(now + 60, rng=Zero()) is None)
    check("item rests", oon.record(now + oon.MIN_GAP_S + 1, rng=Zero()) is None)
    noon = time.mktime(time.localtime(now)[:3] + (12, 0, 0, 0, 0, -1))
    check("daily cap", not oon.due(noon + 11 * 3600, [(noon - h * 3600, "a") for h in (0, 4, 8)]))
    check("frontier untouched", (tmp / "frontier.json").read_bytes() == before)
    check("clipped test", oon.is_clipped("and the unsee") and not oon.is_clipped("Done."))

    oon.SHADOW_LOG = tmp / "second.jsonl"
    os.environ.pop("OUT_OF_NOWHERE_RECORD", None)
    check("switch off does nothing", oon.maybe_record(rng=Zero()) is None)
    os.environ["OUT_OF_NOWHERE_RECORD"] = "1"
    seed_part_out_of_nowhere(True)
    check("held quiet does nothing", not oon.SHADOW_LOG.exists())
    thread = oon.maybe_record(rng=Zero())
    if thread:
        thread.join(20)
    check("background record", thread is not None and oon.SHADOW_LOG.exists())

    oon.FRONTIER_PATHS = (tmp / "nope.json",)
    oon.SHADOW_LOG = tmp / "third.jsonl"
    check("missing stores do not raise", oon.record(now, rng=Zero()) is None)
    print("FAILED: " + ", ".join(FAILS) if FAILS else "ALL PASS")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
