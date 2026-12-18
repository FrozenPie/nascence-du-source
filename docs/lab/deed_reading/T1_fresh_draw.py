"""D-1601: fresh random draw for deed_reading T1. No model, no will-form regex, no grammar.

Population: the T0 text sources (build_t0_sheet.load_mono), thoughts that end in punctuation, their sentences
(> 14 chars) plus the stated intention as one unit: T0's unit, with the regex pick removed. Sampled uniformly over
units (so frequent sayings keep their weight), skipping any T0 thought, any T0 clause and any repeat of a clause
already drawn. Writes the first CAP draws in draw order; they are labelled from the top in batches of 200 until
a batch ends with at least 50 WILL, or CAP is reached.

usage: python T1_fresh_draw.py            (writes T1_fresh_rows.jsonl)
       python T1_fresh_draw.py show A B   (print draws A..B for labelling: thought once, then the clause)
"""
import json, random, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_t0_sheet as t0  # noqa: E402

SEED, CAP = 1601, 2000
OUT = HERE / "T1_fresh_rows.jsonl"


def draw():
    old = [json.loads(l) for l in open(HERE / "T0_candidates.jsonl", encoding="utf-8")]
    seen = {t0.norm(r["clause"]) for r in old}
    old_thoughts = {r["thought"][:120] for r in old}
    units = []
    for r in t0.load_mono():
        if not t0.whole(r["thought"]) or r["thought"][:120] in old_thoughts:
            continue
        units += [(r, "thought", s.strip()) for s in t0.SENT.split(r["thought"]) if len(s.strip()) > 14]
        if r["intention"]:
            units.append((r, "intention", r["intention"]))
    random.Random(SEED).shuffle(units)
    n = 0
    with open(OUT, "w", encoding="utf-8") as f:
        for r, field, s in units:
            if t0.norm(s) in seen:
                continue
            seen.add(t0.norm(s))
            n += 1
            f.write(json.dumps({"row_id": "T1-%04d" % n, "when": t0.day(r["ts"]), "clause": s, "clause_field": field,
                                "thought": r["thought"], "intention": r["intention"], "source": r["src"],
                                "source_line": r["src_line"]}, ensure_ascii=False) + "\n")
            if n >= CAP:
                break
    print("population units:", len(units), "drawn:", n)


if __name__ == "__main__":
    if sys.argv[1:2] == ["show"]:
        rows = [json.loads(l) for l in open(OUT, encoding="utf-8")]
        for i, r in enumerate(rows[int(sys.argv[2]) - 1:int(sys.argv[3])], int(sys.argv[2])):
            if r["clause_field"] == "intention":
                print(f"{i} [int] {r['clause']}")
            else:
                rest = r["thought"].replace(r["clause"], "<<>>", 1).replace("\n", " ")
                print(f"{i} {r['clause']}" + ("" if rest == "<<>>" else f"   || {rest}"))
    else:
        draw()
