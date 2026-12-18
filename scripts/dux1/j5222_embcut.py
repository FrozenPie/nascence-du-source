"""J-5222: is the moment emb the vector of the 220-cut text? Lab, isolated DB copy, MiniLM CPU only. No writes to live."""
import sys, os, json, random, hashlib, sqlite3, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "C:/Nascence"); sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
import numpy as np
from core.memory import store            # core BEFORE lab_env
from lab_env import isolate
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()[:16]
live = {p: sha(p) for p in ["C:/Nascence/data/nascence.db", "C:/Nascence/data/moments.jsonl"]}
rows = []
for l in open("C:/Nascence/data/moments.jsonl", encoding="utf-8", newline=""):
    r = json.loads(l); rows.append((r["ts"], r["thought"], r.get("emb")))
byts = {round(t, 3): i for i, (t, _, _) in enumerate(rows)}
firstfull_ts = 1795497823
res = {}
with isolate() as lab:
    c = sqlite3.connect(str(store.DB_PATH))
    pairs = []
    for fid, own, txt, emb, ts in c.execute("select f.fragment_id, fc.own_moment_ts, f.content, f.embedding, f.timestamp from fragment_context fc join memory_fragments f using(fragment_id) where fc.own_moment_ts is not null"):
        i = byts.get(round(own, 3))
        if i is None or rows[i][2] is None or emb is None: continue
        pairs.append((fid, own, txt, np.frombuffer(emb, dtype=np.float32), i, ts))
    random.seed(5222)
    cut = [p for p in pairs if p[1] < firstfull_ts and len(" ".join(rows[p[4]][1].split())) >= 220]
    full = [p for p in pairs if p[1] >= firstfull_ts]
    sel = random.sample(cut, 150) + random.sample(full, min(50, len(full)))
    cos = lambda a, b: float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    out = collections.defaultdict(list)
    for grp, items in (("cut", sel[:150]), ("full", sel[150:])):
        mt = [" ".join(rows[p[4]][1].split()) for p in items]
        ft = [" ".join(p[2].split()) for p in items]
        em = store._embed_batch(mt); ef = store._embed_batch([p[2] for p in items])
        for p, m, f_, e1, e2 in zip(items, mt, ft, em, ef):
            me = np.array(rows[p[4]][2], dtype=np.float32)
            out[grp].append({"mom_vs_emb_of_momtext": cos(me, e1), "mom_vs_emb_of_cut220": cos(me, store._embed(m[:220])) if len(m) > 220 else None,
                             "frag_vs_emb_of_fragtext": cos(p[3], e2), "mom_vs_frag_stored": cos(me, p[3]),
                             "mom_len": len(m), "frag_len": len(f_), "frag_gt220": len(f_) > 220})
    s = lambda k, g: (lambda v: {"n": len(v), "min": round(min(v), 5), "median": round(float(np.median(v)), 5), "max": round(max(v), 5)})([d[k] for d in out[g] if d[k] is not None])
    for g in out:
        res[g] = {k: s(k, g) for k in ["mom_vs_emb_of_momtext", "frag_vs_emb_of_fragtext", "mom_vs_frag_stored"]}
        res[g]["mom_len_max"] = max(d["mom_len"] for d in out[g]); res[g]["frag_gt220"] = sum(d["frag_gt220"] for d in out[g])
        res[g]["momemb_matches_text_gt_0.999"] = sum(d["mom_vs_emb_of_momtext"] > 0.999 for d in out[g])
        res[g]["fragemb_matches_text_gt_0.999"] = sum(d["frag_vs_emb_of_fragtext"] > 0.999 for d in out[g])
    # (2) boundary: last cut moment / first full by row
    L = [(t, len(" ".join(th.split()))) for t, th, _ in rows]
    res["max_len_before_cutoff"] = max(l for t, l in L if t < firstfull_ts)
    res["n_rows_len_gt_220_before"] = sum(1 for t, l in L if t < firstfull_ts and l > 220)
    res["n_rows_len_gt_220_after"] = sum(1 for t, l in L if t >= firstfull_ts and l > 220)
    res["n_rows_after"] = sum(1 for t, l in L if t >= firstfull_ts)
    # (3) far pairs
    far = []
    for fid, own, ts, origin, txt in c.execute("select f.fragment_id, fc.own_moment_ts, f.timestamp, f.origin, f.content from fragment_context fc join memory_fragments f using(fragment_id) where fc.own_moment_ts is not null"):
        if abs(ts - own) > 120:
            i = byts.get(round(own, 3)); mt = " ".join(rows[i][1].split())
            ft = " ".join(txt.split())
            same = ft == mt or (len(mt) >= 20 and ft.startswith(mt))
            dup = c.execute("select count(*) from memory_fragments where content=? and fragment_id!=?", (txt, fid)).fetchone()[0]
            far.append({"gap_s": round(ts - own, 1), "text_matches_moment": same, "other_frags_same_text": dup})
    res["far_pairs"] = far
    res["far_summary"] = {"n": len(far), "text_matches": sum(f["text_matches_moment"] for f in far), "with_dup_elsewhere": sum(1 for f in far if f["other_frags_same_text"] > 0),
                          "gt900": sum(1 for f in far if abs(f["gap_s"]) > 900)}
    c.close()
after = {p: sha(p) for p in live}
res["live_unchanged"] = after == live
json.dump(res, open("C:/Nascence/docs/lab/J-5222_data/result.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "far_pairs"}, indent=1))
