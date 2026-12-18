"""D-1361: does anything use the gists? Read-only counts over the live logs.  python scripts/gist_use_read.py [days]"""
import json
import sqlite3
import sys
import time
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def rows(name: str, since: float):
    p = DATA / name
    if not p.exists():
        return
    with p.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if float(r.get("ts") or 0) >= since:
                yield r


def main(days: float) -> None:
    since = time.time() - days * 86400
    con = sqlite3.connect(f"file:{(DATA / 'memory' / 'nascence.db').as_posix()}?mode=ro", uri=True)
    gists = {r[0]: r[1] or 0 for r in con.execute(
        "SELECT fragment_id, replay_count FROM memory_fragments WHERE origin='gist'")}
    con.close()
    print(f"gists stored: {len(gists)}; ever retrieved (replay_count>0): {sum(1 for v in gists.values() if v)}")
    for name, key in (("recall_served_log.jsonl", "fragments"), ("recall_prompt_frags.jsonl", "fragments"),
                      ("memory_service_shadow.jsonl", "usage")):
        n = with_g = 0
        used = set()
        for r in rows(name, since):
            if key not in r:
                continue
            n += 1
            ids = {x.get("fragment_id") for x in r.get(key) or []} & gists.keys()
            with_g += bool(ids)
            used |= ids
        print(f"{name}, last {days:g} d: {with_g} of {n} rows carried a gist ({len(used)} distinct)")
    d = sum(1 for r in rows("recall_demand_log.jsonl", since) if str(r.get("detail", "")).startswith("[gist"))
    print(f"gist surfaced and its old detail fetched, last {days:g} d: {d}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 7)
