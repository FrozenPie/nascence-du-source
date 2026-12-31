"""J-5234: the tier-index shadow rebuilds the same ordered ids retrieve() returns on the fast+delta path, caches on
_PoolState, writes nothing when the flag is unset, and logs a mismatch. Temp DB and temp log only."""
import json, os, random, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
import core.memory.store as S
from core.memory import tier_index_shadow as T

tmp = Path(tempfile.mkdtemp(prefix="J-5234_"))
S.DB_PATH = tmp / "nascence.db"
T.LOG_PATH = tmp / "shadow.jsonl"
S._POOL_DELTA_MODE = "on"
S._LATENCY_LOG = tmp / "latency.jsonl"

def vec(seed):
    v = np.random.default_rng(seed).normal(size=16).astype(np.float32)
    return v / np.linalg.norm(v)

S._embed = lambda text: vec(abs(hash(text)) % 1000)
# keep retrieve()'s other observers off the live tree
from core import retrieval_probe, r_shadow
retrieval_probe.observe = lambda *a, **k: None
r_shadow.log_observation = lambda *a, **k: None
S.LOD_RETRIEVAL_SHADOW = S.VALENCE_RANK_SHADOW = False
S._log_retrieve_latency = lambda *a, **k: None

S.init_db()
random.seed(3)
now = time.time()
layers = ["episodic"] * 70 + ["semantic"] * 15 + ["archive"] * 10 + ["working"] * 5
def add(conn, i):
    conn.execute("INSERT INTO memory_fragments (fragment_id, content, layer, timestamp, origin, embedding) VALUES (?,?,?,?,?,?)",
                 (f"f{i}", f"text {i}", random.choice(layers), now - random.random() * 86400 * 60,
                  "seed" if random.random() < 0.2 else "lived", S._vec_to_blob(vec(i % 97))))
with S._connect() as conn:
    for i in range(600):
        add(conn, i)

def run(q, bias="recent"):
    return [m.fragment_id for m in S.retrieve(["k"], [], time_bias=bias, query_text=q)]

def rows():
    return [json.loads(l) for l in T.LOG_PATH.read_text(encoding="utf-8").splitlines()] if T.LOG_PATH.exists() else []

os.environ.pop(T.ENV, None)
base = run("hello")
assert base and not rows(), "flag unset must write nothing"
os.environ[T.ENV] = "1"
assert run("hello") == base, "shadow must not change the result"
for n, bias in enumerate(("recent", "distant", "all") * 5):
    run(f"query {n}", bias)
r = rows()
assert len(r) == 16 and all(x["match"] for x in r), [x for x in r if not x["match"]][:2]
assert r[-1]["cache_hit"] and S._POOL.tindex is not None
with S._connect() as conn:
    add(conn, 1000)
run("after write")
assert rows()[-1]["match"] and not rows()[-1]["cache_hit"], "a write must rebuild the index"
S._pool_invalidate()
assert S._POOL.tindex is None
real = T.shadow_ids
T.shadow_ids = lambda *a, **k: ["wrong"]
run("forced mismatch")
assert rows()[-1]["match"] is False and rows()[-1]["index_ids"] == ["wrong"]
T.shadow_ids = lambda *a, **k: 1 / 0
assert run("hello") , "a shadow error must not reach retrieve()"
T.shadow_ids, T._calls, n0 = real, T.MAX_CALLS, len(rows())
run("capped")
assert len(rows()) == n0
print("OK")
