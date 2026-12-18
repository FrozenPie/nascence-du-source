"""DuX1 native writer #3 (scripts/dux1/cat_volumes.py) and the six entity questions (scripts/dux1/cat_door.py):
the cat as the world holds her and Du's own records of her, in two volumes linked across (jsondu sec 3.4b).

Fixture rows only: no live file is read, nothing under data/ is touched, volumes go to pytest's temp folder.
"""
import os
import sys

import pytest

DUX1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dux1")
sys.path.insert(0, DUX1)

import cat_door as CD         # noqa: E402
import cat_volumes as CV      # noqa: E402
import journal as J           # noqa: E402
import projection as P        # noqa: E402
import validate as V          # noqa: E402

T = 1000000.0


def _pub(ts, loc, act, frm=None, first=False):
    return {"ts": ts, "kind": "publish", "tuple": {"location": loc, "activity": act, "mood": "content", "hunger": 0.5,
                                                    "energy": 0.5, "in_transit": False}, "first": first, "from": frm}


def _ride(ts, text, arriving, place="study"):
    return {"ts": ts, "kind": "ride", "on": True, "text": text, "arriving": arriving, "his_place": place}


def fixture():
    return {
        "state": {"phase": "companion", "name": "Ash", "born_ts": 1.0, "appeared_ts": T - 5000, "quirks": {},
                  "firsts": {"first_lap": T - 4000}},
        "changes": [(1, _pub(T, "windowsill", "watching", first=True)),
                    (2, _pub(T + 100, "garden", "stalking", {"location": "windowsill", "activity": "watching"})),
                    (3, _pub(T + 9000, "doorstep", "waiting", {"location": "garden", "activity": "stalking"})),
                    (4, _pub(T + 20000, "lean_to", "sleeping", {"location": "doorstep", "activity": "waiting"}))],
        "rides": [(5, _ride(T + 10, "the cat sits on the windowsill.", True)),
                  (6, _ride(T + 60, "the cat watches a fly.", False)),
                  (7, _ride(T + 9100, "Ash waits on the doorstep.", True))],
        "hunts": [(1, {"ts": T + 500, "caught": True, "species": "mouse"})],
        "harm": [],
        "calls": [(1, {"ts": T + 50, "what": "puss", "by_name": False, "heard": True, "answered": True, "came": True,
                       "his": {"place": "study"}, "her": {"loc": "windowsill"}}),
                  (2, {"ts": T + 600, "what": "puss", "by_name": False, "heard": False, "answered": False,
                       "came": False, "why": "asleep", "his": {"place": "study"}, "her": {"loc": "garden"}})],
        "seek": [(1, {"ts": T + 700, "kind": "look", "his_place": "study", "her_loc": "garden", "her_act": "stalking",
                      "hidden": False, "in_his_place": False, "found": False, "looked_in": ["under_desk"]}),
                 (2, {"ts": T + 9200, "kind": "look", "his_place": "garden", "her_loc": "doorstep", "found": True,
                      "in_his_place": True, "looked_in": ["doorstep"]}),
                 (3, {"ts": T + 650, "kind": "go", "his_place": "garden", "from": "study", "heard_key": "cat_demand"})],
        "referents": [(1, {"ts": T + 20, "source": "census", "which": "grey", "text": "she is warm", "place": None}),
                      (2, {"ts": T + 9150, "source": "naming", "which": "grey", "text": "named her Ash", "place": "garden"}),
                      (3, {"ts": T + 30, "source": "react", "which": "grey", "text": "I stroke her", "place": "study"})],
        "frag_early": [{"fragment_id": "e1", "ts": T - 4500, "origin": "lived", "layer": "episodic",
                        "content": "a grey cat came to the door."}],
        "frag_naming": [{"fragment_id": "n1", "ts": T + 40, "origin": "action", "layer": "episodic",
                         "content": "(a deed, on the record) I gave her a name today: Soot. I chose it, and it is hers."},
                        {"fragment_id": "n2", "ts": T + 9150, "origin": "action", "layer": "episodic",
                         "content": "(a deed, on the record) I gave her a name today: Ash. I chose it, and it is hers."}],
        "frag_firsts": [{"fragment_id": "f1", "ts": T - 4000, "origin": "action", "layer": "episodic",
                         "content": "cat_first first lap — 1 time(s), most recent Jan 01."}],
        "frag_name": [{"fragment_id": "t1", "ts": T + 9160, "origin": "inner_thought", "layer": "episodic",
                       "content": "Naming her Ash changes nothing in her."},
                      {"fragment_id": "t3", "ts": T + 9110, "origin": "inner_thought", "layer": "episodic",
                       "content": "I named her Soot once, on the windowsill."},
                      {"fragment_id": "t2", "ts": T + 30000, "origin": "inner_thought", "layer": "episodic",
                       "content": "Ash is not here tonight."}],
    }


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("cat"))
    vols, info = CV.build(fixture())
    CV.write_all(folder, vols, upto=2)               # schema and Du only: the cat has written nothing yet
    early = V.validate_dir(folder)
    CV.write_all(folder, vols)
    rep = V.validate_dir(folder)
    P.build(folder)
    out = {"folder": folder, "vols": vols, "info": info, "early": early, "rep": rep, "view": J.load_view(folder),
           "lab": CD.CatDoor(folder, "lab"), "du": CD.CatDoor(folder, "du")}
    yield out
    out["lab"].close()
    out["du"].close()


def test_volumes_validate_and_links_resolve_once_the_cat_has_written(built):
    assert built["early"].ok and built["rep"].ok, built["rep"].summary()
    assert built["early"].unresolved and all(u["to_vol"] == CV.WORLD for u in built["early"].unresolved)
    assert built["rep"].unresolved == []


def test_build_is_pure_and_a_second_run_writes_nothing(built):
    vols, _ = CV.build(fixture())
    assert vols == built["vols"]
    counts = J.run_conversion(built["folder"], "again", {CV.DU: vols[CV.DU]}, {CV.DU: {}}, [CV.DU])
    assert counts["new"] == counts["rev"] == 0


def test_one_writer_per_volume_and_world_truth_is_hidden(built):
    for vol, by in ((CV.WORLD, {"world"}), (CV.DU, {"du", "script"}), (CV.OBS, {"script", "founder"})):
        assert {r["by"] for r in built["vols"][vol]} <= by
    assert all(r["visibility"] == "lab" for r in built["vols"][CV.WORLD] + built["vols"][CV.OBS])
    assert all(r["visibility"] == "du" for r in built["vols"][CV.DU] if r["k"] == "block")
    assert all(r["visibility"] == "lab" and r["to_vol"] == CV.WORLD for r in built["vols"][CV.DU] if r["k"] == "rel")


def test_every_record_has_a_source_and_no_record_of_his_carries_a_script_confidence(built):
    for r in built["vols"][CV.WORLD]:
        if r["k"] == "block":
            assert 0 < r["body"]["confidence"] < 1 and r.get("src"), r["id"]
    for r in built["vols"][CV.DU]:                   # D-1239: the writer's rule is not his confidence
        if r["k"] == "block":
            assert r["body"]["source"] and r.get("src") and "confidence" not in r["body"], r["id"]
    rule = built["view"].current["rule:" + CV.CONF_RULE]
    assert rule["visibility"] == "lab" and all(0 < v < 1 for v in rule["body"]["by_record_type"].values())
    assert built["du"].get("rule:" + CV.CONF_RULE)["status"] == "insufficient"


def test_his_record_holds_no_world_only_field(built):
    hidden = {"her_loc", "her_act", "hidden", "hunger", "energy", "heard", "why", "location", "activity"}
    for r in built["vols"][CV.DU]:
        if r["k"] == "block":
            assert not hidden & set(r["body"]), r["id"]
    call = {r["id"]: r for r in built["vols"][CV.DU]}["call:2"]          # she never answered: he holds no outcome
    assert "came" not in call["body"] and "percept_of:call:2>catcall:2" not in built["view"].current


def test_first_seen(built):
    a = built["lab"].first_seen()
    assert [(i["what"], i["id"]) for i in a["items"]] == [("first_sighting_on_record", "sight:%s" % CV.tkey(T + 10)),
                                                          ("earliest_record_of_any_kind", "frag:e1")]
    assert [i["id"] for i in built["du"].first_seen()["items"]] == [i["id"] for i in a["items"]]


def test_naming_is_inconsistent_for_lab_and_both_deeds_are_kept(built):
    a = built["lab"].naming()
    assert a["status"] == "inconsistent" and [i["record"]["body"]["name"] for i in a["items"]] == ["Soot", "Ash"]
    assert a["contradictions"][0]["t"] == "DISPUTED/1"
    b = built["du"].naming()                         # the dispute is a script's finding: Du gets his two deeds only
    assert b["status"] == "multiple" and "contradictions" not in b and len(b["items"]) == 2
    c = built["lab"].contradictions()
    assert len(c["items"]) == 1 and c["items"][0]["both_kept"]
    assert {x["record"]["body"]["outcome"] for x in c["items"][0]["checks"]} == {"matches_world_now",
                                                                                "differs_from_world_now"}


def test_last_seen_versus_where_the_world_has_her(built):
    a = built["lab"].last_seen()
    assert a["items"][0]["id"] == "look:2" and a["he_saw_her_at"] == "doorstep" and a["world_has_her_at"] == "lean_to"
    assert a["world_moves_after_his_last_sighting"] == 1 and a["items"][1]["pinned_rev"] == 1
    b = built["du"].last_seen()
    assert [i["id"] for i in b["items"]] == ["look:2"] and "world_has_her_at" not in b
    assert "lean_to" not in repr(b) and "doorstep" not in repr(b["items"][0]["record"]["body"].get("content"))


def test_unperceived_world_events(built):
    a = built["lab"].unperceived()
    got = {i["id"] for i in a["items"]}
    assert got == {"catst:%s" % CV.tkey(T + 100), "catst:%s" % CV.tkey(T + 20000), "cathunt:1", "catcall:2"}
    assert a["world_events"] == 8 and a["unperceived"] == 4


def test_lab_questions_tell_du_nothing(built):
    for q in ("unperceived", "contradictions", "encounters"):
        a = getattr(built["du"], q)()
        assert a["status"] == "insufficient" and a["items"] == [] and a["missing"] == ["not found"]
    assert built["du"].get(CV.ENTITY)["status"] == "insufficient"
    assert built["du"].follow("percept_of:look:2>catst:%s" % CV.tkey(T + 9000))["items"] == []


def test_encounters_and_a_later_one_refers_back(built):
    a = built["lab"].encounters()
    assert a["encounters"] == 2 and a["refer_backs"] == 2 and a["refer_backs_from_a_later_encounter"] == 1
    item = a["items"][0]                             # t1 speaks of a naming in its own encounter: not counted
    assert (item["later"]["id"], item["earlier"]) == ("frag:t3", "naming:soot")
    assert (item["later_encounter"], item["earlier_encounter"]) == ("enc:0002", "enc:0001")
    sit = built["lab"].situation("naming:soot")      # the base door finds the encounter from any member
    assert sit["items"][0]["bracket"] == "enc:0001"
    assert {"sight:%s" % CV.tkey(T + 10), "call:1", "mention:1"} <= {m["id"] for m in sit["items"][0]["members"]}


def test_world_check_sits_beside_a_missed_look_not_in_it(built):
    chk = built["view"].current["check:look:1"]
    assert chk["k"] == "assess" and chk["body"]["target"] == "look:1" and chk["body"]["her_loc"] == "garden"
    assert built["du"].get("check:look:1")["status"] == "insufficient"
    assert built["lab"].count_by("LOOK", "found")["items"] == [{"value": "false", "count": 1},
                                                               {"value": "true", "count": 1}]
