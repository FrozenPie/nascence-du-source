"""DuX1 alias reading pass, second part: an agent's claims that ONE factory record stands for SEVERAL code stations
(lab only; nothing in Du reads this; no model call is made here, the reading was done by the agent that wrote the
table below).

The first part (alias_claims.py) left 21 on-stream spellings unclaimed because each names several stations in one
hop ("X then Y", "A / B") and a MAY_BE_SAME claim can name only one. The format now has a claim for that:

  STANDS_FOR/1   an `assess` record: `target` (the record that stands for several), `mode`, rater, method,
                 confidence in words, reason. Never a merge and never a split: the FACTORY record and its hops stay
                 as written, and the claim can be rejected (status `rejected` on the claim or its COMPOSITE link)
                 or one part disputed (status `rejected` on that PART link).
  COMPOSITE/1    link from the claim to the record that stands for several.
  PART/1         link from the claim to each station, with `ord` and `to_vol`. A station that has no FACTORY record
                 yet is still linked: the link is then listed as unresolved by the validator, like any cross-volume
                 link to a record not written yet, and resolves by itself if the record is ever written.
  mode           sequence      all parts run in the hop, in `ord` order (execution order, as read in the code)
                 alternatives  one of the parts runs, by branch; `ord` is only the order they stand in the file
                 contains      the part with `ord` 0 holds or calls the others (a caller with its callees)

The links are named COMPOSITE and PART, not MEMBER, because `member` is already a record kind (bracket membership)
and the projection already writes MEMBER_OF edges for brackets.

With MAY_BE_SAME: a part may itself have a canonical (the door resolves each part through the sameness claims), and
a part may itself be a composite (opened in turn, cycles refused by V19). A record that stands for several is not
one station, so the door does not follow a sameness claim INTO it while splitting; such a claim is listed under
`disagree` by `members_of`. This writer refuses a composite that another claim calls an alias of something.

What it writes, and where: appended to docs/lab/dux1_alias_data/volumes (the copy alias_claims.py made) as run
`stands-for-1`: the claims in the `factory_review` volume, and the PAYLOAD_TYPE / KIND_OWNER / REL_TYPE records for
the three new kinds in the copy's `schema` volume. No existing line is changed. docs/lab/dux1_streams_data is never
written.

Evidence rule: a part is linked when its record's file:line lies inside the composite hop's file:line, or when the
call was read in the code at commit CHECKED_AT (line numbers below are that tree's). A part with no record is
linked only when it is a code symbol (a function), under the id the map writer would give that symbol; a part that
is free text with no record ("legacy phrase latches") is kept as text in `parts_unlinked` and not linked.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import alias_claims as A         # noqa: E402
import journal as J              # noqa: E402
import native_streams as N       # noqa: E402

OUT = A.OUT
DATA = A.DATA
RATER = A.RATER
METHOD = A.METHOD
VIA = "stands_reading/1"
SCHEMA_VIA = "stands_schema/1"
RUN = "stands-for-1"
CHECKED_AT = A.CHECKED_AT
FAIRLY, SOMEWHAT, UNSURE = A.FAIRLY, A.SOMEWHAT, A.UNSURE
SEQ, ALT, HOLDS = "sequence", "alternatives", "contains"
MODES = (SEQ, ALT, HOLDS)
S = A.S
IMN = "nodes/inner_monologue_node.py"

# (composite, mode, [(ord, part id)], [parts kept as text], confidence, reason)
STANDS = [
    (S + "look_gate_self_facts_gate", SEQ, [(1, S + "look_gate"), (2, S + "orchestrator_self_facts_gate")], [], FAIRLY,
     "core/orchestrator.py:653-739 holds the look gate (653-676) and then the self_facts gate (694-739); the hop adds "
     "'observation, self_facts'. The symbol rule calls orchestrator_self_facts_gate the same as this record; this "
     "reader says it is the second of its two parts"),
    (S + "route_act_dispatch_dispatch_legacy_phrase_latches", SEQ, [(1, S + "route_act"), (2, S + "dispatch_dispatch")],
     ["legacy phrase latches (%s:4757-5158), third in order" % IMN], FAIRLY,
     IMN + ":4642 awaits self._route_act (def :6710), :4651 calls dispatch.dispatch (core/dispatch.py:288-374 holds "
     "the dispatch_dispatch record's 325-327), the phrase latches follow to :5158"),
    (S + "per_attempt_whole_deed_pipeline", SEQ,
     [(1, S + "route_act_dispatch_dispatch_legacy_phrase_latches"),
      (2, S + "peer_reply_first_letter_travis_letter_prompts"), (3, S + "library_reading_latches")], [], SOMEWHAT,
     "its lines " + IMN + ":4635-5830 are tiled by three hop records in line order: 4635-5158, 5162-5410, 5446-5830; "
     "the hop lists _route_act, dispatch, cat, moves, letters, library, reading in that order. The first two parts "
     "are themselves composites"),
    (S + "peer_reply_first_letter_travis_letter_prompts", ALT,
     [(1, "fac:P-0026"), (2, "fac:P-0027"), (3, "fac:P-0028")], [], SOMEWHAT,
     IMN + ":5162-5410 holds three letter prompt sites, each behind its own latch: _rsys at 5209-5233 (P-0026, a "
     "reply), _isys at 5293-5316 (P-0027, a first letter), _sys_letter at 5378-5396 (P-0028, to Travis). Whether "
     "two can fire in one thought was not read"),
    (S + "executive_reflection_prompt_block", SEQ, [(1, "fac:P-0007"), (2, "fac:P-0009")], [], SOMEWHAT,
     "the same unsent-letter block is rendered into both prompts: nodes/reflection_node.py:339-342 lies inside "
     "P-0007's 150-350 and nodes/executive_node.py:235-239 inside P-0009's 62-407; order from the two records' "
     "orchestrator call lines (1274 before 1532)"),
    (S + "sensorium_scene_line_mood_current_felt_words", SEQ,
     [(1, S + "core_sensorium_scene_line"), (2, S + "mood_current_felt_words")], [], FAIRLY,
     "nodes/voice_node.py:302 calls sensorium.scene_line() (def core/sensorium.py:3665, the scene_line record), "
     ":311 calls mood.current_felt_words()"),
    (S + "store_fragment_inner_thought_activity_memory_record", SEQ,
     [(1, S + "activity_memory_record"), (2, S + "store_fragment")], [], SOMEWHAT,
     "activity_memory.record (def core/activity_memory.py:82) is called by the hands between " + IMN + ":4835 and "
     ":5749; store_fragment(inner_thought) runs after, at :6244-6258 (the store_fragment record's own lines). "
     "Execution order, the reverse of the name"),
    (S + "core_moment_record_store_fragment", SEQ, [(1, S + "store_fragment"), (2, S + "core_moment_record")], [],
     FAIRLY,
     IMN + ":6244 store_fragment runs first; :6543 calls moment.record (core/moment.py:71-153, the "
     "core_moment_record record's lines); the comment at :6544 says the store ran before the record. Execution "
     "order, the reverse of the name"),
    (S + "store_from_cycle_store_fragment", HOLDS, [(0, S + "store_from_cycle"), (1, S + "store_fragment")], [], FAIRLY,
     "core/memory/store.py:2479 def store_from_cycle returns store_fragment(...) at :2484"),
    (S + "record_reply_store_fragment", SEQ, [(1, S + "record_reply"), (2, S + "store_fragment")], [], FAIRLY,
     IMN + ":5242 peers.record_reply then :5249 store_fragment; again :5319 then :5327 (def record_reply "
     "core/peers.py:1420)"),
    (S + "associative_recall_recall_fragments_recall_block_theta_inject", HOLDS,
     [(0, S + "associative_recall_recall_block"), (1, S + "associative_recall_recall_fragments"),
      (2, S + "theta_inject")], [], FAIRLY,
     "core/associative_recall.py: def recall_block (:1350) calls recall_fragments at :1354 (def :1204, the "
     "recall_fragments record's 1205-1250) and _theta_inject at :1370 (def :1304)"),
    (S + "lane_2_witness_cup_climate_cup", SEQ,
     [(1, S + "lane_2_witness_verdict_coupling_rides_read_lane2_cup_seed"),
      (2, S + "climate_cup_seed_part_climate_cup")], [], FAIRLY,
     IMN + ":4004-4012 and :378-385 are the lines of the lane 2 witness record (coupling_rides.read at :4008, "
     "_lane2_cup_seed at :4012); :4023 calls climate_cup.seed_part_climate_cup "
     "(nodes/idle_thought/climate_cup.py:113)"),
    (S + "p2_delivery_through_the_peer_path_as_it_stands", SEQ,
     [(1, S + "sensorium_deliver_letter"), (2, S + "core_peers_deliver_daily_thread_jsonl")],
     ["fetch percept and peers.remember_inbound (%s:5128-5152), third in order" % IMN], SOMEWHAT,
     "core/peers.py:1310 calls sensorium.deliver_letter (core/sensorium.py:3466, the deliver_letter record), :1329 is "
     "the thread.jsonl write of the deliver_daily record; the fetch percept has no record"),
    (S + "study_write_tablet_work_grade_shadow", SEQ, [(1, S + "study_write_tablet"), (2, S + "work_grade_shadow")], [],
     SOMEWHAT,
     "def write_tablet core/study.py:25 files the work and stores the fragment (:42); "
     "work_grade_shadow.grade_and_record (core/work_grade_shadow.py:77) runs after filing, as the hop says. Neither "
     "part has a record yet"),
    (S + "pursuit_and_commitment_arms", ALT,
     [(1, S + "closure_record_pursuit_met"), (2, S + "closure_record_pursuit_faded"),
      (3, S + "closure_record_commitment_achieved")], [], SOMEWHAT,
     "core/closure.py:800-829 holds def record_pursuit_met (:800) and def record_pursuit_faded (:816); :888-919 is "
     "def record_commitment_achieved; one arm runs per closing. The symbols are taken from the code, the name "
     "writes none. No part has a record yet"),
    (S + "follow_line_settle_closure_record_line_settled", HOLDS,
     [(0, S + "follow_line_settle"), (1, S + "closure_record_line_settled")], [], FAIRLY,
     "core/closure.py:636 def record_line_settled; its docstring says it is called by core/follow_line.settle(). "
     "Neither part has a record yet"),
    (S + "intention_handling_frontier_note_question_follow_line_board_async_settle_later_set_down_resolve_if_addressed"
         "_capture_intention", SEQ,
     [(1, S + "frontier_note_question"), (2, S + "follow_line_board_async_his_ask_field_pursuits_readings"),
      (3, S + "settle_later"), (4, S + "set_down"), (5, S + "resolve_if_addressed"), (6, S + "capture_intention")],
     [], FAIRLY,
     IMN + ": frontier.note_question :6396, follow_line.board_async :6404 (the board_async record's 6401-6411), "
     "settle_later :6424, set_down_later :6436, resolve_if_addressed :6448, self._capture_intention :6492 "
     "(def :7145)"),
    (S + "wandering_branch_pursuits_return_seed_divergent_memory_else_previous_thought_associative_recall_recall_block",
     ALT, [(1, S + "pursuits_return_seed"), (2, S + "fetch_divergent_seed"),
           (3, S + "associative_recall_recall_block")],
     ["previous thought line ('What you were just thinking'), in the same branch as recall_block"], SOMEWHAT,
     IMN + ":3876 if wandering: pursuits.return_seed at :3883 or self._fetch_divergent_seed at :3908; else (:3918) "
     "the previous thought and associative_recall.recall_block at :3943"),
    (S + "study_note_store_note_diegetic_learn_follow_line_board", SEQ,
     [(1, S + "study_note_store_note"), (2, S + "diegetic_learn"), (3, S + "follow_line_board")], [], SOMEWHAT,
     "core/study_note.py: def store_note :556 stores the fragment (:641) and calls _diegetic_learn at :653 "
     "(def :523); follow_line.board is called at :821. No part has a record yet"),
    (S + "core_spatial_render_study_depth_clauses", ALT,
     [(1, S + "core_spatial_render"), (2, S + "study_depth_clauses")], [], UNSURE,
     "core/sensorium.py:3704 calls spatial.render (def core/spatial.py:193) and takes its line; def "
     "_study_depth_clauses is at :3631-3662. The hop says 'whole line outdoors; fire and cat clauses in the study'; "
     "that both cannot run for one percept was not read"),
]

LEFT = {        # spellings that name several stations and are still unclaimed, with why
    S + "retrieval_library_founder_route":
        "only 'founder route' has a record (core/orchestrator.py:1041-1052); 'retrieval' and 'library' are free "
        "text with no record and no code symbol in the name, so fewer than two parts can be linked",
    S + "concerns_current_concerns_peers_du_world_context":
        "the id the map writer would give 'concerns.current_concerns' is already the file-level census factory "
        "'concerns (current concerns)'; a function is a part of that factory, not the factory, and only "
        "_du_world_context is left to link",
}

# the shape of each of the 22 spellings alias_claims.DECLINED lists as naming several stations
SHAPES = {SEQ: 14, ALT: 5, HOLDS: 3, "mislabel": 0}


def _records(target, mode, parts, unlinked, confidence, reason, cur, rater=RATER, method=METHOD):
    """One claim -> the assessment, its COMPOSITE link and one PART link per station."""
    aid = "stands:%s:%s" % (method, target)
    body = {"target": target, "target_vol": N.MAP, "mode": mode, "respect": "code station", "rater": rater,
            "method": method, "outcome": "stands_for", "confidence": confidence, "number_kind": "categorical",
            "calibrated": False, "reason": reason, "lines_checked_at": CHECKED_AT,
            "name": ((cur.get(target) or {}).get("body") or {}).get("name"),
            "parts_not_written": [p for _o, p in parts if p not in cur], "parts_unlinked": list(unlinked)}
    ev = "%s by %s (%s): %s" % (method, rater, confidence, reason)

    def rel(t, to, ordn=None):
        r = {"k": "rel", "id": "%s:%s>%s" % (t.lower(), aid, to), "t": t + "/1", "by": "agent", "via": VIA,
             "visibility": "lab", "status": "candidate", "origin": "inferred", "tier": "asserted", "from": aid,
             "to": to, "to_vol": N.MAP, "evidence": ev, "body": {}}
        if ordn is not None:
            r["ord"] = ordn
        return r
    return ([{"k": "assess", "id": aid, "t": "STANDS_FOR/1", "by": "agent", "via": VIA, "visibility": "lab",
              "status": "candidate", "origin": "inferred", "body": body}, rel("COMPOSITE", target)]
            + [rel("PART", p, o) for o, p in parts])


def records(cur, stands=STANDS, rater=RATER, method=METHOD):
    """The claim table -> the records to append, checked against the current view `cur` (id -> record).
    Refuses (ValueError, every problem listed) a composite that is not a FACTORY record, is claimed twice, or is
    called an alias of something by a sameness claim; a mode or confidence outside the words; no reason; fewer
    than two parts; a part that is the composite; a part that is a record of another kind; a sequence with a
    missing or repeated `ord`; a `contains` without exactly one `ord` 0; a cycle."""
    bad, out = [], []
    aliased = {r["body"]["target"] for r in cur.values()
               if r.get("t") == "MAY_BE_SAME/1" and r.get("status") != "rejected"}
    targets = [s[0] for s in stands]
    graph = {s[0]: [p for _o, p in s[2]] for s in stands}
    for target, mode, parts, unlinked, conf, why in stands:
        if (cur.get(target) or {}).get("t") != "FACTORY/1":
            bad.append("not a FACTORY record: %s" % target)
        if targets.count(target) > 1:
            bad.append("composite claimed twice: %s" % target)
        if target in aliased:
            bad.append("a sameness claim calls the composite an alias of one record: %s" % target)
        if mode not in MODES:
            bad.append("mode %r is not one of %s: %s" % (mode, MODES, target))
        if conf not in A.CONFIDENCES:
            bad.append("confidence %r is not one of %s: %s" % (conf, A.CONFIDENCES, target))
        if not str(why).strip():
            bad.append("a claim needs a reason: %s" % target)
        ids, ords = [p for _o, p in parts], [o for o, _p in parts]
        if len(ids) < 2:
            bad.append("fewer than two parts: %s" % target)
        if target in ids:
            bad.append("a record cannot stand for itself: %s" % target)
        for p in ids:
            if p in cur and cur[p].get("t") != "FACTORY/1":
                bad.append("part is not a FACTORY record: %s (for %s)" % (p, target))
        if mode == SEQ and (any(o is None for o in ords) or len(set(ords)) != len(ords)):
            bad.append("a sequence needs a distinct ord on every part: %s" % target)
        if mode != SEQ and len(set(ids)) != len(ids):
            bad.append("the same part twice: %s" % target)
        if mode == HOLDS and ords.count(0) != 1:
            bad.append("contains needs exactly one part with ord 0 (the holder): %s" % target)
        stack, seen = list(ids), set()
        while stack:
            n = stack.pop()
            if n == target:
                bad.append("cycle through: %s" % target)
                break
            if n not in seen:
                seen.add(n)
                stack.extend(graph.get(n, ()))
        out += _records(target, mode, parts, unlinked, conf, why, cur, rater, method)
    if bad:
        raise ValueError("stands-for claims refused:\n  " + "\n  ".join(sorted(set(bad))))
    return out


def schema_additions(cur, recs):
    """The schema records the new kinds need (PAYLOAD_TYPE, KIND_OWNER, REL_TYPE), only those the folder's schema
    volume does not hold yet. Made by the stream writer's own function, so they read as its others do."""
    return [dict(r, via=SCHEMA_VIA) for r in N.schema_records({N.REVIEW: recs}) if r["id"] not in cur]


def append(folder, recs, run_id=RUN):
    """Append the claims to the factory_review volume and the kinds they need to the schema volume, as one run.
    Nothing already there is revised or tombstoned; a record written before with the same content is not rewritten."""
    cur = J.load_view(folder).current
    order = list(J.last_run(folder)["volumes"])
    desired = {N.REVIEW: recs, N.SCHEMA: schema_additions(cur, recs)}
    return J.run_conversion(folder, run_id, {k: v for k, v in desired.items() if v},
                            {N.REVIEW: {"store": "scripts/dux1/stands_claims.py (table STANDS)"},
                             N.SCHEMA: {"store": "scripts/dux1/native_streams.py (RELS, BLOCKS, INDEXED)"}}, order,
                            stats={"rater": RATER, "method": METHOD})


def measure(folder, top=5):
    """What the door says about `folder`, with the STANDS_FOR claims left closed (`split` off: the numbers of
    before the claims) and opened (`split` on). Read-only."""
    import door_streams as DS
    d = DS.StreamDoor(folder, "lab")
    try:
        written = d.factories_by_impact(200, same=False)
        closed = d.factories_by_impact(200, same=True)
        opened = d.factories_by_impact(200, same=True, split=True)
        opened_as_written = d.factories_by_impact(200, same=False, split=True)
        # per station, from the door's own resolvers over every hop (the ranked answers above stop at 200 rows)
        before, after, via = {}, {}, {}
        for fid, hop, stream in d.db.execute("SELECT f.dst, f.src, ho.dst FROM edge f JOIN edge ho ON ho.src=f.src "
                                             "AND ho.t='HOP_OF' WHERE f.t='RUNS_AT'"):
            before.setdefault(d.canonical_of(fid), set()).add(hop)
            for root in d.stations_of(fid):
                after.setdefault(root, (set(), set()))
                after[root][0].add(hop)
                after[root][1].add(stream)
                if fid in d._stands_map():
                    via.setdefault(root, set()).add(fid)
        gain = [{"station": r, "written": d._row(r) is not None, "hops_before": len(before.get(r, ())),
                 "hops_after": len(h), "streams_after": len(st), "via": sorted(via.get(r, ()))}
                for r, (h, st) in sorted(after.items(), key=lambda kv: (-len(kv[1][0]), kv[0]))
                if len(h) > len(before.get(r, ()))]
        no_factory = d.db.execute("SELECT COUNT(*) FROM rec WHERE t='CHANGE/1' AND current=1 AND id NOT IN "
                                  "(SELECT src FROM edge WHERE t='CHANGES')").fetchone()[0]
        modes = d.count_by("STANDS_FOR", "mode")["items"]
        keys = ("factory", "name", "streams", "hops", "losses", "changes")
        return {"before": {"identities_as_written": written["identities"],
                           "identities_through_claims": closed["identities"], "changes_no_factory": no_factory,
                           "top": [{k: x[k] for k in keys} for x in closed["items"][:top]]},
                "after": {"identities_as_written_split": opened_as_written["identities"],
                          "identities_through_claims_split": opened["identities"],
                          "identities_with_a_record": opened["identities_written"],
                          "identities_named_but_not_written": opened["identities"] - opened["identities_written"],
                          "composites_opened": opened["composites_opened"], "changes_no_factory": no_factory,
                          "stations_that_gain_hops": len(gain),
                          "of_them_with_a_record": sum(1 for g in gain if g["written"]),
                          "top": [{k: x[k] for k in keys} | {"via": len(x["via"]), "written": x["written"]}
                                  for x in opened["items"][:top]]},
                "claims_by_mode": {m["value"]: m["count"] for m in modes}, "gain": gain}
    finally:
        d.close()


def main(out=OUT):
    import projection as PR
    import validate as V
    cur = J.load_view(out).current
    recs = records(cur)
    if all(r["id"] in cur for r in recs):
        counts = {"new": 0, "note": "already written by an earlier run; no run added"}
    else:
        counts = append(out, recs)
    rep = V.validate_dir(out)
    PR.build(out)
    m = measure(out)
    cur = J.load_view(out).current
    conf = {}
    for s in STANDS:
        conf[s[4]] = conf.get(s[4], 0) + 1
    with open(os.path.join(os.path.dirname(out), "stands_claims.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("kind\tcomposite\tmode\tparts (ord:id, * = no record yet)\tparts_unlinked\tconfidence\treason\n")
        for target, mode, parts, unlinked, cf, why in STANDS:
            f.write("stands_for\t%s\t%s\t%s\t%s\t%s\t%s\n" % (
                target, mode, " | ".join("%s:%s%s" % (o, p, "" if p in cur else "*") for o, p in parts),
                " | ".join(unlinked), cf, why))
        for target, why in LEFT.items():
            f.write("unclaimed\t%s\t\t\t\t\t%s\n" % (target, why))
    info = {"written": counts, "validator_ok": rep.ok, "errors": rep.rules(), "unresolved_links": len(rep.unresolved),
            "claims": len(STANDS), "left_unclaimed": len(LEFT), "claims_by_confidence": conf, "shapes_of_the_22": SHAPES,
            "parts": sum(len(s[2]) for s in STANDS),
            "parts_with_a_record": sum(1 for s in STANDS for _o, p in s[2] if p in cur), "measure": m}
    with open(os.path.join(os.path.dirname(out), "stands_measure.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=1, ensure_ascii=False)
    return info


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    info = main(*sys.argv[1:2])
    info["measure"]["gain"] = "%d rows (see stands_measure.json)" % len(info["measure"]["gain"])
    print(json.dumps(info, indent=1, ensure_ascii=False))
