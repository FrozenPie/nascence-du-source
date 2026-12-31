"""J-4606 step 2c: re-score every route against the model-labelled key. Usage: rescore.py <volumes> <real_recall.json> <pool.json> <out json>
Primary key = label 2 among pooled items. Reports old word-defined key vs new label key per route. temporal/semantic_qbe use K=30 = the pooled depth (so every returned item is labelled); real recall returns its own <=14. combined_t+s was not pooled, so its unlabelled items count as non-relevant (lower bound)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import routes as R
from model_labels import LABELS
VOL, RR, POOL, OUT = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = json.load(open(os.path.join(HERE, "answer_key.json"), encoding="utf-8"))
real = {r["word"]: r for r in json.load(open(RR, encoding="utf-8"))["cases"]}
pool = {p["word"]: p for p in json.load(open(POOL, encoding="utf-8"))["cases"]}
lab = R.Lab(VOL)
rows = []
for c in KEY["cases"]:
    w = c["word"]
    lid = {r["id"]: r["label_id"] for r in pool[w]["rows"]}
    lab2 = {i for i, l in lid.items() if LABELS.get(l, 0) == 2}
    lab12 = {i for i, l in lid.items() if LABELS.get(l, 0) >= 1}
    oldkey = set(c["key"])
    seed = c["hyp"]
    routes = {"real_recall(retrieve,<=14)": ["frag:" + i for i in real[w]["retrieve_50"]["ids"]],
              "temporal": [i for i, _ in lab.temporal(seed, k=30)], "semantic_qbe": [i for i, _ in lab.semantic(seed, k=30)],
              "combined_t+s": [i for i, _ in lab.combined(seed, w=(1, 0, 1), k=30)]}
    routes["word_match(key itself)"] = list(oldkey)
    for name, ids in routes.items():
        ids = [i for i in ids if i in lid or i.startswith("frag:")]
        # only items present in the pool carry a label; ids outside the pool are unlabelled (counted as non-relevant, flagged)
        inpool = [i for i in ids if i in lid]
        rows.append({"case": w, "route": name, "returned": len(ids), "unlabelled": len(ids) - len(inpool),
                     "n_label2": len(lab2), "hits_label2": len([i for i in inpool if i in lab2]),
                     "recall_label2": round(len([i for i in inpool if i in lab2]) / len(lab2), 3) if lab2 else None,
                     "prec_label2": round(len([i for i in inpool if i in lab2]) / len(inpool), 3) if inpool else None,
                     "hits_old_key": len([i for i in ids if i in oldkey]), "n_old_key": len(oldkey),
                     "old_key_in_label2": len(oldkey & lab2), "old_key_label0": len([i for i in oldkey if i in lid and LABELS.get(lid[i], 0) == 0])})
json.dump(rows, open(OUT, "w", encoding="utf-8"), indent=1)
agg = {}
for r in rows:
    a = agg.setdefault(r["route"], [0, 0, 0, 0, 0, 0])
    a[0] += r["hits_label2"]; a[1] += r["n_label2"]; a[2] += r["returned"] - r["unlabelled"]; a[3] += r["hits_old_key"]; a[4] += r["n_old_key"]; a[5] += r["unlabelled"]
for k, a in agg.items():
    print(k.ljust(28), "label2 recall %d/%d=%.2f prec %.2f | old-key recall %d/%d=%.2f | unlabelled returned %d" % (a[0], a[1], a[0] / a[1], a[0] / a[2] if a[2] else 0, a[3], a[4], a[3] / a[4], a[5]))
for r in rows:
    if r["route"] in ("word_match(key itself)",):
        print(r["case"], "old key", r["n_old_key"], "-> label2", r["old_key_in_label2"], "label0", r["old_key_label0"], "| label2 total", r["n_label2"])
