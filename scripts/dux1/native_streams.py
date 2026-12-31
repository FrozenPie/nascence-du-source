"""DuX1 native writer #2: the factory flow investigation as records (lab only; nothing in Du reads this; no model calls).

Source (read-only): the stream traces under docs/reviews/factory_flow (61 streams, 32 percept line families, 54 judge
charters, 232 proposed changes) and the older census under docs/staged (148 prompts, 98 scripts, 44 destinations).

Three volumes, one writer each (jsondu sec 3.4b, D-1192: a link lives in the volume of whoever asserts it and names
the volume its target lives in):

  schema          PAYLOAD_TYPE, KIND_OWNER, REL_TYPE and QUESTION records, only for types that have rows (rows first)
  factory_map     what the tracing agents and the census say exists:
                    FACTORY       one per prompt id (`fac:P-0038`) or per script name (`fac:s:<slug>`); one id however many
                                  streams name it. Body keeps every spelling seen and the census row whole.
                    DESTINATION   one per destination name, with the census row when the census has one
                    STREAM        one per stream object (purpose, arrives_today, surplus, flow_volume, unverified)
                    HOP           one per hop: order, receives, adds, product, goes_to, the factory text as written
                    LOSS          one per `drops_or_cuts` entry (what, file_line, how)
                    NEED          one per `optimal_need` entry
                    MISSING       one per `missing_at_destination` entry (info, exists_where, why_not_arriving)
                    PERCEPT_LINE  one per percept line family
                    FILE          one per source file a hop's file_line names
                  links: INTO (stream -> destination), HOP_OF, RUNS_AT (hop -> factory), LOST_AT (loss -> hop),
                         NEED_OF, MISSING_AT, IN_FILE (hop -> file)
  factory_review  what was JUDGED about the map. Nothing here overwrites a field on a factory:
                    BREACH   kind `assess`: one per principle breach. rater = the tracing agent, method = code reading,
                             confidence = the stream's own `confidence`
                    CHARTER  kind `assess`: one per judge charter, about one factory
                    CHANGE   one per proposed change (the CHANGES.jsonl row whole)
                    PRINCIPLE one per principle the keyword rule below recognises (the rule is Claude's, a candidate)
                  links, all into factory_map (`to_vol`): BREACH_ON (breach -> stream), BREACH_AT (breach -> factory,
                         INFERRED from file:line overlap with a hop), CHARTER_OF, CHANGES (change -> factory),
                         PROPOSED_FOR (change -> stream), TOUCHES (change -> file); and CITES (-> principle) in-volume.

The review volume is written BEFORE the map volume, so every one of its links is first "not yet written" (rule 5).
A change that touches a file no hop names stays unresolved: the map never traced that file.

J-5385 (format gaps the first run found):
  identity   a MAY_BE_SAME/1 assessment (review volume) says two FACTORY records may be one factory, with an ALIAS
             link to the spelling and a CANONICAL link to the record it may be. Rule same_symbol_v1 (Claude's, a
             candidate): script factories whose name holds exactly one code symbol, the same one. No FACTORY record
             is changed or merged; the door resolves through the claims and says so.
  order      HOP_OF, LOST_AT, NEED_OF, MISSING_AT and BREACH_ON carry `ord`.
  several    a STANDS_FOR/1 assessment (review volume) says one FACTORY record stands for several stations, with a
             COMPOSITE link to it and a PART link to each station (`ord` on the parts). This writer makes none;
             scripts/dux1/stands_claims.py holds a reader's. Declared in the schema volume only when rows exist.
  indexed    INDEXED lists the body keys each payload type declares in the schema volume.
  assess     every assessment names rater, method and target (`target_vol` when the target is in the map).
  author     BREACH and CHARTER are `by: agent` (an agent read the code and judged); the rest is `by: script`.

Visibility lab, status candidate. Text is stored whole. `build` is pure.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import journal as J          # noqa: E402

# DUX1_REPO: run this code from another checkout (a worktree) against the tree that holds docs/lab
REPO = os.path.abspath(os.environ.get("DUX1_REPO") or os.path.dirname(os.path.dirname(HERE)))
FLOW = os.path.join(REPO, "docs", "reviews", "factory_flow")
STAGED = os.path.join(REPO, "docs", "staged")
OUT = os.path.join(REPO, "docs", "lab", "dux1_streams_data")
MAP, REVIEW, SCHEMA = "factory_map", "factory_review", "schema"
VIA = {SCHEMA: "streams_schema/1", MAP: "factory_map_writer/1", REVIEW: "factory_review_writer/1"}
PID = re.compile(r"P-\d{4}")
PATH = re.compile(r"[A-Za-z_][\w./-]*\.(?:py|jsonl|json|md|ps1|txt|yaml|toml)\b")
LINEREF = re.compile(r"([A-Za-z_][\w./-]*\.\w+)?:(\d+)(?:-(\d+))?")
CHANGE_EXTRA = ("src", "group", "destination", "cid")       # what CHANGES.jsonl adds to a stream's change object

# name -> (inverse, from kind, to kind, owning volume). Declared in the schema volume only when rows exist.
RELS = {
    "INTO": ("FED_BY", MAP), "HOP_OF": ("HAS_HOP", MAP), "RUNS_AT": ("RUNS_HOP", MAP), "LOST_AT": ("LOSES", MAP),
    "NEED_OF": ("NEEDS", MAP), "MISSING_AT": ("LACKS", MAP), "IN_FILE": ("HOLDS_HOP", MAP),
    "BREACH_ON": ("BREACHED_BY", REVIEW), "BREACH_AT": ("SITE_OF_BREACH", REVIEW), "CITES": ("CITED_BY", REVIEW),
    "CHARTER_OF": ("HAS_CHARTER", REVIEW), "CHANGES": ("CHANGED_BY", REVIEW), "PROPOSED_FOR": ("HAS_PROPOSAL", REVIEW),
    "TOUCHES": ("TOUCHED_BY", REVIEW), "ALIAS": ("HAS_ALIAS_CLAIM", REVIEW), "CANONICAL": ("CANONICAL_IN", REVIEW),
    "COMPOSITE": ("HAS_STANDS_CLAIM", REVIEW), "PART": ("PART_IN", REVIEW),
    # written by factory_rulings.py, not by this writer (declared only when rows exist, like the rest)
    "DOUBTS": ("DOUBTED_BY", REVIEW), "PART_OF": ("HAS_PART", MAP),
}
BLOCKS = {"FACTORY": MAP, "DESTINATION": MAP, "STREAM": MAP, "HOP": MAP, "LOSS": MAP, "NEED": MAP, "MISSING": MAP,
          "PERCEPT_LINE": MAP, "FILE": MAP, "BREACH": REVIEW, "CHARTER": REVIEW, "CHANGE": REVIEW, "PRINCIPLE": REVIEW,
          "MAY_BE_SAME": REVIEW, "STANDS_FOR": REVIEW, "DOUBT": REVIEW}
# body keys each payload type declares indexed (schema volume): the projection can then group on them
INDEXED = {"LOSS": ["how"], "CHANGE": ["needs_founder", "kind", "size"], "BREACH": ["confidence"],
           "MAY_BE_SAME": ["method", "confidence"], "FACTORY": ["kind"],
           "STANDS_FOR": ["mode", "method", "confidence"], "DOUBT": ["method", "confidence"]}
# a code symbol inside a free-text factory name: a dotted name, a _private name, or a snake_case name
SYMBOL = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+|\b_\w+|\b[a-z]\w*_\w+")
SAME_METHOD = "same_symbol_v1"
# D-1227: a function station has its own id space, so a prose or census name can never fall on a function's id.
# The id keeps the symbol as written (dots and case): `slug` drops every mark, which is how the collision arose.
# This writer's own ids are not changed here (a rebuild would tombstone, not revise); factory_rulings.py re-keys.
FN = "fac:fn:"
FUNCTION_NAME = re.compile(r"(?:[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+|_\w+|[a-z]\w*_\w+)(?:\(\))?")
# keyword rule v1 (Claude's, not the founder's): which principle a free-text `principle` field cites. Several may match.
PRINCIPLES = [
    ("no_cut", "Text that reaches a model is never cut", ("never cut", "is never cut")),
    ("first_person", "Du's own systems speak in first person", ("first person",)),
    ("world_never_leads", "World answers, never leads", ("never leads",)),
    ("judge_never_feeds", "A judge never feeds Du's chain", ("judge never feeds", "decoupled judge", "a judge decides")),
    ("d1191_labelled", "D-1191: outside or model-authored text only labelled with source and confidence",
     ("d-1191", "model-authored", "model text standing in")),
    ("nothing_is_fact", "Nothing is a fact for Du: source and confidence on everything", ("nothing is a fact",)),
    ("d0434_no_readout", "D-0434: no readout; he learns he is wrong only by consequence",
     ("d-0434", "readout", "only by consequence")),
    ("own_acts", "World truth reaches Du only through his own intentional acts",
     ("own intentional acts", "through his own acts", "hidden world truth")),
    ("frozen_functions", "_think and _run_cycle_impl are frozen", ("_think",)),
]
OTHER = ("other", "no rule of keyword rule v1 matched; the breach record holds the principle text whole", ())


def read_jsonl(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


def load_sources(flow=FLOW, staged=STAGED):
    """Everything the writer reads, as plain rows. Census files end in a `summary` row, which is left out."""
    streams = []
    for p in sorted(glob.glob(os.path.join(flow, "streams", "*.jsonl"))):
        group = os.path.splitext(os.path.basename(p))[0]
        if group == "percepts_lines":
            continue
        streams += [(group, r) for r in read_jsonl(p)]
    charters = []
    for name in ("charters_A", "charters_B"):
        charters += [(name, r) for r in read_jsonl(os.path.join(flow, "charters", name + ".jsonl"))]
    return {"streams": streams,
            "plines": read_jsonl(os.path.join(flow, "streams", "percepts_lines.jsonl")),
            "charters": charters,
            "changes": read_jsonl(os.path.join(flow, "CHANGES.jsonl")),
            "prompts": [r for r in read_jsonl(os.path.join(staged, "prompt_flow_map.jsonl")) if "id" in r],
            "scripts": [r for r in read_jsonl(os.path.join(staged, "factory_census_scripts.jsonl")) if "factory" in r],
            "dests": [r for r in read_jsonl(os.path.join(staged, "factory_census_destinations.jsonl"))
                      if "destination" in r]}


def norm(text):
    return " ".join(str(text).casefold().split())


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", norm(text)).strip("_") or "x"


def dest_id(name):
    return name if str(name).startswith("dest:") else "dest:" + slug(name)


def file_id(path):
    return path if str(path).startswith("file:") else "file:" + str(path).replace("\\", "/")


def is_function_name(text):
    """True when a factory name is exactly one code symbol and nothing else (`dispatch.dispatch`, `_route_act`,
    `store_fragment`). A name with a space, a bracket note or two symbols is prose and is not a function name."""
    return FUNCTION_NAME.fullmatch(str(text).strip()) is not None


def fn_id(symbol):
    """The id of a function station (D-1227): `fac:fn:` and the symbol as written, without a trailing `()`."""
    sym = str(symbol).strip()
    return sym if sym.startswith(FN) else FN + (sym[:-2] if sym.endswith("()") else sym)


def factory_ids(text):
    """The factory ids a free-text factory name stands for: every prompt id in it, else one script id for the name."""
    pids = []
    for p in PID.findall(str(text)):
        if p not in pids:
            pids.append(p)
    return ["fac:" + p for p in pids] if pids else ["fac:s:" + slug(text)]


def line_refs(text):
    """[(path, first line, last line)] in a file_line string. `:1125` with no path inherits the path before it."""
    out, last = [], None
    for path, a, b in LINEREF.findall(str(text)):
        last = path or last
        if last:
            out.append((last.replace("\\", "/"), int(a), int(b or a)))
    return out


def cited(text):
    low = norm(text)
    keys = [k for k, _name, words in PRINCIPLES if any(w in low for w in words)]
    return keys or [OTHER[0]]


def _blk(vol, rid, t, body, k="block", by="script", **kw):
    r = {"k": k, "id": rid, "t": t + "/1", "by": by, "via": VIA[vol], "visibility": "lab", "status": "candidate",
         "origin": "imported", "body": body}
    r.update(kw)
    return r


def same_symbol_groups(fac):
    """Rule same_symbol_v1: script factories whose name holds exactly one code symbol, grouped by that symbol.
    -> [(symbol, canonical id, [alias ids])]. The canonical one is the factory named by the bare symbol when there
    is one, else the shortest name. A name with two symbols, or none, is in no group: the rule does not guess."""
    groups = {}
    for fid, f in fac.items():
        if f["kind"] != "script" or not f["names"]:
            continue
        syms = list(dict.fromkeys(SYMBOL.findall(f["names"][0])))
        if len(syms) == 1:
            groups.setdefault(syms[0], []).append(fid)
    out = []
    for sym, fids in sorted(groups.items()):
        if len(fids) > 1:
            fids.sort(key=lambda x: (fac[x]["names"][0] != sym, len(fac[x]["names"][0]), x))
            out.append((sym, fids[0], fids[1:]))
    return out


def _rel(vol, t, a, b, evidence, to_vol=None, origin="imported", ord=None):
    r = {"k": "rel", "id": "%s:%s>%s" % (t.lower(), a, b), "t": t + "/1", "by": "script", "via": VIA[vol],
         "visibility": "lab", "status": "candidate", "origin": origin, "tier": "asserted", "from": a, "to": b,
         "evidence": evidence, "body": {}}
    if to_vol is not None:
        r["to_vol"] = to_vol
    if ord is not None:
        r["ord"] = ord
    return r


def build(src):
    """Source rows -> ({volume: [records]}, info). Pure: no file is read or written."""
    mp, rv = {}, {}                     # id -> record, insertion ordered; an id is written once

    def put(store, rec):
        if rec["id"] in store:
            raise ValueError("id produced twice: " + rec["id"])
        store[rec["id"]] = rec

    fac = {}                            # factory id -> {"kind", "names": [...], "census": row or None}

    def factory(fid, name=None, census=None, census_file=None):
        f = fac.setdefault(fid, {"kind": "prompt" if PID.fullmatch(fid[4:]) else "script", "names": [], "census": None,
                                 "census_file": None})
        if name is not None and name not in f["names"]:
            f["names"].append(name)
        if census is not None:
            f["census"], f["census_file"] = census, census_file
        return fid

    for row in src["prompts"]:
        factory("fac:" + row["id"], census=row, census_file="docs/staged/prompt_flow_map.jsonl")
    for row in src["scripts"]:
        factory("fac:s:" + slug(row["factory"]), row["factory"], row, "docs/staged/factory_census_scripts.jsonl")
    dests = {}
    for row in src["dests"]:
        dests[dest_id(row["destination"])] = {"name": row["destination"], "census": row}
    info = {"hop_factory_names": set(), "breach_at": 0, "changes_no_factory": [], "file_strings_no_path": [],
            "census_dest_matched": 0}
    files = {}
    hops_of = {}                        # stream id -> [(hop id, factory text, [factory ids], line refs)]
    for group, s in src["streams"]:
        sid = "stream:" + s["stream_id"]
        did = dest_id(s["destination"])
        if did in dests and dests[did]["census"] is not None:
            info["census_dest_matched"] += 1
        dests.setdefault(did, {"name": s["destination"], "census": None})
        put(mp, _blk(MAP, sid, "STREAM", {k: s[k] for k in ("stream_id", "destination", "destination_file_line", "purpose",
                                                             "arrives_today", "surplus", "flow_volume", "confidence",
                                                             "unverified")} | {"group": group},
                     src={"store": "docs/reviews/factory_flow/streams/%s.jsonl" % group}))
        put(mp, _rel(MAP, "INTO", sid, did, "the stream object's destination field"))
        for n, need in enumerate(s["optimal_need"], 1):
            nid = "need:%s:%d" % (s["stream_id"], n)
            put(mp, _blk(MAP, nid, "NEED", dict(need, n=n)))
            put(mp, _rel(MAP, "NEED_OF", nid, sid, "optimal_need entry %d" % n, ord=n))
        for n, miss in enumerate(s["missing_at_destination"], 1):
            mid = "miss:%s:%d" % (s["stream_id"], n)
            put(mp, _blk(MAP, mid, "MISSING", dict(miss, n=n)))
            put(mp, _rel(MAP, "MISSING_AT", mid, sid, "missing_at_destination entry %d" % n, ord=n))
        for h in s["hops"]:
            hid = "hop:%s:%02d" % (s["stream_id"], h["order"])
            put(mp, _blk(MAP, hid, "HOP", {k: v for k, v in h.items() if k != "drops_or_cuts"}))
            put(mp, _rel(MAP, "HOP_OF", hid, sid, "hop %d of the stream" % h["order"], ord=h["order"]))
            info["hop_factory_names"].add(h["factory"])
            fids = [factory(f, h["factory"]) for f in factory_ids(h["factory"])]
            for f in fids:
                put(mp, _rel(MAP, "RUNS_AT", hid, f, "the hop's factory field: " + h["factory"]))
            for path in dict.fromkeys(m.group(0) for m in PATH.finditer(h["file_line"])):
                files.setdefault(file_id(path), path)
                put(mp, _rel(MAP, "IN_FILE", hid, file_id(path), "the hop's file_line: " + h["file_line"]))
            for n, d in enumerate(h["drops_or_cuts"], 1):
                lid = "loss:%s:%02d:%d" % (s["stream_id"], h["order"], n)
                put(mp, _blk(MAP, lid, "LOSS", dict(d, n=n)))
                put(mp, _rel(MAP, "LOST_AT", lid, hid, "drops_or_cuts entry %d of hop %d" % (n, h["order"]), ord=n))
            hops_of.setdefault(sid, []).append((hid, h["factory"], fids, line_refs(h["file_line"])))
        # ---- the review of this stream: breaches, as assessments by the tracing agent
        for n, b in enumerate(s["principle_breaches"], 1):
            bid = "breach:%s:%d" % (s["stream_id"], n)
            put(rv, _blk(REVIEW, bid, "BREACH", dict(b, n=n, rater="tracing agent (group %s)" % group,
                                                      method="code reading", confidence=s["confidence"], outcome="breach",
                                                      number_kind="categorical", calibrated=False, target=sid,
                                                      target_vol=MAP),
                         k="assess", by="agent", origin="inferred"))
            put(rv, _rel(REVIEW, "BREACH_ON", bid, sid, "principle_breaches entry %d of the stream" % n, to_vol=MAP,
                         ord=n))
            for key in cited(b["principle"]):
                put(rv, _rel(REVIEW, "CITES", bid, "principle:" + key, "keyword rule v1 over: " + b["principle"],
                             origin="inferred"))
            refs = line_refs(b["file_line"])
            sites = []
            for _hid, _name, fids, hrefs in hops_of.get(sid, []):
                if any(p == hp and a <= hb and ha <= b2 for p, a, b2 in refs for hp, ha, hb in hrefs):
                    sites += [f for f in fids if f not in sites]
            for f in sites:
                put(rv, _rel(REVIEW, "BREACH_AT", bid, f, "inferred: the breach's file:line (%s) overlaps a hop of this "
                             "stream at that factory" % b["file_line"], to_vol=MAP, origin="inferred"))
            info["breach_at"] += 1 if sites else 0
    known = {norm(n): fid for fid, f in fac.items() for n in f["names"]}
    for which, c in src["charters"]:
        cid = "charter:" + c["id"]
        fid = factory("fac:" + c["id"])
        put(rv, _blk(REVIEW, cid, "CHARTER", dict(c, rater="charter agent (%s)" % which, method="code reading",
                                                  number_kind="categorical", calibrated=False, target=fid,
                                                  target_vol=MAP),
                     k="assess", by="agent", origin="inferred", src={"store": "docs/reviews/factory_flow/charters/%s.jsonl" % which}))
        put(rv, _rel(REVIEW, "CHARTER_OF", cid, fid, "the charter row's id", to_vol=MAP))
        if not norm(c["breach"]).startswith("none"):
            for key in cited(c["breach"]):
                put(rv, _rel(REVIEW, "CITES", cid, "principle:" + key, "keyword rule v1 over the charter's breach text",
                             origin="inferred"))
    per_src = {}
    for c in src["changes"]:
        gid = "chg:" + c["cid"]
        per_src[c["src"]] = n = per_src.get(c["src"], 0) + 1
        put(rv, _blk(REVIEW, gid, "CHANGE", dict(c, n=n), src={"store": "docs/reviews/factory_flow/CHANGES.jsonl"}))
        fids, how = [], None
        if PID.fullmatch(c["src"]):
            fids, how = ["fac:" + c["src"]], "the charter the change came from"
        else:
            put(rv, _rel(REVIEW, "PROPOSED_FOR", gid, "stream:" + c["src"], "the change's src field", to_vol=MAP))
        named = [f for f in factory_ids(c["factory"]) if not f.startswith("fac:s:")]
        if named:
            fids, how = fids + [f for f in named if f not in fids], how or "prompt id in the change's factory field"
        elif not fids and norm(c["factory"]) in known:
            fids, how = [known[norm(c["factory"])]], "the change's factory field is a factory name"
        elif not fids:
            want = norm(c["factory"])
            for _hid, name, hf, _refs in hops_of.get("stream:" + c["src"], []):
                if want in norm(name) or norm(name) in want:
                    fids += [f for f in hf if f not in fids]
            how = "inferred: the change's factory field matches a hop name inside its own stream"
        if not fids:
            info["changes_no_factory"].append(c["cid"])
        for f in fids:
            factory(f)
            put(rv, _rel(REVIEW, "CHANGES", gid, f, how, to_vol=MAP, origin="inferred" if how.startswith("inferred") else "imported"))
        seen = []
        for text in c["files"]:
            paths = [m.group(0) for m in PATH.finditer(text)]
            if not paths:
                info["file_strings_no_path"].append((c["cid"], text))
            for path in paths:
                if path not in seen:
                    seen.append(path)
                    put(rv, _rel(REVIEW, "TOUCHES", gid, file_id(path), "the change's files field: " + text, to_vol=MAP))
    for key, name, words in PRINCIPLES + [OTHER]:
        if any(r["t"] == "CITES/1" and r["to"] == "principle:" + key for r in rv.values()):
            put(rv, _blk(REVIEW, "principle:" + key, "PRINCIPLE", {"key": key, "name": name, "rule_words": list(words),
                                                                   "rule": "keyword rule v1 (Claude's, a candidate)"},
                         origin="generated"))
    # ---- identity: which factory records may be one factory. A claim per spelling, never a merge.
    same = same_symbol_groups(fac)
    canon = {}
    for sym, root, aliases in same:
        for fid in aliases:
            canon[fid] = root
            aid = "same:" + fid
            put(rv, _blk(REVIEW, aid, "MAY_BE_SAME", {
                "target": fid, "target_vol": MAP, "same_as": root, "respect": "code symbol", "symbol": sym,
                "rater": "script", "method": SAME_METHOD, "outcome": "may_be_same", "confidence": "low",
                "number_kind": "categorical", "calibrated": False,
                "method_note": "both names hold exactly one code symbol, the same one; a block of a function and "
                               "the function count as one here, which a reader may reject",
                "names": [fac[fid]["names"][0], fac[root]["names"][0]]}, k="assess", origin="inferred"))
            put(rv, _rel(REVIEW, "ALIAS", aid, fid, "rule %s: symbol %s" % (SAME_METHOD, sym), to_vol=MAP,
                         origin="inferred"))
            put(rv, _rel(REVIEW, "CANONICAL", aid, root, "rule %s: symbol %s" % (SAME_METHOD, sym), to_vol=MAP,
                         origin="inferred"))
    on_stream = {r["to"] for r in mp.values() if r["t"] == "RUNS_AT/1"}
    info["identity"] = {"hop_spellings": len(info["hop_factory_names"]), "factory_records": len(fac),
                        "factory_records_on_a_stream": len(on_stream), "same_claims": len(canon),
                        "identities": len({canon.get(f, f) for f in fac}),
                        "identities_on_a_stream": len({canon.get(f, f) for f in on_stream})}
    for fid, f in fac.items():
        row = f["census"] or {}
        put(mp, _blk(MAP, fid, "FACTORY", {"key": fid[4:] if f["kind"] == "prompt" else (f["names"] or [fid])[0],
                                           "kind": f["kind"], "name": row.get("name") or (f["names"] or [fid[4:]])[0],
                                           "names": f["names"], "census": f["census"], "census_file": f["census_file"]}))
    for did, d in dests.items():
        put(mp, _blk(MAP, did, "DESTINATION", d))
    for fid, path in files.items():
        put(mp, _blk(MAP, fid, "FILE", {"path": path}))
    for n, row in enumerate(src["plines"], 1):
        put(mp, _blk(MAP, "pline:%d" % n, "PERCEPT_LINE", dict(row, n=n),
                     src={"store": "docs/reviews/factory_flow/streams/percepts_lines.jsonl", "line": n}))
    vols = {MAP: list(mp.values()), REVIEW: list(rv.values())}
    vols[SCHEMA] = schema_records(vols)
    counts = {}
    for recs in (vols[MAP], vols[REVIEW]):
        for r in recs:
            counts[r["t"].split("/")[0]] = counts.get(r["t"].split("/")[0], 0) + 1
    info.update(counts=counts, factories=len(fac), factories_on_a_stream=len({r["to"] for r in mp.values()
                                                                             if r["t"] == "RUNS_AT/1"}),
                hop_factory_names=len(info["hop_factory_names"]),
                files_touched_not_traced=len({r["to"] for r in rv.values() if r["t"] == "TOUCHES/1"} - set(files)))
    return vols, info


def schema_records(vols):
    """The schema volume: types, owners and relation types only for rows that exist, and the five door questions."""
    used = {r["t"].split("/")[0] for recs in vols.values() for r in recs}
    owners = {"PAYLOAD_TYPE": SCHEMA, "KIND_OWNER": SCHEMA, "REL_TYPE": SCHEMA, "QUESTION": SCHEMA}
    owners.update({n: v for n, v in BLOCKS.items() if n in used})
    owners.update({n: v[1] for n, v in RELS.items() if n in used})

    def blk(rid, t, body):
        return dict(_blk(SCHEMA, rid, t, body, origin="generated"), status="established")
    out = [blk("type:" + n, "PAYLOAD_TYPE", dict({"name": n, "versions": [1]},
                                                **({"indexed": INDEXED[n]} if n in INDEXED else {})))
           for n in sorted(owners) if n != "PAYLOAD_TYPE"]
    out += [blk("owner:" + n, "KIND_OWNER", {"kind": n, "volume": v}) for n, v in sorted(owners.items())]
    out += [blk("reltype:" + n, "REL_TYPE", {"name": n, "inverse": RELS[n][0], "chains": False, "tier_ceiling": "asserted",
                                              "basis": "native_streams writer's reading, not a ruling"})
            for n in sorted(RELS) if n in used]
    out += [blk("q:" + n, "QUESTION", body) for n, body in sorted(QUESTIONS.items())]
    return out


# what each named question needs (read by door_streams.StreamDoor through the catalogue)
QUESTIONS = {
    "losses_on_path": {"name": "losses_on_path", "reader": "lab", "projections": ["proj:graph", "proj:by_id"],
                       "volumes": "result", "bounds": "200 losses", "walks": ["INTO", "HOP_OF", "LOST_AT", "RUNS_AT"]},
    "unmet_needs": {"name": "unmet_needs", "reader": "lab", "projections": ["proj:graph", "proj:by_id"],
                    "volumes": "result", "bounds": "200 rows", "walks": ["INTO", "MISSING_AT"]},
    "factories_by_impact": {"name": "factories_by_impact", "reader": "lab", "projections": ["proj:graph", "proj:by_id"],
                            "volumes": "result", "bounds": "200 rows",
                            "walks": ["RUNS_AT", "HOP_OF", "LOST_AT", "BREACH_AT", "CHARTER_OF", "CITES", "CHANGES"]},
    "changes_for": {"name": "changes_for", "reader": "lab", "projections": ["proj:graph", "proj:by_id"],
                    "volumes": "result", "bounds": "200 rows", "walks": ["TOUCHES", "PROPOSED_FOR", "INTO", "CHANGES"]},
    "breaches_by_principle": {"name": "breaches_by_principle", "reader": "lab",
                              "projections": ["proj:graph", "proj:by_id"], "volumes": "result", "bounds": "200 rows",
                              "walks": ["CITES", "BREACH_ON"]},
}


def write(folder, run_id, vol, recs):
    return J.run_conversion(folder, run_id, {vol: recs}, {vol: {"store": "docs/reviews/factory_flow and docs/staged"}},
                            [vol], owner_prefix=VIA[vol].split("/")[0])


def write_all(folder, vols, upto=3):
    """One run per writer. The review writes before the map, so its links are first to records not yet written."""
    os.makedirs(folder, exist_ok=True)
    for run_id, vol in (("streams-schema-1", SCHEMA), ("streams-review-1", REVIEW), ("streams-map-1", MAP))[:upto]:
        write(folder, run_id, vol, vols[vol])


def stream_back(view, stream_id):
    """One stream object rebuilt from the records, in the source's key order: the round trip."""
    sid = "stream:" + stream_id
    cur = view.current

    def into(t, target):
        return [cur[r["from"]] for r in cur.values() if r.get("t") == t and r.get("to") == target and r["from"] in cur]

    def strip(body, *drop):
        return {k: v for k, v in body.items() if k not in drop}
    s = cur[sid]["body"]
    hops = []
    for h in sorted(into("HOP_OF/1", sid), key=lambda r: r["body"]["order"]):
        b = h["body"]
        losses = sorted(into("LOST_AT/1", h["id"]), key=lambda r: r["body"]["n"])
        hops.append({"order": b["order"], "factory": b["factory"], "kind": b["kind"], "file_line": b["file_line"],
                     "receives": b["receives"], "adds": b["adds"],
                     "drops_or_cuts": [strip(x["body"], "n") for x in losses], "product": b["product"],
                     "goes_to": b["goes_to"]})

    def listed(t, *drop):
        return [strip(r["body"], "n", *drop) for r in sorted(into(t, sid), key=lambda r: r["body"]["n"])]
    return {"stream_id": s["stream_id"], "destination": s["destination"],
            "destination_file_line": s["destination_file_line"], "purpose": s["purpose"],
            "optimal_need": listed("NEED_OF/1"), "hops": hops, "arrives_today": s["arrives_today"],
            "missing_at_destination": listed("MISSING_AT/1"), "surplus": s["surplus"],
            "principle_breaches": listed("BREACH_ON/1", "rater", "method", "confidence", "outcome", "number_kind",
                                         "calibrated", "target", "target_vol"),
            "changes": listed("PROPOSED_FOR/1", *CHANGE_EXTRA), "flow_volume": s["flow_volume"],
            "confidence": s["confidence"], "unverified": s["unverified"]}


def main(out=OUT):
    import projection as P
    import validate as V
    src = load_sources()
    vols, info = build(src)
    for name in os.listdir(out) if os.path.isdir(out) else []:
        if name.endswith((J.EXT, ".sqlite", ".json")):
            os.remove(os.path.join(out, name))           # a lab folder this writer owns: rebuilt whole each time
    write_all(out, vols, upto=2)
    early = V.validate_dir(out)
    write_all(out, vols)
    rep = V.validate_dir(out)
    P.build(out)
    view = J.load_view(out)
    same = sum(1 for _g, s in src["streams"] if stream_back(view, s["stream_id"]) == s)
    info.update(validator_ok=rep.ok, errors=len(rep.errors), unresolved_before_map=len(early.unresolved),
                unresolved_after_map=len(rep.unresolved), round_trip_equal="%d of %d" % (same, len(src["streams"])),
                relations=sum(v for k, v in info["counts"].items() if k in RELS),
                records={v: len(r) for v, r in vols.items()},
                changes_no_factory=len(info["changes_no_factory"]),
                file_strings_no_path=len(info["file_strings_no_path"]))
    return info


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(main(*sys.argv[1:2]), indent=1, ensure_ascii=False))
