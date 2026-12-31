"""J-6492: backfill the creation_facts rows two raw-insert writers never wrote (F-7718; writers fixed in J-6479).

Owed a row: a memory_fragments row with no creation_facts row that was FIRST written after creation_facts
switched on (the smallest ts in the table), by
  core.activity_memory.record  origin 'action', derived_from[0] is a dict whose first_ts >= switch-on
  core.refinery.refine         origin 'standing_insight', earliest distilled_from link (parent_id = the row) >= switch-on
Not owed: an action row whose first_ts is before switch-on (its timestamp was only rewritten by a recurrence), and
any row from before switch-on.

What is written (a fact not known is left NULL, never guessed):
  kind 'fragment', id, cycle_id NULL, cycle_basis 'backfill', moment_mid NULL, moment_ts NULL, site, thread NULL,
  ts = the row's own first-write time.
INSERT OR IGNORE only, one transaction, no other table and no existing row touched. No model calls.

  python scripts/J-6492_creation_facts_backfill.py count  --db PATH      read-only counts
  python scripts/J-6492_creation_facts_backfill.py backup --db PATH --to DIR   sqlite backup() copy, verified
  python scripts/J-6492_creation_facts_backfill.py apply  --db PATH [--expect N]   write, then verify
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SITE_ACTION = "core.activity_memory.record"
SITE_INSIGHT = "core.refinery.refine"
INSERT = "INSERT OR IGNORE INTO creation_facts VALUES (?,?,?,?,?,?,?,?,?)"
COUNT_TABLES = ("memory_fragments", "creation_facts", "memory_links", "activity_events")


def _ro(path: str) -> sqlite3.Connection:
    return sqlite3.connect("file:" + path.replace("\\", "/") + "?mode=ro", uri=True)


def switch_on_ts(conn) -> float:
    return float(conn.execute("SELECT MIN(ts) FROM creation_facts").fetchone()[0])


def plan(conn) -> dict:
    """Which rows are owed a creation_facts row, and the row each would get. Reads only."""
    t0 = switch_on_ts(conn)
    missing = conn.execute(
        "SELECT f.fragment_id, f.origin, f.timestamp, f.derived_from FROM memory_fragments f "
        "WHERE f.timestamp >= ? AND NOT EXISTS (SELECT 1 FROM creation_facts c WHERE c.kind='fragment' "
        "AND c.id = f.fragment_id)", (t0,)).fetchall()
    since = conn.execute("SELECT COUNT(*) FROM memory_fragments WHERE timestamp >= ?", (t0,)).fetchone()[0]
    out = {"switch_on": t0, "fragments_since": since, "missing": len(missing), "by_origin": {}, "rows": [],
           "action_owed": 0, "action_older_retimed": 0, "action_unreadable": 0, "insight_owed": 0,
           "insight_older": 0, "insight_no_link": 0, "other": 0}
    for fid, origin, ts, derived in missing:
        out["by_origin"][origin] = out["by_origin"].get(origin, 0) + 1
        if origin == "action":
            first = None
            try:
                d = json.loads(derived or "[]")
                if d and isinstance(d[0], dict):
                    first = d[0].get("first_ts")
            except Exception:
                first = None
            if first is None:
                out["action_unreadable"] += 1       # not from activity_memory.record, or no first_ts: left alone
            elif float(first) >= t0:
                out["action_owed"] += 1
                out["rows"].append(("fragment", fid, None, "backfill", None, None, SITE_ACTION, None, float(first)))
            else:
                out["action_older_retimed"] += 1
        elif origin == "standing_insight":
            first = conn.execute("SELECT MIN(created) FROM memory_links WHERE parent_id=? AND "
                                 "link_type='distilled_from'", (fid,)).fetchone()[0]
            if first is None:
                out["insight_no_link"] += 1
            elif float(first) >= t0:
                out["insight_owed"] += 1
                out["rows"].append(("fragment", fid, None, "backfill", None, None, SITE_INSIGHT, None, float(first)))
            else:
                out["insight_older"] += 1
        else:
            out["other"] += 1
    return out


def table_counts(conn) -> dict:
    return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in COUNT_TABLES}


def _print_plan(p: dict) -> None:
    print({k: v for k, v in p.items() if k != "rows"})
    print("to insert:", len(p["rows"]))
    for r in p["rows"][:3] + p["rows"][-2:]:
        print("  sample:", r)


def cmd_count(a) -> int:
    conn = _ro(a.db)
    try:
        print("counts:", table_counts(conn))
        _print_plan(plan(conn))
    finally:
        conn.close()
    return 0


def cmd_backup(a) -> int:
    os.makedirs(a.to, exist_ok=True)
    dest = os.path.join(a.to, os.path.basename(a.db))
    if os.path.exists(dest):
        print("REFUSED: backup already exists:", dest)
        return 2
    src = _ro(a.db)
    dst = sqlite3.connect(dest)
    try:
        src.backup(dst)
        dst.commit()
    finally:
        dst.close()
    chk = _ro(dest)
    try:
        a_counts, b_counts = table_counts(src), table_counts(chk)
        integ = chk.execute("PRAGMA quick_check").fetchone()[0]
    finally:
        chk.close()
        src.close()
    print("backup:", dest, os.path.getsize(dest), "bytes")
    print("source counts:", a_counts)
    print("backup counts:", b_counts)
    print("quick_check:", integ)
    ok = a_counts == b_counts and integ == "ok"
    print("BACKUP OK" if ok else "BACKUP MISMATCH")
    return 0 if ok else 1


def cmd_apply(a) -> int:
    conn = sqlite3.connect(a.db, timeout=30, isolation_level=None)
    try:
        before = table_counts(conn)
        p = plan(conn)
        _print_plan(p)
        n = len(p["rows"])
        if a.expect is not None and n != a.expect:
            print(f"REFUSED: {n} rows to insert, expected {a.expect}. Nothing written.")
            return 2
        conn.execute("BEGIN IMMEDIATE")
        try:
            changes0 = conn.total_changes
            conn.executemany(INSERT, p["rows"])
            inserted = conn.total_changes - changes0
            mid = table_counts(conn)
            same = all(mid[t] == before[t] for t in COUNT_TABLES if t != "creation_facts")
            if inserted != n or mid["creation_facts"] != before["creation_facts"] + n or not same:
                conn.execute("ROLLBACK")
                print("ROLLED BACK: counts did not match", inserted, n, before, mid)
                return 1
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
        after = table_counts(conn)
        p2 = plan(conn)
        back = conn.execute("SELECT site, COUNT(*), MIN(ts), MAX(ts) FROM creation_facts WHERE cycle_basis='backfill' "
                            "GROUP BY site").fetchall()
        print("before:", before)
        print("after: ", after)
        print("inserted:", inserted, "| still owed:", len(p2["rows"]), "| still missing since switch-on:",
              p2["missing"], "(older re-timed action rows:", p2["action_older_retimed"], ")")
        print("backfill rows by site:", back)
        if a.integrity:
            print("integrity_check:", conn.execute("PRAGMA integrity_check").fetchone()[0])
        ok = len(p2["rows"]) == 0 and after["memory_fragments"] == before["memory_fragments"]
        print("APPLY OK" if ok else "APPLY CHECK FAILED")
        return 0 if ok else 1
    finally:
        conn.close()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("count", "backup", "apply"):
        s = sub.add_parser(name)
        s.add_argument("--db", required=True)
        if name == "backup":
            s.add_argument("--to", required=True)
        if name == "apply":
            s.add_argument("--expect", type=int, default=None)
            s.add_argument("--integrity", action="store_true")
    a = ap.parse_args()
    return {"count": cmd_count, "backup": cmd_backup, "apply": cmd_apply}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
