"""Phase 0 measurements: size ratios and door latency. Writes docs/lab/dux1_phase0/measurements.json.

  python scripts/dux1/measure.py [--calls 200]

Latency is taken three ways for every named question and both readers:
  warm          one Door kept open, calls repeated
  cold_conn     a new Door (new SQLite connection, new file handles) for every call, same process
  cold_process  a new Python process for every call; the time is measured inside the child from before the
                DuX1 modules are imported until the answer is in hand (interpreter start is reported apart)
The operating system's file cache is not flushed (that needs administrator rights), so "cold" here means cold
process and connection, not cold disk.
"""
import argparse
import gzip
import json
import os
import random
import subprocess
import sys
import time

T_START = time.perf_counter()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BUDGET_MS = 250.0


def _call(door, q, args):
    return getattr(door, q.split(".")[0])(*args)


def tuple_routes(folder, view, out_dir, rng, reps=40):
    """The same three questions answered three ways, each from a cold open of its files: (a) the column files,
    (b) gzip'd JSON lines, (c) the journal through the projection. Every route returns full source rows."""
    import gzip
    import sqlite3
    import colfile
    import convert as C
    import door as D
    import projection as P
    import schema as S
    import tuples as T
    ttype = view.current["tupletype:experienced"]["body"]["column_file"]
    samp = view.by_type("TUPLE_SAMPLE")[0]["src"]
    raw = C.read_range(C.TUPLES_SRC, samp["byte_start"], samp["byte_end"])
    gz_path = os.path.join(out_dir, "tuples_sample.jsonl.gz")
    with open(gz_path, "wb") as f:
        f.write(gzip.compress(raw, 6))
    tups = sorted(rid for rid, r in view.current.items() if r.get("t") == "TUPLE/1")
    picks = [rng.choice(tups) for _ in range(reps)]
    scenes = [view.current[t]["body"]["scene"] for t in picks]
    places = ["study", "garden", "shore", "wood"]

    def read(name):
        with open(os.path.join(folder, name), "rb") as f:
            return f.read()

    def col_rows(pred_col, pred):
        """Read one column to find the rows, then every column for those rows (a column file has no row access)."""
        main = read(ttype["file"])
        want = [i for i, v in enumerate(colfile.decode_columns(main, {pred_col})[pred_col]) if pred(v)]
        rows = colfile.decode(main)
        blocks = {}
        for name in ttype["block_files"].values():
            for r in colfile.decode(read(name)):
                blocks[r["id"]] = {k: v for k, v in r.items() if k != "id"}
        out = []
        for i in want:
            r = rows[i]
            row = dict(blocks[r["scene"]])
            for key in ("objects_state", "body_state"):
                if r.get(key):
                    row.update(blocks[r[key]])
            row.update({k: v for k, v in r.items() if k not in ("id", "scene", "objects_state", "body_state")})
            out.append(row)
        return out

    def col_place(place):
        scenes_at = {r["id"] for r in colfile.decode(read(ttype["block_files"]["scene"])) if r.get("place") == place}
        return col_rows("scene", lambda v: v in scenes_at)

    def gz_rows(pred, by_offset=None):
        out, off = [], samp["byte_start"]
        with gzip.open(gz_path, "rb") as f:
            for line in f:
                if by_offset is not None:
                    if off == by_offset:
                        return [json.loads(line)]
                else:
                    row = json.loads(line)
                    if pred(row):
                        out.append(row)
                off += len(line)
        return out

    def jp_rows(where, val):
        """Projection lookup, then one journal read per tuple; shared blocks are read once each."""
        db = sqlite3.connect("file:%s?mode=ro" % os.path.join(folder, P.NAME).replace("\\", "/"), uri=True)
        f = {}
        cache = {}

        def rec(rid):
            if rid not in cache:
                vol, off, ln = db.execute("SELECT volume, off, len FROM rec WHERE id=? AND current=1", (rid,)).fetchone()
                if vol not in f:
                    f[vol] = open(J.volume_path(folder, vol), "rb")
                f[vol].seek(off)
                cache[rid] = json.loads(f[vol].read(ln))
            return cache[rid]
        ids = [r[0] for r in db.execute("SELECT id FROM tuple_ix WHERE %s=? ORDER BY ts, id" % where, (val,))]
        out = [T.expand(rec(i), rec) for i in ids]
        db.close()
        for h in f.values():
            h.close()
        return out

    def timed(fn, argsets):
        ms, rows, last = [], [], None
        for a in argsets:
            t0 = time.perf_counter()
            last = fn(*a)
            ms.append((time.perf_counter() - t0) * 1000.0)
            rows.append(len(last))
        return dict(pct(ms), mean_rows=round(sum(rows) / len(rows), 1)), last
    import journal as J
    res = {}
    scene_body = {s: view.current[s]["body"] for s in set(scenes)}

    def scene_pred(s):
        body = scene_body[s]
        keys = S.SCENE_KEYS
        return lambda row: all((k in row) == (k in body) and row.get(k) == body.get(k) for k in keys)
    a, ra = timed(lambda s: col_rows("scene", lambda v: v == s), [(s,) for s in scenes])
    b, rb = timed(lambda s: gz_rows(scene_pred(s)), [(s,) for s in scenes])
    c, rc = timed(lambda s: jp_rows("scene", s), [(s,) for s in scenes])
    key = lambda rows: sorted(json.dumps(r, sort_keys=True) for r in rows)
    res["every_tuple_in_a_scene"] = {"column_file": a, "gzip_json_lines": b, "journal_and_projection": c,
                                     "three_routes_agree_on_last_call": key(ra) == key(rb) == key(rc)}
    a, ra = timed(lambda t: col_rows("id", lambda v: v == t), [(t,) for t in picks])
    b, rb = timed(lambda t: gz_rows(None, int(t.split(":")[1])), [(t,) for t in picks])
    c, rc = timed(lambda t: jp_rows("id", t), [(t,) for t in picks])
    res["one_tuple_by_id"] = {"column_file": a, "gzip_json_lines": b, "journal_and_projection": c,
                              "three_routes_agree_on_last_call": key(ra) == key(rb) == key(rc)}
    pl = [(p,) for p in places] * 3
    a, ra = timed(col_place, pl)
    b, rb = timed(lambda p: gz_rows(lambda row: row.get("place") == p), pl)
    c, rc = timed(lambda p: jp_rows("place", p), pl)
    res["one_places_tuples"] = {"column_file": a, "gzip_json_lines": b, "journal_and_projection": c,
                                "three_routes_agree_on_last_call": key(ra) == key(rb) == key(rc)}
    d = D.Door(folder, "lab")
    ms = []
    for p, in pl:
        t0 = time.perf_counter()
        ans = d.tuples_at(place=p, limit=200, depth="full")
        ms.append((time.perf_counter() - t0) * 1000.0)
    d.close()
    res["one_places_tuples"]["door_first_200_rows_full_depth"] = dict(pct(ms), mean_rows=len(ans["items"]))
    res["note"] = ("each call opens its files afresh in one process; the operating system's cache is warm. A "
                   "column file has no row access: finding the rows reads one column, returning them decodes all.")
    res["gzip_file_bytes"] = os.path.getsize(gz_path)
    return res


def once(folder, reader, q, args):
    import door as D
    d = D.Door(folder, reader)
    ans = _call(d, q, args)
    ms = (time.perf_counter() - T_START) * 1000.0
    d.close()
    print(json.dumps({"ms": ms, "items": len(ans["items"])}))


def pct(vals):
    s = sorted(vals)

    def at(p):
        return s[min(len(s) - 1, int(round(p * (len(s) - 1))))]
    return {"n": len(s), "p50": round(at(0.50), 3), "p95": round(at(0.95), 3), "p99": round(at(0.99), 3),
            "max": round(s[-1], 3)}


NEW = {}


def make_args(view, reader, n, rng):
    import projection  # noqa: F401
    vis = [rid for rid, r in view.current.items() if reader == "lab" or r.get("visibility") == "du"]
    vis.sort()
    timed = sorted(r["times"][k] for r in view.current.values() if (reader == "lab" or r.get("visibility") == "du")
                   for k in ("experienced", "event") if k in (r.get("times") or {}))
    anchors = [rid for rid in vis if rid.split(":")[0] in ("hyp", "obs", "frag", "br")]
    words = ["dandelion", "sea", "garden", "book", "light", "rain", "cat", "fire", "stone", "window", "tide",
             "wind", "shell", "lamp", "thought", "history", "quiet", "morning", "salt", "bee"]
    vols = sorted(view.lines)
    tups = sorted(rid for rid, r in view.current.items() if r.get("t") == "TUPLE/1")
    steps = [[{"q": "find_word", "args": {"word": rng.choice(words), "limit": 10}},
              {"q": "evidence_for", "args": {"id": "$prev", "max_hops": 1, "limit": 20}}] for _ in range(n)]
    new = {
        "get.envelope": [(rng.choice(vis), "envelope") for _ in range(n)],
        "around.envelope": [(rng.choice(timed), 600.0, 50, "envelope") for _ in range(n)],
        "related.within_seconds": [(rng.choice(anchors), "relrule:within_seconds", 50) for _ in range(n)],
        "chain": [(s,) for s in steps],
    }
    if reader == "lab":
        new.update({
            "get.full": [(rng.choice(tups), "full") for _ in range(n)],
            "related.tuple_in_scene": [(view.current[rng.choice(tups)]["body"]["scene"], "relrule:tuple_in_scene", 200)
                                       for _ in range(n)],
            "related.same_in_scene": [(rng.choice(tups), "relrule:same_in_scene", 200) for _ in range(n)],
            "tuples_at": [(rng.choice(["study", "garden", "shore", "wood"]), None, None, 200, "full") for _ in range(n)],
            "absent": [(rng.choice(["space:standpoint", "space:weather", "space:place", "space:fire"]),)
                       for _ in range(n)],
            "stats": [(rng.choice(vols),) for _ in range(n)],
        })
    NEW.clear()
    NEW.update(new)
    return {
        "get": [(rng.choice(vis),) for _ in range(n)],
        "around": [(rng.choice(timed), 600.0, 50) for _ in range(n)],
        "evidence_for": [(rng.choice(anchors), 2, 100) for _ in range(n)],
        "what_changed": [(v, rng.randrange(0, max(1, view.last_seq.get(v, 1))), 100)
                         for v in (rng.choice(["memory", "world"] if reader == "du" else vols) for _ in range(n))],
        "find_word": [(rng.choice(words), 20) for _ in range(n)],
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--calls", type=int, default=200)
    ap.add_argument("--once", nargs=3, metavar=("READER", "QUESTION", "ARGS_JSON"))
    ap.add_argument("--dir")
    a = ap.parse_args()
    import build_phase0 as B
    folder = a.dir or os.path.join(B.OUT, "volumes")
    if a.once:
        return once(folder, a.once[0], a.once[1], json.loads(a.once[2]))
    import colfile
    import convert as C
    import door as D
    import journal as J
    import tuples as T
    view = J.load_view(folder)
    run = J.last_run(folder)
    out = {"run_id": run["run_id"], "budget_ms": BUDGET_MS, "calls_per_cell": a.calls, "python": sys.version.split()[0]}

    # ---- sizes
    size = lambda f: os.path.getsize(os.path.join(folder, f))
    world, wsrc = C.read_world()
    compact = len(json.dumps(world, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    conn = C.open_db()
    frags, edges = C.select_memory_fixed(conn, B.load_pin()["fragment_ids"])
    conn.close()
    fp = C.rows_fingerprint(frags, edges)
    rows_json = len(json.dumps([{k: C._enc(v) for k, v in r.items()} for r in frags] + edges,
                               ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    blob_bytes = sum(len(v) for r in frags for v in r.values() if isinstance(v, bytes))
    samp = view.by_type("TUPLE_SAMPLE")[0]
    raw = C.read_range(C.TUPLES_SRC, samp["src"]["byte_start"], samp["src"]["byte_end"])
    col = size(samp["body"]["column_file"])
    out["sizes"] = {
        "world": {"dux1_bytes": size("world.dux1"), "source_file_bytes": wsrc["bytes"],
                  "source_compact_json_bytes": compact,
                  "ratio_vs_source_file": round(size("world.dux1") / wsrc["bytes"], 3),
                  "ratio_vs_compact_json": round(size("world.dux1") / compact, 3)},
        "memory": {"dux1_bytes": size("memory.dux1"), "fragments": len(frags), "edges": len(edges),
                   "source_value_bytes": fp["payload_bytes"], "of_which_embedding_blob_bytes": blob_bytes,
                   "same_rows_as_compact_json_bytes": rows_json,
                   "ratio_vs_source_values": round(size("memory.dux1") / fp["payload_bytes"], 3),
                   "ratio_vs_compact_json": round(size("memory.dux1") / rows_json, 3)},
        "tuples": {"rows": samp["body"]["rows"], "json_lines_bytes": len(raw), "column_file_bytes": col,
                   "json_lines_gzip_bytes": len(gzip.compress(raw, 6)),
                   "ratio_column_vs_json_lines": round(col / len(raw), 4),
                   "ratio_column_vs_gzip_json_lines": round(col / len(gzip.compress(raw, 6)), 3),
                   "columns": len(colfile.column_names(open(os.path.join(folder, samp["body"]["column_file"]), "rb").read()))},
        "tuple_volume": {
            "rows": samp["body"]["rows"], "source_json_lines_bytes": len(raw),
            "journal_bytes_with_shared_blocks": size("tuples.dux1"),
            "journal_bytes_if_nothing_shared": T.inline_bytes(T.read_rows(
                C.TUPLES_SRC, samp["src"]["byte_start"], samp["src"]["byte_end"])[0]),
            "column_file_whole_rows_bytes": col,
            "column_files_with_shared_blocks_bytes": {f: size(f) for f in sorted(os.listdir(folder))
                                                      if f.startswith("tuples") and f.endswith(".dux1col")
                                                      and f != samp["body"]["column_file"]},
            "gzip_json_lines_bytes": len(gzip.compress(raw, 6)),
            "blocks": {t: sum(1 for r in view.current.values() if r.get("t") == t)
                       for t in ("SCENE/1", "OBJECTS_STATE/1", "BODY_STATE/1", "TUPLE/1")}},
        "by_volume_bytes": {f: size(f) for f in sorted(os.listdir(folder)) if f.endswith(J.EXT)},
        "lab_folder_bytes": sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(B.OUT) for f in fs),
        "projection_sqlite_bytes": size("projection.sqlite"),
        "all_volumes_bytes": sum(size(f) for f in os.listdir(folder) if f.endswith(J.EXT)),
    }
    print("sizes: world x%.3f of source file, memory x%.3f of source values, tuple column file x%.4f of JSON lines"
          % (out["sizes"]["world"]["ratio_vs_source_file"], out["sizes"]["memory"]["ratio_vs_source_values"],
             out["sizes"]["tuples"]["ratio_column_vs_json_lines"]), flush=True)

    # ---- the tuple volume, three routes
    out["tuple_routes_ms"] = tuple_routes(folder, view, os.path.join(B.OUT, "export"), random.Random(20261121))
    for q, cell in out["tuple_routes_ms"].items():
        if isinstance(cell, dict):
            print("%-24s column p50 %.1f | gzip lines p50 %.1f | journal+projection p50 %.1f ms (mean rows %s) agree=%s"
                  % (q, cell["column_file"]["p50"], cell["gzip_json_lines"]["p50"],
                     cell["journal_and_projection"]["p50"], cell["journal_and_projection"]["mean_rows"],
                     cell["three_routes_agree_on_last_call"]), flush=True)

    # ---- latency
    lat = {}
    me = os.path.abspath(__file__)
    for reader in ("lab", "du"):
        args = make_args(view, reader, a.calls, random.Random(20261120))
        args.update(NEW)
        for q in list(D.Door.QUESTIONS) + sorted(NEW):
            cell = {}
            d = D.Door(folder, reader)
            _call(d, q, args[q][0])
            warm = []
            for x in args[q]:
                t0 = time.perf_counter()
                _call(d, q, x)
                warm.append((time.perf_counter() - t0) * 1000.0)
            d.close()
            cell["warm"] = pct(warm)
            cc = []
            for x in args[q]:
                t0 = time.perf_counter()
                d = D.Door(folder, reader)
                _call(d, q, x)
                cc.append((time.perf_counter() - t0) * 1000.0)
                d.close()
            cell["cold_conn"] = pct(cc)
            inner, wall = [], []
            for x in args[q]:
                t0 = time.perf_counter()
                res = subprocess.run([sys.executable, me, "--dir", folder, "--once", reader, q, json.dumps(x)],
                                     capture_output=True, text=True)
                wall.append((time.perf_counter() - t0) * 1000.0)
                inner.append(json.loads(res.stdout.strip().splitlines()[-1])["ms"])
            cell["cold_process"] = pct(inner)
            cell["cold_process_with_interpreter_start"] = pct(wall)
            cell["within_budget"] = max(cell[m]["p99"] for m in ("warm", "cold_conn", "cold_process")) <= BUDGET_MS
            lat["%s.%s" % (reader, q)] = cell
            print("%-4s %-24s warm p50/p95/p99 %.2f/%.2f/%.2f  cold_conn %.2f/%.2f/%.2f  cold_process "
                  "%.1f/%.1f/%.1f ms  budget %s" % (
                      reader, q, cell["warm"]["p50"], cell["warm"]["p95"], cell["warm"]["p99"],
                      cell["cold_conn"]["p50"], cell["cold_conn"]["p95"], cell["cold_conn"]["p99"],
                      cell["cold_process"]["p50"], cell["cold_process"]["p95"], cell["cold_process"]["p99"],
                      "ok" if cell["within_budget"] else "MISSED"), flush=True)
    out["latency_ms"] = lat
    with open(os.path.join(B.OUT, "measurements.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print("written", os.path.join(B.OUT, "measurements.json"))


if __name__ == "__main__":
    main()
