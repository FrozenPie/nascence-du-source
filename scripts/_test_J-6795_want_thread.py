"""J-6795: a want is stamped with its thread ids and the lapsed-want shadow links on them. Temp paths, no model."""
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                                    # noqa: E402,F401
assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
from core import intention_goal_shadow as S, intentions as I, profile   # noqa: E402
from nodes.idle_thought.after_thought_want_thread import after_thought_want_thread   # noqa: E402

assert not profile.LIVE
tmp = Path(tempfile.mkdtemp(prefix="j6795_"))
I._F, I._LOG, S._OUT = tmp / "i.json", tmp / "i.jsonl", tmp / "s.jsonl"
FAILS = 0


def check(name, ok):
    global FAILS
    print(("  ok   " if ok else "  FAIL ") + name)
    FAILS += (not ok)


class Node:
    _want_willed = ""


WILLED = "I will split the fallen logs with the axe before the light goes."
I.stage("chop", "wood", WILLED, "busy:fire", "garden", deed="split the logs")
I.stage("light", "lamp", "Another thought about the lamp entirely.", "busy:fire", "study")
n = Node(); n._want_willed = WILLED
check("stamps only the row with these words", after_thought_want_thread(n, "frag1", {"id": "p1", "event": "born"}) == 1)
rows = {r["family"]: r for r in I._load()["open"]}
check("ids on the row", rows["chop"].get("thread_pursuit_id") == "p1" and rows["chop"].get("thread_fragment_id") == "frag1")
check("other row untouched", "thread_fragment_id" not in rows["light"])
check("willed words cleared", n._want_willed == "")
n._want_willed = WILLED
check("first ids kept", after_thought_want_thread(n, "frag2", None) == 0)
n._want_willed = "Another thought about the lamp entirely."
check("no pursuit: fragment id alone", after_thought_want_thread(n, "frag3", None) == 1)
reg = [{"id": "p1", "question": "Unrelated words entirely?", "status": "active", "last_touched": time.time()}]
r = S.build_row(rows["chop"], reg)
check("shadow links on thread id", r["pursuit_id"] == "p1" and r["link"] == "thread_id" and r["thread_fragment_id"] == "frag1")
print(f"FAILS={FAILS}")
