"""DuX1 projections (layer 3): one SQLite file of rebuildable indexes over a folder of volumes.

The projection is never the authority. It records which manifest run, last sequence number and digest of each
volume it was built from, and can be deleted and rebuilt at any time (build() always starts from nothing).

Tables: rec (by id, with byte offset; by time; by volume+seq; Du-side ordinal), edge (graph adjacency, both
directions, with the link's `ord` when it has one), body_ix (body keys a payload type declares indexed), fts_lab / fts_du (word index, FTS5 when available), meta.
"""
import json
import os
import sqlite3

import journal as J
import schema as S
import validate as V

NAME = "projection.sqlite"
PVERSION = 2
STATS_VERSION = 1
ENV_KEYS = ("k", "id", "t", "rev", "by", "status", "origin", "obs_status", "claim_status", "tier", "scale",
            "times")        # the envelope: answered from the index, never from the journal
TEXT_KEYS = ("content", "hypothesis", "name", "keywords", "felt", "description", "evidence")


def _text(rec):
    parts = []
    body = rec.get("body")
    if isinstance(body, dict):
        for k in TEXT_KEYS:
            if isinstance(body.get(k), str):
                parts.append(body[k])
    # J-4734: a tuple keeps its thought under body.own (the census head of the fragment, as the census wrote it)
    own = body.get("own") if rec.get("t") == "TUPLE/1" and isinstance(body, dict) else None
    if isinstance(own, dict) and isinstance(own.get("thought"), str):
        parts.append(own["thought"])
    if isinstance(rec.get("evidence"), str):
        parts.append(rec["evidence"])
    return " ".join(parts)


def _ts(rec):
    t = rec.get("times") or {}
    for k in ("event", "experienced", "interpretation", "recorded", "valid_from"):
        if isinstance(t.get(k), (int, float)):
            return float(t[k])
    return None


def has_fts5():
    try:
        c = sqlite3.connect(":memory:")
        c.execute("CREATE VIRTUAL TABLE t USING fts5(a)")
        c.close()
        return True
    except sqlite3.Error:
        return False


def build(folder, db_path=None, allow_damaged=False):
    """Build the projection from the committed journal. Refuses a folder that fails validation unless
    allow_damaged is set, in which case the projection is marked incomplete."""
    db_path = db_path or os.path.join(folder, NAME)
    rep = V.validate_dir(folder)
    if not rep.ok and not allow_damaged:
        raise RuntimeError("volumes fail validation; projection not built:\n" + rep.summary(5))
    view = J.load_view(folder)
    run = J.last_run(folder)
    tmp = db_path + ".building"
    for p in (tmp, db_path):
        if os.path.exists(p):
            os.remove(p)
    db = sqlite3.connect(tmp)
    db.executescript("""
        CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE rec(volume TEXT, seq INTEGER, id TEXT, k TEXT, t TEXT, by TEXT, vis TEXT, status TEXT,
                         ts REAL, off INTEGER, len INTEGER, current INTEGER, du_ord INTEGER, env TEXT,
                         PRIMARY KEY(volume, seq)) WITHOUT ROWID;
        CREATE TABLE tuple_ix(id TEXT PRIMARY KEY, scene TEXT, ostate TEXT, bstate TEXT, place TEXT,
                              standpoint TEXT, ts REAL) WITHOUT ROWID;
        CREATE TABLE scene_ix(scene TEXT, key TEXT, value TEXT);
        CREATE TABLE stats(volume TEXT PRIMARY KEY, body TEXT);
        CREATE TABLE edge(src TEXT, dst TEXT, rel_id TEXT, t TEXT, vis TEXT, status TEXT, by TEXT, tier TEXT,
                          to_rev INTEGER, to_vol TEXT, ord INTEGER, from_vol TEXT);
        CREATE TABLE body_ix(t TEXT, key TEXT, value TEXT, id TEXT, vis TEXT);
        CREATE TABLE rev_ix(id TEXT, rev INTEGER, volume TEXT, seq INTEGER, off INTEGER, len INTEGER, vis TEXT,
                            state TEXT);
    """)
    # effective visibility: a record Du may read must itself be `du`, and a relation or membership is `du`
    # only if everything it points at is also current and `du`. Decided here, once, before any traversal.
    def vis_of(rid):
        r = view.current.get(rid)
        return r.get("visibility", "lab") if r else "lab"
    eff = {}
    for rid, rec in view.current.items():
        v = rec.get("visibility", "lab")
        kind = view.kind.get(rid)
        if v == "du" and kind == "rel" and not (vis_of(rec["from"]) == "du" and vis_of(rec["to"]) == "du"):
            v = "lab"
        if v == "du" and kind == "member" and vis_of(rec["br"]) != "du":
            v = "lab"
        eff[rid] = v
    cur_line = {(r["_volume"], r["seq"]): rid for rid, r in view.current.items()}
    rows = []
    for vol, lines in view.lines.items():
        ordn = 0
        for seq, rid, k, off, ln, counted in lines:
            is_cur = 1 if cur_line.get((vol, seq)) == rid and counted else 0
            rec = view.current.get(rid) if is_cur else None
            vis = eff.get(rid, "lab") if is_cur else "lab"
            du_ord = None
            if is_cur and vis == "du":
                ordn += 1
                du_ord = ordn
            env = None
            if rec:
                env = {x: rec[x] for x in ENV_KEYS if x in rec}
                if env.get("k") == "rev":
                    env["k"] = rec.get("of_kind")
                env = json.dumps(env, ensure_ascii=False, separators=(",", ":"))
            rows.append((vol, seq, rid, k, (rec or {}).get("t"), (rec or {}).get("by"), vis,
                         (rec or {}).get("status"), _ts(rec) if rec else None, off, ln, is_cur, du_ord, env))
    db.executemany("INSERT INTO rec VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    # tuples and scenes: the relation "this tuple is in this scene" is given by a rule, so it is indexed here
    # and never stored pair by pair in the journal or in the edge table
    tix, six = [], []
    for rid, rec in view.current.items():
        if view.kind.get(rid) != "block":
            continue
        if rec["t"] == "TUPLE/1":
            b = rec["body"]
            sc = (view.current.get(b["scene"]) or {}).get("body") or {}
            tix.append((rid, b["scene"], b.get("objects_state"), b.get("body_state"), sc.get("place"),
                        sc.get("standpoint"), _ts(rec)))
        elif rec["t"] == "SCENE/1":
            for key, val in rec["body"].items():
                six.append((rid, key, val if isinstance(val, str) else json.dumps(val, ensure_ascii=False)))
    db.executemany("INSERT INTO tuple_ix VALUES(?,?,?,?,?,?,?)", tix)
    db.executemany("INSERT INTO scene_ix VALUES(?,?,?)", six)
    for vol, body in volume_stats(view).items():
        db.execute("INSERT INTO stats VALUES(?,?)", (vol, json.dumps(body, ensure_ascii=False)))
    edges = []
    for rid, rec in view.current.items():
        kind = view.kind.get(rid)
        if kind == "rel":
            edges.append((rec["from"], rec["to"], rid, rec["t"].split("/")[0], eff[rid], rec.get("status"),
                          rec.get("by"), rec.get("tier"), rec.get("to_rev"), rec.get("to_vol"), rec.get("ord"),
                          rec.get("from_vol")))
    for bid, members in view.members.items():
        b = view.current.get(bid)
        if b is None:
            continue
        for mid in members:
            vis = "du" if eff.get(bid) == "du" and eff.get(mid) == "du" else "lab"
            edges.append((mid, bid, bid, "MEMBER_OF", vis, b.get("status"), b.get("by"), None, None, None, None, None))
    db.executemany("INSERT INTO edge VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", edges)
    # body keys a PAYLOAD_TYPE record declares `indexed` (J-5385): one row per record and key, so a question can
    # group or count on them without opening a record. Only declared keys, only scalar values, value as text.
    declared = indexed_keys(view.current.values())
    own = declared.setdefault(J.OWN_TYPE, [])    # his own confidence is always findable by what it is about
    own += [k for k in ("target", "from_act") if k not in own]
    bix = []
    for rid, rec in view.current.items():
        keys = declared.get(rec.get("t"))
        if keys and isinstance(rec.get("body"), dict):
            for key in keys:
                val = rec["body"].get(key)
                if key in rec["body"] and (val is None or isinstance(val, (str, int, float, bool))):
                    bix.append((rec["t"], key, val if isinstance(val, str) else json.dumps(val), rid, eff[rid]))
    db.executemany("INSERT INTO body_ix VALUES(?,?,?,?,?)", bix)
    db.execute("INSERT INTO meta VALUES('indexed', ?)", (json.dumps(declared, ensure_ascii=False),))
    # every revision line of every id (sec 3.4b rule 3): a link that pins `to_rev` is served from here. `vis` is
    # the visibility that revision declared; `state` says whether it is the current one, an older one, or one
    # set aside by an undo.
    revs = []
    for rid, lst in view.revs.items():
        for rev, vol, seq, off, ln, vis, counted in lst:
            state = "quarantined" if not counted else "current" if cur_line.get((vol, seq)) == rid else "superseded"
            revs.append((rid, rev, vol, seq, off, ln, vis, state))
    db.executemany("INSERT INTO rev_ix VALUES(?,?,?,?,?,?,?,?)", revs)
    fts = has_fts5()
    for name in ("fts_lab", "fts_du"):
        if fts:
            db.execute("CREATE VIRTUAL TABLE %s USING fts5(id UNINDEXED, body)" % name)
        else:
            db.execute("CREATE TABLE %s(id TEXT, body TEXT)" % name)
    for rid, rec in view.current.items():
        text = _text(rec)
        if text:
            db.execute("INSERT INTO fts_lab VALUES(?,?)", (rid, text))
            if eff[rid] == "du":
                db.execute("INSERT INTO fts_du VALUES(?,?)", (rid, text))   # separate index: no hidden text
    db.executescript("""
        CREATE INDEX rec_id ON rec(id, current);
        CREATE INDEX rec_ts ON rec(ts) WHERE current = 1 AND ts IS NOT NULL;
        CREATE INDEX rec_du ON rec(volume, du_ord) WHERE du_ord IS NOT NULL;
        CREATE INDEX edge_src ON edge(src, vis);
        CREATE INDEX edge_dst ON edge(dst, vis);
        CREATE INDEX edge_rel ON edge(rel_id);
        CREATE INDEX body_ix_key ON body_ix(t, key, value);
        CREATE INDEX rev_id ON rev_ix(id, rev);
        CREATE INDEX tix_scene ON tuple_ix(scene, ts);
        CREATE INDEX tix_place ON tuple_ix(place, standpoint, ts);
        CREATE INDEX six_key ON scene_ix(key, value);
    """)
    schema_recs = [r for r in view.current.values() if r.get("_volume") == "schema"]
    cat = S.catalogue_from(schema_recs) if schema_recs else S.default_catalogue()
    db.execute("INSERT INTO meta VALUES('catalogue', ?)", (json.dumps(cat, ensure_ascii=False),))
    db.execute("INSERT INTO meta VALUES('catalogue_source', ?)",
               ("schema volume" if schema_recs else "built-in default (the folder has no schema volume)",))
    built = {"projection_version": PVERSION, "stats_version": STATS_VERSION, "fts5": fts, "run_id": run["run_id"],
             "complete": bool(rep.ok),
             "volumes": {n: {"last_seq": v["last_seq"], "sha256": v["sha256"]} for n, v in run["volumes"].items()},
             "issues_set_aside": len(view.issues)}
    db.execute("INSERT INTO meta VALUES('built_from', ?)", (json.dumps(built),))
    db.commit()
    db.close()
    os.replace(tmp, db_path)
    return {"records": len(rows), "current": sum(r[11] for r in rows), "edges": len(edges), "fts5": fts,
            "du_visible": sum(1 for r in rows if r[12] is not None)}


def indexed_keys(records):
    """Payload type `NAME/version` -> the body keys its PAYLOAD_TYPE record declares indexed (every version)."""
    out = {}
    for r in records:
        b = r.get("body")
        if r.get("t") == "PAYLOAD_TYPE/1" and isinstance(b, dict) and isinstance(b.get("indexed"), list):
            for ver in b.get("versions", [1]):
                out["%s/%s" % (b.get("name"), ver)] = [k for k in b["indexed"] if isinstance(k, str)]
    return out


def volume_stats(view):
    """The statistics view, one row per volume: derived, versioned, rebuilt with the projection. Lab-side only:
    a statistic about Du's own records is a readout (D-0434)."""
    out = {}
    for rid, rec in view.current.items():
        st = out.setdefault(rec["_volume"], {"stats_version": STATS_VERSION, "records": 0, "by_kind": {},
                                             "by_type": {}, "by_author": {}, "by_visibility": {},
                                             "time_range": None, "distinct": {}})
        st["records"] += 1
        for key, val in (("by_kind", view.kind.get(rid)), ("by_type", rec.get("t")), ("by_author", rec.get("by")),
                         ("by_visibility", rec.get("visibility"))):
            if val is not None:
                st[key][val] = st[key].get(val, 0) + 1
        ts = _ts(rec)
        if ts is not None:
            lo, hi = st["time_range"] or (ts, ts)
            st["time_range"] = [min(lo, ts), max(hi, ts)]
    for vol, st in out.items():
        st["seq_range"] = [1, view.last_seq.get(vol, 0)]
        st["lines_superseded_or_set_aside"] = view.last_seq.get(vol, 0) - st["records"]
    per_scene, values = {}, {}
    for rid, rec in view.current.items():
        if rec.get("t") == "TUPLE/1":
            per_scene[rec["body"]["scene"]] = per_scene.get(rec["body"]["scene"], 0) + 1
        elif rec.get("t") == "SCENE/1":
            for key, val in rec["body"].items():
                values.setdefault(key, set()).add(val if isinstance(val, (str, int, float)) or val is None
                                                  else json.dumps(val, ensure_ascii=False))
    if per_scene and "tuples" in out:
        n = sorted(per_scene.values())
        out["tuples"]["tuples_per_scene"] = {"scenes": len(n), "min": n[0], "median": n[len(n) // 2], "max": n[-1],
                                             "scenes_with_one_tuple": sum(1 for x in n if x == 1)}
        out["tuples"]["distinct"] = {k: len(v) for k, v in sorted(values.items())}
    return out


def built_from(db):
    row = db.execute("SELECT value FROM meta WHERE key='built_from'").fetchone()
    return json.loads(row[0]) if row else None


def is_stale(folder, built):
    """True when the journal has moved past what the projection was built from."""
    run = J.last_run(folder)
    if run is None or built is None:
        return True
    now = {n: {"last_seq": v["last_seq"], "sha256": v["sha256"]} for n, v in run["volumes"].items()}
    return now != built["volumes"]
