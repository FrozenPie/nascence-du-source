"""K2 and K3 tests: rules, guards, boxes, replay, pack and scoring. Fixture stores only; the live stores are never read."""
import json
import os

import pytest

from . import common as C
from scripts.knowledge_lab import k2_boxes, k2_events, k2_rules as R, k2_run, k3_pack, k3_report, k3_score, k2_words


def _claim(cid, kind="gist", **kw):
    c = {"id": cid, "store": "fragments", "kind": kind, "home": {"id": cid}, "text": "t", "source": {}, "signals": {}, "extra": {}, "ts": C.T0}
    c.update(kw)
    return c


def _ev(n, origin="lived", cls="A", t0=C.T0, circ=False, day=True):
    return {"ev": [{"m": "m%d" % i, "ts": t0 + i * (86400 if day else 1), "origin": origin, "cls": cls, "circ": circ, "chain": False}
                   for i in range(n)], "pos": 0, "neg": 0, "out_ts": None, "circular_n": n if circ else 0}


def test_start_unknown_is_unweighed_never_a_guess():
    r = R.start_reading(_claim("a", "pursuit"))
    assert r["state"] == "unweighed" and r["rung"] is None
    r = R.start_reading(_claim("b", "kind_that_has_no_rule"))
    assert r["state"] == "unweighed"


def test_start_dream_lowest_and_book_reread_higher():
    d = R.start_reading(_claim("a", "frontier_finding", source={"source": "dream"}, signals={"status": "resolved"}))
    assert d["rung"] == 0 and d["class"] == "dreamt"
    once = R.start_reading(_claim("b", "study_note", signals={"source_pass": 0}))
    again = R.start_reading(_claim("c", "study_note", signals={"source_pass": 2}))
    assert (once["rung"], again["rung"]) == (1, 2)
    told = R.start_reading(_claim("d", "guidance_belief", source={"name": "Travis"}, signals={"status": "promoted"}))
    assert told["rung"] == 2 and "told_by_founder" in told["why"]
    gone = R.start_reading(_claim("e", "guidance_belief", source={"name": "Travis"}, signals={"status": "superseded"}))
    assert gone["state"] == "released"


def test_rater_names_rule_and_version():
    r = R.start_reading(_claim("a", "gist"))
    assert r["rater"].startswith("start/2:")
    assert R.conf_reading(R.CONF_V1, r, _ev(2), C.T0)["rater"] == "conf_count/1"


def test_confidence_is_computed_from_events_not_stored():
    c = _claim("a")
    s = R.start_reading(c)
    low = R.conf_reading(R.CONF_V1, s, _ev(0), C.T0)
    high = R.conf_reading(R.CONF_V1, s, _ev(15), C.T0)
    assert high["rung"] > low["rung"]
    assert "confidence" not in c["signals"]


def test_circular_support_does_not_raise_a_level():
    s = R.start_reading(_claim("a"))
    plain = R.conf_reading(R.CONF_V1, s, _ev(15), C.T0)
    circ = R.conf_reading(R.CONF_V1, s, _ev(15, circ=True), C.T0)
    assert circ["rung"] == s["rung"] < plain["rung"]
    c2 = R.conf_reading(R.CONF_V2, s, _ev(15, circ=True), C.T0 + 1)
    assert c2["rung"] == s["rung"]


def test_circle_detected_over_claims():
    a, b, c = _claim("a", _fragment_id="fa"), _claim("b", _fragment_id="fb"), _claim("c", _fragment_id="fc")
    from scripts.knowledge_lab import rules as RL
    props = {(RL.EVIDENCE, "a", "memfrag", "fb"): [({"name": "x", "cls": "A"}, {})],
             (RL.EVIDENCE, "b", "memfrag", "fa"): [({"name": "x", "cls": "A"}, {})],
             (RL.EVIDENCE, "c", "memfrag", "fa"): [({"name": "x", "cls": "A"}, {})],
             (RL.EVIDENCE, "a", "memfrag", "fa"): [({"name": "x", "cls": "A"}, {})]}
    ev = k2_events.build([a, b, c], props, {"fa": (C.T0, "gist"), "fb": (C.T0, "gist"), "fc": (C.T0, "gist")})
    assert ev["a"]["circular_n"] == 2          # leads to b which leads back, and its own fragment
    assert ev["b"]["circular_n"] == 1
    assert ev["c"]["circular_n"] == 0          # c uses a claim but is not in the circle: chain, counted at half weight
    assert ev["c"]["ev"][0]["chain"] is True


def test_margin_keeps_a_rung_from_flickering():
    assert R.settle(1, 1.9) == 1
    assert R.settle(1, 2.0) == 1
    assert R.settle(1, 2.2) == 2
    assert R.settle(2, 1.9) == 2             # inside the margin: stays
    assert R.settle(2, 1.5) == 1
    assert R.settle(0, 99) == 4 and R.settle(4, -9) == 0


def test_independence_counts_more_than_repetition_and_time_fades_it():
    s = R.start_reading(_claim("a"))
    same_day = _ev(12, day=False)                       # 12 memories in one day, one kind
    spread = _ev(12, day=True)                          # 12 different days
    a = R.v2_value(s["rung"], same_day, C.T0 + 86400)[0]
    b = R.v2_value(s["rung"], spread, C.T0 + 12 * 86400)[0]
    assert b > a
    later = R.v2_value(s["rung"], spread, C.T0 + 400 * 86400)[0]
    assert later < b


def test_failure_costs_claim_and_source_a_little():
    s = R.start_reading(_claim("a", "procedure", signals={"evidence_count": 5}))
    e = _ev(3)
    e["neg"] = 1
    base = R.v2_value(s["rung"], e, C.T0 + 3 * 86400)[0]
    worse = R.v2_value(s["rung"], e, C.T0 + 3 * 86400, source_failures=4)[0]
    assert worse < base and base - worse <= 0.5


def test_conviction_from_stored_signals():
    stand = _claim("s", "stand", signals={"held_since": C.T0, "reaffirmed": 30, "drop_denied": 4, "load_bearing": True})
    assert R.conv_reading(stand, C.T0 + 30 * 86400)["rung"] == 3
    weak = _claim("w", "stand", signals={"held_since": C.T0, "reaffirmed": 0})
    assert R.conv_reading(weak, C.T0)["rung"] == 0
    assert R.conv_reading(_claim("g", "gist"), C.T0)["state"] == "unweighed"
    gone = _claim("x", "guidance_belief", signals={"status": "superseded"})
    assert R.conv_reading(gone, C.T0)["state"] == "released"


def test_words_follow_d1481():
    assert k2_words.CONFIDENCE[1] == "This may be so" and len(k2_words.CONFIDENCE) == 5
    assert k2_words.conf_words(None, "unweighed") == "I have not weighed this yet"


def test_boxes_need_two_and_name_their_rule():
    a = _claim("a", store="x", source={"source_id": "book1"})
    b = _claim("b", store="x", source={"source_id": "book1"})
    c = _claim("c", store="x", source={"source_id": "book2"})
    boxes = k2_boxes.make([a, b, c], [])
    rules_ = [v["rule"] for v in boxes.values()]
    assert rules_ == ["same_source/box/1"]
    (box,) = boxes.values()
    assert box["members"] == ["a", "b"]


def test_box_reading_is_pooled_not_averaged():
    a = _claim("a", store="x", signals={}, source={"source_id": "k"})
    b = _claim("b", store="x", signals={}, source={"source_id": "k"})
    ev = {"a": _ev(3), "b": _ev(3)}                           # the same three memories behind both members
    ev["b"]["ev"] = ev["a"]["ev"]
    start = {i: R.start_reading(_claim(i)) for i in "ab"}
    (box,) = k2_boxes.make([a, b], []).values()
    cf, cv = k2_boxes.readings(box, {"a": a, "b": b}, ev, start, C.T0)
    assert cf["why"]["members"] == 2
    one = R.v1_value(1, ev["a"])[0]
    assert cf["value"] == round(one, 3)                       # pooled over the union, not counted twice
    assert cv["state"] == "unweighed"


def _built(tmp):
    data = C.make_data(tmp)
    claims, props, frags, rc = k2_run.collect(data)
    return data, claims, props, frags, k2_run.compute(claims, props, frags, now=C.T0 + 40 * 86400)


def test_end_to_end_on_fixture_and_data_untouched():
    with C.tmpdir() as tmp:
        data = C.make_data(tmp)
        before = C.tree_hash(data) if hasattr(C, "tree_hash") else None
        claims, props, frags, rc = k2_run.collect(data)
        res = k2_run.compute(claims, props, frags, now=C.T0 + 40 * 86400)
        assert res["claims"] and all(r["v1"]["rater"] == "conf_count/1" for r in res["claims"].values())
        s = k3_report.stats(res, claims, props, frags)
        assert s["claims"] == len(claims)
        assert json.dumps(s).find(C.MARK) < 0                  # no text of his in the counts
        out = os.path.join(tmp, "out")
        files = k2_run.write_jsonl(res, out)
        assert files["k2_readings.jsonl"]["bytes"] > 0
        if before is not None:
            assert C.tree_hash(data) == before


def test_refuses_to_write_under_data():
    with C.tmpdir() as tmp:
        data = C.make_data(tmp)
        with pytest.raises(SystemExit):
            k2_run.main(["--data", data, "--out", os.path.join(data, "o")])


def test_cross_tab_holes():
    g = k3_report.cross([(0, 0), (1, 1), (None, 2), ("unweighed", 1)])
    assert g["n"] == 2 and [0, 1] in g["holes"] and [0, 0] not in g["holes"]


def test_pack_and_score_roundtrip():
    openpyxl = pytest.importorskip("openpyxl")
    with C.tmpdir() as tmp:
        data, claims, props, frags, res = _built(tmp)
        from scripts.knowledge_lab.stores import Stores
        st = Stores(data)
        try:
            links, levels = k3_pack.build_rows(st, res, props, n=6)
        finally:
            st.close()
        assert len(levels) == 6 and len({r["sample"] for r in links}) == len(links)
        p = os.path.join(tmp, "pack.xlsx")
        k3_pack.write_xlsx(p, links, levels, k3_pack.population(props))
        wb = openpyxl.load_workbook(p)
        assert wb["key"].sheet_state == "hidden"
        assert "rule" not in " ".join(str(c.value) for c in wb["links"][1]).lower()
        for i, row in enumerate(wb["links"].iter_rows(min_row=2), 0):
            row[1].value = k3_pack.LINK_CHOICES[0] if i % 3 else k3_pack.LINK_CHOICES[1]
        for row in wb["levels"].iter_rows(min_row=2):
            row[1].value = "Right"
            row[2].value = k2_words.CONFIDENCE[1]
        wb.save(p)
        s = k3_score.score(p)
        assert s["links"]["accept"] + s["links"]["reject"] == len(links)
        assert s["levels"]["counts"]["right"] == len(levels)
        assert s["levels"]["own_level_given"] == len(levels)
        assert "accepted_share_population_weighted" in s["links"]


def test_spread_is_deterministic_and_covers_groups():
    g = {"a": list(range(10)), "b": list(range(10, 20)), "c": [99]}
    one, two = k3_pack.spread(g, 9), k3_pack.spread(g, 9)
    assert one == two and {x[0] for x in one} == {"a", "b", "c"}


def test_start_split_by_stored_signs():
    """D-1499: the flat start-low rung is split upward by signs already stored; dreams stay alone at the bottom."""
    t = 1_760_000_000.0
    pool = [_claim("g%d" % i, "gist", signals={"importance": v}) for i, v in enumerate((0.1, 0.1, 0.1, 0.9))]
    for c in pool:
        c["ts"] = t
    marks = R.cohort_marks(pool)
    assert [R.start_reading(c, marks=marks)["rung"] for c in pool] == [1, 1, 1, 2]
    heavy = R.start_reading(pool[3], marks=marks)
    assert heavy["rater"].endswith("+weighty_for_its_month") and heavy["class"] == "own_inference"
    flat = [_claim("w%d" % i, "wisdom", signals={"importance": 0.5}) for i in range(4)]
    assert {R.start_reading(c, marks=R.cohort_marks(flat))["rung"] for c in flat} == {1}
    seen = R.start_reading(_claim("r", "gist", signals={"replay_count": 1}))
    assert seen["rung"] == 2 and seen["rater"].endswith("+come_back_to")
    assert R.start_reading(_claim("s", "study_note", signals={"source_pass": 2, "replay_count": 1}))["rung"] == 2
    other = R.start_reading(_claim("h", "stand", signals={"replay_count": 3}))
    assert other["rung"] == 1, "only the kinds D-1479 starts low are split"
