"""DuX1 embedding records and array files (D-1130 change 3; memory-tiers plan 4.2).

An embedding is a record, not a column. It is a `block` of type EMBEDDING/1 whose body names the block it belongs
to, the space, the model and its version (two fields, so the model name carries no version tag the way the
placeholder `emb384_v1` did), and describes the vector it points at:

  block, space, model, version, dimension, dtype,
  normalised ("none" | "L2"), metric (how two vectors are compared: "cosine", "dot", "l2", ...),
  generated_at (seconds since the epoch), src ({"block": id, "seq": n}: the record and sequence number of the
  text or state that was embedded), file, row, sha (16 hex digits of SHA-256 of the row's bytes)

Vectors live in array files (`.dux1arr`): line 1 the text `DX1ARR 1`, line 2 a JSON header
`{"dtype":..., "dimension":..., "rows":...}`, then the rows, little-endian, row after row. A file with no such
magic is an older headerless `.f32` file and is read only when the caller states its dtype and dimension.
Standalone, stdlib only.
"""
import hashlib
import json
import os
import struct

TYPE = "EMBEDDING/1"
MAGIC = b"DX1ARR 1\n"
EXT = ".dux1arr"
DTYPES = {"float32": ("f", 4), "float64": ("d", 8), "float16": ("e", 2), "int8": ("b", 1)}
NORMALISED = ("none", "L2")
BODY_FIELDS = ("block", "space", "model", "version", "dimension", "dtype", "normalised", "metric",
               "generated_at", "src", "file", "row", "sha")


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def problems(rec):
    """What is wrong with one EMBEDDING/1 record: a missing field or a bad value. Empty list when complete."""
    body = rec.get("body")
    if not isinstance(body, dict):
        return ["embedding record has no body"]
    out = ["missing embedding field %r" % f for f in BODY_FIELDS if f not in body or body[f] in (None, "")]
    for f in ("block", "space", "model", "metric", "file"):
        if f in body and body[f] not in (None, "") and not isinstance(body[f], str):
            out.append("%r must be text" % f)
    if body.get("version") not in (None, "") and not (_is_int(body["version"]) or isinstance(body["version"], str)):
        out.append("'version' must be an integer or text")
    if "dimension" in body and body["dimension"] not in (None, "") and not (_is_int(body["dimension"]) and body["dimension"] > 0):
        out.append("'dimension' must be a positive integer")
    if "dtype" in body and body["dtype"] not in (None, "") and body["dtype"] not in DTYPES:
        out.append("'dtype' %r is not one of %s" % (body["dtype"], ", ".join(sorted(DTYPES))))
    if "normalised" in body and body["normalised"] not in (None, "") and body["normalised"] not in NORMALISED:
        out.append("'normalised' must be one of %s" % ", ".join(NORMALISED))
    if "generated_at" in body and body["generated_at"] not in (None, "") and not _is_num(body["generated_at"]):
        out.append("'generated_at' must be a number of seconds")
    if "row" in body and body["row"] not in (None, "") and not (_is_int(body["row"]) and body["row"] >= 0):
        out.append("'row' must be a non-negative integer")
    s = body.get("src")
    if s not in (None, "") and not (isinstance(s, dict) and isinstance(s.get("block"), str) and s["block"]
                                    and _is_int(s.get("seq"))):
        out.append("'src' must be {block: id, seq: n}")
    return out


def row_sha(raw):
    return hashlib.sha256(raw).hexdigest()[:16]


def embedding_record(block_id, src_seq, space, model, version, dimension, dtype, normalised, metric, generated_at,
                     file, row, raw, by="script", via="dux1/embedding", visibility="lab", origin="derived", **extra):
    """Build one embedding record. `raw` is the row's bytes, from which `sha` is taken. The id is derived from
    what the embedding is of: space, model, version and the block."""
    rec = {"k": "block", "id": "emb:%s:%s:%s:%s" % (space, model, version, block_id), "t": TYPE, "by": by, "via": via,
           "visibility": visibility, "origin": origin,
           "body": {"block": block_id, "space": space, "model": model, "version": version, "dimension": dimension,
                    "dtype": dtype, "normalised": normalised, "metric": metric, "generated_at": generated_at,
                    "src": {"block": block_id, "seq": src_seq}, "file": file, "row": row, "sha": row_sha(raw)}}
    rec.update(extra)
    return rec


# ------------------------------------------------------------------ array files
def write_array(path, dtype, dimension, rows):
    """Write an array file. `rows` is a list of equal-length number sequences. Returns each row's bytes."""
    code, size = DTYPES[dtype]
    raws = []
    for r in rows:
        if len(r) != dimension:
            raise ValueError("row has %d values, dimension is %d" % (len(r), dimension))
        raws.append(struct.pack("<%d%s" % (dimension, code), *r))
    head = json.dumps({"dtype": dtype, "dimension": dimension, "rows": len(raws)}, separators=(",", ":"))
    with open(path, "wb") as f:
        f.write(MAGIC + head.encode("utf-8") + b"\n")
        for raw in raws:
            f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    return raws


class Array:
    """An open array file. `legacy` is True for a headerless file read with a stated dtype and dimension."""

    def __init__(self, path, legacy=None):
        self.path = path
        with open(path, "rb") as f:
            first = f.readline()
            if first == MAGIC:
                h = json.loads(f.readline().decode("utf-8"))
                self.dtype, self.dimension, self.rows = h["dtype"], h["dimension"], h["rows"]
                self.base = f.tell()
                self.legacy = False
            else:
                if legacy is None:
                    raise ValueError("%s has no DX1ARR header; give legacy=(dtype, dimension) to read it" % path)
                self.dtype, self.dimension = legacy
                self.base = 0
                self.legacy = True
                self.rows = None
        self.code, self.size = DTYPES[self.dtype]
        self.row_bytes = self.dimension * self.size
        total = os.path.getsize(path) - self.base
        if self.legacy:
            self.rows = total // self.row_bytes
        if total != self.rows * self.row_bytes:
            raise ValueError("%s: header says %d rows of %d bytes, file holds %d bytes after the header"
                             % (path, self.rows, self.row_bytes, total))

    def raw(self, i):
        if not 0 <= i < self.rows:
            raise IndexError("row %d of %d" % (i, self.rows))
        with open(self.path, "rb") as f:
            f.seek(self.base + i * self.row_bytes)
            return f.read(self.row_bytes)

    def row(self, i):
        return struct.unpack("<%d%s" % (self.dimension, self.code), self.raw(i))


def vector(folder, rec, legacy=None):
    """The vector an embedding record points at, checked against the record's own dimension, dtype and sha."""
    b = rec["body"]
    arr = Array(os.path.join(folder, b["file"]), legacy=legacy)
    if (arr.dtype, arr.dimension) != (b["dtype"], b["dimension"]):
        raise ValueError("%s: array is %s x %d, record says %s x %d"
                         % (rec["id"], arr.dtype, arr.dimension, b["dtype"], b["dimension"]))
    raw = arr.raw(b["row"])
    if row_sha(raw) != b["sha"]:
        raise ValueError("%s: row checksum differs from the record" % rec["id"])
    return struct.unpack("<%d%s" % (arr.dimension, arr.code), raw)


def recall(view, block_id, space, reader="lab"):
    """The recall door for embeddings: the embeddings of one block in one NAMED space. Two embeddings of the
    same block under different models are different spaces and never answer for each other. Same answer
    vocabulary as the Door: unique, multiple (same space, several models or versions), insufficient."""
    items = [r for r in view.by_type("EMBEDDING")
             if r.get("body", {}).get("block") == block_id and r["body"].get("space") == space
             and (reader == "lab" or r.get("visibility") == "du")]
    items.sort(key=lambda r: (r["body"].get("generated_at") or 0, r["id"]))
    status = "insufficient" if not items else ("unique" if len(items) == 1 else "multiple")
    return {"status": status, "items": items}
