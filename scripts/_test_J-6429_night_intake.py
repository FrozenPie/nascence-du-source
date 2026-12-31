"""J-6429 / D-1754: follow-line intake cap, newest first, parking; one-off backlog move. Temp dirs only."""
import asyncio
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core import follow_line as fl, night_intake, night_queue  # noqa: E402
import night_backlog_park as bp  # noqa: E402


def item(folder, age_s, q_id, extra=None):
    p = Path(folder) / f"{int((time.time() - age_s) * 1000):015d}_{q_id}.wait.json"
    night_queue.write(p, {"q_id": q_id, "queued": time.time() - age_s, "ent": {"q": q_id}, "cargo": {},
                          "stops": {}, "tries": 0, **(extra or {})})
    return p


tmp = Path(tempfile.mkdtemp(prefix="j6429_"))

# intake: room until CAP_PER_DAY in 24 h; old stamps age out
d, now = tmp / "intake", time.time()
for i in range(night_intake.CAP_PER_DAY - 1):
    night_intake.record(d, now)
assert night_intake.has_room(d, now)
night_intake.record(d, now)
assert not night_intake.has_room(d, now)
assert night_intake.has_room(d, now + night_intake.DAY_S + 1)

# fire() refuses when the budget is spent, and the entry is not touched
touched = []
fl.NIGHT_DIR, fl.JUDGE_AT_NIGHT = d, True
fl.enabled, fl._entry, fl._ride = lambda: True, lambda q: {}, lambda *a, **k: None
fl._set_line = lambda q, **f: touched.append((q, f.get("state")))
assert fl.fire("x") is False and not touched

# drain: newest first, items past PARK_AFTER_S parked, nothing deleted
q = tmp / "queue"
item(q, night_intake.PARK_AFTER_S + 60, "stale")
item(q, 3600, "older")
item(q, 60, "newer")
order = []


async def judge(text, cargo, q_id):
    order.append(q_id)
    return {}


async def finish(*a, **k):
    return {"return_text": ""}


fl.NIGHT_DIR, fl.FOLLOW_LINE = q, "shadow"
fl._judge, fl._finish, fl._asleep_for_judging = judge, finish, lambda: True
assert asyncio.run(fl.night_drain()) == 2
assert order == ["newer", "older"], order
assert [p.name.split("_")[1] for p in (q / "held").iterdir()] == ["stale.wait.json"]
assert ("stale", "parked") in touched

# one-off: follow-line all parked, commitment newest 5 per stand kept; dry run moves nothing
f, c = tmp / "f", tmp / "c"
for i in range(3):
    item(f, 100 + i, f"f{i}")
for i in range(8):
    item(c, 100 + i, f"a{i}", {"row": {"stand_id": "A"}})
item(c, 500, "b0", {"row": {"stand_id": "B"}})
dry = bp.run(f, c, False)
assert dry["follow_line"]["move"] == 3 and dry["commitment"] == {"waiting": 9, "move": 3, "keep": 6, "waiting_now": 9}
assert not (c / "held").exists()
bp.run(f, c, True)
assert len(list((f / "held").iterdir())) == 3 and not night_queue.files(f, "wait")
assert sorted(p.name.split("_")[1][:2] for p in (c / "held").iterdir()) == ["a5", "a6", "a7"]
print("OK J-6429")
