"""J-6799: retrieve(sim_slots=True) ranks "recent" without the recency multiplier and gives 5 more episodic slots;
off is unchanged; the tier-index served path and the plain loop agree. Synthetic temp DB, no embedder."""
import atexit, gc, os, shutil, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
import core.memory.store as S
from core import recall_variant as RV, retrieval_probe, r_shadow
from core.memory import tier_index_serve as V, tier_index_shadow as SH

assert Path(S.__file__).resolve().parents[2] == ROOT, S.__file__
tmp = Path(tempfile.mkdtemp(prefix="J-6799_"))
atexit.register(lambda: (gc.collect(), shutil.rmtree(tmp, ignore_errors=True)))
S.DB_PATH = tmp / "nascence.db"
S._POOL_DELTA_MODE = "on"
S._POOL_TIDY_EVERY_S = 0
S.LOD_RETRIEVAL_SHADOW = S.VALENCE_RANK_SHADOW = False
S._log_retrieve_latency = lambda *a, **k: None
retrieval_probe.observe = lambda *a, **k: None
r_shadow.log_observation = lambda *a, **k: None
SH.LOG_PATH = tmp / "shadow.jsonl"
for k in ("NASCENCE_KEYWORD_SHADOW", "NASCENCE_TIER_INDEX_SHADOW", RV.ENV):
    os.environ.pop(k, None)
NOW = time.time()
time.time = lambda: NOW
rng = np.random.default_rng(7)

def unit():
    v = rng.normal(size=16).astype(np.float32)
    return v / np.linalg.norm(v)

S.init_db()
layers = ["episodic"] * 7 + ["semantic"] * 2 + ["archive"]
with S._connect() as c:
    for i in range(600):
        c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, timestamp, origin, embedding) VALUES (?,?,?,?,'lived',?)",
                  (f"f{i}", f"text {i}", layers[i % 10], NOW - float(rng.random()) * 86400 * 20, S._vec_to_blob(unit())))

def run(served, vec, bias, sim):
    S._embed = lambda t: vec
    os.environ[V.ENV] = served
    return [m.fragment_id for m in S.retrieve([], [], time_bias=bias, query_text="q", sim_slots=sim)]

differs = 0
for n in range(30):
    q = unit()
    for bias in ("recent", "distant", "all"):
        for sim in (False, True):
            assert run("0", q, bias, sim) == run("1", q, bias, sim), (n, bias, sim)
        off, on = run("1", q, bias, False), run("1", q, bias, True)
        assert len(off) == len(set(off)) == 2 + 3 + 4 + 5, len(off)
        assert len(on) == len(set(on)) == 2 + 3 + 9 + 5, len(on)
    assert run("1", q, "recent", True) == run("1", q, "all", True)          # no recency multiplier
    assert set(run("1", q, "all", False)) <= set(run("1", q, "all", True))  # extra slots only add
    differs += run("1", q, "recent", False) != run("1", q, "all", False)
assert differs, "the synthetic pool does not exercise the recency multiplier"

# the tier-index shadow follows the variant's slots
os.environ["NASCENCE_TIER_INDEX_SHADOW"] = "1"
run("0", unit(), "recent", True)
row = SH.LOG_PATH.read_text(encoding="utf-8") if SH.LOG_PATH.exists() else ""
os.environ.pop("NASCENCE_TIER_INDEX_SHADOW")

# the gate: off by default, human turns only
assert not RV.for_turn("human")
os.environ[RV.ENV] = "1"
assert RV.for_turn("human") and not RV.for_turn("internal") and not RV.for_turn("timer") and not RV.for_turn(None)
assert RV.plan(False, "recent", S.TIER_SLOTS) == ("recent", S.TIER_SLOTS)
assert RV.plan(True, "distant", S.TIER_SLOTS)[0] == "distant" and S.TIER_SLOTS["episodic"] == 4
print("shadow row:", row[-200:])
print("J-6799 OK; recency multiplier changed the list in", differs, "of 30 queries")
