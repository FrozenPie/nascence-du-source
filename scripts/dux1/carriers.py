"""DuX1 carriers from D-1145 (founder rulings in chat 2026-11-30; lab only, nothing in Du reads this; job J-5209).

(1) fragment_context -> `context_records`: one CONTEXT/1 block per row, ids `ctx:<fragment_id>`, all 34 columns, nulls stay null;
    plus an exact AT_MOMENT/1 rel from `moment_ts` / `own_moment_ts` to a moment stub `moment:<ts>`. A NULL key makes no rel.
    Never a text guess. The relation context-to-fragment is implicit by id (J-5201 section 2.1).
(2) rels from columns of the fragment row -> `derived_records`: derived_from (string refs only), chapter_id, encounter_id.
(3) memory_edge_flags -> `attach_edge_flags`: an attribute `flag` on the converted memory_edges rel.
(4) co_recall_ledger.jsonl -> `serving_records`: one SERVING/1 block per row (the row whole, lab, shadow rows kept and marked
    `shadow: true`), one SERVED_IN/1 rel per served id (fragment to event, `pos` keeps the order). No pair edges.
(5) activity_events -> `activity_records` (J-5224, D-1149): one ACTIVITY/1 block per event (id `act:<id>`, ts, action_type, target
    label whole; `times.experienced` = ts), one ACTED_ON/1 rel from the event to its counter fragment. Per event, not one counter. No
    identity or world-object id is stored (a time join would be a guess); a query derives it. visibility lab.
Every id a rel names that is not a converted block gets an EXTERNAL stub through one shared `StubBook`, so nothing dangles and
nothing is dropped. Types are registered by `register()` and removed by `unregister()`. Sources are read-only. No core import.
"""
import json
import os

import convert as C
import journal as J

NEW_TYPES = ("CONTEXT", "SERVING", "AT_MOMENT", "SERVED_IN", "DERIVED_FROM", "MEMBER_OF_CHAPTER", "IN_ENCOUNTER", "ENCOUNTER", "ACTIVITY", "ACTED_ON")
LEDGER_SRC = os.path.join(C.REPO, "data", "co_recall_ledger.jsonl")
LEDGER_STORE = "data/co_recall_ledger.jsonl"
MOMENT_KEYS = ("moment_ts", "own_moment_ts")


def register():
    for n in NEW_TYPES:
        J.register_type(n, 1)


def unregister():
    for n in NEW_TYPES:
        J.TYPES.pop(n, None)


class StubBook:
    """Id-only EXTERNAL stubs for ids a carrier names that no block carries. `existing`: ids already written elsewhere."""
    def __init__(self, existing=()):
        self.existing = set(existing)
        self.stubs = {}

    def need(self, rid, kind, source_id, store, note):
        if rid in self.existing or rid in self.stubs:
            return False
        self.stubs[rid] = {"k": "block", "id": rid, "t": "EXTERNAL/1", "by": "script", "via": C.VIA, "visibility": "lab",
                           "status": "stub", "origin": "imported", "src": {"store": store, "note": note},
                           "body": {"kind": kind, "source_id": source_id}}
        return True

    def records(self):
        return [self.stubs[k] for k in sorted(self.stubs)]


def _rel(rid, t, a, b, vis, src, evidence, body, by="script"):
    return {"k": "rel", "id": rid, "t": t, "by": by, "via": C.VIA, "visibility": vis, "origin": "imported", "tier": "asserted",
            "from": a, "to": b, "src": src, "evidence": evidence, "body": body}


# ---------------------------------------------------------------- (1) fragment_context
def context_columns(conn):
    return [r[1] for r in conn.execute("PRAGMA table_info(fragment_context)")]


def select_context(conn, ids=None):
    cols = context_columns(conn)
    sql = "SELECT %s FROM fragment_context" % ",".join(cols)
    if ids is None:
        return [dict(zip(cols, r)) for r in conn.execute(sql + " ORDER BY fragment_id")]
    out, ids = [], list(ids)
    for i in range(0, len(ids), 400):
        part = ids[i:i + 400]
        out += [dict(zip(cols, r)) for r in conn.execute(sql + " WHERE fragment_id IN (%s)" % ",".join("?" * len(part)), part)]
    return sorted(out, key=lambda d: d["fragment_id"])


def moment_id(ts):
    return "moment:%r" % (ts,)


def context_records(rows, have, hidden, book, with_moments=True):
    """fragment_context rows -> (ctx blocks, at_moment rels, info). `have`: converted fragment ids. `hidden`: converted
    fragment ids Du may not read (their CONTEXT block is lab). `with_moments`: False builds the blocks without the rels."""
    blocks, rels = [], []
    info = {"rows": len(rows), "no_fragment": 0, "moment_ts": 0, "own_moment_ts": 0, "both": 0, "both_equal": 0,
            "no_key": 0, "rels": 0, "moments": set()}
    for r in rows:
        fid = r["fragment_id"]
        if fid not in have:
            info["no_fragment"] += 1
        src = {"store": C.DB_STORE, "table": "fragment_context", "pk": fid}
        vis = "lab" if (fid in hidden or fid not in have) else "du"
        rec = {"k": "block", "id": "ctx:" + fid, "t": "CONTEXT/1", "by": "du", "via": C.VIA, "visibility": vis,
               "origin": "imported", "src": src, "body": dict(r)}
        if r.get("tuple_ts") is not None:
            rec["times"] = {"experienced": r["tuple_ts"]}
        blocks.append(rec)
        if not with_moments:
            continue
        keys = {}
        for col in MOMENT_KEYS:
            if r.get(col) is not None:
                keys.setdefault(r[col], []).append(col)
                info[col] += 1
        if not keys:
            info["no_key"] += 1
            continue
        if r.get("moment_ts") is not None and r.get("own_moment_ts") is not None:
            info["both"] += 1
            info["both_equal"] += int(r["moment_ts"] == r["own_moment_ts"])
        if fid not in have:
            continue
        for ts, cols in sorted(keys.items()):
            mid = moment_id(ts)
            book.need(mid, "moment", repr(ts), C.DB_STORE, "named by fragment_context.%s; moments.jsonl is not folded (D-1137)" % "/".join(cols))
            rels.append(_rel("atm:%s:%r" % (fid, ts), "AT_MOMENT/1", "frag:" + fid, mid, "lab", dict(src, columns=cols),
                             "exact key: fragment_context.%s equals the moment ts; no text guess" % "/".join(cols),
                             {"moment_ts": ts, "keys": cols}))
            info["moments"].add(ts)
    info["rels"] = len(rels)
    info["moments"] = len(info["moments"])
    return blocks, rels, info


def context_to_json(view):
    out = {}
    for rec in view.current.values():
        src = rec.get("src") or {}
        if src.get("table") == "fragment_context" and view.kind.get(rec["id"]) == "block":
            out[src["pk"]] = dict(rec["body"])
    return out


def at_moment_to_json(view):
    """fragment id -> {column: ts} read back from the AT_MOMENT rels."""
    out = {}
    for rec in view.current.values():
        if rec.get("t") == "AT_MOMENT/1" and view.kind.get(rec["id"]) == "rel":
            d = out.setdefault(rec["from"][5:], {})
            for col in rec["body"]["keys"]:
                d[col] = rec["body"]["moment_ts"]
    return out


# ---------------------------------------------------------------- (2) column-derived rels
def derived_records(rows, have, shadow_ids, light_ids, book, known=None):
    """rows: dicts with fragment_id, derived_from, chapter_id, encounter_id (every fragment row; NULL makes nothing).
    `known`: every fragment id in the source (default `have`); a ref to a known fragment that is not converted gets a stub.
    -> (records, info). Records: ENCOUNTER blocks and DERIVED_FROM / MEMBER_OF_CHAPTER / IN_ENCOUNTER rels, all lab."""
    known = have if known is None else known
    recs, enc, info = [], {}, {"derived_from_refs": 0, "derived_from_to_fragment": 0, "derived_from_to_shadow_event": 0,
                                "derived_from_to_light_event": 0, "derived_from_unresolved": 0, "derived_from_dict_entries": 0,
                                "derived_from_unparsable": 0, "derived_from_fragments": 0, "chapter_rels": 0, "chapter_to_missing": 0,
                                "encounter_rels": 0, "encounter_groups": 0}
    for r in rows:
        fid = r["fragment_id"]
        a = "frag:" + fid
        src = {"store": C.DB_STORE, "table": "memory_fragments", "pk": fid}
        df = r.get("derived_from")
        if df not in (None, "", "[]"):
            try:
                lst = json.loads(df)
            except ValueError:
                lst = None
            if not isinstance(lst, list):
                info["derived_from_unparsable"] += 1
                lst = []
            had = False
            for i, x in enumerate(lst):
                if not isinstance(x, str):
                    info["derived_from_dict_entries"] += 1       # a structured entry with no id: stays in the row body only
                    continue
                if x in known:
                    to, kind = "frag:" + x, "fragment"
                    info["derived_from_to_fragment"] += 1
                    if x not in have:
                        book.need(to, "fragment", x, C.DB_STORE, "named by memory_fragments.derived_from; fragment row not converted")
                elif x in shadow_ids:
                    to, kind = "shadow_event:" + x, "shadow_event"
                    info["derived_from_to_shadow_event"] += 1
                elif x in light_ids:
                    to, kind = "light_event:" + x, "light_event"
                    info["derived_from_to_light_event"] += 1
                else:
                    to, kind = "unresolved:" + x, "unresolved"
                    info["derived_from_unresolved"] += 1
                if kind != "fragment":
                    book.need(to, kind, x, C.DB_STORE, "named by memory_fragments.derived_from")
                info["derived_from_refs"] += 1
                had = True
                recs.append(_rel("dfrom:%s:%d" % (fid, i), "DERIVED_FROM/1", a, to, "lab", dict(src, column="derived_from"),
                                 "exact id in the derived_from list of the fragment row (%s)" % kind,
                                 {"index": i, "ref": x, "ref_kind": kind}))
            info["derived_from_fragments"] += int(had)
        cid = r.get("chapter_id")
        if cid:
            to = "frag:" + cid
            if cid not in have:
                book.need(to, "fragment", cid, C.DB_STORE, "named by memory_fragments.chapter_id; fragment row not converted")
                info["chapter_to_missing"] += 1
            info["chapter_rels"] += 1
            recs.append(_rel("chap:" + fid, "MEMBER_OF_CHAPTER/1", a, to, "lab", dict(src, column="chapter_id"),
                             "exact id in memory_fragments.chapter_id", {"chapter_id": cid, "chapter_level": r.get("chapter_level")}))
        eid = r.get("encounter_id")
        if eid:
            enc[eid] = enc.get(eid, 0) + 1
            info["encounter_rels"] += 1
            recs.append(_rel("encr:" + fid, "IN_ENCOUNTER/1", a, "enc:" + str(eid), "lab", dict(src, column="encounter_id"),
                             "exact id in memory_fragments.encounter_id", {"encounter_id": eid}))
    blocks = [{"k": "block", "id": "enc:" + str(e), "t": "ENCOUNTER/1", "by": "script", "via": C.VIA, "visibility": "lab",
               "origin": "imported", "src": {"store": C.DB_STORE, "table": "memory_fragments", "column": "encounter_id"},
               "evidence": "a group named by its encounter_id; the members are the IN_ENCOUNTER rels", "body": {"encounter_id": e}}
              for e in sorted(enc, key=str)]
    info["encounter_groups"] = len(enc)
    return blocks + recs, info


def derived_to_json(view):
    """fragment id -> {"derived_from": [refs, strings only], "chapter_id": .., "encounter_id": ..} from the rels."""
    out = {}
    for rec in view.current.values():
        if view.kind.get(rec["id"]) != "rel":
            continue
        t = rec.get("t")
        if t == "DERIVED_FROM/1":
            out.setdefault(rec["from"][5:], {}).setdefault("derived_from", {})[rec["body"]["index"]] = rec["body"]["ref"]
        elif t == "MEMBER_OF_CHAPTER/1":
            out.setdefault(rec["from"][5:], {})["chapter_id"] = rec["body"]["chapter_id"]
        elif t == "IN_ENCOUNTER/1":
            out.setdefault(rec["from"][5:], {})["encounter_id"] = rec["body"]["encounter_id"]
    for d in out.values():
        if "derived_from" in d:
            d["derived_from"] = [d["derived_from"][k] for k in sorted(d["derived_from"])]
    return out


# ---------------------------------------------------------------- (3) memory_edge_flags
FLAG_COLS = ("edge_id", "flag", "reason", "flagged_at", "job")


def select_flags(conn):
    return [dict(zip(FLAG_COLS, r)) for r in conn.execute("SELECT %s FROM memory_edge_flags ORDER BY edge_id" % ",".join(FLAG_COLS))]


def attach_edge_flags(mrecs, flags):
    """Sets `flag` on the converted memory_edges rel of each flagged edge (in place). The rel's body stays the source row, so the
    memory_edges round trip is unchanged. -> info."""
    by_edge = {r["src"]["pk"]: r for r in mrecs if r.get("k") == "rel" and (r.get("src") or {}).get("table") == "memory_edges"}
    info = {"flag_rows": len(flags), "attached": 0, "edge_not_converted": 0}
    for f in flags:
        rec = by_edge.get(f["edge_id"])
        if rec is None:
            info["edge_not_converted"] += 1
            continue
        rec["flag"] = {k: f[k] for k in FLAG_COLS if k != "edge_id"}
        info["attached"] += 1
    return info


def flags_to_json(view):
    out = {}
    for rec in view.current.values():
        src = rec.get("src") or {}
        if "flag" in rec and src.get("table") == "memory_edges" and view.kind.get(rec["id"]) == "rel":
            d = {"edge_id": src["pk"]}
            d.update(rec["flag"])
            out[src["pk"]] = d
    return out


# ---------------------------------------------------------------- (4) co_recall_ledger
def read_ledger(path=LEDGER_SRC):
    """-> ([(lineno, row)] for every parsable JSON object line, [linenos of blank lines], [linenos that did not parse]). Read-only."""
    rows, blank, bad = [], [], []
    with open(path, encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            s = line.strip()
            if not s:
                blank.append(n)
                continue
            try:
                row = json.loads(s)
            except ValueError:
                bad.append(n)
                continue
            if isinstance(row, dict):
                rows.append((n, row))
            else:
                bad.append(n)
    return rows, blank, bad


def is_shadow_source(source):
    """The rule of core/memory_edges.py _is_shadow_source: a `source` string ending in "_shadow". Copied, not imported."""
    return isinstance(source, str) and source.endswith("_shadow")


def select_dream_sets(conn):
    """J-5212: {frozenset of fragment ids} = for each dream, the set of its `dreamt_from` edge destinations (dream -> fragment). Read-only."""
    by = {}
    for src, dst in conn.execute("SELECT src_id, dst_id FROM memory_edges WHERE edge_type='dreamt_from' AND dst_kind='fragment'"):
        by.setdefault(src, set()).add(dst)
    return {frozenset(v) for v in by.values() if v}


def serving_records(rows, have, book, dream_sets=None):
    """[(lineno, row)] -> (blocks, rels, info). One block per row (the row whole), one rel per id, in order.
    J-5212: with `dream_sets` (select_dream_sets), a row with source=dream whose ids set equals one dream's DREAMT_FROM set gets
    `copies: "DREAMT_FROM"` on its block, so the query door can leave it out (it duplicates the answer relation of dream questions)."""
    blocks, rels = [], []
    info = {"rows": len(rows), "shadow_rows": 0, "rows_with_ids": 0, "rows_no_ids": 0, "served_in_rels": 0, "ids_not_fragments": 0,
            "ids_not_list": 0, "distinct_ids": set(), "by_source": {}, "dream_rows": 0, "copies_dreamt_from": 0}
    for n, row in rows:
        sh = is_shadow_source(row.get("source"))
        info["shadow_rows"] += int(sh)
        s = row.get("source") if isinstance(row.get("source"), str) else "(none)"
        info["by_source"][s] = info["by_source"].get(s, 0) + 1
        bid = "serve:%d" % n
        rec = {"k": "block", "id": bid, "t": "SERVING/1", "by": "instrument", "via": C.VIA, "visibility": "lab", "origin": "imported",
               "shadow": sh, "src": {"store": LEDGER_STORE, "table": "co_recall_ledger", "pk": n}, "body": row}
        if isinstance(row.get("ts"), (int, float)):
            rec["times"] = {"experienced": row["ts"]}
        if row.get("source") == "dream":
            info["dream_rows"] += 1
            rids = row.get("ids")
            if dream_sets and isinstance(rids, list) and rids and all(isinstance(x, str) for x in rids) and frozenset(rids) in dream_sets:
                rec["copies"] = "DREAMT_FROM"
                info["copies_dreamt_from"] += 1
        blocks.append(rec)
        ids = row.get("ids")
        if not isinstance(ids, list):
            info["ids_not_list"] += 1
            continue
        info["rows_with_ids" if ids else "rows_no_ids"] += 1
        for i, fid in enumerate(ids):
            if not isinstance(fid, str):
                info["ids_not_list"] += 1
                continue
            info["distinct_ids"].add(fid)
            if fid not in have:
                info["ids_not_fragments"] += 1
                book.need("frag:" + fid, "fragment", fid, LEDGER_STORE, "named by a co_recall_ledger row; fragment row not converted")
            rels.append(_rel("served:%d:%d" % (n, i), "SERVED_IN/1", "frag:" + fid, bid, "lab",
                             {"store": LEDGER_STORE, "table": "co_recall_ledger", "pk": n}, "the id is in the row's ids list",
                             {"pos": i}, by="instrument"))
    info["served_in_rels"] = len(rels)
    info["distinct_ids"] = len(info["distinct_ids"])
    return blocks, rels, info


def serving_to_json(view):
    """line -> (row, shadow flag, ids read back from the rels in order)."""
    rows, served = {}, {}
    for rec in view.current.values():
        k = view.kind.get(rec["id"])
        if k == "block" and rec.get("t") == "SERVING/1":
            rows[rec["src"]["pk"]] = [rec["body"], rec.get("shadow")]
        elif k == "rel" and rec.get("t") == "SERVED_IN/1":
            served.setdefault(rec["to"], {})[rec["body"]["pos"]] = rec["from"][5:]
    out = {}
    for n, (body, sh) in rows.items():
        s = served.get("serve:%d" % n, {})
        out[n] = (body, sh, [s[p] for p in sorted(s)])
    return out


# ---------------------------------------------------------------- (5) activity_events (J-5224)
ACT_COLS = ("id", "ts", "action_type", "target", "fragment_id")


def select_activity(conn):
    """Every activity_events row as a dict, by id. Read-only."""
    return [dict(zip(ACT_COLS, r)) for r in conn.execute("SELECT %s FROM activity_events ORDER BY id" % ",".join(ACT_COLS))]


def activity_records(rows, have, book):
    """[row dict] -> (blocks, rels, info). One block per event, one ACTED_ON rel to the counter fragment (stubbed if not converted)."""
    blocks, rels = [], []
    info = {"events": len(rows), "counter_fragments": set(), "counter_not_converted": 0, "by_action": {}}
    for r in rows:
        bid = "act:%d" % r["id"]
        src = {"store": C.DB_STORE, "table": "activity_events", "pk": r["id"]}
        rec = {"k": "block", "id": bid, "t": "ACTIVITY/1", "by": "script", "via": C.VIA, "visibility": "lab", "origin": "imported",
               "src": src, "body": {"ts": r["ts"], "action_type": r["action_type"], "target": r["target"]}}
        if isinstance(r["ts"], (int, float)):
            rec["times"] = {"experienced": r["ts"]}
        blocks.append(rec)
        info["by_action"][r["action_type"]] = info["by_action"].get(r["action_type"], 0) + 1
        fid = r["fragment_id"]
        info["counter_fragments"].add(fid)
        if fid not in have:
            info["counter_not_converted"] += 1
            book.need("frag:" + fid, "fragment", fid, C.DB_STORE, "named by an activity_events row; fragment row not converted")
        rels.append(_rel("acted:%d" % r["id"], "ACTED_ON/1", bid, "frag:" + fid, "lab", src,
                         "the row's fragment_id column", {}))
    info["counter_fragments"] = len(info["counter_fragments"])
    return blocks, rels, info


def activity_to_json(view):
    """id -> row dict, read back from the blocks and rels."""
    out, to = {}, {}
    for rec in view.current.values():
        k = view.kind.get(rec["id"])
        if k == "block" and rec.get("t") == "ACTIVITY/1":
            out[rec["src"]["pk"]] = {"id": rec["src"]["pk"], **rec["body"]}
        elif k == "rel" and rec.get("t") == "ACTED_ON/1":
            to[rec["src"]["pk"]] = rec["to"][5:]
    for i, row in out.items():
        row["fragment_id"] = to.get(i)
    return out
