"""One hand-grading batch for a non-Claude reader (founder asked 12-11: 'do them all up as 1').
Parts: A J-4518 spot-check (24 T-items, from J-3048 blind_sheet), B J-4983 (35 settle_overlap rows, seed 4983, blind to gate verdict),
C J-4875 curiosity (20), D J-4584 wisdom (9). Writes docs/reviews/hand_grading_batch_2026-12-11.md and a key file kept apart."""
import json, random, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent.parent
out = []
# Part A
sheet = (R / "docs/lab/J-3048_data/blind_sheet.txt").read_text(encoding="utf-8")
blocks = re.split(r"(?m)^=== (T\d+) ===\n", sheet)
items = {blocks[i]: blocks[i + 1].strip() for i in range(1, len(blocks) - 1, 2)}
ids = json.load(open(R / "docs/lab/J-4518_data/founder_spotcheck_sample.json"))["ids"]
A = ["## PART A: 24 tension items (J-4518)\n", "For each item decide how the THOUGHT relates to the TENSION: **S** = the thought settles it (resolves or answers it), **R** = it only restates it, **U** = unrelated. Answer by id.\n"]
for i in ids: A.append(f"\n### {i}\n\n```\n{items[i]}\n```\n")
# Part B
rows = [json.loads(l) for l in open(R / "data/logs/follow_line_shadow.jsonl", encoding="utf-8") if l.strip()]
settled = {}
for r in rows:
    if r.get("kind") == "settled": settled[(r.get("q_id"), r.get("cycle_id"))] = r
so = [r for r in rows if r.get("kind") == "settle_overlap" and (r.get("q_id"), r.get("cycle_id")) in settled and float(r["ts"]) >= 1795219200]  # since 2026-11-21
rng = random.Random(4983)
pick = rng.sample(so, min(35, len(so)))
B = ["## PART B: 35 question/thought pairs (J-4983)\n", "For each pair decide whether the THOUGHT settles the QUESTION: **yes** = it answers or resolves it, **partly** = it moves toward an answer without finishing, **no** = it does not address it. Answer by id.\n"]
keyB = {}
for n, r in enumerate(pick, 1):
    s = settled[(r["q_id"], r["cycle_id"])]
    iid = f"B{n:02d}"
    keyB[iid] = {"q_id": r["q_id"], "gate_verdict": r["gate_verdict"], "overlap_score": r["overlap_score"], "original_verdict": r["original_verdict"]}
    B.append(f"\n### {iid}\n\nQUESTION: {r['q']}\n\nTHOUGHT: {s.get('thought') or ''}\n")
# Parts C, D
def body(p):
    t = (R / p).read_text(encoding="utf-8")
    return re.sub(r"(?m)^# ", "#### ", t)
C = ["## PART C: 20 curiosity questions (J-4875)\n", body("docs/lab/J-4875_blind_pack/J-4875_curiosity_blind_20.md")]
D = ["## PART D: 9 wisdom items (J-4584)\n", body("docs/lab/J-4584_blind_pack/J-4584_wisdom_blind_9.md")]
head = ["# Hand-grading batch, 2026-12-11\n", "Four short tasks in one file. Read each part's instructions, then reply in ONE message with the part letter and the id for every item, e.g. `A T001 S`, `B B07 partly`, and for parts C and D use the labels that part's own instructions give. Decide from the text alone; you are not shown any model's verdict. If an item cannot be judged, write `cant_tell`.\n"]
(R / "docs/reviews/hand_grading_batch_2026-12-11.md").write_text("\n".join(head + A + B + C + D), encoding="utf-8")
json.dump(keyB, open(R / "docs/lab/J-4983_data_keyB.json", "w"))
print("B rows pool", len(so), "picked", len(pick))
