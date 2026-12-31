"""J-6145: prewarm_if_stale with a stub _refresh (no DB, no live data file is touched).
Run: python scripts/test_j6145_recall_prewarm.py"""
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import associative_recall as ar  # noqa: E402

assert Path(ar.__file__).resolve().parent.parent == ROOT, ar.__file__

calls = []
release = threading.Event()


def stub_refresh(now):
    calls.append(now)
    release.wait(5)
    with ar._MATRIX_LOCK:
        ar._cache.update(M=object(), ts=now)


def reset(stale):
    if ar._bg_build is not None:
        ar._bg_build.join(5)
    calls.clear()
    release.clear()
    ar._cache.update(M=object(), ts=time.time() - (ar._REFRESH_S + 5 if stale else 0))


ar._refresh = stub_refresh

# flag off: nothing starts, stale or not
ar.RECALL_PREWARM = False
reset(stale=True)
assert ar.prewarm_if_stale() is None and not calls

ar.RECALL_PREWARM = True
reset(stale=False)
assert ar.prewarm_if_stale() is None and not calls

# stale: one thread; a second prewarm and an off-loop _matrix() caller wait on it, no second build
reset(stale=True)
t = ar.prewarm_if_stale()
assert t is not None
assert ar.prewarm_if_stale() is t
got = []
caller = threading.Thread(target=lambda: got.append(ar._matrix()))
caller.start()
time.sleep(0.3)
assert caller.is_alive() and not got, "the trail caller must wait for the running build"
release.set()
caller.join(5)
t.join(5)
assert len(calls) == 1 and got and got[0]["ts"] == calls[0], (calls, got)

# never built (first turn after boot) counts as stale
reset(stale=False)
ar._cache.update(M=None, ts=0.0)
release.set()
t = ar.prewarm_if_stale()
t.join(5)
assert len(calls) == 1

print("OK J-6145 recall prewarm")
