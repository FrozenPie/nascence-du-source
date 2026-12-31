"""J-6410 (I-0254): typed recall reads. Read-only. No model calls, no writes to any store.

R1  rows by kind in the store (and cold share, top origins per kind)
R2  kind mix of rows served to prompts vs the store base rate
R3  source data on served rows: source_state, written_by, source_type, grounding
R4  per kind: age at serve, repeat serving, share of the kind ever served

Run from C:/Nascence:  python scripts/_lab_J-6410_typed_recall_reads.py
"""
import json
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

DB = "file:data/memory/nascence.db?mode=ro"
LOGS = {"voice": "data/recall_served_log.jsonl", "recall_prompt": "data/recall_prompt_frags.jsonl"}


def pct(a, b):
    return f"{100.0 * a / b:5.1f}%" if b else "   n/a"


def main():
    db = sqlite3.connect(DB, uri=True)

    # ---- R1
    print("== R1 store by kind")
    base = {}
    total = 0
    for kind, n, cold in db.execute(
        "select kind, count(*), sum(case when cold=1 then 1 else 0 end) from memory_fragments group by kind"
    ):
        base[kind] = n
        total += n
    cold_by = dict(
        (k, c) for k, _, c in db.execute(
            "select kind, count(*), sum(case when cold=1 then 1 else 0 end) from memory_fragments group by kind")
    )
    for k, n in sorted(base.items(), key=lambda x: -x[1]):
        tops = db.execute(
            "select origin, count(*) c from memory_fragments where kind=? group by origin order by c desc limit 4", (k,)
        ).fetchall()
        print(f"  {k:11s} {n:8d} {pct(n, total)}  cold {pct(cold_by[k] or 0, n)}  top origins: "
              + ", ".join(f"{o}={c}" for o, c in tops))
    print(f"  total {total}")

    # ---- serves
    serves = defaultdict(list)  # log -> [(ts, fragment_id, origin)]
    span = {}
    for name, path in LOGS.items():
        n_rows = 0
        first = last = None
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    row = json.loads(line)
                except Exception:
                    continue
                n_rows += 1
                ts = row.get("ts")
                first = ts if first is None else first
                last = ts
                for f in row.get("fragments") or []:
                    serves[name].append((ts, f.get("fragment_id"), f.get("origin")))
        span[name] = (n_rows, first, last)

    ids = {fid for lst in serves.values() for _, fid, _ in lst if fid}
    meta = {}
    ids_l = list(ids)
    for i in range(0, len(ids_l), 900):
        chunk = ids_l[i:i + 900]
        q = ("select fragment_id, kind, origin, timestamp, source_type, grounding, cold, abstraction_level "
             "from memory_fragments where fragment_id in (%s)" % ",".join("?" * len(chunk)))
        for r in db.execute(q, chunk):
            meta[r[0]] = r[1:]

    # ---- R2
    print("\n== R2 kind mix of served rows vs store base rate")
    import datetime as _dt
    for name, lst in serves.items():
        n_rows, first, last = span[name]
        f1 = _dt.datetime.utcfromtimestamp(first).strftime("%Y-%m-%d") if first else "?"
        f2 = _dt.datetime.utcfromtimestamp(last).strftime("%Y-%m-%d") if last else "?"
        c = Counter()
        missing = 0
        for _, fid, _ in lst:
            m = meta.get(fid)
            if m is None:
                missing += 1
            else:
                c[m[0]] += 1
        tot = sum(c.values())
        print(f"  [{name}] {n_rows} prompts {f1}..{f2}, {len(lst)} served rows, {missing} not in store now")
        for k, n in c.most_common():
            b = base.get(k, 0)
            lift = (n / tot) / (b / total) if b and tot else 0
            print(f"    {k:11s} {n:7d} {pct(n, tot)}  store {pct(b, total)}  lift x{lift:.2f}")
        oc = Counter(o for _, _, o in lst)
        print("    top origins served: " + ", ".join(f"{o}={n}" for o, n in oc.most_common(10)))

    # ---- R3
    print("\n== R3 source data on served rows (distinct rows)")
    print("  source_state record kinds:", db.execute(
        "select kind, count(*) from source_state group by kind order by 2 desc limit 8").fetchall())
    print("  written_by record kinds:", db.execute(
        "select kind, count(*) from written_by group by kind order by 2 desc limit 8").fetchall())
    ss = {}
    for i in range(0, len(ids_l), 900):
        chunk = ids_l[i:i + 900]
        ph = ",".join("?" * len(chunk))
        for r in db.execute(f"select id, source_kind, state, confidence from source_state where id in ({ph})", chunk):
            ss[r[0]] = r[1:]
    wb = set()
    for i in range(0, len(ids_l), 900):
        chunk = ids_l[i:i + 900]
        ph = ",".join("?" * len(chunk))
        for r in db.execute(f"select distinct id from written_by where id in ({ph})", chunk):
            wb.add(r[0])
    known = [i for i in ids_l if i in meta]
    n = len(known)
    print(f"  distinct served rows still in store: {n}")
    print(f"  with a source_state record: {sum(1 for i in known if i in ss)} {pct(sum(1 for i in known if i in ss), n)}")
    print(f"  with a written_by record:   {sum(1 for i in known if i in wb)} {pct(sum(1 for i in known if i in wb), n)}")
    print(f"  with source_type set:       {sum(1 for i in known if meta[i][3])} {pct(sum(1 for i in known if meta[i][3]), n)}")
    print("  source_kind:", Counter(v[0] for k, v in ss.items()).most_common(8))
    print("  state:", Counter(v[1] for k, v in ss.items()).most_common(8))
    confs = [v[2] for v in ss.values() if isinstance(v[2], (int, float))]
    if confs:
        print("  confidence values:", Counter(round(x, 2) for x in confs).most_common(8))
    print("  grounding on served rows:", Counter(meta[i][4] for i in known).most_common(8))
    print("  source_type on served rows:", Counter(meta[i][3] for i in known).most_common(8))
    # whole-store coverage, for scale
    tot_ss = db.execute("select count(*) from source_state").fetchone()[0]
    tot_wb = db.execute("select count(distinct id) from written_by").fetchone()[0]
    print(f"  whole store: source_state rows {tot_ss}, written_by distinct ids {tot_wb}, fragments {total}")

    # ---- R4
    print("\n== R4 per kind: age at serve, repeats, share of the kind ever served (both logs pooled)")
    ages = defaultdict(list)
    per_row = defaultdict(Counter)
    for lst in serves.values():
        for ts, fid, _ in lst:
            m = meta.get(fid)
            if m is None:
                continue
            k = m[0]
            per_row[k][fid] += 1
            try:
                born = float(m[2])
                if ts and born:
                    ages[k].append((ts - born) / 86400.0)
            except Exception:
                pass
    for k in sorted(per_row, key=lambda x: -sum(per_row[x].values())):
        cnt = per_row[k]
        tot = sum(cnt.values())
        distinct = len(cnt)
        top = sorted(cnt.values(), reverse=True)
        top10 = sum(top[:max(1, distinct // 10)])
        a = ages.get(k) or [0]
        qs = statistics.quantiles(a, n=4) if len(a) >= 4 else [0, statistics.median(a), 0]
        print(f"  {k:11s} serves {tot:7d}  distinct {distinct:6d} = {pct(distinct, base.get(k, 0))} of kind  "
              f"top-10% rows take {pct(top10, tot)}  age days q1/med/q3 {qs[0]:.1f}/{qs[1]:.1f}/{qs[2]:.1f}")


if __name__ == "__main__":
    main()
