"""Evolution (a version 2 payload type; an unknown optional field), rebuild (projection deleted and rebuilt),
history (rev and tombstone), undo (a run's sequence range quarantined). The evolution, history and undo tests
use the FIXTURE world in tests/fixtures; the rebuild test uses the real lab volumes."""
import copy
import json
import os

from common import C, J, LAB, fixture_run, fixture_world, line_count, tmpdir
import cli
import door as D
import projection as P
import validate as V


def _battery(door, view):
    hyp = "hyp:" + C.DANDELION_HYP
    t0 = view.current[hyp]["times"]["interpretation"]
    out = [door.get(hyp), door.get("obj:garden_plant_dandelion_b443"), door.get("nope:none"),
           door.around(t0, 600, 200), door.evidence_for(hyp, 2, 200), door.find_word("dandelion", 50)]
    for vol in sorted(view.lines):
        out.append(door.what_changed(vol, 0, 100))
    tups = sorted(i for i, r in view.current.items() if r.get("t") == "TUPLE/1")[:3]
    for tup in tups:                                     # Phase 0b questions
        out += [door.get(tup, "full"), door.get(tup, "envelope"), door.related(tup, "relrule:tuple_in_scene"),
                door.related(tup, "relrule:same_in_scene", 50, "id")]
    out += [door.get(hyp, "id"), door.get(hyp, "envelope"), door.related(hyp, "relrule:within_seconds", 50),
            door.tuples_at(place="shore", limit=20), door.absent("space:standpoint"), door.stats("tuples"),
            door.chain([{"q": "find_word", "args": {"word": "dandelion", "limit": 5}},
                        {"q": "evidence_for", "args": {"id": "$prev", "max_hops": 1, "limit": 20}}])]
    return J.canon(out)


def run(t):
    # ---------------- evolution
    tmp = tmpdir()
    world = fixture_world()
    fixture_run(tmp, world, "fixture-1")
    v2 = {"k": "block", "id": "hyp:fixture_v2", "t": "HYPOTHESIS/2", "by": "du", "via": "fixture",
          "visibility": "du", "origin": "inferred", "claim_status": "proposed",
          "x_fixture_note": "FIXTURE unknown top-level field",
          "src": {"store": "FIXTURE"},
          "body": {"inference_id": "fixture_v2", "hypothesis": "FIXTURE version 2 payload", "rivals": ["hyp:x"]}}
    fixture_run(tmp, world, "fixture-2", extra=[v2])
    before = V.validate_dir(tmp)
    refused = before.has("V12")
    try:
        J.register_type("HYPOTHESIS", 2, upgrade_from=1, upgrade=lambda body: dict(body, rivals=[]))
        after = V.validate_dir(tmp)
        view = J.load_view(tmp)
        v1 = view.current["hyp:inf_fixture_obj_a_1005_1"]
        src_body = world["fixture_obj_a"]["inferences"][1]
        as1 = J.read_as(v1, 1)
        as2 = J.read_as(v1, 2)
        back = C.world_to_json(view)
        P.build(tmp)
        d = D.Door(tmp, "du")
        got1 = d.get("hyp:inf_fixture_obj_a_1005_1")["items"]
        got2 = d.get("hyp:fixture_v2")["items"]
        d.close()
        t.ok("evolution.v2_type_added_v1_still_reads", refused and after.ok and as1 == src_body
             and as2 == dict(src_body, rivals=[]) and back == world and len(got1) == 1 and len(got2) == 1
             and got2[0]["t"] == "HYPOTHESIS/2",
             "unregistered HYPOTHESIS/2 refused (V12): %s; after registering: validates %s, v1 body unchanged, "
             "v1 read as v2 through the written conversion, fixture round trip equal: %s"
             % (refused, after.ok, back == world))
    finally:
        J.TYPES["HYPOTHESIS"].discard(2)
        J.UPGRADES.pop(("HYPOTHESIS", 1, 2), None)

    tmp2 = tmpdir()
    w2 = copy.deepcopy(world)
    w2["fixture_obj_a"]["fixture_unknown_field"] = {"note": "FIXTURE unknown optional field"}
    w2["fixture_obj_a"]["observations"][0]["fixture_unknown_field"] = [1, 2.5, None]
    fixture_run(tmp2, w2, "fixture-1", extra=[dict(v2, t="HYPOTHESIS/1", id="hyp:fixture_extra")])
    view = J.load_view(tmp2)
    body_ok = C.world_to_json(view) == w2
    dumped = {r["id"]: r for r in cli.dump_records(tmp2, "world")}
    top_ok = dumped["hyp:fixture_extra"].get("x_fixture_note") == v2["x_fixture_note"]
    t.ok("evolution.unknown_optional_field_survives_export", body_ok and top_ok and V.validate_dir(tmp2).ok,
         "unknown field inside a source row survives to_json: %s; unknown top-level record field survives "
         "dump: %s" % (body_ok, top_ok))

    # ---------------- rebuild (real lab volumes; the lab's own projection file is not touched)
    lab_view = J.load_view(LAB)
    d = D.Door(LAB, "lab")
    d2 = D.Door(LAB, "du")
    ref = (_battery(d, lab_view), _battery(d2, lab_view))
    d.close()
    d2.close()
    pdir = tmpdir()
    pdb = os.path.join(pdir, "rebuilt.sqlite")
    answers = []
    for _ in range(2):
        P.build(LAB, pdb)
        d = D.Door(LAB, "lab", pdb)
        d2 = D.Door(LAB, "du", pdb)
        answers.append((_battery(d, lab_view), _battery(d2, lab_view)))
        d.close()
        d2.close()
        os.remove(pdb)
    gone = not os.path.exists(pdb)
    t.ok("rebuild.projection_deleted_and_rebuilt", gone and answers[0] == answers[1] == ref,
         "projection built, deleted, rebuilt: %d + %d bytes of answers (lab, du) identical both times and "
         "identical to the lab folder's own projection" % (len(ref[0]), len(ref[1])))

    # ---------------- history and undo (FIXTURE world)
    tmp3 = tmpdir()
    path = J.volume_path(tmp3, "world")
    fixture_run(tmp3, world, "fixture-1")
    lines1 = line_count(path)
    changed = copy.deepcopy(world)
    changed["fixture_obj_a"]["inferences"][1]["hypothesis"] = "FIXTURE second guess, reworded"
    changed["fixture_obj_a"]["observations"].pop()                      # the last one, so no positions shift
    changed["fixture_obj_a"]["inferences"][1]["supporting_observations"] = []
    changed["fixture_obj_d"] = dict(copy.deepcopy(world["fixture_obj_c"]), object_id="fixture_obj_d")
    counts = fixture_run(tmp3, changed, "fixture-2")
    view = J.load_view(tmp3)
    hyp = view.current["hyp:inf_fixture_obj_a_1005_1"]
    t.ok("history.rev_and_tombstone", counts["rev"] == 1 and counts["tombstone"] == 3 and counts["new"] == 1
         and hyp["rev"] == 2 and hyp["replaces"] == 1 and "obs:obs_fixture_obj_a_1003" in view.tombstoned
         and C.world_to_json(view) == changed and V.validate_dir(tmp3).ok,
         "second run wrote %s; current view equals the changed fixture; revision 1 is still in the file"
         % {k: v for k, v in counts.items() if k != "quarantined_tail"})
    lines2 = line_count(path)
    J.quarantine_run(tmp3, "fixture-2", "FIXTURE: undo the second run")
    view = J.load_view(tmp3)
    lines3 = line_count(path)
    kept = [ln["rec"]["k"] for ln in J.scan(path) if ln["rec"] and ln["rec"].get("seq", 0) > lines1 - 1]
    t.ok("undo.quarantined_run_leaves_current_view", C.world_to_json(view) == world and lines3 == lines2 + 1
         and "rev" in kept and "tombstone" in kept and view.current["hyp:inf_fixture_obj_a_1005_1"]["rev"] == 1
         and "obj:fixture_obj_d" not in view.current and V.validate_dir(tmp3).ok,
         "journal lines %d -> %d -> %d (nothing removed, one quarantine record added); current view equals "
         "the first run again; folder validates" % (lines1, lines2, lines3))
    P.build(tmp3)
    d = D.Door(tmp3, "lab")
    wc = d.what_changed("world", 0, 200)
    flagged = [i for i in wc["items"] if not i["current"]]
    gone = d.get("obj:fixture_obj_d")["items"] == []
    d.close()
    t.ok("undo.door_excludes_quarantined_lines", gone and len(flagged) >= counts["rev"] + counts["tombstone"],
         "door no longer returns the undone object; what_changed(lab) still lists %d superseded or undone "
         "lines, marked not current" % len(flagged))
