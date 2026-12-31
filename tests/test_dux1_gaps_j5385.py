"""DuX1 format gaps closed by J-5385 (found by the first broad native writer, F-6304):

  1 identity   MAY_BE_SAME/1 assessments with ALIAS and CANONICAL links: several spellings resolve to one record,
               nothing is merged in the journal, a rejected claim is not followed
  2 order      `ord` on a relation, read from the edge table (`in_order`)
  3 indexed    body keys a PAYLOAD_TYPE declares `indexed`, counted without opening a record (`count_by`)
  4 assess     V18: an assessment names rater, method and a target that exists
  5 author     `by: agent`
  6 du         reader `du` is never told of a missing volume, in any question
  7 gate       an unknown question gets the not-found answer, not an exception

Lab only: volumes are written to pytest's temp folder; nothing under data/ is read or written; no model call.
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


def _blk(rid, t, body, k="block", by="script", vis="lab", status="candidate"):
    return {"k": k, "id": rid, "t": t, "by": by, "via": "j5385/1", "visibility": vis, "status": status,
            "origin": "imported", "body": body}


def _rel(rid, t, a, b, ord=None, status="candidate", vis="lab", by="script"):
    r = {"k": "rel", "id": rid, "t": t, "by": by, "via": "j5385/1", "visibility": vis, "status": status,
         "origin": "inferred", "tier": "asserted", "from": a, "to": b, "body": {}}
    if ord is not None:
        r["ord"] = ord
    return r


def _same(n, alias, root, status="candidate", by="script"):
    aid = "same:%d" % n
    return [_blk(aid, "MAY_BE_SAME/1", {"target": alias, "same_as": root, "respect": "name", "rater": by,
                                        "method": "by hand"}, k="assess", by=by, status=status),
            _rel("al:%d" % n, "ALIAS/1", aid, alias, status=status, by=by),
            _rel("ca:%d" % n, "CANONICAL/1", aid, root, status=status, by=by)]


def _write(folder, recs, vol="v", run="r-1"):
    J.run_conversion(str(folder), run, {vol: recs}, {vol: {"store": "fixture"}}, [vol])
    return V.validate_dir(str(folder))


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("gaps"))
    src = N.load_sources()
    vols, info = N.build(src)
    N.write_all(folder, vols)
    rep = V.validate_dir(folder)
    P.build(folder)
    return {"folder": folder, "src": src, "vols": vols, "info": info, "rep": rep, "view": J.load_view(folder),
            "door": DS.StreamDoor(folder, "lab")}


# ---------------------------------------------------------------- 1: identity
def test_spellings_resolve_to_one_record_and_nothing_is_merged(tmp_path):
    recs = [_blk("f:a", "OBJECT/1", {"name": "wander"}), _blk("f:b", "OBJECT/1", {"name": "wander (trail)"}),
            _blk("f:c", "OBJECT/1", {"name": "wander x2"}), _blk("f:d", "OBJECT/1", {"name": "other"}),
            _blk("f:e", "OBJECT/1", {"name": "not the same"})]
    recs += _same(1, "f:b", "f:a") + _same(2, "f:c", "f:b") + _same(3, "f:e", "f:a", status="rejected")
    types = [_blk("type:" + n, "PAYLOAD_TYPE/1", {"name": n, "versions": [1]}, status="established")
             for n in ("MAY_BE_SAME", "ALIAS", "CANONICAL")]
    assert _write(tmp_path, types, vol="schema", run="r-0").ok
    rep = _write(tmp_path, recs)
    assert rep.ok, rep.summary()
    P.build(str(tmp_path))
    d = D.Door(str(tmp_path), "lab")
    for rid in ("f:a", "f:b", "f:c"):                       # a chain of claims ends at one record
        assert d.canonical_of(rid) == "f:a"
    assert d.canonical_of("f:d") == "f:d" and d.canonical_of("f:e") == "f:e"      # no claim; a rejected claim
    a = d.same_as("f:c")
    assert a["canonical"] == "f:a" and [i["id"] for i in a["items"]] == ["f:a", "f:b", "f:c"]
    assert a["items"][1]["claim"] == "same:1" and a["items"][1]["status"] == "candidate"
    assert d.same_as("f:nope")["missing"] == D.NOT_FOUND
    assert all(d.get(r)["status"] == "unique" for r in ("f:a", "f:b", "f:c"))     # every spelling is still a record
    du = D.Door(str(tmp_path), "du")
    assert du.same_as("f:a")["missing"] == D.NOT_FOUND and du.same_as("f:a")["items"] == []
    d.close(), du.close()


def test_factory_counts_resolve_through_the_claims(built):
    ident, d = built["info"]["identity"], built["door"]
    assert ident["hop_spellings"] == 299 and ident["factory_records_on_a_stream"] == 295
    assert ident["identities_on_a_stream"] == ident["factory_records_on_a_stream"] - ident["same_claims"] < 295
    merged, as_written = d.factories_by_impact(200), d.factories_by_impact(200, same=False)
    assert as_written["identities"] == 295 and merged["identities"] == ident["identities_on_a_stream"]
    assert all(i["aliases"] == [] for i in as_written["items"])
    think = [i for i in merged["items"] if i["name"] == "InnerMonologueNode._think"][0]
    assert len(think["aliases"]) >= 4 and "candidates" in merged["identity_basis"]
    by_hand = {s["stream_id"] for _g, s in built["src"]["streams"] for h in s["hops"]
               if N.factory_ids(h["factory"])[0] in [think["factory"]] + think["aliases"]}
    assert think["streams"] == len(by_hand)
    # the claim is an assessment in the review volume; the FACTORY records are untouched and all still there
    view = built["view"]
    for alias in think["aliases"]:
        claim = view.current["same:" + alias]
        assert view.kind[claim["id"]] == "assess" and claim["_volume"] == N.REVIEW and claim["status"] == "candidate"
        assert claim["body"]["same_as"] == think["factory"] and view.current[alias]["t"] == "FACTORY/1"
    assert built["rep"].ok, built["rep"].summary()


def test_same_symbol_rule_does_not_guess():
    fac = {"fac:s:a": {"kind": "script", "names": ["wandering.perceive"]},
           "fac:s:b": {"kind": "script", "names": ["wandering.perceive (trail)"]},
           "fac:s:c": {"kind": "script", "names": ["wandering.perceive + store_fragment"]},      # two symbols
           "fac:s:d": {"kind": "script", "names": ["idle thought prompt"]},                      # none
           "fac:P-0001": {"kind": "prompt", "names": ["wandering.perceive"]}}                    # a prompt: by id only
    assert N.same_symbol_groups(fac) == [("wandering.perceive", "fac:s:a", ["fac:s:b"])]


# ---------------------------------------------------------------- 2: order on a relation
def test_ord_is_read_from_the_edge_table_without_opening_a_record(built, tmp_path):
    d = DS.StreamDoor(built["folder"], "lab")
    s = max((s for _g, s in built["src"]["streams"]), key=lambda s: len(s["hops"]))
    a = d.in_order("stream:" + s["stream_id"], "HOP_OF")
    assert [i["ord"] for i in a["items"]] == [h["order"] for h in s["hops"]]
    assert [i["record"]["id"] for i in a["items"]] == ["hop:%s:%02d" % (s["stream_id"], h["order"]) for h in s["hops"]]
    assert d.opened == []                                    # depth id: no journal file was opened
    d.close()
    recs = [_blk("p", "OBJECT/1", {"name": "p"})] + [_blk("c%d" % n, "OBJECT/1", {"name": "c"}) for n in range(3)]
    recs += [_rel("r0", "SUPPORTS/1", "c0", "p", ord=2), _rel("r1", "SUPPORTS/1", "c1", "p", ord=1),
             _rel("r2", "SUPPORTS/1", "c2", "p")]
    assert _write(tmp_path, recs).ok
    P.build(str(tmp_path))
    d = D.Door(str(tmp_path), "lab")
    assert [(i["record"]["id"], i["ord"]) for i in d.in_order("p", "SUPPORTS")["items"]] == \
        [("c1", 1), ("c0", 2), ("c2", None)]                 # a link with no ord sorts last
    d.close()


def test_a_bad_ord_is_refused(tmp_path):
    recs = [_blk("p", "OBJECT/1", {"name": "p"}), _blk("c", "OBJECT/1", {"name": "c"}),
            _rel("r", "SUPPORTS/1", "c", "p", ord="first")]
    rep = _write(tmp_path, recs)
    assert rep.has("V07") and "ord" in rep.errors[0]["msg"]


# ---------------------------------------------------------------- 3: indexed body keys
def test_count_by_an_indexed_key(built):
    d, src = built["door"], built["src"]
    a = d.count_by("LOSS", "how")
    want = {}
    for _g, s in src["streams"]:
        for h in s["hops"]:
            for x in h["drops_or_cuts"]:
                want[x["how"]] = want.get(x["how"], 0) + 1
    assert {i["value"]: i["count"] for i in a["items"]} == want and a["records_of_type"] == sum(want.values())
    nf = d.count_by("CHANGE", "needs_founder")
    assert {i["value"]: i["count"] for i in nf["items"]} == {
        "true": sum(1 for c in src["changes"] if c["needs_founder"] is True),
        "false": sum(1 for c in src["changes"] if c["needs_founder"] is False)}
    assert sum(i["count"] for i in d.count_by("BREACH", "confidence")["items"]) == 144
    undeclared = d.count_by("LOSS", "what")                  # not declared: no answer, and it says why
    assert undeclared["items"] == [] and "not declared indexed" in undeclared["missing"][0]
    du = DS.StreamDoor(built["folder"], "du")
    assert du.count_by("LOSS", "how")["missing"] == D.NOT_FOUND
    du.close()


def test_indexed_must_be_a_list_of_key_names(tmp_path):
    rep = _write(tmp_path, [_blk("type:X", "PAYLOAD_TYPE/1", {"name": "X", "versions": [1], "indexed": "how"},
                                 status="established")], vol="schema")
    assert rep.has("V07") and "indexed" in rep.errors[0]["msg"]


# ---------------------------------------------------------------- 4: assess validation
@pytest.mark.parametrize("drop", ["rater", "method", "target"])
def test_an_assessment_must_name_rater_method_and_target(tmp_path, drop):
    body = {"rater": "an agent", "method": "code reading", "target": "x", "outcome": "breach"}
    del body[drop]
    rep = _write(tmp_path, [_blk("x", "OBJECT/1", {"name": "x"}), _blk("a", "BREACH/1", body, k="assess")])
    assert [e["rule"] for e in rep.errors] == ["V18"] and drop in rep.errors[0]["msg"]


def test_an_assessment_target_must_exist_or_be_in_a_named_other_volume(tmp_path):
    body = {"rater": "an agent", "method": "code reading", "target": "nowhere"}
    rep = _write(tmp_path / "a", [_blk("a", "BREACH/1", body, k="assess")])
    assert [e["rule"] for e in rep.errors] == ["V18"] and "does not exist" in rep.errors[0]["msg"]
    rep = _write(tmp_path / "b", [_blk("a", "BREACH/1", dict(body, target_vol="other"), k="assess")])
    assert rep.ok and [u["to"] for u in rep.unresolved] == ["nowhere"]       # not written yet: listed, not refused
    good = [_blk("x", "OBJECT/1", {"name": "x"}), _blk("a", "BREACH/1", dict(body, target="x"), k="assess")]
    assert _write(tmp_path / "c", good).ok
    rep = _write(tmp_path / "d", [_blk("x", "OBJECT/1", {"name": "x"}),
                                  _blk("a", "MAY_BE_SAME/1", dict(body, target="x"), k="assess")])
    assert {e["msg"].split()[-1] for e in rep.errors} == {"same_as", "respect"}   # sameness names its respect
    rep = _write(tmp_path / "e", [_blk("a", "BREACH/1", dict(body, target="x"), k="assess", vis="du")])
    assert rep.has("V11")                                    # an assessment is never readable by Du


def test_every_assessment_the_stream_writer_makes_passes(built):
    view = built["view"]
    kinds = [r for r in view.current.values() if view.kind[r["id"]] == "assess"]
    assert {r["t"] for r in kinds} == {"BREACH/1", "CHARTER/1", "MAY_BE_SAME/1"} and built["rep"].ok
    for r in kinds:
        assert r["body"]["rater"] and r["body"]["method"] and r["body"]["target"] in view.current


# ---------------------------------------------------------------- 5: an agent as author
def test_by_agent_is_an_author_and_its_candidates_stay_hidden(tmp_path, built):
    assert _write(tmp_path / "a", [_blk("x", "OBJECT/1", {"name": "x"}, by="agent")]).ok
    rep = _write(tmp_path / "b", [_blk("x", "OBJECT/1", {"name": "x"}, by="agent", vis="du")])
    assert rep.has("V11")
    rep = _write(tmp_path / "c", [_blk("x", "OBJECT/1", {"name": "x"}, by="robot")])
    assert rep.has("V07")
    by = {r["by"] for r in built["view"].current.values() if r["t"] in ("BREACH/1", "CHARTER/1")}
    assert by == {"agent"}


# ---------------------------------------------------------------- 6 and 7: reader du, and an unknown question
def _du(rid, text, ts):
    return {"k": "block", "id": rid, "t": "OBSERVATION/1", "by": "du", "via": "j5385/1", "visibility": "du",
            "origin": "experienced", "status": "established", "times": {"experienced": ts}, "body": {"content": text}}


def test_du_is_never_told_of_a_missing_volume_in_any_question(tmp_path):
    folder = str(tmp_path)
    J.run_conversion(folder, "b-1", {"b": [_du("b:far", "dandelion far", 100.0)]}, {"b": {"store": "fixture"}}, ["b"])
    J.run_conversion(folder, "a-1", {"a": [_du("a:near", "dandelion near", 101.0), _du("a:p", "parent", 500.0),
                                           dict(_rel("r", "SUPPORTS/1", "b:far", "a:p", ord=1, vis="du", by="du",
                                                     status="established"))]},
                     {"a": {"store": "fixture"}}, ["a"])
    assert V.validate_dir(folder).ok
    P.build(folder)
    os.remove(J.volume_path(folder, "b"))
    du, lab = D.Door(folder, "du"), D.Door(folder, "lab")
    asked = {"around": lambda d: d.around(100.0, 10), "find_word": lambda d: d.find_word("dandelion"),
             "what_changed": lambda d: d.what_changed("b", 0), "in_order": lambda d: d.in_order("a:p", "SUPPORTS", depth="body"),
             "chain": lambda d: d.chain([{"q": "find_word", "word": "dandelion"}])}
    for name, ask in asked.items():
        seen, told = ask(du), ask(lab)
        assert "volume" not in str({k: v for k, v in seen.items() if k != "args"}), name
        assert seen["status"] != "partial", name
        if name != "chain":                                   # a chain reports its steps' statuses, not their parts
            assert "volume b is missing" in str(told), name   # the lab reader is still told
    assert [i["id"] for i in du.around(100.0, 10)["items"]] == ["a:near"]
    assert du.what_changed("b", 0)["status"] == "insufficient"
    du.close(), lab.close()


def test_an_unknown_question_gets_the_not_found_answer(built):
    for reader in ("lab", "du"):
        d = DS.StreamDoor(built["folder"], reader)
        a = d._gate("no_such_question", {"x": 1})
        assert a["status"] == "insufficient" and a["items"] == [] and a["missing"] == D.NOT_FOUND
        assert a["q"] == "no_such_question"
        d.close()
