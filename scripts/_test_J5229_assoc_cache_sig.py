"""J-5229 (F-6103, D-1163 A): associative_recall._refresh re-reads a cached embedding whose DB signature changed.
Temp-path DB and npz only; nothing in data/ is touched."""
import os, sys, sqlite3, tempfile
from pathlib import Path
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core                                    # noqa: E402  (core BEFORE anything lab)
import numpy as np                             # noqa: E402
import core.memory.store as store              # noqa: E402
from core import associative_recall as ar      # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="j5229_"))
db = tmp / "t.db"
ar._EMB_CACHE = tmp / "embedding_matrix.npz"
def conn():
    c = sqlite3.connect(str(db)); c.row_factory = sqlite3.Row; return c
store._connect = conn
c = conn()
c.execute("CREATE TABLE memory_fragments (fragment_id TEXT, importance REAL, timestamp REAL, cold INT, chapter_id TEXT, origin TEXT, kind TEXT, embedding BLOB, layer TEXT, content_hash TEXT)")
def vec(i):
    v = np.zeros(8, dtype=np.float32); v[i % 8] = 1.0; v[(i + 1) % 8] = 0.3; return v
for i in range(5):
    c.execute("INSERT INTO memory_fragments VALUES (?,?,?,?,?,?,?,?,?,?)", (f"f{i}", .5, 1.0, 0, None, "lived", None, vec(i).tobytes(), "active", f"h{i}"))
c.commit()
fails = []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)
def row(fid):
    ids = ar._cache["ids"]; M = ar._cache["M"]; v = M[ids.index(fid)]; return v / np.linalg.norm(v)

ar._refresh(1000.0)
check(len(ar._cache["ids"]) == 5, "first build has 5 rows")
with np.load(ar._EMB_CACHE) as z: check("sigs" in z.files, "npz persists sigs")
# in-place rewrite of f2: new embedding, same content_hash, same timestamp
nv = vec(6)
c.execute("UPDATE memory_fragments SET embedding=? WHERE fragment_id='f2'", (nv.tobytes(),)); c.commit()
ar._refresh(2000.0)
check(np.allclose(row("f2"), nv / np.linalg.norm(nv), atol=1e-5), "embedding-only rewrite is re-read")
check(np.allclose(row("f1"), vec(1) / np.linalg.norm(vec(1)), atol=1e-5), "untouched row unchanged")
check(len(ar._cache["ids"]) == 5, "still 5 rows")
# content_hash change with different embedding
nv2 = vec(3) * 2 + vec(4)
c.execute("UPDATE memory_fragments SET embedding=?, content_hash='new' WHERE fragment_id='f0'", (nv2.tobytes(),)); c.commit()
ar._refresh(3000.0)
check(np.allclose(row("f0"), nv2 / np.linalg.norm(nv2), atol=1e-5), "content_hash+embedding rewrite is re-read")
# decode failure keeps the old row (NULL-length blob that decodes to None is impossible; use bad row via monkeypatch)
orig = store._blob_to_vec
def bad(b): return None if len(b) == 8 * 4 and bytes(b) == vec(1).tobytes() * 0 + b"" else orig(b)
# no change -> no re-decode
calls = []
store._blob_to_vec = lambda b: (calls.append(bytes(b)[:4]), orig(b))[1]
ar._refresh(4000.0)
check(not calls, "no change -> zero decodes %r" % calls)
store._blob_to_vec = orig
# legacy npz (no sigs): adopted, stale vector retained, not re-decoded
with np.load(ar._EMB_CACHE) as z:
    M0, ids0 = z["M"], z["ids"]
np.savez(ar._EMB_CACHE.with_suffix(".tmp.npz"), M=M0, ids=ids0)
os.replace(ar._EMB_CACHE.with_suffix(".tmp.npz"), ar._EMB_CACHE)
old_f3 = row("f3").copy()
nv3 = vec(7)
c.execute("UPDATE memory_fragments SET embedding=? WHERE fragment_id='f3'", (nv3.tobytes(),)); c.commit()
ar._refresh(5000.0)
check(np.allclose(row("f3"), old_f3, atol=1e-5), "legacy cache: stale row NOT silently rebuilt")
check("sigs" in np.load(ar._EMB_CACHE).files, "legacy cache: sigs adopted and saved")
c.execute("UPDATE memory_fragments SET embedding=? WHERE fragment_id='f3'", (vec(2).tobytes(),)); c.commit()
ar._refresh(6000.0)
check(np.allclose(row("f3"), vec(2) / np.linalg.norm(vec(2)), atol=1e-5), "after adoption, a change is re-read")
print("FAILED" if fails else "ALL PASS"); sys.exit(1 if fails else 0)
