"""J-5890 / F-6879: study notes merge to one item per book in curiosity_flow.since_items (newest kept, whole). Offline: fake store."""
import sqlite3, sys
from contextlib import contextmanager
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import curiosity_flow as cf
from core.memory import store

conn = sqlite3.connect(":memory:"); conn.row_factory = sqlite3.Row
conn.execute("CREATE TABLE memory_fragments (timestamp REAL, origin TEXT, content TEXT)")
def note(ts, title, book, body): conn.execute("INSERT INTO memory_fragments VALUES (?,?,?)", (ts, "study", f"[My study note: '{title}' \u00b7 on '{book}' \u00b7 subject: x] {body}"))
note(1, "A", "Book One", "first note on one"); note(2, "B", "Book One", "newest note on one " + "w " * 800); note(3, "C", "Book Two", "only note on two")
conn.execute("INSERT INTO memory_fragments VALUES (4,'study',\"[My study note: 'A bare note'] no book here\")")
conn.execute("INSERT INTO memory_fragments VALUES (5,'inner_thought','a thought')")
@contextmanager
def fake(): yield conn
store._connect = fake
items = cf.since_items(0, 10)
study = [t for _, k, t in items if k == "A study note I wrote"]
assert len(study) == 3, [t[:40] for t in study]                       # Book One merged to 1, Book Two, and the bookless note
assert any(t.startswith("[My study note: 'B'") and t.endswith("w") for t in study), "newest of the book is kept, whole"
assert not any("'A'" in t[:30] for t in study), "older note on the same book is not offered"
assert any(k == "A thought I had" for _, k, _ in items)
assert cf._BOOK_RE.search("[My study note: 'T' \u00b7 on 'The Ocean World Being a Description of the Sea and' \u00b7 subject: z] x").group(1).startswith("The Ocean World")
print("curiosity since-by-book tests PASS")
