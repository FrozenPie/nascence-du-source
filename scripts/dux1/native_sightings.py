"""DuX1 native writer #1 (lab only; nothing in Du reads this; founder purpose 2026-11-30: a tool that lets us WRITE and LINK
things no old store could hold: knowledge, confidence, relationships).

What no old store can say about a cat sighting: "this sighting may have been tom; one method says so, another is silent, here is why,
and nobody averaged them". The old ledger keeps one label, or none. Here one sighting is five kinds of record:

  ENTITY/1   a cat (`ent:cat:tom`, `ent:cat:grey`): a thing sightings can be about.
  SIGHTING/1 one look row, whole (the world's observation as the ledger wrote it). Never changed by anything below.
  CLAIM/1    a proposition about it ("the cat in this sighting was tom"), claim_status proposed, never established by us.
  ASSESS/1   ONE method's reading of ONE claim: method, version, outcome (supports | against | no_evidence), what kind of number,
             and the evidence ids. Many sit on one claim and are never averaged (plan sec 3.5).
  rels       ABOUT (claim -> entity), ASSESSES (assess -> claim), SUPPORTS (sighting -> claim, status candidate).

Methods here are Claude's rules, not the founder's, and are written `by: script`, status `candidate` (validator V12):
  text_cue_v1       the ledger's own label (core/cat_referent.py classify, a regex over the thought's words).
  visit_window_v1   the look's time falls inside a logged tom visit (visit_begin..visit_end in cat_tom_ledger.jsonl).
                    A look OUTSIDE every window is `no_evidence`, never `against`: the windows come from the same writer as the
                    visits, so silence is not absence (J-5223, F-6100).

`build(...)` is pure (rows in, records out) so it is tested on synthetic rows. `main` reads the real ledgers read-only and writes a
lab folder. No core import.
"""
import json
import os
import sys

import convert as C
import journal as J

NEW_TYPES = ("ENTITY", "SIGHTING", "CLAIM", "ASSESS", "ABOUT", "ASSESSES")
REF_SRC = os.path.join(C.REPO, "data", "cat_referent_ledger.jsonl")
TOM_SRC = os.path.join(C.REPO, "data", "cat_tom_ledger.jsonl")
METHODS = {"text_cue_v1": "ledger label from core/cat_referent.py classify (regex over wording)",
           "visit_window_v1": "look time inside a logged tom visit window (visit_begin..visit_end)"}
CATS = ("tom", "grey")


def register():
    for n in NEW_TYPES:
        J.register_type(n, 1)


def unregister():
    for n in NEW_TYPES:
        J.TYPES.pop(n, None)


def read_jsonl(path):
    """[(line number, row)]; a line that is not JSON is skipped, counted by the caller from the gap."""
    out = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                out.append((n, row))
    return out


def tom_windows(tom_rows):
    """visit_begin .. next visit_end, in order. A begin with no end yet is open (end None)."""
    wins, begin = [], None
    for _n, r in sorted(tom_rows, key=lambda x: x[1].get("ts") or 0):
        k = r.get("kind")
        if k == "visit_begin" and isinstance(r.get("ts"), (int, float)):
            begin = r["ts"]
        elif k == "visit_end" and begin is not None and isinstance(r.get("ts"), (int, float)):
            wins.append((begin, r["ts"]))
            begin = None
    if begin is not None:
        wins.append((begin, None))
    return wins


def in_window(ts, wins):
    return any(a <= ts and (b is None or ts <= b) for a, b in wins)


def _rec(rid, t, by, body, vis="lab", **kw):
    r = {"k": "block", "id": rid, "t": t, "by": by, "via": C.VIA, "visibility": vis, "origin": kw.pop("origin", "imported"), "body": body}
    r.update(kw)
    return r


def _rel(rid, t, a, b, by, evidence, status="candidate", body=None):
    return {"k": "rel", "id": rid, "t": t, "by": by, "via": C.VIA, "visibility": "lab", "origin": "inferred", "tier": "asserted",
            "status": status, "from": a, "to": b, "evidence": evidence, "body": body or {}}


def build(ref_rows, tom_rows, sources=("look",)):
    """[(line, ledger row)] x [(line, tom row)] -> (blocks, rels, info). One sighting per row whose source is in `sources`."""
    wins = tom_windows(tom_rows)
    blocks, rels = [], []
    for name in CATS:
        blocks.append(_rec("ent:cat:" + name, "ENTITY/1", "script", {"kind": "cat", "name": name,
                           "note": "an entity the cat ledgers name; no world truth is claimed here"},
                           src={"store": "data/cat_referent_ledger.jsonl", "note": "named by the ledger's which field"}))
    info = {"sightings": 0, "claims": 0, "assess": 0, "outcomes": {}, "per_claim": {}}
    for n, row in ref_rows:
        if row.get("source") not in sources or not isinstance(row.get("ts"), (int, float)):
            continue
        ts = row["ts"]
        sid = "sight:%d" % n
        src = {"store": "data/cat_referent_ledger.jsonl", "line": n}
        blocks.append(_rec(sid, "SIGHTING/1", "instrument", {"source": row.get("source"), "text": row.get("text"),
                           "place": row.get("place"), "which": row.get("which")}, src=src, times={"experienced": ts}))
        info["sightings"] += 1
        cid = "claim:%s:tom" % sid
        blocks.append(_rec(cid, "CLAIM/1", "script", {"proposition": "the cat in this sighting was tom", "subject": "ent:cat:tom",
                           "about": sid}, origin="inferred", status="candidate", claim_status="proposed", src=src))
        rels.append(_rel("about:" + cid, "ABOUT/1", cid, "ent:cat:tom", "script", "the claim names tom"))
        rels.append(_rel("sup:%s" % cid, "SUPPORTS/1", sid, cid, "script", "the sighting is the thing the claim is about"))
        info["claims"] += 1
        which = row.get("which")
        outs = {}
        outs["text_cue_v1"] = ("supports" if which == "tom" else "against" if which == "grey" else "no_evidence",
                               "label=%r" % which, [sid])
        inside = in_window(ts, wins)
        outs["visit_window_v1"] = ("supports" if inside else "no_evidence",
                                   "inside a logged tom visit" if inside else "outside every logged visit (silence, not absence)", [sid])
        got = {}
        for m, (outcome, why, ev) in outs.items():
            aid = "asx:%s:%s" % (m, sid)
            blocks.append(_rec(aid, "ASSESS/1", "script", {"claim": cid, "dimension": "identity", "method": m,
                               "method_version": 1, "method_note": METHODS[m], "outcome": outcome, "why": why,
                               "number_kind": "categorical", "n": 1, "calibrated": False, "evidence": ev},
                               origin="inferred", status="candidate", src=src))
            rels.append(_rel("asx:%s:%s" % (m, cid), "ASSESSES/1", aid, cid, "script", "one method's reading of this claim"))
            info["assess"] += 1
            info["outcomes"][(m, outcome)] = info["outcomes"].get((m, outcome), 0) + 1
            got[m] = outcome
        info["per_claim"][cid] = got
    return blocks, rels, info


def to_view_rows(view):
    """claim id -> {method: outcome} read back from the journal view (the round trip of the assessments)."""
    out = {}
    for rec in view.current.values():
        if view.kind.get(rec["id"]) == "block" and rec.get("t") == "ASSESS/1":
            out.setdefault(rec["body"]["claim"], {})[rec["body"]["method"]] = rec["body"]["outcome"]
    return out


def agreement(per_claim):
    """How the methods stand per claim, with nothing averaged: the table a single label could never give."""
    tab = {"corroborated (both support)": 0, "single method supports (the other silent)": 0, "contradicted (one supports, one against)": 0,
           "against only": 0, "no method has evidence": 0}
    for got in per_claim.values():
        s = [m for m, o in got.items() if o == "supports"]
        a = [m for m, o in got.items() if o == "against"]
        if s and a:
            tab["contradicted (one supports, one against)"] += 1
        elif len(s) >= 2:
            tab["corroborated (both support)"] += 1
        elif s:
            tab["single method supports (the other silent)"] += 1
        elif a:
            tab["against only"] += 1
        else:
            tab["no method has evidence"] += 1
    return tab


def main(out, ref=REF_SRC, tom=TOM_SRC):
    import projection as P
    import validate as V
    register()
    try:
        blocks, rels, info = build(read_jsonl(ref), read_jsonl(tom))
        os.makedirs(out, exist_ok=True)
        srcs = {"cat_referent_ledger": {"store": "data/cat_referent_ledger.jsonl"}, "cat_tom_ledger": {"store": "data/cat_tom_ledger.jsonl"}}
        J.run_conversion(out, "native-sightings-1", {"native": blocks + rels}, srcs, ["native"], owner_prefix="to_dux1/")
        rep = V.validate_dir(out)
        P.build(out)
        view = J.load_view(out)
        back = to_view_rows(view)
        res = {"validator_ok": rep.ok, "errors": len(rep.errors), "sightings": info["sightings"], "assess": info["assess"],
               "outcomes": {"%s:%s" % k: v for k, v in sorted(info["outcomes"].items())}, "agreement": agreement(info["per_claim"]),
               "round_trip_equal": back == info["per_claim"]}
        return res
    finally:
        unregister()


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1]), indent=1))
