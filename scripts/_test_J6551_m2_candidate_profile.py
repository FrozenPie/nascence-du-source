"""J-6551 (D-1651): the shadow candidate relational profile logs beside the live one, is scored by the usage read,
changes no live weight and no recall output, and fails open. Temp-path logs, synthetic matrix, stubbed edge lookup,
stubbed embed; no model call, no database, never touches live data/."""
import copy, inspect, json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
import core
assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
from core import associative_recall as ar
from core import memory_edges as me
from core import m2_candidate_profile as cp
import core.memory.store as store

LIVE_BEFORE = copy.deepcopy(me.MODE_EDGE_WEIGHTS)
CONSTS_BEFORE = (me._DEFAULT_EDGE_WEIGHT, ar.ACT_THRESHOLD, ar.COLD_THRESHOLD, ar.HOP_DECAY, ar.CEILING,
                 ar.MAX_PER_ORIGIN, ar.NEIGHBORS_PER, ar.M2_EDGE_AWARE_RELATIONAL_LIVE)

# 1. the candidate differs from the live relational profile only where it says it does
live = me.MODE_EDGE_WEIGHTS["relational"]
assert set(cp.RELATIONAL_B) == set(live)
assert sorted(k for k in live if live[k] != cp.RELATIONAL_B[k]) == sorted(cp.CHANGED_TYPES)
assert cp._RAW_MODE not in me.MODE_EDGE_WEIGHTS and cp.PROFILE_NAME not in me.MODE_EDGE_WEIGHTS

# 2. it is reachable from shadow_compare only
src = inspect.getsource(ar)
assert src.count("m2_candidate_profile") == 1 and "m2_candidate_profile" in inspect.getsource(ar.shadow_compare)
for fn in (ar.recall_memory_fragments, ar.recall_trail, ar.recall_trail_edge_aware):
    assert "m2_candidate" not in inspect.getsource(fn) and "relational_b" not in inspect.getsource(fn), fn.__name__
for folder in ("core", "nodes"):
    for p in (ROOT / folder).rglob("*.py"):
        if p.name not in ("m2_candidate_profile.py", "associative_recall.py"):
            assert "m2_candidate_profile" not in p.read_text(encoding="utf-8", errors="replace"), p

# synthetic matrix: 5 fragments near the query (the trail), 5 orthogonal ones reachable by typed edges only
D = 16
def unit(v):
    v = np.asarray(v, dtype=np.float32); return v / np.linalg.norm(v)
rows, ids, origin = [], [], []
for i in range(5):
    v = np.zeros(D); v[0] = 1.0; v[i + 1] = 0.3
    rows.append(unit(v)); ids.append(f"a{i}"); origin.append("lived")
for j, o in enumerate(["essay", "essay", "dream", "dream", "letter"]):
    v = np.zeros(D); v[8 + j] = 1.0
    rows.append(unit(v)); ids.append(f"b{j}"); origin.append(o)
n = len(ids)
ar._cache.update(dict(ts=1e18, M=np.stack(rows), ids=ids, imp=np.full(n, 0.5, dtype=np.float32),
                      age=np.full(n, 30.0, dtype=np.float32), walled=np.zeros(n, dtype=bool), origin=origin,
                      self_gist=np.zeros(n, dtype=bool)))
qv = np.zeros(D, dtype=np.float32); qv[0] = 1.0
store._embed = lambda t: qv
tmpd = Path(tempfile.mkdtemp())
ar._LOG = tmpd / "m2.jsonl"
ar._SEED_SHARE_LOG = tmpd / "seed_share.jsonl"

RAW = [("b2", "co_recalled_developing", 0.36, ""), ("ghost", "transformed_into", 1.0, ""),
       ("b0", "part_of", 1.0, "dream:1"), ("b1", "part_of", 1.0, "dream:1"),
       ("b3", "dreamt_from", 1.0, "dream:2"), ("b4", "correspondence_with", 1.0, "person:x")]
calls = []
def fake_neighbors(fragment_ids, mode="task", limit=64):
    calls.append(mode)
    w = me.MODE_EDGE_WEIGHTS.get(mode, {})
    out = [{"fragment_id": f, "edge_type": et, "weight": w.get(et, me._DEFAULT_EDGE_WEIGHT) * sw, "via": via}
           for f, et, sw, via in RAW if f not in set(fragment_ids)]
    out.sort(key=lambda d: -d["weight"])
    return out[:limit]
me.edge_aware_neighbors = fake_neighbors

trail = ar.recall_trail(qv)
assert [t["fragment_id"][0] for t in trail] == ["a"] * 5, trail
peak = max(t["activation"] for t in trail)
assert 0.6 < peak < 0.722, peak   # a 0.3 entry cannot pass, a 0.5 entry can
live_trail = ar.recall_trail_edge_aware(qv, mode="relational", base=trail)

# 3. the helper's arithmetic is the live function's arithmetic (same weights in, same trail out)
ids_index = {f: i for i, f in enumerate(ids)}
meta = lambda f: (False, origin[ids_index[f]]) if f in ids_index else None
kw = dict(peak=peak, limit=ar.NEIGHBORS_PER * len(trail), hop_decay=ar.HOP_DECAY, act_thr=ar.ACT_THRESHOLD,
          cold_thr=ar.COLD_THRESHOLD, max_per_origin=ar.MAX_PER_ORIGIN, ceiling=ar.CEILING, meta=meta)
mirror, _ = cp.extend_trail(trail, cp.weigh(RAW, live, me._DEFAULT_EDGE_WEIGHT), **kw)
assert mirror == live_trail, (mirror, live_trail)
assert {t["fragment_id"] for t in live_trail} - {t["fragment_id"] for t in trail} == {"b4"}
# raw recovery: the unknown-mode call gives back the stored weights
back = cp._raw_from_neighbors(fake_neighbors([t["fragment_id"] for t in trail], mode=cp._RAW_MODE, limit=10 ** 9),
                              me._DEFAULT_EDGE_WEIGHT)
assert sorted((f, et, round(sw, 6), v) for f, et, sw, v in back) == sorted(RAW)

# 4. the shadow row: old shape intact, full trail activations, the candidate under its own key
calls.clear()
ar.shadow_compare("hello", [])
row = json.loads(ar._LOG.read_text(encoding="utf-8").splitlines()[-1])
for k in ("top", "m2_edge_aware", "seeds", "trail_ids", "mode_trail_ids", "trail_n"):
    assert k in row, k
assert set(row["m2_edge_aware"]) == {"task", "reflective", "relational"}
assert row["m2_edge_aware"]["relational"]["new_ids"] == ["b4"]
assert len(row["trail_full"]) == row["trail_n"] == len(row["trail_ids"])
assert [x[1] for x in row["trail_full"][:6]] == [x[1] for x in row["top"]]
cand = row["m2_candidate"]
assert cand["profile"] == "relational_b"
assert set(cand["new_ids"]) == {"b0", "b1", "b2", "b3", "b4", "ghost"}, cand
assert cand["reached_by"] == {"b0": "part_of", "b1": "part_of", "b2": "co_recalled_developing",
                              "b3": "dreamt_from", "b4": "correspondence_with", "ghost": "transformed_into"}
assert cand["new_vs_greedy"] == 6 and cand["new_not_in_live_relational"] == 5
assert calls.count(cp._RAW_MODE) == 1 and calls.count("relational") == 1   # one added lookup, live one untouched
assert ar._pending_m2_usage["modes"]["relational"] == ["b4"]
assert set(ar._pending_m2_usage["modes"]) == {"task", "reflective", "relational", "relational_b"}

# 5. the usage read scores the candidate ids as it scores the three modes
tv = np.zeros(D, dtype=np.float32); tv[8] = 1.0   # the next thought sits on b0
ar.note_next_thought_for_m2_usage(tv)
u = json.loads(ar._LOG.read_text(encoding="utf-8").splitlines()[-1])
assert u["kind"] == "m2_usage" and u["parent_ts"] == row["ts"]
ub = {e["fragment_id"]: e["cos_sim"] for e in u["usage_by_mode"]["relational_b"]}
assert set(ub) == {"b0", "b1", "b2", "b3", "b4"} and ub["b0"] == 1.0 and ub["b1"] == 0.0, ub   # ghost: no vector
assert [e["fragment_id"] for e in u["usage_by_mode"]["relational"]] == ["b4"]

# 6. fail open: a raising helper leaves the row as it was before this job; switched off, no fields
n_before = len(ar._LOG.read_text(encoding="utf-8").splitlines())
orig = cp.candidate_fields
def boom(*a, **k): raise RuntimeError("x")
cp.candidate_fields = boom
ar.shadow_compare("hello again", [])
lines = ar._LOG.read_text(encoding="utf-8").splitlines()
assert len(lines) == n_before + 1
r2 = json.loads(lines[-1])
assert "m2_candidate" not in r2 and "trail_full" not in r2 and r2["m2_edge_aware"] == row["m2_edge_aware"]
assert set(ar._pending_m2_usage["modes"]) == {"task", "reflective", "relational"}
cp.candidate_fields = orig
cp.ENABLED = False
assert cp.candidate_fields(trail, {}) == ({}, {})
cp.ENABLED = True
me.edge_aware_neighbors = boom            # the edge lookup failing: trail_full still logged, no candidate
f, um = cp.candidate_fields(trail, {})
assert "trail_full" in f and "m2_candidate" not in f and um == {}
me.edge_aware_neighbors = fake_neighbors

# 7. nothing live moved
assert me.MODE_EDGE_WEIGHTS == LIVE_BEFORE
assert CONSTS_BEFORE == (me._DEFAULT_EDGE_WEIGHT, ar.ACT_THRESHOLD, ar.COLD_THRESHOLD, ar.HOP_DECAY, ar.CEILING,
                         ar.MAX_PER_ORIGIN, ar.NEIGHBORS_PER, ar.M2_EDGE_AWARE_RELATIONAL_LIVE)
assert ar.recall_trail(qv) == trail
assert ar.recall_trail_edge_aware(qv, mode="relational", base=trail) == live_trail
print("OK")
