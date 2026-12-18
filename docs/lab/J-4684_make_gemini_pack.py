"""J-4684: build ONE blind Gemini pack of the model-label spot-check items Claude could not settle independently.
Run from C:/Nascence: python docs/lab/J-4684_make_gemini_pack.py
Section A: J-3768 tension gold, the 12 items where Gemini and the first Claude reader differ on S (T017..T099).
Section B: J-3772 notice-checker flags, the 9 items where a second Claude read differed from the Gemini read.
No first labels, no Gemini labels, no keys are written into the pack. Reads only label-free fields of the sheets."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
LAB = ROOT / "docs" / "lab"
A = ['T017','T024','T036','T044','T056','T060','T061','T077','T093','T096','T098','T099']
B = [4,10,12,15,16,18,19,22,24]
crit = json.load(open(LAB/"J-3048_data"/"gold_labels.json", encoding="utf-8"))["criteria"]
sheet = (LAB/"J-3048_data"/"blind_sheet.txt").read_text(encoding="utf-8")
blocks = {b.split(" ===")[0]: b for b in re.split(r"=== (?=T\d+)", sheet)[1:]}
t = "# Task: two small blind labelling sets (21 items)\n\n## Part A (12 items, ids T017...)\n\n"
t += f"Each item has a TENSION, a THOUGHT and its member events. Label the THOUGHT with one letter: S, R or U.\n{crit}\n\n"
t += "Answer format, one line per item:  T017: S\n\n"
for k in A:
    t += "=== " + blocks[k].strip() + "\n\n"
sh = (LAB/"J-3130_data"/"travis_sheet.md").read_text(encoding="utf-8")
items = {int(i.split("\n")[0]): i for i in re.split(r"\n## Item ", sh)[1:]}
t += ("## Part B (9 items, ids B1...B9)\n\nEach item is a sentence (the clause) a simulated mind wrote about what it perceives, the one listed value it was checked against, and the full percept lines.\n"
      "Rule: answer yes only if the clause is opposite to or clearly at odds with the listed value (or with the percept lines the clause makes a claim about); loose or approximate wording does not count. "
      "Otherwise answer no. Note: a unit that the listed value does not carry (for example 'meters' on a 0-1 tide level) IS counted as clearly at odds: answer yes for that.\n"
      "Answer format, one line per item:  B1: yes\n\n")
for n, k in enumerate(B, 1):
    it = items[k]
    it = re.sub(r"- \*\*REAL CONTRADICTION.*", "", it)
    it = re.sub(r"- \*\*NOTE.*", "", it)
    it = it.split("\n", 1)[1]
    t += f"### B{n}\n{it.strip()}\n\n"
t += "\nReply with ONLY the answer lines, one per item, no commentary. Judge each item on its own.\n"
(LAB/"J-4684_gemini_pack"/"J-4684_pack.md").write_text(t, encoding="utf-8")
(LAB/"J-4684_gemini_pack"/"_map.json").write_text(json.dumps({"B": {f"B{n}": k for n, k in enumerate(B, 1)}, "A": A}), encoding="utf-8")
print(len(t), "chars")
