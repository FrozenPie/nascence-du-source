"""J-5292: offline pins for the re-ask read and the in-flight task reference (temp paths, no hub, no model)."""
import asyncio, gc, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import lane2 as l2, lane2_wonder_reask as w
import wonder_reask_read as rd

wonders = [{"ts": 1.0, "wonder": "Why does the owl call at dusk?", "would_ask": True},
           {"ts": 20.0, "wonder": "Why does the owl call at dusk?", "would_ask": True}]
reasks = [{"ts": 10.0, "called": True, "new_wonder": "Where does drizzle gather first?", "would_ask": True}]
s = rd.summarise(wonders, reasks)
assert s["window_before"] == {"asked": 1, "repeats": 1, "share": 1.0}, s
assert s["window_after"] == {"asked": 2, "repeats": 1, "share": 0.5}, s
assert rd.summarise(wonders, [])["reask"] == "no re-ask rows yet"

# end to end with the flag on, a stubbed hub and a temp log: the task survives a gc and writes one row
w.WONDER_REASK = False  # shipped OFF since 2026-12-25 (J-6451); set True below for the stubbed run only
tmp = Path(tempfile.mkdtemp(prefix="J-5292_"))
w._LOG = tmp / "reask.jsonl"
l2._LOG_WONDER = tmp / "would_ask.jsonl"


async def fake_hub(text):
    await asyncio.sleep(0.05)
    return {"wonder": "Where does the drizzle gather first?"}, 0.05, None


async def main():
    w._ask_hub, w.WONDER_REASK = fake_hub, True
    w.after_wonder_schedule_reask({"world": {"weather": "drizzle"}}, "x?", False, "lexical-repeat", 100.0)
    assert len(w._PENDING) == 1
    gc.collect()
    await asyncio.gather(*list(w._PENDING))
    await asyncio.sleep(0)
    assert not w._PENDING

asyncio.run(main())
row = json.loads(w._LOG.read_text(encoding="utf-8"))
assert row["called"] and row["percept_field"] == "weather" and row["new_wonder"], row
print("OK")
