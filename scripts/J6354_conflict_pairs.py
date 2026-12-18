# J-6354: read-only, no model call. For replayed idle/lived fragments and for live stands, the nearest LATER record by
# stored vector (cosine below 0.97, so not a copy). Writes a random sample of pairs, whole text, for a reader who is not
# the writer, and prints how many items have such a neighbour. argv: out.jsonl n_replayed n_stands
import json, random, sqlite3, sys, time
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent.parent / "data"
db = sqlite3.connect(f"file:{(D / 'memory/nascence.db').as_posix()}?mode=ro", uri=True)
ids, ts, org, rep, text, vec = [], [], [], [], [], []
for i, t, o, r, c, e in db.execute("select fragment_id,timestamp,origin,replay_count,content,embedding from memory_fragments where "
                                   "origin in ('inner_thought','lived','reading','action','consolidation','night_thought','sound') "
                                   "and embedding is not null order by timestamp"):
    v = np.frombuffer(e, dtype=np.float32)
    if v.size == 384:
        ids.append(i); ts.append(t); org.append(o); rep.append(r or 0); text.append(c); vec.append(v)
ts = np.array(ts); V = np.stack(vec); V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9


def later(k, floor):
    a = np.searchsorted(ts, ts[k] + 600)
    if a >= len(ts):
        return None
    sim = V[a:] @ V[k]
    sim[sim >= 0.97] = -1
    j = int(np.argmax(sim))
    return (a + j, float(sim[j])) if sim[j] >= floor else None


rng = random.Random(6354)
pool = [k for k in range(len(ids)) if rep[k] > 0 and org[k] in ("inner_thought", "lived")]
rng.shuffle(pool)
rows, tried, hit = [], 0, 0
for k in pool[:600]:
    tried += 1
    n = later(k, 0.75)
    if n:
        hit += 1
        if len([r for r in rows if r["set"] == "replayed"]) < int(sys.argv[2]):
            rows.append({"set": "replayed", "a_origin": org[k], "a": text[k], "b_origin": org[n[0]], "b": text[n[0]], "cos": round(n[1], 3),
                         "a_id": ids[k], "b_id": ids[n[0]]})
print("replayed idle/lived fragments", len(pool), "of", tried, "looked at,", hit, "have a later neighbour at 0.75+")
active = json.load(open(D / "commitment_active.json", encoding="utf-8"))
stands = list(next(v for v in active.values() if isinstance(v, (list, dict)))) if isinstance(active, dict) else active
if stands and isinstance(stands[0], str):
    stands = list(next(v for v in active.values() if isinstance(v, dict)).values())
src, found, near = [], 0, []
for s in stands:
    st = s["statement"].strip().rstrip(".")
    cand = [k for k in range(len(ids)) if org[k] == "inner_thought" and abs(ts[k] - s.get("held_since", 0)) < 2 * 86400 and st.lower() in text[k].lower()]
    if not cand:
        continue
    found += 1
    k = min(cand, key=lambda k: abs(ts[k] - s["held_since"]))
    n = later(k, 0.70)
    if n:
        near.append({"set": "stand", "a_origin": "stand", "a": s["statement"], "scope": s.get("scope"), "b_origin": org[n[0]], "b": text[n[0]],
                     "cos": round(n[1], 3), "a_id": s["id"], "b_id": ids[n[0]]})
print("live stands", len(stands), "source thought found", found, "with a later neighbour at 0.70+", len(near))
rows += rng.sample(near, min(int(sys.argv[3]), len(near)))
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
