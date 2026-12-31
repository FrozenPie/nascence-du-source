"""J-4624 (D-0943): LOD within-tier arm (b) beside arm (a). Temp DB + temp log only."""
import os, sys, tempfile, json, time
from pathlib import Path
os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
sys.path.insert(0, str(Path(__file__).parent.parent))
_TMP = Path(tempfile.mkdtemp(prefix="lod_within_test_"))
import numpy as np
import core.memory.store as store
store.DB_PATH = _TMP / "test.db"
store._LOD_SHADOW_LOG = _TMP / "lod_shadow.jsonl"
from scripts._test_isolation import redirect_world_stores
try: redirect_world_stores(_TMP)
except Exception as e: print("redirect note:", e)
store.init_db()
rng = np.random.default_rng(2)
with store._connect() as c:
    for i in range(300):
        layer = "archive" if i < 10 else "semantic" if i < 60 else "episodic"
        lvl = i % 3
        v = rng.standard_normal(384).astype(np.float32); v /= np.linalg.norm(v)
        c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, timestamp, embedding, abstraction_level) VALUES (?,?,?,?,?,?)",
                  (f"f{i}", f"content {i}", layer, 1000.0 + i, store._vec_to_blob(v), lvl))
q = rng.standard_normal(384).astype(np.float32); q /= np.linalg.norm(q)
store._embed = lambda t: q
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
def ids(): return [(f.fragment_id, f.content, f.relevance) for f in store.retrieve([], [], limit=8, query_text="hello")]
store.LOD_RETRIEVAL_SHADOW = False; a = ids()
chk("flag off: no log file", not store._LOD_SHADOW_LOG.exists())
store.LOD_RETRIEVAL_SHADOW = True; b = ids()
chk("retrieve byte-identical flag off/on", a == b)
rows = [json.loads(l) for l in store._LOD_SHADOW_LOG.read_text().splitlines()]
r = rows[0]
chk("row keeps arm (a) keys", {"baseline_ids", "lod_ids", "overlap"} <= set(r))
chk("row has arm (b) keys", {"within_ids", "within_overlap", "within_ms"} <= set(r))
tiers = {f"f{i}": ("archive" if i < 10 else "semantic" if i < 60 else "episodic") for i in range(300)}
w20 = store._lod_within_tier_ids(q, 20)
chk("identity: >=2 archive rows present", sum(tiers[x] == "archive" for x in w20) >= 2)
newest = [f"f{i}" for i in range(299, 294, -1)]
chk("recency guarantee: 5 newest episodic present", all(x in w20 for x in newest))
chk("no duplicates, capped at n", len(set(w20)) == len(w20) and len(w20) <= 20 and len(store._lod_within_tier_ids(q, 9)) <= 9)
chk("pure pick cascades L2 empty -> finer", len(store._lod_within_tier_pick(
    [({"abstraction_level": 0}, q) for _ in range(5)], q, 4)) == 4)
chk("LOD_RETRIEVAL_LIVE False", store.LOD_RETRIEVAL_LIVE is False)
def timeit(flag, k=15):
    store.LOD_RETRIEVAL_SHADOW = flag; ts = []
    for _ in range(k):
        t = time.perf_counter(); ids(); ts.append((time.perf_counter() - t) * 1000)
    return float(np.median(ts))
off = timeit(False); on = timeit(True)
last = json.loads(store._LOD_SHADOW_LOG.read_text().splitlines()[-1])
print(f"LATENCY median ms (300-row pool): hook off {off:.1f}, hook on {on:.1f}, added {on-off:.1f}; arm a {last.get('lod_ms')} ms, arm b {last.get('within_ms')} ms")
print("ALL PASS" if ok else "FAILURES"); sys.exit(0 if ok else 1)
