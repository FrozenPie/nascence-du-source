"""M2 candidate relational edge profile: SHADOW ONLY (J-6551, D-1651, F-7789 / F-7790).

The live relational profile (core.memory_edges.MODE_EDGE_WEIGHTS["relational"], live recall since D-0287) reads as a
graded scale and works as an on/off switch: since 2026-12-01 only correspondence_with (1.0) surfaced anything
(docs/reviews/m2_edge_weight_dead_entries_J-6544_2026-12-25.md). D-1651 rules that no live weight moves until a
candidate profile has been logged beside the live one and scored by the existing next-thought usage read.

This module holds that one candidate, `relational_b`, and computes what it WOULD have surfaced from the same greedy
trail. It is called from `associative_recall.shadow_compare` only, which writes a log row. It is not imported by,
and must never be called from, `recall_memory_fragments` or any other path whose result reaches a thought. It does
not edit MODE_EDGE_WEIGHTS, the floor, the ceiling or any other constant: it asks `edge_aware_neighbors` for the raw
candidates under a mode name the live table does not hold (so every type comes back at the default weight), then
applies its own weights to its own copy. No model call, no store write. Any failure returns empty fields and the
shadow row is written exactly as before.

Kill switch: ENABLED = False (next start of Du) returns empty fields.
"""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

ENABLED = True
PROFILE_NAME = "relational_b"
# A mode key MODE_EDGE_WEIGHTS does not hold: edge_aware_neighbors then weighs every type at _DEFAULT_EDGE_WEIGHT.
_RAW_MODE = "__m2_candidate_raw__"

# relational_b = the live relational profile with ONLY the entries that cannot fire today changed.
#   part_of, dreamt_from, transformed_into, kept_from -> 0.5 (0.5 needs a trail peak over 0.433: 98.9% of rows).
#   co_recalled_developing -> 1.1. For a direct edge the stored row weight multiplies the table weight, and the
#     co_recalled_developing rows offered to a trail are stored at a median 0.36. At a median peak of 0.6:
#     0.6 x (1.1 x 0.36) x HOP_DECAY 0.6 = 0.143, over the 0.13 floor (1.0 would give 0.1296, just under).
#   Everything else is the live value, copied here on 2026-12-25. answers, resolves and contradicts stay at 0.2:
#     answers is offered in 1 row of 631, resolves has no read path and contradicts has no rows, so a weight
#     would measure nothing.
RELATIONAL_B = {
    "correspondence_with": 1.0, "wrote_to": 1.0, "received_from": 1.0,
    "kept_from": 0.5, "dreamt_from": 0.5, "transformed_into": 0.5, "part_of": 0.5,
    "co_recalled_developing": 1.1,
    "answers": 0.2, "resolves": 0.2, "contradicts": 0.2,
}
CHANGED_TYPES = ("kept_from", "dreamt_from", "transformed_into", "part_of", "co_recalled_developing")


def weigh(raw: list, weights: dict, default_w: float) -> list:
    """raw: [(fragment_id, edge_type, stored_weight, via)] in the order edge_aware_neighbors builds them (direct
    rows first, then each projected type). Returns the same tuples with stored_weight replaced by
    table weight x stored weight, sorted by weight, strongest first (stable, as edge_aware_neighbors sorts)."""
    out = [(fid, et, float(weights.get(et, default_w)) * float(sw if sw is not None else 1.0), via)
           for fid, et, sw, via in raw]
    out.sort(key=lambda c: -c[2])
    return out


def extend_trail(base: list, cands: list, *, peak: float, limit: int, hop_decay: float, act_thr: float,
                 cold_thr: float, max_per_origin: int, ceiling: int, meta) -> tuple:
    """The same arithmetic as associative_recall.recall_trail_edge_aware, on plain data.

    base: the greedy trail [{fragment_id, activation, origin, walled}]. cands: weigh() output. meta(fid) returns
    None for a fragment that is not in the recall matrix, else (walled, origin).
    Returns (trail, reached_by): reached_by maps each fragment whose activation an edge set to that edge type.
    """
    activation = {t["fragment_id"]: t["activation"] for t in base}
    origin_of = {t["fragment_id"]: t["origin"] for t in base}
    walled_of = {t["fragment_id"]: bool(t.get("walled")) for t in base}
    reached_by: dict = {}
    for fid, et, w, _via in cands[:limit]:
        act = peak * float(w) * hop_decay
        m = meta(fid)
        is_cold = bool(m[0]) if m is not None else False
        thr = cold_thr if is_cold else act_thr
        if act < thr or act <= activation.get(fid, 0.0):
            continue
        activation[fid] = act
        origin_of.setdefault(fid, m[1] if m is not None else "lived")
        walled_of.setdefault(fid, is_cold)
        reached_by[fid] = et
    out: list = []
    per_origin: dict = {}
    for fid, a in sorted(activation.items(), key=lambda kv: -kv[1]):
        o = origin_of.get(fid, "lived")
        if per_origin.get(o, 0) >= max_per_origin:
            continue
        per_origin[o] = per_origin.get(o, 0) + 1
        out.append({"fragment_id": fid, "activation": round(a, 3), "origin": o, "walled": walled_of.get(fid, False)})
        if len(out) >= ceiling:
            break
    return out, reached_by


def _raw_from_neighbors(neigh: list, default_w: float) -> list:
    """edge_aware_neighbors output under _RAW_MODE -> weigh() input. A direct edge (via '') carries
    default x stored weight, so the stored weight is recovered by dividing; a projected edge carries the default
    alone. Direct rows are put first again, as edge_aware_neighbors builds them before it sorts."""
    direct, projected = [], []
    for c in neigh:
        if (c.get("via") or "") == "":
            sw = (float(c["weight"]) / default_w) if default_w else 1.0
            direct.append((c["fragment_id"], c["edge_type"], sw, ""))
        else:
            projected.append((c["fragment_id"], c["edge_type"], 1.0, c["via"]))
    return direct + projected


def candidate_fields(trail: list, mode_trails: dict | None = None) -> tuple:
    """For shadow_compare. Returns (row_fields, usage_modes); ({}, {}) on any failure or when switched off.

    row_fields: "trail_full" = every greedy trail item as [origin, activation, "W" or ""], in trail_ids order
    (the row's own "top" holds the first 6 only, which is not enough to replay the ceiling), and
    "m2_candidate" = what relational_b would have surfaced, with the edge type that reached each new id.
    usage_modes: {"relational_b": [new ids]} for the next-thought usage read, scored like the three live modes.
    Log fields only; ids are stored whole.
    """
    if not ENABLED or not trail:
        return {}, {}
    row: dict = {}
    try:
        row["trail_full"] = [[t["origin"], t["activation"], "W" if t["walled"] else ""] for t in trail]
    except Exception as exc:
        logger.debug("[m2 candidate] trail_full skipped: %s", exc)
        row = {}
    try:
        from core import associative_recall as ar
        from core import memory_edges as me
        c = ar._matrix()
        ids_index = {fid: i for i, fid in enumerate(c.get("ids") or [])}
        walled_arr, origin_arr = c.get("walled"), c.get("origin")

        def meta(fid):
            idx = ids_index.get(fid)
            if idx is None:
                return None
            return (bool(walled_arr[idx]) if walled_arr is not None else False, origin_arr[idx])

        seed_ids = [t["fragment_id"] for t in trail]
        peak = max(t["activation"] for t in trail)
        neigh = me.edge_aware_neighbors(seed_ids, mode=_RAW_MODE, limit=10 ** 9)
        cands = weigh(_raw_from_neighbors(neigh, me._DEFAULT_EDGE_WEIGHT), RELATIONAL_B, me._DEFAULT_EDGE_WEIGHT)
        out, reached = extend_trail(
            trail, cands, peak=peak, limit=ar.NEIGHBORS_PER * max(len(seed_ids), 1), hop_decay=ar.HOP_DECAY,
            act_thr=ar.ACT_THRESHOLD, cold_thr=ar.COLD_THRESHOLD, max_per_origin=ar.MAX_PER_ORIGIN,
            ceiling=ar.CEILING, meta=meta)
        greedy = set(seed_ids)
        new = [t for t in out if t["fragment_id"] not in greedy]
        new_ids = [t["fragment_id"] for t in new]
        live = {t["fragment_id"] for t in ((mode_trails or {}).get("relational") or [])}
        row["m2_candidate"] = {
            "profile": PROFILE_NAME, "trail_n": len(out), "cands": len(cands), "new_vs_greedy": len(new_ids),
            "walled_new": sum(1 for t in new if t["walled"]),
            "new_not_in_live_relational": sum(1 for f in new_ids if f not in live),
            "new_ids": new_ids, "reached_by": {f: reached.get(f, "") for f in new_ids},
            "trail_ids": [t["fragment_id"] for t in out],
        }
        return row, {PROFILE_NAME: new_ids}
    except Exception as exc:
        logger.debug("[m2 candidate] skipped: %s", exc)
        return row, {}
