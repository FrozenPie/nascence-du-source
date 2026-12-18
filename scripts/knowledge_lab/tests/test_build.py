import io
import json
import os
from contextlib import redirect_stdout

import pytest

from . import common as C
from scripts.dux1n import open_volume
from scripts.knowledge_lab import build, mirror, rules


@pytest.fixture(scope="module")
def built():
    with C.tmpdir() as root:
        data = C.make_data(root)
        before = C.tree_hash(data)
        out = os.path.join(root, "out")
        stats = build.build(data, out, now=C.T0 + 99999)
        yield {"data": data, "out": out, "stats": stats, "before": before, "root": root}


def test_data_folder_is_untouched(built):
    assert C.tree_hash(built["data"]) == built["before"]
    assert sorted(os.listdir(built["data"])) == sorted([
        "world_substrate.json", "commitment_active.json", "guidance_beliefs.json", "identity_estate.json",
        "procedures.json", "capability_beliefs.json", "frontier.json", "pursuits_active.json", "memory"])
    assert os.listdir(os.path.join(built["data"], "memory")) == ["nascence.db"]


def test_volumes_hold_what_was_counted(built):
    s = built["stats"]
    v = s["manifest"]["volumes"]
    assert set(v) == {"schema.dux1n", "k1_claims.dux1n", "k1_evidence.dux1n"}
    assert v["k1_claims.dux1n"]["reader_counts"]["CLAIM/1"] == s["claims_total"] == 16
    n_links = sum(s["links_by_type"].values())
    assert s["links_by_type"] == {rules.EVIDENCE: 10, rules.MIRROR: 2, rules.GROUP: 1}
    assert v["k1_evidence.dux1n"]["reader_counts"]["link"] == n_links == 13
    assert v["k1_evidence.dux1n"]["reader_counts"]["reading"] == s["readings"] == 13
    assert s["refused_by_writer"]["count"] == 0
    assert v["schema.dux1n"]["reader_counts"]["block"] == 3


def test_claim_record_points_home(built):
    with open_volume(os.path.join(built["out"], "k1_claims.dux1n"), "lab") as v:
        r = v.fetch(["claim:stands:s1"])[0]
    assert r["t"] == "CLAIM/1" and r["by"] == "script" and r["visibility"] == "lab" and r["status"] == "candidate"
    assert r["origin"] == "imported" and r["src"] == "data/commitment_active.json#id=s1"
    assert r["body"]["home"] == {"path": "data/commitment_active.json", "key": "id", "id": "s1"}
    assert r["body"]["kind"] == "stand" and r["body"]["text"].endswith(C.MARK)
    assert r["body"]["source"] == {"cycle_id": "cycS"}


def _links(v):
    return {r["id"]: r for r in v.fetch(v.scan(kind="link"))}


def test_links_are_proposals_with_rule_as_rater(built):
    with open_volume(os.path.join(built["out"], "k1_evidence.dux1n"), "lab") as v:
        links = _links(v)
        by_pair = {}
        for l in links.values():
            ends = {e["role"]: e for e in l["ends"]}
            if l["t"] == rules.EVIDENCE:
                by_pair[(ends["claim"]["id"], ends["evidence"]["id"])] = l
                assert ends["claim"]["vol"] == "k1_claims" and "vol" not in ends["evidence"]
            assert l["status"] == "candidate" and l["visibility"] == "lab" and l["by"] == "script"
            assert l["body"]["proposal"] is True and l["tier"] == "asserted"
        a = by_pair[("claim:fragments:f_gist", "ext:memfrag:f_src2")]
        b = by_pair[("claim:stands:s1", "ext:memfrag:f_lived1")]
        c = by_pair[("claim:guidance:g1", "ext:memfrag:f_lived2")]
        assert (a["body"]["class"], b["body"]["class"], c["body"]["class"]) == ("A", "B", "C")
        assert a["body"]["strength"] == "exact_id_or_existing_edge" and "weak" not in a["body"]
        assert b["body"]["strength"] == "same_cycle_or_moment" and "weak" not in b["body"]
        assert c["body"]["strength"] == "time_window_or_text" and c["body"]["weak"] is True
        assert len(v.readings(c["id"])) == 1
        assert len(v.readings(c["id"], rater="script:guidance_first_ts_window")) == 1
        assert len(v.readings(c["id"], rater="du")) == 0
        rd = [r for r in v.fetch(v.scan(kind="reading")) if r["about"]["id"] == c["id"]][0]
        assert rd["rater"] == "script:guidance_first_ts_window" and rd["method"] == "guidance_first_ts_window/1"
        assert rd["verdict"] == "proposed" and rd["body"]["weak"] is True and rd["body"]["dt_s"] == 10.0
        assert rd["body"]["why"] and rd["status"] == "candidate"
        for l in links.values():
            assert len(v.readings(l["id"])) == len(l["body"]["rules"])
        stub = v.fetch(["ext:memfrag:f_lived2"])[0]
        assert stub["t"] == "EXTERNAL/1" and stub["body"]["origin"] == "lived" and "content" not in stub["body"]


def test_du_reader_sees_none_of_it(built):
    for name in ("k1_claims.dux1n", "k1_evidence.dux1n"):
        with open_volume(os.path.join(built["out"], name), "du") as v:
            assert v.count(kind="block") == 0 and v.count(kind="link") == 0 and v.count(kind="reading") == 0


def test_tied_share_and_claims_without_evidence(built):
    s = built["stats"]
    assert s["fragments_total"] == 18
    assert s["tied_fragments_cumulative"] == {"A": 5, "B": 7, "C": 9}
    assert s["tied_share_cumulative_pct"]["A"] == round(100 * 5 / 18, 3)
    assert s["evidence_links_by_best_class"] == {"A": 6, "B": 2, "C": 2}
    assert s["claims_without_evidence_total"] == 7
    assert s["claims_without_evidence"]["stands"] == {"claims": 2, "none": 1, "best_A": 0, "best_B": 1, "best_C": 0}
    assert s["claims_without_evidence"]["guidance"]["best_C"] == 1
    assert s["claims_without_evidence_but_mirror_of_another"] == 2
    assert s["census_method_recount"] == {"named_in_a_row": 1, "edge_to_question": 2, "union": 3}
    assert s["theme_epoch_window_cover_not_linked"]["fragments"] == 8
    rule_rows = {r["name"]: r for r in s["rules"]}
    assert rule_rows["distilled_from_link"]["links"] == 1 and rule_rows["distilled_from_link"]["fragments"] == 1


def test_no_text_in_stats_or_console(built, capsys):
    assert C.MARK not in json.dumps(built["stats"])
    out2 = os.path.join(built["root"], "out2")
    stats_path = os.path.join(built["root"], "stats.json")
    copy = os.path.join(built["root"], "copy")
    buf = io.StringIO()
    with redirect_stdout(buf):
        build.main(["--data", built["data"], "--out", out2, "--stats", stats_path, "--copy-to", copy])
    assert C.MARK not in buf.getvalue() and "claims 16" in buf.getvalue()
    assert C.MARK not in open(stats_path, encoding="utf-8").read()
    assert sorted(os.listdir(copy)) == ["k1_claims.dux1n", "k1_evidence.dux1n", "schema.dux1n"]
    assert C.tree_hash(built["data"]) == built["before"]
    with open_volume(os.path.join(copy, "k1_claims.dux1n"), "lab") as v:      # the text is in the volume
        assert C.MARK in v.fetch(["claim:stands:s1"])[0]["body"]["text"]


def test_size_limit_keeps_volumes_out(built):
    out3, copy = os.path.join(built["root"], "out3"), os.path.join(built["root"], "copy3")
    with redirect_stdout(io.StringIO()):
        build.main(["--data", built["data"], "--out", out3, "--copy-to", copy, "--max-mb", "0.0001"])
    assert not os.path.exists(copy)


def test_refuses_to_write_under_the_data_folder(built):
    with pytest.raises(SystemExit):
        build.main(["--data", built["data"], "--out", os.path.join(built["data"], "lab_out")])
    with pytest.raises(SystemExit):
        build.main(["--data", built["data"], "--out", os.path.join(built["root"], "o4"),
                    "--stats", os.path.join(built["data"], "s.json")])
    assert C.tree_hash(built["data"]) == built["before"]


def test_writer_refusal_is_recorded_not_raised(built, monkeypatch):
    orig = mirror.claim_record

    def bad(c, env):
        r = orig(c, env)
        if c["id"] == "claim:stands:s2":
            r["visibility"] = "everyone"
        return r
    monkeypatch.setattr(mirror, "claim_record", bad)
    with C.tmpdir() as root:
        stats = build.build(built["data"], os.path.join(root, "o"), now=C.T0)
    assert stats["refused_by_writer"]["count"] == 1 and stats["refused_by_writer"]["sample_ids"] == ["claim:stands:s2"]
    assert stats["records_written"]["k1_claims"]["block CLAIM/1"] == 15
