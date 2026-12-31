"""The N1 reader engine (spec 4.2.10, 4.5). One `Engine` serves both views; whether it is the Du engine is fixed
when it is built and every row set passes through `_admit` before a column, REST block or vector is read.

Read paths over sealed segments are numpy operations on memory-mapped arrays; the only Python loops are over
segments and over the rows being returned. The live tail is decoded once into the same arrays (encode.encode).

J-5951: three lookups no longer walk every segment. The engine builds, on first use and in memory only (nothing on
disk changes), an id dictionary, a link table with its reverse index, and a readings-about index across all of its
units (`_merge_ids`, `_merge_links`, `_merge_reads`), plus a per-sequence-number Du bit (`_merge_duseq`). The
per-segment code is kept (`_rids_scan`, `_links_scan`, `_reading_hits_scan`, `_admit_seqs_scan`): it answers when
`Engine.merged` is False, when a column a merged index needs is damaged, and for a link with an end in another
volume. A test holds the two paths to the same answers."""
import base64
import bisect
import json
import logging
import mmap
import os
import struct

import numpy as np
from compression import zstd

from . import fmt
from .encode import SECTIONS, SET_DU, SET_KIND, SET_RATER, SET_TYPE, SID_PAIR, SID_SET, encode, render
from .jcs import canon_jcs
from .model import (CONF_ABSENT, EXT_SCHEME, KIND_CODE, LINK_TYPE, MEMBER_OF, N_ABSENT, NUMKINDS, SOURCE, TypeRegistry,
                    current_weight)

log = logging.getLogger("dux1n")
EMPTY_U4 = np.zeros(0, "<u4")


class SegmentDamaged(IOError):
    """A sealed block failed its checksum. Carries the segment number and the section."""

    def __init__(self, segno, section, path):
        IOError.__init__(self, "segment %d damaged in section %s (%s)" % (segno, section, path))
        self.segno, self.section, self.path = segno, section, path


class Rows:
    """A result: parallel numpy arrays, one entry per returned row. Nothing is combined across raters."""

    def __init__(self, **cols):
        self.__dict__.update(cols)
        self._n = len(next(iter(cols.values()))) if cols else 0

    def __len__(self):
        return self._n

    def cols(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith("_")}


def _cat(parts, dtype):
    parts = [p for p in parts if len(p)]
    return np.concatenate(parts) if parts else np.zeros(0, dtype)


def _find(col, x):
    """`col.searchsorted(x)` with the needle cast to the column's own type. Given a needle of another type (a Python
    int, an int64 array) numpy first copies the whole column to a common type, on every call: measured 48
    microseconds for a column of 100,000 u4 entries and 1.7 ms for a million, against 1.3 microseconds (J-5951)."""
    return col.searchsorted(np.asarray(x).astype(col.dtype, copy=False))


def _order_by(keys):
    """Stable argsort of a u4 array, as u4 indexes: sort (key, position) packed in one u64 (no argsort needed)."""
    packed = (keys.astype(np.uint64) << np.uint64(32)) | np.arange(len(keys), dtype=np.uint64)
    packed.sort()
    return (packed & np.uint64(0xFFFFFFFF)).astype("<u4")


class _Unit:
    seq_lo = n_rows = rid_base = n_new = segno = 0
    resolve = None                       # set by the engine: rids -> id strings across the whole volume

    def name_code(self, s):
        if self._ncode is None:
            self._ncode = {n: i for i, n in enumerate(self.names)}
        return self._ncode.get(s)

    def names_arr(self):
        if self._narr is None:
            self._narr = np.array(self.names, dtype=object)
        return self._narr

    def set_has(self, cls, key, idx):
        s = self._set(cls, key)
        if s is None:
            return np.zeros(len(idx), bool)
        if s[0] == "rows":
            m = s[1]
            if not len(m):
                return np.zeros(len(idx), bool)
            p = np.minimum(_find(m, idx), len(m) - 1)
            return m[p] == idx
        idx = np.asarray(idx, np.int64)
        return ((s[1][idx >> 3] >> (idx & 7).astype("u1")) & 1).astype(bool)

    def set_members(self, cls, key):
        s = self._set(cls, key)
        if s is None:
            return EMPTY_U4
        if s[0] == "rows":
            return s[1]
        return np.flatnonzero(np.unpackbits(s[1], bitorder="little")[:s[2]]).astype("<u4")

    def du_mask(self, rows):
        return self.set_has(SET_DU, 0, rows)

    def find(self, hashes):
        """Candidate rid (0 = none) in this unit's id dictionary for each u64 hash."""
        H = self.a("ID_HASH")
        if not len(H):
            return np.zeros(len(hashes), "<u4")
        p = np.minimum(np.searchsorted(H, hashes), len(H) - 1)
        return np.where(H[p] == hashes, self.a("ID_HASH_RID")[p], 0).astype("<u4")

    def records(self, rows):
        return render(self, rows)

    def lines(self, rows):
        return [canon_jcs(r).encode("utf-8") for r in self.records(rows)]


class SegmentUnit(_Unit):
    """One sealed segment, memory-mapped. A section's checksum is verified the first time it is used."""

    def __init__(self, vol_path, path, expect=None, use_mmap=True):
        self.vol_path, self.path = vol_path, path
        self._f = open(path, "rb")
        if use_mmap:
            self._mm = mmap.mmap(self._f.fileno(), 0, access=mmap.ACCESS_READ)
        else:                                # the seal-time check reads the temporary file without mapping it
            self._mm = self._f.read()
            self._f.close()
        mm = self._mm
        self._cache, self._setc, self._ok = {}, {}, set()
        self._names = self._ncode = self._narr = self._zd = self._vec = None
        try:
            self.head = h = fmt.parse_seg_header(mm[:fmt.SEG_HDR])
        except fmt.FormatError:
            self.close()
            raise SegmentDamaged(expect["segno"] if expect else 0, "header", path)
        self.segno, self.n_rows, self.seq_lo = h["segno"], h["n_rows"], h["seq_lo"]
        self.rid_base, self.n_new = h["rid_base"], h["n_new"]
        try:
            fo, fl, ns, self.content_hash, fh = fmt.parse_trailer(mm[len(mm) - fmt.TRAILER:])
            footer = mm[fo:fo + fl]
            if fmt.x64(footer) != fh or fl != ns * fmt.FOOT_ENTRY:
                raise fmt.FormatError("footer")
        except (fmt.FormatError, struct.error):
            self.close()
            raise SegmentDamaged(self.segno, "footer", path)
        self.footer_offset = fo
        self.entries = fmt.parse_footer(footer, ns)
        self._by_sid, self._sets = {}, {}
        for e in self.entries:
            if e["id"] == SID_SET:
                self._sets[(e["class"], e["key"])] = e
            else:
                self._by_sid[e["id"]] = e
        self._aux = {}

    def _bytes(self, e, label):
        off, ln = e["offset"], e["stored_len"]
        if off not in self._ok:
            if fmt.x64(self._mm[off:off + ln]) != e["hash"]:
                raise SegmentDamaged(self.segno, label, self.path)
            self._ok.add(off)
        return off, ln

    def a(self, name):
        got = self._cache.get(name)
        if got is None:
            sid, dt = SECTIONS[name]
            e = self._by_sid[sid]
            off, ln = self._bytes(e, name)
            if dt is None:
                got = memoryview(self._mm)[off:off + ln]
            else:
                got = np.frombuffer(self._mm, dt, ln // np.dtype(dt).itemsize, off)
            self._cache[name] = got
        return got

    def _zdict(self):
        if self.head["dict_id"] and self._zd is None:
            with open(os.path.join(self.vol_path, "dict", "%08d.zdict" % self.head["dict_id"]), "rb") as f:
                self._zd = zstd.ZstdDict(f.read())
        return self._zd

    def _blocked(self, name):
        got = self._cache.get("B" + name)
        if got is None:
            got = self._cache["B" + name] = fmt.Blocked(self.a(name), self._zdict())
        return got

    @property
    def names(self):
        if self._names is None:
            off, raw = self.a("NAMES_OFF").tolist(), bytes(self.a("NAMES"))
            self._names = [raw[off[i]:off[i + 1]].decode("utf-8") for i in range(len(off) - 1)]
        return self._names

    def aux_obj(self, i):
        got = self._aux.get(i)
        if got is None:
            off = self.a("AUX_OFF")
            got = self._aux[i] = bytes(self.a("AUX")[int(off[i]):int(off[i + 1])])
        return json.loads(got)

    def rest_items(self, rows):
        return self._blocked("REST").items(self.a("REST_OFF"), rows)

    def own_ids(self, rids):
        idx = np.asarray(rids, np.int64) - self.rid_base
        return [b.decode("utf-8") for b in self._blocked("ID_STREAM").items(self.a("ID_OFF"), idx)]

    def own_id(self, rid):
        """One id string (the single-id lookup; no array work)."""
        off, i = self.a("ID_OFF"), rid - self.rid_base
        return self._blocked("ID_STREAM").item(int(off[i]), int(off[i + 1])).decode("utf-8")

    def _set(self, cls, key):
        k = (cls, key)
        if k not in self._setc:
            e = self._sets.get(k)
            if e is None:
                self._setc[k] = None
            else:
                off, ln = self._bytes(e, "set %d/%d" % k)
                if e["codec"] == fmt.SET_ROWLIST:
                    self._setc[k] = ("rows", np.frombuffer(self._mm, "<u4", ln // 4, off))
                elif e["codec"] == fmt.SET_BITS:
                    universe = self.head["n_readings"] if cls == SET_RATER else self.n_rows
                    self._setc[k] = ("bits", np.frombuffer(self._mm, "u1", ln, off), universe)
                else:
                    self._setc[k] = None                 # unknown codec: that set is unavailable, not the file
        return self._setc[k]

    def set_keys(self, cls):
        return sorted(k for c, k in self._sets if c == cls)

    def pair_maybe(self, keys):
        h = self.head
        if h["pair_codec"] != 1 or h["flags"] & 1 or SID_PAIR not in self._by_sid:
            return True
        if "PAIR" not in self._cache:
            e = self._by_sid[SID_PAIR]
            off, ln = self._bytes(e, "PAIR")
            self._cache["PAIR"] = np.frombuffer(self._mm, "u1", ln, off)
        return bool(fmt.bloom_test(self._cache["PAIR"], keys).any())

    def vec_b64(self, space, row):
        if self._vec is None:
            self._vec = {}
        got = self._vec.get(space)
        if got is None:
            p = os.path.join(self.vol_path, "cold", "%08d.%s.f32" % (self.segno, fmt.space16(space)))
            got = self._vec[space] = fmt.read_vec_file(p)
        dim, vrow, vof, mat = got
        i = int(_find(vrow, row))
        return base64.b64encode(mat[i].tobytes()).decode("ascii")

    def verify_sections(self):
        """Names of sections whose stored bytes fail their checksum."""
        bad = []
        for e in self.entries:
            if fmt.x64(self._mm[e["offset"]:e["offset"] + e["stored_len"]]) != e["hash"]:
                bad.append("set %d/%d" % (e["class"], e["key"]) if e["id"] == SID_SET else
                           {v[0]: k for k, v in SECTIONS.items()}.get(e["id"], "section %d" % e["id"]))
        return bad

    def file_hash(self):
        return fmt.sha(self._mm[:len(self._mm) - fmt.TRAILER])

    def close(self):
        self._cache.clear()
        self._setc.clear()
        self._vec = None
        self._names = self._narr = None
        if isinstance(self._mm, mmap.mmap):
            try:
                self._mm.close()
            except (BufferError, ValueError):
                pass                         # a caller still holds an array; the map goes when that does
            self._f.close()


class TailUnit(_Unit):
    """The live tail as arrays in memory, in arrival order."""

    def __init__(self, enc, lines, seq_lo):
        self.enc, self._lines = enc, lines
        self.seq_lo, self.n_rows = seq_lo, len(lines)
        self.rid_base, self.n_new = enc.rid_base, len(enc.new_ids)
        self.names = enc.names
        self._ncode = self._narr = None
        self.head = {"n_readings": enc.n_readings}

    def a(self, name):
        return self.enc.arr[name]

    def _set(self, cls, key):
        s = self.enc.sets.get((cls, key))
        return None if s is None else ("rows", s[1])

    def set_keys(self, cls):
        return sorted(k for c, k in self.enc.sets if c == cls)

    def own_ids(self, rids):
        return [self.enc.new_ids[i - self.rid_base] for i in np.asarray(rids).tolist()]

    def own_id(self, rid):
        return self.enc.new_ids[rid - self.rid_base]

    def pair_maybe(self, keys):
        return self.enc.n_readings > 0

    def records(self, rows):
        return [json.loads(self._lines[i]) for i in np.asarray(rows).tolist()]

    def lines(self, rows):
        return [self._lines[i] for i in np.asarray(rows).tolist()]

    def close(self):
        pass


class _Index:
    """cur (seq of the current revision per rid, 0 = none), defined, tombstoned, quarantine ranges."""
    __slots__ = ("cur", "defined", "tomb", "q_lo", "q_hi", "link_revised", "n_eff")


class _Links:
    """Every link and link end of an engine's units as one table (memory only). A link is `k`, an end is `e`."""
    __slots__ = ("names", "code", "seq", "rid", "t", "ui", "du", "base", "eoff", "e_rid", "e_pin", "e_far", "e_role",
                 "e_ord", "e_vol", "e_link", "off", "r_end")


class _Ctx:
    """What `encode` needs to know about everything sealed before the records it is encoding."""

    def __init__(self, eng):
        self._eng = eng
        self.registry = eng.registry
        self.rid_base = eng._sealed_next_rid()
        self._ix = None

    def _index(self):
        if self._ix is None:
            self._ix = self._eng._build_index(self._eng._sealed_units(), None, False)
        return self._ix

    def lookup(self, strings):
        return self._eng._rids_in(self._eng._sealed_units(), strings)

    def du_state(self, rids):
        ix, e = self._index(), self._eng
        ok = np.zeros(len(rids), bool)
        s = ix.cur[rids]
        ui, rows = e._locate(s)
        for u in np.unique(ui[s > 0]).tolist():
            sel = (ui == u) & (s > 0)
            ok[sel] = e.units[u].du_mask(rows[sel])
        return ok & ~ix.tomb[rids]

    def link_ends(self, rids):
        ix, e, out = self._index(), self._eng, {}
        s = ix.cur[rids]
        ui, rows = e._locate(s)
        for rid, sq, u, row in zip(rids.tolist(), s.tolist(), ui.tolist(), rows.tolist()):
            if sq and e.units[u].a("REC_KIND")[row] == KIND_CODE["link"]:
                un = e.units[u]
                j = int(_find(un.a("LINK_ROW"), row))
                eo = un.a("END_OFF")
                out[rid] = un.a("END_RID")[int(eo[j]):int(eo[j + 1])].tolist()
        return out


def load_registry(parent, own_name=None):
    """The registry from the sibling `schema.dux1n` volume, or the built-in one if there is none."""
    p = os.path.join(parent, "schema.dux1n")
    reg = TypeRegistry()
    if own_name == "schema" or not os.path.isdir(p):
        return reg
    eng = Engine(p, du=False, registry=reg)
    try:
        for t in (LINK_TYPE, SOURCE, EXT_SCHEME):
            for r in eng.fetch_rids(eng.scan_rids(kind="block", type=t)):
                reg.add_block(r)
    finally:
        eng.close()
    return reg


class Engine:
    merged = True                            # False: every lookup walks the segments (the reference path)

    def __init__(self, path, du, registry=None, others=None, include_tail=True, _clone=None, limit=None,
                 _no_index=False):
        self.units = []
        try:
            self._init(path, du, registry, others, include_tail, _clone, limit, _no_index)
        except BaseException:
            if _clone is None:
                for u in self.units:
                    u.close()
            raise

    def _init(self, path, du, registry, others, include_tail, _clone, limit, _no_index):
        self._du = bool(du)
        self._others = dict(others or {})
        self.limit = limit
        self._m = {}                         # merged indexes, built on first use; an as-of clone shares its parent's
        if _clone is not None:
            for k in ("path", "meta", "uuid", "entries", "units", "report", "registry", "tail_state", "_n_sealed",
                      "last_seq", "_m"):
                setattr(self, k, getattr(_clone, k))
            self._owner = False
        else:
            self._owner = True
            self.path = path
            with open(os.path.join(path, "VOLUME"), "rb") as f:
                self.meta = json.loads(f.read())
            if self.meta.get("dux1") != "N1":
                raise fmt.FormatError("not a DuX1 N1 volume: %s" % path)
            self.uuid = bytes.fromhex(self.meta["uuid"])
            self.report = []
            uuid, self.entries, _, problem = fmt.read_dir(os.path.join(path, "SEGMENTS"))
            if uuid != self.uuid:
                raise fmt.FormatError("SEGMENTS belongs to another volume")
            if problem:
                self.report.append(problem)
            self.units = []
            for e in self.entries:
                u = SegmentUnit(path, os.path.join(path, "seg", "%08d.dxs" % e["segno"]), e)
                u.resolve = self.ids_of
                self.units.append(u)
                if (u.segno, u.n_rows, u.seq_lo, u.rid_base, u.n_new) != (e["segno"], e["n_rows"], e["seq_lo"],
                                                                         e["rid_base"], e["n_new"]) \
                        or u.content_hash != e["content_hash"] or u.head["uuid"] != self.uuid:
                    raise SegmentDamaged(e["segno"], "header", u.path)
            self._n_sealed = len(self.units)
            self.registry = registry if registry is not None else \
                load_registry(os.path.dirname(os.path.abspath(path)), self.meta.get("volume"))
            self.tail_state = "none"
            self.last_seq = self.entries[-1]["seq_hi"] if self.entries else 0
            if include_tail:
                self._load_tail()
        self._lo = np.array([u.seq_lo for u in self.units], np.int64)
        self._rid_lo = np.array([u.rid_base for u in self.units], np.int64)
        self._ix = None if _no_index else self._build_index(self.units, limit, True)

    # ------------------------------------------------------------ loading
    def _sealed_units(self):
        return self.units[:self._n_sealed]

    def _sealed_next_rid(self):
        su = self._sealed_units()
        return su[-1].rid_base + su[-1].n_new if su else 1

    def _load_tail(self):
        tdir = os.path.join(self.path, "tail")
        payloads, nxt = [], self.last_seq + 1
        states = []
        for name in sorted(os.listdir(tdir)) if os.path.isdir(tdir) else ():
            if not name.endswith(".dxt"):
                continue
            try:
                r = fmt.read_tail(os.path.join(tdir, name))
            except fmt.FormatError as e:
                self.report.append("tail %s: %s" % (name, e))
                states.append("damaged")
                continue
            if r.uuid != self.uuid:
                self.report.append("tail %s belongs to another volume" % name)
                continue
            states.append(r.state)
            if r.state != "ok":
                self.report.append("tail %s: %s_tail at byte %d of %d" % (name, r.state, r.good_end, r.size))
            skip = nxt - r.first_seq
            if skip < 0:
                self.report.append("tail %s starts at seq %d, expected %d" % (name, r.first_seq, nxt))
                continue
            payloads += r.payloads[skip:]
            nxt = self.last_seq + 1 + len(payloads)
        self.tail_state = "damaged" if "damaged" in states else "torn" if "torn" in states else "ok" if states else "none"
        if payloads:
            recs = [json.loads(p) for p in payloads]
            self._lo = np.array([u.seq_lo for u in self.units], np.int64)
            self._rid_lo = np.array([u.rid_base for u in self.units], np.int64)
            enc = encode(recs, _Ctx(self))
            t = TailUnit(enc, payloads, self.last_seq + 1)
            t.resolve = self.ids_of
            self.units.append(t)
            self.last_seq += len(payloads)

    def _build_index(self, units, limit, use_quarantine):
        ix = _Index()
        nrid = (units[-1].rid_base + units[-1].n_new) if units else 1
        ix.cur = np.zeros(nrid + 1, np.int64)
        ix.defined = np.zeros(nrid + 1, bool)
        ix.tomb = np.zeros(nrid + 1, bool)
        ix.n_eff = []
        for u in units:
            ix.n_eff.append(u.n_rows if limit is None else int(min(u.n_rows, max(0, limit - u.seq_lo + 1))))
        lo, hi = [], []
        if use_quarantine:
            for u, n in zip(units, ix.n_eff):
                q = u.set_members(SET_KIND, KIND_CODE["quarantine"])
                q = q[q < n]
                for r in (u.records(q) if len(q) else ()):
                    lo.append(r["from_seq"])
                    hi.append(r["to_seq"])
        if lo:                                              # merge to disjoint sorted ranges
            o = np.argsort(lo)
            lo, hi = np.array(lo, np.int64)[o], np.maximum.accumulate(np.array(hi, np.int64)[o])
            keep = np.concatenate(([True], lo[1:] > hi[:-1] + 1))
            ix.q_lo = lo[keep]
            ix.q_hi = np.concatenate((hi[np.flatnonzero(keep)[1:] - 1], hi[-1:]))
        else:
            ix.q_lo = ix.q_hi = np.zeros(0, np.int64)
        n_link_rows, link_rids = 0, []
        for u, n in zip(units, ix.n_eff):
            if not n:
                continue
            rid = u.a("REC_RID")[:n]
            seq = u.seq_lo + np.arange(n, dtype=np.int64)
            ix.defined[rid] = True
            if len(ix.q_lo):
                m = ~self._quarantined(seq, ix)
                ix.cur[rid[m]] = seq[m]
            else:
                ix.cur[rid] = seq
            lr = u.a("LINK_ROW")
            lr = lr[:int(_find(lr, n))]
            n_link_rows += len(lr)
            link_rids.append(rid[lr])
        for u, n in zip(units, ix.n_eff):
            t = u.set_members(SET_KIND, KIND_CODE["tombstone"])
            t = t[t < n]
            if len(t) and len(ix.q_lo):
                t = t[~self._quarantined(u.seq_lo + t.astype(np.int64), ix)]
            if len(t):
                of = u.a("REC_OF")[t]
                ix.cur[of] = 0
                ix.tomb[of] = True
        seen = np.zeros(nrid + 1, bool)                     # distinct link rids by marking, not by np.unique (J-5951)
        for r in link_rids:
            seen[r] = True
        ix.link_revised = n_link_rows > int(np.count_nonzero(seen))
        return ix

    @staticmethod
    def _quarantined(seq, ix):
        p = np.searchsorted(ix.q_lo, seq, side="right") - 1
        return (p >= 0) & (seq <= ix.q_hi[np.maximum(p, 0)])

    # ------------------------------------------------------------ merged indexes across units (memory only, J-5951)
    def _merged(self, what, n_units=None):
        """The merged index `what` over the first `n_units` units (default all), or None when it cannot be used."""
        if not self.merged:
            return None
        key = (what, len(self.units) if n_units is None else n_units)
        if key not in self._m:
            try:
                self._m[key] = getattr(self, "_merge_" + what)(self.units[:key[1]])
            except SegmentDamaged:
                self._m[key] = None          # a damaged column: the per-segment path answers and raises where it must
        return self._m[key]

    @staticmethod
    def _merge_ids(units):
        """(hashes sorted, their rids): the id dictionaries of all units as one."""
        H = _cat([u.a("ID_HASH") for u in units if u.n_new], "<u8")
        R = _cat([u.a("ID_HASH_RID") for u in units if u.n_new], "<u4")
        o = np.argsort(H)                   # equal hashes may land in any order: the lookup walks the whole run
        return H[o], R[o]

    @staticmethod
    def _merge_links(units):
        g = _Links()
        names, code = [], {}
        cols = {k: [] for k in ("seq", "rid", "t", "ui", "du", "cnt", "e_rid", "e_pin", "e_far", "e_role", "e_ord",
                                "e_vol", "e_link")}
        base, nl = [], 0
        for ui, u in enumerate(units):
            base.append(nl)
            rows = u.a("LINK_ROW").astype(np.int64)
            if not len(rows):
                continue
            gc = np.empty(len(u.names), np.int32)           # this unit's name codes as engine-wide codes
            for i, s in enumerate(u.names):
                c = code.get(s)
                if c is None:
                    c = code[s] = len(names)
                    names.append(s)
                gc[i] = c
            for name in ("REV_RID", "REV_OFF", "REV_END"):  # not read here, but a damaged one must still be found:
                u.a(name)                                   # its checksum fails, and the per-segment path then answers
            eo = u.a("END_OFF").astype(np.int64)
            cols["seq"].append(u.seq_lo + rows)
            cols["rid"].append(u.a("REC_RID")[rows])
            cols["t"].append(gc[u.a("LINK_T")])
            cols["ui"].append(np.full(len(rows), ui, np.int32))
            cols["du"].append(u.du_mask(rows))
            cols["cnt"].append(eo[1:] - eo[:-1])
            cols["e_rid"].append(u.a("END_RID"))
            cols["e_pin"].append(u.a("END_PIN"))
            cols["e_far"].append(u.a("END_VOL") != 0)
            cols["e_role"].append(gc[u.a("END_ROLE")])
            cols["e_ord"].append(u.a("END_ORD"))
            cols["e_vol"].append(gc[u.a("END_VOL")])
            cols["e_link"].append(u.a("END_LINK").astype(np.int64) + nl)
            nl += len(rows)
        # the table is held for as long as the view is open, so its columns take the smallest type that fits
        code_t = np.uint16 if len(names) <= 0xFFFF else np.int32
        unit_t = np.uint16 if len(units) <= 0xFFFF else np.int32
        g.names, g.code, g.base = np.array(names, dtype=object), code, np.array(base, np.int64)
        g.seq, g.rid = _cat(cols["seq"], np.int64), _cat(cols["rid"], "<u4")
        g.t, g.ui = _cat(cols["t"], np.int32).astype(code_t), _cat(cols["ui"], np.int32).astype(unit_t)
        g.du = _cat(cols["du"], bool)
        eoff = np.concatenate((np.zeros(1, np.int64), np.cumsum(_cat(cols["cnt"], np.int64))))
        g.e_rid, g.e_pin = _cat(cols["e_rid"], "<u4"), _cat(cols["e_pin"], "<u4")
        g.e_far = _cat(cols["e_far"], bool)
        g.e_role, g.e_vol = _cat(cols["e_role"], np.int32).astype(code_t), _cat(cols["e_vol"], np.int32).astype(code_t)
        g.e_ord = _cat(cols["e_ord"], "<i4")
        e_link = _cat(cols["e_link"], np.int64)
        if len(g.e_rid) != eoff[-1] or len(e_link) != len(g.e_rid):
            raise SegmentDamaged(0, "END_OFF", "link ends do not add up")
        small = len(g.e_rid) < 0xFFFFFFFF                   # offsets and link numbers fit u4 below 4 billion ends
        g.eoff, g.e_link = (eoff.astype("<u4"), e_link.astype("<u4")) if small else (eoff, e_link)
        nr = int(g.e_rid.max()) + 2 if len(g.e_rid) else 1
        g.off = np.zeros(nr + 1, np.int64)                  # rid -> its ends in r_end, by direct index (no search)
        np.cumsum(np.bincount(g.e_rid, minlength=nr), out=g.off[1:])
        g.r_end = _order_by(g.e_rid)                        # ends by rid; within a rid in unit order, then end order
        return g

    @staticmethod
    def _merge_reads(units):
        """(off, ui, i): for an about-rid, the units that hold readings about it and its place in their RDA_RID."""
        rid = _cat([u.a("RDA_RID") for u in units], "<u4")
        ui = _cat([np.full(len(u.a("RDA_RID")), k, np.int32) for k, u in enumerate(units)], np.int32)
        pos = _cat([np.arange(len(u.a("RDA_RID")), dtype=np.int64) for u in units], np.int64)
        nr = int(rid.max()) + 2 if len(rid) else 1
        off = np.zeros(nr + 1, np.int64)
        np.cumsum(np.bincount(rid, minlength=nr), out=off[1:])
        o = _order_by(rid)
        return off, ui[o], pos[o]

    @staticmethod
    def _merge_duseq(units):
        """Bool per sequence number: the du_ok bit of that row, asked of the unit's own `du_mask`."""
        out = np.zeros((units[-1].seq_lo + units[-1].n_rows + 1) if units else 1, bool)
        for u in units:
            out[u.seq_lo:u.seq_lo + u.n_rows] = u.du_mask(np.arange(u.n_rows, dtype=np.int64))
        return out

    # ------------------------------------------------------------ the one admission function (4.5 item 3)
    def _admit(self, ui, rows):
        """Bool mask: which rows of unit `ui` this view may see. Limit, quarantine, and for Du the du_ok set."""
        u = self.units[ui]
        rows = np.asarray(rows, np.int64)
        m = rows < self._ix.n_eff[ui]
        if len(self._ix.q_lo):
            m &= ~self._quarantined(u.seq_lo + rows, self._ix)
        if self._du:
            m &= u.du_mask(rows)
        return m

    def _locate(self, seqs):
        seqs = np.asarray(seqs, np.int64)
        ui = np.maximum(np.searchsorted(self._lo, seqs, side="right") - 1, 0)
        return ui, seqs - (self._lo[ui] if len(self._lo) else 0)

    def _admit_seqs(self, seqs):
        """`_admit` for rows given by sequence number: one pass over all units when the merged Du bit is there."""
        seqs = np.asarray(seqs, np.int64)
        d = self._merged("duseq") if self._du else None
        if not len(self.units) or not self.merged or (self._du and d is None):
            return self._admit_seqs_scan(seqs)
        m = seqs > 0
        if self.limit is not None:
            m &= seqs <= self.limit
        if len(self._ix.q_lo):
            m &= ~self._quarantined(seqs, self._ix)
        if self._du:
            m &= d[np.where(m & (seqs < len(d)), seqs, 0)]
        return m

    def _admit_seqs_scan(self, seqs):
        seqs = np.asarray(seqs, np.int64)
        out = np.zeros(len(seqs), bool)
        if not len(self.units):
            return out
        ui, rows = self._locate(seqs)
        nz = seqs > 0
        for u in np.unique(ui[nz]).tolist():
            sel = nz & (ui == u)
            out[sel] = self._admit(u, rows[sel])
        return out

    def _cur(self, rids):
        rids = np.asarray(rids, np.int64)
        ok = rids < len(self._ix.cur)
        return np.where(ok, self._ix.cur[np.where(ok, rids, 0)], 0)

    def _rev_seq(self, rids, pins):
        """seq of revision `pins[i]` of `rids[i]` (0 = no such revision in view)."""
        out = np.zeros(len(rids), np.int64)
        for ui, u in enumerate(self.units):
            R = u.a("RR_RID")
            if not len(R):
                continue
            p = np.minimum(_find(R, rids), len(R) - 1)
            hit = np.flatnonzero(R[p] == rids)
            if not len(hit):
                continue
            off = u.a("RR_OFF")
            s, cnt = off[p[hit]].astype(np.int64), (off[p[hit] + 1] - off[p[hit]]).astype(np.int64)
            idx = np.arange(int(cnt.sum())) + np.repeat(s - (np.cumsum(cnt) - cnt), cnt)
            owner = np.repeat(hit, cnt)
            rows = u.a("RR_ROWS")[idx].astype(np.int64)
            m = (u.a("REC_REV")[rows] == pins[owner]) & (rows < self._ix.n_eff[ui])
            out[owner[m]] = u.seq_lo + rows[m]
        return out

    def _visible(self, rids, pins=None):
        """Bool per rid: its current (or pinned) revision exists and is admitted. Tombstoned means no."""
        s = self._cur(rids)
        ok = self._admit_seqs(s)
        if pins is not None and np.any(pins):
            p = np.flatnonzero(np.asarray(pins) != 0)
            ok[p] = (s[p] != 0) & self._admit_seqs(self._rev_seq(np.asarray(rids)[p], np.asarray(pins)[p]))
        return ok

    def visible_ids(self, ids, pins=None):
        return self._visible(self.rids_of(ids), pins)

    def _expand_ends(self, u, j):
        eo = u.a("END_OFF")
        s, cnt = eo[j].astype(np.int64), (eo[j + 1] - eo[j]).astype(np.int64)
        idx = np.arange(int(cnt.sum())) + np.repeat(s - (np.cumsum(cnt) - cnt), cnt)
        return idx, cnt

    def _end_visible(self, rids, pins):
        """`_visible` for link ends: an unpinned external reference (spec 4.1.3) with no record at all is visible
        when its scheme is declared "du". A record, once written, decides as usual, also after its tombstone."""
        good = self._visible(rids, pins)
        if not self.registry.ext_schemes:
            return good
        rids = np.asarray(rids, np.int64)
        ix = self._ix
        known = rids < len(ix.defined)
        free = ~good & (np.asarray(pins) == 0) & ~(known & ix.defined[np.where(known, rids, 0)])
        p = np.flatnonzero(free)
        if len(p):
            good[p] = [self.registry.external_du(s) for s in self.ids_of(rids[p])]
        return good

    def _ends_ok(self, ui, j):
        """Du rule (4.5 item 3): a link is returned only if every end resolves to a visible record."""
        u = self.units[ui]
        j = np.asarray(j, np.int64)
        if not len(j):
            return np.zeros(0, bool)
        idx, cnt = self._expand_ends(u, j)
        rid, pin, vol = u.a("END_RID")[idx], u.a("END_PIN")[idx], u.a("END_VOL")[idx]
        good = self._end_visible(rid, pin)
        far = vol != 0
        for c in np.unique(vol[far]).tolist():
            sel = np.flatnonzero(vol == c)
            other = self._others.get(u.names[c])
            good[sel] = other._e.visible_ids(self.ids_of(rid[sel]), pin[sel]) if other is not None else False
        return np.logical_and.reduceat(good, np.cumsum(cnt) - cnt)

    def _admit_records(self, ui, rows):
        """_admit plus, for the Du engine, the end-resolution rule on link rows."""
        m = self._admit(ui, rows)
        if self._du and m.any():
            u = self.units[ui]
            rows = np.asarray(rows, np.int64)
            lk = np.flatnonzero(m & (u.a("REC_KIND")[rows] == KIND_CODE["link"]))
            if len(lk):
                m[lk] = self._ends_ok(ui, _find(u.a("LINK_ROW"), rows[lk]))
            rd = np.flatnonzero(m & (u.a("REC_KIND")[rows] == KIND_CODE["reading"]))
            if len(rd):                                       # the target may have been hidden since
                q = _find(u.a("RD_ROW"), rows[rd])
                about, pin = u.a("RD_ABOUT")[q], u.a("RD_PIN")[q]
                m[rd] = (self._cur(about) == 0) | self._visible(about, pin)   # 0: tombstoned or another volume
        return m

    # ------------------------------------------------------------ ids
    def _rids_in(self, units, strings):
        """rid per id string (0 = not in these units). `units` is all of the engine's units or a prefix of them."""
        out = np.zeros(len(strings), "<u4")
        if not len(strings) or not units:
            return out
        n = len(units)
        mg = self._merged("ids", n) if n <= len(self.units) and units[n - 1] is self.units[n - 1] else None
        if mg is None:
            return self._rids_scan(units, strings)
        H, R = mg
        if not len(H):
            return out
        if len(strings) == 1:                           # the common call: one id, no array work
            s = strings[0]
            h = np.uint64(fmt.x64(s.encode("utf-8")))
            q = int(H.searchsorted(h))
            while q < len(H) and H[q] == h:             # more than one turn only on a 64-bit hash collision
                rid = int(R[q])
                if self.units[bisect.bisect_right(self._rid_lo, rid) - 1].own_id(rid) == s:
                    out[0] = rid
                    break
                q += 1
            return out
        h = np.array([fmt.x64(s.encode("utf-8")) for s in strings], "<u8")
        p = np.minimum(np.searchsorted(H, h), len(H) - 1)
        hit = np.flatnonzero(H[p] == h)
        if not len(hit):
            return out
        p = p[hit]
        cand = R[p]
        for x, c, g, q in zip(hit.tolist(), cand.tolist(), self.ids_of(cand), p.tolist()):
            if g == strings[x]:
                out[x] = c
                continue
            q += 1                                      # a 64-bit hash collision: walk the equal-hash run
            while q < len(H) and H[q] == h[x]:
                if self.ids_of([int(R[q])])[0] == strings[x]:
                    out[x] = int(R[q])
                    break
                q += 1
        return out

    def _rids_scan(self, units, strings):
        out = np.zeros(len(strings), "<u4")
        if not len(strings) or not units:
            return out
        raw = [s.encode("utf-8") for s in strings]
        h = np.array([fmt.x64(b) for b in raw], "<u8")
        for u in units:
            if not u.n_new:
                continue
            todo = np.flatnonzero(out == 0)
            if not len(todo):
                break
            cand = u.find(h[todo])
            hit = np.flatnonzero(cand)
            if not len(hit):
                continue
            got = u.own_ids(cand[hit])
            for x, c, g in zip(todo[hit].tolist(), cand[hit].tolist(), got):
                if g == strings[x]:
                    out[x] = c
                else:                                   # a 64-bit hash collision: walk the equal-hash run
                    H, R = u.a("ID_HASH"), u.a("ID_HASH_RID")
                    p = int(np.searchsorted(H, h[x]))
                    while p < len(H) and H[p] == h[x]:
                        if u.own_ids([int(R[p])])[0] == strings[x]:
                            out[x] = int(R[p])
                            break
                        p += 1
        return out

    def rids_of(self, strings):
        return self._rids_in(self.units, list(strings))

    def ids_of(self, rids):
        rids = np.asarray(rids, np.int64)
        if not len(rids):
            return []
        if len(rids) <= 32 and self.merged:             # a handful: one bisect and one item each, no per-unit arrays
            lo = self._rid_lo
            return [self.units[max(bisect.bisect_right(lo, r) - 1, 0)].own_id(r) for r in rids.tolist()]
        out = [None] * len(rids)
        ui = np.maximum(np.searchsorted(self._rid_lo, rids, side="right") - 1, 0)
        for u in np.unique(ui).tolist():
            sel = np.flatnonzero(ui == u)
            for x, s in zip(sel.tolist(), self.units[u].own_ids(rids[sel])):
                out[x] = s
        return out

    # ------------------------------------------------------------ question 1: links on a record
    def links_on(self, rid, type=None, role=None):
        g = self._merged("links")
        if g is None:
            return self._links_scan(rid, type, role)
        e = g.r_end[g.off[rid]:g.off[rid + 1]] if 0 <= rid < len(g.off) - 1 else g.r_end[:0]
        k = g.e_link[e].astype(np.int64)
        if type is not None or role is not None:
            m = np.ones(len(e), bool)
            if type is not None:
                c = g.code.get(type)
                m &= (g.t[k] == c) if c is not None else False
            if role is not None:
                c = g.code.get(role)
                m &= (g.e_role[e] == c) if c is not None else False
            e, k = e[m], k[m]
        seq, lr = g.seq[k], g.rid[k]
        m = self._cur(lr) == seq                        # the link row is the current revision of its link
        if self.limit is not None:
            m &= seq <= self.limit
        if len(self._ix.q_lo):
            m &= ~self._quarantined(seq, self._ix)
        if self._du:
            m &= g.du[k]
            if m.any():                                 # Du rule: every end resolves to a visible record
                kk = k[m]
                s = g.eoff[kk].astype(np.int64)
                cnt = g.eoff[kk + 1].astype(np.int64) - s
                first = np.cumsum(cnt) - cnt
                idx = np.arange(int(cnt.sum())) + np.repeat(s - first, cnt)
                if g.e_far[idx].any():                  # an end in another volume: the per-segment path asks it
                    return self._links_scan(rid, type, role)
                m[m] = np.logical_and.reduceat(self._end_visible(g.e_rid[idx], g.e_pin[idx]), first)
        e, k = e[m], k[m]
        ui = g.ui[k].astype(np.int64)
        return Rows(seq=seq[m], rid=lr[m], role=g.names[g.e_role[e]], type=g.names[g.t[k]], _ui=ui, _j=k - g.base[ui])

    def _links_scan(self, rid, type=None, role=None):
        seqs, lrid, roles, types, uis, js = [], [], [], [], [], []
        for ui, u in enumerate(self.units):
            RV = u.a("REV_RID")
            i = int(_find(RV, rid))
            if i >= len(RV) or RV[i] != rid:
                continue
            off = u.a("REV_OFF")
            e = u.a("REV_END")[int(off[i]):int(off[i + 1])].astype(np.int64)
            j = u.a("END_LINK")[e].astype(np.int64)
            m = np.ones(len(e), bool)
            if type is not None:
                c = u.name_code(type)
                m &= (u.a("LINK_T")[j] == c) if c is not None else False
            if role is not None:
                c = u.name_code(role)
                m &= (u.a("END_ROLE")[e] == c) if c is not None else False
            e, j = e[m], j[m]
            rows = u.a("LINK_ROW")[j].astype(np.int64)
            lr = u.a("REC_RID")[rows]
            m = (self._cur(lr) == u.seq_lo + rows)
            m[m] = self._admit(ui, rows[m])
            if self._du and m.any():
                k = np.flatnonzero(m)
                m[k] = self._ends_ok(ui, j[k])
            e, j, rows, lr = e[m], j[m], rows[m], lr[m]
            if not len(e):
                continue
            na = u.names_arr()
            seqs.append(u.seq_lo + rows)
            lrid.append(lr)
            roles.append(na[u.a("END_ROLE")[e]])
            types.append(na[u.a("LINK_T")[j]])
            uis.append(np.full(len(e), ui, np.int64))
            js.append(j)
        return Rows(seq=_cat(seqs, np.int64), rid=_cat(lrid, "<u4"), role=_cat(roles, object),
                    type=_cat(types, object), _ui=_cat(uis, np.int64), _j=_cat(js, np.int64))

    def ends_of(self, links):
        """All ends of the links in a `links_on` result: owner (index into it), rid, role, ord, pin, vol."""
        g = self._merged("links")
        if g is None or not len(links):
            return self._ends_scan(links)
        k = links._j + g.base[links._ui]
        s = g.eoff[k].astype(np.int64)
        cnt = g.eoff[k + 1].astype(np.int64) - s
        idx = np.arange(int(cnt.sum())) + np.repeat(s - (np.cumsum(cnt) - cnt), cnt)
        return Rows(owner=np.repeat(np.arange(len(k), dtype=np.int64), cnt), rid=g.e_rid[idx],
                    role=g.names[g.e_role[idx]], ord=g.e_ord[idx], pin=g.e_pin[idx], vol=g.names[g.e_vol[idx]])

    def _ends_scan(self, links):
        owner, rid, role, ord_, pin, vol = [], [], [], [], [], []
        for ui in np.unique(links._ui).tolist():
            u = self.units[ui]
            sel = np.flatnonzero(links._ui == ui)
            idx, cnt = self._expand_ends(u, links._j[sel])
            na = u.names_arr()
            owner.append(np.repeat(sel, cnt))
            rid.append(u.a("END_RID")[idx])
            role.append(na[u.a("END_ROLE")[idx]])
            ord_.append(u.a("END_ORD")[idx])
            pin.append(u.a("END_PIN")[idx])
            vol.append(na[u.a("END_VOL")[idx]])
        return Rows(owner=_cat(owner, np.int64), rid=_cat(rid, "<u4"), role=_cat(role, object),
                    ord=_cat(ord_, "<i4"), pin=_cat(pin, "<u4"), vol=_cat(vol, object))

    # ------------------------------------------------------------ question 2: readings on a link or record
    def _reading_hits(self, rid):
        """(unit index, place in that unit's RDA_RID) for every unit holding readings about `rid`, in unit order."""
        if rid < 0:
            return []
        g = self._merged("reads")
        if g is None:
            return self._reading_hits_scan(rid)
        off, ui, pos = g
        if rid >= len(off) - 1:
            return []
        s, e = int(off[rid]), int(off[rid + 1])
        return zip(ui[s:e].tolist(), pos[s:e].tolist())

    def _reading_hits_scan(self, rid):
        out = []
        for ui, u in enumerate(self.units):
            RA = u.a("RDA_RID")
            i = int(_find(RA, rid))
            if i < len(RA) and RA[i] == rid:
                out.append((ui, i))
        return out

    def readings_on(self, rid, rater=None, space=None):
        cols = {k: [] for k in ("seq", "rid", "rater", "method", "verdict", "space", "num", "taken", "numkind",
                                "snap", "n", "conf", "pin")}
        if self._du and not self._visible(np.array([rid]))[0]:
            rid = -1
        for ui, i in self._reading_hits(rid):
            u = self.units[ui]
            off = u.a("RDA_OFF")
            q = u.a("RDA_IDX")[int(off[i]):int(off[i + 1])].astype(np.int64)
            m = np.ones(len(q), bool)
            if rater is not None:
                c = u.name_code(rater)
                m &= (u.a("RD_RATER")[q] == c) if c is not None else False
            if space is not None:
                c = u.name_code(space)
                m &= (u.a("RD_SPACE")[q] == c) if c is not None else False
            q = q[m]
            rows = u.a("RD_ROW")[q].astype(np.int64)
            rr = u.a("REC_RID")[rows]
            m = self._cur(rr) == u.seq_lo + rows
            m[m] = self._admit(ui, rows[m])
            q, rows, rr = q[m], rows[m], rr[m]
            if not len(q):
                continue
            na = u.names_arr()
            cols["seq"].append(u.seq_lo + rows)
            cols["rid"].append(rr)
            for k, sec in (("rater", "RD_RATER"), ("method", "RD_METHOD"), ("verdict", "RD_VERDICT"), ("space", "RD_SPACE")):
                cols[k].append(na[u.a(sec)[q]])
            cols["num"].append(u.a("RD_NUM")[q])
            cols["taken"].append(u.a("RD_TAKEN")[q])
            cols["numkind"].append(np.array(("",) + NUMKINDS, dtype=object)[u.a("RD_NUMKIND")[q]])
            cols["snap"].append((u.a("RD_FLAGS")[q] & 1).astype(bool))
            n = u.a("RD_N")[q].astype(np.int64)
            cols["n"].append(np.where(n == N_ABSENT, -1, n))
            c = u.a("REC_CONF")[rows]
            cols["conf"].append(np.where(c == CONF_ABSENT, np.nan, c / 10000))
            cols["pin"].append(u.a("RD_PIN")[q])
        dt = {"seq": np.int64, "rid": "<u4", "num": "<f8", "taken": "<f8", "snap": bool, "n": np.int64,
              "conf": "<f8", "pin": "<u4"}
        return Rows(**{k: _cat(v, dt.get(k, object)) for k, v in cols.items()})

    # ------------------------------------------------------------ question 3: has this pair been read by rater
    def pair_read(self, ra, rb, rater):
        if not ra or not rb or ra == rb:
            return False
        if not self._ix.link_revised and self._merged("links") is None:
            # the filter spares the per-segment walk; with the merged link table the exact answer below costs
            # less than testing one filter per segment (J-5951), so it is not consulted then
            keys = fmt.pair_keys([ra], [rb], rater)
            if not any(u.pair_maybe(keys) for u in self.units):
                return False
        la, lb = self.links_on(ra), self.links_on(rb)
        for l in np.intersect1d(la.rid, lb.rid).tolist():
            if len(self.readings_on(l, rater=rater)):
                return True
        return False

    # ------------------------------------------------------------ question 4: fetch
    def fetch_seqs(self, seqs, with_ends_rule=True, raw=False):
        """Records at these seqs that the view admits, in the order given. `raw` (lab history only, never on a Du
        engine) also returns rows a quarantine has set aside."""
        if raw and self._du:
            raise TypeError("raw rows are not for the Du engine")
        seqs = np.asarray(seqs, np.int64)
        out = [None] * len(seqs)
        if not len(self.units):
            return []
        ui, rows = self._locate(seqs)
        nz = seqs > 0
        for u in np.unique(ui[nz]).tolist():
            sel = np.flatnonzero(nz & (ui == u))
            if raw:
                m = (rows[sel] < self.units[u].n_rows) & (seqs[sel] <= self.last_seq)
            else:
                m = self._admit_records(u, rows[sel]) if with_ends_rule else self._admit(u, rows[sel])
            sel = sel[m]
            if len(sel):
                o = np.argsort(rows[sel], kind="stable")
                for x, r in zip(sel[o].tolist(), self.units[u].records(rows[sel][o])):
                    out[x] = r
        return [r for r in out if r is not None]

    def fetch_rids(self, rids):
        return self.fetch_seqs(self._cur(rids))

    def scan_rids(self, kind=None, type=None):
        """rids of current, admitted records of a kind and/or type, from the bitmap sets."""
        out = []
        for ui, u in enumerate(self.units):
            rows = None
            if kind is not None:
                rows = u.set_members(SET_KIND, KIND_CODE[kind])
            if type is not None:
                c = u.name_code(type)
                t = u.set_members(SET_TYPE, c) if c else EMPTY_U4
                rows = t if rows is None else np.intersect1d(rows, t)
            if rows is None:
                rows = np.arange(u.n_rows, dtype="<u4")
            rows = rows.astype(np.int64)
            rid = u.a("REC_RID")[rows]
            m = self._cur(rid) == u.seq_lo + rows
            m[m] = self._admit_records(ui, rows[m])
            out.append(rid[m])
        return _cat(out, "<u4")

    def type_of_rid(self, rid):
        s = int(self._cur([rid])[0])
        if not s:
            return None
        ui, rows = self._locate([s])
        u = self.units[int(ui[0])]
        c = int(u.a("REC_T")[int(rows[0])])
        return u.names[c] if c else None

    def weight(self, rid, rater, space, T):
        """Spec 4.1.5: the current value of a changing weight for (link, rater, space) at time T, or None."""
        r = self.readings_on(rid, rater=rater, space=space)
        m = r.snap & (r.numkind == "weight") & (r.taken <= T)
        if not m.any():
            return None
        k = np.flatnonzero(m)
        k = k[np.argmax(r.taken[k])]
        rule = self.registry.weight_rule(self.type_of_rid(rid), space)
        return current_weight(float(r.num[k]), float(r.taken[k]), T, rule)

    def as_of(self, seq):
        return Engine(None, self._du, others=self._others, _clone=self, limit=int(seq))

    def close(self):
        if self._owner:
            for u in self.units:
                u.close()
