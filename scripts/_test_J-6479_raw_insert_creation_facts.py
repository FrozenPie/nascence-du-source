"""J-6479: the two writers that INSERT memory_fragments rows outside store_fragment (core/activity_memory.record and
core/refinery.refine) write the same creation_facts row store_fragment writes, for a NEW row only.

Offline. Temp DB only (store.DB_PATH redirected before the first call); never opens data/memory/nascence.db. Model
calls stubbed. Run: python scripts/_test_J-6479_raw_insert_creation_facts.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()  # no write to the tree's data/
import asyncio
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ["NASCENCE_TRAINING_LOG"] = "0"
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core                                             # noqa: E402  (core BEFORE anything else)
assert TREE in Path(core.__file__).resolve().parents, core.__file__
import numpy as np                                      # noqa: E402
import core.memory.store as store                       # noqa: E402
from core.memory.content_hash import content_hash       # noqa: E402
from core import activity_memory as am                  # noqa: E402
from core import creation_facts, flow_switch            # noqa: E402
from core import refinery                               # noqa: E402

_TMP = Path(tempfile.mkdtemp(prefix="j6479_creation_facts_"))
store.DB_PATH = _TMP / "test.db"
assert str(store.DB_PATH).startswith(str(_TMP))
_VEC = np.ones(8, dtype=np.float32)
store._embed = lambda text: _VEC
refinery._SHADOW_LOG = _TMP / "refinery_shadow.jsonl"
refinery._FAITH_LOG = _TMP / "refinery_faithfulness.jsonl"
refinery.FAITHFULNESS_JUDGE_ON = False

_fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        _fails.append(msg)


def rows(sql, args=()):
    c = sqlite3.connect(str(store.DB_PATH))
    c.row_factory = sqlite3.Row
    try:
        return c.execute(sql, args).fetchall()
    finally:
        c.close()


def facts(fid):
    try:
        return rows("SELECT * FROM creation_facts WHERE kind='fragment' AND id=?", (fid,))
    except sqlite3.OperationalError:
        return []


COLS = "content, layer, relevance, importance, keywords, origin, abstraction_level, kind, content_hash"
store.init_db()
creation_facts._CYCLE.update(id=None)
creation_facts._OPEN.clear()

# ---- switch off: nothing is written, the record is unchanged
flow_switch.on = lambda n: False
off = am.record("look", "sea")
check(bool(off) and not facts(off), "switch off: activity row written, no creation_facts row")
check(not rows("SELECT 1 FROM sqlite_master WHERE name='creation_facts'"), "switch off: no creation_facts table made")

# ---- switch on: a new general-event row is stamped; a recurrence adds nothing and changes nothing
flow_switch.on = lambda n: n == "creation_facts"
creation_facts.note_cycle("cyc-6479")
fid = am.record("read", "The Voyage of the Beagle")
f = facts(fid)
check(len(f) == 1, "activity_memory INSERT: one creation_facts row")
check(bool(f) and f[0]["cycle_id"] == "cyc-6479" and f[0]["cycle_basis"] == "thread", "it carries the open cycle id, basis thread")
check(bool(f) and f[0]["site"] == "core.activity_memory.record", f"site names the writer ({f[0]['site'] if f else None})")
r = rows(f"SELECT {COLS} FROM memory_fragments WHERE fragment_id=?", (fid,))[0]
check(r["origin"] == "action" and r["layer"] == "episodic" and r["abstraction_level"] == 1 and r["kind"] == "procedural"
      and abs(r["importance"] - 0.6) < 1e-9 and r["content_hash"] == content_hash(r["content"]),
      "the stored memory row is what it was before (origin/layer/level/kind/importance/hash)")
ts0 = f[0]["ts"] if f else None
creation_facts.close_cycle()
creation_facts.note_cycle("cyc-later")
check(am.record("read", "The Voyage of the Beagle") == fid, "recurrence updates the same row")
f2 = facts(fid)
check(len(f2) == 1 and f2[0]["ts"] == ts0 and f2[0]["cycle_id"] == "cyc-6479", "recurrence leaves the creation row as first written")
check(len(rows("SELECT 1 FROM activity_events WHERE fragment_id=?", (fid,))) == 2, "both occurrences are still logged")

# ---- a failing stamp never costs the record
_real = creation_facts.note
creation_facts.note = lambda *_a, **_k: (_ for _ in ()).throw(RuntimeError("boom"))
bad = am.record("water", "bed")
creation_facts.note = _real
check(bool(bad) and rows("SELECT 1 FROM memory_fragments WHERE fragment_id=?", (bad,)), "stamp raising: the activity row is still stored and returned")

# ---- refinery: a minted insight is stamped; an evolved one is not stamped again
src = ["I keep going back to the tide when I feel uneasy", "the tide again, the shore and the uneasy feeling",
       "uneasy at the shore, I watch the tide", "tide and shore, the same uneasy return"]


def add_syntheses(n0, t0):
    c = sqlite3.connect(str(store.DB_PATH))
    for i, t in enumerate(src):
        c.execute("INSERT INTO memory_fragments (fragment_id, content, timestamp, origin, embedding, content_hash) "
                  "VALUES (?,?,?,?,?,?)", (f"syn{n0}_{i}", t, t0 + i, "subconscious_synthesis",
                                           store._vec_to_blob(_VEC), content_hash(t)))
    c.commit()
    c.close()


calls = []


async def fake_call_json(base_urls, system, user, max_tokens=0, temperature=0.0):
    calls.append(user)
    return {"insight": "I keep returning to the tide and the shore when I feel uneasy." if len(calls) == 1
            else "I keep returning to the tide and the shore, uneasy, and the return is the same each time."}


add_syntheses(1, 1000.0)
stats = asyncio.run(refinery.refine(fake_call_json, ["stub"]))
ins = rows("SELECT * FROM memory_fragments WHERE origin='standing_insight'")
check(stats["minted"] == 1 and len(ins) == 1, f"refinery minted one standing insight {stats}")
iid = ins[0]["fragment_id"] if ins else ""
fi = facts(iid)
check(len(fi) == 1 and fi[0]["site"].startswith("core.refinery."), f"refinery mint: one creation_facts row, site {fi[0]['site'] if fi else None}")
check(bool(ins) and ins[0]["layer"] == "archive" and ins[0]["abstraction_level"] == 2 and abs(ins[0]["importance"] - refinery.INSIGHT_IMPORTANCE) < 1e-9
      and ins[0]["content_hash"] == content_hash(ins[0]["content"]), "the minted row is what it was before (J-6763: ordinary importance)")
n_before = len(rows("SELECT 1 FROM creation_facts"))
add_syntheses(2, 2000.0)
stats = asyncio.run(refinery.refine(fake_call_json, ["stub"]))
check(stats["evolved"] == 1 and stats["minted"] == 0, f"refinery evolved the insight {stats}")
fi2 = facts(iid)
check(len(fi2) == 1 and fi2[0]["ts"] == fi[0]["ts"] and len(rows("SELECT 1 FROM creation_facts")) == n_before,
      "evolve adds no creation_facts row and leaves the first one")

# ---- the raw-insert writers now match store_fragment: every fragment written with the switch on has a row
missing = rows("SELECT m.fragment_id, m.origin FROM memory_fragments m WHERE m.origin IN ('action','standing_insight') "
               "AND m.fragment_id NOT IN (?, ?) AND NOT EXISTS (SELECT 1 FROM creation_facts f WHERE f.kind='fragment' "
               "AND f.id=m.fragment_id)", (off, bad))
check(not missing, f"no action or standing_insight row written with the switch on lacks creation facts ({[tuple(m) for m in missing]})")

print("\n%d failed" % len(_fails) if _fails else "\nALL PASS")
sys.exit(1 if _fails else 0)
