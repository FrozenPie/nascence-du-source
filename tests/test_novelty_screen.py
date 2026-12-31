"""J-4880: synthetic-text test for scripts/novelty_screen.py (temp paths only)."""
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import novelty_screen as ns  # noqa: E402

BOOK = ("The heron stands motionless in the shallow water. Patience is the whole craft of the heron "
        "and the marsh rewards stillness with fish. " * 20)
OTHER = "The tarantula digs a burrow beneath the stones. The tarantula waits. " * 20


def test_screen(tmp_path):
    books, study = tmp_path / "books", tmp_path / "Study"
    books.mkdir(); study.mkdir()
    (books / "Heron_Marsh_Book.txt").write_text(BOOK, encoding="utf-8")
    (books / "Spider_Burrow_Book.txt").write_text(OTHER, encoding="utf-8")
    hdr = "# t\n\n*An essay by x · 2026-11-10 10:00 · on: Heron Marsh Book*\n\n"
    (study / "ESSAY_20261110_1000_a.md").write_text(
        hdr + "The heron stands motionless in the shallow water and patience is the whole craft. " * 3, encoding="utf-8")
    (study / "ESSAY_20261110_1100_b.md").write_text(
        hdr + ("The tarantula digs a burrow beneath the stones where the tarantula waits patiently. "
               "A tarantula burrow is cylindrical. " * 4), encoding="utf-8")
    db = tmp_path / "t.db"
    c = sqlite3.connect(db)
    c.execute("create table memory_fragments(fragment_id text, content text, timestamp real, origin text, kind text)")
    t = time.mktime((2026, 11, 10, 12, 0, 0, 0, 0, -1))
    c.execute("insert into memory_fragments values('s1','the heron stands motionless in shallow water, silence all round',?, 'inner_thought','self')", (t - 300,))
    c.execute("insert into memory_fragments values('g1','heron stands motionless in the shallow water with silence',?, 'gist','self')", (t,))
    c.execute("insert into memory_fragments values('g2','quasar plasma lattice ferrous obelisk cathedral nebulous',?, 'gist','self')", (t + 60,))
    c.commit(); c.close()
    r = ns.run(db, study, books, "2026-11-10", "2026-11-10", contam_min=2)
    gi = {g["id"]: g["cls"] for g in r["_items"]["gists"]}
    assert gi["g1"] == "TRACED" and gi["g2"] == "UNTRACED"
    assert r["gists"]["motifs"]["silence"] == 1
    ei = {e["file"][-4]: e for e in r["_items"]["essays"]}
    assert ei["a"]["cls"] == "TRACED" and ei["a"]["contam_n"] == 0
    assert ei["b"]["contam_flag"] and "tarantula" in ei["b"]["contam_terms"]
