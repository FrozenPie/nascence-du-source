"""J-5203 step 1: read the COPIES (argument = scratch folder) into one pickle cache. No core import, read-only on copies.
Moments: idx (line order), ts, thought (raw), emb float32. Fragments: id, ts, content, origin, embedding float32, own_moment_ts."""
import json, os, pickle, sqlite3, sys
import numpy as np
W = sys.argv[1]
mts, mth, memb, mhas = [], [], [], []
with open(os.path.join(W, "moments.jsonl"), encoding="utf-8", newline="") as f:
    for l in f:
        d = json.loads(l)
        mts.append(d["ts"]); mth.append(d.get("thought", "") or "")
        e = d.get("emb"); mhas.append(bool(e))
        memb.append(np.asarray(e, dtype=np.float32) if e else np.zeros(0, np.float32))
c = sqlite3.connect(os.path.join(W, "nascence.db"))
fid, fts, fct, fori, femb, fown = [], [], [], [], [], []
for a, b, cc, o, e, own in c.execute("select f.fragment_id,f.timestamp,f.content,f.origin,f.embedding,fc.own_moment_ts from memory_fragments f left join fragment_context fc using(fragment_id)"):
    fid.append(a); fts.append(b); fct.append(cc or ""); fori.append(o); fown.append(own)
    femb.append(np.frombuffer(e, dtype=np.float32).copy() if e else np.zeros(0, np.float32))
pickle.dump(dict(mts=mts, mth=mth, memb=memb, fid=fid, fts=fts, fct=fct, fori=fori, femb=femb, fown=fown), open(os.path.join(W, "cache.pkl"), "wb"), protocol=4)
print(len(mts), sum(mhas), len(fid), sum(1 for x in fown if x is not None))
