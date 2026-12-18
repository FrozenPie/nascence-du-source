"""J-5221: verbatim re-run of scripts/dux1/phase0c_m1_identity.py (J-4905) on a copy; ONLY the output path differs (J-5221_data), logic untouched."""
"""Phase 0c measurement 1 (J-4905): are moments.jsonl `emb` and the fragment `embedding` the same vector?
Read-only on COPIES (argument = folder holding copies of nascence.db and moments.jsonl). No core import.
Join: own_moment_ts == moment ts (exact), else nearest inner_thought fragment within 300 s (heuristic)."""
import bisect, json, os, sqlite3, sys
import numpy as np

W = sys.argv[1]
c = sqlite3.connect(os.path.join(W, "nascence.db"))
moms = []          # (ts, thought, emb or None)
for l in open(os.path.join(W, "moments.jsonl"), encoding="utf-8"):
    d = json.loads(l)
    e = d.get("emb")
    moms.append((d["ts"], d.get("thought", ""), np.asarray(e, dtype=np.float32) if e else None))
n_mom = len(moms); n_emb = sum(1 for m in moms if m[2] is not None)
by_ts = {}
for i, m in enumerate(moms):
    by_ts.setdefault(round(m[0], 3), []).append(i)

frag = {}
for fid, ts, content, origin, emb, own in c.execute(
        "select f.fragment_id,f.timestamp,f.content,f.origin,f.embedding,fc.own_moment_ts "
        "from memory_fragments f left join fragment_context fc using(fragment_id)"):
    frag[fid] = (ts, content, origin, np.frombuffer(emb, dtype=np.float32) if emb else None, own)

res = {"moments_total": n_mom, "moments_with_emb": n_emb, "fragments_total": len(frag),
       "fragments_with_own_moment_ts": sum(1 for v in frag.values() if v[4] is not None)}

def compare(a, b):
    if a is None or b is None: return "missing"
    if a.shape != b.shape: return "shape"
    if np.array_equal(a, b): return "bit_identical"
    if np.allclose(a, b, rtol=1e-5, atol=1e-6): return "allclose"
    return "different"

stats = {}
def tally(method, mi, fid):
    m = moms[mi]; f = frag[fid]
    r = compare(m[2], f[3])
    s = stats.setdefault(method, {"pairs": 0, "text_equal": 0, "bit_identical": 0, "allclose": 0, "different": 0, "missing": 0, "shape": 0, "maxabs_nonidentical": 0.0, "cos_min": 1.0})
    s["pairs"] += 1; s[r] += 1
    te = m[1].strip() == (f[1] or "").strip()
    s["text_equal"] += int(te)
    k = "text_equal_" + ("yes" if te else "no")
    st = s.setdefault(k, {"pairs": 0, "bit_identical": 0, "allclose": 0, "different": 0})
    st["pairs"] += 1; st[r if r in st else "different"] += 1
    if r in ("allclose", "different"):
        s["maxabs_nonidentical"] = max(s["maxabs_nonidentical"], float(np.abs(m[2] - f[3]).max()))
        cs = float(np.dot(m[2], f[3]) / (np.linalg.norm(m[2]) * np.linalg.norm(f[3]) + 1e-12)); s["cos_min"] = min(s["cos_min"], cs)

# exact join
exact_moms = set(); exact_frags = set()
for fid, v in frag.items():
    if v[4] is None: continue
    idx = by_ts.get(round(v[4], 3))
    if idx:
        mi = idx[0]; tally("exact_own_moment_ts", mi, fid); exact_moms.add(mi); exact_frags.add(fid)
res["moments_exact_joined"] = len(exact_moms)
# heuristic: remaining moments -> nearest inner_thought fragment (not already exact-joined), within 300 s
cand = sorted((v[0], fid) for fid, v in frag.items() if v[2] == "inner_thought" and fid not in exact_frags)
cts = [x[0] for x in cand]
heur = 0; unmatched = 0
used = set(); heur_text_window = 0
for mi, m in enumerate(moms):
    if mi in exact_moms: continue
    j = bisect.bisect_left(cts, m[0]); best = None
    for k in (j - 1, j):
        if 0 <= k < len(cand) and abs(cand[k][0] - m[0]) <= 300:
            if best is None or abs(cand[k][0] - m[0]) < abs(cand[best][0] - m[0]): best = k
    if best is None: unmatched += 1; continue
    # prefer a text-equal fragment inside the 300 s window (reported as its own method)
    lo = bisect.bisect_left(cts, m[0] - 300); hi = bisect.bisect_right(cts, m[0] + 300)
    tm = [k for k in range(lo, hi) if (frag[cand[k][1]][1] or "").strip() == m[1].strip()]
    if tm: tally("heuristic_300s_text_aware", mi, cand[min(tm, key=lambda k: abs(cand[k][0] - m[0]))][1])
    else: res["heur_no_text_equal_in_window"] = res.get("heur_no_text_equal_in_window", 0) + 1
    heur += 1
    tally("heuristic_300s_nearest", mi, cand[best][1])
    used.add(cand[best][1])
res["moments_heuristic_joined"] = heur
res["moments_unjoined"] = unmatched
res["heuristic_distinct_fragments"] = len(used)
res["stats"] = stats
res["share_of_joined_moments_only_by_heuristic"] = heur / max(1, heur + len(exact_moms))
res["share_of_all_moments_without_own_ts_match"] = (n_mom - len(exact_moms)) / n_mom
res["inner_thought_fragments"] = len(cand) + len([1 for f in exact_frags if frag[f][2] == "inner_thought"])
out = os.path.join("docs", "lab", "J-5221_data", "m1_identity_rerun.json")
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res, indent=1))
