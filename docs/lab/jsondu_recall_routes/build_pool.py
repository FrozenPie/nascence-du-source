"""J-4606 step 2a: candidate pool for model labelling. Usage: build_pool.py <volumes> <real_recall.json> <out pool.json>.
Pool per case = key U real retrieve U temporal[:30] U semantic_qbe[:30]. Shuffled with a fixed seed and given opaque
letters so the labeller sees no route/key membership."""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import routes as R
VOL, RR, OUT = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = json.load(open(os.path.join(HERE, "answer_key.json"), encoding="utf-8"))
real = {r["word"]: r for r in json.load(open(RR, encoding="utf-8"))["cases"]}
lab = R.Lab(VOL)
content = {}
with open(os.path.join(VOL, "memory.jsondu"), encoding="utf-8") as f:
    for line in f:
        if '"EXPERIENCE/1"' in line[:300] and line.startswith("{"):
            r = json.loads(line); content[r["id"]] = r["body"].get("content", "")
pool = {"cases": []}
rng = random.Random(4606)
for c in KEY["cases"]:
    seed = c["hyp"]
    members = {}
    def add(i, src):
        members.setdefault(i, set()).add(src)
    for k in c["key"]: add(k, "key")
    for i in real[c["word"]]["retrieve_50"]["ids"]: add("frag:" + i, "real")
    for i, _ in lab.temporal(seed, k=30):
        add(i, "temporal")
    for i, _ in lab.semantic(seed, k=30):
        add(i, "qbe")
    items = [i for i in members if lab.t.get(i) == "EXPERIENCE/1" or i in content or i[5:] in real[c["word"]]["retrieve_50"]["text"]]
    rng.shuffle(items)
    rows = []
    for n, i in enumerate(items):
        txt = content.get(i) or real[c["word"]]["retrieve_50"]["text"].get(i[5:], "")
        rows.append({"label_id": "%s%02d" % (c["word"][:3], n), "id": i, "srcs": sorted(members[i]), "text": txt})
    pool["cases"].append({"word": c["word"], "query": real[c["word"]]["query"], "rows": rows})
json.dump(pool, open(OUT, "w", encoding="utf-8"), indent=1)
print([(p["word"], len(p["rows"])) for p in pool["cases"]])
