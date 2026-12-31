"""DuX1 alias reading pass, third part: a FACTORY record for every station that a STANDS_FOR claim names and the map
never wrote (lab only; nothing in Du reads this; no model call is made here, the reading was done by the agent that
wrote the tables below).

Founder ruling D-1226: "Count at every branch, give the 26 their own records."

  count at every branch   already how the door counts: `stations_of` (door.py) opens a composite the same way for
                          all three modes, so with `split` on a hop at an `alternatives` composite counts toward
                          every branch. Nothing is changed here; tests/test_dux1_named_stations.py pins it.
  the 26                  stands_claims.py linked 26 stations under the id the map writer would give the symbol, with
                          no record behind the id. This writer gives each one a FACTORY record under THAT id, so the
                          PART links written earlier resolve by themselves (the format's rule for a cross-volume link
                          to a record not written yet). No link is repointed and no earlier line is edited.

What it writes, as one run (`named-stations-1`) appended to docs/lab/dux1_alias_data/volumes:
  factory_map      one FACTORY/1 block per station in STATIONS, `by: agent`, with `source` (file, symbol, the def's
                   line range at commit CHECKED_AT), `located`, `named_in` (the composites that name it) and a note.
                   A name that cannot be tied to code is still written, `located` false, with a plain-word note.
  factory_review   SAME: a named station that is really an existing record under another spelling gets NO record;
                   a MAY_BE_SAME/1 claim says the named id may be that record (the alias side is then a name with
                   no record, listed as unresolved by the validator, and the door resolves the part through it).
                   STANDS: the two composites stands_claims.LEFT could not claim.
                   Revisions: each earlier STANDS_FOR claim whose `parts_not_written` list is now shorter gets a
                   `rev` line (the old line stays in the file). No link gets a revision.
docs/lab/dux1_streams_data is never written.

Evidence rule: every `source` range is the `def` of the symbol at CHECKED_AT, read with `ast` from `git show`
(`verify_sources`), and the call that ties the stream's name to the symbol is quoted in the note or in the reason
of the claim that names the station (stands_claims.STANDS).
Not claimed here: whether a block of `InnerMonologueNode._think` is one station or several.
"""
import ast
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import alias_claims as A         # noqa: E402
import journal as J              # noqa: E402
import native_streams as N       # noqa: E402
import stands_claims as SC       # noqa: E402

OUT = A.OUT
DATA = A.DATA
RATER = A.RATER
METHOD = A.METHOD
VIA = "named_stations/1"
RUN = "named-stations-1"
CHECKED_AT = A.CHECKED_AT
FAIRLY, SOMEWHAT, UNSURE = A.FAIRLY, A.SOMEWHAT, A.UNSURE
S = A.S
IMN = "nodes/inner_monologue_node.py"
RULING = "D-1226"

# (id, name, file, symbol, first line, last line, note). file None = named in a stream, not located in code.
STATIONS = [
    (S + "associative_recall_recall_block", "associative_recall.recall_block", "core/associative_recall.py",
     "recall_block", 1350, 1415, "called at " + IMN + ":3943; calls recall_fragments (:1354) and _theta_inject (:1370)"),
    (S + "record_reply", "peers.record_reply", "core/peers.py", "record_reply", 1420, 1429,
     "called at " + IMN + ":5242 and :5319"),
    (S + "route_act", "InnerMonologueNode._route_act", IMN, "InnerMonologueNode._route_act", 6710, 6864,
     "awaited at " + IMN + ":4642. The records '_route_act (kind == observe)', '(kind == move)' and "
     "'(kind == write) -> _author' are branches inside these lines; they are left as written and no sameness claim "
     "is made between a branch and the function"),
    (S + "capture_intention", "InnerMonologueNode._capture_intention", IMN, "InnerMonologueNode._capture_intention",
     7145, 7172, "called at " + IMN + ":6492"),
    (S + "climate_cup_seed_part_climate_cup", "climate_cup.seed_part_climate_cup", "nodes/idle_thought/climate_cup.py",
     "seed_part_climate_cup", 113, 191, "called at " + IMN + ":4023"),
    (S + "closure_record_commitment_achieved", "closure.record_commitment_achieved", "core/closure.py",
     "record_commitment_achieved", 888, 919, "the commitment arm of the hop 'pursuit and commitment arms'"),
    (S + "closure_record_line_settled", "closure.record_line_settled", "core/closure.py", "record_line_settled",
     636, 703, "called off-loop by follow_line.settle at core/follow_line.py:1802"),
    (S + "closure_record_pursuit_faded", "closure.record_pursuit_faded", "core/closure.py", "record_pursuit_faded",
     816, 829, "a pursuit arm; the prompt record P-0101 cites core/closure.py:800-829, which holds this def and "
               "record_pursuit_met"),
    (S + "closure_record_pursuit_met", "closure.record_pursuit_met", "core/closure.py", "record_pursuit_met",
     800, 813, "a pursuit arm; see closure.record_pursuit_faded"),
    (S + "core_spatial_render", "core.spatial.render", "core/spatial.py", "render", 193, 208,
     "the hop cites core/spatial.py:193. 'spatial perception' is the file-level census factory for core/spatial.py; "
     "a function is part of that factory, not the factory"),
    (S + "diegetic_learn", "study_note._diegetic_learn", "core/study_note.py", "_diegetic_learn", 523, 553,
     "called by store_note at core/study_note.py:633 and :653"),
    (S + "fetch_divergent_seed", "InnerMonologueNode._fetch_divergent_seed", IMN,
     "InnerMonologueNode._fetch_divergent_seed", 7229, 7257, "called at " + IMN + ":3908 and :4517"),
    (S + "follow_line_board", "follow_line.board", "core/follow_line.py", "board", 573, 595,
     "called at core/study_note.py:821. follow_line.board_async (core/follow_line.py:642-667, its own record) is the "
     "async wrapper that calls it: a caller and its callee, kept apart"),
    (S + "follow_line_settle", "follow_line.settle", "core/follow_line.py", "settle", 1759, 1849,
     "scheduled by settle_later (:1741). The prompt records P-0131 and P-0062 cite :1759-1807, inside this def"),
    (S + "frontier_note_question", "frontier.note_question", "core/frontier.py", "note_question", 411, 415,
     "called at " + IMN + ":6396 (frontier imported as _fr3 at :6368)"),
    (S + "mood_current_felt_words", "mood.current_felt_words", "core/mood.py", "current_felt_words", 361, 368,
     "called at nodes/voice_node.py:311. 'mood vector and felt words' is the file-level census factory for "
     "core/mood.py"),
    (S + "resolve_if_addressed", "frontier.resolve_if_addressed", "core/frontier.py", "resolve_if_addressed",
     1286, 1345, "called at " + IMN + ":6448 (frontier imported as _fr3 at :6368)"),
    (S + "set_down", "goal_offer.set_down_later", "core/goal_offer.py", "set_down_later", 652, 665,
     "the stream writes 'set_down'; the call in the hop's lines is goal_offer.set_down_later at " + IMN + ":6436. "
     "frontier.set_down (core/frontier.py:1070) is another function and is not called there"),
    (S + "settle_later", "follow_line.settle_later", "core/follow_line.py", "settle_later", 1732, 1745,
     "called at " + IMN + ":6424; it schedules follow_line.settle"),
    (S + "store_from_cycle", "store.store_from_cycle", "core/memory/store.py", "store_from_cycle", 2479, 2485,
     "called at core/orchestrator.py:3360; returns store_fragment(...) at :2484"),
    (S + "study_depth_clauses", "sensorium._study_depth_clauses", "core/sensorium.py", "_study_depth_clauses",
     3631, 3662, "the hop cites core/sensorium.py:3631-3662"),
    (S + "study_note_store_note", "study_note.store_note", "core/study_note.py", "store_note", 556, 661,
     "the hop cites core/study_note.py:556-660"),
    (S + "study_write_tablet", "study.write_tablet", "core/study.py", "write_tablet", 25, 51,
     "stores the fragment at core/study.py:42"),
    (S + "theta_inject", "associative_recall._theta_inject", "core/associative_recall.py", "_theta_inject",
     1304, 1347, "called by recall_block at core/associative_recall.py:1370"),
    (S + "work_grade_shadow", "work_grade_shadow.grade_and_record", "core/work_grade_shadow.py", "grade_and_record",
     77, 89, "the stream writes the module name; the function is grade_and_record, awaited at " + IMN + ":7032"),
    # ---- not among the 26: the parts the two composites left unclaimed needed
    (S + "orchestrator_retrieve_memory", "Orchestrator._retrieve_memory", "core/orchestrator.py",
     "Orchestrator._retrieve_memory", 2102, 2187,
     "the 'retrieval' of the hop 'retrieval + library + founder route': awaited at core/orchestrator.py:960 inside "
     "the stage 'retrieve_memory'"),
    (S + "core_concerns_current_concerns", "core.concerns.current_concerns", "core/concerns.py", "current_concerns",
     120, 164,
     "the stream writes 'concerns.current_concerns', whose id (fac:s:concerns_current_concerns) is already the "
     "file-level census factory 'concerns (current concerns)'. Written under the module-qualified name, as the map "
     "already does for core.moment.record and core.spatial.render. The hop cites core/concerns.py:152-161"),
]
THE_26 = 26         # stations named by a stands_claims.STANDS part with no record, before this run

# (named id with no record, existing record, confidence, reason): no record is written for the named id
SAME = [
    (S + "activity_memory_record", S + "activity_memory_record_unpack_the_parcel_from_travis", SOMEWHAT,
     "the existing record is named activity_memory.record('unpack', 'the parcel from Travis') and its hop cites the "
     "call at core/care_package.py:330-334; the named station is the same function (def record, "
     "core/activity_memory.py:82-208). One function under two spellings; the existing record is one call of it"),
]

# the two composites stands_claims.LEFT lists, in the shape of stands_claims.STANDS
STANDS = [
    (S + "retrieval_library_founder_route", SC.SEQ,
     [(1, S + "orchestrator_retrieve_memory"), (2, S + "scholar_consult"), (3, S + "relevant_belief_with_id_phrase"),
      (4, S + "founder_route")],
     ["affective retrieval (core/orchestrator.py:965), epoch and theme (:969), symbol evolution (:974) and the "
      "guidance shadow capture task (:990-1001), between the first and the third part"], SOMEWHAT,
     "core/orchestrator.py:959-1068 in line order: :960 awaits self._retrieve_memory (def :2102); :983 awaits "
     "self._consult_library (def :2305-2334; the scholar.consult record cites :2305-2318 and adds library_note); "
     ":1010-1027 is the guidance note (the lines of the relevant_belief_with_id + _phrase record; the hop adds "
     "guidance_note though its name does not say so); :1041-1052 is the founder route record"),
    (S + "concerns_current_concerns_peers_du_world_context", SC.ALT,
     [(1, S + "core_concerns_current_concerns"), (2, S + "du_world_context")], [], SOMEWHAT,
     "core/concerns.py:152-161 lies inside def current_concerns (:120-164) and writes 'a stand you hold: ...' for "
     "the idle seed; core/peers.py:936-944 lies inside def _du_world_context (:919-947, the _du_world_context "
     "record's lines) and writes the peer briefing line. Two readers of the same stand, one per destination; the "
     "hop is counted at both"),
]


def _station(sid, name, path, symbol, first, last, note, named_in, rater=RATER, method=METHOD):
    located = bool(path)
    if located:
        source = {"file": path, "symbol": symbol, "first_line": first, "last_line": last,
                  "file_line": "%s:%d-%d" % (path, first, last), "lines_checked_at": CHECKED_AT}
    else:
        source = None
    body = {"key": name, "kind": "script", "name": name, "names": [name], "census": None, "census_file": None,
            "source": source, "located": located, "named_in": named_in, "rater": rater, "method": method,
            "written_for": RULING, "note": note}
    return {"k": "block", "id": sid, "t": "FACTORY/1", "by": "agent", "via": VIA, "visibility": "lab",
            "status": "candidate", "origin": "inferred", "body": body}


def _named_in(cur, extra=()):
    """station id -> sorted composite ids whose STANDS_FOR claim (not rejected) links it as a PART."""
    out = {}
    for r in list(cur.values()) + list(extra):
        if r.get("t") == "PART/1" and r.get("status") != "rejected":
            claim = cur.get(r["from"]) or next((x for x in extra if x["id"] == r["from"]), None)
            if claim is not None and claim.get("status") != "rejected":
                out.setdefault(r["to"], set()).add(claim["body"]["target"])
    return {k: sorted(v) for k, v in out.items()}


def records(cur, stations=STATIONS, same=SAME, stands=STANDS, rater=RATER, method=METHOD):
    """The tables -> {volume: [records]} to append, checked against the current view `cur` (id -> record).
    Refuses (ValueError, every problem listed) a station id written twice in the table or already a record of
    another writer; a station no claim names; a located station with no symbol or line range; an unlocated one
    with no note; a sameness claim whose named id has a record, or is also in STATIONS, or whose record is missing,
    or with a confidence outside the words or no reason."""
    bad = []
    ids = [s[0] for s in stations]
    merged = dict(cur)
    for sid, name, path, symbol, first, last, note in stations:
        merged.setdefault(sid, {"id": sid, "t": "FACTORY/1", "body": {"name": name}})
    new_claims = SC.records(merged, stands, rater, method) if stands else []
    named = _named_in(cur, new_claims)
    facs = []
    for sid, name, path, symbol, first, last, note in stations:
        old = cur.get(sid)
        if ids.count(sid) > 1:
            bad.append("station written twice: %s" % sid)
        if old is not None and old.get("via") != VIA:
            bad.append("already a record of another writer (%s): %s" % (old.get("via"), sid))
        if sid not in named:
            bad.append("no STANDS_FOR claim names it: %s" % sid)
        if path and not (symbol and isinstance(first, int) and isinstance(last, int) and 0 < first <= last):
            bad.append("a located station needs a symbol and a line range: %s" % sid)
        if not path and not str(note or "").strip():
            bad.append("a station not located in code needs a note saying so: %s" % sid)
        if bad:
            continue
        facs.append(_station(sid, name, path, symbol, first, last, note, named.get(sid, []), rater, method))
    claims = []
    for alias, canonical, conf, why in same:
        if alias in cur or alias in ids:
            bad.append("the named id has a record; a sameness claim is for a name with none: %s" % alias)
        if (cur.get(canonical) or {}).get("t") != "FACTORY/1":
            bad.append("not a FACTORY record: %s" % canonical)
        if alias not in named:
            bad.append("no STANDS_FOR claim names it: %s" % alias)
        if conf not in A.CONFIDENCES or not str(why).strip():
            bad.append("a sameness claim needs a confidence word and a reason: %s" % alias)
        names = [None, ((cur.get(canonical) or {}).get("body") or {}).get("name")]
        claims += [dict(r, via=VIA) for r in A._same_records(alias, canonical, conf, why, names, rater, method)]
    if bad:
        raise ValueError("named stations refused:\n  " + "\n  ".join(sorted(set(bad))))
    for r in facs:
        merged[r["id"]] = r
    # the earlier claims, rebuilt against the view that holds the new records: only `parts_not_written` can differ
    earlier = [r for r in SC.records(merged, [s for s in SC.STANDS if "stands:%s:%s" % (method, s[0]) in cur],
                                     rater, method)
               if r["t"] == "STANDS_FOR/1" and J.content_key(J.public(cur[r["id"]])) != J.content_key(r)]
    return {N.MAP: facs, N.REVIEW: claims + [dict(r, via=VIA) for r in new_claims] + earlier}


def append(folder, vols, run_id=RUN):
    """Append the records as one run. A record written before with the same content is not rewritten; a claim whose
    body changed gets a `rev` line; nothing is tombstoned (no owner prefix is given)."""
    cur = J.load_view(folder).current
    order = list(J.last_run(folder)["volumes"])
    desired = dict(vols)
    desired[N.SCHEMA] = SC.schema_additions(cur, vols.get(N.REVIEW, []))
    return J.run_conversion(folder, run_id, {k: v for k, v in desired.items() if v},
                            {N.MAP: {"store": "scripts/dux1/named_stations.py (table STATIONS)"},
                             N.REVIEW: {"store": "scripts/dux1/named_stations.py (tables SAME and STANDS)"}}, order,
                            stats={"rater": RATER, "method": METHOD, "ruling": RULING})


def verify_sources(stations=STATIONS, rev=CHECKED_AT, repo=N.REPO):
    """Each located station's symbol against the tree at `rev`: -> [problem, ...] (empty = every def is where the
    table says). Reads `git show rev:file` and parses it; nothing is written."""
    bad, trees = [], {}
    for sid, _name, path, symbol, first, last, _note in stations:
        if not path:
            continue
        if path not in trees:
            got = subprocess.run(["git", "show", "%s:%s" % (rev, path)], cwd=repo, capture_output=True)
            if got.returncode != 0:
                raise RuntimeError("git show %s:%s failed" % (rev, path))
            found = {}

            def walk(node, pre=""):
                for c in ast.iter_child_nodes(node):
                    if isinstance(c, ast.ClassDef):
                        walk(c, pre + c.name + ".")
                    elif isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        found.setdefault(pre + c.name, (c.lineno, c.end_lineno))
            walk(ast.parse(got.stdout.decode("utf-8")))
            trees[path] = found
        if trees[path].get(symbol) != (first, last):
            bad.append("%s: %s in %s is at %s, the table says %s" % (sid, symbol, path, trees[path].get(symbol),
                                                                   (first, last)))
    return bad


def measure(folder):
    """What the door says about `folder` with `split` on (stands_claims.measure), cut to the numbers of this part."""
    m = SC.measure(folder)
    a = m["after"]
    return {"station_identities_with_a_record": a["identities_with_a_record"],
            "stations_named_only": a["identities_named_but_not_written"],
            "identities_split": a["identities_through_claims_split"], "composites_opened": a["composites_opened"],
            "changes_no_factory": a["changes_no_factory"], "claims_by_mode": m["claims_by_mode"], "top": a["top"]}


def main(out=OUT):
    import projection as PR
    import validate as V
    path = os.path.join(os.path.dirname(out), "named_measure.json")
    cur = J.load_view(out).current
    done = any(r.get("via") == VIA for r in cur.values())
    before = None
    if not done:
        PR.build(out)
        before = dict(measure(out), unresolved_links=len(V.validate_dir(out).unresolved))
    elif os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            before = json.load(f).get("before")
    vols = records(cur)
    flat = [r for recs in vols.values() for r in recs]
    # a record a later run re-keyed (D-1227, factory_rulings.py) carries `rekeyed_to`; it is not written back
    if all(r["id"] in cur for r in flat) and not any(
            J.content_key(J.public(cur[r["id"]])) != J.content_key(r) for r in flat
            if "rekeyed_to" not in (cur[r["id"]].get("body") or {})):
        counts = {"new": 0, "note": "already written by an earlier run; no run added"}
    else:
        counts = append(out, vols)
    rep = V.validate_dir(out)
    PR.build(out)
    after = dict(measure(out), unresolved_links=len(rep.unresolved))
    cur = J.load_view(out).current
    unlocated = [s[0] for s in STATIONS if not s[2]]
    with open(os.path.join(os.path.dirname(out), "named_stations.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("kind\tid\tname_or_same_as\tsource (lines at %s)\tnamed_in\tnote\n" % CHECKED_AT)
        for r in vols[N.MAP]:
            b = r["body"]
            f.write("record\t%s\t%s\t%s\t%s\t%s\n" % (r["id"], b["name"], (b["source"] or {}).get("file_line", "not located"),
                                                     " | ".join(b["named_in"]), b["note"]))
        for alias, canonical, conf, why in SAME:
            f.write("may_be_same\t%s\t%s\t\t\t%s: %s\n" % (alias, canonical, conf, why))
        for target, mode, parts, unlinked, conf, why in STANDS:
            f.write("stands_for\t%s\t%s\t%s\t\t%s: %s\n" % (
                target, mode, " | ".join("%s:%s%s" % (o, p, "" if p in cur else "*") for o, p in parts), conf, why))
    info = {"written": counts, "validator_ok": rep.ok, "errors": rep.rules(), "ruling": RULING,
            "stations_written": len(STATIONS), "of_the_26": THE_26 - len(SAME),
            "of_the_26_really_existing_records": len(SAME), "not_located": len(unlocated),
            "written_for_the_two_left_composites": len(STATIONS) - (THE_26 - len(SAME)),
            "claims_added": len(STANDS), "claims_revised": sum(1 for r in vols[N.REVIEW] if r["t"] == "STANDS_FOR/1"
                                                               and r["body"]["target"] not in [s[0] for s in STANDS]),
            "before": before, "after": after}
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=1, ensure_ascii=False)
    return info


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(main(*sys.argv[1:2]), indent=1, ensure_ascii=False))
