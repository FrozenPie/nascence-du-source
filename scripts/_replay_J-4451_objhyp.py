import json, re, sys, bisect, os, datetime as dt
sys.path.insert(0, "C:/Nascence")
from core import object_hypothesis as oh
S = "C:/Users/USER/AppData/Local/Temp/claude/s/563932588260/scratchpad/"
ws = json.load(open(S + "J-4451_ws.json", encoding="utf-8"))
looks = sorted((float(x["timestamp"]), o["object_class"], o["name"], o["object_id"]) for o in ws.values()
               for x in o.get("observations", []) if x.get("action") == "look" and x.get("timestamp"))
T = [l[0] for l in looks]
EXTRA = ("starving", "starved", "feeds", "feeding", "slows", "slowing", "dull", "yellow", "yellowing", "grey", "gray",
         "green", "brown", "red", "white", "black", "pale", "orange", "silver", "purple", "pink", "golden")
base = (oh._CLAIM_WORDS, oh._CLAIM_RE, oh._CLAIM_RE_NOIDIOM, oh._VERB_CLAIMS)
def widen(on):
    if not on:
        oh._CLAIM_WORDS, oh._CLAIM_RE, oh._CLAIM_RE_NOIDIOM, oh._VERB_CLAIMS = base; return
    add = "|".join(EXTRA)
    oh._CLAIM_RE = re.compile(base[1].pattern.replace(r"\b(?:", r"\b(?:" + add + "|", 1), base[1].flags)
    oh._CLAIM_RE_NOIDIOM = re.compile(base[2].pattern.replace(r"\b(?:", r"\b(?:" + add + "|", 1), base[2].flags)
    oh._VERB_CLAIMS = base[3] | {"feeds", "slows", "starving", "starved", "feeding", "slowing"}
rows = [json.loads(l) for l in open(S + "J-4451_mono.jsonl", encoding="utf-8") if l.strip()]
first = T[0]
def post(ts): return ts >= 1795130277
n = {"cand": 0, "cand_post": 0}; hits = {"base": [], "wide": []}
for r in rows:
    ts = float(r.get("ts") or 0)
    i = bisect.bisect_right(T, ts) - 1
    if i < 0 or ts - T[i] > 1800: continue
    n["cand"] += 1; n["cand_post"] += post(ts)
    for k, w in (("base", False), ("wide", True)):
        widen(w)
        h = oh.extract(r.get("thought") or "", looks[i][1], looks[i][2])
        if h: hits[k].append({"ts": ts, "obj": looks[i][3], "name": looks[i][2], "claim": h[0], "conf": h[1], "post": post(ts)})
widen(False)
def uniq(L):
    seen, out = set(), []
    for h in L:
        key = (h["obj"], h["claim"])
        if key not in seen: seen.add(key); out.append(h)
    return out
b = uniq(hits["base"]); bk = {(h["obj"], h["claim"]) for h in b}
added = [h for h in uniq(hits["wide"]) if (h["obj"], h["claim"]) not in bk]
day = lambda t: dt.date.fromtimestamp(t).isoformat()
print("looks", len(looks), day(T[0]), day(T[-1]), "| candidate rows", n, "| base hits", len(hits["base"]), "uniq", len(b),
      "post", sum(h["post"] for h in b), "| wide added uniq", len(added), "post", sum(h["post"] for h in added))
json.dump({"n": n, "base": b, "added": added}, open(S + "J-4451_hits.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for tag, L in (("B", b), ("W", added)):
    for k, h in enumerate(L): print(tag + str(k), day(h["ts"]), "P" if h["post"] else " ", h["name"], "::", h["claim"])
inf = [(i, o["name"]) for o in ws.values() for i in o.get("inferences", []) if i["timestamp"] >= 1795130277]
print("live post-boot inferences", len(inf))
for i, name in inf: print("L", day(i["timestamp"]), name, "::", i["hypothesis"])
