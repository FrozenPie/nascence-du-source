"""Phase 0b batch 2 (J-4734): the two record builders adopted from docs/lab/J-4734_batch2_design_proposal.md. Lab only.

  join_records     DREW_ON_TUPLE/1 from a fragment to the census tuple its own store_fragment call wrote. There is no
                   shared id: the key is same origin, tuple thought == the first 70 characters of the fragment, the
                   tuple's `stamp` flag, and the nearest tuple time within 5 s of the fragment's tuple_ts. Several
                   candidates give the nearest one, marked ambiguous. Rows from before the stamp flag never match.
                   Where the fragment's row carries census_ts (J-5556) that is the key instead: the tuple with exactly
                   that time (method "census_ts"), with `head_match` saying whether it holds this fragment's own head
                   (a debounced census call hands back the previous row). A census_ts that finds no tuple stays
                   unmatched; it never falls back to the composite rule.
  schema_records   one OBJECT_SECTIONS/1 block per world object_class (D-0937): identity, semi-fixed, dynamic and
                   perceived-identity members. Moving a key is a revision of that block, not a reconversion.

The third adopted item, the narrowing chain step, is in door.py. Nothing here writes a file; the only read is the
caller's read-only connection. No core import.
"""
import bisect

import journal as J

VIA = "phase0b_batch2/1"
NEW_TYPES = ("DREW_ON_TUPLE", "OBJECT_SECTIONS")
DB_STORE = "data/memory/nascence.db"
METHOD = "head70+origin+5s"
EXACT = "census_ts"
HEAD, WINDOW_S = 70, 5.0                     # HEAD mirrors the census writer's own thought key
IDENTITY = ("object_id", "object_class")
PERCEIVED = ("observations", "inferences")
DYNAMIC = ("location", "name", "physical_state.fill", "physical_state.height_cm", "physical_state.moisture",
           "physical_state.vigour", "physical_state.wear")   # seen to change; any other state key is semi-fixed


def register():
    for n in NEW_TYPES:
        J.register_type(n, 1)


def unregister():
    for n in NEW_TYPES:
        J.TYPES.pop(n, None)


def stamp_rows(conn, frags):
    """fragment_context's (id, tuple_ts, source, census_ts where the column exists) for the fragments being
    converted, with their text as `content`."""
    text = {r["fragment_id"]: r.get("content") for r in frags}
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='fragment_context'").fetchone():
        return []
    have = any(r[1] == "census_ts" for r in conn.execute("PRAGMA table_info(fragment_context)"))
    exact = "census_ts" if have else "NULL"
    ids, out = sorted(text), []
    for i in range(0, len(ids), 400):
        part = ids[i:i + 400]
        sql = ("SELECT fragment_id, tuple_ts, source, %s FROM fragment_context WHERE fragment_id IN (%s) "
               "ORDER BY fragment_id" % (exact, ",".join("?" * len(part))))
        out += [{"fragment_id": f, "tuple_ts": t, "source": s, "census_ts": c, "content": text[f]}
                for f, t, s, c in conn.execute(sql, part)]
    return out


def join_records(stamps, located, tuples_vol="tuples", frags_vol="memory"):
    """stamps: stamp_rows(); located: [(offset, length, tuple row)]. -> (records, info)."""
    register()
    index, by_ts = {}, {}
    for off, _, row in located:
        if isinstance(row.get("ts"), (int, float)):
            by_ts.setdefault(row["ts"], []).append((off, row.get("source"), row.get("thought") or ""))
        if row.get("stamp") and isinstance(row.get("ts"), (int, float)):
            index.setdefault((row.get("source"), row.get("thought") or ""), []).append((row["ts"], off))
    for v in index.values():
        v.sort()
    info = {"fragments": len(stamps), "joined": 0, "ambiguous": 0, "unmatched": 0}
    rels = []
    for s in stamps:
        t, text = s.get("tuple_ts"), s.get("content")
        origin = (s.get("source") or "").replace("experienced:", "", 1)
        cand, key, extra = [], s.get("census_ts"), {}
        if key is not None:
            own = (origin, text[:HEAD] if isinstance(text, str) else None)
            rows = sorted(by_ts.get(key, []), key=lambda r: ((r[1], r[2]) != own, r[0]))
            if rows:
                cand = [(key, rows[0][0])]
                extra = {"method": EXACT, "head_match": (rows[0][1], rows[0][2]) == own}
        elif isinstance(t, (int, float)) and isinstance(text, str):
            rows = index.get((origin, text[:HEAD]), [])
            i = bisect.bisect_left(rows, (t - WINDOW_S,))
            while i < len(rows) and rows[i][0] <= t + WINDOW_S:
                cand.append(rows[i])
                i += 1
        if not cand:
            info["unmatched"] += 1
            continue
        ts, off = min(cand, key=lambda c: (abs(c[0] - t) if t is not None else 0, c[1]))
        info["joined"] += 1
        info["ambiguous"] += int(len(cand) > 1)
        body = {"method": METHOD, "candidates": len(cand), "ambiguous": len(cand) > 1,
                "gap_s": None if t is None else round(abs(ts - t), 3)}
        body.update(extra)
        rels.append({"k": "rel", "id": "rel:drew_on_tuple:" + s["fragment_id"], "t": "DREW_ON_TUPLE/1",
                     "by": "script", "via": VIA, "visibility": "lab", "status": "candidate", "origin": "generated",
                     "tier": "asserted", "from": "frag:" + s["fragment_id"], "from_vol": frags_vol,
                     "to": "tup:%d" % off, "to_vol": tuples_vol,
                     "src": {"store": DB_STORE, "table": "fragment_context", "pk": s["fragment_id"]},
                     "body": body})
    return rels, info


def section_of(key):
    if key in IDENTITY:
        return "identity"
    if key in PERCEIVED:
        return "perceived_identity"
    return "dynamic" if key in DYNAMIC else "semi_fixed"


def schema_records(world):
    """The rel type record and one section assignment per object_class found in the world dict."""
    register()
    keys = {}
    for obj in world.values():
        if not isinstance(obj, dict) or not obj.get("object_class"):
            continue
        seen = keys.setdefault(obj["object_class"], set())
        for k, v in obj.items():
            if k in ("physical_state", "causal_state"):
                seen.update("%s.%s" % (k, s) for s in (v or {}))
            elif k != "causal_history":          # the history is the record of change, not an axis
                seen.add(k)
    base = {"k": "block", "by": "script", "via": VIA, "visibility": "lab", "status": "established",
            "origin": "generated"}
    out = [dict(base, id="reltype:DREW_ON_TUPLE", t="REL_TYPE/1",
                body={"name": "DREW_ON_TUPLE", "inverse": "TUPLE_DRAWN_ON_BY", "chains": False,
                      "tier_ceiling": "asserted", "basis": "J-4734 composite join key; no shared id"})]
    for cls in sorted(keys):
        sections = {n: [] for n in ("identity", "semi_fixed", "dynamic", "perceived_identity")}
        for k in sorted(keys[cls]):
            sections[section_of(k)].append(k)
        out.append(dict(base, id="objsec:" + cls, t="OBJECT_SECTIONS/1",
                        body={"object_class": cls, "sections": sections, "unlisted": "semi_fixed",
                              "ruling": "D-0937"}))
    return out
