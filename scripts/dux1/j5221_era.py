"""J-5221: when is the moment thought cut at 220 characters? raw thought length by moments.jsonl position quintile, and for the own-key pairs, by era. Read-only on COPIES. Usage: j5221_era.py W"""
import collections, json, os, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
W = sys.argv[1]
L = []; TS = []
for l in open(os.path.join(W, "moments.jsonl"), encoding="utf-8", newline=""):
    d = json.loads(l); L.append(len(d.get("thought", "") or "")); TS.append(d["ts"])
n = len(L); out = {"quintiles": []}
for q in range(5):
    seg = L[q * n // 5:(q + 1) * n // 5]
    out["quintiles"].append({"q": q + 1, "rows": len(seg), "len_eq_220": sum(1 for x in seg if x == 220), "len_gt_220": sum(1 for x in seg if x > 220), "len_lt_220": sum(1 for x in seg if x < 220), "max": max(seg)})
out["rows_len_gt_220_total"] = sum(1 for x in L if x > 220)
by = {round(t, 3): i for i, t in enumerate(TS)}
c = sqlite3.connect("file:%s?mode=ro" % os.path.join(W, "nascence.db").replace("\\", "/"), uri=True)
oc = collections.Counter(); first_gt = None
for fid, own, content in c.execute("select f.fragment_id, fc.own_moment_ts, f.content from fragment_context fc join memory_fragments f using(fragment_id) where fc.own_moment_ts is not null"):
    i = by[round(own, 3)]
    oc[("frag>220" if len(" ".join((content or "").split())) > 220 else "frag<=220", "moment_len==220" if L[i] == 220 else ("moment_len>220" if L[i] > 220 else "moment_len<220"))] += 1
out["own_pairs_fragment_len_x_moment_len"] = {"%s|%s" % k: v for k, v in oc.items()}
gts = [TS[i] for i, x in enumerate(L) if x > 220]
out["moments_len_gt_220_ts_range"] = [min(gts), max(gts)] if gts else None
ots = [TS[i] for i, x in enumerate(L) if x == 220]
out["moments_len_eq_220_ts_range"] = [min(ots), max(ots)]
json.dump(out, open("docs/lab/J-5221_data/era_result.json", "w"), indent=1)
print(json.dumps(out, indent=1))
