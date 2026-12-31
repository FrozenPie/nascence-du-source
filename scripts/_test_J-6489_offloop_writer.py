"""J-6489 (F-7713): core/offloop_writer.py, the one writer thread for the world advancers' small file writes.
Temp paths only; no model calls, no live store. Proves: flag off = the old inline write; flag on and inside the tick
scope = queued, latest-wins per path, appended lines in order, a blocked writer does not block the caller, flush waits,
a write made outside the tick lands on top of anything queued for the same path, a failing write is swallowed, and the
caller-side live-store guard still raises in the caller. Also that every advancer named in the job goes through it.
Run: python scripts/_test_J-6489_offloop_writer.py
"""
from __future__ import annotations

import os
import sys
import tempfile
import threading
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

fails: list = []


def check(ok, name, detail=""):
    print(("  PASS " if ok else "  FAIL ") + name + (f"   ({detail})" if detail and not ok else ""))
    if not ok:
        fails.append(name)


import core  # noqa: E402
assert str(Path(core.__file__).resolve()).lower().startswith(str(ROOT.resolve()).lower()), core.__file__
from core import offloop_writer as ow  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J-6489_"))
calls: list = []            # (thread name, path name, text) for every whole-file write made
gate = threading.Event()    # cleared = the writer is "stuck on the disk"
gate.set()


def slow_write(path: Path, text: str) -> None:
    gate.wait(20)
    calls.append((threading.current_thread().name, path.name, text))
    ow.plain_replace(path, text)


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8") if p.exists() else ""


MAIN = threading.current_thread().name

# 1. flag off: exactly the old write, on the calling thread, no thread started, inside the tick scope or not
os.environ.pop(ow.ENV_FLAG, None)
a = tmp / "a.json"
with ow.tick_scope():
    check(ow.deferring() is False, "flag off: nothing is deferred even inside the tick scope")
    q = ow.write_text(a, "one", slow_write)
    q2 = ow.append_line(tmp / "a.jsonl", "r1\n")
check(q is False and q2 is False and read(a) == "one" and read(tmp / "a.jsonl") == "r1\n" and calls[-1][0] == MAIN,
      "flag off: written before returning, on the calling thread", str(calls))
check(ow.stats()["thread_alive"] is False, "flag off: the writer thread was never started")
_lk = threading.Lock()
ow.append_line(tmp / "a.jsonl", "r2\n", lock=_lk)
check(read(tmp / "a.jsonl") == "r1\nr2\n" and not _lk.locked(), "flag off: an append under the caller's own lock still lands and releases it")


def boom(path, text):
    raise OSError("disk says no")


try:
    ow.write_text(a, "x", boom)
    raised = False
except OSError:
    raised = True
check(raised, "flag off: a failing write raises to the caller's own try, as before")

# 2. flag on, outside the tick scope: still written before returning
os.environ[ow.ENV_FLAG] = "1"
check(ow.enabled() and ow.deferring() is False, "flag on, outside the tick: not deferring")
q = ow.write_text(a, "two", slow_write)
check(q is False and read(a) == "two" and calls[-1][0] == MAIN, "flag on, outside the tick: written inline on the calling thread")

# 3. flag on, inside the tick scope, writer stuck: the caller is not blocked; latest wins; lines keep order
gate.clear()
b, bl, c = tmp / "b.json", tmp / "b.jsonl", tmp / "c.json"
n_before = len(calls)
t0 = time.perf_counter()
with ow.tick_scope():
    check(ow.deferring() is True, "flag on, inside the tick: deferring")
    qs = [ow.write_text(b, f"b{i}", slow_write) for i in range(5)]
    for i in range(40):
        ow.append_line(bl, f"line{i}\n")
    ow.write_text(c, "c-old", slow_write)
dt = time.perf_counter() - t0
check(all(qs) and dt < 1.0, f"a stuck writer does not block the caller (46 writes queued in {dt * 1000:.0f} ms)")
check(read(b) in ("",) and ow.flush(0.3) is False, "while the writer is stuck nothing has landed and flush() times out False")
check(ow.stats()["thread_alive"] is True, "the writer thread is running")

# 4. a write from OUTSIDE the tick, for a path with an older snapshot still queued, must not be overwritten by it.
#    (c is queued behind b, which is the one the stuck thread holds, so this inline write does not wait.)
q = ow.write_text(c, "c-new", ow.plain_replace)
check(q is False and read(c) == "c-new", "outside the tick: a newer inline write lands at once over a queued older snapshot")
d = tmp / "d.jsonl"
with ow.tick_scope():
    ow.append_line(d, "d1\n"); ow.append_line(d, "d2\n")
ow.append_line(d, "d3\n")
check(read(d) == "d1\nd2\nd3\n", "outside the tick: an inline append first writes the lines queued for that path, in order", repr(read(d)))

gate.set()
check(ow.flush(10.0) is True, "flush() returns True once the writer is free")
b_calls = [x for x in calls[n_before:] if x[1] == "b.json"]
check(read(b) == "b4" and len(b_calls) <= 2 and b_calls[-1][2] == "b4" and all(x[0] == "world-offloop-writer" for x in b_calls),
      "latest wins: the last snapshot is on disk, older unwritten ones were never written, and the thread wrote it", str(b_calls))
check(read(bl) == "".join(f"line{i}\n" for i in range(40)), "appended lines landed whole and in order")
check(read(c) == "c-new" and not any(x[1] == "c.json" and x[2] == "c-old" for x in calls), "the dropped older snapshot was never written")
check(ow.stats()["superseded"] >= 4, "superseded snapshots are counted", str(ow.stats()))

# 5. order across several snapshots of one path over time: the file only ever moves forward
seen = []
e = tmp / "e.json"


def rec_write(path, text):
    seen.append(int(text)); ow.plain_replace(path, text)


with ow.tick_scope():
    for i in range(200):
        ow.write_text(e, str(i), rec_write)
ow.flush(10.0)
check(seen == sorted(seen) and seen[-1] == 199 and read(e) == "199", "one path is never written out of order", str(seen[-5:]))

# 6. a failing queued write is swallowed, counted, and the thread lives on
f_before = ow.stats()["failed"]
with ow.tick_scope():
    ow.write_text(tmp / "f.json", "x", boom)
ow.flush(5.0)
with ow.tick_scope():
    ow.write_text(tmp / "g.json", "after", ow.plain_replace)
ow.flush(5.0)
check(ow.stats()["failed"] == f_before + 1 and read(tmp / "g.json") == "after" and ow.stats()["thread_alive"],
      "a failing queued write is swallowed and the thread writes the next one", str(ow.stats()))

# 7. a worker thread is not inside the tick scope just because the loop thread is
res = {}
with ow.tick_scope():
    th = threading.Thread(target=lambda: res.setdefault("d", ow.deferring())); th.start(); th.join()
check(res.get("d") is False and ow.deferring() is False, "the tick scope is per thread and closes on exit")

# 8. the live-store guard is still the caller's: a non-live process is refused in the caller, nothing is queued
from core import profile, garden_life  # noqa: E402
before = ow.stats()["written"]
try:
    with ow.tick_scope():
        garden_life._save({"probe": 1})
    refused = False
except profile.NonLiveWriteError:
    refused = True
ow.flush(5.0)
check(refused and ow.stats()["written"] == before and ow.stats()["queued_paths"] == 0,
      "NonLiveWriteError is raised in the caller (guard_path runs before queueing); nothing was queued")

# 9. every advancer the job names goes through the writer, and sensorium.tick carries the scope
for mod, n in (("garden", 2), ("garden_life", 2), ("life", 2), ("fieldcraft", 2), ("wood_life", 2), ("shore_life", 2),
               ("study_life", 1), ("smell", 2), ("soundscape", 2), ("sensorium", 1)):
    src = (ROOT / "core" / f"{mod}.py").read_text(encoding="utf-8")
    got = src.count("_ow.write_text(") + src.count("_ow.append_line(")
    check(got >= n, f"core/{mod}.py: {n} write site(s) go through offloop_writer", f"found {got}")
from core import sensorium  # noqa: E402
check(hasattr(sensorium.tick, "__wrapped__") and sensorium.tick.__name__ == "tick", "sensorium.tick runs inside the tick scope (wrapped, name kept)")

# 10. world_manifest: with the flag on its snapshot goes to this same thread (one writer, not two)
from core import world_manifest as wm  # noqa: E402
wm_f = tmp / "world_manifest_live.json"
wm._queue_live_write(wm_f, '{"marker": 7}')
check(wm.flush_live_write(5.0) is True and read(wm_f) == '{"marker": 7}' and wm._writer["thread"] is None,
      "flag on: world_manifest's snapshot is written by the shared thread; its own thread is not started")
os.environ.pop(ow.ENV_FLAG, None)

# 11. nothing leaked to a live store
check(all(p.parent == tmp for p in tmp.iterdir()) and not (ROOT / "data" / "a.json").exists(), "every file written is in the temp directory")

print()
print("ALL OK" if not fails else f"{len(fails)} FAILED: {fails}")
sys.exit(1 if fails else 0)
