"""READ-ONLY interval sampler (J-4742): how often the five DuX1 source stores change while Du runs.

Run with Du up. SQLite is opened mode=ro, files are only read, nothing from core/ is imported; the only write is one
JSON line per sample to --out. Stop with Ctrl-C; a restart appends and carries on from the last line.

usage: python scripts/sample_dux1_source_changes.py sample [--every 300] [--hours 72] [--out FILE] [--root C:/Nascence]
       python scripts/sample_dux1_source_changes.py report [--out FILE]

`pool_seq` is the AUTOINCREMENT of memory_pool_changes: one per insert, delete, or update of a pool column
(layer, timestamp, origin, cold, temp, chapter_id, embedding, id). Updates of other columns are not counted.
"""
import argparse
import hashlib
import json
import sqlite3
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = "docs/lab/J-4742_data/samples.jsonl"
FILES = {"substrate": "data/world_substrate.json", "tuples": "data/geometry_tuples.jsonl",
         "moments": "data/moments.jsonl"}
EDGE = 65536


def file_state(path, prev):
    """size, mtime, digest and (for .jsonl) row count. A .jsonl is digested at its two ends and its rows are counted
    from where the previous sample stopped; a rewrite that shrank it is counted again from the start."""
    st = path.stat()
    out = {"size": st.st_size, "mtime": st.st_mtime}
    with open(path, "rb") as f:
        if path.suffix != ".jsonl":
            out["digest"] = hashlib.sha256(f.read()).hexdigest()
            return out
        head = f.read(EDGE)
        f.seek(max(0, st.st_size - EDGE))
        out["digest"] = hashlib.sha256(head + f.read(EDGE)).hexdigest()
        start, rows = (prev["size"], prev["rows"]) if prev and prev["size"] <= st.st_size else (0, 0)
        f.seek(start)
        left = st.st_size - start
        while left > 0:
            chunk = f.read(min(left, 1 << 22))
            if not chunk:
                break
            rows += chunk.count(b"\n")
            left -= len(chunk)
    out["rows"] = rows
    return out


def db_state(db):
    c = sqlite3.connect("file:%s?mode=ro" % db.as_posix(), uri=True, timeout=30)
    try:
        one = lambda q: c.execute(q).fetchone()[0]
        c.execute("BEGIN")                                    # one snapshot for all the figures
        return {"pool_seq": one("SELECT COALESCE((SELECT seq FROM sqlite_sequence WHERE name='memory_pool_changes'),0)"),
                "fragments": one("SELECT COUNT(*) FROM memory_fragments"),
                "fragments_max_rowid": one("SELECT COALESCE(MAX(rowid),0) FROM memory_fragments"),
                "edges": one("SELECT COUNT(*) FROM memory_edges"),
                "edges_max_rowid": one("SELECT COALESCE(MAX(rowid),0) FROM memory_edges")}
    finally:
        c.close()


def take(root, prev):
    s = {"ts": time.time()}
    for name, rel in FILES.items():
        try:
            s[name] = file_state(root / rel, (prev or {}).get(name))
        except OSError as e:
            s[name] = None
            s.setdefault("errors", []).append("%s: %s" % (name, e))
    try:
        s["db"] = db_state(root / "data/memory/nascence.db")
    except sqlite3.Error as e:
        s["db"] = None
        s.setdefault("errors", []).append("db: %s" % e)
    return s


def read(out):
    if not out.exists():
        return []
    return [json.loads(l) for l in out.read_text(encoding="utf-8").splitlines() if l.strip()]


def report(samples, max_gap):
    """Changes per hour over consecutive samples no more than `max_gap` seconds apart (longer gaps are downtime)."""
    tot = {"hours": 0.0, "pairs": 0, "substrate_rewrites": 0, "substrate_touches": 0, "tuples_rows": 0,
           "moments_rows": 0, "fragments_inserted": 0, "fragments_deleted": 0, "fragments_updated": 0, "edges_new": 0,
           "edges_removed": 0}
    for a, b in zip(samples, samples[1:]):
        if b["ts"] - a["ts"] > max_gap:
            continue
        tot["hours"] += (b["ts"] - a["ts"]) / 3600
        tot["pairs"] += 1
        if a.get("substrate") and b.get("substrate"):
            tot["substrate_rewrites"] += a["substrate"]["digest"] != b["substrate"]["digest"]
            tot["substrate_touches"] += a["substrate"]["mtime"] != b["substrate"]["mtime"]
        for k in ("tuples", "moments"):
            if a.get(k) and b.get(k):
                tot[k + "_rows"] += max(0, b[k]["rows"] - a[k]["rows"])
        x, y = a.get("db"), b.get("db")
        if x and y:
            ins = max(0, y["fragments_max_rowid"] - x["fragments_max_rowid"])
            gone = max(0, x["fragments"] + ins - y["fragments"])
            tot["fragments_inserted"] += ins
            tot["fragments_deleted"] += gone
            tot["fragments_updated"] += max(0, y["pool_seq"] - x["pool_seq"] - ins - gone)
            new = max(0, y["edges_max_rowid"] - x["edges_max_rowid"])
            tot["edges_new"] += new
            tot["edges_removed"] += max(0, x["edges"] + new - y["edges"])
    h = tot["hours"]
    per = {k + "_per_hour": round(v / h, 2) for k, v in tot.items() if h and k not in ("hours", "pairs")}
    return dict(tot, hours=round(h, 2), **per)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("sample", "report"))
    ap.add_argument("--every", type=float, default=300.0)
    ap.add_argument("--hours", type=float, default=72.0)
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    root = Path(a.root)
    out = Path(a.out) if a.out else root / OUT
    if a.cmd == "report":
        print(json.dumps(report(read(out), 3 * a.every), indent=1))
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    got = read(out)
    prev = got[-1] if got else None
    end = time.time() + a.hours * 3600
    while True:
        prev_ok = {k: v for k, v in (prev or {}).items() if v is not None}
        s = take(root, prev_ok)
        with open(out, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(s) + "\n")
        print(time.strftime("%H:%M:%S"), "pool_seq", (s["db"] or {}).get("pool_seq"), "errors", s.get("errors", []),
              flush=True)
        prev = s
        if time.time() + a.every > end:
            break
        time.sleep(a.every)


if __name__ == "__main__":
    main()
