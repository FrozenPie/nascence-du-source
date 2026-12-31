"""Claim-like stores to claim dicts (plan section 2 item 1: a claim is a record that points back at its home row).

Each reader yields dicts with: store, kind, home (path, key, id), text, source, signals, extra, ts, and `_row`
(the home row, kept in memory for the join rules, never written). Nothing is moved or changed in the home store.
Store list and file:line of each writer: docs/reviews/knowledge_census_2026-12-11.md section 1.
"""
import hashlib
import json
import math
import re

SAFE_ID = re.compile(r"^[A-Za-z0-9_.\-:]{1,80}$")
VECTOR_KEYS = ("centroid", "recent_vecs", "toks", "embedding", "last_synthesis_emb")

# origin (and source_type) of a memory fragment that is itself claim-like -> claim kind
FRAGMENT_KINDS = (("consolidation", None, "wisdom"), ("gist", None, "gist"), ("understanding", None, "understanding"),
                  ("standing_insight", None, "standing_insight"),
                  ("understanding_from_guidance", None, "guidance_understanding"), ("study", "study_note", "study_note"))


def safe_local(home_id):
    """The local part of a record id for a home id. A home id with spaces or odd characters is hashed."""
    s = str(home_id)
    return s if SAFE_ID.match(s) else "h-" + hashlib.sha1(s.encode("utf-8")).hexdigest()[:16]


def claim_id(store, home_id):
    return "claim:%s:%s" % (store, safe_local(home_id))


def clean(v):
    """Make a value storable by the N1 writer: no null, no non-finite number, no integer above 2^53, no vectors."""
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if k in VECTOR_KEYS:
                continue
            x = clean(x)
            if x is not None:
                out[str(k)] = x
        return out
    if isinstance(v, (list, tuple)):
        return [x for x in (clean(x) for x in v) if x is not None]
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return v
    if isinstance(v, int):
        return v if abs(v) <= 2 ** 53 else str(v)
    if isinstance(v, float):
        return v if math.isfinite(v) else None
    return str(v)


def _pick(row, names):
    return {n: row[n] for n in names if row.get(n) is not None}


def _claim(store, kind, path, key, home_id, text, row, source=None, signals=None, extra=None, ts=None):
    return {"store": store, "kind": kind, "home": {"path": path, "key": key, "id": str(home_id)},
            "text": text or "", "source": source or {}, "signals": signals or {}, "extra": extra or {},
            "ts": ts, "_row": row}


def hypotheses(st):
    ws = st.json("world_substrate.json", {}) or {}
    for oid, o in ws.items():
        if not isinstance(o, dict):
            continue
        obs = {x.get("observation_id"): x for x in o.get("observations") or [] if isinstance(x, dict)}
        for inf in o.get("inferences") or []:
            sup = [s for s in inf.get("supporting_observations") or [] if isinstance(s, str)]
            c = _claim("hypotheses", "hypothesis", "data/world_substrate.json", "%s/inferences/inference_id" % oid,
                       inf.get("inference_id"), inf.get("hypothesis"), inf,
                       source={"origin": "own_inference", "object_id": oid},
                       signals=_pick(inf, ("confidence", "outcome", "superseded_by")),
                       extra={"supporting_observations": sup}, ts=inf.get("timestamp"))
            c["_obs_ts"] = {s: obs[s].get("timestamp") for s in sup if s in obs}
            yield c


def stands(st):
    for s in st.json("commitment_active.json", []) or []:
        yield _claim("stands", "stand", "data/commitment_active.json", "id", s.get("id"), s.get("statement"), s,
                     source=_pick(s, ("cycle_id",)),
                     signals=_pick(s, ("held_since", "scans", "load_bearing", "reaffirmed", "drop_denied")),
                     extra=_pick(s, ("scope",)), ts=s.get("held_since"))


def guidance(st):
    for g in st.json("guidance_beliefs.json", []) or []:
        sig = _pick(g, ("confidence", "entrenchment", "corroboration_count", "status", "materialized",
                        "superseded_by", "first_ts", "last_ts"))
        sig["conflict_count"] = len(g.get("conflict_history") or [])
        yield _claim("guidance", "guidance_belief", "data/guidance_beliefs.json", "id", g.get("id"),
                     g.get("principle"), g, source={"name": g.get("source")} if g.get("source") else {},
                     signals=sig, extra=_pick(g, ("why", "scope", "domain", "captures")), ts=g.get("first_ts"))


def estate(st):
    j = st.json("identity_estate.json", {}) or {}
    for n in j.get("nodes") or []:
        yield _claim("estate", "estate_node", "data/identity_estate.json", "nodes/id", n.get("id"), n.get("text"), n,
                     source={"name": n.get("source")} if n.get("source") else {},
                     signals=_pick(n, ("weight", "first_ts", "last_ts", "tier")),
                     extra=_pick(n, ("type", "evidence", "parent_id", "children")), ts=n.get("first_ts"))


def procedures(st):
    j = st.json("procedures.json", {}) or {}
    rows = j.get("procedures") if isinstance(j, dict) else j
    rows = list(rows.values()) if isinstance(rows, dict) else rows or []
    for p in rows:
        sig = _pick(p, ("rung", "confidence", "durability", "successes", "failures", "docks", "held_since",
                        "last_outcome", "last_reinforced"))
        sig["evidence_count"] = len(p.get("evidence") or [])
        sig["days_ok_count"] = len(p.get("days_ok") or [])
        yield _claim("procedures", "procedure", "data/procedures.json", "procedures/key", p.get("key"),
                     p.get("statement"), p, signals=sig,
                     extra=_pick(p, ("scope", "why_I_hold_it", "name", "places", "evidence", "defeaters")),
                     ts=p.get("held_since"))


def capabilities(st):
    j = st.json("capability_beliefs.json", {}) or {}
    for dom, b in j.items():
        if not isinstance(b, dict):
            continue
        sig = {k: v for k, v in b.items() if isinstance(v, (int, float, str, bool)) and v is not None}
        sig["calib_pairs_count"] = len(b.get("calib_pairs") or [])
        yield _claim("capabilities", "capability_belief", "data/capability_beliefs.json", "(domain key)", dom, "", b,
                     signals=sig, extra={"domain": dom}, ts=b.get("last_tested"))


def frontier_findings(st):
    j = st.json("frontier.json", {}) or {}
    for q in j.get("questions") or []:
        if not q.get("finding"):
            continue
        src = _pick(q, ("source",))
        if isinstance(q.get("asked_by"), dict) and q["asked_by"]:
            src["asked_by"] = q["asked_by"]
        yield _claim("frontier", "frontier_finding", "data/frontier.json", "questions/id", q.get("id"),
                     q.get("finding"), q, source=src,
                     signals=_pick(q, ("encounters", "offers", "status", "resolved_how", "finding_ts", "born")),
                     extra=_pick(q, ("q", "finding_title", "kind")), ts=q.get("finding_ts"))


def pursuits(st):
    for p in st.json("pursuits_active.json", []) or []:
        yield _claim("pursuits", "pursuit", "data/pursuits_active.json", "id", p.get("id"), p.get("standing"), p,
                     source=_pick(p, ("open_source", "cycle_id")),
                     signals=_pick(p, ("advances", "restates", "coheres", "scatters", "heat", "status", "born",
                                       "last_touched")),
                     extra=_pick(p, ("question", "about", "established", "open", "question_kind", "cycle_ids")),
                     ts=p.get("born"))


def theme_stances(st):
    if not st.has_table("memory_themes"):
        return
    for tid, name, stance, evo, n, upd, members in st.q(
            "select theme_id,theme_name,current_stance,evolution,epoch_count,last_updated,member_epoch_ids "
            "from memory_themes where current_stance is not null and current_stance<>''"):
        try:
            mem = [m for m in json.loads(members or "[]") if isinstance(m, str)]
        except ValueError:
            mem = []
        row = {"theme_id": tid, "theme_name": name, "evolution": evo, "member_epoch_ids": mem}
        yield _claim("themes", "theme_stance", "data/memory/nascence.db#memory_themes", "theme_id", tid, stance, row,
                     signals={k: v for k, v in (("epoch_count", n), ("last_updated", upd)) if v is not None},
                     extra={"theme_name": name, "evolution": evo, "member_epoch_ids": mem}, ts=upd)


def fragment_claims(st):
    """Memory fragments that are themselves claim-like (wisdoms, gists, understandings, study notes)."""
    if not st.has_table("memory_fragments"):
        return
    srec = {}
    if st.has_table("source_state"):
        for i, writer, kind, state, conf in st.q(
                "select id,writer,source_kind,state,confidence from source_state where kind='fragment'"):
            srec[i] = {k: v for k, v in (("writer", writer), ("source_kind", kind), ("state", state),
                                         ("record_confidence", conf)) if v is not None}
    for origin, stype, kind in FRAGMENT_KINDS:
        sql = ("select fragment_id,content,timestamp,origin,source_type,source_id,encounter_id,source_pass,"
               "importance,abstraction_level,grounding,derived_from,replay_count from memory_fragments where origin=?")
        args = [origin]
        if stype is not None:
            sql += " and source_type=?"
            args.append(stype)
        for fid, content, ts, org, sty, sid, enc, spass, imp, lvl, grd, der, replays in st.q(sql, args):
            src = {k: v for k, v in (("origin", org), ("source_type", sty), ("source_id", sid),
                                     ("encounter_id", enc)) if v is not None}
            if fid in srec:
                src["source_record"] = srec[fid]
            sig = {k: v for k, v in (("source_pass", spass), ("importance", imp), ("abstraction_level", lvl),
                                     ("grounding", grd), ("replay_count", replays or None)) if v is not None}
            row = {"fragment_id": fid, "derived_from": der, "encounter_id": enc, "source_id": sid}
            c = _claim("fragments", kind, "data/memory/nascence.db#memory_fragments", "fragment_id", fid, content,
                       row, source=src, signals=sig, ts=ts)
            c["_fragment_id"] = fid
            yield c


READERS = (hypotheses, stands, guidance, estate, fragment_claims, procedures, capabilities, frontier_findings,
           pursuits, theme_stances)


def all_claims(st):
    """Every claim, with its record id set. A home id seen twice in one store gets `~n` and is counted."""
    seen, dupes = {}, 0
    out = []
    for reader in READERS:
        for c in reader(st):
            if c["home"]["id"] in ("", "None"):
                continue
            cid = claim_id(c["store"], c["home"]["id"])
            if cid in seen:
                seen[cid] += 1
                dupes += 1
                cid = "%s~%d" % (cid, seen[cid])
            else:
                seen[cid] = 1
            c["id"] = cid
            out.append(c)
    return out, dupes


def claim_record(c, env):
    """The N1 block for one claim: type CLAIM/1, pointing back at its home row."""
    body = {"kind": c["kind"], "store": c["store"], "home": c["home"], "text": c["text"]}
    for k in ("source", "signals", "extra"):
        v = clean(c[k])
        if v:
            body[k] = v
    if c.get("ts") is not None and isinstance(c["ts"], (int, float)) and math.isfinite(c["ts"]):
        body["home_ts"] = c["ts"]
    rec = {"k": "block", "id": c["id"], "t": "CLAIM/1", "rev": 1, "body": body,
           "src": "%s#%s=%s" % (c["home"]["path"], c["home"]["key"], c["home"]["id"])}
    rec.update(env)
    return rec
