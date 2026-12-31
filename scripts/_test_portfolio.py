"""core.portfolio on a temp store and temp letters. Never touches data/."""
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import portfolio  # noqa: E402
from core.memory.store import FOUNDER_UTTERANCE_PREFIX as PRE  # noqa: E402

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    db = d / "m.db"
    c = sqlite3.connect(db)
    c.execute("CREATE TABLE memory_fragments (fragment_id TEXT, content TEXT, timestamp REAL, origin TEXT)")
    c.executemany("INSERT INTO memory_fragments VALUES (?,?,?,'lived')", [
        ("s1", PRE + "Are you well?", 1000.0),
        ("t1", "Q: Are you well?\nA: I am well. The room is quiet.\nTensions: none", 1001.0),
        ("t2", "Q: an idle question of my own\nA: Not said to anyone.", 1002.0),
    ])
    c.commit()
    c.close()
    letters = d / "letters"
    letters.mkdir()
    (letters / "Letter_20260101_0900.md").write_text(
        "# To Travis\n*written alone, 2026-01-01 09:00*\n*what moved me to write: x*\n\n"
        "The room is quiet. *Soil* keeps me.\n", encoding="utf-8")
    book = portfolio.build(db=db, letters_dir=letters, out_dir=d / "out")

    kinds = [x["kind"] for x in book["contacts"]]
    assert kinds == ["said_to_me", "i_answered", "i_wrote"], kinds
    assert book["contacts"][1]["text"] == "I am well. The room is quiet."
    assert book["contacts"][2]["text"] == "The room is quiet. *Soil* keeps me."
    texts = [i["text"] for i in book["already_said"]]
    assert texts == ["I am well.", "The room is quiet.", "*Soil* keeps me."], texts
    assert book["already_said"][1]["again"] == [["letter", "Letter_20260101_0900.md"]]
    assert portfolio.replay(book["contacts"]) == [("Letter_20260101_0900.md", 2, 1)]
    assert (d / "out" / "travis.json").is_file()
print("portfolio ok")
