"""The lab view and the lab-side checks (spec 4.5 items 2 and 5, 4.4.4). The live read door must never import
this module; a lint test checks that `core/` and `nodes/` do not."""
import os

import numpy as np
from compression import zstd

from . import fmt
from .duview import DuView
from .encode import SET_RATER
from .engine import Engine, SegmentDamaged
from .model import TypeRegistry
from .views import Questions


class LabView(Questions):
    def __init__(self, path, registry=None, others=None, _engine=None):
        self._e = _engine if _engine is not None else Engine(path, False, registry=registry, others=others)

    def as_of(self, seq):
        return LabView(None, _engine=self._e.as_of(seq))

    @property
    def report(self):
        """Problems found while opening (torn_tail, damaged tail, a bad SEGMENTS entry). Never a blank read."""
        return list(self._e.report)

    @property
    def tail_state(self):
        return self._e.tail_state

    @property
    def segments(self):
        return [dict(e) for e in self._e.entries]

    def history(self, id):
        """Every revision of an id in the files, oldest first, whether or not it is current, tombstoned or set
        aside by a quarantine (lab only)."""
        rid = self._rid(id)
        seqs = []
        for ui, u in enumerate(self._e.units):
            R = u.a("RR_RID")
            i = int(R.searchsorted(np.uint32(rid)))
            if i < len(R) and R[i] == rid:
                off = u.a("RR_OFF")
                seqs.append(u.seq_lo + u.a("RR_ROWS")[int(off[i]):int(off[i + 1])].astype(np.int64))
        return self._e.fetch_seqs(np.concatenate(seqs), raw=True) if seqs else []

    def record_at(self, seq):
        got = self._e.fetch_seqs([seq], raw=True)
        return got[0] if got else None

    def readings_by(self, rater):
        """Ids of the current readings by one rater, from the rater sets (class 3)."""
        out = []
        e = self._e
        for ui, u in enumerate(e.units):
            c = u.name_code(rater)
            q = u.set_members(SET_RATER, c) if c else np.zeros(0, "<u4")
            rows = u.a("RD_ROW")[q].astype(np.int64)
            rid = u.a("REC_RID")[rows]
            m = e._cur(rid) == u.seq_lo + rows
            m[m] = e._admit(ui, rows[m])
            out.append(rid[m])
        return e.ids_of(np.concatenate(out)) if out else []

    def du_bit(self, seqs):
        """The stored du_ok bit of the rows at these seqs."""
        e = self._e
        seqs = np.asarray(seqs, np.int64)
        out = np.zeros(len(seqs), bool)
        ui, rows = e._locate(seqs)
        for u in np.unique(ui).tolist():
            sel = ui == u
            out[sel] = e.units[u].du_mask(rows[sel])
        return out

    def lines(self, unit=None):
        """The text view: one line (bytes, no newline) per record, in seq order. `unit` picks one unit by index."""
        out = []
        for i, u in enumerate(self._e.units):
            if unit is None or unit == i:
                out += u.lines(np.arange(self._e._ix.n_eff[i]))
        return out

    def all_ids(self):
        e = self._e
        nxt = (e.units[-1].rid_base + e.units[-1].n_new) if e.units else 1
        return e.ids_of(np.arange(1, nxt))

    def verify(self):
        """Full check of every sealed unit (see `verify_volume`). Returns a list of {segment, what}."""
        return verify_volume(self._e.path)


def verify_volume(path):
    """Full check of every sealed unit, from the files alone (no index needed): section checksums, file hash, content hash against the rendered text,
    the chain from chain_0, the cold export, the q8 files. Returns a list of {segment, what}."""
    problems = []
    try:
        e = Engine(path, False, registry=TypeRegistry(), include_tail=False, _no_index=True)
    except SegmentDamaged as ex:
        return [{"segment": ex.segno, "what": "%s damaged: the volume cannot be opened" % ex.section}]
    try:
        _verify_units(e, problems)
    finally:
        e.close()
    return problems


def _verify_units(e, problems):
    chain = fmt.chain0(e.uuid)
    for ent, u in zip(e.entries, e.units):
        no = ent["segno"]
        bad = u.verify_sections()
        for b in bad:
            problems.append({"segment": no, "what": "section %s fails its checksum" % b})
        if u.file_hash() != ent["file_hash"]:
            problems.append({"segment": no, "what": "file hash differs from SEGMENTS"})
        text = None
        if not bad:
            try:
                text = b"".join(l + b"\n" for l in u.lines(np.arange(u.n_rows)))
                if fmt.sha(text) != ent["content_hash"]:
                    problems.append({"segment": no, "what": "rendered text differs from content_hash"})
            except Exception as ex:
                problems.append({"segment": no, "what": "cannot render: %s" % ex})
        chain = fmt.chain_next(chain, ent["content_hash"], ent["seq_lo"], ent["seq_hi"])
        if chain != ent["chain"]:
            problems.append({"segment": no, "what": "chain does not recompute"})
        cold = os.path.join(e.path, "cold", "%08d.jsonl.zst" % no)
        try:
            with open(cold, "rb") as f:
                if fmt.sha(zstd.decompress(f.read())) != ent["content_hash"]:
                    problems.append({"segment": no, "what": "cold export differs from content_hash"})
        except (OSError, zstd.ZstdError) as ex:
            problems.append({"segment": no, "what": "cold export unreadable: %s" % ex})
        for nme in sorted(os.listdir(os.path.join(e.path, "vec"))):
            if nme.startswith("%08d." % no) and nme.endswith(".q8"):
                f32 = os.path.join(e.path, "cold", nme[:-3] + ".f32")
                try:
                    dim, vrow, vof, mat = fmt.read_vec_file(f32)
                    with open(os.path.join(e.path, "vec", nme), "rb") as f:
                        q8 = f.read()
                    import struct
                    codec, = struct.unpack_from("<H", q8, 12)
                    if q8[fmt.VEC_HDR:] != fmt.vec_file(1, dim, no, "", vrow, vof, mat)[fmt.VEC_HDR:] or codec != 1:
                        problems.append({"segment": no, "what": "q8 file %s differs from its f32 truth" % nme})
                except Exception as ex:
                    problems.append({"segment": no, "what": "vector file %s: %s" % (nme, ex)})


def _du_rule_independent(rec, sources=None):
    """The leak test's own statement of what Du may never receive, read from the record and the declared sources,
    not from the mask or `model.du_rule`."""
    if rec.get("visibility") != "du":
        return "visibility is not du"
    if rec.get("by") == "world":
        return "world-authored"
    if rec.get("by") == "instrument":
        return "instrument-authored"
    if rec.get("status") == "candidate" and rec.get("by") in ("script", "agent"):
        return "script or agent candidate"
    k = rec.get("k")
    if k == "quarantine":
        return "quarantine record"
    if k not in ("block", "link", "reading", "bracket", "geom"):
        return None
    if (rec.get("rater") if k == "reading" else rec.get("by")) == "du":
        return None
    who = rec.get("rater") if k == "reading" else rec.get("who", "")
    if k != "reading" and "@" in who and not who.startswith("model:"):
        who = "model:" + who
    method = rec.get("method") if k == "reading" else rec.get("via")
    sources = sources or {}
    whose = sources.get((who, method)) or sources.get((who, None))
    if whose is None and (who.startswith("person:") or (k != "reading" and rec.get("by") == "founder")):
        whose = "outside"
    if whose == "own":
        return None
    if whose == "outside":
        return None if rec.get("src") and "conf" in rec else "outside source without label and trust level"
    return "lab judge or undeclared source"


def leak_test(path, registry=None, others=None, segment=None, ids=None, max_ids=None):
    """Spec 4.5 item 5: ask every DuView question over the volume and check every row that comes back, including
    through link hops. `segment` limits the ids asked about to those first seen in one sealed segment (the
    seal-time run); the nightly run leaves it None. Returns a list of problems (empty = no leak)."""
    du = DuView(path, registry=registry, others=others)
    lab = LabView(path, registry=registry)
    problems = []
    sources = du._e.registry.sources
    try:
        if ids is None:
            if segment is not None:
                u = lab._e.units[segment - 1]
                ids = lab._e.ids_of(np.arange(u.rid_base, u.rid_base + u.n_new))
            else:
                ids = lab.all_ids()
        if max_ids is not None and len(ids) > max_ids:
            ids = [ids[int(i)] for i in np.linspace(0, len(ids) - 1, max_ids)]     # an even sample

        def check(seqs, what):
            seqs = np.unique(np.asarray(seqs, np.int64))
            if not len(seqs):
                return
            bits = lab.du_bit(seqs)
            recs = {r["seq"]: r for r in lab._e.fetch_seqs(seqs, with_ends_rule=False)}
            for s, b in zip(seqs.tolist(), bits.tolist()):
                r = recs.get(s)
                why = "row not readable by the lab view" if r is None else _du_rule_independent(r, sources)
                if not b:
                    why = why or "du_ok bit not set"
                if why:
                    problems.append({"question": what, "seq": s, "id": r and r.get("id"), "why": why})

        def check_recs(recs, what):
            check([r["seq"] for r in recs], what)

        check_recs(du.fetch(ids), "fetch")
        check_recs(du.fetch(du.scan()), "scan")
        hop, read = {}, set()

        def links_of(i, what):                             # each id's links are asked for and checked once
            if i not in hop:
                ln = du.links(i)
                check(ln.seq, what)
                nb = du.neighbors(i) if len(ln) else []
                if nb:
                    got = du.fetch(nb)
                    check_recs(got, "neighbors")
                    if not others and len(lab.fetch(nb)) != len(got):
                        problems.append({"question": "neighbors", "id": i, "why": "a link was returned with a hidden end"})
                hop[i] = nb
            return hop[i]

        def readings_of(i, what):
            if i not in read:
                read.add(i)
                rd = du.readings(i)
                if len(rd):
                    check(rd.seq, what)

        for id in ids:
            for n2 in links_of(id, "links"):               # second and third hop
                for n3 in links_of(n2, "links (hop 2)"):
                    readings_of(n3, "readings (hop 2)")
            readings_of(id, "readings")
            check_recs(du.fetch(du.members(id)), "members")
            check_recs(du.fetch(du.groups(id)), "groups")
        for rater in sorted({r for u in lab._e.units for r in (u.names[c] for c in u.set_keys(SET_RATER))}):
            if rater != "du" and ids:
                for a in ids[:50]:
                    for b in du.neighbors(a):
                        if not du.pair_read(a, b, rater):
                            continue
                        both = set(du.ids(du.links(a).rid)) & set(du.ids(du.links(b).rid))
                        seen = [s for x in both for s in lab.readings(x, rater=rater).seq.tolist()]
                        if not any(_du_rule_independent(r, sources) is None
                                   for r in lab._e.fetch_seqs(np.asarray(seen, np.int64), with_ends_rule=False)):
                            problems.append({"question": "pair_read", "id": a, "why": "answered yes for rater %s" % rater})
    finally:
        du.close()
        lab.close()
    return problems
