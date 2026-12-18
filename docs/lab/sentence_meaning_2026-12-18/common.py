import json
from pathlib import Path
HERE = Path(__file__).resolve().parent

def load():
    rows = [json.loads(l) for l in open(HERE / "sample.jsonl", encoding="utf-8")]
    lab = {}
    for l in open(HERE / "labels.txt", encoding="utf-8"):
        if l.startswith("#") or not l.strip():
            continue
        p = l.split()
        flags = p[4:]
        lab[int(p[0])] = dict(purpose=p[1], act=[] if p[2] == "-" or "n" in flags else p[2].split("|"),
                              thing=p[3], neg="n" in flags, doubt="?" in flags)
    assert len(lab) == len(rows)
    for r in rows:
        r["gold"] = lab[r["id"]]
    return rows

def dump(name, preds):
    with open(HERE / f"pred_{name}.jsonl", "w", encoding="utf-8") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
