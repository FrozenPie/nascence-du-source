"""J-6721: after an off-loop re-seed the loop-side project() makes no per-node embed calls. Stub embedder; temp files."""
import json
import sys
import tempfile
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import deed_claims, identity_estate as ie, identity_projection as ip  # noqa: E402
from core.memory import store  # noqa: E402

calls = []   # (thread name, texts embedded)


def one(t):
    calls.append((threading.current_thread().name, [t]))
    return [1.0, 0.0]


def batch(ts):
    calls.append((threading.current_thread().name, list(ts)))
    return [[1.0, 0.0] for _ in ts]


store._embed, store._embed_batch = one, batch
deed_claims.on = lambda: False
ip._becoming_project_on = lambda: False
f = Path(tempfile.mkdtemp()) / "identity_estate.json"
ip._ESTATE_F = f


def write(n):
    f.write_text(json.dumps({"nodes": [{"id": f"n{i}", "type": "value", "text": f"I hold {i}", "weight": 0.5}
                                       for i in range(n)]}), encoding="utf-8")


FAILS = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


write(4)
check("cold build", len(ip._projectable()) == 4)
gate, written = threading.Event(), threading.Event()


def fake_sync():
    write(6)
    written.set()
    gate.wait(10)
    return {"nodes": 6}


ie.sync = fake_sync
calls.clear()
ie.sync_offloop()
written.wait(10)
during = ip.project("a thought", commit=False)
check("during re-seed: old cache, no node embeds", during["scored"] == 4 and calls == [("MainThread", ["a thought"])])
gate.set()
for t in threading.enumerate():
    if t.name == "estate-sync":
        t.join(10)
node_calls = [c for c in calls if c[1] != ["a thought"]]
check("warm on the sync thread embeds only the new texts", node_calls == [("estate-sync", ["I hold 4", "I hold 5"])]
      or node_calls == [("estate-sync", [f"I hold {i}" for i in range(6)])])
calls.clear()
after = ip.project("a thought", commit=False)
check("after: new cache, no node embeds", after["scored"] == 6 and calls == [("MainThread", ["a thought"])])
check("hold cleared, lock free", not ip._hold["on"] and not ie._bg_lock.locked())
print("FAILED " + str(FAILS) if FAILS else "all ok")
sys.exit(1 if FAILS else 0)
