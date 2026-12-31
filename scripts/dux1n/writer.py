"""The N1 writer (spec 4.3): one writer per volume, framed and checksummed appends to a live tail, group-commit
fsync, sealing a tail into a segment with the seal-time round-trip check, crash recovery, and the proving-period
text journal (4.4.4)."""
import json
import logging
import os
import shutil
import threading
import time
import uuid as _uuid

import numpy as np
from compression import zstd

from . import fmt
from .encode import build_segment, encode
from .engine import Engine, SegmentUnit, _Ctx
from .jcs import canon_jcs
from .model import (KIND_CODE, KINDS, Refused, TypeRegistry, door_conf, du_rule, text_block, text_id, validate)

log = logging.getLogger("dux1n")
FAULT = None            # tests set this to a function(point); it may raise to stand for a killed writer


def _hit(point):
    if FAULT is not None:
        FAULT(point)


class Killed(BaseException):
    """What a FAULT function raises to stand for a killed process (not caught by the writer)."""


class Locked(IOError):
    pass


class SealRefused(IOError):
    pass


class TailDamaged(IOError):
    pass


def create_volume(path, name, proving=True, now=None):
    """Make an empty volume directory `<name>.dux1n` at `path`."""
    os.makedirs(path, exist_ok=False)
    for d in ("tail", "seg", "vec", "cold", "dict", "text", "quarantine"):
        os.makedirs(os.path.join(path, d))
    uid = _uuid.uuid4().bytes
    meta = {"dux1": "N1", "volume": name, "uuid": uid.hex(), "created": float(now if now is not None else time.time()),
            "proving": bool(proving)}
    with open(os.path.join(path, "VOLUME"), "wb") as f:
        f.write(canon_jcs(meta).encode("utf-8") + b"\n")
        fmt.fsync_file(f)
    with open(os.path.join(path, "SEGMENTS"), "wb") as f:
        f.write(fmt.dir_header(uid))
        fmt.fsync_file(f)
    return meta


def _lock(path):
    fd = os.open(os.path.join(path, "writer.lock"), os.O_RDWR | os.O_CREAT)
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        raise Locked("%s: another writer holds the volume" % path)
    return fd


class _Latest:
    __slots__ = ("rev", "kind", "gone", "t", "du_ok")

    def __init__(self, rev, kind, gone, t, du_ok):
        self.rev, self.kind, self.gone, self.t, self.du_ok = rev, kind, gone, t, du_ok


class Writer:
    def __init__(self, path, name=None, create=False, registry=None, proving=True, seal_records=65536,
                 seal_bytes=16 * 1024 * 1024, fsync_s=1.0, fsync_frames=256, fsync_bytes=1024 * 1024,
                 enforce_v11=True, train_dict=True, auto_seal=True, leak_test=True, leak_ids=5000,
                 repair=False, peers=None):
        self.path = path
        self.peers = dict(peers or {})                      # {volume name: anything with has(id)} (V28)
        if create and not os.path.exists(os.path.join(path, "VOLUME")):
            create_volume(path, name or os.path.basename(path).rsplit(".", 1)[0], proving)
        self._tf = self._jf = self._eng = None
        self._lockfd = _lock(path)
        try:
            with open(os.path.join(path, "VOLUME"), "rb") as f:
                self.meta = json.loads(f.read())
            self.uuid = bytes.fromhex(self.meta["uuid"])
            self.proving = bool(self.meta.get("proving"))
            self.registry = registry if registry is not None else TypeRegistry()
            self.seal_records, self.seal_bytes = seal_records, seal_bytes
            self.fsync_s, self.fsync_frames, self.fsync_bytes = fsync_s, fsync_frames, fsync_bytes
            self.enforce_v11, self.train_dict, self.auto_seal, self.leak_test = enforce_v11, train_dict, auto_seal, leak_test
            self.seal_refused = False
            self.leak_ids = leak_ids
            self.fsyncs = 0
            self.recovery = []
            self._lock = threading.RLock()
            self._tf = self._jf = self._eng = None
            self._closed = False
            self._recover(repair)
            self._dirty_frames = self._dirty_bytes = 0
            self._last_sync = time.monotonic()
            self._stop = threading.Event()
            self._thread = threading.Thread(target=self._syncer, name="dux1n-fsync", daemon=True)
            self._thread.start()
        except BaseException:
            self._release()
            raise

    # ------------------------------------------------------------ open and crash recovery (4.3.6)
    def _p(self, *a):
        return os.path.join(self.path, *a)

    def _note(self, msg):
        self.recovery.append(msg)
        log.warning("DuX1 N1 recovery %s: %s", self.path, msg)

    def _recover(self, repair):
        seg_path = self._p("SEGMENTS")
        uid, entries, good, problem = fmt.read_dir(seg_path)
        if problem:
            if os.path.getsize(seg_path) - good > fmt.DIR_ENTRY:
                # Spec 4.3.6 truncates a short or failing entry. That is right for a crash while the last entry was
                # being appended (its tail still exists). A failing entry with whole entries after it is damage to
                # committed history: truncating would orphan sealed segments, so the writer refuses instead.
                raise fmt.FormatError("%s: %s, with later entries after it; not truncating" % (seg_path, problem))
            with open(seg_path, "r+b") as f:
                f.truncate(good)
                fmt.fsync_file(f)
            self._note(problem + ": truncated")
        self.entries = entries
        last_no = entries[-1]["segno"] if entries else 0
        sealed_hi = entries[-1]["seq_hi"] if entries else 0
        for d in ("seg", "vec", "cold", "text"):
            for nme in os.listdir(self._p(d)):
                head = nme.split(".", 1)[0]
                if nme.endswith(".tmp") or (head.isdigit() and len(head) == 8 and int(head) > last_no):
                    os.remove(self._p(d, nme))
                    self._note("removed unfinished %s/%s" % (d, nme))
        self.chain = entries[-1]["chain"] if entries else fmt.chain0(self.uuid)
        # tails
        payloads, keep_path = [], None
        names = sorted(n for n in os.listdir(self._p("tail")) if n.endswith(".dxt"))
        rewrite = False
        for i, nme in enumerate(names):
            p = self._p("tail", nme)
            r = fmt.read_tail(p)
            if r.state == "damaged" or (r.state == "torn" and i != len(names) - 1):
                if not repair:
                    raise TailDamaged("%s is damaged at byte %d; open with repair=True to rebuild it from the text "
                                      "journal" % (p, r.good_end))
                shutil.copyfile(p, self._p("quarantine", "%s.%d.damaged" % (nme, int(time.time()))))
                self._note("tail %s damaged: set aside, frames after byte %d come from the journal" % (nme, r.good_end))
                rewrite = True
            elif r.state == "torn":
                with open(p, "rb") as f:
                    f.seek(r.good_end)
                    torn = f.read()
                with open(self._p("quarantine", "%s.%d.torn" % (nme, r.good_end)), "wb") as f:
                    f.write(torn)
                    fmt.fsync_file(f)
                with open(p, "r+b") as f:
                    f.truncate(r.good_end)
                    fmt.fsync_file(f)
                self._note("torn tail %s: %d bytes set aside, truncated at %d" % (nme, len(torn), r.good_end))
            nxt = sealed_hi + 1 + len(payloads)
            if r.first_seq + len(r.payloads) <= nxt and (r.payloads or r.first_seq < nxt or i != len(names) - 1):
                os.remove(p)                                 # wholly covered by a sealed entry
                self._note("removed covered tail %s" % nme)
                continue
            if r.first_seq > nxt:
                raise TailDamaged("%s starts at seq %d but the volume is at %d" % (p, r.first_seq, nxt - 1))
            if r.first_seq != sealed_hi + 1 or keep_path is not None:
                rewrite = True
            payloads += r.payloads[nxt - r.first_seq:]
            keep_path = keep_path or p
        # journal
        jpath = self._p("text", "journal.jsonl")
        if self.proving:
            jl = []
            if os.path.exists(jpath):
                with open(jpath, "rb") as f:
                    raw = [x for x in f.read().split(b"\n") if x]
                for x in raw:                               # a torn last line is not a record
                    try:
                        json.loads(x)["seq"]
                    except (ValueError, KeyError, TypeError):
                        self._note("text journal: dropped an unreadable line")
                        break
                    jl.append(x)
            jseq = [json.loads(x)["seq"] for x in jl]
            done = [x for x, s in zip(jl, jseq) if s <= sealed_hi]
            if done:
                for e in entries:
                    tp = self._p("text", "%08d.jsonl" % e["segno"])
                    part = [x for x, s in zip(jl, jseq) if e["seq_lo"] <= s <= e["seq_hi"]]
                    if not os.path.exists(tp) and len(part) == e["n_rows"]:
                        with open(tp, "wb") as f:
                            f.write(b"".join(x + b"\n" for x in part))
                            fmt.fsync_file(f)
                        self._note("moved sealed journal lines to text/%08d.jsonl" % e["segno"])
            live = [x for x, s in zip(jl, jseq) if s > sealed_hi]
            have = sealed_hi + len(payloads)
            extra = live[len(payloads):] if len(live) > len(payloads) else []
            if extra:
                payloads += extra
                rewrite = True
                self._note("text journal ran past the tail: %d records appended to the tail from seq %d"
                           % (len(extra), have + 1))
            if len(live) < len(payloads) or done:
                with open(jpath + ".tmp", "wb") as f:
                    f.write(b"".join(x + b"\n" for x in payloads))
                    fmt.fsync_file(f)
                os.replace(jpath + ".tmp", jpath)
                if len(live) < len(payloads) and not extra:
                    self._note("tail ran past the text journal: journal completed from the tail")
        self._tail_first = sealed_hi + 1
        self._next = sealed_hi + 1 + len(payloads)
        want = self._p("tail", "%016x.dxt" % self._tail_first)
        if rewrite or keep_path is None or os.path.normcase(keep_path) != os.path.normcase(want):
            with open(want + ".new", "wb") as f:
                f.write(fmt.tail_header(self.uuid, self._tail_first, self.chain))
                for i, pl in enumerate(payloads):
                    f.write(fmt.frame(self._tail_first + i, pl))
                fmt.fsync_file(f)
            for nme in os.listdir(self._p("tail")):
                if nme.endswith(".dxt"):
                    os.remove(self._p("tail", nme))
            os.replace(want + ".new", want)
        self._tail_path = want
        self._tf = open(want, "ab")
        if self.proving:
            self._jf = open(jpath, "ab")
        self._open_engine()
        self._t_lines, self._t_recs, self._t_bytes, self._t_state, self._t_dims = [], [], 0, {}, {}
        for pl in payloads:
            self._remember(json.loads(pl), pl)

    def _open_engine(self):
        if self._eng is not None:
            self._eng.close()
        self._eng = Engine(self.path, False, registry=self.registry, include_tail=False)
        self.entries = self._eng.entries
        self._ctx = _Ctx(self._eng)
        self._seen = {}

    # ------------------------------------------------------------ state about earlier records
    def _latest(self, id):
        got = self._t_state.get(id)
        if got is not None:
            return got
        if id in self._seen:
            return self._seen[id]
        out = None
        rid = int(self._ctx.lookup([id])[0])
        if rid:
            ix = self._ctx._index()
            if ix.defined[rid]:
                s = int(ix.cur[rid])
                ui, rows = self._eng._locate([s])
                u, row = self._eng.units[int(ui[0])], int(rows[0])
                t = int(u.a("REC_T")[row])
                gone = bool(ix.tomb[rid])
                out = _Latest(int(u.a("REC_REV")[row]), KINDS[int(u.a("REC_KIND")[row]) - 1], gone,
                              u.names[t] if t else None, bool(u.du_mask(np.array([row]))[0]) and not gone)
        if len(self._seen) > 200000:
            self._seen.clear()
        self._seen[id] = out
        return out

    def has(self, id):
        """True if `id` has a live record in this volume."""
        got = self._latest(id)
        return got is not None and not got.gone

    def _type_of(self, id):
        got = self._latest(id)
        return got.t if got is not None else None

    def _du_ok(self, r):
        ok = du_rule(r, self.registry)
        if ok and r["k"] == "link":
            for e in r["ends"]:
                if "vol" not in e:
                    got = self._latest(e["id"])
                    if got is None and not e.get("pin") and self.registry.external_du(e["id"]):
                        continue
                    if got is None or not got.du_ok:
                        return False
        if ok and r["k"] == "reading":
            if "vol" in r["about"]:
                return r["rater"] == "du"
            got = self._latest(r["about"]["id"])
            ok = got is not None and got.du_ok
        if ok and r["k"] == "vec":
            got = self._latest(r["of"])
            ok = got is not None and got.du_ok
        return ok

    def _remember(self, r, line):
        ok = self._du_ok(r)
        self._t_state[r["id"]] = _Latest(r.get("rev", 0), r["k"], False, r.get("t"), ok)
        if r["k"] == "tombstone":
            prev = self._latest(r["of"])
            if prev is not None:
                self._t_state[r["of"]] = _Latest(prev.rev, prev.kind, True, prev.t, False)
        if r["k"] == "vec":
            self._t_dims[r["space"]] = r["dim"]
        self._t_lines.append(line)
        self._t_recs.append(r)
        self._t_bytes += len(line)

    # ------------------------------------------------------------ append
    def append(self, rec):
        """Validate, give the record its seq, and append its frame to the live tail. Returns the seq."""
        with self._lock:
            if self._closed:
                raise IOError("writer is closed")
            r = dict(rec)
            if "seq" in r:
                raise Refused("V01", "seq is assigned by the writer")
            if "conf" in r:
                r["conf"] = door_conf(r["conf"])
            r["seq"] = self._next
            line = validate(r, self.registry, self._type_of)
            k = r["k"]
            prev = self._latest(r["id"])
            if prev is None:
                if r.get("rev", 1) != 1:
                    raise Refused("V03", "%s: the first write of an id has rev 1" % r["id"])
            else:
                if prev.gone:
                    raise Refused("V02", "%s: an id is never reused after a tombstone" % r["id"])
                if k != prev.kind or r.get("rev") != prev.rev + 1 or not prev.rev:
                    raise Refused("V03", "%s: a revision keeps its kind and has rev %d" % (r["id"], prev.rev + 1))
            if k == "reading" and "vol" not in r["about"] and self._latest(r["about"]["id"]) is None:
                raise Refused("V23", "about %s: no such record in this volume" % r["about"]["id"])
            if k in ("link", "reading"):
                for e in (r["ends"] if k == "link" else [r["about"]]):
                    peer = self.peers.get(e.get("vol"))     # a volume not handed in stays unchecked until read
                    if peer is not None and not peer.has(e["id"]):
                        raise Refused("V28", "%s: no record %s in volume %s" % (r["id"], e["id"], e["vol"]))
            if k == "vec" and self._t_dims.get(r["space"], r["dim"]) != r["dim"]:
                raise Refused("V15", "vec dim differs from earlier vectors of %s in this tail" % r["space"])
            if self.enforce_v11 and r["visibility"] == "du" and not self._du_ok(r):
                raise Refused("V11", "%s declares visibility du but the Du rule (spec 4.5) hides it" % r["id"])
            _hit("append.before")
            self._tf.write(fmt.frame(r["seq"], line))
            self._tf.flush()
            if self._jf is not None:
                self._jf.write(line + b"\n")
                self._jf.flush()
            self._next += 1
            self._remember(r, line)
            self._dirty_frames += 1
            self._dirty_bytes += len(line) + fmt.FRAME_HDR
            if self._dirty_frames >= self.fsync_frames or self._dirty_bytes >= self.fsync_bytes:
                self._sync()
            if self.auto_seal and not self.seal_refused and \
                    (len(self._t_lines) >= self.seal_records or self._t_bytes >= self.seal_bytes):
                self.seal()
            return r["seq"]

    def append_many(self, recs):
        return [self.append(r) for r in recs]

    def mint_text(self, text, **env):
        """Mint `text` as a TEXT/1 block and return its id. Idempotent: an existing id is not rewritten (4.1.3)."""
        with self._lock:
            tid = text_id(text)
            if self._latest(tid) is None:
                self.append(text_block(text, **env))
            return tid

    def checkpoint(self, id, note, cut=None, **env):
        rec = {"k": "checkpoint", "id": id, "note": note, "cut": cut or {}}
        rec.update(env)
        seq = self.append(rec)
        self.commit()
        return seq

    @property
    def last_seq(self):
        return self._next - 1

    # ------------------------------------------------------------ durability (4.3.2)
    def _sync(self):
        if self._dirty_frames:
            self._tf.flush()
            os.fsync(self._tf.fileno())
            if self._jf is not None:
                self._jf.flush()
                os.fsync(self._jf.fileno())
            self.fsyncs += 1
        self._dirty_frames = self._dirty_bytes = 0
        self._last_sync = time.monotonic()

    def _syncer(self):
        while not self._stop.wait(min(0.25, self.fsync_s / 4)):
            if self._dirty_frames and time.monotonic() - self._last_sync >= self.fsync_s:
                with self._lock:
                    if not self._closed:
                        self._sync()

    def commit(self):
        """Force the group commit now; returns when the tail (and journal) are on disk."""
        with self._lock:
            self._sync()

    # ------------------------------------------------------------ seal (4.3.4, 4.4.3)
    def _dict(self, enc):
        names = sorted(n for n in os.listdir(self._p("dict")) if n.endswith(".zdict"))
        if names:
            with open(self._p("dict", names[-1]), "rb") as f:
                return zstd.ZstdDict(f.read()), int(names[-1].split(".")[0])
        if self.train_dict and len(enc.rest) >= fmt.DICT_MIN_ITEMS:
            try:
                zd = zstd.train_dict(enc.rest, fmt.DICT_SIZE)
            except zstd.ZstdError as e:
                log.warning("DuX1 N1: dictionary training failed (%s); sealing without one", e)
                return None, 0
            with open(self._p("dict", "00000001.zdict"), "wb") as f:
                f.write(zd.dict_content)
                fmt.fsync_file(f)
            return zstd.ZstdDict(zd.dict_content), 1
        return None, 0

    def seal(self):
        """Seal the live tail into a segment. Returns the segment number, or None if the tail is empty.
        Raises SealRefused (and stops sealing this volume) if the round-trip check fails."""
        with self._lock:
            if not self._t_lines:
                return None
            if self.seal_refused:
                raise SealRefused("%s: sealing was stopped by an earlier refusal" % self.path)
            self._sync()
            segno = len(self.entries) + 1
            seq_lo, n = self._tail_first, len(self._t_lines)
            ctx = self._ctx
            t1 = b"".join(l + b"\n" for l in self._t_lines)
            h1 = fmt.sha(t1)
            made = []
            tmp = self._p("seg", "%08d.dxs.tmp" % segno)
            final = self._p("seg", "%08d.dxs" % segno)
            try:
                enc = encode(self._t_recs, ctx)
                zd, dict_id = self._dict(enc)
                data, _ = build_segment(enc, self.uuid, segno, seq_lo, h1, zd, dict_id)
                vec_bytes = {}
                for space, (dim, vrow, vof, mat) in enc.vecs.items():
                    s16 = fmt.space16(space)
                    vec_bytes[self._p("cold", "%08d.%s.f32" % (segno, s16))] = fmt.vec_file(2, dim, segno, space, vrow, vof, mat)
                    vec_bytes[self._p("vec", "%08d.%s.q8" % (segno, s16))] = fmt.vec_file(1, dim, segno, space, vrow, vof, mat)
                for p, b in [(tmp, data)] + sorted(vec_bytes.items()):
                    made.append(p)
                    with open(p, "wb") as f:
                        f.write(b)
                        fmt.fsync_file(f)
                _hit("seal.built")
                why = self._round_trip(tmp, ctx, segno, seq_lo, n, h1, zd, dict_id, vec_bytes)
            except Exception as e:                        # an encoder failure is a refusal too, never a bad segment
                why = "%s: %s" % (type(e).__name__, e)
            if why:
                for p in made:
                    if os.path.exists(p):
                        os.remove(p)
                self.seal_refused = True
                log.error("SEAL REFUSED %s segment %d: %s", self.path, segno, why)
                raise SealRefused("SEAL REFUSED %s segment %d: %s" % (self.path, segno, why))
            cold = self._p("cold", "%08d.jsonl.zst" % segno)
            with open(cold, "wb") as f:
                f.write(zstd.compress(t1, level=fmt.COLD_LEVEL))
                fmt.fsync_file(f)
            os.replace(tmp, final)
            _hit("seal.renamed")
            self.chain = fmt.chain_next(self.chain, h1, seq_lo, seq_lo + n - 1)
            at = enc.arr["REC_AT"]
            entry = {"segno": segno, "n_rows": n, "seq_lo": seq_lo, "seq_hi": seq_lo + n - 1,
                     "rid_base": enc.rid_base, "n_new": len(enc.new_ids), "t_min": float(at.min()),
                     "t_max": float(at.max()), "content_hash": h1, "chain": self.chain,
                     "file_hash": fmt.sha(data[:len(data) - fmt.TRAILER])}
            with open(self._p("SEGMENTS"), "ab") as f:
                f.write(fmt.dir_entry(entry))
                fmt.fsync_file(f)                         # the commit point
            _hit("seal.committed")
            if self.proving:
                with open(self._p("text", "%08d.jsonl" % segno), "wb") as f:
                    f.write(t1)
                    fmt.fsync_file(f)
                self._jf.close()
                self._jf = open(self._p("text", "journal.jsonl"), "wb")
            old = self._tail_path
            self._tf.close()
            self._tail_first = seq_lo + n
            self._tail_path = self._p("tail", "%016x.dxt" % self._tail_first)
            self._tf = open(self._tail_path, "wb")
            self._tf.write(fmt.tail_header(self.uuid, self._tail_first, self.chain))
            fmt.fsync_file(self._tf)
            os.remove(old)
            self._t_lines, self._t_recs, self._t_bytes, self._t_state, self._t_dims = [], [], 0, {}, {}
            self._open_engine()
            if self.leak_test:
                from .lab import leak_test
                probs = leak_test(self.path, registry=self.registry, segment=segno, max_ids=self.leak_ids)
                self._check_log({"what": "seal", "segment": segno, "leak": len(probs)})
                if probs:
                    log.error("DuX1 N1 LEAK %s segment %d: %s", self.path, segno, probs[:3])
                    raise AssertionError("Du-view leak test failed after sealing segment %d: %s" % (segno, probs[:3]))
            return segno

    def _round_trip(self, tmp, ctx, segno, seq_lo, n, h1, zd, dict_id, vec_bytes):
        """Spec 4.4.3. Returns None when both checks pass, else the reason."""
        u = SegmentUnit(self.path, tmp, use_mmap=False)
        base = ctx.rid_base

        def resolve(rids):
            rids = np.asarray(rids, np.int64)
            out = [None] * len(rids)
            old = np.flatnonzero(rids < base)
            new = np.flatnonzero(rids >= base)
            for x, s in zip(old.tolist(), self._eng.ids_of(rids[old])):
                out[x] = s
            for x, s in zip(new.tolist(), u.own_ids(rids[new])):
                out[x] = s
            return out
        u.resolve = resolve
        try:
            lines = u.lines(np.arange(n))
            t2 = b"".join(l + b"\n" for l in lines)
            if fmt.sha(t2) != h1:
                bad = next((i for i, (a, b) in enumerate(zip(lines, self._t_lines)) if a != b), min(len(lines), n))
                return "check 1: the text rendered from the segment differs from the tail at seq %d" % (seq_lo + bad)
            enc2 = encode([json.loads(l) for l in lines], ctx)
            data2, foot2 = build_segment(enc2, self.uuid, segno, seq_lo, fmt.sha(t2), zd, dict_id)
            if [e["hash"] for e in foot2] != [e["hash"] for e in u.entries] or len(foot2) != len(u.entries):
                names = [e["id"] for a, e in zip(foot2, u.entries) if a["hash"] != e["hash"]]
                return "check 2: re-encoding the text gives different bytes in sections %s" % names
            for space, (dim, vrow, vof, mat) in enc2.vecs.items():
                s16 = fmt.space16(space)
                for p, codec in ((self._p("cold", "%08d.%s.f32" % (segno, s16)), 2), (self._p("vec", "%08d.%s.q8" % (segno, s16)), 1)):
                    with open(p, "rb") as f:
                        if f.read() != fmt.vec_file(codec, dim, segno, space, vrow, vof, mat):
                            return "check 2: vector file %s differs on re-encoding" % os.path.basename(p)
            return None
        finally:
            u.close()

    def _check_log(self, obj):
        obj = dict(obj, at=time.time(), volume=self.meta.get("volume"))
        with open(self._p("text", "check.log"), "ab") as f:
            f.write(canon_jcs(obj).encode("utf-8") + b"\n")

    # ------------------------------------------------------------ close
    def _release(self):
        for f in (self._tf, self._jf):
            try:
                if f is not None:
                    f.close()
            except OSError:
                pass
        if self._eng is not None:
            self._eng.close()
        if self._lockfd is not None:
            os.close(self._lockfd)
            self._lockfd = None

    def close(self, seal=None):
        """Clean shutdown. Seals when asked, or by default when the tail holds 4,096 or more records."""
        with self._lock:
            if self._closed:
                return
            try:
                if (seal or (seal is None and len(self._t_lines) >= 4096)) and not self.seal_refused:
                    self.seal()
                self._sync()
            finally:
                self._closed = True
                self._stop.set()
                self._release()
        self._thread.join(timeout=2)

    def abandon(self):
        """Stand-in for a killed process (tests): drop the handles and the lock without sync or seal."""
        with self._lock:
            self._closed = True
            self._stop.set()
            self._release()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
