"""Dev/held split of s2_candidates.jsonl by source thought (ts), BEFORE labelling; equal sentences stay on one side.
Also writes blind reading sheets (no hand_hint/source) to the folder given as argv[1]."""
import json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
rows = [json.loads(l) for l in open(HERE / "s2_candidates.jsonl", encoding="utf-8")]
s1 = {json.loads(l)["text"] for l in open(HERE / "sample.jsonl", encoding="utf-8")}
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        x = par[x]
    return x
for r in rows:
    par[find(("s", r["sentence"]))] = find(("t", r["ts"]))
groups = {}
for r in rows:
    groups.setdefault(find(("t", r["ts"])), []).append(r)
gs = list(groups.values())
random.Random(1218).shuffle(gs)
split, n = {}, {"dev": 0, "held": 0}
gs.sort(key=lambda g: not any(r["sentence"] in s1 for r in g))       # anything S1 already saw goes to dev first
for g in gs:
    side = "dev" if any(r["sentence"] in s1 for r in g) or n["dev"] <= n["held"] else "held"
    n[side] += len(g)
    for r in g:
        split[r["id"]] = side
(HERE / "s2_split.json").write_text(json.dumps(split), encoding="utf-8")
print(n)
if len(sys.argv) > 1:
    for side in ("held", "dev"):
        xs = [r for r in rows if split[r["id"]] == side]
        for k in range(0, len(xs), 100):
            with open(Path(sys.argv[1]) / f"{side}_{k // 100}.txt", "w", encoding="utf-8") as f:
                for r in xs[k:k + 100]:
                    ctx = r["context"][-1] if r["context"] else ""
                    f.write(f"{r['id']} [{r['location']}] ({ctx})\n  >> {r['sentence']}\n")
