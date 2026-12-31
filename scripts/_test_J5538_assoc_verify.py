"""J-5538 (D-1276 C): DB-verified adoption of cached embeddings. Temp DB / npz / log only."""
import json, os, sys, sqlite3, tempfile
from pathlib import Path
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core                                    # noqa: E402
import numpy as np                             # noqa: E402
import core.memory.store as store              # noqa: E402
from core import associative_recall as ar      # noqa: E402
from core import assoc_cache_sig as sig        # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="j5538_"))
ar._EMB_CACHE = tmp / "embedding_matrix.npz"
sig._VERIFY_LOG = tmp / "verify.jsonl"
sig.VERIFY_BATCH = 3
def conn():
    c = sqlite3.connect(str(tmp / "t.db")); c.row_factory = sqlite3.Row; return c
store._connect = conn
c = conn()
c.execute("CREATE TABLE memory_fragments (fragment_id TEXT, importance REAL, timestamp REAL, cold INT, chapter_id TEXT, origin TEXT, kind TEXT, embedding BLOB, layer TEXT, content_hash TEXT)")
def vec(i):
    v = np.zeros(8, dtype=np.float32); v[i % 8] = 1.0; v[(i + 1) % 8] = 0.3; return v
def unit(v): return v / np.linalg.norm(v)
for i in range(5):
    c.execute("INSERT INTO memory_fragments VALUES (?,?,?,?,?,?,?,?,?,?)", (f"f{i}", .5, 1.0, 0, None, "lived", None, vec(i).tobytes(), "active", f"h{i}"))
c.commit()
fails = []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)
def row(fid): return unit(ar._cache["M"][ar._cache["ids"].index(fid)])
def logs(): return [json.loads(x) for x in sig._VERIFY_LOG.read_text().splitlines()]

os.environ.pop("NASCENCE_ASSOC_VERIFY", None)
ar._refresh(1000.0)
# make f1 and f4 stale in the cache while its signatures already match the DB (the F-6442 state)
with np.load(ar._EMB_CACHE) as z:
    M, ids, sigs = z["M"].copy(), z["ids"], z["sigs"]
for f in ("f1", "f4"):
    M[list(ids).index(f)] = unit(vec(6))
np.savez(ar._EMB_CACHE, M=M, ids=ids, sigs=sigs)
ar._refresh(2000.0)
check(np.allclose(row("f1"), unit(vec(6)), atol=1e-5) and not sig._VERIFY_LOG.exists(), "off: untouched, no log")
check("ok" not in np.load(ar._EMB_CACHE).files, "off: npz format unchanged")

os.environ["NASCENCE_ASSOC_VERIFY"] = "shadow"
ar._refresh(3000.0); ar._refresh(4000.0); ar._refresh(5000.0)
check(sum(r["stale"] for r in logs()) == 2 and len(logs()) == 2, "shadow: counts each stale row once, in batches")
check(np.allclose(row("f1"), unit(vec(6)), atol=1e-5) and np.allclose(row("f4"), unit(vec(6)), atol=1e-5), "shadow: nothing healed")

sig._skip.clear()      # restart
os.environ["NASCENCE_ASSOC_VERIFY"] = "1"
ar._refresh(6000.0)
check(np.allclose(row("f1"), unit(vec(1)), atol=1e-5) and np.allclose(row("f4"), unit(vec(4)), atol=1e-5), "heal: stale rows rewritten from DB")
with np.load(ar._EMB_CACHE) as z:
    check(bool(z["ok"].all()), "heal: all rows marked verified in npz")
    check(np.allclose(unit(z["M"][list(z["ids"]).index("f4")]), unit(vec(4)), atol=1e-5), "heal: persisted")
n = len(logs()); ar._refresh(7000.0)
check(len(logs()) == n, "heal: nothing left to check")
print("FAILED" if fails else "ALL PASS"); sys.exit(1 if fails else 0)
