import sys, os, tempfile, sqlite3, logging
sys.path.insert(0, os.getcwd())
import core
from core.memory import store
print("store.LAST_REPLAY_IDS" , hasattr(store, "LAST_REPLAY_IDS"))
# stub _connect with an in-memory db
class C:
    def __init__(s): s.c = sqlite3.connect(":memory:"); s.c.row_factory = sqlite3.Row
    def __enter__(s): return s.c
    def __exit__(s,*a): return False
c = C()
c.c.execute("create table memory_fragments(fragment_id text, content text, importance real, replay_count int, cold int, origin text, layer text, timestamp real, chapter_id text)")
c.c.execute("insert into memory_fragments values('frag-abc','hello world',0.5,0,0,'reading','episodic',100,NULL)")
store._connect = lambda: c
store._edit_log.log_edits = lambda *a, **k: None
store._flow_on = lambda n: False
out = store.replay_strengthen(0.0)
assert out == ["hello world"], out
assert store.LAST_REPLAY_IDS == ["frag-abc"], store.LAST_REPLAY_IDS
assert type(out[0]) is str
print("OK return unchanged, id captured:", store.LAST_REPLAY_IDS)
