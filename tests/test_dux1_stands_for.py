"""DuX1 STANDS_FOR/1: one factory record that stands for several code stations (scripts/dux1/stands_claims.py,
validate.py rule V19, door.py members_of / stands_in / stations_of, door_streams.py factories_by_impact(split=)).

  1. a claim is appended (no revision, earlier bytes untouched), validates, and the door answers: parts in order,
     the composites a station is in, and a hop at the composite counted at each station only when `split` is on
  2. every V19 rule (and V18 / V06 where the older rules already cover the case)
  3. a rejected claim, a rejected part and a tombstoned claim are not followed
  4. with MAY_BE_SAME: a part resolves to its canonical; sameness is not followed INTO a composite; a composite
     inside a composite is opened
  5. the claim table is refused before anything is written
  6. old data (no such claim) validates and answers the same with `split` on or off
  7. the real table against the real stream records, in a temp copy

Lab only: volumes go to pytest's temp folder; nothing under data/ is read or written; no model call.
"""
import hashlib
import os
import sys

import pytest

DUX1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dux1")
sys.path.insert(0, DUX1)

import alias_claims as A      # noqa: E402
import door_streams as DS     # noqa: E402
import journal as J           # noqa: E402
import native_streams as N    # noqa: E402
import projection as P        # noqa: E402
import stands_claims as SC    # noqa: E402
import validate as V          # noqa: E402

M, R = N.MAP, N.REVIEW
F = "fac:s:"
NAMES = {"a": "x.one", "b": "x.two", "ab": "x.one + x.two", "c": "the one", "o": "outer -> x.one", "big": "all of it"}
HOPS = [("S1", 1, "a"), ("S1", 2, "b"), ("S1", 3, "ab"), ("S1", 4, "c"), ("S2", 1, "ab"), ("S2", 2, "o"),
        ("S3", 1, "big")]


def _fixture(folder):
    """Three streams over six spellings. `ab` names a and b; `c` is a rule alias of a; `o` is a caller of a;
    `big` covers `ab` and `o`. One breach is sited at `ab`. Written the way native_streams writes."""
    mp = [N._blk(M, "stream:" + s, "STREAM", {"stream_id": s}) for s in ("S1", "S2", "S3")]
    mp += [N._blk(M, F + k, "FACTORY", {"key": n, "kind": "script", "name": n, "names": [n]}) for k, n in NAMES.items()]
    for s, n, k in HOPS:
        hid = "hop:%s:%02d" % (s, n)
        mp += [N._blk(M, hid, "HOP", {"order": n, "factory": NAMES[k]}),
               N._rel(M, "HOP_OF", hid, "stream:" + s, "fixture", ord=n), N._rel(M, "RUNS_AT", hid, F + k, "fixture")]
    rule = N._blk(R, "same:" + F + "c", "MAY_BE_SAME", {"target": F + "c", "target_vol": M, "same_as": F + "a",
                                                       "respect": "code symbol", "rater": "script", "method": "rule"},
                  k="assess", origin="inferred")
    rv = [rule, N._rel(R, "ALIAS", rule["id"], F + "c", "rule", to_vol=M),
          N._rel(R, "CANONICAL", rule["id"], F + "a", "rule", to_vol=M),
          N._blk(R, "breach:1", "BREACH", {"n": 1}), N._rel(R, "BREACH_AT", "breach:1", F + "ab", "fixture", to_vol=M)]
    vols = {M: mp, R: rv}
    vols[N.SCHEMA] = N.schema_records(vols)
    N.write_all(folder, vols)
    return folder


AB = (F + "ab", SC.SEQ, [(1, F + "a"), (2, F + "b")], [], SC.FAIRLY, "x.one is called, then x.two")
O = (F + "o", SC.HOLDS, [(0, F + "outer"), (1, F + "a")], [], SC.SOMEWHAT, "def outer calls x.one")
BIG = (F + "big", SC.SEQ, [(1, F + "ab"), (2, F + "o")], ["a free-text part"], SC.UNSURE, "its lines hold both")


def _write(folder, stands):
    counts = SC.append(folder, SC.records(J.load_view(folder).current, stands))
    P.build(folder, allow_damaged=True)
    return counts


def _raw(folder, recs):
    """Append records as they are (no table check), so a malformed claim reaches the validator."""
    SC.append(folder, recs, run_id="raw-%d" % len(J.read_manifest(folder)["runs"]))
    return V.validate_dir(folder)


def _claim(folder, stand):
    return SC._records(*stand, J.load_view(folder).current)


def _revise(folder, rid, **change):
    cur = J.load_view(folder).current
    rec = {k: v for k, v in J.public(cur[rid]).items() if k not in ("seq", "sum", "rev")}
    SC.append(folder, [dict(rec, **change)], run_id="rev-%d" % len(J.read_manifest(folder)["runs"]))
    P.build(folder, allow_damaged=True)


def _digest(folder):
    out = {}
    for name in sorted(os.listdir(folder)):
        if name.endswith(J.EXT) or name == J.MANIFEST:
            with open(os.path.join(folder, name), "rb") as f:
                out[name] = hashlib.sha256(f.read()).hexdigest()
    return out


def _impact(folder, **kw):
    d = DS.StreamDoor(folder, "lab")
    try:
        ans = d.factories_by_impact(50, **kw)
    finally:
        d.close()
    return {k: v for k, v in ans.items() if k != "projection"}        # the stamp of which run it was built from


def _msgs(rep, rule="V19"):
    return " | ".join(e["msg"] for e in rep.errors if e["rule"] == rule)


def test_a_claim_is_appended_validates_and_the_door_answers(tmp_path):
    folder = _fixture(str(tmp_path))
    P.build(folder)
    before = _impact(folder)
    before_written = _impact(folder, same=False)
    with open(J.volume_path(folder, R), "rb") as f:
        old = f.read()
    facs = {rid: J.public(r) for rid, r in J.load_view(folder).current.items() if r.get("t") == "FACTORY/1"}
    counts = _write(folder, [AB, O])
    # 2 claims, 2 COMPOSITE links, 4 PART links; and in the schema volume the kinds they need, once
    assert (counts["rev"], counts["tombstone"]) == (0, 0) and counts["new"] > 8
    with open(J.volume_path(folder, R), "rb") as f:
        assert f.read().startswith(old)                                           # append only
    rep = V.validate_dir(folder)
    assert rep.ok, rep.summary()
    assert [u["to"] for u in rep.unresolved] == [F + "outer"]                    # named, not written yet
    view = J.load_view(folder)
    assert {rid: J.public(r) for rid, r in view.current.items() if r.get("t") == "FACTORY/1"} == facs   # no merge
    claim = view.current["stands:reading:" + F + "ab"]
    assert claim["k"] == "assess" and claim["by"] == "agent" and claim["visibility"] == "lab"
    assert claim["status"] == "candidate" and claim["body"]["rater"] == SC.RATER and claim["body"]["mode"] == SC.SEQ
    assert V.kind_owners(folder)["STANDS_FOR"] == R and V.kind_owners(folder)["PART"] == R
    # with `split` off (the default) every number is what it was before the claims
    assert _impact(folder) == before and _impact(folder, same=False) == before_written
    d = DS.StreamDoor(folder, "lab")
    m = d.members_of(F + "ab")
    assert [(x["ord"], x["id"], x["written"]) for x in m["items"]] == [(1, F + "a", True), (2, F + "b", True)]
    assert m["mode"] == SC.SEQ and m["confidence"] == SC.FAIRLY and m["by"] == "agent" and m["disagree"] == []
    assert m["stations"] == [F + "a", F + "b"]
    o = d.members_of(F + "o")
    assert [(x["ord"], x["id"], x["written"]) for x in o["items"]] == [(0, F + "outer", False), (1, F + "a", True)]
    assert o["mode"] == SC.HOLDS and o["items"][0]["to_vol"] == M
    assert d.members_of(F + "a")["items"] == [] and d.members_of(F + "nope")["missing"] == ["not found"]
    inn = d.stands_in(F + "a")
    assert [(x["composite"], x["mode"], x["ord"]) for x in inn["items"]] == [(F + "ab", SC.SEQ, 1), (F + "o", SC.HOLDS, 1)]
    assert [x["composite"] for x in d.stands_in(F + "c")["items"]] == [F + "ab", F + "o"]       # c may be a
    assert d.stands_in(F + "c", same=False)["items"] == []
    assert [x["composite"] for x in d.stands_in(F + "outer")["items"]] == [F + "o"]            # not written yet
    assert d.stands_in(F + "b", same=False)["items"][0]["as"] == F + "b"
    assert d.stations_of(F + "c") == [F + "a"] and d.stations_of(F + "c", same=False) == [F + "c"]
    split = d.factories_by_impact(50, split=True)
    got = {x["factory"]: x for x in split["items"]}
    assert F + "ab" not in got and F + "o" not in got                             # counted at their stations
    a = got[F + "a"]
    assert (a["hops"], a["streams"], a["breaches_at"]) == (5, 2, 1)               # own, alias c, ab twice, o
    assert a["via"] == [F + "ab", F + "o"] and a["aliases"] == [F + "c"] and a["written"] is True
    assert (got[F + "b"]["hops"], got[F + "b"]["via"], got[F + "b"]["breaches_at"]) == (3, [F + "ab"], 1)
    assert got[F + "outer"]["written"] is False and got[F + "outer"]["name"] is None and got[F + "outer"]["hops"] == 1
    assert split["identities"] == 4 and split["identities_written"] == 3 and split["composites_opened"] == 2
    assert split["args"]["split"] is True and "split" not in before["args"]
    for q in ("members_of", "stands_in"):                                         # lab side only
        assert getattr(DS.StreamDoor(folder, "du"), q)(F + "ab")["items"] == []
    d.close()
    again = SC.append(folder, SC.records(J.load_view(folder).current, [AB, O]))
    assert (again["new"], again["rev"]) == (0, 0)


def _bad_cases():
    def drop(i):
        return lambda recs: [r for n, r in enumerate(recs) if n != i]

    def body(**kw):
        return lambda recs: [dict(recs[0], body=dict(recs[0]["body"], **kw))] + recs[1:]

    def link(i, **kw):
        return lambda recs: [dict(r, **kw) if n == i else r for n, r in enumerate(recs)]

    def no_ord(recs):
        return recs[:3] + [{k: v for k, v in recs[3].items() if k != "ord"}]
    return [
        ("no rater", AB, body(rater=""), "V18", "rater"),
        ("no method", AB, body(method=" "), "V18", "method"),
        ("no target", AB, body(target=""), "V18", "target"),
        ("target not a record", AB, body(target=F + "nope", target_vol=None), "V18", "does not exist"),
        ("mode", AB, body(mode="bundle"), "V19", "mode must be one of"),
        ("certain", AB, body(confidence="certain"), "V19", "may not claim certainty"),
        ("a number", AB, body(confidence=0.9), "V19", "stated in words"),
        ("one part", AB, drop(3), "V19", "at least two PART links"),
        ("no composite link", AB, drop(1), "V19", "exactly one COMPOSITE link"),
        ("composite link elsewhere", AB, link(1, to=F + "c"), "V19", "exactly one COMPOSITE link"),
        ("stands for itself", AB, link(3, to=F + "ab"), "V19", "cannot stand for itself"),
        ("sequence, no ord", AB, no_ord, "V19", "every PART link needs an ord"),
        ("sequence, one ord twice", AB, link(3, ord=1), "V19", "share one ord"),
        ("contains, no holder", O, link(2, ord=3), "V19", "exactly one PART link has ord 0"),
        ("alternatives, a part twice", (F + "ab", SC.ALT, [(1, F + "a"), (2, F + "b")], [], SC.FAIRLY, "x"),
         lambda recs: recs + [dict(recs[3], id=recs[3]["id"] + "#2", to=F + "a")], "V19", "linked twice"),
        ("part link from a record that is no claim", AB, link(3, **{"from": "breach:1"}), "V19",
         "must start at a STANDS_FOR assessment"),
        ("part unknown, same volume", AB, lambda recs: recs[:3] + [{k: v for k, v in dict(recs[3], to=F + "zz").items()
                                                                     if k != "to_vol"}], "V06", "unknown id"),
    ]


@pytest.mark.parametrize("label, stand, change, rule, word", _bad_cases(), ids=[c[0] for c in _bad_cases()])
def test_every_validation_rule(tmp_path, label, stand, change, rule, word):
    folder = _fixture(str(tmp_path))
    rep = _raw(folder, change(_claim(folder, stand)))
    assert rep.has(rule), (label, rep.summary())
    assert word in _msgs(rep, rule), (label, _msgs(rep, rule))


def test_a_good_claim_has_no_v19_and_an_unwritten_part_is_listed_not_refused(tmp_path):
    folder = _fixture(str(tmp_path))
    rep = _raw(folder, _claim(folder, AB) + _claim(folder, O) + _claim(folder, BIG))
    assert rep.ok and not rep.has("V19"), rep.summary()
    assert [(u["to"], u["to_vol"], u["why"]) for u in rep.unresolved] == [(F + "outer", M, "target not written yet")]


def test_a_cycle_is_refused(tmp_path):
    folder = _fixture(str(tmp_path))
    back = (F + "ab", SC.SEQ, [(1, F + "a"), (2, F + "big")], [], SC.FAIRLY, "x")
    rep = _raw(folder, _claim(folder, BIG) + _claim(folder, back))
    assert "cycle" in _msgs(rep) and len([e for e in rep.errors if "cycle" in e["msg"]]) == 2
    with pytest.raises(ValueError) as e:
        SC.records(J.load_view(_fixture(str(tmp_path / "t"))).current, [BIG, back])
    assert "cycle through" in str(e.value)
    # the door does not loop on it either
    P.build(folder, allow_damaged=True)
    d = DS.StreamDoor(folder, "lab")
    assert set(d.stations_of(F + "big")) <= {F + "a", F + "o", F + "ab", F + "big"}
    assert d.factories_by_impact(50, split=True)["identities"] >= 1
    d.close()


def test_a_rejected_or_withdrawn_claim_is_not_followed(tmp_path):
    folder = _fixture(str(tmp_path))
    P.build(folder)
    before = _impact(folder, split=True)
    _write(folder, [AB])
    aid = "stands:reading:" + F + "ab"
    assert _impact(folder, split=True)["composites_opened"] == 1
    # a rejected claim: V19 no longer looks at it, the door no longer opens it
    _revise(folder, aid, status="rejected")
    assert V.validate_dir(folder).ok
    after = _impact(folder, split=True)
    assert after["items"] == before["items"] and after["composites_opened"] == 0
    d = DS.StreamDoor(folder, "lab")
    assert d.members_of(F + "ab")["items"] == [] and d.stands_in(F + "a")["items"] == []
    d.close()
    # back to candidate, then only its COMPOSITE link rejected: the same
    _revise(folder, aid, status="candidate")
    assert _impact(folder, split=True)["composites_opened"] == 1
    _revise(folder, "composite:%s>%sab" % (aid, F), status="rejected")
    assert _impact(folder, split=True)["composites_opened"] == 0
    assert "exactly one COMPOSITE link" in _msgs(V.validate_dir(folder))          # a live claim with no live whole


def test_a_disputed_part_is_dropped_and_two_parts_are_still_needed(tmp_path):
    folder = _fixture(str(tmp_path))
    three = (F + "big", SC.ALT, [(1, F + "a"), (2, F + "b"), (3, F + "c")], [], SC.SOMEWHAT, "one of three")
    _write(folder, [three])
    aid = "stands:reading:" + F + "big"
    _revise(folder, "part:%s>%sc" % (aid, F), status="rejected")
    assert V.validate_dir(folder).ok
    d = DS.StreamDoor(folder, "lab")
    assert [x["id"] for x in d.members_of(F + "big")["items"]] == [F + "a", F + "b"]
    d.close()
    _revise(folder, "part:%s>%sb" % (aid, F), status="rejected")
    assert "at least two PART links" in _msgs(V.validate_dir(folder))


def test_a_tombstoned_claim_is_not_checked_or_followed(tmp_path):
    folder = _fixture(str(tmp_path))
    recs = [dict(r, via="tomb_test/1") for r in _claim(folder, AB)]
    order = list(J.last_run(folder)["volumes"])
    J.run_conversion(folder, "t1", {R: recs}, {R: {"store": "test"}}, order, owner_prefix="tomb_test")
    J.run_conversion(folder, "t2", {R: [recs[0]]}, {R: {"store": "test"}}, order, owner_prefix="tomb_test")
    assert "at least two PART links" in _msgs(V.validate_dir(folder))             # links withdrawn, claim alive
    counts = J.run_conversion(folder, "t3", {R: []}, {R: {"store": "test"}}, order, owner_prefix="tomb_test")
    assert counts["tombstone"] == 1
    assert not V.validate_dir(folder).has("V19")
    P.build(folder, allow_damaged=True)
    assert _impact(folder, split=True)["composites_opened"] == 0


def test_with_sameness_claims_and_a_composite_inside_a_composite(tmp_path):
    folder = _fixture(str(tmp_path))
    # a second rule claim, the kind the real data has: it calls b the same as the composite ab
    aid = "same:" + F + "b"
    J.run_conversion(folder, "rule-2", {R: [
        N._blk(R, aid, "MAY_BE_SAME", {"target": F + "b", "target_vol": M, "same_as": F + "ab", "respect": "code symbol",
                                       "rater": "script", "method": "rule"}, k="assess", origin="inferred"),
        N._rel(R, "ALIAS", aid, F + "b", "rule", to_vol=M), N._rel(R, "CANONICAL", aid, F + "ab", "rule", to_vol=M)]},
        {R: {"store": "test"}}, list(J.last_run(folder)["volumes"]))
    via_c = (F + "ab", SC.SEQ, [(1, F + "c"), (2, F + "b")], [], SC.FAIRLY, "the part is written as its alias c")
    _write(folder, [via_c, O, BIG])
    assert V.validate_dir(folder).ok
    d = DS.StreamDoor(folder, "lab")
    assert d.canonical_of(F + "b") == F + "ab"                                    # the sameness claim, as before
    m = d.members_of(F + "ab")
    assert [(x["id"], x["resolves_to"]) for x in m["items"]] == [(F + "c", F + "a"), (F + "b", F + "b")]
    assert m["stations"] == [F + "a", F + "b"]                                    # c resolved; b NOT sent back to ab
    assert [(x["id"], x["resolves_to"]) for x in d.members_of(F + "ab", same=False)["items"]] \
        == [(F + "c", F + "c"), (F + "b", F + "b")]
    big = d.members_of(F + "big")
    assert [(x["id"], x["composite"]) for x in big["items"]] == [(F + "ab", True), (F + "o", True)]
    assert big["stations"] == [F + "a", F + "b", F + "outer"]                     # opened in order, no duplicate
    assert d.stations_of(F + "big", same=False) == [F + "c", F + "b", F + "outer", F + "a"]
    split = d.factories_by_impact(50, split=True)
    got = {x["factory"]: x for x in split["items"]}
    assert set(got) == {F + "a", F + "b", F + "outer"}
    assert (got[F + "a"]["hops"], got[F + "a"]["streams"]) == (6, 3)              # every hop but S1:02 (b)
    assert got[F + "a"]["via"] == [F + "ab", F + "big", F + "o"]
    assert (got[F + "b"]["hops"], got[F + "b"]["via"]) == (4, [F + "ab", F + "big"])
    closed = d.factories_by_impact(50)                                            # split off: the claims stay shut
    assert {x["factory"] for x in closed["items"]} == {F + "a", F + "ab", F + "o", F + "big"}
    assert [x["composite"] for x in d.stands_in(F + "ab")["items"]] == [F + "big"]
    d.close()
    # a sameness claim that calls the composite ITSELF an alias of one station is listed as a disagreement
    aid2 = "same:" + F + "ab"
    J.run_conversion(folder, "rule-3", {R: [
        N._blk(R, aid2, "MAY_BE_SAME", {"target": F + "ab", "target_vol": M, "same_as": F + "a", "respect": "x",
                                        "rater": "script", "method": "rule"}, k="assess", origin="inferred"),
        N._rel(R, "ALIAS", aid2, F + "ab", "rule", to_vol=M), N._rel(R, "CANONICAL", aid2, F + "a", "rule", to_vol=M)]},
        {R: {"store": "test"}}, list(J.last_run(folder)["volumes"]))
    P.build(folder)
    d = DS.StreamDoor(folder, "lab")
    assert d.members_of(F + "ab")["disagree"] == [aid2]
    assert d.stations_of(F + "ab") == [F + "a", F + "b"]                          # while splitting the parts win
    d.close()
    with pytest.raises(ValueError) as e:
        SC.records(J.load_view(folder).current, [via_c])
    assert "calls the composite an alias" in str(e.value)


@pytest.mark.parametrize("stand, word", [
    ((F + "nope", SC.SEQ, [(1, F + "a"), (2, F + "b")], [], SC.FAIRLY, "x"), "not a FACTORY record"),
    ((F + "ab", "bundle", [(1, F + "a"), (2, F + "b")], [], SC.FAIRLY, "x"), "mode"),
    ((F + "ab", SC.SEQ, [(1, F + "a"), (2, F + "b")], [], "certain", "x"), "confidence"),
    ((F + "ab", SC.SEQ, [(1, F + "a"), (2, F + "b")], [], SC.FAIRLY, " "), "needs a reason"),
    ((F + "ab", SC.SEQ, [(1, F + "a")], [], SC.FAIRLY, "x"), "fewer than two parts"),
    ((F + "ab", SC.SEQ, [(1, F + "a"), (2, F + "ab")], [], SC.FAIRLY, "x"), "cannot stand for itself"),
    ((F + "ab", SC.SEQ, [(1, F + "a"), (1, F + "b")], [], SC.FAIRLY, "x"), "distinct ord"),
    ((F + "ab", SC.SEQ, [(1, F + "a"), (None, F + "b")], [], SC.FAIRLY, "x"), "distinct ord"),
    ((F + "ab", SC.ALT, [(1, F + "a"), (2, F + "a")], [], SC.FAIRLY, "x"), "same part twice"),
    ((F + "ab", SC.HOLDS, [(1, F + "a"), (2, F + "b")], [], SC.FAIRLY, "x"), "ord 0"),
    ((F + "ab", SC.SEQ, [(1, F + "a"), (2, "stream:S1")], [], SC.FAIRLY, "x"), "part is not a FACTORY record"),
    ((F + "c", SC.SEQ, [(1, F + "a"), (2, F + "b")], [], SC.FAIRLY, "x"), "calls the composite an alias"),
])
def test_a_bad_claim_table_is_refused_before_anything_is_written(tmp_path, stand, word):
    folder = _fixture(str(tmp_path))
    before = _digest(folder)
    with pytest.raises(ValueError) as e:
        SC.records(J.load_view(folder).current, [stand])
    assert word in str(e.value)
    with pytest.raises(ValueError) as e:
        SC.records(J.load_view(folder).current, [AB, AB])
    assert "claimed twice" in str(e.value)
    assert _digest(folder) == before


def test_old_data_validates_and_answers_unchanged(tmp_path):
    folder = _fixture(str(tmp_path))
    rep = V.validate_dir(folder)
    assert rep.ok and not rep.has("V19")
    assert "STANDS_FOR" not in V.kind_owners(folder)                             # declared only when rows exist
    P.build(folder)
    shut, opened = _impact(folder), _impact(folder, split=True)
    assert shut["identities"] == opened["identities"] == 5
    keys = ("factory", "streams", "hops", "losses", "breaches_at", "charter_cites", "changes", "aliases")
    assert [{k: x[k] for k in keys} for x in opened["items"]] == [{k: x[k] for k in keys} for x in shut["items"]]
    assert opened["composites_opened"] == 0 and all(x["via"] == [] for x in opened["items"])
    assert set(shut["items"][0]) == set(keys) | {"name"}                          # no new key unless asked for
    d = DS.StreamDoor(folder, "lab")
    assert d.members_of(F + "ab")["items"] == [] and d.stands_in(F + "a")["items"] == []
    assert d.stations_of(F + "ab") == [F + "ab"]
    d.close()


def test_the_real_table_against_the_real_stream_records(tmp_path):
    if J.last_run(A.SRC) is None:
        pytest.skip("docs/lab/dux1_streams_data is not built")
    source = _digest(A.SRC)
    out = str(tmp_path / "volumes")
    first = A.main(A.SRC, out)                                                    # the reading claims of the first part
    with open(J.volume_path(out, R), "rb") as f:
        old = f.read()
    info = SC.main(out)
    assert info["validator_ok"], info["errors"]
    with open(J.volume_path(out, R), "rb") as f:
        assert f.read().startswith(old)
    assert info["written"]["rev"] == 0 and info["written"]["tombstone"] == 0
    m = info["measure"]
    # closed, the numbers are exactly those of the first part
    assert m["before"]["identities_as_written"] == first["after"]["identities_as_written"]
    assert m["before"]["identities_through_claims"] == first["after"]["identities_through_claims"]
    assert m["before"]["changes_no_factory"] == m["after"]["changes_no_factory"] == first["after"]["changes_no_factory"]
    assert m["after"]["composites_opened"] == len(SC.STANDS) == sum(m["claims_by_mode"].values())
    assert m["after"]["identities_with_a_record"] < m["before"]["identities_through_claims"]
    assert m["after"]["stations_that_gain_hops"] >= m["after"]["of_them_with_a_record"] > 0
    assert info["unresolved_links"] == first["unresolved_links"] + info["parts"] - info["parts_with_a_record"]
    assert sum(SC.SHAPES.values()) == len(list(A.DECLINED.values())[0]) == len(SC.STANDS) + len(SC.LEFT)
    cur = J.load_view(out).current
    for r in cur.values():
        if r.get("t") == "STANDS_FOR/1":
            assert r["by"] == "agent" and r["body"]["rater"] == SC.RATER and r["body"]["method"] == SC.METHOD
            assert r["body"]["confidence"] in A.CONFIDENCES and r["body"]["reason"] and r["status"] == "candidate"
    d = DS.StreamDoor(out, "lab")
    gate = d.members_of(F + "look_gate_self_facts_gate")
    assert [x["id"] for x in gate["items"]] == [F + "look_gate", F + "orchestrator_self_facts_gate"]
    assert gate["stations"] == [F + "look_gate", F + "orchestrator_self_facts_gate"]     # not sent back to the composite
    pipe = d.members_of(F + "per_attempt_whole_deed_pipeline")
    assert [x["composite"] for x in pipe["items"]] == [True, True, False]
    assert "fac:P-0027" in pipe["stations"] and F + "dispatch_dispatch" in pipe["stations"]
    assert len(d.stands_in(F + "store_fragment")["items"]) == 4
    d.close()
    assert SC.main(out)["written"]["new"] == 0                                    # a second run writes nothing
    assert A.main(A.SRC, out)["written"]["new"] == 0                              # and the first part still agrees
    assert _digest(A.SRC) == source                                              # the source folder is only read
