"""DuX1 entities (J-5404; founder rulings D-1236..D-1241 and D-1244 of 2026-12-02).

  D-1237  an entity is a record, with an OF_ENTITY link from each record to it; two cats share one world volume
  D-1238  a link may state the volume of its source (`from_vol`), validated like `to_vol`
  D-1236  three generic entity questions in the base door (earliest by link, anti-join, brackets at two ends)
  D-1240  a percept's pin says whether it was inferred, and by which rule
  D-1239  the one assessment Du may read is his own (OWN_CONFIDENCE): rater Du, from an act of his, never certain
  D-1244  a record that was not his act is kept and marked, never deleted; his own acts then hold no contradiction

Fixture rows only: no live file is read, nothing under data/ is touched, volumes go to pytest's temp folder.
"""
import os
import sys

import pytest

DUX1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dux1")
sys.path.insert(0, DUX1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cat_door as CD         # noqa: E402
import cat_volumes as CV      # noqa: E402
import door as D              # noqa: E402
import journal as J           # noqa: E402
import projection as P        # noqa: E402
import validate as V          # noqa: E402
import test_dux1_cat as BASE  # noqa: E402

T = BASE.T
GONE = {"naming:soot": {"by": "founder", "decision": "D-TEST", "finding": "F-TEST", "report": "none",
                        "verdict": "not_his_act", "written_by": "a test", "reason": "written by a test, not by him"}}


def fixture():
    src = BASE.fixture()
    src["changes"].append((9, BASE._pub(T + 300, "garden", "facing the tom on the wall",
                                        {"location": "garden", "activity": "stalking"})))
    src["rides"].append((10, BASE._ride(T + 310, "the cat stands stiff, facing the wall.", False, "garden")))
    src["tom"] = [(1, {"ts": T + 290, "kind": "visit_begin", "where": "wall", "his_place": "study"}),
                  (2, {"ts": T + 300, "kind": "standoff", "where": "wall", "her_act": "facing the tom on the wall"}),
                  (3, {"ts": T + 320, "kind": "seen", "how": "scene", "his_place": "garden", "where": "wall",
                       "act": "yowling", "first": True}),
                  (4, {"ts": T + 900, "kind": "visit_end", "how": "left", "where": "wall"})]
    src["tom_state"] = {"born_ts": 5.0, "scars": 2, "seen_close": 0}
    src["referents_tom"] = [(8, {"ts": T + 330, "source": "census", "which": "tom", "text": "the black tom yowls",
                                 "place": "garden"})]
    return src


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """Generation 1 is written as the sources first read (both namings his); generation 2 applies the correction."""
    folder = str(tmp_path_factory.mktemp("entities"))
    first, _ = CV.build(fixture())
    CV.write_all(folder, first)
    before = J.file_digest(J.volume_path(folder, CV.DU))
    vols, info = CV.build(fixture(), GONE)
    changes = CV.write_all(folder, vols, gen=2)
    rep = V.validate_dir(folder)
    P.build(folder)
    out = {"folder": folder, "vols": vols, "info": info, "rep": rep, "changes": changes, "before": before,
           "view": J.load_view(folder), "lab": CD.CatDoor(folder, "lab"), "du": CD.CatDoor(folder, "du")}
    yield out
    out["lab"].close()
    out["du"].close()


def _write(folder, vol, recs, run=None):
    return J.run_conversion(folder, run or ("w-" + vol), {vol: recs}, {vol: {}}, [vol])


def _blk(rid, by="du", vis="du", t="OBSERVATION/1", body=None, k="block", **more):
    return dict({"k": k, "id": rid, "t": t, "by": by, "via": "test/1", "visibility": vis, "status": "established",
                 "body": body if body is not None else {"content": rid}}, **more)


def _rel(rid, a, b, t="SUPPORTS/1", **more):
    return dict({"k": "rel", "id": rid, "t": t, "by": "script", "via": "test/1", "visibility": "lab",
                 "status": "candidate", "tier": "asserted", "from": a, "to": b, "body": {}}, **more)


# ---- D-1244: a record that was not his act

def test_volumes_validate_and_the_correction_is_a_revision_not_a_deletion(built):
    assert built["rep"].ok and built["rep"].unresolved == [], built["rep"].summary()
    assert built["changes"][CV.DU]["tombstone"] == 0 and built["changes"][CV.DU]["rev"] >= 1
    cur = built["view"].current["naming:soot"]
    assert (cur["rev"], cur["status"], cur["visibility"], cur["by"]) == (2, "rejected", "lab", "script")
    assert cur["body"]["withdrawn"]["decision"] == "D-TEST" and cur["body"]["name"] == "Soot"
    revs = built["lab"].db.execute("SELECT rev, state, vis FROM rev_ix WHERE id='naming:soot' ORDER BY rev").fetchall()
    assert revs == [(1, "superseded", "du"), (2, "current", "lab")]            # revision 1 is still in the journal
    assert J.file_digest(J.volume_path(built["folder"], CV.DU)) != built["before"]


def test_his_own_acts_hold_no_contradiction_and_the_leaked_row_shows_on_request(built):
    a = built["lab"].naming()
    assert a["status"] == "unique" and [i["record"]["body"]["name"] for i in a["items"]] == ["Ash"]
    assert "contradictions" not in a and a["withdrawn_count"] == 1 and "withdrawn" not in a
    c = built["lab"].contradictions()
    assert c["items"] == [] and c["status"] == "insufficient"
    assert built["lab"].get("naming:ash")["status"] == "unique"              # the base door drops a rejected dispute
    b = built["lab"].naming(withdrawn=True)
    gone = b["withdrawn"][0]
    assert gone["id"] == "naming:soot" and gone["record"]["status"] == "rejected"
    assert gone["finding"]["record"]["body"]["verdict"] == "not_his_act" and gone["finding"]["record"]["by"] == "founder"
    dispute = built["view"].current["disputed:naming:soot>naming:ash"]
    assert dispute["status"] == "rejected" and dispute["from_vol"] == CV.DU and "not his act" in dispute["evidence"]


def test_du_no_longer_reads_the_leaked_row_as_his(built):
    b = built["du"].naming()
    assert [i["id"] for i in b["items"]] == ["naming:ash"] and "withdrawn_count" not in b
    assert built["du"].get("naming:soot")["status"] == "insufficient"
    assert built["du"].get("nothis:naming:soot")["status"] == "insufficient"
    assert built["du"].naming(withdrawn=True).get("withdrawn") is None
    assert built["du"].find_word("Soot", depth="id")["items"] == [{"id": "frag:t3"}]     # his own later thought
    hits = [i["id"] for i in built["du"].find_word("name", depth="id")["items"]]
    assert "naming:soot" not in hits


# ---- D-1237: the entity is a record; two cats in one world volume

def test_two_cats_in_one_world_volume_are_told_apart_by_their_entity_link(built):
    kinds = {r["id"]: r for r in built["vols"][CV.WORLD]}
    assert kinds[CV.TOM]["t"] == "CAT_IDENTITY/1" and kinds[CV.TOM]["body"]["name"] is None
    both = "catst:%s" % CV.tkey(T + 300)
    assert [i["id"] for i in built["lab"].entities_of(both)["items"]] == [CV.ENTITY, CV.TOM]
    assert [i["id"] for i in built["lab"].entities_of("tomev:1")["items"]] == [CV.TOM]
    assert [i["id"] for i in built["lab"].entities_of("tomev:2")["items"]] == [CV.ENTITY, CV.TOM]      # a stand-off
    assert [i["id"] for i in built["lab"].entities_of("cathunt:1")["items"]] == [CV.ENTITY]
    for r in built["vols"][CV.WORLD]:                # every world event says whose it is
        if r["k"] == "block" and r["t"] != "CAT_IDENTITY/1":
            assert built["lab"].entities_of(r["id"])["items"], r["id"]


def test_no_record_of_his_is_attached_to_both_cats(built):
    db = built["lab"].db
    assert db.execute("SELECT COUNT(*) FROM (SELECT src FROM edge WHERE t='ABOUT' GROUP BY src HAVING "
                      "COUNT(DISTINCT dst) > 1)").fetchone()[0] == 0
    about = dict(db.execute("SELECT dst, COUNT(*) FROM edge WHERE t='ABOUT' AND COALESCE(status,'')!='rejected' GROUP BY dst"))
    assert about[CV.TOM] == 2 and about[CV.ENTITY] >= 10          # the tom sighting and the row where he said tom
    for rid in ("tomsight:3", "mention:8"):
        assert built["view"].current[rid]["body"]["refers_to"] == "tom"


def test_the_six_questions_answer_for_the_second_cat(built):
    a = built["lab"].first_seen(CV.TOM)
    assert [(i["what"], i["id"]) for i in a["items"]] == [("first_sighting_on_record", "tomsight:3")]
    assert [i["id"] for i in built["du"].first_seen(CV.TOM)["items"]] == ["tomsight:3"]
    assert built["lab"].first_seen()["items"][0]["id"] == "sight:%s" % CV.tkey(T + 10)       # hers is unchanged
    assert built["du"].first_seen()["items"][0]["id"] == "sight:%s" % CV.tkey(T + 10)
    assert built["lab"].naming(CV.TOM)["missing"] == ["no naming recorded"]
    u = built["lab"].unperceived(CV.TOM)
    assert u["unperceived_by_type"] == {"TOM_EVENT/1": 3} and u["world_events"] == 5
    both = built["lab"].earliest_by(CV.TOM, "PERCEPT_OF", through=True, depth="id")          # without `also`: her
    assert both["items"] == [{"id": "sight:%s" % CV.tkey(T + 310)}]         # sighting of a stand-off is of both cats
    mine = built["lab"].earliest_by(CV.TOM, "PERCEPT_OF", through=True, also="ABOUT", depth="id")
    assert mine["items"] == [{"id": "tomsight:3"}]
    last = built["lab"].last_seen(CV.TOM)
    assert last["items"][0]["id"] == "tomsight:3" and last["items"][1]["pin_basis"] == "stored"
    assert last["world_moves_after_his_last_sighting"] == 1


def test_the_founders_name_for_the_tom_is_a_claim_beside_the_record(built):
    claim = built["view"].current["nameclaim:" + CV.TOM]
    assert claim["k"] == "assess" and claim["by"] == "founder" and claim["body"]["name"] == "Cinder"
    assert claim["body"]["target"] == CV.TOM and claim["visibility"] == "lab"
    assert built["du"].get("nameclaim:" + CV.TOM)["status"] == "insufficient"
    assert "Cinder" not in repr([r for r in built["vols"][CV.WORLD]])


# ---- D-1240: the pin says how it was made

def test_a_percept_pin_is_marked_inferred_with_its_rule(built):
    rels = {r["id"]: r for r in built["vols"][CV.DU] if r["k"] == "rel" and r["t"] == "PERCEPT_OF/1"}
    sight = rels["percept_of:sight:%s>catst:%s" % (CV.tkey(T + 10), CV.tkey(T))]
    assert sight["body"]["pin_basis"] == "inferred" and sight["body"]["pin_rule"].startswith("nearest_earlier_state_v1")
    assert rels["percept_of:call:1>catcall:1"]["body"]["pin_basis"] == "stored"
    assert all(r["body"].get("pin_basis") in ("inferred", "stored") for r in rels.values())
    a = built["lab"].last_seen()
    assert a["items"][1]["pin_basis"] == "inferred" and a["items"][1]["pinned_rev"] == 1
    assert "pin_basis" not in repr(built["du"].last_seen())


# ---- D-1236: generic entity questions in the base door

def test_base_door_earliest_by_link(built):
    lab, du = built["lab"], built["du"]
    a = lab.earliest_by(CV.ENTITY, "PERCEPT_OF", types=["SIGHTING", "LOOK"], through=True, depth="id")
    assert a["status"] == "unique" and a["items"] == [{"id": "sight:%s" % CV.tkey(T + 10)}] and a["when"] == T + 10
    z = lab.earliest_by(CV.ENTITY, "PERCEPT_OF", last=True, types=["SIGHTING", "LOOK"], through=True, depth="id")
    assert z["items"] == [{"id": "look:2"}]
    assert lab.earliest_by(CV.ENTITY, "NAMED", depth="id")["items"] == [{"id": "naming:ash"}]      # soot is withdrawn
    assert lab.earliest_by("no:such", "ABOUT")["missing"] == D.NOT_FOUND
    hidden = du.earliest_by(CV.ENTITY, "ABOUT")                # the link is hidden from him: nothing, no leak
    assert hidden["status"] == "insufficient" and hidden["items"] == [] and hidden["missing"] == D.NOT_FOUND


def test_base_door_anti_join_matches_the_cat_question(built):
    a = built["lab"].without_link(CV.ENTITY, "PERCEPT_OF", types=CD.EVENT_TYPES, limit=50)
    u = built["lab"].unperceived(limit=50)
    assert a["unlinked"] == u["unperceived"] and a["records"] == u["world_events"]
    assert a["unlinked_by_type"] == u["unperceived_by_type"]
    assert {i["id"] for i in a["items"]} == {i["id"] for i in u["items"]}
    assert built["du"].without_link(CV.ENTITY, "PERCEPT_OF")["missing"] == D.NOT_FOUND
    assert built["lab"].without_link("no:such", "PERCEPT_OF")["missing"] == D.NOT_FOUND


def test_base_door_brackets_at_the_two_ends_of_a_link(built):
    a = built["lab"].across_brackets("REFERS_BACK")
    e = built["lab"].encounters()
    assert a["links"] == e["refer_backs"] and a["across_two_brackets"] == e["refer_backs_from_a_later_encounter"]
    assert a["from_a_bracket_to_none"] == e["refer_backs_from_an_encounter_to_a_record_in_none"]
    cross = [i for i in a["items"] if i["to_bracket"]]
    assert all(i["from_bracket"] != i["to_bracket"] for i in cross)
    assert built["du"].across_brackets("REFERS_BACK")["missing"] == D.NOT_FOUND
    assert built["lab"].across_brackets("NO_SUCH")["missing"] == D.NOT_FOUND


# ---- D-1238: a source volume on links

def test_from_vol_is_validated_like_to_vol(tmp_path):
    folder = str(tmp_path)
    _write(folder, "obs", [_rel("r:ok", "a", "b", from_vol="his", to_vol="his"),
                           _rel("r:early", "later", "b", from_vol="late", to_vol="his")])
    early = V.validate_dir(folder)
    assert early.ok and {u["id"] for u in early.unresolved} == {"r:ok", "r:early"}
    assert any(u["why"] == "source not written yet" and u["to_vol"] == "late" for u in early.unresolved)
    _write(folder, "his", [_blk("a"), _blk("b")])
    _write(folder, "late", [_blk("later")])
    rep = V.validate_dir(folder)
    assert rep.ok and rep.unresolved == [], rep.summary()
    P.build(folder)
    lab = D.Door(folder, "lab")
    try:
        assert lab.db.execute("SELECT from_vol, to_vol FROM edge WHERE rel_id='r:early'").fetchone() == ("late", "his")
    finally:
        lab.close()


def test_a_wrong_or_empty_from_vol_is_refused(tmp_path):
    folder = str(tmp_path)
    _write(folder, "his", [_blk("a"), _blk("b")])
    _write(folder, "obs", [_rel("r:wrong", "a", "b", from_vol="elsewhere"), _rel("r:empty", "a", "b", from_vol=""),
                           _rel("r:unknown", "nobody", "b", from_vol="obs")])
    rep = V.validate_dir(folder)
    by_id = {}
    for x in rep.errors:
        by_id.setdefault(x["id"], set()).add(x["rule"])
    assert by_id["r:wrong"] == {"V06"} and "V07" in by_id["r:empty"] and by_id["r:unknown"] == {"V06"}


def test_an_entity_link_must_point_at_a_record_not_at_a_link(tmp_path):
    folder = str(tmp_path)
    _write(folder, "w", [_blk("e", by="world", vis="lab"), _blk("x", by="world", vis="lab"),
                         _rel("r:1", "x", "e", t="OF_ENTITY/1"), _rel("r:bad", "x", "r:1", t="OF_ENTITY/1")])
    rep = V.validate_dir(folder)
    assert [(x["id"], x["rule"]) for x in rep.errors] == [("r:bad", "V20")]


# ---- D-1239: a confidence Du can read is his own

def _own(rid="own:1", target="deed:1", from_act="say:1", conf="fairly sure", **more):
    return _blk(rid, t="OWN_CONFIDENCE/1", k="assess",
                body={"rater": "du", "method": "he said so himself", "target": target, "from_act": from_act,
                      "confidence": conf}, **more)


def test_du_reads_his_own_stated_confidence_and_only_his(tmp_path):
    folder = str(tmp_path)
    _write(folder, "his", [_blk("deed:1"), _blk("say:1"), _own(),
                           _blk("judge:1", by="script", vis="lab", t="WORLD_CHECK/1", k="assess",
                                body={"rater": "script:x", "method": "m", "target": "deed:1", "confidence": 0.9},
                                status="candidate")])
    rep = V.validate_dir(folder)
    assert rep.ok, rep.summary()
    P.build(folder)
    du, lab = D.Door(folder, "du"), D.Door(folder, "lab")
    try:
        a = du.own_confidence("deed:1")
        assert a["status"] == "unique" and a["items"][0]["body"]["confidence"] == "fairly sure"
        assert a["items"][0]["by"] == "du" and "judge:1" not in repr(a)
        assert du.get("judge:1")["status"] == "insufficient"          # a script's rating never reaches him
        assert du.own_confidence("say:1")["missing"] == D.NOT_FOUND
        assert [i["id"] for i in lab.own_confidence("deed:1")["items"]] == ["own:1"]
    finally:
        du.close()
        lab.close()


@pytest.mark.parametrize("rec, rule", [
    (_own(by="script", status="established"), "V21"),                 # a script may not write it for him
    (dict(_own(), body=dict(_own()["body"], rater="script:conf_v1")), "V21"),
    (_own(from_act=""), "V21"),                                       # it must come from an act of his
    (_own(conf="certain"), "V21"),                                    # nothing is certain
    (_own(conf=0.9), "V21"),                                          # in his words, not a number
    (_own(target="world:1"), "V21"),                                  # only about a record of his own
    (_own(from_act="world:1"), "V21"),
])
def test_a_confidence_that_is_not_his_own_is_refused(tmp_path, rec, rule):
    folder = str(tmp_path)
    _write(folder, "his", [_blk("deed:1"), _blk("say:1"), _blk("world:1", by="world", vis="lab"), rec])
    rep = V.validate_dir(folder)
    assert rule in {x["rule"] for x in rep.errors if x["id"] == "own:1"}, rep.summary()


def test_every_other_assessment_stays_hidden_from_du(tmp_path):
    folder = str(tmp_path)
    _write(folder, "his", [_blk("deed:1"), _blk("a:1", t="OBSERVATION/1", k="assess",
                                                body={"rater": "du", "method": "m", "target": "deed:1"})])
    rep = V.validate_dir(folder)
    assert [(x["id"], x["rule"]) for x in rep.errors] == [("a:1", "V11")]
