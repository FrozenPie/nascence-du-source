"""READ-ONLY measurement (J-4742): in-place change of the DuX1 source stores, from dated snapshots, Du down.

Compares consecutive dated DB backups (data/backups/nascence_<YYYYMMDD_HHMMSS>.db, then the live DB) row by row,
reads the memory_pool_changes AUTOINCREMENT from each, and compares world_substrate.json across the state-ring
copies. SQLite is opened mode=ro (backups also immutable=1), nothing from core/ is imported, the only write is --out.

usage: python scripts/measure_dux1_snapshot_diff.py --out <scratch.json> [--since 20261201]
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import sqlite3
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
POOL_COLS = ("fragment_id", "layer", "timestamp", "origin", "cold", "temp", "chapter_id", "embedding")
NAME_RE = re.compile(r"^nascence_(\d{8}_\d{6})\.db$")
TS_RE = re.compile(rb'"ts":\s*([0-9]+(?:\.[0-9]+)?)')


def stamp(s):
    return dt.datetime.strptime(s, "%Y%m%d_%H%M%S").timestamp()


def cols(con, schema, table):
    return [r[1] for r in con.execute("PRAGMA %s.table_info(%s)" % (schema, table))]


def diff(con, table, key):
    both = [c for c in cols(con, "n", table) if c in cols(con, "o", table) and c != key]
    join = "FROM n.%s n JOIN o.%s o ON o.%s = n.%s" % (table, table, key, key)
    one = lambda q: con.execute(q).fetchone()[0] or 0
    n_new, n_old = (one("SELECT COUNT(*) FROM %s.%s" % (s, table)) for s in ("n", "o"))
    kept = one("SELECT COUNT(*) " + join)
    sums = con.execute("SELECT %s %s" % (",".join('SUM(n."%s" IS NOT o."%s")' % (c, c) for c in both), join)).fetchone()
    per_col = {c: v for c, v in zip(both, sums) if v}
    any_of = lambda cs: " OR ".join('n."%s" IS NOT o."%s"' % (c, c) for c in cs)
    pool = [c for c in both if c in POOL_COLS]
    out = {"old_rows": n_old, "new_rows": n_new, "inserted": n_new - kept, "deleted": n_old - kept,
           "changed_rows": one("SELECT COUNT(*) %s WHERE %s" % (join, any_of(both))), "changed_by_column": per_col}
    if table == "memory_fragments":
        rest = [c for c in both if c not in POOL_COLS]
        out["changed_rows_pool_cols"] = one("SELECT COUNT(*) %s WHERE %s" % (join, any_of(pool)))
        out["changed_rows_no_trigger"] = one("SELECT COUNT(*) %s WHERE (%s) AND NOT (%s)"
                                             % (join, any_of(rest), any_of(pool)))
    return out


def uri(p, live):
    return "file:%s?mode=ro%s" % (p.as_posix(), "" if live else "&immutable=1")


def seq(con, schema):
    r = con.execute("SELECT seq FROM %s.sqlite_sequence WHERE name='memory_pool_changes'" % schema).fetchone()
    return r[0] if r else None


def substrate_ring():
    """Consecutive state-ring copies of world_substrate.json no more than 90 minutes apart."""
    got = []
    for d in sorted((DATA / "_state_ring").iterdir()):
        f = d / "world_substrate.json"
        if f.exists():
            got.append((stamp(d.name), hashlib.sha256(f.read_bytes()).hexdigest()))
    pairs = [(a, b) for a, b in zip(got, got[1:]) if b[0] - a[0] <= 5400]
    return {"copies": len(got), "pairs_le_90min": len(pairs),
            "pairs_changed": sum(a[1] != b[1] for a, b in pairs),
            "hours_covered": round(sum(b[0] - a[0] for a, b in pairs) / 3600, 1),
            "distinct_versions": len({h for _, h in got})}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--since", default="20261201")
    a = ap.parse_args()
    snaps = []
    for p in sorted((DATA / "backups").iterdir()):
        m = NAME_RE.match(p.name)
        if m and m.group(1) >= a.since:
            snaps.append((stamp(m.group(1)), p, False))
    live = DATA / "memory" / "nascence.db"
    snaps.append((live.stat().st_mtime, live, True))
    hours = set()
    with open(DATA / "moments.jsonl", "rb") as f:
        for line in f:
            m = TS_RE.search(line[:400])
            if m and float(m.group(1)) >= snaps[0][0]:
                hours.add(int(float(m.group(1)) // 3600))
    res = {"substrate_ring": substrate_ring(), "intervals": []}
    for (t0, p0, l0), (t1, p1, l1) in zip(snaps, snaps[1:]):
        con = sqlite3.connect("file::memory:", uri=True)
        con.execute("ATTACH DATABASE ? AS o", (uri(p0, l0),))
        con.execute("ATTACH DATABASE ? AS n", (uri(p1, l1),))
        frag = diff(con, "memory_fragments", "fragment_id")
        row = {"from": p0.name, "to": p1.name, "active_hours": sum(t0 <= h * 3600 < t1 for h in hours),
               "pool_seq_delta": seq(con, "n") - seq(con, "o"), "fragments": frag,
               "edges": diff(con, "memory_edges", "edge_id")}
        con.close()
        res["intervals"].append(row)
        print(row["from"][9:24], "h", row["active_hours"], "seq+", row["pool_seq_delta"], "frag ins", frag["inserted"],
              "del", frag["deleted"], "chg", frag["changed_rows"], "pool", frag["changed_rows_pool_cols"],
              "edges ins", row["edges"]["inserted"], "del", row["edges"]["deleted"], "chg",
              row["edges"]["changed_rows"], flush=True)
        Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(res["substrate_ring"])


if __name__ == "__main__":
    main()
