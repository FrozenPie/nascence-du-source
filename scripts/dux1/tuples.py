"""DuX1 tuple volume (Phase 0b, amendments 5d): each tuple of data/geometry_tuples.jsonl as its own record,
with its surroundings, object state and body state held once in content-hashed shared blocks.

A shared block stands alone: its id is the hash of its own content, it depends on no other record and on no
trained dictionary. A tuple names its three blocks and keeps what is its own. Derived fields stay stored, so the
export is exact; the validator recomputes them from their `mapping` records and reports mismatches.
"""
import hashlib
import json
import os

import colfile
import journal as J
import schema as S

VIA = "to_dux1/" + J.VERSION
STORE = "data/geometry_tuples.jsonl"
BLOCK_TYPES = {"scene": "SCENE/1", "objects_state": "OBJECTS_STATE/1", "body_state": "BODY_STATE/1"}
# Why a null is null, where the source lets us tell (amendments 5e item 8). A null with no entry is `unknown`.
SUN_WHY = "does_not_apply"      # core/geometry_census.py:143: sun is None whenever the sun is not up
CAT_WHY = "does_not_apply"      # core/geometry_census.py:203-213: cat_at only when the cat's phase is kept/companion


def _hid(prefix, value):
    return prefix + ":" + hashlib.sha256(J.canon(value).encode("utf-8")).hexdigest()[:16]


def split_row(row):
    """One source row -> (scene id, scene body, objects id, body id, own fields)."""
    scene = {k: row[k] for k in S.SCENE_KEYS if k in row}
    own = {k: v for k, v in row.items() if k not in S.SCENE_KEYS and k not in ("objects", "body")}
    oid = bid = None
    if "objects" in row:
        if isinstance(row["objects"], dict):
            oid = _hid("ostate", row["objects"])
        else:
            own["objects"] = row["objects"]
    if "body" in row:
        if isinstance(row["body"], dict):
            bid = _hid("bstate", row["body"])
        else:
            own["body"] = row["body"]
    return _hid("scene", scene), scene, oid, bid, own


def null_why(row):
    out = {}
    for k in ("sun", "sun_az"):
        if k in row and row[k] is None:
            out[k] = SUN_WHY
    if "cat_at" in row and row["cat_at"] is None:
        phase = ((row.get("objects") or {}).get("cat") or {}).get("phase") if isinstance(row.get("objects"), dict) else None
        if phase is not None and phase not in ("kept", "companion"):
            out["cat_at"] = CAT_WHY
    return out


def read_rows(path, start, end):
    """The pinned byte range of the append-only source -> [(byte offset, byte length, row)]."""
    with open(path, "rb") as f:
        f.seek(start)
        raw = f.read(end - start)
    out, off = [], start
    for line in raw.split(b"\n")[:-1]:
        out.append((off, len(line) + 1, json.loads(line)))
        off += len(line) + 1
    return out, hashlib.sha256(raw).hexdigest(), len(raw)


def tuple_records(located):
    """[(offset, length, row)] -> records for the `tuples` volume: shared blocks first, then the tuples."""
    blocks, tuples = {}, []

    def block(rid, kind, body):
        if rid not in blocks:
            blocks[rid] = {"k": "block", "id": rid, "t": BLOCK_TYPES[kind], "by": "instrument", "via": VIA,
                           "visibility": "lab", "origin": "measured",
                           "src": {"store": STORE, "note": "content-hashed; shared by every tuple that names it"},
                           "body": body}
    for off, n, row in located:
        sid, scene, oid, bid, own = split_row(row)
        block(sid, "scene", scene)
        if oid:
            block(oid, "objects_state", {"objects": row["objects"]})
        if bid:
            block(bid, "body_state", {"body": row["body"]})
        rec = {"k": "block", "id": "tup:%d" % off, "t": "TUPLE/1", "by": "instrument", "via": VIA,
               "visibility": "lab", "origin": "measured",
               "src": {"store": STORE, "byte_start": off, "byte_len": n},
               "body": {"scene": sid, "objects_state": oid, "body_state": bid, "own": own}}
        if isinstance(row.get("ts"), (int, float)):
            rec["times"] = {"experienced": row["ts"]}
        why = null_why(row)
        if why:
            rec["null_why"] = why
        tuples.append(rec)
    return list(blocks.values()) + tuples


def inline_bytes(located):
    """Size the same tuples would take in the journal with nothing shared (measured, not written)."""
    total = 0
    for i, (off, n, row) in enumerate(located):
        rec = {"k": "block", "seq": i + 1, "id": "tup:%d" % off, "t": "TUPLE/1", "by": "instrument", "via": VIA,
               "visibility": "lab", "origin": "measured", "src": {"store": STORE, "byte_start": off, "byte_len": n},
               "body": row}
        if isinstance(row.get("ts"), (int, float)):
            rec["times"] = {"experienced": row["ts"]}
        why = null_why(row)
        if why:
            rec["null_why"] = why
        total += len(J.encode_line(rec))
    return total


def expand(rec, lookup):
    """A TUPLE record -> the source row. `lookup(id)` returns a shared block record (or None)."""
    b = rec["body"]
    row = {}
    scene = lookup(b["scene"])
    if scene is None:
        raise KeyError(b["scene"])
    row.update(scene["body"])
    for key, field in (("objects_state", "objects"), ("body_state", "body")):
        if b.get(key):
            blk = lookup(b[key])
            if blk is None:
                raise KeyError(b[key])
            row[field] = blk["body"][field]
    row.update(b["own"])
    return row


def tuples_to_json(view):
    """Current view -> {byte offset: source row}."""
    out = {}
    for rec in view.current.values():
        if rec.get("t") == "TUPLE/1" and view.kind.get(rec["id"]) == "block":
            out[rec["src"]["byte_start"]] = expand(rec, view.current.get)
    return out


def write_column_files(folder, recs, tuple_type_body):
    """The column files, laid out as the TUPLE_TYPE record says. Returns {file: bytes}."""
    layout = tuple_type_body["column_file"]
    cols = layout["columns"]
    rows = []
    tables = {"scene": [], "objects_state": [], "body_state": []}
    for r in recs:
        if r["t"] == "TUPLE/1":
            flat = {"id": r["id"], "scene": r["body"]["scene"], "objects_state": r["body"]["objects_state"],
                    "body_state": r["body"]["body_state"]}
            flat.update(r["body"]["own"])
            ordered = {c: flat[c] for c in cols if c in flat}
            for k in flat:
                if k not in ordered:
                    ordered[k] = flat[k]
            rows.append(ordered)
        else:
            kind = [k for k, t in BLOCK_TYPES.items() if t == r["t"]][0]
            tables[kind].append(dict({"id": r["id"]}, **r["body"]))
    sizes = {}
    for name, data in [(layout["file"], rows)] + [(layout["block_files"][k], v) for k, v in tables.items()]:
        raw = colfile.encode(data)
        with open(os.path.join(folder, name), "wb") as f:
            f.write(raw)
        sizes[name] = len(raw)
    return sizes


def read_column_tuples(folder, layout):
    """Column files -> {tuple id: source row}; the reverse of write_column_files."""
    def load(name):
        with open(os.path.join(folder, name), "rb") as f:
            return colfile.decode(f.read())
    blocks = {}
    for kind, name in layout["block_files"].items():
        for r in load(name):
            blocks[r["id"]] = {k: v for k, v in r.items() if k != "id"}
    out = {}
    for r in load(layout["file"]):
        row = dict(blocks[r["scene"]])
        if r.get("objects_state"):
            row.update(blocks[r["objects_state"]])
        if r.get("body_state"):
            row.update(blocks[r["body_state"]])
        row.update({k: v for k, v in r.items() if k not in ("id", "scene", "objects_state", "body_state")})
        out[r["id"]] = row
    return out


# ------------------------------------------------------------------ recompute derived fields; overlap findings

def check_mappings(located, mappings):
    """Recompute every stored derived value. Returns (counts per mapping, findings). A finding is a stored value
    that its recipe contradicts, or that its recipe cannot settle. Nothing is repaired."""
    counts, findings = {}, []
    for mid, body in sorted(mappings.items()):
        if not body.get("stored_in_tuple"):
            continue
        c = counts.setdefault(mid, {"agree": 0, "contradict": 0, "unsettled": 0, "absent": 0})
        for off, n, row in located:
            if body["output"] not in row:
                c["absent"] += 1
                continue
            outcome, computed = S.evaluate(body, row)
            c[outcome] += 1
            if outcome != "agree":
                extra = {"scene": split_row(row)[0]} if body["output"] in S.SCENE_KEYS else {}
                findings.append({"mapping": mid, "id": "tup:%d" % off, "field": body["output"], "outcome": outcome,
                                 "stored": row.get(body["output"]), "computed": computed,
                                 "inputs": {i: S._get(row, i) for i in body["inputs"]}, **extra})
    return counts, findings


def finding_records(findings, mappings):
    """Overlap findings -> relations by `script`. A contradiction is DISPUTED, an unsettled overlap is UNSETTLED;
    both carry an obstruction body (which records, which field, what each says, how far it reaches)."""
    out = []
    for f in findings:
        t = "DISPUTED/1" if f["outcome"] == "contradict" else "UNSETTLED/1"
        rid = "rel:%s:%s:%s" % (t.split("/")[0].lower(), f["mapping"].split(":")[1], f["id"])
        out.append({"k": "rel", "id": rid, "t": t, "by": "script", "via": VIA, "visibility": "lab",
                    "status": "candidate", "origin": "generated", "tier": "asserted",
                    "from": f["id"], "to": f["scene"] if "scene" in f else f["id"],
                    "claim_status": "disputed" if t.startswith("DISPUTED") else "proposed",
                    "body": {"obstruction": {
                        "records": sorted({f["id"], f.get("scene", f["id"])}), "field": f["field"],
                        "says": {"stored " + f["field"]: f["stored"], "inputs": f["inputs"],
                                 "recipe gives": f["computed"]},
                        "mapping": f["mapping"], "contract": mappings[f["mapping"]]["contract"],
                        "outcome": f["outcome"], "reach": "this one tuple"}}})
    return out
