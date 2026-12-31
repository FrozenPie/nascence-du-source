"""J-6477: world_substrate load-modify-save lock, atomic write, ids unique within one second, and a failed
load that can no longer wipe the registry. Temp-path store only: nothing under data/ is read or written, the
process never calls profile.mark_live(), and no model is called.

Run:  python scripts/_test_J-6477_substrate_lock.py
"""
from __future__ import annotations

import inspect
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import core  # noqa: E402  (before anything that could re-point sys.path)

assert Path(list(core.__path__)[0]).resolve().parent == ROOT, f"core loaded from {list(core.__path__)}, not {ROOT}"

from core import world_substrate as ws  # noqa: E402
from core import world_objects as wo  # noqa: E402
from core import store_persist as sp  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="J-6477_"))
STORE = TMP / "world_substrate.json"
ws._SUBSTRATE_F = STORE
ws._SUBSTRATE_LOG = TMP / "world_substrate_events.jsonl"
ws._LAST_LOOKED_F = TMP / "world_substrate_last_looked.json"
wo._OBJECTS_F = TMP / "world_objects.json"
assert TMP in ws._SUBSTRATE_F.parents and "Nascence\\data" not in str(ws._SUBSTRATE_F)

FAILS: list[str] = []
N = 0


def check(ok: bool, what: str) -> None:
    global N
    N += 1
    print(("  ok   " if ok else "  FAIL ") + what)
    if not ok:
        FAILS.append(what)


def reset(objs: dict | None = None) -> None:
    """Fresh module state and (optionally) a fresh store file written directly."""
    ws._cache, ws._cache_ts = {}, 0.0
    ws._load_failed, ws._fail_ts, ws._dirty, ws._disk_sig = "", 0.0, False, None
    for p in TMP.glob("world_substrate.json*"):
        p.unlink()
    if objs is not None:
        STORE.write_text(json.dumps(objs, indent=2), encoding="utf-8")


def obj(oid: str, observations: list | None = None) -> dict:
    return {"object_id": oid, "name": oid, "location": "shore", "object_class": "stone",
            "observations": observations or [], "inferences": []}


def disk() -> dict:
    return json.loads(STORE.read_text(encoding="utf-8"))


def all_ids(d: dict, oid: str) -> list[str]:
    return [o["observation_id"] for o in d[oid]["observations"]]


# ── 1. ids unique inside one second; stored ids (old duplicates included) stay readable ──────────────────
print("1. observation ids")
real_time = time.time
old_dup = [{"observation_id": "obs_a_1788302219", "timestamp": 1788302219.1, "action": "look", "features": {}},
           {"observation_id": "obs_a_1788302219", "timestamp": 1788302219.7, "action": "look", "features": {}}]
reset({"a": obj("a", old_dup), "b": obj("b")})
hist = ws.get_object("a").get_observation_history()
check(len(hist) == 2 and hist[0].observation_id == hist[1].observation_id == "obs_a_1788302219",
      "a store holding an old duplicate id loads, both rows readable and unchanged")
try:
    time.time = lambda: 1800000000.25
    got = [ws.record_du_observation("b", "look", {"k": str(i)}).observation_id for i in range(5)]
    again = ws.record_du_observation("a", "look", {}).observation_id
finally:
    time.time = real_time
check(got[0] == "obs_b_1800000000", "the first id in a second keeps the old form obs_<object>_<second>")
check(len(set(got)) == 5 and got[1] == "obs_b_1800000000_1", f"five observations in one second get five ids ({got[-1]})")
check(all_ids(disk(), "b") == got, "the five are on disk in order")
check(all_ids(disk(), "a")[:2] == ["obs_a_1788302219"] * 2 and again == "obs_a_1800000000",
      "the old duplicate rows were not rewritten")
check(all(ws.ObservationRecord.from_dict(o).observation_id for o in disk()["b"]["observations"]),
      "new ids parse through ObservationRecord.from_dict")

# ── 2. threads: no torn file, no lost observation, no duplicate id ───────────────────────────────────────
print("2. eight threads, one store")
reset({"a": obj("a"), "b": obj("b")})
errs: list[str] = []
T, PER = 8, 25


def worker(i: int) -> None:
    try:
        for j in range(PER):
            r = ws.record_du_observation("a" if i % 2 else "b", "look", {"t": f"{i}.{j}"})
            if r is None:
                errs.append("None")
            if j % 7 == 0:
                ws.update_location("a", f"place{i}")
            if j % 9 == 0:
                ws._cache_ts = 0.0          # force a reload from disk in the middle of everything
    except Exception as exc:                # noqa: BLE001
        errs.append(repr(exc))


threads = [threading.Thread(target=worker, args=(i,)) for i in range(T)]
[t.start() for t in threads]
[t.join() for t in threads]
d = disk()
ids = all_ids(d, "a") + all_ids(d, "b")
check(not errs, f"no thread raised ({errs[:2]})")
check(len(ids) == T * PER, f"all {T * PER} observations are on disk ({len(ids)})")
check(len(set(ids)) == len(ids), "every id is unique")
check(not list(TMP.glob("*.tmp")), "no .tmp file left behind")
check(isinstance(ws._LOCK, type(threading.RLock())), "the module lock is re-entrant")

# ── 3. processes: the file is never torn (a reader parses it the whole time) ─────────────────────────────
print("3. three processes, one store")
reset({"a": obj("a"), "b": obj("b")})
child = (
    "import sys, time; sys.path.insert(0, sys.argv[1])\n"
    "import core\n"
    "from pathlib import Path\n"
    "from core import world_substrate as ws\n"
    "ws._SUBSTRATE_F = Path(sys.argv[2])\n"
    "for i in range(15):\n"
    "    ws._cache_ts = 0.0\n"
    "    assert ws.record_du_observation('a', 'look', {'p': sys.argv[3], 'i': str(i)}) is not None\n"
    "print('done', ws._dirty)\n"
)
torn: list[str] = []
stop = threading.Event()


def reader() -> None:
    while not stop.is_set():
        try:
            raw = STORE.read_bytes()
        except OSError:
            continue                        # a swap in progress on Windows: not a torn file
        try:
            json.loads(raw.decode("utf-8"))
        except Exception as exc:            # noqa: BLE001
            torn.append(repr(exc)[:80])


rt = threading.Thread(target=reader)
rt.start()
env = dict(os.environ, NASCENCE_STATE_XLOCK="1")
env.pop("NASCENCE_PROFILE", None)
procs = [subprocess.Popen([sys.executable, "-c", child, str(ROOT), str(STORE), str(k)], env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for k in range(3)]
outs = [p.communicate(timeout=120) for p in procs]
stop.set()
rt.join()
check(all(p.returncode == 0 for p in procs), "all three writers exited 0 " + " | ".join(o[1][-200:] for o in outs if o[1]))
check(all("done False" in o[0] for o in outs), "no writer ended with an unsaved change")
check(not torn, f"a concurrent reader never saw a torn file ({torn[:1]})")
d = disk()
ids = all_ids(d, "a")
check(len(set(ids)) == len(ids) and len(ids) >= 15, f"final file parses, ids unique ({len(ids)} rows kept of 45 written)")
check((TMP / "world_substrate.json.lock").exists(), "with NASCENCE_STATE_XLOCK on, the cross-process lock file was used")

# ── 4. a store that cannot be read is never overwritten ─────────────────────────────────────────────────
print("4. unreadable store")
reset()
GARBAGE = b'{"a": {"object_id": "a", "name": "torn'
STORE.write_bytes(GARBAGE)
check(ws.get_object("a") is None and ws._load_failed == str(STORE), "an unreadable store reads as empty and is marked")
made = ws.spawn_object("shell", "shore", seed="J-6477")
check(made is not None, "a thing can still be made in memory")
check(STORE.read_bytes() == GARBAGE, "the save was refused: the unreadable file is byte-identical")
ws._save()
check(STORE.read_bytes() == GARBAGE, "a second save is refused too")
STORE.write_text(json.dumps({"a": obj("a"), "b": obj("b"), "c": obj("c")}), encoding="utf-8")   # repaired by hand
ws._save()
d = disk()
check(set(d) == {"a", "b", "c", made.object_id}, f"once it reads again the save merges: 3 on disk + the new one ({len(d)})")
check(ws._load_failed == "", "the mark is cleared")

reset({"a": obj("a"), "b": obj("b")})
ws._load()
STORE.write_bytes(GARBAGE)
ws._cache_ts = 0.0
check(set(ws._load()) == {"a", "b"}, "a registry already in memory is kept when a later read fails")
ws.record_du_observation("a", "look", {})
check(set(disk()) == {"a", "b"} and len(disk()["a"]["observations"]) == 1, "and its next save repairs the file")

reset()
check(len(ws._load()) >= 1 and STORE.exists(), "a missing store is still seeded and written (unchanged)")

# ── 5. a failed save is not reloaded over ───────────────────────────────────────────────────────────────
print("5. failed save")
reset({"a": obj("a")})
real_write = sp.write_text_atomic


def boom(path, text):
    raise PermissionError("held open by a reader")


sp.write_text_atomic = boom
try:
    r = ws.record_du_observation("a", "look", {"x": "1"})
finally:
    sp.write_text_atomic = real_write
check(r is not None and ws._dirty and disk()["a"]["observations"] == [], "the save failed, memory is ahead of disk")
ws._cache_ts = 0.0
check(len(ws.get_object("a").observations) == 1, "the 5 s reload does not drop the unsaved observation")
ws._save()
check(len(disk()["a"]["observations"]) == 1 and not ws._dirty, "the next save writes it")

# ── 6. public signatures ────────────────────────────────────────────────────────────────────────────────
print("6. signatures")
want = {
    "record_du_observation": "(object_id: 'str', action: 'str', features: 'dict[str, str]') -> 'ObservationRecord | None'",
    "record_du_inference": "(object_id: 'str', hypothesis: 'str', confidence: 'float', supporting_observations: "
                           "'list[str]', supporting_knowledge: 'list[str]', intervention_test: 'list | None' = None)"
                           " -> 'InferenceRecord | None'",
    "spawn_object": "(object_class: 'str', location: 'str', seed: 'str' = '', days_hint: 'int | None' = None, "
                    "as_of: 'float | None' = None) -> 'SubstrateObject | None'",
    "update_location": "(object_id: 'str', new_location: 'str') -> 'bool'",
    "sync_location": "(object_id: 'str', new_location: 'str') -> 'bool'",
    "_load": "() -> 'dict[str, SubstrateObject]'",
    "_save": "() -> 'None'",
}
for name, sig in want.items():
    check(str(inspect.signature(getattr(ws, name))) == sig, f"{name}{inspect.signature(getattr(ws, name))}")
try:
    head = subprocess.run(["git", "-C", str(ROOT), "show", "b451778a:core/world_substrate.py"],
                          capture_output=True, timeout=30).stdout.decode("utf-8")
    ns: dict = {"__name__": "ws_head", "__file__": str(ROOT / "core" / "world_substrate.py")}
    sys.modules["ws_head"] = type(sys)("ws_head")
    exec(compile(head, "ws_head", "exec"), ns)
    pub = [k for k, v in ns.items() if callable(v) and not k.startswith("_") and getattr(v, "__module__", "") == "ws_head"]
    diff = []
    for k in pub:
        if not hasattr(ws, k):
            diff.append(k + " missing")
        elif inspect.isfunction(ns[k]) and str(inspect.signature(ns[k])) != str(inspect.signature(getattr(ws, k))):
            diff.append(k)
    check(len(pub) > 15 and not diff, f"all {len(pub)} public names of the pre-change module are present, same signature {diff}")
except Exception as exc:                    # noqa: BLE001
    print(f"  skip  pre-change comparison not available here ({type(exc).__name__})")

assert TMP in ws._SUBSTRATE_F.parents
print(f"\n{N - len(FAILS)}/{N} checks passed" + ("" if not FAILS else "  FAILED: " + "; ".join(FAILS)))
sys.exit(1 if FAILS else 0)
