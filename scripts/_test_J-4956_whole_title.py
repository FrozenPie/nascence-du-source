"""J-4956: grounded_learning keeps the whole book title in the stored [Understanding - from '<title>'] tag and in the
prompt line, taking it from the reading fragment when the study note carries only the 50-char cut. Readers
(essay_lesson._tag_is_this_book) are prefix-aware, so a whole-title tag still matches."""
import sys, pathlib, inspect
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import core
assert "wt_J-4955" in core.__file__, core.__file__
from core import grounded_learning as gl, essay_lesson as el
FULL = "Bird Neighbors An Introductory Acquaintance with One Hundred and Fifty Birds Commonly Found"
rows = [
    {"origin": "study", "timestamp": 100.0, "content": f"[My study note: 'N' \u00b7 on '{FULL[:50]}' \u00b7 subject: S] x"},
    {"origin": "reading", "timestamp": 101.0, "content": f"[From '{FULL}'] text"},
]
g, _, _ = gl._group_new(rows, {"books": {}, "last_ts": 0.0}, 102.0)
assert len(g) == 1 and next(iter(g.values()))["book"] == FULL, g
src = inspect.getsource(gl)
assert "_smart_cut(book" not in src
assert el._tag_is_this_book(FULL[:50], FULL) and el._tag_is_this_book(FULL, FULL[:50])
print("OK")
