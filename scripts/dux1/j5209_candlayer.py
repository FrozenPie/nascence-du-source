"""J-5209: the candidate moment layer (D-1139 "labelled candidate layer in"): the J-5203 prefix-join rule, run once over all moments, written as a list
of candidate (fragment id, moment ts) pairs that carry no exact key. Read-only: moments.jsonl (live, Du stopped) and a DB COPY.
Rule (J-5203): moment eligible when its normalised text has >= 20 characters; candidate fragments = every fragment whose normalised text equals it, or starts with it when
the raw thought is exactly 220 characters; matched = exactly one candidate, that fragment claimed by exactly one moment, and |dt| <= 120 s.
Usage: python j5209_candlayer.py DB_COPY_FILE OUT_PICKLE"""
import collections, json, os, pickle, re, sqlite3, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
DB, OUT = sys.argv[1], sys.argv[2]
MOM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "moments.jsonl")
FLOOR, CUT, TIME_AGREE = 20, 220, 120.0


def norm(s):
    s = unicodedata.normalize("NFC", s or "").replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\s+", " ", s).strip()


mts, mraw, mn = [], [], []
with open(MOM, encoding="utf-8", newline="") as f:
    for l in f:
        d = json.loads(l)
        mts.append(d["ts"]); t = d.get("thought", "") or ""
        mraw.append(len(t)); mn.append(norm(t))
c = sqlite3.connect("file:%s?mode=ro" % DB.replace("\\", "/"), uri=True)
fid, fts, fn, fown = [], [], [], []
for a, b, cc, own in c.execute("select f.fragment_id,f.timestamp,f.content,fc.own_moment_ts from memory_fragments f left join fragment_context fc using(fragment_id)"):
    fid.append(a); fts.append(b); fn.append(norm(cc)); fown.append(own)
c.close()
idxf = collections.defaultdict(list)
for k, t in enumerate(fn):
    if len(t) >= FLOOR:
        idxf[t[:FLOOR]].append(k)
cand = {}
for i, m in enumerate(mn):
    if len(m) < FLOOR:
        continue
    cut = mraw[i] == CUT
    cand[i] = [k for k in idxf.get(m[:FLOOR], ()) if fn[k] == m or (cut and fn[k].startswith(m))]
claim = collections.Counter(k for v in cand.values() for k in v)
matched = []
cls = collections.Counter()
for i in range(len(mn)):
    if len(mn[i]) < FLOOR:
        cls["below_floor"] += 1; continue
    v = cand[i]
    if not v:
        cls["no_match"] += 1
    elif len(v) > 1:
        cls["ambig_forward"] += 1
    elif claim[v[0]] > 1:
        cls["ambig_reverse"] += 1
    elif abs(fts[v[0]] - mts[i]) > TIME_AGREE:
        cls["time_conflict"] += 1
    else:
        cls["matched"] += 1
        matched.append((fid[v[0]], mts[i]))
exact = {(fid[k], fown[k]) for k in range(len(fid)) if fown[k] is not None}
extra = [p for p in matched if p not in exact]
out = {"classes": dict(cls), "matched": len(matched), "matched_already_exact_key": len(matched) - len(extra), "candidate_pairs": extra,
       "moments": len(mts), "moments_with_candidate_pair": len({p[1] for p in extra})}
pickle.dump(out, open(OUT, "wb"), protocol=4)
print({k: v for k, v in out.items() if k != "candidate_pairs"})
