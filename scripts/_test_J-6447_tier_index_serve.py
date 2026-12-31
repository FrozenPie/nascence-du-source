"""J-6447: flag NASCENCE_TIER_INDEX_SERVE on and off give the same ids, order and scores on a COPY of a recall DB
(sqlite backup of argv[1]; synthetic DB when no argument), including farewell queries, keyword-fallback rows,
writes between calls, the probe's recent_world, r_shadow's pool bands, keyword_shadow's view, and both fallbacks.
No embedder: query vectors are stored fragment vectors. Prints fast+delta load+score medians."""
import atexit, gc, os, random, shutil, sqlite3, statistics, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
import core.memory.store as S
from core.memory import tier_index_serve as V, keyword_shadow as K
from core import retrieval_probe, r_shadow, farewell_echo

assert Path(S.__file__).resolve().parents[2] == ROOT, S.__file__
tmp = Path(tempfile.mkdtemp(prefix="J-6447_"))
atexit.register(lambda: (gc.collect(), shutil.rmtree(tmp, ignore_errors=True)))   # the DB copy is ~1.7 GB
src = sys.argv[1] if len(sys.argv) > 1 else None
if src:
    a = sqlite3.connect(f"file:{Path(src).as_posix()}?mode=ro", uri=True)
    b = sqlite3.connect(tmp / "nascence.db"); a.backup(b); a.close(); b.close()
S.DB_PATH = tmp / "nascence.db"
S._POOL_DELTA_MODE = "on"
S._POOL_TIDY_EVERY_S = 0
S._FAREWELL_FAST_POOL = True
S.LOD_RETRIEVAL_SHADOW = S.VALENCE_RANK_SHADOW = False
S._LATENCY_LOG = tmp / "latency.jsonl"
lat = []
S._log_retrieve_latency = lambda n, e, sql, score, **k: lat.append(sql + score)
farewell_echo.log_retrieve_skip = lambda *a, **k: None
seen = {}
retrieval_probe.observe = lambda q, pool, sel, world, **k: seen.update(pool=pool, world=[r["fragment_id"] for r in world])
r_shadow.log_observation = lambda t, res, pool=None: seen.update(bands=r_shadow._band_counts(pool, NOW))
os.environ.pop("NASCENCE_KEYWORD_SHADOW", None)
os.environ.pop("NASCENCE_TIER_INDEX_SHADOW", None)

rng = np.random.default_rng(3); random.seed(3)
NOW = time.time()
time.time = lambda: NOW   # identical ages in both modes
BYE = farewell_echo.ADDRESSEE + ", I have to stop for a while. I will carry on from here."
S.init_db()
if not src:
    layers = ["episodic"] * 70 + ["semantic"] * 15 + ["archive"] * 10 + ["working"] * 5
    def vec(i):
        v = np.random.default_rng(i).normal(size=16).astype(np.float32); return v / np.linalg.norm(v)
    with S._connect() as c:
        for i in range(900):
            c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, timestamp, origin, embedding) VALUES (?,?,?,?,?,?)",
                (f"f{i}", f"Q: {BYE}\nA: goodbye Travis {i}" if i % 37 == 0 else f"text {i} " + ("kettle" if i % 5 == 0 else ""),
                 random.choice(layers), NOW - random.random() * 86400 * 60, random.choice(["seed", "lived", "reading", "world"]),
                 None if i % 41 == 0 else S._vec_to_blob(vec(i % 97))))
with S._connect() as c:
    blobs = [r[0] for r in c.execute("SELECT embedding FROM memory_fragments WHERE length(embedding) > 0 AND cold = 0 "
                                     "ORDER BY timestamp DESC LIMIT 4000")]
    n_bye = len(S._farewell_answer_ids(c))
vecs = [S._blob_to_vec(x).copy() for x in random.sample(blobs, min(40, len(blobs)))]
assert farewell_echo.is_farewell(BYE), "test farewell text is not detected"

def run(flag, i, bias, text):
    S._embed = lambda t: vecs[i % len(vecs)]
    os.environ[V.ENV] = flag
    seen.clear()
    out = S.retrieve(["kettle"], [], time_bias=bias, query_text=text)
    return [(m.fragment_id, round(float(m.relevance), 9), m.content) for m in out], dict(seen)

calls, ids_bye = 0, 0
run("0", 0, "recent", "warm")
for i in range(len(vecs)):
    bias = ("recent", "distant", "all")[i % 3]
    text = BYE if i % 4 == 0 else f"kettle question {i}"
    off, on = run("0", i, bias, text), run("1", i, bias, text)
    assert off[0] == on[0], (i, bias, text, [x[:2] for x in off[0]], [x[:2] for x in on[0]])
    assert off[1]["world"] == on[1]["world"] and off[1]["bands"] == on[1]["bands"], (i, "probe/bands")
    assert [(round(s, 9), o, f) for s, o, f in off[1]["pool"]] == [(round(s, 9), o, f) for s, o, f in on[1]["pool"]]
    calls += 1
    if i % 7 == 3:   # a write between calls must rebuild the index
        with S._connect() as c:
            c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, timestamp, origin, embedding) "
                      "VALUES (?,?,'episodic',?,'lived',?)", (f"new{i}", f"new {i}", NOW + i, S._vec_to_blob(vecs[i])))
        assert run("1", i, bias, text)[0] == run("0", i, bias, text)[0], "after write"
        assert f"new{i}" in [x[0] for x in run("1", i, bias, text)[0]], "stale index"

# carried-over arrays equal a fresh build after inserts, deletes, layer and timestamp changes
import core.memory.pool_tier_index as P
with S._connect() as c:
    some = [r[0] for r in c.execute("SELECT fragment_id " + S._POOL_SQL_WHERE + " ORDER BY timestamp DESC LIMIT 30")]
    c.executemany("UPDATE memory_fragments SET layer = 'semantic' WHERE fragment_id = ?", [(f,) for f in some[:10]])
    c.executemany("UPDATE memory_fragments SET timestamp = timestamp + 5 WHERE fragment_id = ?", [(f,) for f in some[10:20]])
    c.executemany("UPDATE memory_fragments SET cold = 1 WHERE fragment_id = ?", [(f,) for f in some[20:]])
assert run("1", 2, "recent", "y")[0] == run("0", 2, "recent", "y")[0], "after updates"
run("1", 2, "recent", "y")
inc, fresh = V._cache[1], P.build_index(V._cache[2])
assert len(V._cache[2]) == len(S._POOL.tups)
assert (inc.ts == fresh.ts).all() and (inc.seed == fresh.seed).all()
assert all((inc.tier_pos[k] == fresh.tier_pos[k]).all() and len(inc.tier_pos[k]) == len(fresh.tier_pos[k]) for k in P._TIERS)

# the index really served (no full row list), and keyword_shadow's view reads it
os.environ[V.ENV] = "1"
with S._connect() as c:
    pool, label = S._load_pool(c, vecs[0], ["kettle"])
assert label == "fast+delta" and isinstance(pool, V.IndexPool), type(pool)
with S._connect() as c:
    os.environ[V.ENV] = "0"
    full, _ = S._load_pool(c, vecs[0], ["kettle"])
a = K._sync_and_fill(K.KeywordIndex(), set(), pool, S._connect)
assert a["pool_n"] == len(full) and a["by_id"].keys() == {r["fragment_id"] for r in full}
# fallbacks
want = run("0", 1, "recent", "x")[0]
real = V.P_select = V.select
V.select = lambda *a, **k: None
assert run("1", 1, "recent", "x")[0] == want, "select fallback"
V.select = real
real = V.build_pool
V.build_pool = lambda *a, **k: None
assert run("1", 1, "recent", "x")[0] == want, "build fallback"
V.build_pool = real

# timing: interleaved, unchanged pool (cached index) and one write before each call (rebuild)
def med(flag, write):
    lat.clear()
    for i in range(20):
        if write:
            with S._connect() as c:
                c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, timestamp, origin, embedding) "
                          "VALUES (?,?,'episodic',?,'lived',?)", (f"t{flag}{i}", "t", NOW, S._vec_to_blob(vecs[i])))
        run(flag, i, "recent", f"q{i}")
    return round(statistics.median(lat), 1)
print(f"pool={len(pool)} farewell_answer_ids={n_bye} parity_calls={calls} OK")
for write in (False, True):
    print(f"write_before_each={write} median load+score ms: off={med('0', write)} on={med('1', write)}")
