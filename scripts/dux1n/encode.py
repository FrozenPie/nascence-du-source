"""Text records -> N1 columns (spec 4.2.3 to 4.2.8), the segment file bytes, and columns -> text records.

`encode` is a pure function of (records in seq order, context), so the same text always gives the same bytes:
that is what check 2 of the seal-time round trip (4.4.3) relies on. The per-record loop here is on the write
path only. The same arrays serve a live tail (kept in memory) and a sealed segment (memory-mapped)."""
import base64
import json

import numpy as np

from . import fmt
from .jcs import canon_jcs
from .model import (AUTHORS, CONF_ABSENT, ENVELOPE, KIND_CODE, KINDS, LINK_COLS, N_ABSENT, NUMKINDS, ORIGIN,
                    READING_COLS, STATUS, TIERS, VISIBILITY, conf_code, du_rule)

# name -> (section id, dtype or None for bytes / blocked)
SECTIONS = {
    "NAMES_OFF": (1, "<u4"), "NAMES": (2, None), "ID_OFF": (10, "<u4"), "ID_STREAM": (11, None),
    "ID_FLAGS": (12, "<u1"), "ID_HASH": (13, "<u8"), "ID_HASH_RID": (14, "<u4"),
    "REC_RID": (20, "<u4"), "REC_KIND": (21, "<u1"), "REC_BY": (22, "<u1"), "REC_VIS": (23, "<u1"),
    "REC_STATUS": (24, "<u1"), "REC_ORIGIN": (25, "<u1"), "REC_REV": (26, "<u4"), "REC_T": (27, "<u2"),
    "REC_WHO": (28, "<u2"), "REC_VIA": (29, "<u2"), "REC_CONF": (30, "<u2"), "REC_AT": (31, "<f8"),
    "REC_OF": (32, "<u4"), "REST_OFF": (33, "<u8"), "REST": (34, None), "RR_RID": (35, "<u4"),
    "RR_OFF": (36, "<u4"), "RR_ROWS": (37, "<u4"), "CHUNK_TMIN": (38, "<f8"), "CHUNK_TMAX": (39, "<f8"),
    "LINK_ROW": (40, "<u4"), "LINK_T": (41, "<u2"), "LINK_TIER": (42, "<u1"), "LINK_LAG": (43, "<f8"),
    "END_OFF": (44, "<u4"), "END_RID": (45, "<u4"), "END_LINK": (46, "<u4"), "END_ROLE": (47, "<u2"),
    "END_ORD": (48, "<i4"), "END_PIN": (49, "<u4"), "END_VOL": (50, "<u2"), "END_PART": (51, "<u4"),
    "END_DATA": (52, "<u4"), "REV_RID": (53, "<u4"), "REV_OFF": (54, "<u4"), "REV_END": (55, "<u4"),
    "AUX_OFF": (60, "<u4"), "AUX": (61, None),
    "RD_ROW": (70, "<u4"), "RD_ABOUT": (71, "<u4"), "RD_PIN": (72, "<u4"), "RD_PART": (73, "<u4"),
    "RD_RATER": (74, "<u2"), "RD_METHOD": (75, "<u2"), "RD_VERDICT": (76, "<u2"), "RD_SPACE": (77, "<u2"),
    "RD_NUM": (78, "<f8"), "RD_TAKEN": (79, "<f8"), "RD_NUMKIND": (80, "<u1"), "RD_FLAGS": (81, "<u1"),
    "RD_N": (82, "<u4"), "RDA_RID": (83, "<u4"), "RDA_OFF": (84, "<u4"), "RDA_IDX": (85, "<u4"),
}
SID_NAME = {v[0]: k for k, v in SECTIONS.items()}
SID_SET, SID_PAIR = 90, 91
SET_KIND, SET_TYPE, SET_RATER, SET_DU = 1, 2, 3, 4
CHUNK = 4096
MAX_NAMES = 65535
PAIR_MAX_ENDS = 8

_BY = {a: i + 1 for i, a in enumerate(AUTHORS)}
_VIS = {a: i + 1 for i, a in enumerate(VISIBILITY)}
_STATUS = {a: i + 1 for i, a in enumerate(STATUS)}
_ORIGIN = {a: i + 1 for i, a in enumerate(ORIGIN)}
_TIER = {a: i + 1 for i, a in enumerate(TIERS)}
_NUMKIND = {a: i + 1 for i, a in enumerate(NUMKINDS)}
NAN = float("nan")


class TooManyNames(ValueError):
    pass


class Encoded:
    __slots__ = ("arr", "names", "new_ids", "rest", "aux", "sets", "pair_bits", "pair_incomplete", "vecs",
                 "rid_base", "n_rows", "n_readings", "du_ok")


def _group(keys, n_items):
    """(distinct sorted keys, offsets) for an already key-sorted array."""
    if not len(keys):
        return np.zeros(0, "<u4"), np.zeros(1, "<u4")
    first = np.flatnonzero(np.concatenate(([True], keys[1:] != keys[:-1])))
    return keys[first].astype("<u4"), np.concatenate((first, [n_items])).astype("<u4")


def encode(recs, ctx):
    """Encode records (dicts, seq order, already validated) into N1 arrays. ctx gives rid_base, lookup(strings),
    du_state(rids), link_ends(rids) and registry (see writer._Ctx / engine)."""
    n = len(recs)
    # ---- pass 1: rids in order of first appearance (4.2.3)
    mention = {}
    for r in recs:
        mention[r["id"]] = 0
        k = r["k"]
        if k == "link":
            for e in r["ends"]:
                mention[e["id"]] = 0
        elif k == "reading":
            mention[r["about"]["id"]] = 0
        elif k in ("tombstone", "vec"):
            mention[r["of"]] = 0
    strings = list(mention)
    known = ctx.lookup(strings) if strings else np.zeros(0, "<u4")
    rid_base = ctx.rid_base
    new_ids, nxt = [], rid_base
    for s, kr in zip(strings, known.tolist()):
        if kr:
            mention[s] = kr
        else:
            mention[s] = nxt
            new_ids.append(s)
            nxt += 1
    old = np.array(sorted(v for v in mention.values() if v < rid_base), "<u4")
    state = dict(zip(old.tolist(), ctx.du_state(old).tolist())) if len(old) else {}

    names, name_code = [""], {"": 0}

    def nm(s):
        c = name_code.get(s)
        if c is None:
            c = name_code[s] = len(names)
            names.append(s)
        return c

    aux, aux_code = [b""], {}

    def ax(obj):
        b = canon_jcs(obj).encode("utf-8")
        c = aux_code.get(b)
        if c is None:
            c = aux_code[b] = len(aux)
            aux.append(b)
        return c

    c_rid, c_kind, c_by, c_vis, c_status, c_origin, c_rev = [], [], [], [], [], [], []
    c_t, c_who, c_via, c_conf, c_at, c_of, rest, ok_rows = [], [], [], [], [], [], [], []
    l_row, l_t, l_tier, l_lag, e_off = [], [], [], [], [0]
    e_rid, e_link, e_role, e_ord, e_pin, e_vol, e_part, e_data = [], [], [], [], [], [], [], []
    d_row, d_about, d_pin, d_part, d_rater, d_method, d_verdict, d_space = [], [], [], [], [], [], [], []
    d_num, d_taken, d_numkind, d_flags, d_n = [], [], [], [], []
    registered_defined = set()
    other_vol = set()
    local_ends = {}
    vecs = {}
    registry = ctx.registry
    for i, r in enumerate(recs):
        k = r["k"]
        rid = mention[r["id"]]
        registered_defined.add(rid)
        c_rid.append(rid)
        c_kind.append(KIND_CODE[k])
        c_by.append(_BY[r["by"]])
        c_vis.append(_VIS[r["visibility"]])
        c_status.append(_STATUS.get(r.get("status"), 0))
        c_origin.append(_ORIGIN.get(r.get("origin"), 0))
        c_rev.append(r.get("rev", 0))
        c_t.append(nm(r["t"]) if "t" in r else 0)
        c_who.append(nm(r["who"]))
        c_via.append(nm(r["via"]))
        c_conf.append(conf_code(r["conf"]) if "conf" in r else CONF_ABSENT)
        c_at.append(float(r["at"]))
        ok = du_rule(r, registry)
        drop = ENVELOPE
        of = 0
        if k == "link":
            j = len(l_row)
            l_row.append(i)
            l_t.append(c_t[-1])
            l_tier.append(_TIER[r["tier"]])
            l_lag.append(float(r["lag_s"]) if "lag_s" in r else NAN)
            ends = []
            for e in r["ends"]:
                er = mention[e["id"]]
                ends.append(er)
                e_rid.append(er)
                e_link.append(j)
                e_role.append(nm(e["role"]))
                e_ord.append(e.get("ord", -1))
                e_pin.append(e.get("pin", 0))
                if "vol" in e:
                    e_vol.append(nm(e["vol"]))
                    other_vol.add(er)
                else:
                    e_vol.append(0)
                    if ok and not state.get(er, False):
                        # an external reference may have no record: the reader checks that at read time
                        ok = not e.get("pin") and registry is not None and registry.external_du(e["id"])
                e_part.append(ax(e["part"]) if "part" in e else 0)
                e_data.append(ax(e["data"]) if "data" in e else 0)
            e_off.append(len(e_rid))
            local_ends[rid] = ends
            drop = ENVELOPE + LINK_COLS
        elif k == "reading":
            a = r["about"]
            of = mention[a["id"]]
            d_row.append(i)
            d_about.append(of)
            d_pin.append(a.get("pin", 0))
            d_part.append(ax(a["part"]) if "part" in a else 0)
            d_rater.append(nm(r["rater"]))
            d_method.append(nm(r["method"]))
            d_verdict.append(nm(r["verdict"]) if "verdict" in r else 0)
            d_space.append(nm(r["space"]) if "space" in r else 0)
            d_num.append(float(r["num"]) if "num" in r else NAN)
            d_taken.append(float(r["taken"]) if "taken" in r else NAN)
            d_numkind.append(_NUMKIND.get(r.get("numkind"), 0))
            d_flags.append(1 if r.get("snap") else 0)
            d_n.append(r.get("n", N_ABSENT))
            drop = ENVELOPE + READING_COLS
        elif k == "tombstone":
            of = mention[r["of"]]
            drop = ENVELOPE + ("of",)
        elif k == "vec":
            of = mention[r["of"]]
            if ok and not state.get(of, False):
                ok = False
            drop = ENVELOPE + ("of", "v")
            v = vecs.setdefault(r["space"], {"dim": r["dim"], "rows": [], "of": [], "raw": []})
            if v["dim"] != r["dim"]:
                raise ValueError("vec %s: dim %d differs from %d in space %s" % (r["id"], r["dim"], v["dim"], r["space"]))
            v["rows"].append(i)
            v["of"].append(of)
            v["raw"].append(base64.b64decode(r["v"]))
        if k == "reading" and ok:                            # a reading shows only if what it is about does
            if "vol" in r["about"]:
                ok = r["rater"] == "du"                      # another volume: not checkable here, so fail closed
            else:
                ok = bool(state.get(of, False))
        c_of.append(of)
        rr = {kk: vv for kk, vv in r.items() if kk not in drop}
        if k == "reading" and "vol" in r["about"]:
            rr["about"] = {"vol": r["about"]["vol"]}
        rest.append(canon_jcs(rr).encode("utf-8"))
        ok_rows.append(ok)
        state[rid] = ok
        if k == "tombstone":
            state[of] = False
    if len(names) > MAX_NAMES:
        raise TooManyNames("%d names in one segment (limit 65,535): seal earlier" % len(names))

    out = Encoded()
    A = out.arr = {}
    out.names, out.new_ids, out.rest, out.aux = names, new_ids, rest, aux
    out.rid_base, out.n_rows, out.n_readings = rid_base, n, len(d_row)

    def put(name, data):
        A[name] = np.array(data, dtype=SECTIONS[name][1])

    for name, data in (("REC_RID", c_rid), ("REC_KIND", c_kind), ("REC_BY", c_by), ("REC_VIS", c_vis),
                       ("REC_STATUS", c_status), ("REC_ORIGIN", c_origin), ("REC_REV", c_rev), ("REC_T", c_t),
                       ("REC_WHO", c_who), ("REC_VIA", c_via), ("REC_CONF", c_conf), ("REC_AT", c_at),
                       ("REC_OF", c_of), ("LINK_ROW", l_row), ("LINK_T", l_t), ("LINK_TIER", l_tier),
                       ("LINK_LAG", l_lag), ("END_OFF", e_off), ("END_RID", e_rid), ("END_LINK", e_link),
                       ("END_ROLE", e_role), ("END_ORD", e_ord), ("END_PIN", e_pin), ("END_VOL", e_vol),
                       ("END_PART", e_part), ("END_DATA", e_data), ("RD_ROW", d_row), ("RD_ABOUT", d_about),
                       ("RD_PIN", d_pin), ("RD_PART", d_part), ("RD_RATER", d_rater), ("RD_METHOD", d_method),
                       ("RD_VERDICT", d_verdict), ("RD_SPACE", d_space), ("RD_NUM", d_num), ("RD_TAKEN", d_taken),
                       ("RD_NUMKIND", d_numkind), ("RD_FLAGS", d_flags), ("RD_N", d_n)):
        put(name, data)
    out.du_ok = np.array(ok_rows, dtype=bool)

    # ---- id dictionary
    flags = np.zeros(len(new_ids), "<u1")
    hashes = np.zeros(len(new_ids), "<u8")
    for x, s in enumerate(new_ids):
        rid = rid_base + x
        f = (1 if rid in registered_defined else 0) | (2 if rid in other_vol else 0)
        if s.startswith(("txt:", "ext:")):
            f |= 4
        flags[x] = f
        hashes[x] = fmt.x64(s.encode("utf-8"))
    rids_new = np.arange(rid_base, rid_base + len(new_ids), dtype="<u4")
    o = np.lexsort((rids_new, hashes))
    A["ID_FLAGS"], A["ID_HASH"], A["ID_HASH_RID"] = flags, hashes[o], rids_new[o]

    # ---- indexes, all bulk
    rows = np.arange(n, dtype="<u4")
    o = np.lexsort((rows, A["REC_RID"]))
    A["RR_RID"], A["RR_OFF"] = _group(A["REC_RID"][o], n)
    A["RR_ROWS"] = rows[o]
    starts = np.arange(0, n, CHUNK)
    A["CHUNK_TMIN"] = np.minimum.reduceat(A["REC_AT"], starts) if n else np.zeros(0, "<f8")
    A["CHUNK_TMAX"] = np.maximum.reduceat(A["REC_AT"], starts) if n else np.zeros(0, "<f8")
    ne = len(e_rid)
    en = np.arange(ne, dtype="<u4")
    o = np.lexsort((en, A["END_RID"]))
    A["REV_RID"], A["REV_OFF"] = _group(A["END_RID"][o], ne)
    A["REV_END"] = en[o]
    nq = len(d_row)
    qn = np.arange(nq, dtype="<u4")
    o = np.lexsort((qn, A["RD_TAKEN"], A["RD_RATER"], A["RD_ABOUT"]))
    A["RDA_RID"], A["RDA_OFF"] = _group(A["RD_ABOUT"][o], nq)
    A["RDA_IDX"] = qn[o]

    # ---- sets (4.2.8): (class, key) -> (universe, sorted members)
    sets = out.sets = {}
    for c in np.unique(A["REC_KIND"]).tolist():
        sets[(SET_KIND, c)] = (n, np.flatnonzero(A["REC_KIND"] == c).astype("<u4"))
    for c in np.unique(A["REC_T"]).tolist():
        if c:
            sets[(SET_TYPE, c)] = (n, np.flatnonzero(A["REC_T"] == c).astype("<u4"))
    for c in np.unique(A["RD_RATER"]).tolist():
        sets[(SET_RATER, c)] = (nq, np.flatnonzero(A["RD_RATER"] == c).astype("<u4"))
    sets[(SET_DU, 0)] = (n, np.flatnonzero(out.du_ok).astype("<u4"))

    # ---- pair filter
    keys, incomplete = [], False
    if nq:
        need = sorted({a for a in d_about if a not in local_ends and a < rid_base})
        far = ctx.link_ends(np.array(need, "<u4")) if need else {}
        by_rater = {}
        for a, rc in zip(d_about, d_rater):
            ends = local_ends.get(a)
            if ends is None:
                ends = far.get(a)
            if ends is None:
                continue
            u = sorted(set(ends))
            if len(u) > PAIR_MAX_ENDS:
                incomplete = True
                continue
            lo_hi = by_rater.setdefault(rc, ([], []))
            for x in range(len(u)):
                for y in range(x + 1, len(u)):
                    lo_hi[0].append(u[x])
                    lo_hi[1].append(u[y])
        for rc in sorted(by_rater):
            lo, hi = by_rater[rc]
            if lo:
                keys.append(fmt.pair_keys(lo, hi, names[rc]))
    out.pair_bits = fmt.bloom_build(np.unique(np.concatenate(keys)) if keys else np.zeros(0, np.uint64))
    out.pair_incomplete = incomplete

    out.vecs = {}
    for space in sorted(vecs):
        v = vecs[space]
        mat = np.frombuffer(b"".join(v["raw"]), "<f4").reshape(len(v["rows"]), v["dim"])
        out.vecs[space] = (v["dim"], np.array(v["rows"], "<u4"), np.array(v["of"], "<u4"), mat)
    return out


def _str_table(items):
    off = np.zeros(len(items) + 1, "<u4")
    off[1:] = np.cumsum([len(b) for b in items])
    return off, b"".join(items)


def build_segment(enc, uuid, segno, seq_lo, content_hash, zdict=None, dict_id=0):
    """(file bytes, footer entries) of a sealed segment. Sections start on 64-byte boundaries."""
    A = enc.arr
    secs = []                                   # (sid, codec, dtype code, class, key, stored bytes, raw_len)

    def raw(name):
        a = A[name]
        b = np.ascontiguousarray(a).tobytes()
        secs.append((SECTIONS[name][0], fmt.CODEC_RAW, fmt.DTYPE_CODE[np.dtype(SECTIONS[name][1]).str], 0, 0, b, len(b)))

    noff, nbytes = _str_table([s.encode("utf-8") for s in enc.names])
    A["NAMES_OFF"] = noff
    aoff, abytes = _str_table(enc.aux)
    A["AUX_OFF"] = aoff
    id_stream, id_offs = fmt.blocked_encode([s.encode("utf-8") for s in enc.new_ids], zdict)
    A["ID_OFF"] = np.array(id_offs, "<u4")
    rest_stream, rest_offs = fmt.blocked_encode(enc.rest, zdict)
    A["REST_OFF"] = np.array(rest_offs, "<u8")
    blobs = {"NAMES": (fmt.CODEC_BYTES, nbytes, len(nbytes)), "AUX": (fmt.CODEC_BYTES, abytes, len(abytes)),
             "ID_STREAM": (fmt.CODEC_BLOCKED, id_stream, id_offs[-1]), "REST": (fmt.CODEC_BLOCKED, rest_stream, rest_offs[-1])}
    for name in sorted(SECTIONS, key=lambda x: SECTIONS[x][0]):
        if name in blobs:
            codec, b, rl = blobs[name]
            secs.append((SECTIONS[name][0], codec, 0, 0, 0, b, rl))
        else:
            raw(name)
    for (cls, key) in sorted(enc.sets):
        universe, members = enc.sets[(cls, key)]
        codec, b = fmt.set_encode(members, universe)
        secs.append((SID_SET, codec, 3 if codec == fmt.SET_ROWLIST else 1, cls, key, b, len(members)))
    secs.append((SID_PAIR, fmt.CODEC_RAW, 1, 0, 0, enc.pair_bits.tobytes(), len(enc.pair_bits)))

    at = A["REC_AT"]
    head = fmt.seg_header(uuid, segno, enc.n_rows, seq_lo, enc.rid_base, len(enc.new_ids),
                          float(at.min()) if len(at) else 0.0, float(at.max()) if len(at) else 0.0, 1,
                          1 if enc.pair_incomplete else 0, dict_id, len(A["LINK_ROW"]), len(A["END_RID"]),
                          enc.n_readings)
    out = bytearray(head)
    entries = []
    for sid, codec, dt, cls, key, b, rl in secs:
        out += b"\0" * (fmt.align64(len(out)) - len(out))
        entries.append(fmt.foot_entry(sid, codec, dt, cls, key, len(out), len(b), rl, fmt.x64(b)))
        out += b
    out += b"\0" * (fmt.align64(len(out)) - len(out))
    foot_off = len(out)
    footer = b"".join(entries)
    out += footer
    out += fmt.trailer(foot_off, footer, len(entries), content_hash)
    return bytes(out), fmt.parse_footer(footer, len(entries))


def render(unit, rows):
    """Records (dicts) for `rows` of a unit, joining the columns back onto REST: the inverse of `encode`.
    Column gathers are bulk; the loop is over the rows asked for only."""
    rows = np.asarray(rows, dtype=np.int64)
    if not len(rows):
        return []
    a = unit.a
    names = unit.names
    rests = unit.rest_items(rows)
    rid = a("REC_RID")[rows]
    ids = unit.resolve(rid)
    kind = a("REC_KIND")[rows].tolist()
    by, vis = a("REC_BY")[rows].tolist(), a("REC_VIS")[rows].tolist()
    st, og, rev = a("REC_STATUS")[rows].tolist(), a("REC_ORIGIN")[rows].tolist(), a("REC_REV")[rows].tolist()
    t, who, via = a("REC_T")[rows].tolist(), a("REC_WHO")[rows].tolist(), a("REC_VIA")[rows].tolist()
    conf, at = a("REC_CONF")[rows].tolist(), a("REC_AT")[rows].tolist()
    ofr = a("REC_OF")[rows]
    has_of = ofr != 0
    of_ids = dict(zip(np.flatnonzero(has_of).tolist(), unit.resolve(ofr[has_of])))
    seqs = (rows + unit.seq_lo).tolist()
    karr = np.asarray(kind)
    # links
    lpos = {}
    lrows = np.flatnonzero(karr == 2)
    if len(lrows):
        j = a("LINK_ROW").searchsorted(rows[lrows].astype("<u4"))      # same type as the column: no copy of it (J-5951)
        eo = a("END_OFF")
        s, cnt = eo[j].astype(np.int64), (eo[j + 1] - eo[j]).astype(np.int64)
        idx = np.arange(int(cnt.sum())) + np.repeat(s - (np.cumsum(cnt) - cnt), cnt)
        e_ids = unit.resolve(a("END_RID")[idx])
        e_cols = [a(nme)[idx].tolist() for nme in ("END_ROLE", "END_ORD", "END_PIN", "END_VOL", "END_PART", "END_DATA")]
        tier, lag = a("LINK_TIER")[j].tolist(), a("LINK_LAG")[j].tolist()
        p = 0
        for x, c in zip(lrows.tolist(), cnt.tolist()):
            ends = []
            for q in range(p, p + c):
                e = {"id": e_ids[q], "role": names[e_cols[0][q]]}
                if e_cols[1][q] >= 0:
                    e["ord"] = e_cols[1][q]
                if e_cols[2][q]:
                    e["pin"] = e_cols[2][q]
                if e_cols[3][q]:
                    e["vol"] = names[e_cols[3][q]]
                if e_cols[4][q]:
                    e["part"] = unit.aux_obj(e_cols[4][q])
                if e_cols[5][q]:
                    e["data"] = unit.aux_obj(e_cols[5][q])
                ends.append(e)
            lpos[x] = (ends, tier[len(lpos)], lag[len(lpos)])
            p += c
    # readings
    rpos = {}
    rrows = np.flatnonzero(karr == 3)
    if len(rrows):
        q = a("RD_ROW").searchsorted(rows[rrows].astype("<u4"))
        cols = [a(nme)[q].tolist() for nme in ("RD_PIN", "RD_PART", "RD_RATER", "RD_METHOD", "RD_VERDICT", "RD_SPACE",
                                               "RD_NUM", "RD_TAKEN", "RD_NUMKIND", "RD_FLAGS", "RD_N")]
        for y, x in enumerate(rrows.tolist()):
            rpos[x] = [c[y] for c in cols]
    out = []
    for x in range(len(rows)):
        r = json.loads(rests[x])
        k = KINDS[kind[x] - 1]
        r["k"], r["seq"], r["id"] = k, seqs[x], ids[x]
        r["by"], r["visibility"] = AUTHORS[by[x] - 1], VISIBILITY[vis[x] - 1]
        r["who"], r["via"], r["at"] = names[who[x]], names[via[x]], at[x]
        if rev[x]:
            r["rev"] = rev[x]
        if t[x]:
            r["t"] = names[t[x]]
        if st[x]:
            r["status"] = STATUS[st[x] - 1]
        if og[x]:
            r["origin"] = ORIGIN[og[x] - 1]
        if conf[x] != CONF_ABSENT:
            r["conf"] = conf[x] / 10000
        if k == "link":
            ends, tier, lag = lpos[x]
            r["ends"], r["tier"] = ends, TIERS[tier - 1]
            if lag == lag:
                r["lag_s"] = lag
        elif k == "reading":
            pin, part, rater, method, verdict, space, num, taken, numkind, flags, nn = rpos[x]
            about = r.get("about", {})
            about["id"] = of_ids[x]
            if pin:
                about["pin"] = pin
            if part:
                about["part"] = unit.aux_obj(part)
            r["about"], r["rater"], r["method"] = about, names[rater], names[method]
            if verdict:
                r["verdict"] = names[verdict]
            if space:
                r["space"] = names[space]
            if num == num:
                r["num"] = num
            if taken == taken:
                r["taken"] = taken
            if numkind:
                r["numkind"] = NUMKINDS[numkind - 1]
            if flags & 1:
                r["snap"] = True
            if nn != N_ABSENT:
                r["n"] = nn
        elif k == "tombstone":
            r["of"] = of_ids[x]
        elif k == "vec":
            r["of"] = of_ids[x]
            r["v"] = unit.vec_b64(r["space"], int(rows[x]))
        out.append(r)
    return out
