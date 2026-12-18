"""Spec 4.7: the converter from prototype (scripts/dux1) volumes. A generated prototype-format sample covers every
kind in the mapping table; the real lab volume is converted too when it is on disk."""
import json
import os

import pytest

import common as C
from scripts.dux1n import convert as CV, open_volume, prove

P0 = os.path.join(C.ROOT, "docs", "lab", "dux1_phase0", "volumes")


def p0(k, seq, id, **kw):
    r = {"k": k, "seq": seq, "id": id, "by": "script", "via": "to_dux1/0.1", "visibility": "lab"}
    r.update(kw)
    r["sum"] = "0" * 16
    return r


def sample(folder):
    """Write a small prototype folder: schema.dux1 (types) and memory.dux1 (every prototype kind)."""
    os.makedirs(folder)
    schema = [{"dux1": 1, "volume": "schema", "schema": "du-0"},
              p0("block", 1, "reltype:SUPPORTS", t="REL_TYPE/1", status="established", origin="generated",
                 body={"name": "SUPPORTS", "inverse": "SUPPORTED_BY", "chains": False, "tier_ceiling": "influences",
                       "basis": None}),
              p0("space", 2, "space:place", t="SPACE/1", kind="discrete", parent=None, axes=[{"id": "axis:place", "meaning": None}]),
              p0("checkpoint", 3, "cp:run1:schema", note="end of run")]
    del schema[3]["by"], schema[3]["via"], schema[3]["visibility"]
    world = [{"dux1": 1, "volume": "world", "schema": "du-0"},
             p0("block", 1, "obj:far", t="OBJECT/1", by="world", body={"name": "a far thing"})]
    mem = [{"dux1": 1, "volume": "memory", "schema": "du-0"},
           p0("block", 1, "frag:1", t="FRAGMENT/1", by="du", visibility="du", origin="imported", times={"recorded": 5.5},
              src={"store": "db", "pk": "1"}, body={"text": "one", "gone": None, "list": [1, None], "big": 2 ** 60}),
           p0("block", 2, "frag:2", t="FRAGMENT/1", by="du", visibility="du", body={"text": "two"}),
           p0("rel", 3, "rel:1", t="SUPPORTS/1", tier="asserted", status="established", **{"from": "frag:1", "to": "frag:2"},
              to_rev=1, ord=2, chain=["rel:0"], body={"why": "x"}),
           p0("rel", 4, "rel:2", t="INVENTED_HERE/1", tier="observed", status="established", **{"from": "frag:1", "to": "obj:far"}),
           p0("rel", 5, "rel:3", t="SUPPORTS/1", tier="asserted", **{"from": "frag:2", "to": "obj:elsewhere"}, to_vol="other"),
           p0("bracket", 6, "br:1", t="EPISODE/1", add=["frag:1"], evidence="time window"),
           p0("member", 7, "mem:br:1", br="br:1", add=["frag:1", "frag:2"]),
           p0("rev", 8, "frag:1", t="FRAGMENT/1", rev=2, replaces=1, of_kind="block", by="du", visibility="du",
              body={"text": "one, revised"}),
           p0("rev", 9, "mem:br:1", rev=2, replaces=1, of_kind="member", br="br:1", add=["frag:2", "frag:3"]),
           p0("pattern", 10, "pattern:1", t="ROLE_PATTERN/1", by="world",
              body={"roles": {"event": {"literal": "storm_impact"}, "receiver": {"id": "frag:1"},
                              "outcome": {"literal": ["bark", "edge"], "held_in": "body.row"}}}),
           p0("pattern", 11, "pattern:2", t="ROLE_PATTERN/1", body={"roles": {"only": {"id": "frag:1"}}}),
           p0("assess", 12, "assess:1", t="ASSESS/1", body={"target": "rel:1", "rater": "gemma3:12b@judge1",
                                                          "method": "pair_read/2", "dimension": "agreement",
                                                          "number": 0.8, "verdict": "for", "note": "kept"}),
           p0("assess", 13, "own:1", t="OWN_CONFIDENCE/1", by="du", visibility="du",
              body={"target": "frag:1", "rater": "du", "method": "own/1", "number": 0.7, "words": "fairly sure",
                    "from_act": "act:9"}),
           p0("measure", 14, "measure:1", t="MEASURE/1", body={"about": "frag:2", "method": "length", "value": 3,
                                                             "space": "space:chars", "numkind": "count"}),
           p0("measure", 15, "measure:2", t="MEASURE/1", body={"about": "free text, not a record", "verdict": "NOT HELPFUL",
                                                             "null": None}),
           p0("block", 16, "emb:1", t="EMBEDDING/1", body={"block": "frag:1", "space": "space:e", "model": "m",
                                                         "dimension": 3, "vector": {"$b64": C.vec_b64([1, 2, 3])}}),
           p0("geom", 17, "geom:1", t="SOUND_STRING/1", by="instrument", origin="measured", body={"pts": [1, 2]}),
           p0("member", 18, "mem:br:1b", br="br:1", add=["frag:9"], remove=[]),
           p0("tombstone", 19, "tomb:1", of="rel:3", why="source row gone"),
           p0("tombstone", 20, "tomb:2", of="mem:br:1b", why="group emptied"),
           p0("rel", 21, "rel:3", t="SUPPORTS/1", tier="asserted", **{"from": "frag:2", "to": "frag:1"}),   # id written again
           p0("quarantine", 22, "q:1", from_seq=4, to_seq=4, why="bad type"),
           p0("checkpoint", 23, "cp:run1:memory", note="end of run"),
           p0("mystery", 24, "x:1", body={})]
    for name, rows in (("schema", schema), ("world", world), ("memory", mem)):
        with open(os.path.join(folder, name + ".dux1"), "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return folder


def convert(d, vol="memory"):
    src = sample(os.path.join(d, "p0"))
    res = CV.convert_volume(os.path.join(src, vol + ".dux1"), os.path.join(d, "out"), vol,
                            schema_file=os.path.join(src, "schema.dux1"), homes=CV.id_homes(src), at=C.T0)
    reg = CV.registry_from_p0(os.path.join(src, "schema.dux1"))
    return res, open_volume(os.path.join(d, "out", vol + ".dux1n"), "lab", registry=reg)


def test_generated_prototype_sample_converts_by_the_mapping_table():
    with C.tmpdir() as d:
        res, lab = convert(d)
        assert res["check"]["ok"], res["check"]
        assert res["records_in"] == 24 and res["stats"]["unconverted"] == 1 and res["unconverted"][0]["id"] == "x:1"
        f1 = lab.fetch(["frag:1"])[0]
        assert f1["rev"] == 2 and f1["body"]["text"] == "one, revised" and f1["who"] == "du" and f1["at"] == C.T0
        old = lab.history("frag:1")[0]
        assert old["body"]["_p0_seq"] == 1 and old["body"]["_p0_nulls"] == ["/body/gone"] and "gone" not in old["body"]
        assert old["body"]["list"] == [1, {"$null": True}] and old["body"]["big"] == str(2 ** 60)
        assert old["times"] == {"recorded": 5.5} and old["src"] == {"store": "db", "pk": "1"}     # carried whole
        # rel -> link with from / to ends, pin from to_rev, ord, chain kept in body
        r1 = lab.fetch(["rel:1"])[0]
        assert r1["k"] == "link" and r1["t"] == "SUPPORTS/1" and r1["tier"] == "asserted" and r1["status"] == "established"
        assert r1["ends"] == [{"id": "frag:1", "role": "from"}, {"id": "frag:2", "role": "to", "pin": 1, "ord": 2}]
        assert r1["body"]["chain"] == ["rel:0"] and r1["body"]["why"] == "x"
        # an unregistered type: candidate, lab; the end found in another prototype volume gets `vol`
        r2 = lab.history("rel:2")[0]
        assert r2["status"] == "candidate" and r2["visibility"] == "lab" and r2["body"]["_p0_status"] == "established"
        assert r2["ends"][1] == {"id": "obj:far", "role": "to", "vol": "world"}
        assert lab.fetch(["rel:2"]) == []                                       # quarantined (prototype seq 4)
        q = lab.fetch(["q:1"])[0]
        assert q["from_seq"] == q["to_seq"] == r2["seq"] and q["p0_from_seq"] == 4
        # the id written again after its tombstone gets a new id; the old one stays removed
        assert lab.history("rel:3")[0]["ends"][1] == {"id": "obj:elsewhere", "role": "to", "vol": "other"}
        assert lab.fetch(["rel:3"]) == [] and lab.fetch(["rel:3~2"])[0]["body"]["_p0_id"] == "rel:3"
        # bracket keeps no member list; membership is one MEMBER_OF/1 link per member; a removal is a tombstone
        br = lab.fetch(["br:1"])[0]
        assert "add" not in br and br["evidence"] == "time window"
        assert lab.members("br:1") == ["frag:2", "frag:3"]                      # after the member revision
        assert lab.as_of(lab.fetch(["frag:1"])[0]["seq"]).members("br:1") == ["frag:1", "frag:2"]
        m = lab.fetch(["mem:br:1:frag:2"])[0]
        assert m["t"] == "MEMBER_OF/1" and [e["role"] for e in m["ends"]] == ["member", "group"]
        assert lab.fetch(["mem:br:1:frag:9"]) == [] and len(lab.history("mem:br:1:frag:9")) == 1
        # pattern -> link, literals minted as TEXT/1 first; too few ends stays a block
        p1 = lab.fetch(["pattern:1"])[0]
        assert p1["k"] == "link" and p1["status"] == "candidate" and len(p1["ends"]) == 4
        assert [e["role"] for e in p1["ends"]] == ["event", "receiver", "outcome", "outcome"]
        assert all(e["id"].startswith("txt:") for e in p1["ends"] if e["role"] != "receiver")
        assert p1["ends"][2]["data"] == {"held_in": "body.row"} and p1["ends"][3]["ord"] == 1
        assert lab.fetch([p1["ends"][0]["id"]])[0]["body"] == {"text": "storm_impact"}
        p2 = lab.fetch(["pattern:2"])[0]
        assert p2["k"] == "block" and p2["body"]["_p0_kind"] == "pattern"
        # assess and measure -> reading
        a = lab.fetch(["assess:1"])[0]
        assert (a["k"], a["about"], a["rater"], a["method"], a["num"], a["space"], a["numkind"], a["verdict"]) == \
            ("reading", {"id": "rel:1"}, "model:gemma3:12b@judge1", "pair_read/2", 0.8, "space:agreement", "score", "for")
        assert a["body"]["note"] == "kept"
        own = lab.fetch(["own:1"])[0]
        assert own["rater"] == "du" and own["numkind"] == "probability" and own["body"]["words"] == "fairly sure"
        assert own["visibility"] == "du" and own["body"]["from_act"] == "act:9"
        m1 = lab.fetch(["measure:1"])[0]
        assert m1["k"] == "reading" and m1["about"] == {"id": "frag:2"} and m1["num"] == 3 and m1["numkind"] == "count"
        m2 = lab.fetch(["measure:2"])[0]
        assert m2["k"] == "block" and m2["body"]["_p0_kind"] == "measure" and "rated record" in m2["body"]["_p0_why_not_reading"]
        assert lab.readings("rel:1").rater.tolist() == ["model:gemma3:12b@judge1"]
        # EMBEDDING/1 -> vec; geom and checkpoint keep their kind; who defaults to by
        v = lab.fetch(["emb:1"])[0]
        assert v["k"] == "vec" and v["of"] == "frag:1" and v["space"] == "space:e" and v["dim"] == 3 and v["v"] == C.vec_b64([1, 2, 3])
        assert lab.fetch(["geom:1"])[0]["who"] == "instrument"
        cp = lab.fetch(["cp:run1:memory"])[0]
        assert cp["k"] == "checkpoint" and cp["cut"] == {"memory": cp["seq"] - 1} and cp["who"] == "script"
        x = lab.fetch(["p0:memory:24"])[0]
        assert x["t"] == "P0_UNCONVERTED/1" and x["body"]["record"]["k"] == "mystery"
        lab.close()
        du = open_volume(os.path.join(d, "out", "memory.dux1n"), "du",
                         registry=CV.registry_from_p0(os.path.join(d, "p0", "schema.dux1")))
        assert sorted(du.scan()) == ["frag:1", "frag:2", "own:1"]               # only what Du wrote himself
        du.close()


def test_schema_volume_turns_rel_types_into_link_types():
    with C.tmpdir() as d:
        res, lab = convert(d, "schema")
        assert res["check"]["ok"]
        lt = lab.fetch(["linktype:SUPPORTS"])[0]
        assert lt["t"] == "LINK_TYPE/1" and lt["body"]["state"] == "registered" and lt["body"]["inverse"] == "SUPPORTED_BY"
        assert [(r["role"], r["min"], r["max"]) for r in lt["body"]["roles"]] == [("from", 1, 1), ("to", 1, 1)]
        sp = lab.fetch(["space:place"])[0]
        assert sp["k"] == "space" and sp["kind"] == "discrete" and "parent" not in sp
        assert lab.fetch(["cp:run1:schema"])[0]["by"] == "script"
        lab.close()
        from scripts.dux1n.engine import load_registry
        reg = load_registry(os.path.join(d, "out"))                             # the registry loads from the sibling volume
        assert reg.registered("SUPPORTS/1") and reg.get("SUPPORTS/1")["tier_ceiling"] == "influences"


@pytest.mark.skipif(not os.path.exists(os.path.join(P0, "results.dux1")), reason="prototype lab volumes not on disk")
def test_real_prototype_volume_converts_and_checks():
    with C.tmpdir() as d:
        res = CV.convert_volume(os.path.join(P0, "results.dux1"), d, "results",
                                schema_file=os.path.join(P0, "schema.dux1"), at=C.T0)
        assert res["check"]["ok"], res["check"]
        assert res["records_out"] >= res["records_in"] and res["stats"].get("unconverted", 0) == 0
        lab = open_volume(os.path.join(d, "results.dux1n"), "lab", registry=CV.registry_from_p0(os.path.join(P0, "schema.dux1")))
        assert lab.count("link") >= 1 and lab.verify() == []
        lab.close()
