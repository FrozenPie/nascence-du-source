import sqlite3

import pytest

from . import common as C
from scripts.knowledge_lab import mirror
from scripts.knowledge_lab.stores import Stores


@pytest.fixture()
def st():
    with C.tmpdir() as root:
        s = Stores(C.make_data(root))
        yield s
        s.close()


def test_one_claim_per_row_of_each_store(st):
    claims, dupes = mirror.all_claims(st)
    by = {}
    for c in claims:
        by.setdefault(c["store"], []).append(c)
    assert dupes == 0
    assert {k: len(v) for k, v in by.items()} == {
        "hypotheses": 1, "stands": 2, "guidance": 2, "estate": 2, "fragments": 4, "procedures": 1,
        "capabilities": 1, "frontier": 1, "pursuits": 1, "themes": 1}
    assert len({c["id"] for c in claims}) == len(claims) == 16


def test_kinds_and_home_pointer(st):
    claims, _ = mirror.all_claims(st)
    kinds = {c["id"]: c["kind"] for c in claims}
    assert kinds["claim:stands:s1"] == "stand"
    assert kinds["claim:guidance:g1"] == "guidance_belief"
    assert kinds["claim:fragments:f_wis"] == "wisdom"
    assert kinds["claim:fragments:f_gist"] == "gist"
    assert kinds["claim:fragments:f_note"] == "study_note"
    assert kinds["claim:fragments:f_ufg"] == "guidance_understanding"
    assert kinds["claim:estate:history_x"] == "estate_node"
    assert kinds["claim:themes:th1"] == "theme_stance"
    assert "claim:fragments:f_jour" not in kinds and "claim:fragments:f_th1" not in kinds   # not claim-like
    assert "claim:frontier:q2" not in kinds                                                # no finding, no claim
    s1 = next(c for c in claims if c["id"] == "claim:stands:s1")
    assert s1["home"] == {"path": "data/commitment_active.json", "key": "id", "id": "s1"}
    assert s1["source"] == {"cycle_id": "cycS"} and s1["signals"]["reaffirmed"] == 2


def test_source_is_kept_where_one_exists(st):
    claims = {c["id"]: c for c in mirror.all_claims(st)[0]}
    assert claims["claim:guidance:g1"]["source"] == {"name": "Travis"}
    assert claims["claim:guidance:g1"]["signals"]["entrenchment"] == 0.5
    assert claims["claim:guidance:g1"]["signals"]["confidence"] == 0.9         # two separate numbers, both kept
    note = claims["claim:fragments:f_note"]["source"]
    assert note["origin"] == "study" and note["encounter_id"] == "enc1"
    assert note["source_record"]["source_kind"] == "own_note"
    assert claims["claim:capabilities:some_domain"]["source"] == {}             # none exists: none invented


def test_odd_home_id_is_hashed_and_kept_in_home(st):
    hyp = next(c for c in mirror.all_claims(st)[0] if c["store"] == "hypotheses")
    assert hyp["id"].startswith("claim:hypotheses:h-") and " " not in hyp["id"]
    assert hyp["home"]["id"] == "hyp 1 with space"
    assert mirror.claim_id("hypotheses", "hyp 1 with space") == hyp["id"]


def test_record_has_no_null_and_no_vectors(st):
    claims = {c["id"]: c for c in mirror.all_claims(st)[0]}
    env = {"by": "script", "who": "t", "via": "t/1", "visibility": "lab", "status": "candidate", "origin": "imported",
           "at": C.T0}
    p = mirror.claim_record(claims["claim:pursuits:p1"], env)
    assert "centroid" not in str(p) and "recent_vecs" not in str(p)
    assert p["t"] == "CLAIM/1" and p["src"] == "data/pursuits_active.json#id=p1"
    assert p["body"]["text"].endswith(C.MARK) and p["body"]["extra"]["established"] == ["one thing"]

    def no_null(v):
        if isinstance(v, dict):
            return all(no_null(x) for x in v.values())
        if isinstance(v, list):
            return all(no_null(x) for x in v)
        return v is not None
    for c in claims.values():
        assert no_null(mirror.claim_record(c, env))
    assert mirror.clean({"a": None, "b": float("nan"), "c": 2 ** 60, "d": [1, None]}) == {"c": str(2 ** 60), "d": [1]}


def test_missing_store_reads_as_empty():
    with C.tmpdir() as root:
        import os
        d = C.make_data(root)
        os.remove(os.path.join(d, "procedures.json"))
        s = Stores(d)
        try:
            claims, _ = mirror.all_claims(s)
            assert not [c for c in claims if c["store"] == "procedures"] and "procedures.json" in s.missing
        finally:
            s.close()


def test_database_connection_refuses_writes(st):
    with pytest.raises(sqlite3.OperationalError):
        st.db().execute("delete from memory_fragments")
    with pytest.raises(sqlite3.OperationalError):
        st.db().execute("create table x (a)")
