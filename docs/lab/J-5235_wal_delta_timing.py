"""J-5235 (F-6120): time the pool-delta change-log read and patch against a small vs a large WAL.

Works ONLY on a sqlite backup() copy. The live database is opened read-only (mode=ro) once, to take the copy.
The SQL below is copied from core/memory/store.py (_POOL_SQL_WHERE, _pool_select_sql by_key form,
_pool_apply_delta, _emb_fetch_body) so core is never imported and no live store can be touched.

States timed on the copy:
  A   checkpointed (WAL truncated), writer on the default autocheckpoint
  B1  WAL inflated to ~750 MB with pages of an unrelated scratch table (autocheckpoint off on the copy)
  B2  B1 plus every memory_fragments page rewritten into the WAL (so the pages the delta reads live in the WAL)
Each round: a writer touches K pool rows (fires the real change-log triggers), then a NEW reader connection does
BEGIN, change-log SELECT, by-key re-read, bisect patch of the cached lists, embedding BLOB re-read, ROLLBACK.

Run: python docs/lab/J-5235_wal_delta_timing.py --work <scratch dir> [--rounds 300] [--k 10]
Prints summaries only.
"""
import argparse
import bisect
import json
import os
import random
import sqlite3
import statistics as st
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
LIVE = Path(__file__).resolve().parents[2] / "data" / "memory" / "nascence.db"

POOL_WHERE = ("FROM memory_fragments WHERE cold = 0 AND temp != 'hidden' "
              "AND origin != 'system_note' AND layer != 'dormant' "
              "AND (chapter_id IS NULL OR chapter_id = '')")
POOL_WHERE_BYKEY = ("FROM memory_fragments WHERE +cold = 0 AND temp != 'hidden' "
                    "AND origin != 'system_note' AND layer != 'dormant' "
                    "AND (+chapter_id IS NULL OR +chapter_id = '')")
SEL = ("SELECT rowid, fragment_id, layer, timestamp, origin, "
       "(embedding IS NOT NULL AND length(embedding) > 0) AS has_emb ")
TRIGGER_COLS = {"fragment_id", "layer", "timestamp", "origin", "cold", "temp", "chapter_id", "embedding"}


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * p))]


def summ(xs):
    return f"med {st.median(xs):8.3f}  p90 {pct(xs,.9):8.3f}  p99 {pct(xs,.99):8.3f}  max {max(xs):8.3f}"


def wal_mb(db):
    try:
        return os.path.getsize(str(db) + "-wal") / 1e6
    except OSError:
        return 0.0


def run_state(label, db, writer, rounds, k, rng):
    rd = sqlite3.connect(str(db))
    rd.execute("BEGIN")
    seq = rd.execute("SELECT COALESCE((SELECT seq FROM sqlite_sequence WHERE name='memory_pool_changes'),0)").fetchone()[0]
    t0 = time.perf_counter()
    rows = rd.execute(SEL + POOL_WHERE).fetchall()
    full_ms = (time.perf_counter() - t0) * 1000
    rd.rollback()
    rd.close()
    rows.sort(key=lambda r: r[0])
    rids = [r[0] for r in rows]
    tups = rows
    by_fid = {r[1]: r[0] for r in rows}
    fid_list = [r[1] for r in rows]
    t_conn, t_chg, t_key, t_patch, t_emb, t_total = [], [], [], [], [], []
    for _ in range(rounds):
        pick = rng.sample(fid_list, k)
        writer.execute(f"UPDATE memory_fragments SET temp = temp WHERE fragment_id IN ({','.join('?'*k)})", pick)
        writer.commit()
        a = time.perf_counter()
        conn = sqlite3.connect(str(db))
        cur = conn.cursor()
        cur.execute("BEGIN")
        b = time.perf_counter()
        changes = cur.execute("SELECT seq, fragment_id FROM memory_pool_changes WHERE seq > ? ORDER BY seq", (seq,)).fetchall()
        c = time.perf_counter()
        assert changes and changes[0][0] == seq + 1 and changes[-1][0] - seq == len(changes), "gap in change log"
        fids = list({x[1] for x in changes})
        current = {}
        ph = ",".join("?" * len(fids))
        for r in cur.execute(SEL + POOL_WHERE_BYKEY + f" AND fragment_id IN ({ph})", fids):
            current[r[1]] = r
        d = time.perf_counter()
        for fid in fids:
            old = by_fid.pop(fid, None)
            if old is not None:
                i = bisect.bisect_left(rids, old)
                del rids[i], tups[i]
        for r in sorted(current.values(), key=lambda r: r[0]):
            i = bisect.bisect_left(rids, r[0])
            rids.insert(i, r[0])
            tups.insert(i, r)
            by_fid[r[1]] = r[0]
        e = time.perf_counter()
        n_blob = 0
        for _fid, blob in conn.execute(f"SELECT fragment_id, embedding FROM memory_fragments WHERE fragment_id IN ({ph})", fids):
            n_blob += 1 if blob else 0
        f = time.perf_counter()
        conn.rollback()
        conn.close()
        seq = changes[-1][0]
        t_conn.append((b - a) * 1000)
        t_chg.append((c - b) * 1000)
        t_key.append((d - c) * 1000)
        t_patch.append((e - d) * 1000)
        t_emb.append((f - e) * 1000)
        t_total.append((f - a) * 1000)
    print(f"\n== state {label}: WAL {wal_mb(db):.1f} MB, pool {len(tups)} rows, {rounds} rounds, {k} rows changed per round ==")
    print(f"  full membership SELECT (rebuild/TIDY path), once: {full_ms:.1f} ms")
    print(f"  connect+BEGIN        {summ(t_conn)}")
    print(f"  change-log SELECT    {summ(t_chg)}")
    print(f"  by-key re-read       {summ(t_key)}")
    print(f"  bisect patch         {summ(t_patch)}")
    print(f"  embedding re-read    {summ(t_emb)}")
    print(f"  total per round      {summ(t_total)}   rounds >= 50 ms: {sum(1 for x in t_total if x >= 50)}")
    return {"label": label, "wal_mb": round(wal_mb(db), 1), "full_select_ms": round(full_ms, 1),
            "total_med": round(st.median(t_total), 3), "total_p99": round(pct(t_total, .99), 3),
            "total_max": round(max(t_total), 3), "ge50": sum(1 for x in t_total if x >= 50)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--rounds", type=int, default=300)
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--wal-mb", type=int, default=750)
    a = ap.parse_args()
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    db = work / "J-5235_copy.db"
    assert "data" not in db.parts or "scratchpad" in db.parts, "refusing: copy path looks like the live tree"
    if not db.exists():
        t0 = time.perf_counter()
        src = sqlite3.connect(f"file:{LIVE.as_posix()}?mode=ro", uri=True)
        dst = sqlite3.connect(str(db))
        src.backup(dst)
        dst.close()
        src.close()
        print(f"backup() copy made in {time.perf_counter()-t0:.1f} s -> {db} ({db.stat().st_size/1e6:.0f} MB)")
    rng = random.Random(5235)
    holder = sqlite3.connect(str(db))          # keeps the WAL alive between reader connections
    print("journal_mode:", holder.execute("PRAGMA journal_mode=WAL").fetchone()[0])
    holder.execute("SELECT count(*) FROM sqlite_master").fetchone()
    trig = [r[0] for r in holder.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND name LIKE 'trg_pool_chg%'")]
    print("change-log triggers on the copy:", trig)
    assert len(trig) == 3, "copy lacks the pool change-log triggers"
    cols = [r[1] for r in holder.execute("PRAGMA table_info(memory_fragments)")]
    free_col = next(c for c in cols if c not in TRIGGER_COLS and c in ("content", "keywords", "access_count", "salience"))
    print("non-trigger column used for the B2 page rewrite:", free_col)
    writer = sqlite3.connect(str(db))
    out = []

    writer.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    out.append(run_state("A (checkpointed)", db, writer, a.rounds, a.k, rng))

    writer.execute("PRAGMA wal_autocheckpoint=0")
    writer.execute("CREATE TABLE IF NOT EXISTS j5235_junk (id INTEGER PRIMARY KEY, b BLOB)")
    writer.commit()
    t0 = time.perf_counter()
    while wal_mb(db) < a.wal_mb:
        for _ in range(8):                      # many separate commits, like many small live writes
            writer.execute("INSERT INTO j5235_junk(b) VALUES (randomblob(1048576))")
            writer.commit()
    print(f"\nWAL inflated with unrelated pages to {wal_mb(db):.0f} MB in {time.perf_counter()-t0:.1f} s")
    out.append(run_state("B1 (big WAL, unrelated pages)", db, writer, a.rounds, a.k, rng))

    t0 = time.perf_counter()
    before = wal_mb(db)
    ids = [r[0] for r in writer.execute("SELECT rowid FROM memory_fragments")]
    for i in range(0, len(ids), 2000):          # 2000-row commits: many WAL frames per page over time
        lo, hi = ids[i], ids[min(i + 1999, len(ids) - 1)]
        writer.execute(f"UPDATE memory_fragments SET {free_col} = {free_col} WHERE rowid BETWEEN ? AND ?", (lo, hi))
        writer.commit()
    print(f"\nmemory_fragments pages rewritten into the WAL: +{wal_mb(db)-before:.0f} MB in {time.perf_counter()-t0:.1f} s")
    out.append(run_state("B2 (big WAL holding the table's own pages)", db, writer, a.rounds, a.k, rng))

    t0 = time.perf_counter()
    r = writer.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
    print(f"\ncheckpoint(TRUNCATE) of the {out[-1]['wal_mb']:.0f} MB WAL on the copy: {time.perf_counter()-t0:.1f} s, result {r}")
    out.append(run_state("A2 (checkpointed again)", db, writer, a.rounds, a.k, rng))

    writer.close()
    holder.close()
    (work / "J-5235_wal_out.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("\nsummary json:", work / "J-5235_wal_out.json")


if __name__ == "__main__":
    main()
