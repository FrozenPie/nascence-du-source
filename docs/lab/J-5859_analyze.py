"""J-5859 copy of J-5715_analyze.py taking the replay file as argv[1]. Original: J-5715: I-share of J-5108_replay.jsonl (arm A = first run, arm C = A else the reask), per line and per group part,
against the 70% gate; non-I texts labelled with the J-5108_classify.kind rules. No model calls."""
import json, re, sys, collections
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
H = Path(__file__).parent / "J-5108_data"
Q = {o["q_id"]: o["q"] for o in json.load(open(H / "../J-4611_data/J-4611_inputs.json", encoding="utf-8"))}
src = open(H / "J-5108_classify.py", encoding="utf-8").read()
ns = {}
exec("import re, collections\n" + "\n".join(l for l in src.splitlines() if l.startswith(("STOP=", "def terms", "I=", "DESC=", "SUGG=")))
     + "\n" + src[src.index("def kind"):src.index("res={")], ns)
kind, I, terms = ns["kind"], ns["I"], ns["terms"]
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
err = [r for r in rows if r["a"]["err"]]
print("rows", len(rows), "errors", len(err))
for arm in "AC":
    line, part, kinds = [], [], collections.Counter()
    for r in rows:
        if r["a"]["err"]: continue
        a = r["a"]
        x = a if arm == "A" or I(a["text"]) or not r.get("reask") or r["reask"].get("err") else r["reask"]
        line.append(I(x["text"])); 
        for p in (x.get("parts") or [x["text"]]):
            part.append(I(p))
            if not I(p): kinds[kind(p, Q[r["q_id"]])] += 1
    print(arm, "per-line I %d/%d = %.1f%%" % (sum(line), len(line), 100*sum(line)/len(line)),
          "| per-part I %d/%d = %.1f%%" % (sum(part), len(part), 100*sum(part)/len(part)), "| non-I kinds", dict(kinds))
