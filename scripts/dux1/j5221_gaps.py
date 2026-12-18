"""J-5221: own-key pairs whose fragment timestamp is far from the moment ts. Read-only on COPIES. Usage: j5221_gaps.py W"""
import collections, json, os, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
W = sys.argv[1]
TS = []
for l in open(os.path.join(W, "moments.jsonl"), encoding="utf-8", newline=""):
    TS.append(json.loads(l)["ts"])
by = {round(t, 3): i for i, t in enumerate(TS)}
c = sqlite3.connect("file:%s?mode=ro" % os.path.join(W, "nascence.db").replace("\\", "/"), uri=True)
g = []; n = 0
for fid, own, ts, origin, tts in c.execute("select f.fragment_id, fc.own_moment_ts, f.timestamp, f.origin, fc.tuple_ts from fragment_context fc join memory_fragments f using(fragment_id) where fc.own_moment_ts is not null"):
    n += 1; g.append((abs(ts - own), origin, abs((tts or own) - own)))
out = {"own_pairs": n, "gap_gt_10s": sum(1 for x in g if x[0] > 10), "gap_gt_120s": sum(1 for x in g if x[0] > 120), "gap_gt_900s": sum(1 for x in g if x[0] > 900),
       "gap_gt_120s_origins": dict(collections.Counter(x[1] for x in g if x[0] > 120)),
       "tuple_ts_gap_gt_120s": sum(1 for x in g if x[2] > 120), "tuple_ts_gap_max": max(x[2] for x in g)}
json.dump(out, open("docs/lab/J-5221_data/gaps_result.json", "w"), indent=1); print(out)
