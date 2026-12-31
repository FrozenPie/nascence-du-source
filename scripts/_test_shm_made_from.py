"""Temp-db test for scripts/shm_made_from.py (J-5751). No live store is read or written."""
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shm_made_from as m


def build(root: Path) -> Path:
    (root / "memory").mkdir()
    (root / "books").mkdir()
    (root / "Study").mkdir()
    book = root / "books" / "b.txt"
    book.write_text("x", encoding="utf-8")
    (root / "Study" / "notes").mkdir()
    (root / "Study" / "notes" / "n.md").write_text("x", encoding="utf-8")
    db = root / "memory" / "t.db"
    c = sqlite3.connect(db)
    c.executescript("""
    CREATE TABLE memory_fragments(fragment_id TEXT, origin TEXT, derived_from TEXT, source_id TEXT, source_type TEXT);
    CREATE TABLE shadow_events(event_id TEXT);
    CREATE TABLE memory_links(parent_id TEXT, child_id TEXT, link_type TEXT);
    CREATE TABLE memory_edges(edge_id INTEGER, src_kind TEXT, src_id TEXT, dst_kind TEXT, dst_id TEXT,
                              edge_type TEXT, provenance TEXT);
    CREATE TABLE memory_edge_flags(edge_id INTEGER);
    """)
    f = lambda i, o, d=None, s=None: c.execute("INSERT INTO memory_fragments VALUES (?,?,?,?,NULL)",
                                               (i, o, json.dumps(d) if d is not None else None, s))
    f("read", "reading", s=str(book))
    f("gist", "gist", ["read"])
    f("syn", "subconscious_synthesis", ["sh1", "gone-id"])
    f("act", "action", [{"action_type": "study", "target": "B"}])
    f("essay", "essay", [{"edge_type": "transformed_into", "target_ids": ["read", "act"]}])
    f("scene", "dream")
    f("heard", "peer")
    f("a", "lived", ["b"])
    f("b", "lived", ["a"])
    f("c", "lived", ["c", "read"])
    f("sum", "consolidation")
    c.execute("INSERT INTO shadow_events VALUES ('sh1')")
    c.execute("INSERT INTO memory_links VALUES ('sum','heard','distilled_from')")
    c.executemany("INSERT INTO memory_edges VALUES (?,?,?,?,?,?,'')", [
        (1, "fragment", "essay", "fragment", "file:n.md", "transformed_into"),
        (2, "fragment", "essay", "fragment", "act", "transformed_into"),
        (3, "fragment", "scene", "dream", "dream_1", "part_of"),
        (4, "dream", "dream_1", "fragment", "heard", "dreamt_from"),
    ])
    c.execute("INSERT INTO memory_edge_flags VALUES (2)")
    c.commit()
    c.close()
    return db


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        db = build(Path(td))
        before = db.read_bytes()
        store = m.Store(db)
        report = m.replay(store)
        ends, _ = m.walk_all(store, [("fragment", f) for f in store.frag])
        e = lambda i: ends[("fragment", i)]
        assert e("read") == {"primary"}
        assert e("gist") == {"primary"}
        assert e("syn") == {"not_recorded", "missing"}
        assert e("act") == {"not_recorded"}
        assert e("essay") == {"primary", "not_recorded"}       # read, file:n.md; flagged 'act' skipped
        assert [r for r, _ in store.made_from(("fragment", "essay"))] == [("fragment", "read"), ("file", "n.md")]
        assert e("scene") == {"primary"} and e("sum") == {"primary"}
        assert e("a") == e("b") == {"loop"}
        assert e("c") == {"loop", "primary"}
        assert report["verdict"] == "FAIL" and report["loop_only_walks"] == 2 and report["untyped_refs"] == 0
        assert store.leaf_end(("file", str(Path(td) / "Study" / "n.md"))) == "not_recorded"   # filed away
        assert store.leaf_end(("file", "gone.md")) == "missing"
        assert db.read_bytes() == before
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
