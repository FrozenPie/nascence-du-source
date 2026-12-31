"""J-6070: self-voice centroid fields on the mineness shadow rows. Temp DB and temp log only, no model.
Run from the worktree: python scripts/_test_J-6070_mineness_voice.py"""
import json
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np

from core import mineness as m
from core import mineness_voice as mv
from core.memory import store

assert Path(m.__file__).resolve().is_relative_to(ROOT), m.__file__

td = Path(tempfile.mkdtemp())
m._DATA = td
m._LOG = td / "mineness_shadow.jsonl"
m._RB_LOG = td / "rb.jsonl"
m._STATE = td / "state.json"
store.DB_PATH = td / "nascence.db"
m._get_basin = lambda: None

own = np.zeros(8, dtype=np.float32); own[0] = 1
lib = np.zeros(8, dtype=np.float32); lib[1] = 1
groove = np.zeros(8, dtype=np.float32); groove[2] = 1
day = (time.time() // 86400) * 86400

con = sqlite3.connect(store.DB_PATH)
con.execute("create table memory_fragments(timestamp real, content text, origin text, embedding blob)")


def add(ts, text, origin, vec):
    con.execute("insert into memory_fragments values(?,?,?,?)", (ts, text, origin, vec.tobytes()))


with open(m._LOG, "w", encoding="utf-8") as f:
    def shadow(ts, text, kind="spontaneous"):
        f.write(json.dumps({"ts": ts, "seed_kind": kind, "thought": text, "error": 0.2}) + "\n")

    for i in range(60):                                   # own thoughts, inside the window
        ts = day - 5 * 86400 + i * 60
        add(ts - 1, f"own thought {i}", "inner_thought", own)
        shadow(ts, f"own thought {i}")
    for i in range(8):                                    # the newest 8 before the day are the groove: left out
        ts = day - 3600 + i
        add(ts, f"groove thought {i}", "inner_thought", groove)
        shadow(ts, f"groove thought {i}")
    add(day - 7200, "world thought", "inner_thought", lib)
    shadow(day - 7200, "world thought", "world")          # not spontaneous: left out
for i in range(60):
    add(day - 40 * 86400 + i, f"page {i}", "reading", lib)
con.commit()
con.close()

first = m.assess("a new thought", own)
assert set(("voice_sim", "lib_only", "voice_margin", "voice_epoch")) <= set(first), first
mv._thread.join(30)
rec = m.assess("another new thought", own)
assert rec["voice_sim"] == 1.0 and rec["lib_only"] == 0.0 and rec["voice_margin"] == 1.0, rec
assert rec["voice_epoch"] == mv._epoch(day), rec
assert m.assess("a library thought", lib)["voice_margin"] == -1.0
assert json.loads(m._LOG.read_text(encoding="utf-8").splitlines()[-1])["voice_epoch"] == rec["voice_epoch"]
assert m._READBACK_TAU == 0.62

# fail-open: no database -> the row is still written, the fields are null
mv._cache, mv._tried, mv._thread = {}, ("", 0.0), None
store.DB_PATH = td / "missing.db"
m.assess("no db", own)
mv._thread.join(30)
rec = m.assess("still no db", own)
assert rec is not None and rec["voice_sim"] is None and rec["voice_epoch"] is None and rec["error"] is not None, rec
assert not (td / "missing.db").exists()
print("J-6070 mineness voice test: OK")
