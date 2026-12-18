"""Converter from the prototype's lab volumes (scripts/dux1 text journals, `*.dux1`) to N1, per spec 4.7.

  python -m scripts.dux1n.convert <prototype folder> <volume name> <output folder>

Reads the prototype files read-only. Nothing is dropped silently: a record the N1 door will not take is written
as a `P0_UNCONVERTED/1` block holding the original, and counted. Converted records get new sequence numbers; the
prototype seq is kept in `body._p0_seq`."""
import base64
import collections
import json
import os
import struct
import sys
import time

from .jcs import canon_jcs
from .model import (BASE_VERDICTS, DEFINING, LINK_TYPE, MEMBER_OF, NUMKINDS, ORIGIN, RATER_RE, STATUS, TIERS, TYPE_RE,
                    Refused, TypeRegistry, link_type_block)
from .writer import Writer

VIA = "p0_to_n1/1"
ENV_IN = ("k", "seq", "id", "t", "rev", "replaces", "of_kind", "by", "who", "via", "visibility", "status", "origin",
          "conf", "src", "body", "sum")
# top-level names that mean something to N1 and so cannot be carried through as unknown fields
RESERVED = ("at", "ends", "tier", "lag_s", "about", "rater", "method", "verdict", "num", "space", "numkind", "n",
            "taken", "snap", "of", "v", "dim", "of_rev", "why", "note", "cut", "from_seq", "to_seq", "evidence")


def read_p0(path):
    """(header, records) of one prototype volume file."""
    head, recs = None, []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if i == 0 and "k" not in r:
                head = r
            else:
                recs.append(r)
    return head, recs


def id_homes(folder):
    """id -> the prototype volume that defines it, across a prototype folder (so cross-volume ends get `vol`)."""
    homes = {}
    for nme in sorted(os.listdir(folder)):
        if nme.endswith(".dux1"):
            vol = nme[:-5]
            with open(os.path.join(folder, nme), encoding="utf-8") as f:
                for line in f:
                    if not line.startswith('{"k":"'):            # not the prototype's compact form: parse it
                        r = json.loads(line) if line.strip() else {}
                        if r.get("k") not in (None, "tombstone", "checkpoint") and isinstance(r.get("id"), str):
                            homes.setdefault(r["id"], vol)
                        continue
                    i = line.find('"id":"')
                    if i < 0 or '"k":"tombstone"' in line[:40] or '"k":"checkpoint"' in line[:40]:
                        continue
                    j = line.find('"', i + 6)
                    while line[j - 1] == "\\":
                        j = line.find('"', j + 1)
                    homes.setdefault(json.loads(line[i + 5:j + 1]), vol)
    return homes


def registry_from_p0(schema_file):
    """LINK_TYPE bodies from the prototype schema volume's REL_TYPE/1 blocks (spec 4.7 last row)."""
    reg = TypeRegistry()
    if schema_file and os.path.exists(schema_file):
        for r in read_p0(schema_file)[1]:
            if r.get("t") == "REL_TYPE/1" and isinstance(r.get("body"), dict) and r["body"].get("name"):
                reg.add_block(_link_type(r["body"]))
    return reg


def _link_type(body):
    kw = {k: body[k] for k in ("inverse", "chains", "tier_ceiling", "basis") if body.get(k) is not None}
    return link_type_block(body["name"], body.get("version", 1), **kw)


def _clean(v, path, nulls, bigs):
    """Make a value text-expressible: drop null members (pointer noted), mark null list items, stringify huge ints."""
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if x is None:
                nulls.append(path + "/" + k)
            else:
                out[k] = _clean(x, path + "/" + k, nulls, bigs)
        return out
    if isinstance(v, list):
        return [{"$null": True} if x is None else _clean(x, "%s/%d" % (path, i), nulls, bigs) for i, x in enumerate(v)]
    if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 2 ** 53:
        bigs.append(path)
        return str(v)
    return v


class Converter:
    def __init__(self, writer, volume, at, homes=None):
        self.w, self.volume, self.at = writer, volume, at
        self.homes = homes or {}
        self.rev = {}                    # N1 id -> last rev written
        self.kind = {}                   # N1 id -> N1 kind
        self.gone = set()
        self.alias = {}                  # prototype id -> N1 id when it had to change
        self.members = {}                # prototype member-record id -> {member: link id}
        self.mem_n = collections.Counter()
        self.seqmap = {}                 # prototype seq -> (first N1 seq, last N1 seq)
        self.stats = collections.Counter()
        self.fallbacks = []

    # ---- helpers
    def _env(self, r, kind):
        by = r.get("by") if r.get("by") else "script"
        out = {"by": by, "who": r.get("who") or by, "via": r.get("via") or VIA,
               "visibility": r.get("visibility") or "lab", "at": self.at}
        if r.get("status") in STATUS:
            out["status"] = r["status"]
        if r.get("origin") in ORIGIN:
            out["origin"] = r["origin"]
        if isinstance(r.get("conf"), (int, float)) and not isinstance(r.get("conf"), bool) and r["conf"] >= 0:
            out["conf"] = r["conf"]
        out["src"] = r.get("src") or "p0:%s#%s" % (self.volume, r.get("seq"))
        body = r.get("body")
        body = dict(body) if isinstance(body, dict) else ({} if body is None else {"_p0_body": body})
        body["_p0_seq"] = r.get("seq")
        for k, v in r.items():
            if k in ENV_IN:
                continue
            if k in RESERVED and not (k == "evidence" and kind != "reading"):
                body["_p0_" + k] = v
            else:
                out[k] = v
        out["body"] = body
        return out

    def _type(self, r, out):
        t = r.get("t")
        if isinstance(t, str) and TYPE_RE.match(t):
            return t
        if t is not None:
            out["body"]["_p0_t"] = t
        return "UNTYPED/1"

    def _end(self, role, id, **kw):
        id = self.alias.get(id, id)
        e = {"role": role, "id": id}
        home = self.homes.get(id)
        if kw.get("vol"):
            e["vol"] = kw["vol"]
        elif home is not None and home != self.volume and id not in self.kind:
            e["vol"] = home
        for k in ("ord", "pin", "data"):
            if kw.get(k) is not None:
                e[k] = kw[k]
        return e

    def _emit(self, rec, p0):
        """Write one N1 record; returns its seq. Handles revision numbers, never-reused ids, V11 and V12."""
        nulls, bigs = [], []
        rec = _clean(rec, "", nulls, bigs)
        k = rec["k"]
        if k in DEFINING:
            body = rec.setdefault("body", {})
            if nulls:
                body["_p0_nulls"] = nulls
                self.stats["nulls_dropped"] += len(nulls)
            if bigs:
                body["_p0_bigints"] = bigs
            id = rec["id"]
            if id in self.gone or (id in self.kind and self.kind[id] != k):
                n = 2
                while "%s~%d" % (id, n) in self.kind:
                    n += 1
                if id not in self.gone:
                    self._raw({"k": "tombstone", "id": "ts:%s:kind" % id, "of": id, "by": "script", "who": VIA,
                               "via": VIA, "visibility": "lab", "at": self.at,
                               "why": "converter: the record changed kind from %s to %s" % (self.kind[id], k)})
                    self.gone.add(id)
                body["_p0_id"] = id
                self.alias[id] = rec["id"] = id = "%s~%d" % (id, n)
                self.stats["ids_renamed"] += 1
            rec["rev"] = self.rev.get(id, 0) + 1
            if k == "link" and not self.w.registry.registered(rec["t"]):
                if rec.get("status") != "candidate":
                    body["_p0_status"] = rec.get("status", "")
                    rec["status"] = "candidate"
                if rec["visibility"] != "lab":
                    body["_p0_visibility"] = rec["visibility"]
                    rec["visibility"] = "lab"
                self.stats["links_of_unregistered_type"] += 1
        try:
            seq = self._raw(rec)
        except Refused as e:
            if e.rule == "V11" and rec.get("visibility") == "du":
                rec.setdefault("body", {})["_p0_visibility"] = "du"
                rec["visibility"] = "lab"
                self.stats["narrowed_to_lab"] += 1
                seq = self._raw(rec)
            else:
                raise
        if k in DEFINING:
            self.rev[rec["id"]] = rec["rev"]
            self.kind[rec["id"]] = k
        self.stats["out_" + k] += 1
        return seq

    def _raw(self, rec):
        seq = self.w.append(rec)
        if rec["k"] == "tombstone":
            self.gone.add(rec["of"])
        return seq

    def _fallback(self, r, why):
        nulls, bigs = [], []
        body = {"record": _clean({k: v for k, v in r.items() if k != "sum"}, "", nulls, bigs), "why": why,
                "_p0_seq": r.get("seq")}
        self.stats["unconverted"] += 1
        self.fallbacks.append({"seq": r.get("seq"), "id": r.get("id"), "why": why})
        return self._emit({"k": "block", "id": "p0:%s:%s" % (self.volume, r.get("seq")), "t": "P0_UNCONVERTED/1",
                           "by": "script", "who": VIA, "via": VIA, "visibility": "lab", "origin": "imported",
                           "at": self.at, "src": "p0:%s#%s" % (self.volume, r.get("seq")), "body": body}, r)

    # ---- one prototype record
    def convert(self, r):
        first = self.w.last_seq + 1
        self.stats["in_" + str(r.get("k"))] += 1
        try:
            self._convert(r)
        except Refused as e:
            self._fallback(r, str(e))
        if self.w.last_seq >= first:
            self.seqmap[r.get("seq")] = (first, self.w.last_seq)

    def _convert(self, r):
        k = r.get("k")
        if k == "rev":
            k = r.get("of_kind") or self.kind.get(self.alias.get(r.get("id"), r.get("id")), "block")
            k = {"link": "rel", "reading": "assess"}.get(k, k)
        fn = getattr(self, "_k_" + str(k), None)
        if fn is None:
            return self._fallback(r, "unknown prototype kind %r" % (k,))
        fn(r)

    def _plain(self, r, kind):
        out = self._env(r, kind)
        t = self._type(r, out)
        id = self.alias.get(r["id"], r["id"])
        if t == "REL_TYPE/1" and out["body"].get("name"):
            lt = _link_type(out["body"])
            lt["body"]["_p0_seq"] = r.get("seq")
            out["body"], t, id = lt["body"], LINK_TYPE, "linktype:" + lt["body"]["name"]
            if r["id"] != id:
                self.alias[r["id"]] = id
        if t == "EMBEDDING/1" and kind == "block":
            v = self._vector(out["body"])
            if v is not None:
                b = out["body"]
                raw, dim = v
                for drop in ("vector", "v"):
                    b.pop(drop, None)
                return self._emit(dict(out, k="vec", id=id, t=t, of=self.alias.get(b.get("block"), b.get("block")),
                                       of_rev=b.get("block_rev", 1), space=b.get("space"), dim=dim,
                                       v=base64.b64encode(raw).decode("ascii")), r)
        self._emit(dict(out, k=kind, id=id, t=t), r)

    @staticmethod
    def _vector(body):
        v = body.get("vector", body.get("v"))
        if isinstance(v, dict) and isinstance(v.get("$b64"), str):
            raw = base64.b64decode(v["$b64"])
            return (raw, len(raw) // 4) if raw and len(raw) % 4 == 0 else None
        if isinstance(v, list) and v and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
            return struct.pack("<%df" % len(v), *v), len(v)
        return None

    def _k_block(self, r):
        self._plain(r, "block")

    def _k_space(self, r):
        self._plain(r, "space")

    def _k_geom(self, r):
        self._plain(r, "geom")

    def _k_bracket(self, r):
        r = dict(r)
        if "add" in r:
            self.stats["bracket_add_lists_dropped"] += 1
            del r["add"]
        self._plain(r, "bracket")

    def _k_rel(self, r):
        out = self._env({k: v for k, v in r.items() if k not in ("from", "to", "tier", "to_rev", "from_vol", "to_vol",
                                                                 "ord", "chain")}, "link")
        if "chain" in r:
            out["body"]["chain"] = r["chain"]
        ends = [self._end("from", r["from"], vol=r.get("from_vol")),
                self._end("to", r["to"], vol=r.get("to_vol"), pin=r.get("to_rev"), ord=r.get("ord"))]
        tier = r.get("tier") if r.get("tier") in TIERS else "asserted"
        if tier != r.get("tier"):
            out["body"]["_p0_tier"] = r.get("tier", "")
        self._emit(dict(out, k="link", id=r["id"], t=self._type(r, out), tier=tier, ends=ends), r)

    def _k_pattern(self, r):
        roles = (r.get("body") or {}).get("roles")
        out = self._env(r, "link")
        ends = []
        if isinstance(roles, dict):
            menv = {"by": out["by"], "who": out["who"], "via": out["via"], "visibility": "lab", "at": self.at,
                    "src": "p0:%s#%s" % (self.volume, r.get("seq")), "origin": "imported"}
            for role, spec in roles.items():
                spec = spec if isinstance(spec, dict) else {"literal": spec}
                data = {k: v for k, v in spec.items() if k not in ("id", "ids", "literal") and v is not None} or None
                targets = []
                if isinstance(spec.get("id"), str):
                    targets.append(spec["id"])
                targets += [x for x in spec.get("ids", ()) if isinstance(x, str)]
                lit = spec.get("literal")
                for x in (lit if isinstance(lit, list) else [] if lit is None else [lit]):
                    text = x if isinstance(x, str) else canon_jcs(_clean(x, "", [], []))
                    before = self.w.last_seq
                    targets.append(self.w.mint_text(text, **menv))
                    self.stats["text_minted"] += self.w.last_seq - before
                for i, tid in enumerate(targets):
                    ends.append(self._end(role, tid, ord=i if len(targets) > 1 else None, data=data))
        if len(ends) < 2:
            self.stats["pattern_kept_as_block"] += 1
            out["body"]["_p0_kind"] = "pattern"
            return self._emit(dict(out, k="block", id=r["id"], t=self._type(r, out)), r)
        tier = r.get("tier") if r.get("tier") in TIERS else "asserted"
        self._emit(dict(out, k="link", id=r["id"], t=self._type(r, out), tier=tier, ends=ends), r)

    def _k_member(self, r):
        br = r.get("br")
        cur = self.members.setdefault(r["id"], {})
        env = self._env({k: v for k, v in r.items() if k not in ("br", "add", "remove", "id")}, "link")
        want = list(r.get("add") or ())
        is_rev = r.get("k") == "rev"
        remove = list(r.get("remove") or ()) + ([m for m in cur if m not in want] if is_rev else [])
        for m in remove:
            lid = cur.pop(m, None)
            if lid:
                self._raw({"k": "tombstone", "id": "ts:%s:%d" % (lid, r.get("seq", 0)), "of": lid, "by": env["by"],
                           "who": env["who"], "via": env["via"], "visibility": "lab", "at": self.at,
                           "why": "left the group (prototype member record %s, seq %s)" % (r["id"], r.get("seq"))})
                self.stats["out_tombstone"] += 1
        for i, m in enumerate(want):
            if m in cur:
                continue
            self.mem_n[(br, m)] += 1
            n = self.mem_n[(br, m)]
            lid = "mem:%s:%s" % (br, m) + ("" if n == 1 else "~%d" % n)
            cur[m] = lid
            e = dict(env, body=dict(env["body"], _p0_member_record=r["id"]))
            self._emit(dict(e, k="link", id=lid, t=MEMBER_OF, tier="asserted",
                            ends=[self._end("member", m, ord=i), self._end("group", br)]), r)

    def _rater(self, r, body):
        x = body.get("rater")
        if isinstance(x, str) and RATER_RE.match(x):
            return x
        if r.get("by") == "du" and x in (None, "du"):
            return "du"
        if isinstance(x, str) and "@" in x and " " not in x:
            return "model:" + x
        name = x if isinstance(x, str) and x and " " not in x else (r.get("via") or VIA).split("/")[0]
        return "script:" + name

    def _reading(self, r, target, num, space, numkind, verdict):
        body = (r.get("body") or {})
        out = self._env(r, "reading")
        b = out["body"]
        target = self.alias.get(target, target)
        if target not in self.kind:
            home = self.homes.get(target)
            if home is None or home == self.volume:
                raise Refused("V23", "the rated record %r is not in this volume or any other prototype volume" % (target,))
            about = {"id": target, "vol": home}
        else:
            about = {"id": target}
        method = body.get("method")
        if not (isinstance(method, str) and method and " " not in method and len(method) < 80):
            method = "p0_%s" % r.get("k", "reading")
        if "/" not in method:
            method += "/1"
        rec = dict(out, k="reading", id=r["id"], t=self._type(r, out), about=about, rater=self._rater(r, body),
                   method=method)
        if num is not None:
            rec.update(num=num, space=space, numkind=numkind)
        if verdict in BASE_VERDICTS:
            rec["verdict"] = verdict
        if "num" not in rec and "verdict" not in rec:
            raise Refused("V23", "no number and no verdict in the vocabulary: cannot be a reading")
        self._emit(rec, r)

    @staticmethod
    def _number(body):
        for k in ("number", "num", "value", "score"):
            v = body.get(k)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                return v
        return None

    def _k_assess(self, r):
        body = r.get("body") or {}
        num = self._number(body)
        dim = body.get("dimension") or body.get("space") or "unnamed"
        space = dim if str(dim).startswith("space:") else "space:%s" % dim
        nk = body.get("numkind") if body.get("numkind") in NUMKINDS else \
            ("probability" if r.get("t") == "OWN_CONFIDENCE/1" else "score")
        try:
            self._reading(r, body.get("target") or body.get("about"), num, space, nk, body.get("verdict"))
        except Refused as e:
            self._as_block(r, "assess", str(e))

    def _k_measure(self, r):
        body = r.get("body") or {}
        num = self._number(body)
        sp = body.get("space")
        space = sp if isinstance(sp, str) and sp.startswith("space:") else "space:%s" % (sp or "measure")
        nk = body.get("numkind") if body.get("numkind") in NUMKINDS else "score"
        try:
            self._reading(r, body.get("target") or body.get("about"), num, space, nk, body.get("verdict"))
        except Refused as e:
            self._as_block(r, "measure", str(e))

    def _as_block(self, r, kind, why):
        id = self.alias.get(r["id"], r["id"])
        if self.kind.get(id) == "reading":
            raise Refused("V03", why)
        out = self._env(r, "block")
        out["body"]["_p0_kind"] = kind
        out["body"]["_p0_why_not_reading"] = why
        self.stats["%s_kept_as_block" % kind] += 1
        self._emit(dict(out, k="block", id=r["id"], t=self._type(r, out)), r)

    def _k_tombstone(self, r):
        of = r.get("of")
        env = self._env(r, "tombstone")
        base = {"by": env["by"], "who": env["who"], "via": env["via"], "visibility": env["visibility"], "at": self.at,
                "why": r.get("why") or "prototype tombstone", "p0_seq": r.get("seq")}
        if of in self.members:
            for m, lid in sorted(self.members.pop(of).items()):
                self._raw(dict(base, k="tombstone", id="ts:%s:%s" % (lid, r.get("seq")), of=lid))
                self.stats["out_tombstone"] += 1
            return
        self._raw(dict(base, k="tombstone", id=r["id"], of=self.alias.get(of, of)))
        self.stats["out_tombstone"] += 1

    def _k_checkpoint(self, r):
        env = self._env(r, "checkpoint")
        self._raw({"k": "checkpoint", "id": r["id"], "by": env["by"], "who": env["who"], "via": env["via"],
                   "visibility": env["visibility"], "at": self.at, "note": r.get("note") or "",
                   "cut": {self.volume: self.w.last_seq}, "p0_seq": r.get("seq")})
        self.stats["out_checkpoint"] += 1

    def _k_quarantine(self, r):
        env = self._env(r, "quarantine")
        lo = self.seqmap.get(r.get("from_seq"), (None, None))[0]
        hi = self.seqmap.get(r.get("to_seq"), (None, None))[1]
        if lo is None or hi is None:
            mapped = sorted(v for k, v in self.seqmap.items() if r.get("from_seq", 0) <= (k or 0) <= r.get("to_seq", 0))
            if not mapped:
                return self._fallback(r, "quarantine range maps to no converted record")
            lo, hi = mapped[0][0], mapped[-1][1]
        self._raw({"k": "quarantine", "id": r["id"], "by": env["by"], "who": env["who"], "via": env["via"],
                   "visibility": "lab", "at": self.at, "from_seq": lo, "to_seq": hi,
                   "why": r.get("why") or "prototype quarantine", "p0_from_seq": r.get("from_seq"),
                   "p0_to_seq": r.get("to_seq")})
        self.stats["out_quarantine"] += 1


def convert_volume(src_file, out_folder, name=None, schema_file=None, homes=None, at=None, seal_records=1048576,
                   registry=None, check=True):
    """Convert one prototype volume file into `<out_folder>/<name>.dux1n`. Returns a stats dict."""
    name = name or os.path.basename(src_file).rsplit(".", 1)[0]
    reg = registry or registry_from_p0(schema_file)
    head, recs = read_p0(src_file)
    if name == "schema":                                    # the schema volume carries its own types
        for r in recs:
            if r.get("t") == "REL_TYPE/1" and isinstance(r.get("body"), dict) and r["body"].get("name"):
                reg.add_block(_link_type(r["body"]))
    path = os.path.join(out_folder, name + ".dux1n")
    t0 = time.time()
    w = Writer(path, name=name, create=True, registry=reg, seal_records=seal_records, leak_test=False)
    try:
        c = Converter(w, name, float(at if at is not None else time.time()), homes)
        for r in recs:
            c.convert(r)
        w.seal()
    finally:
        w.close(seal=False)
    out = {"volume": name, "source": os.path.basename(src_file), "records_in": len(recs), "records_out": c.w.last_seq,
           "seconds": round(time.time() - t0, 2), "stats": dict(sorted(c.stats.items())), "unconverted": c.fallbacks[:20]}
    if check:
        from .prove import check_volume
        res = check_volume(path, registry=reg)
        out["check"] = {"ok": res["ok"], "problems": res["problems"][:10], "units": res["units"]}
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    folder, vol, out_folder = sys.argv[1:4]
    res = convert_volume(os.path.join(folder, vol + ".dux1"), out_folder, vol,
                         schema_file=os.path.join(folder, "schema.dux1"), homes=id_homes(folder))
    print(json.dumps(res, indent=1, ensure_ascii=False))
