"""DuX1 native writer #2 (scripts/dux1/native_streams.py), the five factory flow door questions
(scripts/dux1/door_streams.py), and the door's uniform answer to reader `du` when a volume cannot be read
(jsondu sec 3.4b rule 4, in get / evidence_for / situation).

Reads docs/reviews/factory_flow and docs/staged read-only; volumes are written to pytest's temp folder. Lab only: no
model call, nothing under data/ is read or written, nothing in Du imports the code under test.
"""
import os
import sys

import pytest

DUX1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dux1")
sys.path.insert(0, DUX1)

import door as D              # noqa: E402
import door_streams as DS     # noqa: E402
import journal as J           # noqa: E402
import native_streams as N    # noqa: E402
import projection as P        # noqa: E402
import validate as V          # noqa: E402


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("streams"))
    src = N.load_sources()
    vols, info = N.build(src)
    N.write_all(folder, vols, upto=2)                 # schema and the review only: the map has written nothing
    early = V.validate_dir(folder)
    N.write_all(folder, vols)
    rep = V.validate_dir(folder)
    P.build(folder)
    return {"folder": folder, "src": src, "vols": vols, "info": info, "early": early, "rep": rep,
            "view": J.load_view(folder), "door": DS.StreamDoor(folder, "lab")}


def _count(view, t):
    return sum(1 for r in view.current.values() if r.get("t") == t + "/1")


# ---------------------------------------------------------------- task 1: the writer
def test_counts_in_equal_counts_out(built):
    streams = [s for _g, s in built["src"]["streams"]]
    view = built["view"]
    hops = [h for s in streams for h in s["hops"]]
    want = {"STREAM": 61, "HOP": len(hops), "LOSS": sum(len(h["drops_or_cuts"]) for h in hops),
            "NEED": sum(len(s["optimal_need"]) for s in streams),
            "MISSING": sum(len(s["missing_at_destination"]) for s in streams),
            "BREACH": sum(len(s["principle_breaches"]) for s in streams),
            "CHANGE": len(built["src"]["changes"]), "CHARTER": len(built["src"]["charters"]),
            "PERCEPT_LINE": len(built["src"]["plines"])}
    assert len(streams) == 61 and want["CHANGE"] == 232 and want["CHARTER"] == 54 and want["PERCEPT_LINE"] == 32
    assert {t: _count(view, t) for t in want} == want
    # one link per row to what it belongs to
    for rel, block in (("INTO", "STREAM"), ("HOP_OF", "HOP"), ("LOST_AT", "LOSS"), ("NEED_OF", "NEED"),
                       ("MISSING_AT", "MISSING"), ("BREACH_ON", "BREACH"), ("CHARTER_OF", "CHARTER")):
        assert _count(view, rel) == want[block], rel
    assert _count(view, "PROPOSED_FOR") == sum(len(s["changes"]) for s in streams) == 178


def test_validator_is_clean_and_text_is_whole(built):
    assert built["rep"].ok, built["rep"].summary()
    assert built["rep"].errors == []
    view = built["view"]
    for _g, s in built["src"]["streams"][:10]:
        for h in s["hops"]:
            for n, d in enumerate(h["drops_or_cuts"], 1):
                body = view.current["loss:%s:%02d:%d" % (s["stream_id"], h["order"], n)]["body"]
                assert body["what"] == d["what"] and body["file_line"] == d["file_line"]


def test_every_record_is_script_lab_and_breaches_are_assessments(built):
    view = built["view"]
    for rec in view.current.values():
        # J-5385: what a tracing or charter agent judged is `by: agent`; everything else is the script's
        want = "agent" if rec["t"] in ("BREACH/1", "CHARTER/1") else "script"
        assert rec["by"] == want and rec["visibility"] == "lab", rec["id"]
    conf = {"stream:" + s["stream_id"]: s["confidence"] for _g, s in built["src"]["streams"]}
    breaches = [r for r in view.current.values() if r.get("t") == "BREACH/1"]
    for b in breaches:
        assert view.kind[b["id"]] == "assess" and b["body"]["method"] == "code reading"
        on = [r["to"] for r in view.current.values() if r.get("t") == "BREACH_ON/1" and r["from"] == b["id"]]
        assert len(on) == 1 and b["body"]["confidence"] == conf[on[0]]
    # no assessment was written onto a factory: a FACTORY body has no breach, charter or change key
    for f in (r for r in view.current.values() if r.get("t") == "FACTORY/1"):
        assert set(f["body"]) == {"key", "kind", "name", "names", "census", "census_file"}


def test_one_factory_id_however_many_streams_name_it(built):
    view = built["view"]
    exec_hops = {r["from"] for r in view.current.values() if r.get("t") == "RUNS_AT/1" and r["to"] == "fac:P-0009"}
    assert len({h.split(":")[1] for h in exec_hops}) >= 3            # several streams, one FACTORY record
    assert view.current["fac:P-0009"]["body"]["census"]["id"] == "P-0009"


def test_two_owners_and_cross_volume_links_name_their_volume(built):
    view, rep, early = built["view"], built["rep"], built["early"]
    owners = V.kind_owners(built["folder"])
    assert owners["FACTORY"] == owners["HOP"] == N.MAP and owners["BREACH"] == owners["CHANGE"] == N.REVIEW
    for rec in view.current.values():
        t = rec["t"].split("/")[0]
        assert rec["_volume"] == owners[t], rec["id"]                 # rule 2
        if view.kind[rec["id"]] == "rel" and rec["_volume"] == N.REVIEW and not rec["to"].startswith("principle:"):
            assert rec.get("to_vol") == N.MAP and rec["from"] in view.current \
                and view.current[rec["from"]]["_volume"] == N.REVIEW   # rule 1: the link is in the asserting volume
    # rule 5: written before the map, every cross link was unresolved, not refused
    # J-5385: an assessment's target in the map is unresolved the same way until the map writes
    cross = sum(1 for r in built["vols"][N.REVIEW] if r.get("to_vol") == N.MAP or r["body"].get("target_vol") == N.MAP)
    cross += sum(1 for r in built["vols"][N.REVIEW] if r["t"] == "MAY_BE_SAME/1")      # it names two map records
    assert early.ok and len(early.unresolved) == cross > 900
    # after the map wrote, what stays unresolved is only files a change names and no hop traced
    assert {u["to"].split(":")[0] for u in rep.unresolved} == {"file"}
    assert len({u["to"] for u in rep.unresolved}) == built["info"]["files_touched_not_traced"]


def test_relation_types_are_declared_only_for_rows_that_exist(built):
    view = built["view"]
    declared = {r["body"]["name"] for r in view.current.values() if r.get("t") == "REL_TYPE/1"}
    used = {r["t"].split("/")[0] for r in view.current.values() if view.kind[r["id"]] == "rel"}
    assert declared == used and declared
    few = dict(built["src"], changes=[], charters=[])
    vols, _info = N.build(few)
    names = {r["body"]["name"] for r in vols[N.SCHEMA] if r["t"] == "REL_TYPE/1"}
    assert "TOUCHES" not in names and "CHARTER_OF" not in names and "HOP_OF" in names


def test_round_trip_of_every_stream_equals_its_source_object(built):
    for _g, s in built["src"]["streams"]:
        assert N.stream_back(built["view"], s["stream_id"]) == s, s["stream_id"]


def test_second_run_with_the_same_sources_writes_nothing(built, tmp_path):
    import shutil
    folder = str(tmp_path / "again")
    shutil.copytree(built["folder"], folder)
    counts = N.write(folder, "streams-map-2", N.MAP, built["vols"][N.MAP])
    assert counts["new"] == counts["rev"] == counts["tombstone"] == 0 and counts["unchanged"] == len(built["vols"][N.MAP])


# ---------------------------------------------------------------- task 2: the door questions
DEST = "Reply to Travis (Voice output)"


def _bounded(a, limit):
    assert a["status"] in ("unique", "multiple") and a["items"] and len(a["items"]) <= limit <= D.MAX_ROWS
    assert a["reader"] == "lab" and a["missing"] == []


def test_losses_on_path_in_hop_order(built):
    d, src = built["door"], built["src"]
    a = d.losses_on_path(DEST)
    _bounded(a, a["args"]["limit"])
    want = [(s["stream_id"], h["order"], x["what"]) for _g, s in src["streams"] if s["destination"] == DEST
            for h in s["hops"] for x in h["drops_or_cuts"]]
    assert [(i["stream"][7:], i["order"], i["what"]) for i in a["items"]] == want and not a["truncated"]
    assert all(i["at"] for i in a["items"])
    one = d.losses_on_path(DEST, limit=1)
    assert len(one["items"]) == 1 and one["truncated"]
    assert d.losses_on_path(DEST, limit=10 ** 6)["args"]["limit"] == D.MAX_ROWS
    assert d.losses_on_path("no such destination")["status"] == "insufficient"


def test_unmet_needs_say_where_the_information_already_exists(built):
    a = built["door"].unmet_needs(DEST)
    _bounded(a, a["args"]["limit"])
    want = [m for _g, s in built["src"]["streams"] if s["destination"] == DEST for m in s["missing_at_destination"]]
    assert [(i["info"], i["exists_where"], i["why_not_arriving"]) for i in a["items"]] == \
        [(m["info"], m["exists_where"], m["why_not_arriving"]) for m in want]


def test_factories_by_impact_ranks_by_streams_then_losses(built):
    a = built["door"].factories_by_impact(10, same=False)       # each FACTORY record as written (J-5385)
    _bounded(a, 10)
    assert a["truncated"] and len(a["items"]) == 10
    keys = [(-i["streams"], -i["losses"], -i["breaches_at"]) for i in a["items"]]
    assert keys == sorted(keys)
    top = a["items"][0]
    by_hand = {s["stream_id"] for _g, s in built["src"]["streams"] for h in s["hops"]
               if top["factory"] in N.factory_ids(h["factory"])}
    assert top["streams"] == len(by_hand) and top["name"]


def test_changes_for_a_file_with_streams_and_destinations(built):
    d = built["door"]
    a = d.changes_for("core/orchestrator.py", limit=200)
    _bounded(a, 200)
    want = {"chg:" + c["cid"] for c in built["src"]["changes"]
            if any("core/orchestrator.py" in N.PATH.findall(f) or "core/orchestrator.py" in f for f in c["files"])}
    assert {i["change"] for i in a["items"]} == want and a["file_traced"] is True
    assert any(i["streams"] and i["destinations"] for i in a["items"])
    untraced = sorted({u["to"] for u in built["rep"].unresolved})[0]
    b = d.changes_for(untraced)
    assert b["items"] and b["file_traced"] is False            # a link to a file the map never wrote still answers


def test_breaches_by_principle_counts_every_breach_once_per_principle_cited(built):
    a = built["door"].breaches_by_principle()
    _bounded(a, a["args"]["limit"])
    total = sum(len(N.cited(b["principle"])) for _g, s in built["src"]["streams"] for b in s["principle_breaches"])
    assert sum(i["breaches"] for i in a["items"]) == total
    assert [i["breaches"] for i in a["items"]] == sorted((i["breaches"] for i in a["items"]), reverse=True)


def test_reader_du_gets_nothing_from_any_of_the_five(built):
    du = DS.StreamDoor(built["folder"], "du")
    for a in (du.losses_on_path(DEST), du.unmet_needs(DEST), du.factories_by_impact(), du.changes_for("core/orchestrator.py"),
              du.breaches_by_principle()):
        assert a["status"] == "insufficient" and a["items"] == [] and a["missing"] == D.NOT_FOUND
    assert du.get("fac:P-0009")["missing"] == D.NOT_FOUND
    du.close()


def test_the_existing_door_walks_the_new_links_by_their_declared_names(built):
    ev = built["door"].evidence_for("fac:P-0009", 1, 200, "id")
    read = {i["link"]["read_as"] for i in ev["items"]}
    assert {"RUNS_HOP", "CHANGED_BY", "SITE_OF_BREACH"} <= read
    assert all(i["link"]["status"] == "candidate" for i in ev["items"])


# ---------------------------------------------------------------- task 3: reader du and a volume that cannot be read
def _rec(rid, vis, text, by="du"):
    return {"k": "block", "id": rid, "t": "OBSERVATION/1", "by": by, "via": "t3/1", "visibility": vis,
            "origin": "experienced" if by == "du" else "imported", "status": "established" if by == "du" else "candidate",
            "body": {"content": text}}


def _link(rid, a, b, vis, to_vol):
    return {"k": "rel", "id": rid, "t": "SUPPORTS/1", "by": "du" if vis == "du" else "script", "via": "t3/1",
            "visibility": vis, "origin": "inferred", "tier": "asserted",
            "status": "established" if vis == "du" else "candidate", "from": a, "to": b, "to_vol": to_vol, "body": {}}


@pytest.fixture()
def gone(tmp_path):
    """Volume `a` (kept) and volume `b` (deleted after the projection is built). For reader du:
       a:gone_link -> b:far (du, volume gone)      a:hid_link -> a:secret (hidden)      a:lonely (no link at all)
       bracket br:1 in `a` with members a:m1 and b:far; bracket br:2 in `b` with member a:m1."""
    folder = str(tmp_path)
    a = [_rec("a:gone_link", "du", "one"), _rec("a:hid_link", "du", "two"), _rec("a:lonely", "du", "three"),
         _rec("a:secret", "lab", "hidden", by="script"), _rec("a:m1", "du", "four"),
         _link("rel:gone", "a:gone_link", "b:far", "du", "b"), _link("rel:hid", "a:hid_link", "a:secret", "lab", "a"),
         {"k": "bracket", "id": "br:1", "t": "EPISODE/1", "by": "du", "via": "t3/1", "visibility": "du"},
         {"k": "member", "id": "br:1:m", "br": "br:1", "by": "du", "via": "t3/1", "visibility": "du",
          "add": ["a:m1", "b:far"]}]
    b = [_rec("b:far", "du", "five"),
         {"k": "bracket", "id": "br:2", "t": "EPISODE/1", "by": "du", "via": "t3/1", "visibility": "du"},
         {"k": "member", "id": "br:2:m", "br": "br:2", "by": "du", "via": "t3/1", "visibility": "du", "add": ["a:m1"]}]
    J.run_conversion(folder, "b-1", {"b": b}, {"b": {"store": "fixture"}}, ["b"])
    J.run_conversion(folder, "a-1", {"a": a}, {"a": {"store": "fixture"}}, ["a"])
    assert V.validate_dir(folder).ok
    P.build(folder)
    whole = {"get": D.Door(folder, "du").get("b:far"), "sit": D.Door(folder, "du").situation("a:m1")}
    os.remove(J.volume_path(folder, "b"))
    return folder, whole


def _same(x, y):
    """Equal apart from the echo of the question asked."""
    return {k: v for k, v in x.items() if k != "args"} == {k: v for k, v in y.items() if k != "args"}


def test_du_get_of_a_record_in_a_missing_volume_reads_as_never_written(gone):
    folder, whole = gone
    assert whole["get"]["status"] == "unique"                     # with the volume present he could read it
    du, lab = D.Door(folder, "du"), D.Door(folder, "lab")
    lost, never, hidden = du.get("b:far"), du.get("b:never"), du.get("a:secret")
    assert _same(lost, never) and _same(lost, hidden)
    assert lost["status"] == "insufficient" and lost["missing"] == D.NOT_FOUND and "volume" not in str(lost)
    seen = lab.get("b:far")                                       # the lab reader is still told
    assert seen["status"] == "partial" and seen["missing"] == ["volume b is missing"]
    du.close(), lab.close()


def test_du_evidence_for_is_the_same_for_gone_hidden_and_no_link(gone):
    folder, _whole = gone
    du, lab = D.Door(folder, "du"), D.Door(folder, "lab")
    lost, hid, none = du.evidence_for("a:gone_link"), du.evidence_for("a:hid_link"), du.evidence_for("a:lonely")
    assert _same(lost, hid) and _same(lost, none)
    assert lost["status"] == "insufficient" and lost["items"] == [] and "volume" not in str(lost)
    seen = lab.evidence_for("a:gone_link")
    assert seen["status"] == "partial" and "volume b is missing" in seen["missing"]
    du.close(), lab.close()


def test_du_situation_never_names_a_missing_volume(gone):
    folder, whole = gone
    assert [i["bracket"] for i in whole["sit"]["items"]] == ["br:1", "br:2"]
    du, lab = D.Door(folder, "du"), D.Door(folder, "lab")
    sit = du.situation("a:m1")
    assert sit["status"] == "unique" and sit["missing"] == [] and "volume" not in str(sit)
    assert [i["bracket"] for i in sit["items"]] == ["br:1"]       # br:2 lives in the missing volume: no such bracket
    assert [m["id"] for m in sit["items"][0]["members"]] == ["a:m1"] and "unreachable" not in sit["items"][0]
    far = du.situation("b:far")                                   # projection alone still lists his membership
    assert "volume" not in str(far) and far["status"] != "partial"
    seen = lab.situation("a:m1")
    assert seen["status"] == "partial" and "volume b is missing" in seen["missing"]
    assert any(i.get("unreachable") for i in seen["items"])
    du.close(), lab.close()
