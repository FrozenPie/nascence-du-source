"""J-6580 / F-7832: a thread_slot that gives up while the lane loop is blocked must not leave a slot held, and the
lane says who holds each slot. No model calls, no data files."""
import asyncio
import logging
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import lane_scheduler as ls  # noqa: E402


async def blocked_loop_thread_slot() -> int:
    """The loop takes the worker's slot, then stalls past the worker's wait before it can hand the result back."""
    async with ls.slot():
        pass                                    # the lane learns its loop
    real = ls.acquire

    async def acquire_then_stall(*a, **k):
        tok = await real(*a, **k)
        asyncio.get_running_loop().call_soon(time.sleep, ls.MAX_WAIT_S + 5.9)   # RAM starvation on 12-23
        return tok

    ls.acquire = acquire_then_stall

    def worker():
        with ls.thread_slot():
            pass

    t = threading.Thread(target=worker)
    t.start()
    while t.is_alive():
        await asyncio.sleep(0.2)
    await asyncio.sleep(0.2)
    ls.acquire = real
    return ls._active


async def holders() -> None:
    class Grab(logging.Handler):
        seen: list = []

        def emit(self, r):
            self.seen.append(r.getMessage())

    ls.logger.addHandler(Grab())
    async with ls.slot(ls.TIER_IDENTITY, "http://x:1"):
        h = ls.status()["holders"]
        assert len(h) == 1 and h[0]["tier"] == 1 and h[0]["server"] == "http://x:1", h
        assert "holders" in h[0]["who"], h          # the calling function is named
        assert not Grab.seen
        ls.HOLD_WARN_S = 0.0
        ls.status()
        ls.status()
        assert len(Grab.seen) == 1 and "held" in Grab.seen[0], Grab.seen
    assert ls.status()["holders"] == [] and ls._active == 0


async def main() -> None:
    ls.MAX_WAIT_S = 0.1
    left = await blocked_loop_thread_slot()
    assert left == 0, f"LOST SLOT: {left} held with no call"
    await holders()
    print("PASS _test_J-6580_lane_holders")


asyncio.run(main())
