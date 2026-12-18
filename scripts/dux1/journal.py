"""DuX1 journal: an append-only text file, one JSON record per line (layer 2 of SPEC.md).

Writing is safe across processes (J-5837): one writer per folder (an OS lock, freed when the process dies); a
damaged line stays in the journal, is copied to quarantine/<volume>.damaged.jsonl and no longer blocks writes;
`append_committed` makes records visible without re-hashing any volume (commit.json), `complete_run` / `seal` hash
them; `backup` / `restore` copy a folder with digests. Full integrity check: validate.validate_dir.

Standalone, stdlib only. Never imports core/, nodes/ or lab_env. Never writes under data/.
A volume is <name>.dux1 (old name .jsondu still reads). A folder of volumes has one manifest.json naming every volume per completed run.
"""
import base64
import contextlib
import hashlib
import json
import os
import re
import shutil
import threading
import time

FORMAT = 1
FORMAT_VERSION = 1                    # highest header `format_version` this reader understands (D-1130 change 2)
FEATURES = frozenset({"canon_jcs"})   # header `requires` names this reader knows; any other name is refused
WRITE_REQUIRES = ("canon_jcs",)       # what a volume written now declares it needs (change 4: RFC 8785 sums)
EXT = ".dux1"                        # volume extension written now (D-1117)
OLD_EXT = ".jsondu"                   # pre-rename volumes still read
HEAD_KEY, OLD_HEAD_KEY = "dux1", "jsondu"
MANIFEST_KEY, OLD_MANIFEST_KEY = "dux1_manifest", "jsondu_manifest"
SCHEMA = "du-0"
VERSION = "0.1"                      # converter / writer version, goes in `via` and the manifest
MANIFEST = "manifest.json"
INPROGRESS = "run.inprogress.json"
COMMIT = "commit.json"               # live commits since the last manifest run: {volume: {last_seq, end_offset}}
LOCK = "writer.lock"
DAMAGED_DIR = "quarantine"
BACKUP_INFO = "BACKUP.json"
LOCK_TIMEOUT = 30.0

KINDS = ("block", "rel", "bracket", "member", "rev", "tombstone", "checkpoint", "quarantine", "space",
         "assess", "pattern", "geom", "measure")       # the last four are reserved: accepted, not yet produced
DEFINING = ("block", "rel", "bracket", "member", "space", "assess", "pattern", "geom", "measure")
AUTHORS = ("world", "instrument", "du", "founder", "script", "agent")   # agent: a model that read and wrote (J-5385)
VISIBILITY = ("du", "lab")
REQUIRED = {
    "block": ("id", "t", "by", "via", "visibility", "body"),
    "rel": ("id", "t", "by", "via", "visibility", "from", "to", "tier"),
    "bracket": ("id", "t", "by", "via", "visibility"),
    "member": ("id", "br", "by", "via", "visibility"),
    "space": ("id", "t", "by", "via", "visibility", "kind", "axes"),
    "rev": ("id", "rev", "replaces", "of_kind"),
    "tombstone": ("id", "of"),
    "checkpoint": ("id",),
    "quarantine": ("id", "volume", "from_seq", "to_seq", "why"),
    "geom": ("id", "t", "by", "via", "visibility", "body"),
    "measure": ("id", "t", "by", "via", "visibility", "body"),
    "pattern": ("id", "t", "by", "via", "visibility", "body"),
    "assess": ("id", "t", "by", "via", "visibility", "body"),
}
TIERS = ("observed", "asserted", "precedes", "influences", "causes")
TIER_RANK = {"observed": 0, "asserted": 0, "precedes": 1, "influences": 2, "causes": 3}   # strength of the claim
TYPE_RE = re.compile(r"^[A-Z][A-Z0-9_]*/[0-9]+$")

# Payload type registry: name -> set of known versions. A type or version not listed here is experimental and
# may only be written with status "candidate" (validator rule V12).
TYPES = {
    "OBJECT": {1}, "OBSERVATION": {1}, "HYPOTHESIS": {1}, "EXPERIENCE": {1}, "EXTERNAL": {1},
    "TUPLE_SAMPLE": {1}, "SPACE": {1}, "EPISODE": {1},
    "OBSERVATION_OF": {1}, "HYPOTHESIS_ABOUT": {1}, "SUPPORTS": {1}, "SUPERSEDES": {1},
}
for _edge in ("resolves", "transformed_into", "dreamt_from", "answers", "part_of", "t4_crossing_evidence",
              "kept_from", "co_recalled_developing", "correspondence_with", "wrote_to", "received_from"):
    TYPES[_edge.upper()] = {1}       # the relation types memory_edges holds today
# Phase 0b: schema-volume record types, the tuple volume, script findings, and the remaining record kinds.
for _name in ("PAYLOAD_TYPE", "REL_TYPE", "TUPLE_TYPE", "MAPPING", "PROJECTION", "QUESTION", "REL_RULE",
              "SCENE", "OBJECTS_STATE", "BODY_STATE", "TUPLE", "SAME_IN", "DISPUTED", "UNSETTLED",
              "CONCEPT", "TABLET", "THEME", "MANIFESTATIONS", "SOUND_STRING", "MEASURE", "ROLE_PATTERN",
              "EMBEDDING"):
    TYPES[_name] = {1}
# Entities (D-1237, D-1239; J-5404): OF_ENTITY links a record to the entity record it is about or belongs to (an
# entity is a record, not a volume); OWN_CONFIDENCE is the one assessment kind reader `du` may read, and only when
# Du is its rater and it was written from an act of his own.
ENTITY_REL = "OF_ENTITY"
OWN_TYPE = "OWN_CONFIDENCE/1"
for _name in (ENTITY_REL, "OWN_CONFIDENCE"):
    TYPES[_name] = {1}
UPGRADES = {}                         # (name, from_version, to_version) -> function(body) -> body

FIELD_ORDER = ("k", "seq", "id", "t", "rev", "replaces", "of_kind", "of", "by", "via", "visibility", "status",
               "origin", "obs_status", "claim_status", "tier", "from", "from_vol", "to", "chain", "br", "add", "remove", "times",
               "null_why", "scale", "built_from", "labels", "footprint",
               "src", "evidence", "rule", "kind", "parent", "axes", "domain", "domain_basis", "metric", "volume", "from_seq", "to_seq", "why",
               "note", "at_seq", "body")


def register_type(name, version, upgrade_from=None, upgrade=None):
    """Add a payload type version. `upgrade` is the written conversion from `upgrade_from` to `version`."""
    TYPES.setdefault(name, set()).add(version)
    if upgrade is not None:
        UPGRADES[(name, upgrade_from, version)] = upgrade


def split_type(t):
    name, _, ver = t.partition("/")
    return name, int(ver)


def read_as(rec, version):
    """Return the record's body as payload `version`. Old records are read by their own version or through a
    registered conversion; a field's meaning never changes."""
    name, have = split_type(rec["t"])
    body = rec.get("body")
    while have < version:
        fn = UPGRADES.get((name, have, have + 1))
        if fn is None:
            raise ValueError("no written conversion %s/%d -> /%d" % (name, have, have + 1))
        body = fn(json.loads(json.dumps(body)))
        have += 1
    if have != version:
        raise ValueError("%s is version %d, asked for %d" % (rec.get("id"), have, version))
    return body


def canon(obj):
    """Legacy canonical text of a JSON value (rule `py1`): sorted keys, no spaces, non-ASCII kept, NaN refused.
    Still the rule for volumes whose header does not require `canon_jcs`, and for content hashes inside ids
    (shared-block ids hash this form, so it must never change)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _jcs_number(x):
    """RFC 8785 section 3.2.2.3: a number as ECMAScript Number-to-string. Integers beyond 2**53 are refused
    (the RFC reads every number as an IEEE double; write such a value as a string)."""
    if isinstance(x, int):
        if abs(x) > 2 ** 53:
            raise ValueError("integer beyond 2**53 cannot be written under RFC 8785; store it as a string")
        return str(x)
    if x != x or x in (float("inf"), float("-inf")):
        raise ValueError("NaN and infinity are not JSON")
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    mant, _, e = repr(abs(x)).partition("e")        # Python's repr gives the shortest digits that round-trip
    ip, _, fp = mant.partition(".")
    ds = ip + fp
    lead = len(ds) - len(ds.lstrip("0"))
    n = len(ip) + (int(e) if e else 0) - lead       # value = 0.DIGITS x 10**n
    ds = ds.strip("0")
    k = len(ds)
    if k <= n <= 21:
        out = ds + "0" * (n - k)
    elif 0 < n <= 21:
        out = ds[:n] + "." + ds[n:]
    elif -6 < n <= 0:
        out = "0." + "0" * (-n) + ds
    else:
        ex = n - 1
        out = (ds if k == 1 else ds[0] + "." + ds[1:]) + "e" + ("+" if ex >= 0 else "-") + str(abs(ex))
    return sign + out


def canon_jcs(obj):
    """RFC 8785 (JSON Canonicalization Scheme) text of a JSON value: object keys sorted by UTF-16 code unit, no
    whitespace, strings escaped by the RFC's minimal rule, numbers as ECMAScript prints them."""
    if obj is True:
        return "true"
    if obj is False:
        return "false"
    if obj is None:
        return "null"
    if isinstance(obj, (int, float)):
        return _jcs_number(obj)
    if isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False)
    if isinstance(obj, (list, tuple)):
        return "[" + ",".join(canon_jcs(v) for v in obj) + "]"
    if isinstance(obj, dict):
        return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + canon_jcs(obj[k])
                              for k in sorted(obj, key=lambda k: k.encode("utf-16-be", "surrogatepass"))) + "}"
    raise TypeError("not a JSON value: %r" % type(obj))


def checksum(rec, rule="jcs"):
    """First 16 hex digits of SHA-256 over the record without `sum`. `rule` is `jcs` (RFC 8785, volumes that
    require `canon_jcs`) or `py1` (older volumes)."""
    body = {k: v for k, v in rec.items() if k != "sum"}
    text = canon_jcs(body) if rule == "jcs" else canon(body)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def encode_line(rec, rule="jcs"):
    """One record as one line of bytes. Known fields first in a fixed order, unknown fields after, `sum` last."""
    out = {}
    for k in FIELD_ORDER:
        if k in rec:
            out[k] = rec[k]
    for k in sorted(rec):
        if k not in out and k != "sum":
            out[k] = rec[k]
    out["sum"] = checksum(out, rule)
    return (json.dumps(out, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def content_key(rec):
    """What a record says, without where it sits (seq, rev, checksum). Used to decide whether a source changed."""
    skip = ("seq", "sum", "rev", "replaces", "of_kind", "k")
    return canon({k: v for k, v in rec.items() if k not in skip})


def volume_path(folder, volume):
    """The new name, unless only an old-name volume exists in the folder."""
    p = os.path.join(folder, volume + EXT)
    old = os.path.join(folder, volume + OLD_EXT)
    return old if (not os.path.exists(p) and os.path.exists(old)) else p


def volume_names(folder):
    """Volume names on disk, either extension, sorted, each once."""
    out = set()
    for f in os.listdir(folder):
        for e in (EXT, OLD_EXT):
            if f.endswith(e):
                out.add(f[:-len(e)])
    return sorted(out)


def header_ok(rec, volume):
    """True when a first line is a header for this volume under the new or the old key."""
    return bool(rec) and (rec.get(HEAD_KEY) == FORMAT or rec.get(OLD_HEAD_KEY) == FORMAT) and rec.get("volume") == volume


def header_refusal(head):
    """None when this reader may read a volume with this header, else the named reason (D-1130 change 2).
    A header without `format_version` or `requires` is a version-1 volume that requires nothing."""
    if not isinstance(head, dict):
        return None
    ver = head.get("format_version", 1)
    if not isinstance(ver, int) or isinstance(ver, bool) or ver > FORMAT_VERSION:
        return "format_version %r is newer than this reader understands (%d)" % (ver, FORMAT_VERSION)
    req = head.get("requires", [])
    if not isinstance(req, list):
        return "requires is not a list"
    unknown = [r for r in req if r not in FEATURES]
    if unknown:
        return "requires unknown feature(s) %s" % ", ".join(repr(u) for u in unknown)
    return None


def sum_rule(head):
    """The checksum rule a volume declares: `jcs` when its header requires `canon_jcs`, else the older `py1`."""
    req = head.get("requires", []) if isinstance(head, dict) else []
    return "jcs" if isinstance(req, list) and "canon_jcs" in req else "py1"


def read_header(path):
    """The first line of a volume as a dict, or None when it is missing or not an object."""
    try:
        with open(path, "rb") as f:
            rec = json.loads(f.readline().decode("utf-8"))
        return rec if isinstance(rec, dict) else None
    except (OSError, ValueError):
        return None


class LockTimeout(IOError):
    pass


_HELD = {}                            # folder -> {"fd", "tid", "count", "open": volumes with a writer}
_GUARD = threading.Lock()


def _try_os_lock(fd):
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def lock_folder(folder, timeout=None):
    """Take the folder's single-writer lock (re-entrant in one thread). Returns the key for `unlock_folder`.
    The manifest names every volume, so the lock is per folder, not per volume."""
    key = os.path.normcase(os.path.realpath(folder))
    me = threading.get_ident()
    end = time.monotonic() + (LOCK_TIMEOUT if timeout is None else timeout)
    while True:
        with _GUARD:
            held = _HELD.get(key)
            if held is not None and held["tid"] == me:
                held["count"] += 1
                return key
            if held is None:
                os.makedirs(folder, exist_ok=True)
                fd = os.open(os.path.join(folder, LOCK), os.O_RDWR | os.O_CREAT)
                if _try_os_lock(fd):
                    _HELD[key] = {"fd": fd, "tid": me, "count": 1, "open": set()}
                    return key
                os.close(fd)
        if time.monotonic() >= end:
            raise LockTimeout("%s: another writer holds the folder" % folder)
        time.sleep(0.01)


def unlock_folder(key):
    with _GUARD:
        held = _HELD[key]
        held["count"] -= 1
        if not held["count"]:
            os.close(held["fd"])          # closing the handle frees the OS lock
            del _HELD[key]


@contextlib.contextmanager
def folder_lock(folder, timeout=None):
    key = lock_folder(folder, timeout)
    try:
        yield
    finally:
        unlock_folder(key)


def _patiently(fn):
    """Windows refuses a rename or open for a moment while another process has the file open: try again."""
    for attempt in range(200):
        try:
            return fn()
        except PermissionError:
            if attempt == 199:
                raise
            time.sleep(0.01)


def _write_json(folder, name, obj):
    """Atomic, durable replace of one small JSON file."""
    tmp = os.path.join(folder, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.flush()
        _fsync(f.fileno())
    _patiently(lambda: os.replace(tmp, os.path.join(folder, name)))
    fsync_dir(folder)


def _read_json(folder, name):
    def read():
        try:
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return None
    return _patiently(read)


def damaged_path(folder, volume):
    return os.path.join(folder, DAMAGED_DIR, volume + ".damaged.jsonl")


def damaged_lines(folder, volume):
    """Every damaged line a writer has set aside for this volume, with its bytes."""
    try:
        with open(damaged_path(folder, volume), encoding="utf-8") as f:
            out = []
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue            # a kill while noting; the journal still holds the line and it is noted again
            return out
    except FileNotFoundError:
        return []


def _note_damaged(folder, volume, found):
    """Copy damaged lines (off, err, raw) to the sidecar, each once. The journal itself is never rewritten."""
    have = {(d["off"], d["sha256"]) for d in damaged_lines(folder, volume)}
    new = [{"volume": volume, "off": off, "len": len(raw), "err": err, "sha256": hashlib.sha256(raw).hexdigest(),
            "raw_b64": base64.b64encode(raw).decode("ascii"), "seen": time.time()}
           for off, err, raw in found if (off, hashlib.sha256(raw).hexdigest()) not in have]
    if new:
        os.makedirs(os.path.join(folder, DAMAGED_DIR), exist_ok=True)
        with open(damaged_path(folder, volume), "ab") as f:
            for d in new:
                f.write(b"\n" + json.dumps(d).encode("utf-8") + b"\n")
            f.flush()
            _fsync(f.fileno())


def _tail_without_newline(path):
    """(offset, bytes) of a last line that has no newline, or None."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        f.seek(size - 1)
        if f.read(1) == b"\n":
            return None
        step = 1 << 16
        while True:
            start = max(0, size - step)
            f.seek(start)
            data = f.read(size - start)
            cut = data.rfind(b"\n")
            if cut >= 0 or start == 0:
                return start + cut + 1, data[cut + 1:]
            step *= 2


def scan(path, start=0, rule=None):
    """Yield one dict per physical line: lineno (1-based), off, len, rec (or None), err (or None), raw.
    err is one of: bad_json, truncated (no newline at end of file), bad_checksum, not_object.
    Each line's checksum is checked under the rule the volume's own header declares."""
    with open(path, "rb") as f:
        f.seek(start)
        off = start
        lineno = 1 if start else 0         # from an offset, line numbers are relative and line 1 is already past
        rule = rule or "py1"
        for raw in f:
            lineno += 1
            n = len(raw)
            rec, err = None, None
            if not raw.endswith(b"\n"):
                err = "truncated"
            try:
                rec = json.loads(raw.decode("utf-8"))
            except Exception:
                rec, err = None, (err or "bad_json")
            if rec is not None and not isinstance(rec, dict):
                rec, err = None, "not_object"
            if lineno == 1 and rec is not None:
                rule = sum_rule(rec)
            if rec is not None and err is None and lineno > 1:
                if rec.get("sum") != checksum(rec, rule):
                    err = "bad_checksum"
            yield {"lineno": lineno, "off": off, "len": n, "rec": rec, "err": err, "raw": raw}
            off += n


class VolumeWriter:
    """Append-only writer for one volume. Assigns the per-volume sequence number and the checksum.
    Holds the folder lock until `close`. Damaged lines are noted in the sidecar (`self.damaged`) and left in place.
    `resume=True` reads only what follows the last live commit instead of the whole volume."""

    def __init__(self, folder, volume, resume=False):
        self.volume = volume
        self.last_seq = 0
        self.appended = 0
        self.first_new_seq = None
        self.rule = "jcs"
        self.damaged = []
        self.f = None
        self._key = lock_folder(folder)
        try:
            if volume in _HELD[self._key]["open"]:
                raise IOError("volume %s already has an open writer" % volume)
            self.path = volume_path(folder, volume)
            if os.path.exists(self.path) and os.path.getsize(self.path) > 0:
                self._open_existing(folder, resume)
            else:
                self.f = open(self.path, "ab")
                head = {HEAD_KEY: FORMAT, "volume": volume, "schema": SCHEMA, "format_version": FORMAT_VERSION,
                        "requires": list(WRITE_REQUIRES)}
                self.f.write((json.dumps(head, separators=(",", ":")) + "\n").encode("utf-8"))
            _HELD[self._key]["open"].add(volume)
        except BaseException:
            if self.f is not None:
                self.f.close()
            unlock_folder(self._key)
            raise

    def _open_existing(self, folder, resume):
        head = read_header(self.path)
        why = header_refusal(head)
        if why:
            raise IOError("%s: refused, %s" % (self.path, why))
        if not header_ok(head, self.volume):
            raise IOError("%s: the header line is damaged; restore the volume from a backup" % self.path)
        self.rule = sum_rule(head)       # an older volume keeps the rule it was written under
        torn = _tail_without_newline(self.path)
        if torn:                         # a killed writer: keep the bytes, end the line so nothing glues onto it
            _note_damaged(folder, self.volume, [(torn[0], "truncated", torn[1])])
            self.damaged.append((torn[0], "truncated"))
            with open(self.path, "ab") as f:
                f.write(b"\n")
                f.flush()
                _fsync(f.fileno())
        start = 0
        mark = (_read_json(folder, COMMIT) or {}).get(self.volume) if resume else None
        if mark and 0 < mark["end_offset"] <= os.path.getsize(self.path):
            with open(self.path, "rb") as f:
                f.seek(mark["end_offset"] - 1)
                if f.read(1) == b"\n":
                    start, self.last_seq = mark["end_offset"], mark["last_seq"]
        bad = []
        for ln in scan(self.path, start, self.rule):
            if not start and ln["lineno"] == 1:
                continue
            if ln["err"] or not isinstance(ln["rec"].get("seq"), int):
                bad.append((ln["off"], ln["err"] or "no_seq", ln["raw"]))
            else:
                self.last_seq = max(self.last_seq, ln["rec"]["seq"])
        if bad:
            _note_damaged(folder, self.volume, bad)
            self.damaged += [(off, err) for off, err, _raw in bad if (off, "truncated") not in self.damaged]
        # a damaged committed line may have held the highest number: never give a committed number out twice
        run = last_run(folder)
        if run:
            self.last_seq = max(self.last_seq, run["volumes"].get(self.volume, {}).get("last_seq", 0))
        self.f = open(self.path, "ab")

    def append(self, rec):
        rec = dict(rec)
        self.last_seq += 1
        rec["seq"] = self.last_seq
        if self.first_new_seq is None:
            self.first_new_seq = self.last_seq
        self.f.write(encode_line(rec, self.rule))
        self.appended += 1
        return self.last_seq

    def sync(self):
        """Flush and fsync what has been written so far (D-1130 change 1)."""
        self.f.flush()
        _fsync(self.f.fileno())

    def close(self):
        if self.f.closed:
            return
        try:
            self.sync()
        finally:
            self.abandon()

    def abandon(self):
        """Let the file and the lock go without an fsync (the error path)."""
        if self.f.closed:
            return
        try:
            self.f.close()
        finally:
            _HELD[self._key]["open"].discard(self.volume)
            unlock_folder(self._key)


FAULT = None        # tests set this to a function(point); it may raise to stand for a killed writer


def _hit(point):
    """A named place in the write sequence where a test can stop the writer (D-1130 change 1)."""
    if FAULT is not None:
        FAULT(point)


def _fsync(fd):
    os.fsync(fd)


def fsync_dir(folder):
    """fsync a directory so a new or renamed file's entry is durable. Windows cannot open a directory
    for fsync; there it does nothing and returns False (NTFS journals the entry itself)."""
    try:
        fd = os.open(folder, os.O_RDONLY)
    except OSError:
        return False
    try:
        _fsync(fd)
        return True
    except OSError:
        return False
    finally:
        os.close(fd)


def file_digest(path, upto=None):
    h = hashlib.sha256()
    left = os.path.getsize(path) if upto is None else upto
    with open(path, "rb") as f:
        while left > 0:
            chunk = f.read(min(1 << 20, left))
            if not chunk:
                break
            h.update(chunk)
            left -= len(chunk)
    return h.hexdigest()


def read_manifest(folder):
    return _read_json(folder, MANIFEST)


def last_run(folder):
    """The last completed manifest run, moved forward by any live commits since. `end_offset` and `sha256` stay
    those of the last hashing run (the sealed prefix); lines after it are covered by their own checksums."""
    marks = _read_json(folder, COMMIT) or {}       # read first: a seal between the two reads only moves forward
    m = read_manifest(folder)
    if not m or not m.get("runs"):
        return None
    run = m["runs"][-1]
    if run.get("completed") is not True:
        return None
    for name, mark in marks.items():
        v = run["volumes"].get(name)
        if v and mark["last_seq"] > v["last_seq"]:
            v["last_seq"] = v["records"] = mark["last_seq"]
    return run


def begin_run(folder, run_id, note=""):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, INPROGRESS), "w", encoding="utf-8") as f:
        json.dump({"run_id": run_id, "started": time.time(), "note": note}, f)


def complete_run(folder, run_id, volumes, sources, stats=None, expected=None):
    """Write the all-volume manifest for a finished run, atomically, then clear the in-progress marker.
    `volumes` maps name -> VolumeWriter (closed). Every expected volume is named, changed this run or not."""
    with folder_lock(folder):
        return _complete_run(folder, run_id, volumes, sources, stats, expected)


def _complete_run(folder, run_id, volumes, sources, stats, expected):
    m = read_manifest(folder) or {MANIFEST_KEY: 1, "runs": []}
    live = last_run(folder)
    prev = live["volumes"] if live else (m["runs"][-1]["volumes"] if m["runs"] else {})
    names = list(expected or [])
    for n in list(volumes) + list(prev):
        if n not in names:
            names.append(n)
    vols = {}
    for name in names:
        path = volume_path(folder, name)
        w = volumes.get(name)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        if w is not None:
            last, first, added = w.last_seq, w.first_new_seq, w.appended
        else:
            last, first, added = prev.get(name, {}).get("last_seq", 0), None, 0
        old = prev.get(name, {})
        # an unchanged volume keeps its digest: no re-hash, and damage since then is not written into a new one
        sha = (old["sha256"] if not added and old.get("sha256") and old.get("end_offset") == size
               else (file_digest(path) if size else None))
        vols[name] = {"file": os.path.basename(path), "first_seq": first, "last_seq": last, "records": last,
                      "run_records": added, "end_offset": size, "sha256": sha}
    run = {"run_id": run_id, "writer_version": VERSION, "format": FORMAT, "schema": SCHEMA,
           "finished": time.time(), "sources": sources, "volumes": vols, "stats": stats or {},
           "completed": True}
    m["runs"].append(run)
    _write_json(folder, MANIFEST, m)
    ip = os.path.join(folder, INPROGRESS)
    if os.path.exists(ip):
        os.remove(ip)
    return run


class View:
    """The current view over a folder of volumes: what counts now. The journal keeps every line."""

    def __init__(self):
        self.current = {}        # id -> record as it stands (latest revision), with "_volume" and "_line" set
        self.kind = {}           # id -> kind of the thing (block, rel, ...)
        self.members = {}        # bracket id -> ordered list of member ids
        self.tombstoned = {}     # id -> tombstone record
        self.quarantined = []    # (volume, from_seq, to_seq, why)
        self.issues = []         # every line that was set aside, with the reason. Never empty-by-silence.
        self.lines = {}          # volume -> list of (seq, id, k, off, len, counted)
        self.last_seq = {}       # volume -> last committed seq read
        self.refused = {}        # volume -> why this reader would not read it (unknown feature, newer format)
        self.revs = {}           # id -> [(rev, volume, seq, off, len, visibility, counted)], every revision line,
                                 # kept so a link that pins a revision (`to_rev`, sec 3.4b rule 3) can be served

    def by_type(self, name):
        return [r for r in self.current.values() if r.get("t", "").split("/")[0] == name]


def _active_quarantines(recs):
    """Quarantine records, newest first; one that sits inside a later active range is itself void."""
    active = []
    for vol, rec in sorted(recs, key=lambda x: -x[1]["seq"]):
        void = any(a[0] == vol and a[1] <= rec["seq"] <= a[2] for a in active)
        if not void:
            active.append((rec["volume"], rec["from_seq"], rec["to_seq"], rec["why"], vol, rec["seq"]))
    return active


def load_view(folder, include_uncommitted=False, volumes=None):
    """Read every volume named by the last completed manifest run and fold it into the current view.
    Damaged lines, lines past the committed end, and quarantined ranges are set aside and listed in
    view.issues. Nothing is skipped without a line there."""
    v = View()
    run = last_run(folder)
    if run is None and not include_uncommitted:
        v.issues.append({"rule": "V09", "volume": None, "line": None, "id": None,
                         "msg": "no completed manifest: nothing is readable"})
        return v
    names = volumes or (list(run["volumes"]) if run else
                        volume_names(folder))
    raw = {}
    quar = []
    for name in names:
        path = volume_path(folder, name)
        raw[name] = []
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            v.issues.append({"rule": "V08", "volume": name, "line": None, "id": None,
                             "msg": "expected volume is missing or empty"})
            continue
        why = header_refusal(read_header(path))
        if why:       # D-1130 change 2: refuse the volume, return nothing from it, say why
            v.refused[name] = why
            v.issues.append({"rule": "V14", "volume": name, "line": 1, "id": None, "msg": "refused: " + why})
            continue
        limit = run["volumes"].get(name, {}).get("last_seq", 0) if (run and not include_uncommitted) else None
        for ln in scan(path):
            if ln["lineno"] == 1:
                continue
            rec = ln["rec"]
            if ln["err"]:
                v.issues.append({"rule": "V02" if ln["err"] != "bad_checksum" else "V03", "volume": name,
                                 "line": ln["lineno"], "id": (rec or {}).get("id"), "msg": ln["err"]})
                continue
            if limit is not None and rec["seq"] > limit:
                v.issues.append({"rule": "V09", "volume": name, "line": ln["lineno"], "id": rec.get("id"),
                                 "msg": "past the last completed run (seq %d > %d): not read"
                                        % (rec["seq"], limit)})
                continue
            raw[name].append((ln, rec))
            v.last_seq[name] = rec["seq"]
            if rec.get("k") == "quarantine":
                quar.append((name, rec))
    v.quarantined = _active_quarantines(quar)

    def is_q(vol, seq):
        return any(q[0] == vol and q[1] <= seq <= q[2] for q in v.quarantined)

    for name in names:
        v.lines[name] = []
        for ln, rec in raw[name]:
            k = rec.get("k")
            q = is_q(name, rec["seq"])
            v.lines[name].append((rec["seq"], rec.get("id"), k, ln["off"], ln["len"], not q))
            if k in DEFINING or k == "rev":
                v.revs.setdefault(rec.get("id"), []).append((rec.get("rev", 1), name, rec["seq"], ln["off"], ln["len"],
                                                             rec.get("visibility", "lab"), not q))
            if q:
                continue
            rec = dict(rec)
            rec["_volume"], rec["_line"], rec["_off"], rec["_len"] = name, ln["lineno"], ln["off"], ln["len"]
            rid = rec.get("id")
            if k in DEFINING:
                rec.setdefault("rev", 1)
                v.current[rid] = rec
                v.kind[rid] = k
                v.tombstoned.pop(rid, None)
            elif k == "rev":
                if rid in v.current:
                    v.kind.setdefault(rid, rec.get("of_kind"))
                    v.current[rid] = rec
            elif k == "tombstone":
                if rec["of"] in v.current and v.current[rec["of"]]["_volume"] == name:
                    del v.current[rec["of"]]
                    v.tombstoned[rec["of"]] = rec
    for rid, rec in v.current.items():           # membership, from the member records still standing
        if v.kind.get(rid) == "member":
            lst = v.members.setdefault(rec["br"], [])
            for x in rec.get("add", []):
                if x not in lst:
                    lst.append(x)
    for rid, rec in v.current.items():
        if v.kind.get(rid) == "member":
            lst = v.members.get(rec["br"], [])
            for x in rec.get("remove", []):
                if x in lst:
                    lst.remove(x)
    return v


def public(rec):
    """A record without the reader-side bookkeeping keys load_view adds."""
    return {k: val for k, val in rec.items() if not k.startswith("_")}


def run_conversion(folder, run_id, desired, sources, expected, owner_prefix=None, stats=None,
                   stop_before_complete=False):
    """Append what changed since the last completed run, then write the manifest.

    desired: {volume: [record, ...]} with deterministic ids. For each record: new id -> appended; same content
    as the current view -> nothing written; different content -> a `rev` line; an id this converter wrote
    before (`via` starts with owner_prefix) that is no longer produced -> a `tombstone` line.
    An interrupted earlier run (lines past the last completed manifest) is quarantined first, never deleted.
    """
    writers = {}
    with folder_lock(folder):
        try:
            return _run_conversion(folder, run_id, desired, sources, expected, owner_prefix, stats,
                                   stop_before_complete, writers)
        finally:
            for w in writers.values():
                w.abandon()


def _run_conversion(folder, run_id, desired, sources, expected, owner_prefix, stats, stop_before_complete, writers):
    begin_run(folder, run_id)
    prev = last_run(folder)
    view = load_view(folder) if prev else View()
    counts = {"new": 0, "rev": 0, "tombstone": 0, "unchanged": 0, "quarantined_tail": 0}
    for name in expected:
        w = VolumeWriter(folder, name)
        writers[name] = w
        committed = prev["volumes"].get(name, {}).get("last_seq", 0) if prev else 0
        if w.last_seq > committed:         # also on a first run that was killed before its manifest
            counts["quarantined_tail"] += w.last_seq - committed
            w.append({"k": "quarantine", "id": "q:%s:%d-%d" % (name, committed + 1, w.last_seq),
                      "volume": name, "from_seq": committed + 1, "to_seq": w.last_seq,
                      "why": "interrupted run: lines after the last completed manifest"})
        want = desired.get(name, [])
        seen = set()
        for rec in want:
            rid = rec["id"]
            if rid in seen:
                raise ValueError("converter produced id twice: " + rid)
            seen.add(rid)
            cur = view.current.get(rid)
            if cur is None or cur["_volume"] != name:
                # new, or moved here from another volume (that volume tombstones its copy; it must come
                # earlier in `expected`, because the current view folds volumes in that order)
                w.append(rec)
                counts["new"] += 1
            elif content_key(public(cur)) == content_key(rec):
                counts["unchanged"] += 1
            else:
                new = dict(rec)
                new.update({"k": "rev", "of_kind": view.kind[rid], "rev": cur.get("rev", 1) + 1,
                            "replaces": cur.get("rev", 1)})
                w.append(new)
                counts["rev"] += 1
        if owner_prefix:
            for rid, cur in list(view.current.items()):
                if cur["_volume"] == name and rid not in seen and str(cur.get("via", "")).startswith(owner_prefix):
                    w.append({"k": "tombstone", "id": "tomb:%s:%d" % (rid, cur.get("rev", 1)), "of": rid,
                              "why": "source row no longer produced by the converter"})
                    counts["tombstone"] += 1
        if w.appended:
            # D-1130 change 1: segment first, then the closing checkpoint, then the directory. Never the reverse.
            w.sync()
            _hit("segment_synced")
            w.append({"k": "checkpoint", "id": "cp:%s:%s" % (run_id, name), "note": "end of run " + run_id})
            w.sync()
            _hit("checkpoint_synced")
        w.close()
        fsync_dir(folder)
        _hit("dir_synced")
    if stop_before_complete:
        return counts                       # simulates a crash: lines written, no manifest, marker left behind
    st = dict(stats or {})
    st["changes"] = counts
    complete_run(folder, run_id, writers, sources, st, expected)
    return counts


def quarantine_run(folder, run_id, why, new_run_id=None):
    """Undo one run as a unit: append a quarantine record over its sequence range in every volume it wrote.
    The lines stay in the journal; the current view stops counting them."""
    with folder_lock(folder):
        return _quarantine_run(folder, run_id, why, new_run_id)


def _quarantine_run(folder, run_id, why, new_run_id):
    m = read_manifest(folder)
    target = [r for r in m["runs"] if r["run_id"] == run_id]
    if not target:
        raise KeyError(run_id)
    target = target[0]
    new_run_id = new_run_id or ("undo-" + run_id)
    begin_run(folder, new_run_id)
    names = list(m["runs"][-1]["volumes"])
    writers = {}
    for name in names:
        w = VolumeWriter(folder, name)
        writers[name] = w
        tv = target["volumes"].get(name, {})
        if tv.get("first_seq"):
            w.append({"k": "quarantine", "id": "q:%s:%d-%d" % (name, tv["first_seq"], tv["last_seq"]),
                      "volume": name, "from_seq": tv["first_seq"], "to_seq": tv["last_seq"], "why": why})
        w.close()
    return complete_run(folder, new_run_id, writers, {}, {"undo_of": run_id}, names)


def append_committed(folder, volume, records):
    """Append records to one volume and make them visible at once, without hashing anything. All of them or none
    count: lines a killed writer left past the last commit are quarantined first. Returns (first_seq, last_seq).
    Ids and record shape are the caller's job, as with VolumeWriter; validate.validate_dir checks them."""
    records = list(records)
    with folder_lock(folder):
        run = last_run(folder)
        known = bool(run) and volume in run["volumes"]
        committed = run["volumes"][volume]["last_seq"] if known else 0
        w = VolumeWriter(folder, volume, resume=True)
        try:
            if w.last_seq > committed:
                lo, hi = committed + 1, w.last_seq
                w.appended = 0
                w.append({"k": "quarantine", "id": "q:%s:%d-%d" % (volume, lo, hi), "volume": volume,
                          "from_seq": lo, "to_seq": hi, "why": "interrupted write: lines after the last commit"})
            first = w.last_seq + 1
            for rec in records:
                w.append(rec)
            w.sync()
            _hit("live_synced")
            w.close()
        finally:
            w.abandon()
        if not known:
            complete_run(folder, "live-first-%s-%d" % (volume, time.time_ns()), {volume: w}, {})
        else:
            marks = _read_json(folder, COMMIT) or {}
            marks[volume] = {"last_seq": w.last_seq, "end_offset": os.path.getsize(w.path)}
            _write_json(folder, COMMIT, marks)
        return first, w.last_seq


def seal(folder, run_id=None):
    """Hash what live commits added and write it into the manifest."""
    with folder_lock(folder):
        run = last_run(folder)
        if run is None:
            return None
        return complete_run(folder, run_id or "seal-%d" % time.time_ns(), {}, {}, expected=list(run["volumes"]))


def _journal_files(folder):
    out = [n for n in sorted(os.listdir(folder)) if n.endswith((EXT, OLD_EXT)) or n in (MANIFEST, COMMIT, INPROGRESS)]
    side = os.path.join(folder, DAMAGED_DIR)
    if os.path.isdir(side):
        out += [DAMAGED_DIR + "/" + n for n in sorted(os.listdir(side))]
    return out


def backup(folder, dest):
    """Copy the journal (not the projections, which rebuild) into the new folder `dest`, with a digest per file."""
    if os.path.exists(dest) and os.listdir(dest):
        raise IOError("%s is not empty" % dest)
    with folder_lock(folder):
        files = {}
        for name in _journal_files(folder):
            to = os.path.join(dest, name)
            os.makedirs(os.path.dirname(to), exist_ok=True)
            shutil.copyfile(os.path.join(folder, name), to)
            with open(to, "rb+") as f:
                _fsync(f.fileno())
            files[name] = file_digest(to)
            if files[name] != file_digest(os.path.join(folder, name)):
                raise IOError("backup copy of %s differs from its source" % name)
        _write_json(dest, BACKUP_INFO, {"made": time.time(), "files": files})
    return files


def restore(source, folder):
    """Put a backup back into `folder`. The backup's digests are checked before anything is touched; what the
    folder held is moved to folder/replaced-<time>/, never deleted. Returns that path."""
    info = _read_json(source, BACKUP_INFO)
    if not info:
        raise IOError("%s is not a finished backup (no %s)" % (source, BACKUP_INFO))
    for name, sha in info["files"].items():
        p = os.path.join(source, name)
        if not os.path.exists(p) or file_digest(p) != sha:
            raise IOError("backup file %s is missing or damaged; nothing changed" % name)
    with folder_lock(folder):
        aside = os.path.join(folder, "replaced-%d" % time.time_ns())
        for name in _journal_files(folder) + [n for n in os.listdir(folder) if n.endswith(".sqlite")]:
            os.makedirs(os.path.dirname(os.path.join(aside, name)), exist_ok=True)
            _patiently(lambda: os.replace(os.path.join(folder, name), os.path.join(aside, name)))
        for name in info["files"]:
            os.makedirs(os.path.dirname(os.path.join(folder, name)), exist_ok=True)
            shutil.copyfile(os.path.join(source, name), os.path.join(folder, name))
            with open(os.path.join(folder, name), "rb+") as f:
                _fsync(f.fileno())
        fsync_dir(folder)
    return aside
