"""J-5566 scoring: founder labels (xlsx) against cue_form_would_block (key csv). Read-only; prints counts.
  python docs/lab/J-6056_score.py [sheet.xlsx] [key.csv]
"""
import collections
import csv
import sys
from pathlib import Path

from openpyxl import load_workbook

sys.stdout.reconfigure(encoding="utf-8")
REV = Path(__file__).resolve().parent.parent / "reviews"
sheet = Path(sys.argv[1]) if len(sys.argv) > 1 else REV / "J-5566_cue_labels_2026-12-12.xlsx"
key = Path(sys.argv[2]) if len(sys.argv) > 2 else REV / "J-5566_cue_key_2026-12-12.csv"
LABELS = ("literal", "metaphorical", "ambiguous")

blk = {r["id"]: r["would_block"] for r in csv.DictReader(open(key, encoding="utf-8"))}
got = {}
for row in load_workbook(sheet, read_only=True)["label"].iter_rows(min_row=2, values_only=True):
    lab = str(row[3] or "").strip().lower()
    if lab in LABELS:
        got[row[0]] = lab
    elif lab:
        print(f"unknown label on {row[0]}: {lab!r}")
print(f"labelled {len(got)} of {len(blk)}")
if not got:
    sys.exit()
tab = collections.Counter((lab, bool(blk[i])) for i, lab in got.items())
for lab in LABELS:
    print(f"{lab:13s} blocked {tab[lab, True]:3d}  passed {tab[lab, False]:3d}")


def share(a, b):
    return f"{a}/{b} = {a / b:.2f}" if b else "none"


tp, fp = tab["metaphorical", True], tab["literal", True]
fn = tab["metaphorical", False]
print("of blocked literal-or-metaphorical cues, metaphorical:", share(tp, tp + fp))
print("of metaphorical cues, blocked:", share(tp, tp + fn))
print("of literal cues, wrongly blocked:", share(fp, fp + tab["literal", False]))
print("of passed literal-or-metaphorical cues, metaphorical:", share(fn, fn + tab["literal", False]))
for reason in ("question", "clause_opener", "metaphor_lex"):
    c = collections.Counter(lab for i, lab in got.items() if reason in blk[i].split("|"))
    print(f"{reason:13s} " + "  ".join(f"{k} {c[k]}" for k in LABELS))
