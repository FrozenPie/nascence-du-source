"""J-5210 (D-1146): M2 shadow row carries seed ids/scores/importance and trail ids; a logging failure leaves the
recall output unchanged. Temp-path log, synthetic matrix; never touches live data/."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
from core import associative_recall as ar
from core import m2_shadow_fields as mf
import core.memory.store as store

rng = np.random.default_rng(0)
n = 30
M = rng.normal(size=(n, 8)).astype(np.float32); M /= np.linalg.norm(M, axis=1, keepdims=True)
cache = dict(ts=1e18, M=M, ids=[f"f{i}" for i in range(n)], imp=rng.uniform(0.2, 1, n).astype(np.float32),
             age=rng.uniform(0, 30, n).astype(np.float32), walled=np.zeros(n, dtype=bool),
             origin=["lived"] * n, self_gist=np.zeros(n, dtype=bool))
ar._cache.update(cache)
qv = rng.normal(size=8).astype(np.float32)
store._embed = lambda t: qv
tmp = Path(tempfile.mkdtemp()) / "m2.jsonl"
ar._LOG = tmp

before = ar.recall_trail(qv)
ar.shadow_compare("hello", [])
row = json.loads(tmp.read_text(encoding="utf-8").splitlines()[-1])
assert row["seeds"] and set(row["seeds"][0]) == {"id", "seed_score", "importance", "sim"}, row.get("seeds")
assert row["trail_ids"] == [t["fragment_id"] for t in before]
assert set(row["mode_trail_ids"]) == {"task", "reflective", "relational"}
assert "m2_edge_aware" in row and "top" in row   # old shape intact
assert len(row["seeds"]) <= ar.N_SEEDS

# logging failure: seed_fields raising inside must not drop the row or change recall
orig = mf.np
mf.np = None   # makes the seed part raise
r2 = mf.seed_fields(qv, before)
assert "trail_ids" in r2 and "seeds" not in r2
mf.np = orig
def boom(*a, **k): raise RuntimeError("x")
mf.seed_fields = boom
import core.m2_shadow_fields
ar.shadow_compare("hello again", [])   # import binds boom; outer except swallows; must not raise
assert ar.recall_trail(qv) == before
print("OK")
