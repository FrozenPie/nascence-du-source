"""J-4566: run every route and baseline against the frozen answer key. Usage: run_routes.py <volumes copy> <out dir>"""
import hashlib
import json
import os
import sys
import time

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, "C:/Nascence/scripts/dux1")   # the door, imported read-only (no core import anywhere)
import numpy as np                                    # noqa: E402
import routes as R                                    # noqa: E402
import door as D                                      # noqa: E402

VOL, OUT = sys.argv[1], sys.argv[2]
KEY = json.load(open(os.path.join(HERE, "answer_key.json"), encoding="utf-8"))
K = 50
t0 = time.time()
lab = R.Lab(VOL)
load_s = round(time.time() - t0, 2)
door = D.Door(VOL, "lab")
lab_ns = R.Lab(VOL, exclude_by=("script",))   # relational graph WITHOUT converter-built (script) edges
content = {}
with open(os.path.join(VOL, "memory.jsondu"), encoding="utf-8") as f:
    for line in f:
        if '"EXPERIENCE/1"' in line[:300] and line.startswith("{"):
            r = json.loads(line)
            content[r["id"]] = r["body"].get("content", "")

COMBOS = {"combined_t+r+s": (1, 1, 1), "combined_t+s": (1, 0, 1), "combined_r2+t+s": (1, 2, 1), "combined_t+r": (1, 1, 0)}


def chronological(seed, k=K):
    s = lab.ix[seed]
    t = lab.ts[s]
    cand = [n for n in lab.t_nodes if lab.ts[n] < t and lab.is_exp[n]]
    cand.sort(key=lambda n: -lab.ts[n])
    return [(lab.ids[n], 0.0) for n in cand[:k]]


def findword(word):
    a = door.find_word(word, limit=200, depth="id")
    return [(it["id"], 0.0) for it in a.get("items", [])]


def score(returned, key, seed_ts):
    ids = [r for r, _ in returned]
    exp = [i for i in ids if lab.t.get(i) == "EXPERIENCE/1"]
    hits = [i for i in exp if i in key]
    false = [i for i in exp if i not in key]
    in_win = [i for i in false if abs(lab.ts[lab.ix[i]] - seed_ts) <= KEY["window_s"]]
    return {"returned": len(ids), "experiences": len(exp), "other_kinds": len(ids) - len(exp), "hits": len(hits),
            "recall": round(len(hits) / len(key), 3), "false_exp": len(false), "false_in_window": len(in_win),
            "precision_exp": round(len(hits) / len(exp), 3) if exp else None}


results, samples, fw_hits = [], [], {}
for c in KEY["cases"]:
    seed, key, ts = c["hyp"], set(c["key"]), c["ts"]
    runs = {"temporal": lambda: lab.temporal(seed, k=K), "temporal_uncapped": lambda: lab.temporal(seed, k=100000),
            "relational": lambda: lab.relational(seed, k=K), "relational_no_script_edges": lambda: lab_ns.relational(seed, k=K), "semantic_qbe": lambda: lab.semantic(seed, k=K),
            "baseline_chronological": lambda: chronological(seed), "baseline_find_word": lambda: findword(c["word"])}
    for name, w in COMBOS.items():
        runs[name] = (lambda w=w: lab.combined(seed, w=w, k=K))
    for name, fn in runs.items():
        out, lat = R.timed(fn, reps=15 if name.startswith("baseline_find") else 30)
        m = score(out, key, ts)
        m.update(lat)
        if name == "baseline_find_word":
            fw_hits[c["word"]] = {i for i, _ in out}
        else:
            m["_ids"] = [i for i, _ in out]
        m.update({"case": c["word"], "route": name})
        results.append(m)
        if c["word"] in ("dandelion", "rosemary"):
            fe = [i for i, _ in out if lab.t.get(i) == "EXPERIENCE/1" and i not in key][:6]
            samples.append((c["word"], name, [(i, round(lab.ts[lab.ix[i]] - ts), content.get(i, "")[:150]) for i in fe]))
    # find_word restricted to the key window is just the key; report how many of its answers are in the window
    # bridge: seed -> each key thought
    br = []
    for kid in c["key"]:
        b = lab.bridge(seed, kid)
        br.append(None if b is None else {"hops": b["hops"], "types": b["edge_types"], "path": b["path"]})
    reach = [b for b in br if b]
    # coincidence check: the seed's own relational neighbourhood
    s = lab.ix[seed]
    nb1 = lab.A[s].indices
    reach3 = set(int(n) for n in np.nonzero(lab.relational(seed, steps=3, k=10 ** 6) and 1 or [])[0]) if False else set()
    rel_all = lab.relational(seed, steps=3, k=10 ** 6)
    results.append({"case": c["word"], "route": "bridge", "key": len(key), "reachable": len(reach),
                    "paths": [{"to": kid, "path": b} for kid, b in zip(c["key"], br) if b][:3],
                    "relational_reach_3hop": len(rel_all), "relational_reach_experiences": sum(1 for i, _ in rel_all if lab.t[i] == "EXPERIENCE/1"),
                    "seed_degree": int(lab.deg[s]), "seed_neighbour_kinds": sorted({lab.t[lab.ids[n]] for n in nb1})})

for r in results:
    if "_ids" in r:
        kk = set(next(c for c in KEY["cases"] if c["word"] == r["case"])["key"])
        r["hits_missed_by_find_word"] = len([i for i in r.pop("_ids") if i in kk and i not in fw_hits[r["case"]]])
# sparsity of the relation graph around experiences
exp_idx = np.nonzero(lab.is_exp)[0]
typed_deg = {}
for s_, d_, t_ in lab.edges:
    if t_ != "MEMBER_OF":
        typed_deg[s_] = typed_deg.get(s_, 0) + 1
        typed_deg[d_] = typed_deg.get(d_, 0) + 1
mem_deg = np.asarray(lab.A.sum(axis=1)).ravel()
sparsity = {"records": len(lab.ids), "experiences": int(len(exp_idx)), "edges_stored": len(lab.edges),
            "experiences_with_any_edge": int((mem_deg[exp_idx] > 0).sum()),
            "experiences_with_typed_edge": int(sum(1 for n in exp_idx if typed_deg.get(int(n), 0) > 0)),
            "embedded_experiences": len(lab.emb_nodes), "load_s": load_s}
json.dump({"K": K, "sparsity": sparsity, "results": results}, open(os.path.join(OUT, "results.json"), "w"), indent=1)
with open(os.path.join(OUT, "samples.txt"), "w", encoding="utf-8") as f:
    for w, name, rows in samples:
        f.write("== %s / %s (false experiences, dt seconds from seed)\n" % (w, name))
        for i, dt, tx in rows:
            f.write("  %s  dt=%s  %s\n" % (i[:13], dt, tx.replace("\n", " ")))
print(json.dumps(sparsity))
for r in results:
    if r["route"] != "bridge":
        print(r["case"][:9].ljust(10), r["route"].ljust(24), "ret", str(r["returned"]).rjust(4), "hit", str(r["hits"]).rjust(3), "/", str(len(set(next(c for c in KEY["cases"] if c["word"] == r["case"])["key"]))).rjust(2), "rec", r["recall"], "fexp", r["false_exp"], "fwin", r["false_in_window"], "oth", r["other_kinds"], "nofw", r.get("hits_missed_by_find_word"), "p50", r["p50_ms"], "p99", r["p99_ms"])
    else:
        print(r["case"][:9].ljust(10), "bridge", "reach", r["reachable"], "/", r["key"], "relreach3", r["relational_reach_3hop"], "exp", r["relational_reach_experiences"], "deg", r["seed_degree"], r["seed_neighbour_kinds"])
