"""J-5915 (last_run_error_census_2026-12-11 C4): the recall matrix is never built, nor waited for, on the event loop.

_refresh is replaced by a slow fake, so no database, no embedding model and no file is touched.
"""
import asyncio
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np                              # noqa: E402

from core import associative_recall as ar      # noqa: E402

SLOW_S = 1.5
builds: list = []
active = [0, 0]                                 # [running now, most at once]
fail = [False]


def fake_refresh(now: float) -> None:
    active[0] += 1
    active[1] = max(active)
    try:
        builds.append(threading.current_thread() is threading.main_thread())
        time.sleep(SLOW_S)
        if fail[0]:
            raise RuntimeError("disk gone")
        with ar._MATRIX_LOCK:
            ar._cache.update(ts=now, M=np.ones((1, 2), dtype=np.float32), ids=["new"])
    finally:
        active[0] -= 1


def seed(stale=True, cold=False):
    builds.clear()
    ar._cache.update(ts=0.0 if stale else time.time(), M=None if cold else np.zeros((1, 2), dtype=np.float32),
                     ids=None if cold else ["old"])


async def timed():
    t0 = time.perf_counter()
    c = ar._matrix()
    return c, time.perf_counter() - t0


def wait_idle():
    time.sleep(0.1)
    end = time.time() + 20
    while active[0] and time.time() < end:
        time.sleep(0.05)


failures: list = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        failures.append(name)


ar._refresh = fake_refresh


async def stale_on_loop():
    seed()
    (c1, d1), (c2, d2) = await timed(), await timed()
    check("stale cache on the loop returns at once", d1 < 0.5 and d2 < 0.5)
    check("...with the current snapshot", c1["ids"] == ["old"] and c2["ids"] == ["old"])
    await asyncio.sleep(SLOW_S + 0.7)
    c3, _ = await timed()
    check("...and the finished build is swapped in", c3["ids"] == ["new"])
    check("one build, off the main thread", builds == [False])


asyncio.run(stale_on_loop())
wait_idle()


async def worker_building():
    seed()
    w = threading.Thread(target=ar._matrix)
    w.start()
    time.sleep(0.2)
    c, d = await timed()
    check("the loop does not wait for a worker thread's build", d < 0.5 and c["ids"] == ["old"])
    w.join()


asyncio.run(worker_building())
wait_idle()

seed()
c = ar._matrix()
check("a plain (non-loop) caller still builds and gets the fresh matrix", c["ids"] == ["new"] and builds == [True])

seed(stale=False)
check("a fresh cache is served without a build", ar._matrix()["ids"] == ["old"] and not builds)


async def cold_quick():
    seed(cold=True)
    c, _ = await timed()
    check("cold cache, quick build: the first caller gets the matrix", c["ids"] == ["new"] and builds == [False])


asyncio.run(cold_quick())
wait_idle()


async def cold_slow():
    seed(cold=True)
    ar._COLD_WAIT_S = 0.2
    c, d = await timed()
    check("cold cache, slow build: the wait is bounded and the answer is empty", d < 0.8 and c["M"] is None)
    _, d2 = await timed()
    check("...a later call during the same build does not wait again", d2 < 0.1)


asyncio.run(cold_slow())
wait_idle()
check("...the build still lands", ar._cache["ids"] == ["new"])


async def failing():
    seed()
    fail[0] = True
    c, _ = await timed()
    await asyncio.sleep(SLOW_S + 0.7)
    fail[0] = False
    check("a failed background build keeps the old matrix", c["ids"] == ["old"] and ar._cache["ids"] == ["old"])
    await timed()
    await asyncio.sleep(SLOW_S + 0.7)
    check("...and the next call retries", ar._cache["ids"] == ["new"])


asyncio.run(failing())
wait_idle()
check("builds never overlapped", active[1] == 1)

print("OK" if not failures else f"{len(failures)} FAILED")
sys.exit(1 if failures else 0)
