"""J-5579 rule 2: no invented word in the bank may appear in a store. Opens each db read-only.

Usage: python check_novelty.py path/to/memory.db [more.db ...]
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(paths):
    words = set(json.loads((HERE / "words.json").read_text(encoding="utf-8")))
    lower = {w.lower(): w for w in words}
    found, cells = {}, 0
    for p in paths:
        con = sqlite3.connect(Path(p).resolve().as_uri() + "?mode=ro", uri=True)
        con.text_factory = lambda b: b.decode("utf-8", "replace")
        tables = [r[0] for r in con.execute("select name from sqlite_master where type='table'")]
        for t in tables:
            try:
                for row in con.execute(f'select * from "{t}"'):
                    for v in row:
                        if isinstance(v, str):
                            cells += 1
                            for tok in lower.keys() & set(re.findall(r"[a-z]+", v.lower())):
                                found.setdefault(lower[tok], f"{Path(p).name}:{t}")
            except sqlite3.Error as e:
                print(f"skipped {Path(p).name}:{t}: {e}")
        con.close()
    print(f"{len(words)} words, {cells} text cells, {len(found)} found")
    for w, where in sorted(found.items()):
        print(f"  {w} in {where}")
    if not cells:
        print("nothing was read: wrong or empty database")
    return 1 if found or not cells else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
