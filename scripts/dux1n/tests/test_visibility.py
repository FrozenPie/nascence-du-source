"""Spec 4.5 item 1 under D-1473 / D-1475 (J-5953): Du's own models show, labelled outside sources show, lab judges,
undeclared sources, instruments, candidates and unperceived world truth do not."""
import numpy as np
import pytest

from scripts.dux1n import model as M, open_volume
from scripts.dux1n.engine import SegmentUnit, TailUnit
from scripts.dux1n.lab import leak_test
from scripts.dux1n.tests import common as C

SEAT = "model:gemma3:12b@hot"
JUDGE = "model:gemma3:12b@judge1"


def registry():
    reg = C.registry()
    for b in (M.source_block(SEAT, "own"), M.source_block(SEAT, "lab", method="grade/1"),
              M.source_block("script:dictionary", "outside"), M.source_block("dictionary", "outside")):
        reg.add_block(b)
    return reg


def agent_env(who="gemma3:12b@hot", via="test/1", vis="du", **kw):
    return C.env("agent", vis, who=who, via=via, status="established", **kw)


def rd(id, rater, method="night_pair/1", about="link:ab", vis="du", **kw):
    by = "du" if rater == "du" else "agent"
    return M.reading(id, about, rater, method, verdict="for", **C.env(by, vis, **kw))


VISIBLE = ["rd:du", "rd:own", "rd:teacher", "rd:dict", "link:own", "note:founder", "note:dict"]
HIDDEN = ["rd:grade", "rd:judge", "rd:teacher_nolabel", "rd:own_lab", "rd:own_cand", "rd:hidden_target",
          "link:judge", "link:undeclared", "note:founder_nolabel", "note:gauge", "obj:truth"]


def fill(w):
    w.append(C.block("note:a", "alpha"))
    w.append(C.block("note:b", "beta"))
    w.append(M.link("link:ab", "SUPPORTS/1", [{"id": "note:a", "role": "from"}, {"id": "note:b", "role": "to"}],
                    **C.env()))
    w.append(C.block("obj:truth", "world truth", **C.env("world", "lab")))
    w.append(rd("rd:du", "du"))
    w.append(rd("rd:own", SEAT))
    w.append(rd("rd:grade", SEAT, "grade/1", vis="lab"))           # same seat, a judging prompt
    w.append(rd("rd:judge", JUDGE, vis="lab"))
    w.append(rd("rd:teacher", "person:travis", conf=0.8))
    w.append(rd("rd:teacher_nolabel", "person:travis", vis="lab"))
    w.append(rd("rd:dict", "script:dictionary", conf=0.6))
    w.append(rd("rd:own_lab", SEAT, vis="lab"))
    w.append(M.reading("rd:own_cand", "link:ab", SEAT, "night_pair/1", verdict="for",
                       **C.env("agent", "lab", status="candidate")))
    w.append(M.reading("rd:hidden_target", "obj:truth", SEAT, "night_pair/1", verdict="for",
                       **C.env("agent", "lab")))
    ends = [{"id": "note:b", "role": "from"}, {"id": "note:a", "role": "to"}]
    w.append(M.link("link:own", "SUPPORTS/1", ends, **agent_env()))
    w.append(M.link("link:judge", "SUPPORTS/1", ends, **agent_env("gemma3:12b@judge1", vis="lab")))
    w.append(M.link("link:undeclared", "SUPPORTS/1", ends, **agent_env("other:7b@hot", vis="lab")))
    w.append(C.block("note:founder", "told", **C.env("founder", src="chat:travis", conf=0.7)))
    w.append(C.block("note:founder_nolabel", "told", **C.env("founder", "lab")))
    w.append(C.block("note:dict", "a word", **C.env("script", who="dictionary", via="import/1", conf=0.6,
                                                     status="established")))
    w.append(C.block("note:gauge", "gauge", **C.env("instrument", "lab")))


def test_sources_decide_what_du_sees():
    reg = registry()
    for sealed in (False, True):
        with C.tmpdir() as d:
            w = C.new_writer(d, registry=reg, leak_test=False)
            fill(w)
            if sealed:
                w.seal()
            w.close()
            du = open_volume(w.path, "du", registry=reg)
            got = {r["id"] for r in du.fetch(VISIBLE + HIDDEN)}
            assert got == set(VISIBLE)
            assert sorted(du.readings("link:ab").rater.tolist()) == sorted(["du", SEAT, "person:travis",
                                                                           "script:dictionary"])
            assert du.pair_read("note:a", "note:b", SEAT)
            assert du.pair_read("note:a", "note:b", "person:travis")
            assert not du.pair_read("note:a", "note:b", JUDGE)
            du.close()
            assert leak_test(w.path, registry=reg) == []


@pytest.mark.parametrize("id", ["rd:judge", "rd:grade", "link:undeclared", "rd:teacher", "note:gauge"])
def test_writer_refuses_to_declare_a_hidden_record_visible(id):
    rec = {"rd:judge": rd(id, JUDGE), "rd:grade": rd(id, SEAT, "grade/1"),
           "link:undeclared": M.link(id, "SUPPORTS/1", [{"id": "note:a", "role": "from"},
                                                        {"id": "note:b", "role": "to"}], **agent_env("x:1b@hot")),
           "rd:teacher": rd(id, "person:travis"),                       # no trust level
           "note:gauge": C.block(id, "gauge", **C.env("instrument"))}[id]
    with C.tmpdir() as d:
        w = C.new_writer(d, registry=registry(), leak_test=False)
        fill_min = [C.block("note:a"), C.block("note:b"),
                    M.link("link:ab", "SUPPORTS/1", [{"id": "note:a", "role": "from"},
                                                     {"id": "note:b", "role": "to"}], **C.env())]
        for r in fill_min:
            w.append(r)
        with pytest.raises(M.Refused) as e:
            w.append(rec)
        assert e.value.rule == "V11"
        w.close()


def test_leak_test_catches_judge_readings_when_the_mask_is_forced_open(monkeypatch):
    reg = registry()
    with C.tmpdir() as d:
        w = C.new_writer(d, registry=reg, leak_test=False)
        fill(w)
        w.seal()
        w.close()
        for unit in (SegmentUnit, TailUnit):
            monkeypatch.setattr(unit, "du_mask", lambda self, rows: np.ones(len(rows), bool), raising=False)
        whys = {(p.get("id"), p["why"]) for p in leak_test(w.path, registry=reg)}
        ids = {i for i, _ in whys}
        assert {"rd:judge", "rd:grade", "link:undeclared"} <= ids


def test_a_reading_of_a_record_hidden_later_goes_with_it():
    reg = registry()
    with C.tmpdir() as d:
        w = C.new_writer(d, registry=reg, leak_test=False)
        w.append(C.block("note:a", "alpha"))
        w.append(rd("rd:own", SEAT, about="note:a"))
        w.append(M.revise(C.block("note:a", "alpha", **C.env("du", "lab"))))
        w.close()
        du = open_volume(w.path, "du", registry=reg)
        assert du.fetch(["rd:own", "note:a"]) == [] and len(du.readings("note:a")) == 0
        du.close()


def test_declarations_load_from_the_schema_volume():
    with C.tmpdir() as d:
        s = C.new_writer(d, name="schema", leak_test=False)
        s.append(M.source_block(SEAT, "own"))
        s.append(M.source_block(SEAT, "lab", method="grade/1"))
        s.close()
        from scripts.dux1n.engine import load_registry
        import os
        reg = load_registry(os.path.dirname(s.path))
        assert reg.source_class(SEAT, "night_pair/1") == "own" and reg.source_class(SEAT, "grade/1") == "lab"
