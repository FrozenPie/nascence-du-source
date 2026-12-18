"""Share of new writes that carry a source, by writer (core/source_record.py). Read-only.

    python scripts/source_coverage.py                 # since the first recorded write
    python scripts/source_coverage.py --since 2026-12-09 --db copy.db

'no row' = a memory written since then with no record at all (a writer that bypasses store_fragment).
"""
from __future__ import annotations

import argparse
import collections
import json
import sqlite3
import sys
import time
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "memory" / "nascence.db"
COLS = ("writes", "recorded", "primary", "not_recorded", "no row", "partial")


def coverage(db: Path, since: float | None = None) -> dict:
    """{"since": ts, "writers": {(item kind, writer): Counter}}; since=None means the first record."""
    c = sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        if not c.execute("SELECT 1 FROM sqlite_master WHERE name='source_state'").fetchone():
            return {"since": None, "writers": {}}
        if since is None:
            since = c.execute("SELECT MIN(ts) FROM source_state").fetchone()[0]
        if since is None:
            return {"since": None, "writers": {}}
        out = collections.defaultdict(collections.Counter)
        rows = []
        # memories: counted from the memory table, so a write with no record is seen (60 s slack for the first one)
        rows += c.execute(
            "SELECT 'fragment', COALESCE(s.writer, '(origin ' || f.origin || ')'), s.state, s.partial FROM memory_fragments f "
            "LEFT JOIN source_state s ON s.kind='fragment' AND s.id=f.fragment_id WHERE f.timestamp >= ?", (since - 60,))
        rows += c.execute("SELECT kind, writer, state, partial FROM source_state WHERE kind<>'fragment' AND ts >= ?",
                          (since,))
        for kind, writer, state, partial in rows:
            row = out[(kind, writer)]
            row["writes"] += 1
            row[state or "no row"] += 1
            row["partial"] += bool(partial)
        return {"since": since, "writers": dict(out)}
    finally:
        c.close()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--since", help="YYYY-MM-DD, local")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    since = time.mktime(time.strptime(a.since, "%Y-%m-%d")) if a.since else None
    rep = coverage(Path(a.db), since)
    if not rep["writers"]:
        print("no source records yet")
        return 0
    print("since", time.strftime("%Y-%m-%d %H:%M", time.localtime(rep["since"])))
    print("item  writer".ljust(64) + "".join(x.rjust(13) for x in COLS) + "  with source")
    total = collections.Counter()
    for (kind, writer), row in sorted(rep["writers"].items(), key=lambda kv: -kv[1]["writes"]):
        total.update(row)
        print(f"{kind}  {writer}".ljust(64) + "".join(str(row[x]).rjust(13) for x in COLS)
              + f"  {row['recorded'] / row['writes']:.0%}")
    print("ALL".ljust(64) + "".join(str(total[x]).rjust(13) for x in COLS)
          + f"  {total['recorded'] / total['writes']:.0%}")
    if a.json:
        Path(a.json).write_text(json.dumps({"since": rep["since"], "writers": {f"{k}:{w}": v for (k, w), v in
                                rep["writers"].items()}}, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
