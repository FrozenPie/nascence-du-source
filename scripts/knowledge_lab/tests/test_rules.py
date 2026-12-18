import json
import os
import sqlite3

import pytest

from . import common as C
from scripts.knowledge_lab import mirror, rules
from scripts.knowledge_lab.stores import Stores


def run(d, only=None):
    s = Stores(d)
    try:
        claims, _ = mirror.all_claims(s)
        cx = rules.Ctx(s, claims)
        return rules.run(cx, only=only)
    finally:
        s.close()


@pytest.fixture()
def data():
    with C.tmpdir() as root:
        yield C.make_data(root)


def evidence(props):
    return {(k[1], k[3]): [r["name"] for r, _ in v] for k, v in props.items() if k[0] == rules.EVIDENCE}


def test_every_expected_pair_and_no_other(data):
    props, counts = run(data)
    ev = evidence(props)
    want = dict(C.EXPECT_EVIDENCE)
    want[(mirror.claim_id("hypotheses", "hyp 1 with space"), "f_obs")] = "hypothesis_observation_moment"
    del want[("claim:procedures:k:1", "f_proc")]  # D-1499: an inner thought is not evidence for a procedure
    del want[("claim:pursuits:p1", "f_cyc")]      # D-1499: a pursuit cycle id joins nothing
    assert {k: v[0] for k, v in ev.items()} == want
    assert all(len(v) == 1 for v in ev.values())
    assert counts["row_names_fragment"] == 2 and counts["cycle_light_lived"] == 1


def test_classes_and_flags(data):
    props, _ = run(data)
    cls = {r["name"]: r["cls"] for fn in rules.RULES for r in [fn.rule]}
    assert {n for n, c in cls.items() if c == "A"} == {"row_names_fragment", "distilled_from_link",
                                                       "derived_from_column", "study_note_sitting", "frontier_edge",
                                                       "estate_home_id", "theme_member_epoch"}
    assert {n for n, c in cls.items() if c == "B"} == {"cycle_edge", "cycle_light_lived",
                                                       "hypothesis_observation_moment"}
    assert {n for n, c in cls.items() if c == "C"} == {"pursuit_thought_text_equal", "guidance_first_ts_window",
                                                       "procedure_evidence_ts", "guidance_understanding_text"}
    flags = {(k[1], k[3]): v[0][1] for k, v in props.items()}
    assert flags[("claim:stands:s1", "f_lived1")]["bridge"] == "timestamp"
    assert flags[("claim:stands:s1", "f_lived1")]["dt_s"] == 15.0
    assert flags[("claim:guidance:g1", "f_lived2")]["join"] == "time_window"
    assert flags[("claim:pursuits:p1", "f_th1")] == {"join": "text_equal", "matches": 1}
    assert flags[("claim:estate:history_x", "f_est")]["field"] == "/evidence[]"
    for fn in rules.RULES:                      # every rule explains itself in one line
        assert fn.rule["why"] and "\n" not in fn.rule["why"] and len(fn.rule["why"]) < 200


def test_mirror_and_group_links_are_not_evidence(data):
    props, _ = run(data)
    mir = {(k[1], k[3]): v[0][0]["name"] for k, v in props.items() if k[0] == rules.MIRROR}
    assert mir == {("claim:guidance:g1", "claim:estate:guidance_g1"): "estate_home_id",
                   ("claim:guidance:g1", "claim:fragments:f_ufg"): "guidance_understanding_text"}
    grp = [(k[1], k[2], k[3]) for k in props if k[0] == rules.GROUP]
    assert grp == [("claim:themes:th1", "epoch", "ep1")]


def test_ambiguous_cycle_and_far_times_propose_nothing(data):
    ev = evidence(run(data)[0])
    assert not [k for k in ev if k[0] == "claim:stands:s2"]          # its cycle has two light events
    assert not [k for k in ev if k[0] == "claim:guidance:g2"]        # no lived memory within 60 s
    assert ("claim:frontier:q1", "f_q2") not in ev                   # edge goes to a question with no finding
    assert ("claim:fragments:f_note", "f_read2") not in ev           # another sitting
    assert not [k for k in ev if k[1] == "f_jour" or k[0].endswith("f_jour")]


def test_light_window_edges(data):
    db = sqlite3.connect(os.path.join(data, "memory", "nascence.db"))
    db.execute("update memory_fragments set timestamp=? where fragment_id='f_lived1'", (C.T0 + 61,))
    db.commit()
    assert ("claim:stands:s1", "f_lived1") not in evidence(run(data, only=["cycle_light_lived"])[0])
    db.execute("update memory_fragments set timestamp=? where fragment_id='f_lived1'", (C.T0 - 4,))
    db.commit()
    db.close()
    props, _ = run(data, only=["cycle_light_lived"])
    assert list(props.values())[0][0][1]["dt_s"] == -4.0


def test_text_rule_needs_whole_equal_text_and_few_matches(data):
    db = sqlite3.connect(os.path.join(data, "memory", "nascence.db"))
    db.execute("update memory_fragments set content=content||' x' where fragment_id='f_th1'")
    db.commit()
    assert not run(data, only=["pursuit_thought_text_equal"])[0]
    db.execute("update memory_fragments set content=? where fragment_id='f_th1'", (C.THOUGHT,))
    for i in range(rules.MAX_TEXT_MATCHES):
        db.execute("insert into memory_fragments (fragment_id,content,timestamp,origin,derived_from) values (?,?,?,?,?)",
                   ("dup%d" % i, C.THOUGHT, C.T0 + 400 + i, "inner_thought", "[]"))
    db.commit()
    db.close()
    assert not run(data, only=["pursuit_thought_text_equal"])[0]     # six memories share the text: too ambiguous


def test_two_rules_on_one_pair_are_kept_together(data):
    p = os.path.join(data, "identity_estate.json")
    j = json.load(open(p, encoding="utf-8"))
    j["nodes"].append({"id": "history_y", "type": "history", "text": "t", "weight": 0.1, "evidence": ["f_lived1"],
                       "source": "consolidation", "cycle_id": "cycS"})
    json.dump(j, open(p, "w", encoding="utf-8"))
    props, _ = run(data)
    assert [r["name"] for r, _ in props[(rules.EVIDENCE, "claim:estate:history_y", "memfrag", "f_lived1")]] == \
        ["row_names_fragment"]
    j = json.load(open(os.path.join(data, "pursuits_active.json"), encoding="utf-8"))
    db = sqlite3.connect(os.path.join(data, "memory", "nascence.db"))
    db.execute("insert into memory_edges (src_kind,src_id,dst_kind,dst_id,edge_type) values "
               "('fragment','f_th1','cycle','cycP','made_from')")
    db.commit()
    db.close()
    props, _ = run(data)
    assert [r["name"] for r, _ in props[(rules.EVIDENCE, "claim:pursuits:p1", "memfrag", "f_th1")]] == \
        ["pursuit_thought_text_equal"]   # D-1499: a pursuit cycle id joins nothing


def test_d1499_non_claims_self_copies_and_tallies():
    assert not rules.is_claim("None") and not rules.is_claim("  ") and rules.is_claim("I can dig")
    assert not rules.is_claim("Something you wondered: x. You went looking in what you have lived and read. ...")
    assert rules.is_self_copy("The wall is  softening into soil.", "I found: the wall is softening into soil. Yes")
    assert rules.is_self_copy("short", "Short") and not rules.is_self_copy("I can dig", "I can dig here today")
    assert rules.TALLY.search("observe the trap — 24 time(s), most recent Oct 30.")
