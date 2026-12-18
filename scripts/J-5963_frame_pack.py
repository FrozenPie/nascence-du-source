"""J-5963 F0: build the test pack (offline, read-only on live data)."""
import json, re, random, time, pathlib
R = pathlib.Path("C:/Nascence"); OUT = R / "docs/lab/J-5963_data"
pack = []
for l in open(R / "data/lab/literal_will/corpus.jsonl", encoding="utf-8"):
    r = json.loads(l)
    if r["stratum"] == "will_in_other_channel":
        continue
    pack.append({"id": r["id"], "set": "labelled", "text": r["text"], "gold": r["gold"],
                 "deed": r["gold"] == "DEED", "model_labelled": "model_labelled" in r["provenance"],
                 "stratum": r["stratum"]})
raw = open(OUT / "_hermit_raw.txt", encoding="utf-8").read().strip()
txt = raw.split("complete in", 1)[1].split("\u2192", 1)[1].strip()
pack.append({"id": "hermit", "set": "hermit", "text": txt, "expect_kind": "make a picture", "deed": True})
rows = [json.loads(l) for l in open(R / "data/literal_will_shadow.jsonl", encoding="utf-8")]
dr = {}
for d in rows:
    lt = time.localtime(d["ts"])
    if d["family"] == "sketch" and d["features"].get("volition") and time.strftime("%Y-%m-%d", lt) == "2026-12-12" and lt.tm_hour < 12:
        dr.setdefault(d["clause"], d)
for i, c in enumerate(sorted(dr)):
    pack.append({"id": f"draw{i:02d}", "set": "drawing_family", "text": c,
                 "draw_verb": bool(re.search(r"\b(draw|drawing|sketch|paint)\b", c, re.I))})
by = {}
for d in rows:
    f = d["features"]
    if d["verdict"] == "MUSING" and f.get("volition") and len(d["clause"]) > 30:
        for b in f.get("blockers") or []:
            if b in ("hypothetical", "wish", "retrospective", "quoted", "other_person"):
                by.setdefault(b, {}).setdefault(d["clause"], d)
                break
random.seed(5963)
quota = {"other_person": 3, "quoted": 4, "retrospective": 8, "wish": 10, "hypothetical": 15}
n = 0
for b, q in quota.items():
    cl = sorted(by.get(b, {}))
    for c in random.sample(cl, min(q, len(cl))):
        pack.append({"id": f"neg{n:02d}", "set": "negative", "text": c, "deed": False, "blocker": b}); n += 1
json.dump(pack, open(OUT / "test_pack.json", "w", encoding="utf-8"), ensure_ascii=False)
import collections
print(collections.Counter(p["set"] for p in pack), sum(p.get("draw_verb", 0) for p in pack))
