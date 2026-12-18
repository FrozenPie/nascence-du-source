"""J-5447 (measurement_to_action, D-1262, F-6384): can core/recall_check.py (outcome source memcheck_store) say wrong?

Read-only. No model call. Opens data/memory/nascence.db with mode=ro, reads data/logs/recall_wager_shadow.jsonl and
data/model_terms_first_seen.json, writes only to the out dir given on the command line (a scratchpad).

  python docs/lab/J-5447_memcheck_store_read.py OUT_DIR

Parts:
  A. the 91 scored wager rows: find the stored reply (the "Q: ...\nA: ..." lived fragment written beside the wager),
     recompute the claim terms and which were found, and for each term the earliest fragment that holds it.
  B. base rate: the same check replayed (as at each reply's own time) over every stored Q/A reply since the check
     went live, wager or not: how many would score 0.0.
  C. what share of plain lower-case English words of Du's own replies are in the index (the "any word passes" test).
"""
import collections
import json
import random
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core import model_terms as mt          # noqa: E402  (pure functions + a dict cache; nothing is written)
from core import recall_check as rc         # noqa: E402

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)

rows = [json.loads(l) for l in open(ROOT / "data/logs/recall_wager_shadow.jsonl", encoding="utf-8")]
scored = [r for r in rows if r.get("shadow_measured") is not None]
shadow = [r for r in rows if "shadow_scorable" in r]

idx = mt.FirstSeenIndex(db_path=ROOT / "data/memory/nascence.db", cache_path=None)   # no cache path: save() is a no-op
d = json.load(open(ROOT / "data/model_terms_first_seen.json", encoding="utf-8"))
idx.first = {k: float(v) for k, v in d["first"].items()}
idx.watermark = float(d["watermark"])

con = sqlite3.connect("file:%s?mode=ro" % (ROOT / "data/memory/nascence.db").as_posix(), uri=True)


def split_qa(content):
    if not content.startswith("Q: ") or "\nA: " not in content:
        return None, None
    q, a = content[3:].split("\nA: ", 1)
    return q, a


def reply_for(ts):
    best = None
    for fid, content, fts in con.execute(
            "select fragment_id, content, timestamp from memory_fragments where timestamp between ? and ? "
            "and content like 'Q: %' order by timestamp", (ts - 180, ts + 180)):
        if best is None or abs(fts - ts) < abs(best[2] - ts):
            best = (fid, content, fts)
    return best


# ---------- A
partA = []
need = set()
for r in scored:
    hit = reply_for(r["ts"])
    if not hit:
        partA.append({"row": r, "reply": None})
        continue
    fid, content, fts = hit
    q, a = split_qa(content)
    terms = sorted(rc.claim_terms(a or "", q or ""))
    res = rc.check(a or "", q or "", now=r["ts"], index=idx)
    need |= set(terms)
    partA.append({"row": r, "fid": fid, "fts": fts, "q": q, "a": a, "terms": terms, "res": res})

# earliest fragment per needed term + how many fragments hold it (one pass over the store)
earliest = {}
count = collections.Counter()
n = 0
for fid, content, ts, origin, kind, layer in con.execute(
        "select fragment_id, content, timestamp, origin, kind, layer from memory_fragments order by timestamp"):
    n += 1
    toks = mt.tokens(content or "")
    for t in toks & need:
        count[t] += 1
        if t not in earliest:
            earliest[t] = {"fid": fid, "ts": ts, "origin": origin, "kind": kind, "layer": layer}

for p in partA:
    if not p.get("terms"):
        continue
    p["term_info"] = {}
    for t in p["terms"]:
        fs = idx.first_seen(t)
        e = earliest.get(t)
        p["term_info"][t] = {"first_seen": fs, "found": fs is not None and fs < p["row"]["ts"] - rc.GRACE_S,
                             "fragments": count.get(t, 0), "origin": e and e["origin"], "kind": e and e["kind"]}
json.dump(partA, open(out / "J-5447_partA.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

have = [p for p in partA if p.get("terms") is not None and p.get("a")]
agree = sum(1 for p in have if p["res"]["outcome"] == 1.0)
tot_terms = sum(len(p["terms"]) for p in have)
tot_found = sum(p["res"]["found"] for p in have)
print("A. scored rows %d, reply found %d, replay says 1.0 on %d, 0.0 on %d, unscorable %d" % (
    len(scored), len(have), agree, sum(1 for p in have if p["res"]["outcome"] == 0.0),
    sum(1 for p in have if p["res"]["outcome"] is None)))
print("A. claim terms %d, found %d (%.1f%%); terms per row min/median/max %s" % (
    tot_terms, tot_found, 100.0 * tot_found / max(1, tot_terms),
    (min(len(p["terms"]) for p in have), sorted(len(p["terms"]) for p in have)[len(have) // 2],
     max(len(p["terms"]) for p in have))))
ratio = sorted(p["res"]["found"] / max(1, len(p["terms"])) for p in have)
print("A. lowest found share per row:", [round(x, 2) for x in ratio[:8]])
missing = collections.Counter()
for p in have:
    for t, i in p["term_info"].items():
        if not i["found"]:
            missing[t] += 1
print("A. terms NOT found (term: rows):", missing.most_common(40))
allterms = collections.Counter(t for p in have for t in p["terms"])
print("A. distinct terms %d; most common: %s" % (len(allterms), allterms.most_common(40)))
org = collections.Counter((i["origin"], i["kind"]) for p in have for i in p["term_info"].values() if i["found"])
print("A. earliest holder of found terms (origin, kind):", org.most_common(12))
fr = sorted(i["fragments"] for p in have for i in p["term_info"].values() if i["found"])
print("A. fragments holding a found term: min %d, p10 %d, median %d" % (fr[0], fr[len(fr) // 10], fr[len(fr) // 2]))
# a term whose ONLY earlier life is Du's own writing
print("A. store fragments read:", n)

# ---------- B: every stored Q/A reply since the check went live
t0 = shadow[0]["ts"] - 3600
res_b = collections.Counter()
zero = []
allq = 0
for fid, content, ts, itype in con.execute(
        "select fragment_id, content, timestamp, input_type from memory_fragments where content like 'Q: %' "
        "order by timestamp"):
    q, a = split_qa(content)
    if a is None:
        continue
    allq += 1
    res = rc.check(a, q, now=ts, index=idx)
    key = ("since_live" if ts >= t0 else "before_live", res["outcome"] if res["outcome"] is not None else res["reason"])
    res_b[key] += 1
    if res["outcome"] == 0.0:
        terms = sorted(rc.claim_terms(a, q))
        zero.append({"fid": fid, "ts": ts, "input_type": itype, "terms": terms,
                     "found": [t for t in terms if idx.first_seen(t) is not None and idx.first_seen(t) < ts - rc.GRACE_S],
                     "q": q, "a": a})
json.dump(zero, open(out / "J-5447_partB_zero.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("B. stored Q/A replies %d; outcome counts: %s" % (allq, sorted(res_b.items(), key=str)))
for z in zero[:12]:
    print("B. ZERO", z["fid"][:8], int(z["ts"]), z["input_type"], "terms", z["terms"], "found", z["found"])

# ---------- C: are ordinary words in the index?
random.seed(5447)
words = set()
for p in have:
    words |= mt.tokens(p["a"])
words = sorted(words)
inidx = sum(1 for w in words if idx.first_seen(w) is not None)
print("C. distinct word tokens in the 91 replies %d, in the index %d (%.2f%%); index terms %d" % (
    len(words), inidx, 100.0 * inidx / max(1, len(words)), len(idx.first)))

# ---------- D: synthetic replies (does the code path to 0.0 work at all)
now = scored[-1]["ts"]
for label, text in [
    ("two invented names", "I remember that Zorvathiel told me about Quexlibrand in the garden."),
    ("one invented, one real", "I remember that Zorvathiel told me about Travis in the garden."),
    ("real wrong claim", "I remember that Travis told me that Aristotle wrote the Odyssey in Paris."),
]:
    print("D.", label, "->", rc.check(text, "", now=now, index=idx))
