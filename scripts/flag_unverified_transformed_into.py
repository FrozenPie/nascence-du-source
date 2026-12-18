"""J-4219 / D-0817: flag (never delete) essay `transformed_into` edges whose source fragment is not the essay's own book.

Ruling D-0817 (travis, 2026-11-17): flag the foreign-tag and untagged edges as unverified; delete nothing.
The census this is built from (F-4600, J-3618) classified each fragment->fragment transformed_into edge whose source
fragment is an origin='essay' fragment, using essay_lesson._tag_is_this_book(essay title, world_consolidation._tag_of(
source content)):  own (kept, not flagged) / foreign (flagged) / untagged (flagged).  file: ids (dst_id 'file:...') are
not testable by tag and are NOT flagged.

Additive: a side table memory_edge_flags (edge_id PRIMARY KEY); memory_edges is never updated or deleted from. The
flag is data only: no reader consults it yet (see the job's follow-up), so this changes no live behaviour.

Default is a read-only dry run.  --apply writes the table (idempotent: INSERT OR IGNORE).  --db PATH targets a copy.
Without --db the live DB is used and --apply calls allow_live_writes() (the D-0353 fence's explicit opt-in); only run
that with Du down.
"""
from __future__ import annotations

import argparse
import collections
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")

from core.essay_lesson import _tag_is_this_book          # noqa: E402  (import core before anything lab-ish)
from core.world_consolidation import _tag_of             # noqa: E402

FLAG_UNVERIFIED = "unverified_foreign"
FLAG_UNTAGGED = "unverified_untagged"
_DDL = ("CREATE TABLE IF NOT EXISTS memory_edge_flags ("
        "edge_id INTEGER PRIMARY KEY, flag TEXT NOT NULL, reason TEXT, flagged_at REAL, job TEXT)")


def classify(conn) -> tuple[list[tuple[int, str, str]], collections.Counter]:
    """Return ([(edge_id, flag, reason)], counts). Read-only."""
    essays = {r[0]: _tag_of(r[1]) for r in conn.execute(
        "SELECT fragment_id, content FROM memory_fragments WHERE origin='essay'")}
    counts: collections.Counter = collections.Counter()
    out: list[tuple[int, str, str]] = []
    rows = conn.execute("SELECT edge_id, src_id, dst_id FROM memory_edges "
                        "WHERE edge_type='transformed_into' AND src_kind='fragment' AND dst_kind='fragment'").fetchall()
    for eid, src, dst in rows:
        if src not in essays:
            counts["src_not_essay"] += 1
            continue
        if str(dst).startswith("file:"):
            counts["file_id_untestable"] += 1
            continue
        r = conn.execute("SELECT content, origin FROM memory_fragments WHERE fragment_id=?", (dst,)).fetchone()
        if r is None:
            counts["dst_missing"] += 1
            continue
        title = essays[src]
        tag = _tag_of(r[0])
        if not tag:
            counts["untagged"] += 1
            out.append((eid, FLAG_UNTAGGED, f"D-0817: source fragment (origin={r[1]}) carries no book tag"))
        elif _tag_is_this_book(title, tag):
            counts["own"] += 1
        else:
            counts["foreign"] += 1
            out.append((eid, FLAG_UNVERIFIED, f"D-0817: source tagged {tag[:60]!r}, essay is on {title[:60]!r}"))
    return out, counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", help="path to a COPY of nascence.db (default: the live DB)")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--job", default="J-4219")
    a = ap.parse_args()
    live = a.db is None
    path = a.db or str(Path(__file__).resolve().parent.parent / "data" / "memory" / "nascence.db")
    ro = sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True)
    flags, counts = classify(ro)
    ro.close()
    print("db:", path, "(LIVE)" if live else "(copy)")
    print("counts:", dict(counts))
    print("would flag:", len(flags), "by kind", dict(collections.Counter(f[1] for f in flags)))
    if not a.apply:
        print("dry run; nothing written")
        return 0
    if live:
        from core.memory.store import allow_live_writes
        allow_live_writes()
    conn = sqlite3.connect(path, timeout=30)
    conn.execute("PRAGMA busy_timeout=30000")
    conn.execute(_DDL)
    now = time.time()
    n0 = conn.execute("SELECT count(*) FROM memory_edge_flags").fetchone()[0]
    conn.executemany("INSERT OR IGNORE INTO memory_edge_flags (edge_id, flag, reason, flagged_at, job) VALUES (?,?,?,?,?)",
                     [(e, f, r, now, a.job) for e, f, r in flags])
    conn.commit()
    n1 = conn.execute("SELECT count(*) FROM memory_edge_flags").fetchone()[0]
    print(f"applied: flags table {n0} -> {n1}")
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
