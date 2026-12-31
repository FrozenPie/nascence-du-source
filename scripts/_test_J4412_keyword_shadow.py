"""J-4412: keyword (BM25) shadow. Temp DB + temp log only (read side too). Checks: BM25 ranking, active-set
handling, retrieve() identical with the env flag off/on, shadow row shape, drop-when-busy, fail-open, and the
cost of the one call on retrieve()'s thread."""
import os, sys, tempfile, json, time
from pathlib import Path
os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ.pop("NASCENCE_KEYWORD_SHADOW", None)
sys.path.insert(0, str(Path(__file__).parent.parent))
_TMP = Path(tempfile.mkdtemp(prefix="kw_shadow_test_"))
import numpy as np
import core.memory.store as store
store.DB_PATH = _TMP / "test.db"
from scripts._test_isolation import redirect_world_stores
try: redirect_world_stores(_TMP)
except Exception as e: print("redirect note:", e)
import core.memory.keyword_shadow as ks
ks._LOG = _TMP / "keyword_shadow.jsonl"
_LIVE_LOG = Path(__file__).parent.parent / "data" / "keyword_shadow.jsonl"
_live_before = _LIVE_LOG.exists()

ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)

# ---- pure index
ix = ks.KeywordIndex()
ix.add("a", "the heron stood in the river at dawn")
ix.add("b", "a ledger of debts and a river of ink")
ix.add("c", "heron heron heron, the bird that waits")
ix.add("d", "nothing relevant here at all")
top, complete = ix.top("where is the heron", k=3)
chk("tokenize drops stopwords", ks.tokenize("Where IS the Heron?") == ["heron"])
chk("bm25 ranks the heron rows first, unrelated rows absent", [t[0] for t in top] == ["c", "a"] and complete)
chk("exclude skips served ids", [t[0] for t in ix.top("heron river", k=2, exclude=["c"])[0]] == ["a", "b"])
ix.set_active("c", False)
chk("inactive row is never a candidate", [t[0] for t in ix.top("where is the heron", k=3)[0]] == ["a"])
chk("add is idempotent", ix.add("a", "changed text") == 0 and len(ix) == 4)
chk("empty query scores nothing", ix.top("the of and", k=3)[0] == [])

# ---- through retrieve(), temp DB
store.init_db()
rng = np.random.default_rng(1)
WORDS = ["garden", "ledger", "river", "music", "school", "dream", "thermal", "mirror", "window", "stone"]
with store._connect() as c:
    for i in range(80):
        v = rng.standard_normal(384).astype(np.float32); v /= np.linalg.norm(v)
        txt = f"note {i} about the {WORDS[i % 10]} and the {WORDS[(i * 3 + 1) % 10]}"
        if i == 77: txt = "the heron stood in the river at dawn, a heron again"
        c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, timestamp, embedding) VALUES (?,?,?,?,?)",
                  (f"f{i}", txt, "episodic", 1000.0 + i, store._vec_to_blob(v)))
q = rng.standard_normal(384).astype(np.float32); q /= np.linalg.norm(q)
store._embed = lambda t: q
def ids(): return [(f.fragment_id, f.content, f.relevance) for f in store.retrieve([], [], limit=8, query_text="where is the heron")]
ks.MIN_INTERVAL_S = 0.0
a = ids()
chk("flag off: no log, no worker", not ks._LOG.exists() and ks._worker is None)
os.environ["NASCENCE_KEYWORD_SHADOW"] = "1"
b = ids()
chk("retrieve identical flag off/on", a == b)
for _ in range(100):
    if ks._LOG.exists() and ks._LOG.read_text(encoding="utf-8").strip(): break
    time.sleep(0.05)
rows = [json.loads(l) for l in ks._LOG.read_text(encoding="utf-8").splitlines()] if ks._LOG.exists() else []
need = {"ts", "query", "pool_n", "indexed_n", "coverage", "k", "n_served", "n_added", "added", "kw_top",
        "enqueue_us", "score_ms", "budget_exceeded", "mode"}
chk("one shadow row with the documented keys", len(rows) == 1 and need <= set(rows[0]))
r0 = rows[0] if rows else {}
chk("pool fully indexed, mode shadow", r0.get("pool_n") == 80 and r0.get("coverage") == 1.0 and r0.get("mode") == "shadow")
served = {x[0] for x in a}
chk("heron row is the keyword top hit", (r0.get("kw_top") or [None])[0] == "f77")
chk("added = keyword top minus served", all(d["id"] not in served for d in r0.get("added", []))
    and r0.get("n_added") == len([i for i in r0.get("kw_top", []) if i not in served]))

# ---- the hook can never raise into retrieve(): broken import, and observe() raising, both with the flag ON
import core.memory as _pkg
_calls = []
def _boom(*a, **k):
    _calls.append(1); raise RuntimeError("observe exploded")
_real_observe, ks.observe = ks.observe, _boom
c1 = ids()
ks.observe = _real_observe
chk("flag on + observe() raises: retrieve identical, and the raising path was really taken", c1 == a and len(_calls) == 1)
_saved_mod = sys.modules["core.memory.keyword_shadow"]
sys.modules["core.memory.keyword_shadow"] = None                  # any import of the module now raises ImportError
delattr(_pkg, "keyword_shadow")
_import_failed = False
try:
    from core.memory import keyword_shadow as _probe             # noqa: F401
except ImportError:
    _import_failed = True
c2 = ids()
sys.modules["core.memory.keyword_shadow"] = _saved_mod
_pkg.keyword_shadow = _saved_mod
chk("flag on + module import fails: retrieve identical, and the import really failed", c2 == a and _import_failed)
os.environ["NASCENCE_KEYWORD_SHADOW"] = "1"
chk("helper returns None and swallows a junk call", store._keyword_shadow_observe(None, None, None) is None)
os.environ.pop("NASCENCE_KEYWORD_SHADOW", None)
chk("profile rebase list does not name the module (no eager import)",
    "core.memory.keyword_shadow" not in (Path(__file__).parent.parent / "core" / "profile.py").read_text(encoding="utf-8"))
_dflt = ks._LOG
ks._LOG = _dflt.__class__(__file__).parent.parent / "data" / "keyword_shadow.jsonl"
try:
    ks._resolve_log(); _refused = False
except Exception:
    _refused = True
ks._LOG = _dflt
chk("default data/ path is refused for a non-live process (guard_path fence)", _refused)

# ---- direct process(): cold row leaves the candidate set; own index, temp log
ix2, seen2, log2 = ks.KeywordIndex(), set(), _TMP / "direct.jsonl"
class R(dict):
    pass
pool = [R(fragment_id=f"f{i}", origin="lived", layer="episodic") for i in range(80)]
job = {"ts": 1.0, "query": "where is the heron", "pool": pool, "served": ["f1"], "k": 8}
r1 = ks.process(job, store._connect, index=ix2, seen=seen2, log_path=log2)
r2 = ks.process(dict(job, pool=[p for p in pool if p["fragment_id"] != "f77"]), store._connect, index=ix2, seen=seen2, log_path=log2)
chk("row leaving the pool stops being a candidate", r1["kw_top"][0] == "f77" and "f77" not in r2["kw_top"])
ks.INDEX_FETCH_CAP, _cap = 30, ks.INDEX_FETCH_CAP
r3 = ks.process(job, store._connect, index=ks.KeywordIndex(), seen=set(), log_path=log2)
ks.INDEX_FETCH_CAP = _cap
chk("index fill is capped per observation and coverage says so", r3["indexed_n"] == 30 and r3["coverage"] == 0.375)

# ---- fail-open and drop-when-busy
def bad_connect(): raise RuntimeError("db gone")
chk("process never raises (returns None)", ks.process(job, bad_connect, index=ks.KeywordIndex(), seen=set(), log_path=log2) is None)
chk("observe never raises on junk", ks.observe("q", [object()], [("x", None)], bad_connect) is False)
ks._worker = type("W", (), {"is_alive": lambda self: True})()      # a "busy" worker that never drains the queue
import queue as _queue
ks._q = _queue.Queue(maxsize=ks.QUEUE_MAX)                        # the real worker stays parked on the old queue
uq = [(0.5, {"fragment_id": "f1"})]
first = ks.observe("heron", pool, uq, store._connect)
second = ks.observe("heron", pool, uq, store._connect)
chk("second observation is dropped while the queue is full", first is True and second is False and ks._dropped == 1)

# ---- cost of the call on retrieve()'s thread (pool of 64k row objects, never iterated by observe)
big = [R(fragment_id=f"g{i}") for i in range(64000)]
uq13 = [(0.5, {"fragment_id": f"g{i}"}) for i in range(13)]
ts = []
for _ in range(2000):
    while not ks._q.empty(): ks._q.get_nowait()
    t0 = time.perf_counter(); ks.observe("where is the heron", big, uq13, store._connect); ts.append((time.perf_counter() - t0) * 1e6)
ts.sort()
print(f"observe() on the caller thread: median {ts[len(ts)//2]:.1f} us, p99 {ts[int(len(ts)*0.99)]:.1f} us (64k-row pool)")
chk("observe() p99 under 1 ms", ts[int(len(ts) * 0.99)] < 1000.0)
chk("live data/keyword_shadow.jsonl untouched", _LIVE_LOG.exists() == _live_before)
print("ALL PASS" if ok else "FAILURES"); sys.exit(0 if ok else 1)
