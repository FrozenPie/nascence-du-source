"""DuX1 column file (.dux1col): rows of JSON objects stored column by column, lossless.

Layout: magic line b"DUX1COL1\\n" (old b"JDUCOL1\\n" still reads), 8-byte little-endian header length, header JSON, then zlib blobs.
Each column records for every row whether the key was missing, null or present, so decode gives back rows that
are parsed-equal to the input. A column whose values are all objects is split into child columns (two levels).
Encodings: f64, i64, dict (few distinct values, u16/u32 codes), text (JSON array). Stdlib only.
"""
import json
import struct
import sys
import zlib
from array import array

MAGIC = b"DUX1COL1\n"
OLD_MAGIC = b"JDUCOL1\n"          # pre-rename column files still read


def _magic(data):
    """The magic line a column file starts with (new or old), or None."""
    for m in (MAGIC, OLD_MAGIC):
        if data.startswith(m):
            return m
    return None


_MISSING = object()


def _canon(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class _Enc:
    def __init__(self):
        self.blobs = bytearray()

    def put(self, raw):
        z = zlib.compress(bytes(raw), 6)
        off = len(self.blobs)
        self.blobs += z
        return [off, len(z)]

    def strings(self, vals, as_json):
        distinct = {}
        for s in vals:
            if s not in distinct:
                distinct[s] = len(distinct)
        if len(distinct) <= 65535 and len(distinct) * 2 <= max(len(vals), 2):
            code = "H" if len(distinct) <= 65535 else "I"
            arr = array(code, [distinct[s] for s in vals])
            return {"enc": "dict", "json": as_json, "code": code,
                    "dict": self.put(json.dumps(list(distinct), ensure_ascii=False).encode("utf-8")),
                    "codes": self.put(_le(arr))}
        return {"enc": "text", "json": as_json,
                "data": self.put(json.dumps(vals, ensure_ascii=False).encode("utf-8"))}

    def col(self, vals, depth):
        states = bytes(0 if v is _MISSING else (1 if v is None else 2) for v in vals)
        present = [v for v in vals if v is not _MISSING and v is not None]
        meta = {"n": len(vals)}
        if len(present) != len(vals):
            meta["states"] = self.put(states)
        kinds = {type(v) for v in present}
        if not present:
            meta["enc"] = "none"
        elif kinds == {dict} and depth < 2:
            keys = []
            for d in present:
                for k in d:
                    if k not in keys:
                        keys.append(k)
            meta["enc"] = "struct"
            meta["keys"] = keys
            meta["children"] = [self.col([d.get(k, _MISSING) for d in present], depth + 1) for k in keys]
        elif kinds == {float}:
            meta["enc"] = "f64"
            meta["data"] = self.put(_le(array("d", present)))
        elif kinds == {int} and all(-2 ** 63 <= v < 2 ** 63 for v in present):
            meta["enc"] = "i64"
            meta["data"] = self.put(_le(array("q", present)))
        elif kinds == {str}:
            meta.update(self.strings(present, False))
        else:
            meta.update(self.strings([_canon(v) for v in present], True))
        return meta


def _le(arr):
    if sys.byteorder != "little":
        arr = array(arr.typecode, arr)
        arr.byteswap()
    return arr.tobytes()


def _arr(code, raw):
    a = array(code)
    a.frombytes(raw)
    if sys.byteorder != "little":
        a.byteswap()
    return a


def encode(rows):
    """rows: list of dicts. Returns the column file as bytes."""
    e = _Enc()
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    cols = [e.col([r.get(k, _MISSING) for r in rows], 0) for k in keys]
    head = json.dumps({"dux1col": 1, "rows": len(rows), "keys": keys, "cols": cols},
                      ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return MAGIC + struct.pack("<Q", len(head)) + head + bytes(e.blobs)


def _dec_col(meta, blobs):
    def get(ref):
        return zlib.decompress(blobs[ref[0]:ref[0] + ref[1]])
    n = meta["n"]
    enc = meta["enc"]
    if enc == "none":
        present = []
    elif enc == "struct":
        kids = [_dec_col(c, blobs) for c in meta["children"]]
        m = meta["children"][0]["n"] if kids else None
        if m is None:
            m = n if "states" not in meta else get(meta["states"]).count(2)
        present = []
        for i in range(m):
            d = {}
            for k, kid in zip(meta["keys"], kids):
                if kid[i] is not _MISSING:
                    d[k] = kid[i]
            present.append(d)
    elif enc == "f64":
        present = list(_arr("d", get(meta["data"])))
    elif enc == "i64":
        present = list(_arr("q", get(meta["data"])))
    elif enc == "dict":
        words = json.loads(get(meta["dict"]).decode("utf-8"))
        present = [words[c] for c in _arr(meta["code"], get(meta["codes"]))]
        if meta["json"]:
            cache = {w: json.loads(w) for w in words}
            present = [json.loads(w) if isinstance(cache[w], (dict, list)) else cache[w] for w in present]
    else:
        present = json.loads(get(meta["data"]).decode("utf-8"))
        if meta["json"]:
            present = [json.loads(s) for s in present]
    if "states" not in meta:
        return present
    out = []
    it = iter(present)
    for s in get(meta["states"]):
        out.append(_MISSING if s == 0 else (None if s == 1 else next(it)))
    return out


def decode(data):
    """Column file bytes -> list of row dicts."""
    if _magic(data) is None:
        raise ValueError("not a dux1col file")
    (hl,) = struct.unpack("<Q", data[len(_magic(data)):len(_magic(data)) + 8])
    start = len(_magic(data)) + 8
    head = json.loads(data[start:start + hl].decode("utf-8"))
    blobs = data[start + hl:]
    cols = [_dec_col(c, blobs) for c in head["cols"]]
    rows = []
    for i in range(head["rows"]):
        r = {}
        for k, col in zip(head["keys"], cols):
            if col[i] is not _MISSING:
                r[k] = col[i]
        rows.append(r)
    return rows


def decode_columns(data, names):
    """Only the named top-level columns: {name: list of values, with None where the key was missing}.
    The other columns are not decompressed."""
    (hl,) = struct.unpack("<Q", data[len(_magic(data)):len(_magic(data)) + 8])
    start = len(_magic(data)) + 8
    head = json.loads(data[start:start + hl].decode("utf-8"))
    blobs = memoryview(data)[start + hl:]
    out = {}
    for k, c in zip(head["keys"], head["cols"]):
        if k in names:
            out[k] = [None if v is _MISSING else v for v in _dec_col(c, blobs)]
    return out


def column_names(data):
    (hl,) = struct.unpack("<Q", data[len(_magic(data)):len(_magic(data)) + 8])
    head = json.loads(data[len(_magic(data)) + 8:len(_magic(data)) + 8 + hl].decode("utf-8"))
    out = []
    for k, c in zip(head["keys"], head["cols"]):
        if c["enc"] == "struct":
            out += ["%s.%s" % (k, kk) for kk in c["keys"]]
        else:
            out.append(k)
    return out
