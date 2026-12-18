"""J-6266: floor per seat + two-seat agreement from J-6160_data results (deduped by i). Read-only."""
import json, collections
from pathlib import Path
D = Path(__file__).resolve().parent / "J-6160_data"
P = {}
for l in open(D/"pairs.jsonl", encoding="utf-8"):
    o = json.loads(l); P[o["i"]] = o["arm"]
def load(lane):
    r = {}
    for l in open(D/f"results_{lane}.jsonl", encoding="utf-8"):
        o = json.loads(l); r.setdefault(o["i"], o["verdict"])
    return r
R = {k: load(k) for k in ("hot", "falcon", "gemma")}
arms = ["real_fulfilled", "shuffled_logged", "shuffled_full"]
def pct(a, b): return "%.1f%% (%d/%d)" % (100*a/b, a, b) if b else "n/a"
for lane in ("falcon", "gemma", "hot"):
    print("==", lane)
    for a in arms:
        ids = [i for i in P if P[i] == a and i in R[lane]]
        c = collections.Counter(R[lane][i] for i in ids)
        print(" ", a, pct(c["fulfilled"], len(ids)), dict(c))
print("== two-seat agreement (falcon AND gemma both fulfilled)")
for a in arms:
    ids = [i for i in P if P[i] == a and i in R["falcon"] and i in R["gemma"]]
    both = sum(R["falcon"][i] == R["gemma"][i] == "fulfilled" for i in ids)
    anyf = sum("fulfilled" in (R["falcon"][i], R["gemma"][i]) for i in ids)
    print(" ", a, "both", pct(both, len(ids)), "either", pct(anyf, len(ids)))
