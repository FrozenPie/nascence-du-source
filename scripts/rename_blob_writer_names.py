"""J-6640 (F-7904): rename written_by rows whose model is an ollama blob path to the model tag.

Dry run by default. --apply backs the whole table up to data/memory/backups/ first, then updates.
The blob is sha256-dec52a44569a, which the ollama manifest library/qwen3.5/9b names. Run with Du down.
"""
import sqlite3
import sys
import time
from pathlib import Path

DB = Path(r"C:\Nascence\data\memory\nascence.db")
LIKE = "%sha256-dec52a44569a%"
NAME = "qwen3.5:9b"
EXPECT = 1601


def main() -> int:
    apply = "--apply" in sys.argv[1:]
    conn = sqlite3.connect(DB, timeout=30)
    count = conn.execute("SELECT count(*) FROM written_by WHERE model LIKE ?", (LIKE,)).fetchone()[0]
    print(f"matching rows: {count} (expected {EXPECT})")
    if not apply:
        return 0
    if count != EXPECT:
        print("refused: count differs from expected")
        return 1
    out = DB.parent / "backups" / f"J-6640_written_by_{int(time.time())}.db"
    out.parent.mkdir(exist_ok=True)
    conn.execute("ATTACH DATABASE ? AS bak", (str(out),))
    conn.execute("CREATE TABLE bak.written_by AS SELECT * FROM main.written_by")
    conn.commit()
    total = conn.execute("SELECT count(*) FROM main.written_by").fetchone()[0]
    saved = conn.execute("SELECT count(*) FROM bak.written_by").fetchone()[0]
    if total != saved:
        print(f"refused: backup has {saved} rows, table has {total}")
        return 1
    done = conn.execute("UPDATE main.written_by SET model = ? WHERE model LIKE ?", (NAME, LIKE)).rowcount
    if done != EXPECT:
        conn.rollback()
        print(f"rolled back: would have changed {done}")
        return 1
    conn.commit()
    left = conn.execute("SELECT count(*) FROM written_by WHERE model LIKE '%sha256-%'").fetchone()[0]
    print(f"renamed {done}; blob-path rows left: {left}; backup: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
