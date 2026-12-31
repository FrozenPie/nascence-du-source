"""DuX1 converters: source -> records (to_dux1) and current view -> source-shaped JSON (to_json).

Sources are opened read-only. Source timestamp values are copied exactly as the source wrote them.
Ids are deterministic from the source identity (see SPEC.md, id grammar).
"""
import base64
import hashlib
import json
import os
import sqlite3
import time

import colfile
import journal as J

VIA = "to_dux1/" + J.VERSION
# DUX1_REPO: run this code from another checkout (a worktree) against the tree that holds data/ and docs/lab
REPO = os.path.abspath(os.environ.get("DUX1_REPO") or os.path.join(os.path.dirname(__file__), "..", ".."))
WORLD_SRC = os.path.join(REPO, "data", "world_substrate.json")
DB_SRC = os.path.join(REPO, "data", "memory", "nascence.db")
TUPLES_SRC = os.path.join(REPO, "data", "geometry_tuples.jsonl")
WORLD_STORE = "data/world_substrate.json"
DB_STORE = "data/memory/nascence.db"
TUPLES_STORE = "data/geometry_tuples.jsonl"

DANDELION_HYP = "inf_garden_plant_dandelion_b443_1794339815_4"

# memory_edges types the converter reads as Du's own memory structure. Everything else (judge verdicts such
# as `resolves`, gauge evidence such as `t4_crossing_evidence`) is kept lab-only. This is the converter's
# reading, not a founder ruling; see REPORT.md, open questions.
DU_EDGE_TYPES = {"transformed_into", "part_of", "dreamt_from", "kept_from", "co_recalled_developing",
                 "correspondence_with", "wrote_to", "received_from", "answers"}
KIND_PREFIX = {"fragment": "frag"}


# ---------------------------------------------------------------- world_substrate.json

def read_world(path=WORLD_SRC, tries=5):
    """Read-only load. The file is rewritten in place by the live system (tmp + replace); retry a bad read."""
    last = None
    for _ in range(tries):
        try:
            with open(path, "rb") as f:
                raw = f.read()
            return json.loads(raw.decode("utf-8")), {"store": WORLD_STORE, "bytes": len(raw),
                                                     "sha256": hashlib.sha256(raw).hexdigest(),
                                                     "mtime": os.path.getmtime(path), "write_mode": "rewritten"}
        except (ValueError, OSError) as e:
            last = e
            time.sleep(0.3)
    raise last


def world_records(world):
    """world_substrate dict -> (records, issues). One OBJECT block per object (world truth, hidden), one
    OBSERVATION block per observation, one HYPOTHESIS block per inference, and the relations the source states."""
    recs, issues = [], []
    obs_ids = {}
    hyp_ids = set()
    for oid, obj in world.items():
        used = {}
        for n, ob in enumerate(obj.get("observations", [])):
            base = "obs:" + str(ob.get("observation_id"))
            used[base] = used.get(base, 0) + 1
            rid = base if used[base] == 1 else "%s~%d" % (base, used[base])
            if used[base] > 1:
                issues.append({"what": "duplicate observation_id in source", "object": oid, "id": rid})
            obs_ids[(oid, n)] = rid
        for inf in obj.get("inferences", []):
            hyp_ids.add("hyp:" + str(inf.get("inference_id")))
    first_obs = {}
    for (oid, n), rid in sorted(obs_ids.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        first_obs.setdefault(rid.split("~")[0], rid)
    for oid, obj in world.items():
        body = {k: v for k, v in obj.items() if k not in ("observations", "inferences")}
        shape = {"observations": "observations" in obj, "inferences": "inferences" in obj}
        recs.append({"k": "block", "id": "obj:" + oid, "t": "OBJECT/1", "by": "world", "via": VIA,
                     "visibility": "lab", "origin": "generated",
                     "src": {"store": WORLD_STORE, "path": oid, "lists": shape}, "body": body})
        for n, ob in enumerate(obj.get("observations", [])):
            rid = obs_ids[(oid, n)]
            rec = {"k": "block", "id": rid, "t": "OBSERVATION/1", "by": "instrument", "via": VIA,
                   "visibility": "du", "origin": "measured",
                   "obs_status": str(ob.get("provenance", "unknown")).lower(),
                   "src": {"store": WORLD_STORE, "path": "%s/observations/%d" % (oid, n)}, "body": ob}
            if "timestamp" in ob:
                rec["times"] = {"event": ob["timestamp"]}
            recs.append(rec)
            recs.append({"k": "rel", "id": "rel:observation_of:" + rid[4:], "t": "OBSERVATION_OF/1",
                         "by": "instrument", "via": VIA, "visibility": "lab", "tier": "observed",
                         "from": rid, "to": "obj:" + oid,
                         "src": {"store": WORLD_STORE, "path": "%s/observations/%d" % (oid, n)}})
        for n, inf in enumerate(obj.get("inferences", [])):
            iid = str(inf.get("inference_id"))
            hid = "hyp:" + iid
            path = "%s/inferences/%d" % (oid, n)
            rec = {"k": "block", "id": hid, "t": "HYPOTHESIS/1", "by": "du", "via": VIA, "visibility": "du",
                   "origin": "inferred", "obs_status": str(inf.get("outcome", "unknown")).lower(),
                   "claim_status": "withdrawn" if inf.get("superseded_by") else "proposed",
                   "src": {"store": WORLD_STORE, "path": path}, "body": inf}
            if "timestamp" in inf:
                rec["times"] = {"interpretation": inf["timestamp"]}
            recs.append(rec)
            recs.append({"k": "rel", "id": "rel:hypothesis_about:" + iid, "t": "HYPOTHESIS_ABOUT/1",
                         "by": "instrument", "via": VIA, "visibility": "lab", "tier": "asserted",
                         "from": hid, "to": "obj:" + oid, "src": {"store": WORLD_STORE, "path": path}})
            for m, so in enumerate(inf.get("supporting_observations", []) or []):
                target = first_obs.get("obs:" + str(so))
                if target is None:
                    issues.append({"what": "supporting observation not in source", "hyp": hid, "ref": so})
                    continue
                recs.append({"k": "rel", "id": "rel:supports:%s:%s" % (target[4:], iid), "t": "SUPPORTS/1",
                             "by": "du", "via": VIA, "visibility": "du", "tier": "asserted",
                             "from": target, "to": hid,
                             "src": {"store": WORLD_STORE, "path": "%s/supporting_observations/%d" % (path, m)}})
            sup = inf.get("superseded_by")
            if sup:
                if "hyp:" + str(sup) in hyp_ids:
                    recs.append({"k": "rel", "id": "rel:supersedes:%s:%s" % (sup, iid), "t": "SUPERSEDES/1",
                                 "by": "du", "via": VIA, "visibility": "du", "tier": "asserted",
                                 "from": "hyp:" + str(sup), "to": hid,
                                 "src": {"store": WORLD_STORE, "path": path + "/superseded_by"}})
                else:
                    issues.append({"what": "superseded_by target not in source", "hyp": hid, "ref": sup})
    return recs, issues


def world_to_json(view):
    """Current view -> the world_substrate.json shape. Also returns what has no home in the source."""
    out = {}
    children = {}
    for rec in view.current.values():
        src = rec.get("src") or {}
        if src.get("store") != WORLD_STORE or view.kind.get(rec["id"]) != "block":
            continue
        name = rec["t"].split("/")[0]
        if name == "OBJECT":
            obj = dict(rec["body"])
            for lst, present in (src.get("lists") or {}).items():
                if present:
                    obj[lst] = []
            out[src["path"]] = obj
        elif name in ("OBSERVATION", "HYPOTHESIS"):
            oid, lst, n = src["path"].rsplit("/", 2)
            children.setdefault((oid, lst), []).append((int(n), rec["body"]))
    for (oid, lst), items in children.items():
        out[oid][lst] = [b for _, b in sorted(items, key=lambda x: x[0])]
    return out


# ---------------------------------------------------------------- memory database

def open_db(path=DB_SRC):
    uri = "file:" + path.replace("\\", "/") + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.execute("BEGIN")            # one read snapshot for selection, conversion and comparison
    return conn


def _in_batches(conn, sql, ids, size=400):
    ids = list(ids)
    for i in range(0, len(ids), size):
        part = ids[i:i + size]
        cur = conn.execute(sql % ",".join("?" * len(part)), part)
        cols = [d[0] for d in cur.description]
        for row in cur:
            yield cols, row


def select_memory_sample(conn, limit=4000, window=(1794339815.9327478, 600.0), dreams=40):
    """Which rows to convert: every fragment in the dandelion window, the fragments of the newest `dreams`
    part_of groups, then the newest fragments up to `limit`. Edges: every memory_edges row whose fragment
    endpoints are all in the sample."""
    ids = []

    def take(rows):
        for (fid,) in rows:
            if fid not in seen and len(ids) < limit:
                seen.add(fid)
                ids.append(fid)
    seen = set()
    t, r = window
    take(conn.execute("SELECT fragment_id FROM memory_fragments WHERE timestamp BETWEEN ? AND ? "
                      "ORDER BY timestamp, fragment_id", (t - r, t + r)))
    dream_ids = [d for (d,) in conn.execute(
        "SELECT dst_id FROM memory_edges WHERE edge_type='part_of' AND dst_kind='dream' "
        "GROUP BY dst_id ORDER BY max(edge_id) DESC LIMIT ?", (dreams,))]
    for _, row in _in_batches(conn, "SELECT src_id FROM memory_edges WHERE edge_type='part_of' AND "
                                    "src_kind='fragment' AND dst_id IN (%s) ORDER BY edge_id", dream_ids):
        take([row])
    for _, row in _in_batches(conn, "SELECT dst_id FROM memory_edges WHERE edge_type='dreamt_from' AND "
                                    "dst_kind='fragment' AND src_id IN (%s) ORDER BY edge_id", dream_ids):
        take([row])
    take(conn.execute("SELECT fragment_id FROM memory_fragments ORDER BY timestamp DESC, fragment_id LIMIT ?",
                      (limit,)))
    frags = {}
    for cols, row in _in_batches(conn, "SELECT * FROM memory_fragments WHERE fragment_id IN (%s)", ids):
        d = dict(zip(cols, row))
        frags[d["fragment_id"]] = d
    ids = [i for i in ids if i in frags]            # an id named by an edge may have no fragment row
    have = set(ids)
    edges = {}
    for side in ("src", "dst"):
        sql = "SELECT * FROM memory_edges WHERE %s_kind='fragment' AND %s_id IN (%%s)" % (side, side)
        for cols, row in _in_batches(conn, sql, ids):
            d = dict(zip(cols, row))
            if d["src_kind"] == "fragment" and d["src_id"] not in have:
                continue
            if d["dst_kind"] == "fragment" and d["dst_id"] not in have:
                continue
            edges[d["edge_id"]] = d
    return [frags[i] for i in ids], [edges[k] for k in sorted(edges)]


def select_memory_fixed(conn, ids):
    """A fixed id set (the pin), so a re-run never drops a row only because newer rows arrived. Edges: every
    memory_edges row whose fragment endpoints are all in the set."""
    frags = {}
    for cols, row in _in_batches(conn, "SELECT * FROM memory_fragments WHERE fragment_id IN (%s)", ids):
        d = dict(zip(cols, row))
        frags[d["fragment_id"]] = d
    ids = [i for i in ids if i in frags]
    have = set(ids)
    edges = {}
    for side in ("src", "dst"):
        sql = "SELECT * FROM memory_edges WHERE %s_kind='fragment' AND %s_id IN (%%s)" % (side, side)
        for cols, row in _in_batches(conn, sql, ids):
            d = dict(zip(cols, row))
            if d["src_kind"] == "fragment" and d["src_id"] not in have:
                continue
            if d["dst_kind"] == "fragment" and d["dst_id"] not in have:
                continue
            edges[d["edge_id"]] = d
    return [frags[i] for i in ids], [edges[k] for k in sorted(edges)]


def _enc(v):
    return {"$b64": base64.b64encode(v).decode("ascii")} if isinstance(v, (bytes, memoryview)) else v


def _dec(v):
    return base64.b64decode(v["$b64"]) if isinstance(v, dict) and set(v) == {"$b64"} else v


def _ref(kind, sid):
    return "%s:%s" % (KIND_PREFIX.get(kind, kind), sid)


def memory_records(frags, edges, skip_stub_ids=()):
    """Rows of memory_fragments and memory_edges -> records. A fragment is an EXPERIENCE block; an edge is a
    rel; an endpoint that is not a converted fragment becomes an EXTERNAL stub so no reference dangles;
    part_of rows are also written as a bracket with its members. `skip_stub_ids`: ids that another converter writes
    as a real block (the dream blocks of convert_fixes), so no id-only stub is made for them."""
    recs, issues = [], []
    for row in frags:
        fid = row["fragment_id"]
        rec = {"k": "block", "id": "frag:" + fid, "t": "EXPERIENCE/1", "by": "du", "via": VIA,
               "visibility": "lab" if row.get("temp") == "hidden" else "du", "origin": "imported",
               "times": {"experienced": row["timestamp"]},
               "src": {"store": DB_STORE, "table": "memory_fragments", "pk": fid},
               "body": {k: _enc(v) for k, v in row.items()}}
        recs.append(rec)
    hidden_frags = {"frag:" + r["fragment_id"] for r in frags if r.get("temp") == "hidden"}
    stubs = {}
    rels = []
    groups = {}
    for e in edges:
        a, b = _ref(e["src_kind"], e["src_id"]), _ref(e["dst_kind"], e["dst_id"])
        vis = "du" if e["edge_type"] in DU_EDGE_TYPES and a not in hidden_frags and b not in hidden_frags else "lab"
        for kind, sid, rid in ((e["src_kind"], e["src_id"], a), (e["dst_kind"], e["dst_id"], b)):
            if kind != "fragment" and rid not in skip_stub_ids:
                st = stubs.setdefault(rid, {"kind": kind, "source_id": sid, "vis": "lab"})
                if vis == "du":
                    st["vis"] = "du"
        rel = {"k": "rel", "id": "edge:%d" % e["edge_id"], "t": e["edge_type"].upper() + "/1",
               "by": "instrument", "via": VIA, "visibility": vis, "origin": "imported", "tier": "asserted",
               "from": a, "to": b, "src": {"store": DB_STORE, "table": "memory_edges", "pk": e["edge_id"]},
               "body": dict(e)}
        if e.get("created") is not None:
            rel["times"] = {"recorded": e["created"]}
        if J.split_type(rel["t"])[1] not in J.TYPES.get(rel["t"].split("/")[0], ()):
            rel["status"] = "candidate"
            rel["visibility"] = "lab"
            issues.append({"what": "edge type not in registry, written as candidate", "type": e["edge_type"]})
        rels.append(rel)
        if e["edge_type"] == "part_of" and vis == "du":
            groups.setdefault(b, []).append((e["edge_id"], a))
    for rid in sorted(stubs):
        st = stubs[rid]
        recs.append({"k": "block", "id": rid, "t": "EXTERNAL/1", "by": "script", "via": VIA,
                     "visibility": st["vis"], "status": "stub", "origin": "imported",
                     "src": {"store": DB_STORE, "table": "memory_edges", "note": "named by an edge; not converted"},
                     "body": {"kind": st["kind"], "source_id": st["source_id"]}})
    recs += rels
    for whole in sorted(groups):
        items = sorted(groups[whole])
        bid = "br:part_of:" + whole
        recs.append({"k": "bracket", "id": bid, "t": "EPISODE/1", "by": "instrument", "via": VIA,
                     "visibility": "du", "status": "established", "origin": "imported", "scale": "episode",
                     "evidence": "memory_edges part_of rows",
                     "src": {"store": DB_STORE, "table": "memory_edges", "pk": [i for i, _ in items]},
                     "body": {"whole": whole}})
        recs.append({"k": "member", "id": "mem:" + bid, "br": bid, "by": "instrument", "via": VIA,
                     "visibility": "du", "add": [whole] + [m for _, m in items]})
    return recs, issues


def memory_to_json(view):
    """Current view -> {"memory_fragments": {pk: row}, "memory_edges": {pk: row}} with blobs as bytes."""
    out = {"memory_fragments": {}, "memory_edges": {}}
    for rec in view.current.values():
        src = rec.get("src") or {}
        if src.get("store") != DB_STORE or "body" not in rec:
            continue
        if src.get("table") == "memory_fragments" and view.kind.get(rec["id"]) == "block" and "pk" in src:
            out["memory_fragments"][src["pk"]] = {k: _dec(v) for k, v in rec["body"].items()}
        elif src.get("table") == "memory_edges" and view.kind.get(rec["id"]) == "rel":
            out["memory_edges"][src["pk"]] = dict(rec["body"])
    return out


def rows_fingerprint(frags, edges):
    h = hashlib.sha256()
    n = 0
    for row in list(frags) + list(edges):
        for k in sorted(row):
            v = row[k]
            b = bytes(v) if isinstance(v, (bytes, memoryview)) else repr(v).encode("utf-8")
            h.update(k.encode("utf-8") + b"=" + b + b";")
            n += len(b)
    return {"store": DB_STORE, "rows": {"memory_fragments": len(frags), "memory_edges": len(edges)},
            "payload_bytes": n, "sha256": h.hexdigest(), "write_mode": "rows inserted, updated and deleted"}


# ---------------------------------------------------------------- script-found links

def time_word_bracket(records, anchor_id, radius, word, snapshot):
    """A candidate bracket found by a script: the anchor hypothesis, the observations the source says support
    it, and every EXPERIENCE whose time is within `radius` seconds of it and whose text holds `word`."""
    by_id = {r["id"]: r for r in records}
    anchor = by_id.get(anchor_id)
    if anchor is None:
        return [], [{"what": "anchor not found for bracket", "id": anchor_id}]
    t = anchor["times"]["interpretation"]
    obs = [r["from"] for r in records if r["k"] == "rel" and r["t"] == "SUPPORTS/1" and r["to"] == anchor_id]
    frags = sorted((r["times"]["experienced"], r["id"]) for r in records
                   if r["k"] == "block" and r["t"] == "EXPERIENCE/1"
                   and abs(r["times"]["experienced"] - t) <= radius
                   and word in str(r["body"].get("content", "")).lower())
    bid = "br:script:time_word:" + anchor_id.split(":", 1)[1]
    bracket = {"k": "bracket", "id": bid, "t": "EPISODE/1", "by": "script", "via": VIA, "visibility": "lab",
               "status": "candidate", "origin": "generated", "evidence": "time window + word match",
               "rule": {"name": "time_window_word_match", "version": 1,
                        "params": {"anchor": anchor_id, "center": t, "radius_s": radius, "word": word},
                        "snapshot": snapshot},
               "times": {"valid_from": t - radius, "valid_to": t + radius}}
    member = {"k": "member", "id": "mem:" + bid, "br": bid, "by": "script", "via": VIA, "visibility": "lab",
              "status": "candidate", "add": [anchor_id] + obs + [f for _, f in frags]}
    return [bracket, member], []


def sameness_records(world_recs):
    """Script findings over the world records (amendments 5e item 1, 5f item 2).
    1. Two observation rows that carry one observation_id: a SAME_IN relation naming the respect; if their
       bodies differ, a DISPUTED relation whose body is the obstruction. Nothing is repaired.
    2. A chain of SUPERSEDES relations restated as one derived relation that lists the chain."""
    by_id = {r["id"]: r for r in world_recs}
    out = []
    for rid in sorted(by_id):
        if not rid.startswith("obs:") or "~" not in rid:
            continue
        first = rid.split("~")[0]
        a, b = by_id[first], by_id[rid]
        base = {"by": "script", "via": VIA, "visibility": "lab", "status": "candidate", "origin": "generated",
                "tier": "asserted", "from": rid, "to": first}
        diff = [{"field": k, "says": {first: a["body"].get(k), rid: b["body"].get(k)}}
                for k in sorted(set(a["body"]) | set(b["body"])) if a["body"].get(k) != b["body"].get(k)]
        out.append(dict(base, k="rel", id="rel:same_in:observation_id:" + rid[4:], t="SAME_IN/1",
                        body={"respect": "observation_id", "mapping": "identity on body.observation_id",
                              "exact": True, "other_fields_agree": not diff}))
        if diff:
            out.append(dict(base, k="rel", id="rel:disputed:observation_id:" + rid[4:], t="DISPUTED/1",
                            claim_status="disputed",
                            body={"obstruction": {"records": [first, rid], "respect": "observation_id",
                                                  "fields": diff, "outcome": "contradict",
                                                  "reach": "these two rows; %s cites this id" % (
                                                      "a hypothesis" if any(
                                                          r["k"] == "rel" and r["t"] == "SUPPORTS/1" and r["from"] == first
                                                          for r in world_recs) else "no hypothesis")}}))
    older = {r["from"]: r for r in world_recs if r["k"] == "rel" and r["t"] == "SUPERSEDES/1"}
    newer = {r["to"] for r in older.values()}
    for head in sorted(h for h in older if h not in newer):
        chain, cur = [], head
        while cur in older and len(chain) < 50:
            chain.append(older[cur]["id"])
            cur = older[cur]["to"]
        if len(chain) >= 2:
            out.append({"k": "rel", "id": "rel:chain:supersedes:%s:%s" % (head[4:], cur[4:]), "t": "SUPERSEDES/1",
                        "by": "script", "via": VIA, "visibility": "lab", "status": "candidate",
                        "origin": "inferred", "tier": "asserted", "from": head, "to": cur, "chain": chain,
                        "body": {"derived": "the stored SUPERSEDES relations followed end to end",
                                 "contract": "exact"}})
    return out


# ---------------------------------------------------------------- tuple sample

def read_tail_lines(path, n):
    """Last n complete lines of an append-only file, with their byte range. Reads backward in chunks."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        pos, buf = size, b""
        while pos > 0 and buf.count(b"\n") <= n:
            step = min(1 << 22, pos)
            pos -= step
            f.seek(pos)
            buf = f.read(step) + buf
    end = buf.rfind(b"\n") + 1                       # drop a half-written last line
    lines = buf[:end].split(b"\n")[:-1]
    lines = lines[-n:]
    start = pos + end - sum(len(x) + 1 for x in lines)
    return lines, start, start + sum(len(x) + 1 for x in lines)


def read_range(path, start, end):
    with open(path, "rb") as f:
        f.seek(start)
        return f.read(end - start)


def _axis(rows, key):
    a, b = key.split(".")
    vals = [r[a][b] for r in rows if isinstance(r.get(a), dict) and isinstance(r[a].get(b), (int, float))
            and not isinstance(r[a].get(b), bool)]
    return {"id": "axis:" + key, "key": key, "meaning": None, "unit": None, "measured_how": None,
            "range_observed": [min(vals), max(vals)] if vals else None, "n": len(vals)}


def _regions(rows, key):
    seen = {}
    for r in rows:
        v = r.get(key)
        if isinstance(v, str):
            seen[v] = seen.get(v, 0) + 1
    return {"id": "axis:" + key, "key": key, "meaning": None, "measured_how": None,
            "regions": sorted(seen), "n": sum(seen.values())}


def dynamics_records(rows, start, end, raw_sha, col_file, col_bytes):
    """A tuple sample as one TUPLE_SAMPLE block pointing at the column file, plus `space` records for a few
    axes. Spaces are script candidates: names and observed ranges come from the sample; the source states no
    meaning, unit or metric, so none is written."""
    recs = []
    spaces = [{"id": i} for i in ("space:affect", "space:body", "space:place", "space:weather")]   # schema volume
    ts = [r["ts"] for r in rows if isinstance(r.get("ts"), (int, float))]
    recs.append({"k": "block", "id": "tuples:sample:%d-%d" % (start, end), "t": "TUPLE_SAMPLE/1",
                 "by": "instrument", "via": VIA, "visibility": "lab", "origin": "measured",
                 "times": {"valid_from": min(ts), "valid_to": max(ts)} if ts else {},
                 "src": {"store": TUPLES_STORE, "byte_start": start, "byte_end": end, "sha256": raw_sha},
                 "body": {"rows": len(rows), "column_file": col_file, "column_file_bytes": col_bytes,
                          "spaces": [s["id"] for s in spaces]}})
    return recs


def convert_tuples(folder, n=10000, path=TUPLES_SRC, col_name="tuples_sample.dux1col", byte_range=None):
    if byte_range:                                   # the pinned sample: the same bytes on every run
        start, end = byte_range
        lines = read_range(path, start, end).split(b"\n")[:-1]
    else:
        lines, start, end = read_tail_lines(path, n)
    raw = b"".join(x + b"\n" for x in lines)
    rows = [json.loads(x) for x in lines]
    data = colfile.encode(rows)
    with open(os.path.join(folder, col_name), "wb") as f:
        f.write(data)
    sha = hashlib.sha256(raw).hexdigest()
    recs = dynamics_records(rows, start, end, sha, col_name, len(data))
    src = {"store": TUPLES_STORE, "rows": len(rows), "bytes": len(raw), "byte_start": start, "byte_end": end,
           "sha256": sha, "file_bytes_at_read": os.path.getsize(path), "write_mode": "appended"}
    return recs, src, rows
