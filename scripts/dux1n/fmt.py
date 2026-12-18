"""DuX1 N1 byte layout (spec 4.2): tail header and frames, segment header / footer / trailer, the SEGMENTS
directory, blocked zstd streams, vector file headers, the pair filter. Little-endian throughout."""
import bisect
import hashlib
import os
import struct

import numpy as np
import xxhash
from compression import zstd

TAIL_MAGIC = b"DX1T\r\n\x1a\n"
SEG_MAGIC = b"DX1S\r\n\x1a\n"
VEC_MAGIC = b"DX1V\r\n\x1a\n"
DIR_MAGIC = b"DX1D\r\n\x1a\n"
END_MAGIC = b"DX1E"
SYNC = b"DXF1"
TAIL_HDR, FRAME_HDR, SEG_HDR, TRAILER, FOOT_ENTRY, DIR_HDR, DIR_ENTRY, VEC_HDR = 96, 24, 128, 64, 48, 64, 160, 64
MAX_PAYLOAD = 16 * 1024 * 1024
BLOCK_RAW = 65536
ZSTD_LEVEL = 10
COLD_LEVEL = 19
DICT_SIZE = 112 * 1024
DICT_MIN_ITEMS = 10000

CODEC_RAW, CODEC_BLOCKED, CODEC_BYTES = 0, 1, 2
SET_ROWLIST, SET_BITS = 1, 2
DTYPES = {1: "<u1", 2: "<u2", 3: "<u4", 4: "<u8", 5: "<i4", 6: "<f4", 7: "<f8"}
DTYPE_CODE = {np.dtype(v).str: k for k, v in DTYPES.items()}
DTYPE_CODE[np.dtype("u1").str] = 1


class FormatError(IOError):
    pass


def x64(b):
    return xxhash.xxh3_64_intdigest(b)


def sha(b):
    return hashlib.sha256(b).digest()


def align64(n):
    return (n + 63) & ~63


# ------------------------------------------------------------------ tail (4.2.2)

def tail_header(uuid, first_seq, chain):
    h = struct.pack("<8sHHI16sQII32sQ", TAIL_MAGIC, 1, 0, TAIL_HDR, uuid, first_seq, 1, 0, chain, 0)
    return h + struct.pack("<Q", x64(h))


def parse_tail_header(b):
    if len(b) < TAIL_HDR or b[:8] != TAIL_MAGIC or struct.unpack_from("<Q", b, 88)[0] != x64(b[:88]):
        raise FormatError("tail header damaged")
    _, major, minor, hl, uuid, first_seq, codec, _, chain, _ = struct.unpack_from("<8sHHI16sQII32sQ", b, 0)
    if major != 1 or hl != TAIL_HDR or codec != 1:
        raise FormatError("tail format not understood (major %d, codec %d)" % (major, codec))
    return uuid, first_seq, chain


def frame(seq, payload):
    mid = struct.pack("<IQ", len(payload), seq)
    return SYNC + mid + struct.pack("<Q", x64(mid + payload)) + payload


def _frame_at(buf, off, want_seq=None):
    """(payload, seq, next_offset) if a whole valid frame starts at `off`, else None."""
    if off + FRAME_HDR > len(buf) or buf[off:off + 4] != SYNC:
        return None
    L, seq = struct.unpack_from("<IQ", buf, off + 4)
    if L < 1 or L > MAX_PAYLOAD or off + FRAME_HDR + L > len(buf):
        return None
    if want_seq is not None and seq != want_seq:
        return None
    payload = buf[off + FRAME_HDR:off + FRAME_HDR + L]
    if struct.unpack_from("<Q", buf, off + 16)[0] != x64(buf[off + 4:off + 16] + payload):
        return None
    return payload, seq, off + FRAME_HDR + L


class TailRead:
    """Result of reading one tail file. state: 'ok', 'torn' (nothing valid after the failure) or 'damaged'."""
    __slots__ = ("path", "uuid", "first_seq", "chain", "payloads", "state", "good_end", "size")


def read_tail(path):
    with open(path, "rb") as f:
        buf = f.read()
    r = TailRead()
    r.path, r.size = path, len(buf)
    r.uuid, r.first_seq, r.chain = parse_tail_header(buf)
    r.payloads, r.state = [], "ok"
    off, seq = TAIL_HDR, r.first_seq
    while off < len(buf):
        got = _frame_at(buf, off, seq)
        if got is None:
            r.state = "torn"
            p = buf.find(SYNC, off + 1)
            while p != -1:
                if _frame_at(buf, p) is not None:
                    r.state = "damaged"
                    break
                p = buf.find(SYNC, p + 1)
            break
        r.payloads.append(got[0])
        off = got[2]
        seq += 1
    r.good_end = off
    return r


# ------------------------------------------------------------------ segment (4.2.4)

def seg_header(uuid, segno, n_rows, seq_lo, rid_base, n_new, t_min, t_max, pair_codec, flags, dict_id, n_links,
               n_ends, n_readings):
    h = struct.pack("<8sHHI16sIIQQIIddBBBBIIIII16s", SEG_MAGIC, 1, 0, SEG_HDR, uuid, segno, n_rows, seq_lo,
                    seq_lo + n_rows - 1, rid_base, n_new, t_min, t_max, 1, SET_ROWLIST, pair_codec, flags, dict_id,
                    n_links, n_ends, n_readings, 1, b"")
    return h + struct.pack("<Q", x64(h))


def parse_seg_header(b):
    if len(b) < SEG_HDR or bytes(b[:8]) != SEG_MAGIC or struct.unpack_from("<Q", b, 120)[0] != x64(bytes(b[:120])):
        raise FormatError("segment header damaged")
    v = struct.unpack_from("<8sHHI16sIIQQIIddBBBBIIIII16s", b, 0)
    if v[1] != 1:
        raise FormatError("segment format major %d not understood" % v[1])
    keys = ("magic", "major", "minor", "hlen", "uuid", "segno", "n_rows", "seq_lo", "seq_hi", "rid_base", "n_new",
            "t_min", "t_max", "text_codec", "set_codec", "pair_codec", "flags", "dict_id", "n_links", "n_ends",
            "n_readings", "n_units", "zero")
    return dict(zip(keys, v))


def foot_entry(sid, codec, dtype, cls, key, offset, stored_len, raw_len, h):
    return struct.pack("<HHHHIIQQQQ", sid, codec, dtype, cls, key, 0, offset, stored_len, raw_len, h)


def parse_footer(b, n):
    out = []
    for i in range(n):
        sid, codec, dtype, cls, key, _, off, slen, rlen, h = struct.unpack_from("<HHHHIIQQQQ", b, i * FOOT_ENTRY)
        out.append({"id": sid, "codec": codec, "dtype": dtype, "class": cls, "key": key, "offset": off,
                    "stored_len": slen, "raw_len": rlen, "hash": h})
    return out


def trailer(footer_offset, footer, n_sections, content_hash):
    return struct.pack("<QII32s4s4sQ", footer_offset, len(footer), n_sections, content_hash, b"", END_MAGIC, x64(footer))


def parse_trailer(b):
    fo, fl, ns, ch, _, magic, fh = struct.unpack("<QII32s4s4sQ", bytes(b))
    if magic != END_MAGIC:
        raise FormatError("segment trailer damaged")
    return fo, fl, ns, ch, fh


# ------------------------------------------------------------------ SEGMENTS directory and chain (4.2.9)

def dir_header(uuid):
    h = struct.pack("<8sHHI16s24s", DIR_MAGIC, 1, 0, DIR_ENTRY, uuid, b"")
    return h + struct.pack("<Q", x64(h))


def dir_entry(e):
    b = struct.pack("<IIQQIIdd32s32s32s8s", e["segno"], e["n_rows"], e["seq_lo"], e["seq_hi"], e["rid_base"],
                    e["n_new"], e["t_min"], e["t_max"], e["content_hash"], e["chain"], e["file_hash"], b"")
    return b + struct.pack("<Q", x64(b))


def read_dir(path):
    """(uuid, entries, good_len, problem). Stops at the first short or failing entry (4.3.6)."""
    with open(path, "rb") as f:
        buf = f.read()
    if len(buf) < DIR_HDR or buf[:8] != DIR_MAGIC or struct.unpack_from("<Q", buf, 56)[0] != x64(buf[:56]):
        raise FormatError("SEGMENTS header damaged")
    uuid = buf[16:32]
    entries, off, problem = [], DIR_HDR, None
    keys = ("segno", "n_rows", "seq_lo", "seq_hi", "rid_base", "n_new", "t_min", "t_max", "content_hash", "chain",
            "file_hash")
    while off < len(buf):
        b = buf[off:off + DIR_ENTRY]
        if len(b) < DIR_ENTRY or struct.unpack_from("<Q", b, 152)[0] != x64(b[:152]):
            problem = "SEGMENTS entry %d short or fails its checksum" % (len(entries) + 1)
            break
        entries.append(dict(zip(keys, struct.unpack_from("<IIQQIIdd32s32s32s", b, 0))))
        off += DIR_ENTRY
    return uuid, entries, off, problem


def chain0(uuid):
    return sha(b"DuX1-N1" + uuid)


def chain_next(prev, content_hash, seq_lo, seq_hi):
    return sha(prev + content_hash + struct.pack("<QQ", seq_lo, seq_hi))


# ------------------------------------------------------------------ blocked stream

def blocked_encode(items, zdict=None, level=ZSTD_LEVEL):
    """(stream bytes, item offsets list of len n+1). A block closes at the first item boundary at or past 64 KiB."""
    offs, blocks, cur, size, total = [0], [], [], 0, 0
    for it in items:
        cur.append(it)
        size += len(it)
        total += len(it)
        offs.append(total)
        if size >= BLOCK_RAW:
            blocks.append(b"".join(cur))
            cur, size = [], 0
    if cur:
        blocks.append(b"".join(cur))
    raw_start, stored_start, frames = [0], [0], []
    for b in blocks:
        z = zstd.compress(b, level=level, zstd_dict=zdict)
        frames.append(z)
        raw_start.append(raw_start[-1] + len(b))
        stored_start.append(stored_start[-1] + len(z))
    n = len(blocks)
    head = struct.pack("<II", n, 0) + np.array(raw_start, "<u8").tobytes() + np.array(stored_start, "<u8").tobytes()
    return head + b"".join(frames), offs


class Blocked:
    """Reader over one blocked stream held in a buffer (a memory map). Blocks are decompressed once and kept."""

    def __init__(self, buf, zdict=None):
        self.buf, self.zdict = buf, zdict
        self.n = struct.unpack_from("<I", buf, 0)[0]
        self.raw_start = np.frombuffer(buf, "<u8", self.n + 1, 8)
        self.stored_start = np.frombuffer(buf, "<u8", self.n + 1, 8 + 8 * (self.n + 1))
        self.base = 8 + 16 * (self.n + 1)
        self.cache = {}
        self._rs = None

    def block(self, b):
        got = self.cache.get(b)
        if got is None:
            s, e = int(self.stored_start[b]), int(self.stored_start[b + 1])
            got = zstd.decompress(bytes(self.buf[self.base + s:self.base + e]), zstd_dict=self.zdict)
            if len(self.cache) >= 64:
                self.cache.pop(next(iter(self.cache)))
            self.cache[b] = got
        return got

    def items(self, off, idx):
        """Items `idx` (array) given the item offset array `off`. Each block is decompressed once."""
        idx = np.asarray(idx, dtype=np.int64)
        if not len(idx):
            return []
        lo, hi = off[idx].astype(np.int64), off[idx + 1].astype(np.int64)
        blk = np.searchsorted(self.raw_start, lo, side="right") - 1
        base = self.raw_start[blk].astype(np.int64)
        lo, hi = (lo - base).tolist(), (hi - base).tolist()
        out, last, data = [], -1, b""
        for b, s, e in zip(blk.tolist(), lo, hi):
            if b != last:
                data, last = self.block(b), b
            out.append(data[s:e])
        return out

    def item(self, lo, hi):
        """One item given its raw offsets."""
        b = min(bisect.bisect_right(self._starts(), lo), self.n) - 1
        base = self._starts()[b]
        return self.block(b)[lo - base:hi - base]

    def _starts(self):
        if self._rs is None:
            self._rs = self.raw_start.tolist()
        return self._rs

    def all(self):
        return b"".join(self.block(b) for b in range(self.n))


# ------------------------------------------------------------------ sets and the pair filter (4.2.8)

def set_encode(members, universe):
    """(codec, bytes) for a sorted u32 member array: the smaller of row list and packed bits."""
    members = np.asarray(members, "<u4")
    if len(members) * 32 < universe:
        return SET_ROWLIST, members.tobytes()
    bits = np.zeros((universe + 7) // 8, "u1")
    np.bitwise_or.at(bits, members >> 3, (1 << (members & 7)).astype("u1"))
    return SET_BITS, bits.tobytes()


def splitmix64(x):
    with np.errstate(over="ignore"):
        z = x.astype(np.uint64) + np.uint64(0x9E3779B97F4A7C15)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        return z ^ (z >> np.uint64(31))


def pair_keys(a, b, rater):
    """Filter keys for arrays of rid pairs and one rater string."""
    a, b = np.atleast_1d(np.asarray(a, np.uint64)), np.atleast_1d(np.asarray(b, np.uint64))
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    return splitmix64((hi << np.uint64(32)) | lo) ^ np.uint64(x64(rater.encode("utf-8")))


def _probes(keys, m):
    h1 = keys & np.uint64(0xFFFFFFFF)
    h2 = (keys >> np.uint64(32)) | np.uint64(1)
    i = np.arange(7, dtype=np.uint64)
    return (h1[:, None] + i[None, :] * h2[:, None]) & np.uint64(m - 1)


def bloom_build(keys):
    keys = np.asarray(keys, np.uint64)
    m = 512
    while m < 10 * len(keys):
        m *= 2
    bits = np.zeros(m // 8, "u1")
    if len(keys):
        p = _probes(keys, m).ravel()
        np.bitwise_or.at(bits, (p >> np.uint64(3)).astype(np.int64), (1 << (p & np.uint64(7)).astype(np.int64)).astype("u1"))
    return bits


def bloom_test(bits, keys):
    """Bool array: might each key be in the filter."""
    keys = np.atleast_1d(np.asarray(keys, np.uint64))
    p = _probes(keys, len(bits) * 8)
    got = (bits[(p >> np.uint64(3)).astype(np.int64)] >> (p & np.uint64(7)).astype("u1")) & 1
    return got.all(axis=1)


# ------------------------------------------------------------------ vector files (4.2.9)

def space16(space):
    return "%016x" % x64(space.encode("utf-8"))


def vec_file(codec, dim, segno, space, vrow, vof, mat):
    """Bytes of a vector file. codec 1 = q8 (scale, norm, int8), 2 = f32. Sections are 64-byte aligned."""
    n = len(vrow)
    h = struct.pack("<8sHHHHIII4sQ16s", VEC_MAGIC, 1, 0, codec, 0, dim, n, segno, b"", x64(space.encode("utf-8")), b"")
    parts = [np.asarray(vrow, "<u4").tobytes(), np.asarray(vof, "<u4").tobytes()]
    mat = np.asarray(mat, "<f4").reshape(n, dim)
    if codec == 2:
        parts.append(mat.tobytes())
    else:
        scale = np.abs(mat).max(axis=1) if n else np.zeros(0, "<f4")
        safe = np.where(scale > 0, scale, 1).astype("<f4")
        q = np.rint(mat / safe[:, None] * 127).astype("i1")
        parts += [scale.astype("<f4").tobytes(), np.linalg.norm(mat.astype("f8"), axis=1).astype("<f4").tobytes(), q.tobytes()]
    out = bytearray(h + struct.pack("<Q", x64(h)))
    for p in parts:
        out += b"\0" * (align64(len(out)) - len(out))
        out += p
    return bytes(out)


def read_vec_file(path):
    """(dim, vrow, vof, f32 matrix) of an f32 file, or (dim, vrow, vof, scale, norm, q) of a q8 file."""
    with open(path, "rb") as f:
        buf = f.read()
    if buf[:8] != VEC_MAGIC or struct.unpack_from("<Q", buf, 56)[0] != x64(buf[:56]):
        raise FormatError("vector file header damaged: %s" % path)
    _, _, _, codec, _, dim, n, segno, _, sh, _ = struct.unpack_from("<8sHHHHIII4sQ16s", buf, 0)
    off = VEC_HDR
    out = []
    shapes = [("<u4", n), ("<u4", n)] + ([("<f4", n * dim)] if codec == 2 else [("<f4", n), ("<f4", n), ("i1", n * dim)])
    for dt, cnt in shapes:
        off = align64(off)
        out.append(np.frombuffer(buf, dt, cnt, off))
        off += cnt * np.dtype(dt).itemsize
    out[-1] = out[-1].reshape(n, dim)
    return (dim,) + tuple(out)


def fsync_file(f):
    f.flush()
    os.fsync(f.fileno())
