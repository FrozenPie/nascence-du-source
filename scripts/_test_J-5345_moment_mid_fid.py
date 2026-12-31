"""J-5345 (D-1138): moment key mid/fid. Offline, temp DB and temp moment files only; no live data, no model.
Checks: record() writes mid (unique, even within one 0.1 s) and fid on the row, ts/other fields unchanged; no fid -> no
fid key; current() carries mid; stamp_own_moment stores own_moment_mid beside own_moment_ts; old schema migrates;
backward compatible call without mid; wiring in _think by source assertion."""
import json, os, sqlite3, sys, tempfile
from pathlib import Path
os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ["NASCENCE_TRAINING_LOG"] = "0"
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core                                             # noqa: E402  (core BEFORE lab_env)
import core.memory.store as store                       # noqa: E402
from core import moment                                 # noqa: E402
_TMP = Path(tempfile.mkdtemp(prefix="j5345_mid_"))
store.DB_PATH = _TMP / "test.db"
from scripts._test_isolation import redirect_world_stores   # noqa: E402
redirect_world_stores(_TMP, locomotion=True, watershed=True, census=True)
moment._LOG = _TMP / "moments.jsonl"; moment._STATE = _TMP / "moment_state.json"
moment._DATA = _TMP
moment._CURRENT = None; moment._CURRENT_LOADED = True
from core import memory_edges   # noqa: E402
F = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: F.append(m)
rows = lambda: [json.loads(l) for l in moment._LOG.read_text(encoding="utf-8").splitlines()]
def _fresh():
    store.DB_PATH = _TMP / "t.db"; store._MOMENT_TS_READY.clear(); store._OWN_MOMENT_READY.clear(); store.init_db()
    c = sqlite3.connect(str(store.DB_PATH)); c.execute(memory_edges._CTX_SCHEMA)
    c.execute(memory_edges._CTX_SCHEMA.replace("fragment_context", "world_context")); c.commit(); c.close()
_fresh()
t1 = moment.record("the first thought about gulls over the grey water", fid="frag-A")
t2 = moment.record("the second thought about the tide over the stones")
r = rows()
check(isinstance(t1, float) and isinstance(t2, float), "record() still returns float ts")
check(r[0].get("fid") == "frag-A" and "fid" not in r[1], "fid written only when passed")
check(bool(r[0].get("mid")) and bool(r[1].get("mid")) and r[0]["mid"] != r[1]["mid"], "mid present and unique")
check(r[0]["ts"] == t1 and {"ts", "key", "source", "thought", "affect", "protoself", "concern", "level", "emb"} <= set(r[0]),
      "ts and existing fields untouched")
check(moment.current()["mid"] == r[1]["mid"] and moment.current()["ts"] == t2, "current() carries the latest mid")
many = [moment._new_mid() for _ in range(2000)]
check(len(set(many)) == 2000, "2000 mids all distinct")
fid = store.store_fragment("a stored thought about the shore and the slow tide", origin="inner_thought")
t3 = moment.record("a stored thought about the shore and the slow tide", fid=fid)
check(store.stamp_own_moment(fid, t3, moment.current()["mid"]) is True, "stamp with mid returns True")
c = sqlite3.connect(str(store.DB_PATH))
got = c.execute("SELECT own_moment_ts, own_moment_mid FROM fragment_context WHERE fragment_id=?", (fid,)).fetchall()
c.close()
check(got == [(t3, rows()[-1]["mid"])], f"fragment row holds own_moment_ts and mid: {got}")
fid2 = store.store_fragment("another thought about wind in the dark wood tonight", origin="inner_thought")
t4 = moment.record("another thought about wind in the dark wood tonight")
check(store.stamp_own_moment(fid2, t4) is True, "old two-arg call still works (mid NULL)")
c = sqlite3.connect(str(store.DB_PATH))
check(c.execute("SELECT own_moment_mid FROM fragment_context WHERE fragment_id=?", (fid2,)).fetchall() == [(None,)], "mid NULL when not given")
c.close()
src = (TREE / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
check("fid=_inner_fid" in src and '.get("mid")' in src, "wiring: _think passes fid and stamps mid")
print("FAILED" if F else "ALL PASS"); sys.exit(1 if F else 0)
