"""J-6656 (F-7956): dated-diary and citation prose is not withheld as front matter; contents chunks and endnote
blocks still are. Real chunks from the shelf in _fixtures_J-6656_front_matter.json. No model, no live data.
Run:  python scripts/_test_J-6656_front_matter_exemption.py   (from the tree under test)
"""
import json, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import reading as R

fx = json.loads((ROOT / "scripts" / "_fixtures_J-6656_front_matter.json").read_text(encoding="utf-8"))
assert len(fx["prose"]) == 2 and len(fx["contents"]) == 3
results = []
exempt = R._fm_is_diary_or_citation_prose
for book, off, text in fx["prose"]:
    R._fm_is_diary_or_citation_prose = lambda t: False
    before = R.front_matter_reason(text)
    R._fm_is_diary_or_citation_prose = exempt
    results.append((f"Buller @{off}: withheld without the exemption ({before}), passes with it",
                    before == "numbered_list" and R.front_matter_reason(text) == ""))
for book, off, text in fx["contents"]:
    results.append((f"contents {book[:30]} @{off} still withheld", R.front_matter_reason(text) != ""))
notes = " ".join(f"[{i}] Brain, vol. xi (1888), and the other work of the same author is also good for all of this."
                 for i in range(1, 13))
results.append(("endnote block gets no citation exemption", not exempt(notes)))
for name, ok in results:
    print(("PASS " if ok else "FAIL ") + name)
sys.exit(0 if all(ok for _, ok in results) else 1)
