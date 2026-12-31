"""J-5001: study-seeded relates_to walk. Read-only against live DB (ro connection patched in)."""
import sys, sqlite3, os
sys.path.insert(0, os.getcwd())
import core
assert os.getcwd().lower() in core.__file__.lower(), core.__file__
import core.memory.store as st
LIVE = r"C:/Nascence/data/memory/nascence.db"
def _ro():
    c = sqlite3.connect("file:" + LIVE + "?mode=ro", uri=True); c.row_factory = sqlite3.Row; return c
st._connect = _ro
from core import essay_lesson as el
conn = _ro()
# unit: regex + matching on synthetic content
m = el._STUDY_HEAD.match("[My study note: 'T' \u00b7 on 'Bird Neighbors An Introductory' \u00b7 subject: x] body here")
assert m and m.group(1) == "T" and m.group(2).startswith("Bird") and m.group(3) == "body here", m and m.groups()
m = el._STUDY_HEAD.match("[My study note: 'Old'] old body")
assert m and m.group(2) is None and m.group(3) == "old body"
ids = el._book_study_fragment_ids(conn, "Bird Neighbors An Introductory Acquaintance with Our Common Birds Hunt")
print("bird study ids", len(ids)); assert ids
w = el._graph_walk_cross_book(ids, el._key("Bird Neighbors An Introductory Acquaintance with Our Common Birds Hunt"))
print("walked", len(w)); assert w, "walk must return cross notes when seeded with study ids"
assert el._graph_walk_cross_book(["file:TAB_x.md"], "k") == []   # the old failure
print("OK")
