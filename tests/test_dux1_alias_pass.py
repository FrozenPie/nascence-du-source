"""DuX1 alias reading pass (scripts/dux1/alias_claims.py): an agent's MAY_BE_SAME claims and change links.

  1. on a small fixture: the claims are appended (no revision, no tombstone, earlier bytes untouched), validate,
     and the door counts a factory once through them while every FACTORY record stays as written
  2. the claim tables are refused before anything is written when they name a missing record, chain, repeat a
     spelling, re-claim one another writer claimed, or use a confidence outside the three words
  3. V18: a claim with no rater is an error
  4. the real tables against the real stream records, in a temp copy: valid, fewer identities, fewer changes with
     no factory, the source folder byte-for-byte unchanged, a second run writes nothing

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
import validate as V          # noqa: E402

M, R = N.MAP, N.REVIEW


def _fixture(folder):
    """One stream of four hops at four spellings (a, b, c, d), one rule claim (d may be c), one change with no
    factory. Written the way native_streams writes: schema, then review, then map."""
    mp = [N._blk(M, "stream:S1", "STREAM", {"stream_id": "S1"})]
    for n, (key, name) in enumerate((("a", "wander.render"), ("b", "core.wander.render"), ("c", "look gate"),
                                     ("d", "orchestrator look gate")), 1):
        fid, hid = "fac:s:" + key, "hop:S1:%02d" % n
        mp += [N._blk(M, fid, "FACTORY", {"key": name, "kind": "script", "name": name, "names": [name]}),
               N._blk(M, hid, "HOP", {"order": n, "factory": name}),
               N._rel(M, "HOP_OF", hid, "stream:S1", "fixture", ord=n), N._rel(M, "RUNS_AT", hid, fid, "fixture")]
    rule = N._blk(R, "same:fac:s:d", "MAY_BE_SAME", {"target": "fac:s:d", "target_vol": M, "same_as": "fac:s:c",
                                                     "respect": "code symbol", "rater": "script", "method": "rule"},
                  k="assess", origin="inferred")
    rv = [N._blk(R, "chg:C-1", "CHANGE", {"cid": "C-1", "factory": "new wording", "change": "x"}), rule,
          N._rel(R, "ALIAS", "same:fac:s:d", "fac:s:d", "rule", to_vol=M),
          N._rel(R, "CANONICAL", "same:fac:s:d", "fac:s:c", "rule", to_vol=M)]
    vols = {M: mp, R: rv}
    vols[N.SCHEMA] = N.schema_records(vols)
    N.write_all(folder, vols)
    return folder


SAME = [("fac:s:b", "fac:s:a", A.FAIRLY, "same function and lines")]
CHANGE_AT = [("C-1", ["fac:s:a"], A.SOMEWHAT, "the change names the hop")]


def _digest(folder):
    out = {}
    for name in sorted(os.listdir(folder)):
        if name.endswith(J.EXT) or name == J.MANIFEST:
            with open(os.path.join(folder, name), "rb") as f:
                out[name] = hashlib.sha256(f.read()).hexdigest()
    return out


def test_claims_are_appended_and_the_door_counts_one_factory(tmp_path):
    folder = _fixture(str(tmp_path))
    P.build(folder)
    before = A.measure(folder)
    assert (before["identities_as_written"], before["identities_through_claims"], before["changes_no_factory"]) \
        == (4, 3, 1)
    view = J.load_view(folder)
    facs = {rid: J.public(r) for rid, r in view.current.items() if r.get("t") == "FACTORY/1"}
    with open(J.volume_path(folder, R), "rb") as f:
        old = f.read()
    counts = A.append(folder, A.records(view.current, SAME, CHANGE_AT))
    assert (counts["new"], counts["rev"], counts["tombstone"]) == (4, 0, 0)      # 1 claim, 2 links, 1 change link
    with open(J.volume_path(folder, R), "rb") as f:
        assert f.read().startswith(old)                                           # append only
    rep = V.validate_dir(folder)
    assert rep.ok, rep.summary()
    P.build(folder)
    after = A.measure(folder)
    assert (after["identities_as_written"], after["identities_through_claims"], after["changes_no_factory"]) \
        == (4, 2, 0)
    assert after["claims"] == {"rule / None": 1, "reading / fairly sure": 1}
    view = J.load_view(folder)
    assert {rid: J.public(r) for rid, r in view.current.items() if r.get("t") == "FACTORY/1"} == facs
    claim = view.current["same:reading:fac:s:b"]
    assert claim["by"] == "agent" and claim["k"] == "assess" and claim["visibility"] == "lab"
    assert claim["body"]["rater"] == A.RATER and claim["body"]["method"] == "reading"
    d = DS.StreamDoor(folder, "lab")
    assert d.canonical_of("fac:s:b") == "fac:s:a" and d.canonical_of("fac:s:d") == "fac:s:c"
    same = d.same_as("fac:s:b")
    assert same["canonical"] == "fac:s:a" and same["items"][1]["by"] == "agent"
    top = d.factories_by_impact(5)["items"][0]
    assert top["factory"] == "fac:s:a" and top["aliases"] == ["fac:s:b"] and top["hops"] == 2 and top["changes"] == 1
    assert DS.StreamDoor(folder, "du").same_as("fac:s:b")["items"] == []         # lab side only
    d.close()
    again = A.append(folder, A.records(J.load_view(folder).current, SAME, CHANGE_AT))
    assert (again["new"], again["rev"], again["unchanged"]) == (0, 0, 4)


@pytest.mark.parametrize("same, change_at, word", [
    ([("fac:s:nope", "fac:s:a", A.FAIRLY, "x")], [], "not a FACTORY record"),
    ([("fac:s:b", "fac:s:a", "certain", "x")], [], "confidence"),
    ([("fac:s:b", "fac:s:a", A.FAIRLY, " ")], [], "needs a reason"),
    ([("fac:s:b", "fac:s:a", A.FAIRLY, "x"), ("fac:s:b", "fac:s:c", A.UNSURE, "y")], [], "claimed twice"),
    ([("fac:s:b", "fac:s:a", A.FAIRLY, "x"), ("fac:s:a", "fac:s:c", A.FAIRLY, "y")], [], "itself claimed"),
    ([("fac:s:d", "fac:s:a", A.FAIRLY, "x")], [], "already claimed by another writer"),
    ([], [("C-9", ["fac:s:a"], A.FAIRLY, "x")], "not a CHANGE record"),
    ([], [("C-1", ["fac:s:zz"], A.FAIRLY, "x")], "not a FACTORY record"),
])
def test_bad_claim_tables_are_refused_before_anything_is_written(tmp_path, same, change_at, word):
    folder = _fixture(str(tmp_path))
    before = _digest(folder)
    with pytest.raises(ValueError) as e:
        A.records(J.load_view(folder).current, same, change_at)
    assert word in str(e.value)
    assert _digest(folder) == before


def test_a_claim_with_no_rater_is_v18(tmp_path):
    folder = _fixture(str(tmp_path))
    recs = A.records(J.load_view(folder).current, SAME, [], rater="")
    A.append(folder, recs)
    rep = V.validate_dir(folder)
    assert rep.has("V18") and "rater" in " ".join(e["msg"] for e in rep.errors)


def test_the_real_tables_against_the_real_stream_records(tmp_path):
    if J.last_run(A.SRC) is None:
        pytest.skip("docs/lab/dux1_streams_data is not built")
    source = _digest(A.SRC)
    out = str(tmp_path / "volumes")
    info = A.main(A.SRC, out)
    assert info["validator_ok"], info["errors"]
    b, a = info["before"], info["after"]
    assert a["identities_as_written"] == b["identities_as_written"]              # no FACTORY record changed
    assert a["identities_through_claims"] < b["identities_through_claims"]
    assert a["changes_no_factory"] < b["changes_no_factory"]
    assert a["changes_no_factory"] == sum(len(v) for v in A.NO_FACTORY.values())
    assert info["written"]["rev"] == 0 and info["written"]["tombstone"] == 0
    assert info["written"]["new"] == 3 * len(A.SAME) + info["change_links"]
    cur = J.load_view(out).current
    for r in cur.values():
        if r.get("t") == "MAY_BE_SAME/1" and r.get("via") == A.VIA:
            assert r["by"] == "agent" and r["body"]["rater"] == A.RATER and r["body"]["method"] == A.METHOD
            assert r["body"]["confidence"] in A.CONFIDENCES and r["body"]["reason"]
    assert info["identities_if_doubted_rule_claims_rejected"] > a["identities_through_claims"]
    assert A.main(A.SRC, out)["written"]["new"] == 0                             # a second run writes nothing
    assert _digest(A.SRC) == source                                              # the source folder is only read
