"""READ-ONLY measurement (J-4742): change rate of the five DuX1 source stores, from timestamps already in them.

Stores: data/world_substrate.json, memory_fragments + memory_edges (data/memory/nascence.db),
data/geometry_tuples.jsonl, data/moments.jsonl. Opens SQLite with mode=ro only, streams the .jsonl files line by
line, imports nothing from core/. Writes only the --out JSON (scratch). Can run with Du down.

usage: python scripts/measure_dux1_source_change_rate.py --out <scratch.json> [--days 30]
"""
import argparse
import datetime as dt
import gzip
import hashlib
import json
import re
import sqlite3
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB = DATA / "memory" / "nascence.db"
DB_BAK = DATA / "backups" / "nascence_20261102_131636.db"
TS_RE = re.compile(rb'"ts":\s*([0-9]+(?:\.[0-9]+)?)')


def day(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d")


def med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def window_stats(per_day_rows, per_day_bytes, hours_active, since_day):
    days = sorted(d for d in per_day_rows if d >= since_day)
    rows = [per_day_rows[d] for d in days]
    by = [per_day_bytes.get(d, 0) for d in days]
    hrs = sum(len(hours_active[d]) for d in days)
    return {
        "days_with_rows": len(days), "rows": sum(rows), "bytes": sum(by),
        "rows_per_active_day_median": med(rows), "rows_per_active_day_max": max(rows) if rows else None,
        "MB_per_active_day_median": round(med(by) / 1e6, 2) if by else None,
        "MB_per_active_day_max": round(max(by) / 1e6, 2) if by else None,
        "active_hours": hrs,
        "rows_per_active_hour": round(sum(rows) / hrs, 1) if hrs else None,
        "KB_per_active_hour": round(sum(by) / hrs / 1e3, 1) if hrs else None,
    }


def scan_jsonl(path, since_day):
    rows = defaultdict(int)
    byts = defaultdict(int)
    hours = defaultdict(set)
    n = bad = out_of_order = 0
    first = last = None
    prev = 0.0
    with open(path, "rb") as f:
        for line in f:
            n += 1
            m = TS_RE.search(line[:400])
            if not m:
                bad += 1
                continue
            ts = float(m.group(1))
            if ts < prev - 1.0:
                out_of_order += 1
            prev = max(prev, ts)
            first = ts if first is None else min(first, ts)
            last = ts if last is None else max(last, ts)
            d = day(ts)
            rows[d] += 1
            byts[d] += len(line)
            hours[d].add(int(ts // 3600))
    st = path.stat()
    return {
        "size": st.st_size, "mtime": st.st_mtime, "rows": n, "rows_without_leading_ts": bad,
        "rows_older_than_a_previous_row": out_of_order,
        "first_ts": first, "last_ts": last, "days_with_rows_all_time": len(rows),
        "bytes_per_row_mean": round(st.st_size / n) if n else None,
        "window": window_stats(rows, byts, hours, since_day),
        "last_7_days_rows": {d: rows[d] for d in sorted(rows)[-7:]},
    }, hours


def prefix_check_gz(live, gz):
    """Is the dated .gz backup a byte prefix of the live file? (append-only evidence)"""
    h1, h2, n = hashlib.sha256(), hashlib.sha256(), 0
    with gzip.open(gz, "rb") as g, open(live, "rb") as f:
        while True:
            b = g.read(1 << 22)
            if not b:
                break
            a = f.read(len(b))
            h1.update(a)
            h2.update(b)
            n += len(b)
    return {"backup": gz.name, "backup_bytes": n, "live_prefix_identical": h1.digest() == h2.digest()}


def prefix_check_plain(live, bak):
    n = bak.stat().st_size
    h1, h2 = hashlib.sha256(), hashlib.sha256()
    with open(live, "rb") as f, open(bak, "rb") as g:
        left = n
        while left > 0:
            a = f.read(min(1 << 22, left))
            b = g.read(min(1 << 22, left))
            if not b:
                break
            h1.update(a)
            h2.update(b)
            left -= len(b)
    return {"backup": bak.name, "backup_bytes": n, "live_prefix_identical": h1.digest() == h2.digest()}


def ro(p):
    return sqlite3.connect(f"file:{Path(p).as_posix()}?mode=ro", uri=True)


def db_part(since_ts, active_hours_by_day, since_day):
    out = {}
    c = ro(DB)
    st = DB.stat()
    out["db_size"] = st.st_size
    out["db_mtime"] = st.st_mtime
    # memory_fragments: index-only on idx_timestamp
    fr = defaultdict(int)
    hrs = defaultdict(set)
    for (ts,) in c.execute("SELECT timestamp FROM memory_fragments INDEXED BY idx_timestamp WHERE timestamp > ?",
                           (since_ts,)):
        fr[day(ts)] += 1
        hrs[day(ts)].add(int(ts // 3600))
    total = c.execute("SELECT COUNT(*) FROM memory_fragments INDEXED BY idx_timestamp").fetchone()[0]
    days = sorted(fr)
    vals = [fr[d] for d in days]
    moment_hours = sum(len(active_hours_by_day.get(d, ())) for d in days)
    out["memory_fragments"] = {
        "rows_total": total, "rows_in_window": sum(vals), "days_with_rows": len(days),
        "rows_per_active_day_median": med(vals), "rows_per_active_day_max": max(vals) if vals else None,
        "rows_per_du_active_hour": round(sum(vals) / moment_hours, 1) if moment_hours else None,
        "last_7_days_rows": {d: fr[d] for d in days[-7:]},
    }
    pc = c.execute("SELECT COUNT(*), MAX(seq) FROM memory_pool_changes").fetchone()
    out["memory_pool_changes_live"] = {"rows": pc[0], "max_seq": pc[1]}
    # memory_edges: small rows, one pass
    ed = defaultdict(int)
    etot = enull = 0
    for (cr,) in c.execute("SELECT created FROM memory_edges"):
        etot += 1
        if cr is None:
            enull += 1
        elif cr > since_ts:
            ed[day(cr)] += 1
    edays = sorted(ed)
    evals = [ed[d] for d in edays]
    emh = sum(len(active_hours_by_day.get(d, ())) for d in edays)
    out["memory_edges"] = {
        "rows_total": etot, "rows_created_null": enull, "rows_in_window": sum(evals), "days_with_rows": len(edays),
        "rows_per_active_day_median": med(evals), "rows_per_active_day_max": max(evals) if evals else None,
        "rows_per_du_active_hour": round(sum(evals) / emh, 1) if emh else None,
        "last_7_days_rows": {d: ed[d] for d in edays[-7:]},
    }
    c.close()

    # in-place change since the dated backup (2026-11-02): seq delta minus inserts = updates + deletes of pool columns
    if DB_BAK.exists():
        b = ro(DB_BAK)
        bak_ts = b.execute("SELECT MAX(timestamp) FROM memory_fragments INDEXED BY idx_timestamp").fetchone()[0]
        bak_n = b.execute("SELECT COUNT(*) FROM memory_fragments INDEXED BY idx_timestamp").fetchone()[0]
        cmp_ = {"backup": DB_BAK.name, "backup_newest_fragment_ts": bak_ts, "backup_fragments": bak_n}
        try:
            cmp_["backup_pool_max_seq"] = b.execute("SELECT MAX(seq) FROM memory_pool_changes").fetchone()[0]
        except sqlite3.Error as e:
            cmp_["backup_pool_max_seq"] = None
            cmp_["pool_note"] = str(e)
        try:
            bak_e = b.execute("SELECT COUNT(*), MAX(edge_id) FROM memory_edges").fetchone()
            cmp_["backup_edges"] = bak_e[0]
        except sqlite3.Error as e:
            bak_e = None
            cmp_["edges_note"] = str(e)
        b.close()
        c = ro(DB)
        c.execute("ATTACH DATABASE ? AS bak", (f"file:{DB_BAK.as_posix()}?mode=ro",))
        cmp_["live_fragments_newer_than_backup"] = c.execute(
            "SELECT COUNT(*) FROM memory_fragments INDEXED BY idx_timestamp WHERE timestamp > ?", (bak_ts,)).fetchone()[0]
        cmp_["live_fragments_at_or_before_backup_ts"] = total - cmp_["live_fragments_newer_than_backup"]
        cmp_["fragments_gone_since_backup"] = bak_n - cmp_["live_fragments_at_or_before_backup_ts"]
        if cmp_.get("backup_pool_max_seq") is not None:
            d = out["memory_pool_changes_live"]["max_seq"] - cmp_["backup_pool_max_seq"]
            cmp_["pool_seq_delta"] = d
            cmp_["pool_updates_plus_deletes"] = d - cmp_["live_fragments_newer_than_backup"]
        if bak_e:
            q = c.execute(
                "SELECT SUM(l.edge_id IS NULL), "
                "SUM(l.edge_id IS NOT NULL AND (l.weight IS NOT b.weight OR l.provenance IS NOT b.provenance "
                "OR l.src_id IS NOT b.src_id OR l.dst_id IS NOT b.dst_id OR l.edge_type IS NOT b.edge_type)) "
                "FROM bak.memory_edges b LEFT JOIN main.memory_edges l ON l.edge_id = b.edge_id").fetchone()
            cmp_["edges_deleted_since_backup"] = q[0]
            cmp_["edges_changed_since_backup"] = q[1]
        c.close()
        cmp_["days_between"] = round((time.time() - bak_ts) / 86400, 1)
        out["vs_backup_20261102"] = cmp_
    return out


def substrate_part(since_ts):
    p = DATA / "world_substrate.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    st = p.stat()
    obs = defaultdict(int)
    n_obs = n_inf = n_hist = 0
    ts_keys = defaultdict(int)
    newest_obj = 0
    for o in d.values():
        if not isinstance(o, dict):
            continue
        for fld in ("observations", "inferences", "causal_history"):
            items = o.get(fld) or []
            if isinstance(items, dict):
                items = list(items.values())
            for it in items:
                if fld == "observations":
                    n_obs += 1
                elif fld == "inferences":
                    n_inf += 1
                else:
                    n_hist += 1
                if isinstance(it, dict):
                    for k in ("ts", "timestamp", "time", "observed_at"):
                        v = it.get(k)
                        if isinstance(v, (int, float)) and v > 1.6e9:
                            ts_keys[fld + "." + k] += 1
                            if fld == "observations" and v > since_ts:
                                obs[day(v)] += 1
                            break
    days = sorted(obs)
    vals = [obs[x] for x in days]
    hist = []
    for b in sorted(DATA.glob("world_substrate.pre_*.json")):
        try:
            e = json.loads(b.read_text(encoding="utf-8"))
            hist.append({"file": b.name, "mtime": b.stat().st_mtime, "size": b.stat().st_size, "objects": len(e),
                         "object_ids_missing_from_live": sum(1 for k in e if k not in d)})
        except Exception as ex:
            hist.append({"file": b.name, "error": str(ex)})
    return {
        "size": st.st_size, "mtime": st.st_mtime, "objects": len(d), "observations": n_obs, "inferences": n_inf,
        "causal_history_rows": n_hist, "timestamp_fields_found": dict(ts_keys),
        "observations_in_window": sum(vals), "days_with_observations": len(days),
        "observations_per_active_day_median": med(vals), "observations_per_active_day_max": max(vals) if vals else None,
        "last_7_days_observations": {x: obs[x] for x in days[-7:]},
        "dated_copies": hist,
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--skip-prefix", action="store_true")
    a = ap.parse_args()
    now = time.time()
    since_ts = now - a.days * 86400
    since_day = day(since_ts)
    res = {"now": now, "window_days": a.days, "since_day_utc": since_day}
    res["moments"], mh = scan_jsonl(DATA / "moments.jsonl", since_day)
    res["geometry_tuples"], _ = scan_jsonl(DATA / "geometry_tuples.jsonl", since_day)
    res["du_active_hours_in_window_by_moments"] = sum(len(v) for d_, v in mh.items() if d_ >= since_day)
    res["db"] = db_part(since_ts, mh, since_day)
    res["world_substrate"] = substrate_part(since_ts)
    if not a.skip_prefix:
        chk = []
        for gz in ("moments_20261122.jsonl.gz", "moments_20261130.jsonl.gz"):
            g = DATA / "backups" / gz
            if g.exists():
                chk.append(prefix_check_gz(DATA / "moments.jsonl", g))
        b = DATA / "geometry_tuples.jsonl.pre_nulfix_20261130.bak"
        if b.exists():
            chk.append(prefix_check_plain(DATA / "geometry_tuples.jsonl", b))
        res["append_only_prefix_checks"] = chk
    Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
