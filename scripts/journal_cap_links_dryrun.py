"""J-6047: count the theme / felt-neighbour links D-0868 would add to the existing week and moon caps.

Opens the database READ-ONLY and writes nothing unless --apply is given with a --db that is a copy (never the
live file). Usage: python scripts/journal_cap_links_dryrun.py [--db PATH] [--apply]
"""
from __future__ import annotations

import argparse
import sqlite3
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import journal_cap_links as jcl  # noqa: E402


def run(db: str, apply: bool = False) -> dict:
    conn = sqlite3.connect(db) if apply else sqlite3.connect(f"file:{Path(db).as_posix()}?mode=ro", uri=True)
    try:
        caps = conn.execute("SELECT fragment_id, origin FROM memory_fragments WHERE origin IN (?,?) "
                            "ORDER BY timestamp", jcl.CAP_ORIGINS).fetchall()
        out = {"caps": len(caps), "added": 0}
        stats = {lt: {"links": 0, "caps_with_none": 0, "weights": [], "targets": set()}
                 for lt in (jcl.GIST_LINK, jcl.GEO_LINK)}
        for cap_id, _origin in caps:
            planned = jcl.plan_links(conn, cap_id)
            for lt, pairs in planned.items():
                s = stats[lt]
                s["links"] += len(pairs)
                s["caps_with_none"] += not pairs
                s["weights"] += [w for _f, w in pairs]
                s["targets"].update(f for f, _w in pairs)
            if apply:
                out["added"] += jcl.write_links(conn, cap_id, planned)
        for lt, s in stats.items():
            w = s.pop("weights")
            s["targets"] = len(s["targets"])
            s["weight_min_median_max"] = [round(x, 3) for x in (min(w), statistics.median(w), max(w))] if w else []
            out[lt] = s
        return out
    finally:
        conn.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    live = Path(r"C:/Nascence/data/memory/nascence.db")
    ap.add_argument("--db", default=str(live))
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    if a.apply and Path(a.db).resolve() == live.resolve():
        sys.exit("--apply is refused on the live database: give --db a copy")
    for k, v in run(a.db, a.apply).items():
        print(k, v)
