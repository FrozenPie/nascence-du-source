"""Phase 0b batch 1 (J-4733): three builders the Phase 0b report listed as skipped (report_0b.py section 10.6). Lab only.

  chapter_scale_records   one CHAPTER/1 block per chapter_id, `scale` "chapter", `built_from` its member fragments. The
                          source is the memory_fragments.chapter_id column the carriers already read (carriers.py
                          derived_records); the MEMBER_OF_CHAPTER rels stay as they are, this adds the scale record.
  same_text_records       SAME_IN/1 between thoughts whose text is identical after Unicode NFC, case folding, dropping
                          punctuation and whitespace collapse (founder ruling D-1550 B). An exact rule: no threshold, so
                          no null is needed. No near-duplicate claims are made (same ruling).
  ribbon_record           a `geom` of shape "ribbon": two channels sampled at the same parameter values, with the
                          offset width and twist between them (the F-2017 construction). The F-2017 numbers themselves
                          were never persisted, so no real ribbon is written; this is the record shape and its arithmetic.

Functions take rows and return records; nothing here opens a source or writes a file. Types are registered by
`register()` and removed by `unregister()`. No core import.
"""
import math
import re
import unicodedata

import journal as J

VIA = "phase0b_batch1/1"
NEW_TYPES = ("CHAPTER", "RIBBON")
DB_STORE = "data/memory/nascence.db"       # the same store name convert.py uses (convert.DB_STORE)
SAME_TEXT_RESPECT = "thought_text"
SAME_TEXT_MAPPING = ("identity on the thought text after Unicode NFC, case folding, punctuation read as a word break "
                     "and whitespace collapse")
_WS = re.compile(r"\s+")


def register():
    for n in NEW_TYPES:
        J.register_type(n, 1)


def unregister():
    for n in NEW_TYPES:
        J.TYPES.pop(n, None)


# ---------------------------------------------------------------- chapter scale
def chapter_scale_records(rows, have, store=DB_STORE):
    """rows: dicts with fragment_id, chapter_id, chapter_level (every fragment row; a NULL chapter_id makes nothing).
    have: fragment ids that are converted. -> (records, info). One CHAPTER/1 block per chapter_id."""
    groups = {}
    for r in rows:
        cid = r.get("chapter_id")
        if cid:
            groups.setdefault(cid, []).append(r)
    recs, info = [], {"chapters": 0, "members": 0, "chapter_fragment_missing": 0, "mixed_levels": 0}
    for cid in sorted(groups, key=str):
        members = sorted(str(r["fragment_id"]) for r in groups[cid])
        levels = sorted({r.get("chapter_level") for r in groups[cid] if r.get("chapter_level") is not None})
        own = cid in have
        info["chapters"] += 1
        info["members"] += len(members)
        info["chapter_fragment_missing"] += int(not own)
        info["mixed_levels"] += int(len(levels) > 1)
        recs.append({"k": "block", "id": "chapter:%s" % cid, "t": "CHAPTER/1", "by": "script", "via": VIA,
                     "visibility": "lab", "origin": "imported", "scale": "chapter",
                     "built_from": {"kind": "fragment", "ids": ["frag:" + m for m in members], "contract": "many_to_one",
                                    "converted": all(m in have for m in members),
                                    "stated_in": "memory_fragments.chapter_id"},
                     "src": {"store": store, "table": "memory_fragments", "column": "chapter_id"},
                     "evidence": "the fragment rows whose chapter_id column holds this id",
                     "body": {"chapter_id": cid, "chapter_fragment": ("frag:%s" % cid) if own else None,
                              "chapter_levels": levels, "members": len(members)}})
    return recs, info


def chapters_to_json(view):
    """chapter id -> sorted member fragment ids, read back from the journal view."""
    out = {}
    for rec in view.current.values():
        if view.kind.get(rec["id"]) == "block" and rec.get("t") == "CHAPTER/1":
            out[rec["body"]["chapter_id"]] = [m[5:] for m in rec["built_from"]["ids"]]
    return out


# ---------------------------------------------------------------- SAME_IN: identical thought text
def normal_text(text):
    """The key of the exact rule. Punctuation (Unicode category P) is dropped, leaving a word break, so words never
    run together; symbols such as + < > stay. A text that is only punctuation keeps it, so copies still match."""
    spaced = _WS.sub(" ", unicodedata.normalize("NFC", text)).strip().casefold()
    bare = "".join(" " if unicodedata.category(c).startswith("P") else c for c in spaced)
    return _WS.sub(" ", bare).strip() or spaced


def tuple_thoughts(recs):
    """(record id, thought text) for every TUPLE/1 record that carries a thought string, in the order given."""
    out = []
    for r in recs:
        own = (r.get("body") or {}).get("own") if r.get("t") == "TUPLE/1" else None
        if isinstance(own, dict) and isinstance(own.get("thought"), str) and own["thought"].strip():
            out.append((r["id"], own["thought"]))
    return out


def same_text_records(thoughts, ends_vol=None):
    """thoughts: [(record id, text)] in source order. -> (rels, info). Each later record with the same normalised
    text gets one SAME_IN/1 rel to the first record that has it. Exact rule; nothing is merged or dropped.
    ends_vol: the volume both ends live in, when the rels are written to another volume (`from_vol`, `to_vol`)."""
    first, raw, rels = {}, {}, []
    info = {"thoughts": 0, "groups": 0, "rels": 0, "raw_differs": 0}
    seen_groups = set()
    for rid, text in thoughts:
        info["thoughts"] += 1
        key = normal_text(text)
        if not key:
            continue
        if key not in first:
            first[key], raw[key] = rid, text
            continue
        seen_groups.add(key)
        same_raw = text == raw[key]
        info["rels"] += 1
        info["raw_differs"] += int(not same_raw)
        rels.append({"k": "rel", "id": "rel:same_in:%s:%s" % (SAME_TEXT_RESPECT, rid), "t": "SAME_IN/1", "by": "script",
                     "via": VIA, "visibility": "lab", "status": "candidate", "origin": "generated", "tier": "asserted",
                     "from": rid, "to": first[key],
                     "body": {"respect": SAME_TEXT_RESPECT, "mapping": SAME_TEXT_MAPPING, "exact": True,
                              "raw_text_equal": same_raw}})
        if ends_vol is not None:
            rels[-1].update(from_vol=ends_vol, to_vol=ends_vol)
    info["groups"] = len(seen_groups)
    return rels, info


# ---------------------------------------------------------------- wiring into a conversion run (D-1231)
def conversion_records(frag_rows, have, tuple_recs, tuples_vol="tuples"):
    """What a full conversion run adds for chapter scale and exact same-text SAME_IN (founder ruling D-1231 A).
    frag_rows: the fragment rows being converted (fragment_id, chapter_id, chapter_level); have: their ids;
    tuple_recs: the TUPLE/1 records of the run, in source order. -> (records, info). The records go in ONE volume
    that is not the tuple volume (the caller picks it; build_phase0 uses `links`), so each SAME_IN rel names the
    volume its two ends live in. Registers the CHAPTER type. Reads nothing and writes nothing."""
    register()
    rows = [{k: r.get(k) for k in ("fragment_id", "chapter_id", "chapter_level")} for r in frag_rows]
    chapters, cinfo = chapter_scale_records(rows, have)
    rels, sinfo = same_text_records(tuple_thoughts(tuple_recs), ends_vol=tuples_vol)
    return chapters + rels, {"chapter_scale": cinfo, "same_text": sinfo, "ruling": "D-1231"}


def conversion_round_trip(view, frag_rows):
    """Chapter scale read back from the view against the source rows: -> {"chapters", "mismatch"}."""
    want = {}
    for r in frag_rows:
        if r.get("chapter_id"):
            want.setdefault(r["chapter_id"], []).append(str(r["fragment_id"]))
    want = {k: sorted(v) for k, v in want.items()}
    back = chapters_to_json(view)
    return {"chapters": len(want), "mismatch": sum(1 for k in set(want) | set(back) if want.get(k) != back.get(k))}


# ---------------------------------------------------------------- geom: ribbon
def _nearest_rank(values, q):
    s = sorted(values)
    return s[max(0, int(math.ceil(q * len(s))) - 1)]


def ribbon_record(name, axes, measured, summary, src, parameter="t_s", channels=("measured", "summary")):
    """measured, summary: rows [parameter value, one value per axis], the same parameter values in the same order.
    -> one `geom` record of shape "ribbon". width = Euclidean length of (summary - measured) at each step;
    twist = angle in degrees between successive offset vectors (None where either offset has zero length)."""
    n = len(axes)
    if len(measured) != len(summary) or not measured:
        raise ValueError("ribbon: the two channels must have the same, non-zero number of rows")
    for a, b in zip(measured, summary):
        if len(a) != n + 1 or len(b) != n + 1 or a[0] != b[0]:
            raise ValueError("ribbon: rows must be [parameter, %d axis values] at the same parameter values" % n)
    offs = [[b[i] - a[i] for i in range(1, n + 1)] for a, b in zip(measured, summary)]
    width = [math.sqrt(sum(x * x for x in o)) for o in offs]
    twist = []
    for i in range(1, len(offs)):
        if width[i] == 0 or width[i - 1] == 0:
            twist.append(None)
            continue
        c = sum(x * y for x, y in zip(offs[i], offs[i - 1])) / (width[i] * width[i - 1])
        twist.append(math.degrees(math.acos(max(-1.0, min(1.0, c)))))
    known = [x for x in twist if x is not None]
    return {"k": "geom", "id": "geom:ribbon:%s" % name, "t": "RIBBON/1", "by": "script", "via": VIA,
            "visibility": "lab", "status": "candidate", "origin": "generated", "src": src,
            "body": {"shape": "ribbon", "space": None,
                     "space_why": "the axes are named here; no registered space holds them",
                     "parameter": parameter, "axes": list(axes),
                     "channels": {channels[0]: [list(r) for r in measured], channels[1]: [list(r) for r in summary]},
                     "width": width, "twist_deg": twist,
                     "stats": {"steps": len(width), "width_mean": sum(width) / len(width),
                               "width_p90": _nearest_rank(width, 0.9),
                               "twist_mean_deg": (sum(known) / len(known)) if known else None,
                               "twist_undefined_steps": len(twist) - len(known), "p90_method": "nearest rank"},
                     "constructed": {"how": "offset = second channel minus first at each parameter value; width is its "
                                            "Euclidean length; twist is the angle between successive offsets",
                                     "preserves": "both channels, every row, exactly",
                                     "not_carried": "how each channel was measured or normalised: see src"}}}
