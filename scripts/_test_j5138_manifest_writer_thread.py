"""J-5138 (F-5961): the world manifest's live snapshot is written by a writer thread when tick() is called on an
asyncio loop, and inline everywhere else. Temp paths only: assemble() is stubbed (no sensorium / census reads), the
sample log and the ghost index rebuild are switched off, and _LIVE_F / _LOG_F point into a temp directory.
Run: python scripts/_test_j5138_manifest_writer_thread.py
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

fails: list[str] = []


def check(ok: bool, name: str) -> None:
    print(("  PASS " if ok else "  FAIL ") + name)
    if not ok:
        fails.append(name)


import core  # noqa: E402
assert str(Path(core.__file__).resolve()).lower().startswith(str(ROOT.resolve()).lower()), core.__file__
from core import world_manifest as wm, store_persist as sp  # noqa: E402

_next = {"m": {"ts": 0.0, "place": "study", "marker": 0}}
wm.assemble = lambda: dict(_next["m"])
wm._state["last_sample"] = time.time() + 1e9
wm._state["last_index"] = time.time() + 1e9

tmp = Path(tempfile.mkdtemp(prefix="j5138_"))
wm._LIVE_F = tmp / "world_manifest_live.json"
wm._LOG_F = tmp / "world_manifest_log.jsonl"


def on_disk():
    try:
        return json.loads(wm._LIVE_F.read_text(encoding="utf-8")).get("marker")
    except Exception:
        return None


# 1. no event loop: written inline, no thread started
_next["m"]["marker"] = 1
wm.tick()
check(on_disk() == 1, "no event loop: the snapshot is on disk when tick() returns")
check(wm._writer["thread"] is None, "no event loop: the writer thread was never started")

# 2. on an event loop, with a slow disk: tick() does not wait, the newest snapshot wins, nothing is written out of order
_orig = sp.write_text_durable
_writes: list = []
_threads: set = set()


def _slow(path, text, keep_prev=True):
    _threads.add(threading.current_thread().name)
    time.sleep(0.25)
    _orig(path, text, keep_prev)
    _writes.append(json.loads(text).get("marker"))


sp.write_text_durable = _slow


async def _burst():
    took = []
    for i in range(10, 16):
        _next["m"]["marker"] = i
        t0 = time.perf_counter()
        wm.tick()
        took.append(time.perf_counter() - t0)
        await asyncio.sleep(0.02)
    return took


took = asyncio.run(_burst())
check(max(took) < 0.1, f"event loop: tick() returned without waiting on the 250 ms write (slowest {max(took) * 1000:.1f} ms)")
check(on_disk() != 15, "event loop: the last snapshot is still with the writer thread right after the burst")
check(wm.flush_live_write(5.0) is True, "flush_live_write() reports the writer idle")
check(on_disk() == 15, "after the flush the file holds the newest snapshot")
check(_writes == sorted(_writes) and _writes[-1] == 15, f"writes landed in order and ended on the newest ({_writes})")
check(len(_writes) < 6, f"an unwritten older snapshot was replaced, not queued ({len(_writes)} writes for 6 ticks)")
check(_threads == {"world-manifest-live-writer"}, f"every loop-side write ran on the writer thread ({sorted(_threads)})")
check(sp.prev_path_for(wm._LIVE_F).exists(), "the .prev copy is still kept")
check(not wm._LIVE_F.with_name(wm._LIVE_F.name + ".tmp").exists(), "no .tmp left behind")


# 3. live() in the same process sees its own last tick even while the write is in flight
async def _tick_then_live():
    _next["m"]["marker"] = 20
    wm.tick()
    return wm.live()


lv = asyncio.run(_tick_then_live())
check(isinstance(lv, dict) and lv.get("marker") == 20, "live() waits for the pending write and returns the newest snapshot")

# 4. a failing write never reaches the caller and does not kill the thread
def _boom(path, text, keep_prev=True):
    raise OSError("disk says no")


sp.write_text_durable = _boom


async def _one(marker):
    _next["m"]["marker"] = marker
    return wm.tick()


out = asyncio.run(_one(30))
check(out.get("marker") == 30 and wm.flush_live_write(5.0), "a failing write is swallowed; tick() still returns the manifest")
sp.write_text_durable = _orig
asyncio.run(_one(31))
wm.flush_live_write(5.0)
check(on_disk() == 31 and wm._writer["thread"].is_alive(), "the writer thread survived the failure and wrote the next snapshot")

# 5. kill switch: inline again even on the loop
wm.LIVE_WRITE_OFF_LOOP = False
_threads.clear()
sp.write_text_durable = lambda path, text, keep_prev=True: (_threads.add(threading.current_thread().name), _orig(path, text, keep_prev))[1]


async def _inline():
    _next["m"]["marker"] = 40
    wm.tick()
    return on_disk()


check(asyncio.run(_inline()) == 40, "LIVE_WRITE_OFF_LOOP = False: on disk when tick() returns, even on the loop")
check(_threads == {threading.main_thread().name}, f"LIVE_WRITE_OFF_LOOP = False: written on the calling thread ({sorted(_threads)})")
sp.write_text_durable = _orig
wm.LIVE_WRITE_OFF_LOOP = True

print()
if fails:
    print(f"FAILED {len(fails)}: {fails}")
    sys.exit(1)
print("ALL PASS")
