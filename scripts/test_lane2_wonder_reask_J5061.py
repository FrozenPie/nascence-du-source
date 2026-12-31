"""J-5061: offline pins for core/lane2_wonder_reask.py (no hub, no model)."""
import asyncio, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
from core import lane2_wonder_reask as w
from core.lane2 import _wonder_stems

_shipped = w.WONDER_REASK  # J-6451: shipped OFF since 2026-12-25 (F-7672); was ON 12-10 to 12-25 (J-5292)
assert _shipped is False, "WONDER_REASK ships off (J-6451); flipping it on again needs a new ruling"
w.WONDER_REASK = False
assert not w.should_reask(False, "lexical-repeat", "What causes the owl call?")      # flag off
w.WONDER_REASK = True
assert w.should_reask(False, "lexical-repeat", "x?")
assert not w.should_reask(True, "ok", "x?")
assert not w.should_reask(False, "not-world-question", "x?")
assert not w.should_reask(False, "lexical-repeat", "")
w.WONDER_REASK = False

pc = {"world": {"sounds": ["morepork_call"], "weather": "drizzle", "tide level": 0.4, "smells": []}}
rows = [{"ts": 100.0, "wonder": "What causes the morepork call at night?"},
        {"ts": 101.0, "wonder": "What is the morepork saying?"}]
pick = w.pick_percept(pc, rows, 200.0, _wonder_stems)
assert pick is not None and pick[0] != "sounds", pick      # sounds is the most wondered; rotate away
assert w.pick_percept(pc, rows, 200.0, _wonder_stems) == pick   # deterministic
assert w.pick_percept({}, rows, 200.0, _wonder_stems) is None
assert "drizzle" in w.build_user_prompt("weather", "drizzle")
# F-7018 / J-6042: the re-ask log's own rows count, failed calls included (the main stream never mentions the moon)
pc2 = {"world": {"moon_illum": 0.4, "weather": "drizzle"}}
main = [{"ts": 100.0, "wonder": "Where does the drizzle go?"}]
assert w.pick_percept(pc2, main, 200.0, _wonder_stems)[0] == "moon_illum"
failed = [{"ts": 110.0, "called": True, "percept_field": "moon_illum", "cause": "timeout", "new_wonder": ""},
          {"ts": 150.0, "called": True, "percept_field": "moon_illum", "cause": "empty", "new_wonder": ""}]
assert w.pick_percept(pc2, main, 200.0, _wonder_stems, failed)[0] == "weather"
assert w.pick_percept(pc2, main, 110.0 + w.REASK_WINDOW_S + 60.0, _wonder_stems, failed[:1])[0] == "moon_illum"   # aged out
assert w.pick_percept(pc2, main, 200.0, _wonder_stems, [{"ts": "x"}, None])[0] == "moon_illum"             # bad rows skipped
# end to end on temp stores with a stubbed hub that always fails: successive calls rotate through the fields
import json, tempfile
from pathlib import Path
from core import lane2 as l2
tmp = Path(tempfile.mkdtemp(prefix="J-6042_"))
w._LOG, l2._LOG_WONDER = tmp / "reask.jsonl", tmp / "would_ask.jsonl"


async def _dead_hub(text):
    return None, 90.0, "timeout"


w._ask_hub = _dead_hub
for i in range(4):
    asyncio.run(w.reask(pc2, "x?", "lexical-repeat", 1000.0 + i))
got = [json.loads(line)["percept_field"] for line in w._LOG.read_text(encoding="utf-8").splitlines()]
assert got == ["moon_illum", "weather", "moon_illum", "weather"], got
# J-6120 / F-7095: the clock is never offered to the re-ask, even as the only listed percept
assert w.pick_percept({"world": {"clock": "14:05"}}, [], 200.0, _wonder_stems) is None
assert w.pick_percept({"world": {"clock": "14:05", "weather": "drizzle"}}, main, 200.0, _wonder_stems)[0] == "weather"
w._LOG = tmp / "clock_only.jsonl"
asyncio.run(w.reask({"world": {"clock": "14:05"}}, "x?", "lexical-repeat", 2000.0))
assert not w._LOG.exists()      # no call, no row
r = w.asked_repeat_share([{"would_ask": True, "wonder": "Why does the owl call at dusk?"},
                          {"would_ask": True, "wonder": "Why does the owl call at dusk?"},
                          {"would_ask": False, "wonder": "ignored"}])
assert r["asked"] == 2 and r["repeats"] == 1, r
# hook never raises and is a no-op with the flag off (no running loop needed)
w.after_wonder_schedule_reask(pc, "x?", False, "lexical-repeat", 1.0)
print("OK")
