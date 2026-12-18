"""Spec 4.1: the logical model, the validator rules V22 to V25, the registry, weights."""
import pytest

import common as C
from scripts.dux1n import model as M
from scripts.dux1n.jcs import canon_jcs

REG = C.registry()


def ok(rec, type_of=None):
    return M.validate(dict(rec, seq=1), REG, type_of)


def refused(rule, rec, type_of=None):
    with pytest.raises(M.Refused) as e:
        ok(rec, type_of)
    assert e.value.rule == rule, str(e.value)


def L(**kw):
    base = M.link("link:x", "SUPPORTS/1", [{"id": "a:1", "role": "from"}, {"id": "a:2", "role": "to"}], **C.env())
    base.update(kw)
    return base


def R(**kw):
    base = M.reading("rd:x", "link:x", "du", "look/1", verdict="for", **C.env())
    base.update(kw)
    return base


def test_canonical_line_is_sorted_and_stable():
    line = ok(C.block("note:a")).decode()
    assert line.startswith('{"at":1797000000,"body":{"text":"x"},"by":"du","id":"note:a","k":"block"')
    assert canon_jcs({"b": 1e21, "a": 0.1, "c": -0.0, "d": 5.0}) == '{"a":0.1,"b":1e+21,"c":0,"d":5}'


def test_door_conf_rounds_down_and_caps():
    assert M.door_conf(0.57) == 0.57 and M.door_conf(0.12349) == 0.1234
    assert M.door_conf(1.0) == 0.9999 and M.door_conf(0) == 0
    refused("V25", C.block("note:a", conf=1.0))
    refused("V25", C.block("note:a", conf=0.12345))


def test_v25_text_expressibility():
    refused("V25", C.block("note:a", extra=None))
    refused("V25", dict(C.block("note:a"), body={"x": float("nan")}))
    refused("V25", dict(C.block("note:a"), body={"x": [1, {"y": 2 ** 53 + 1}]}))
    ok(dict(C.block("note:a"), body={"x": 2 ** 53}, anything={"carried": ["whole", 1.5, True]}))


def test_envelope_rules():
    refused("V01", dict(C.block("note:a"), k="rel"))
    refused("V02", C.block("no_prefix"))
    refused("V04", C.block("note:a", t="lowercase/1"))
    refused("V05", dict(C.block("note:a"), by="nobody"))
    refused("V07", {k: v for k, v in C.block("o:1", **C.env("world", "lab")).items() if k != "src"})
    refused("V04", dict(M.tombstone("ts:1", "note:a", "gone", **C.env()), t="X/1"))
    ok(M.tombstone("ts:1", "note:a", "gone", **C.env("script", "lab")))


def test_v22_link_ends_and_roles():
    ok(L())
    refused("V22", L(ends=[{"id": "a:1", "role": "from"}]))
    refused("V22", L(ends=[{"id": "a:1", "role": "from"}, {"id": "a:2", "role": "sideways"}]))
    refused("V22", L(ends=[{"id": "a:1", "role": "from"}, {"id": "a:2", "role": "from"}]))
    refused("V22", L(ends=[{"id": "a:1", "role": "from"}, "bare text"]))
    refused("V22", L(ends=[{"id": "a:1", "role": "from"}, {"role": "to"}]))
    refused("V22", L(ends=[{"id": "a:1", "role": "from"}, {"id": "a:2", "role": "to", "data": {"x": "y" * 1100}}]))
    refused("V09", L(tier="causes"))                       # above the type's ceiling
    refused("V09", L(tier="maybe"))
    tri = M.link("link:t", "TRIAD/1", [{"id": "a:1", "role": "a"}, {"id": "a:2", "role": "b", "ord": 0},
                                       {"id": "a:3", "role": "b", "ord": 1, "data": {"w": 1}}], lag_s=2.5, **C.env())
    ok(tri)
    refused("V22", dict(tri, ends=tri["ends"][:1] + [{"id": "a:9", "role": "c"}]))   # role b needs 1 or more


def test_v12_unregistered_type_is_candidate_and_lab():
    e = [{"id": "a:1", "role": "x"}, {"id": "a:2", "role": "y"}]
    refused("V12", M.link("link:u", "NEWTYPE/1", e, **C.env()))
    refused("V12", M.link("link:u", "MAYBE/1", e, **C.env("script", "lab", status="established")))
    ok(M.link("link:u", "NEWTYPE/1", e, **C.env("script", "lab", status="candidate")))


def test_v24_span_needs_pin_and_parts():
    part = {"field": "/body/text", "span": [0, 4]}
    refused("V24", L(ends=[{"id": "a:1", "role": "from"}, {"id": "a:2", "role": "to", "part": part}]))
    ok(L(ends=[{"id": "a:1", "role": "from"}, {"id": "a:2", "role": "to", "part": part, "pin": 1}]))
    ok(L(ends=[{"id": "a:1", "role": "from"}, {"id": "a:2", "role": "to", "part": {"field": "/body/text"}}]))
    refused("V24", R(about={"id": "note:a", "part": part}))
    ok(R(about={"id": "note:a", "part": part, "pin": 3}))


def test_v23_readings():
    ok(R())
    refused("V23", R(rater="somebody"))
    refused("V23", R(method="nomethodversion"))
    refused("V23", {k: v for k, v in R().items() if k != "verdict"})          # neither verdict nor number
    refused("V23", R(num=0.4))                                                # number without space and numkind
    refused("V23", R(num=0.4, space="space:s", numkind="niceness"))
    ok(R(num=0.4, space="space:s", numkind="similarity", n=3, taken=5.5))
    refused("V23", R(verdict="strongly"))                                     # not in the base five
    ok(R(verdict="strongly"), type_of=lambda id: "SUPPORTS/1")                # the type adds the word
    for w in M.BASE_VERDICTS:
        ok(R(verdict=w))
    ok(R(method="mark/1", verdict="flagged"), type_of=lambda id: "SUPPORTS/1")
    refused("V23", R(method="mark/1", verdict="for"), type_of=lambda id: "SUPPORTS/1")
    refused("V23", R(snap=False))
    ok(M.reading("rd:y", "link:x", "model:gemma3:12b@judge1", "pair_read/2", verdict="partly", **C.env("agent", "lab")))


def test_minting_and_membership_shapes():
    b = M.text_block("hello", **C.env())
    assert b["id"] == M.text_id("hello") and len(b["id"]) == 4 + 32 and b["t"] == "TEXT/1"
    ok(b)
    ok(M.external_block("sha1", "abc", **C.env("script", "lab")))
    m = M.member_link("note:a", "br:e1", ord=0, **C.env())
    assert m["t"] == "MEMBER_OF/1" and [e["role"] for e in m["ends"]] == ["member", "group"]
    ok(m)
    refused("V22", {"k": "bracket", "id": "br:e1", "t": "EPISODE/1", "rev": 1, "add": ["note:a"], **C.env()})


def test_registry_and_weight_decay():
    assert REG.registered("SUPPORTS/1") and not REG.registered("MAYBE/1") and not REG.registered("NOPE/1")
    assert REG.lab_only("SECRET/1") and REG.registered("MEMBER_OF/1")
    assert REG.verdicts("SUPPORTS/1")[-1] == "strongly" and REG.verdicts("SUPPORTS/1", marks=True) == ("flagged", "kept")
    assert M.current_weight(0.9, 0, 100, {"decay": "none"}) == 0.9
    assert abs(M.current_weight(0.9, 0, 100, REG.weight_rule("SUPPORTS/1", "space:co_recall")) - 0.5) < 1e-12
    assert abs(M.current_weight(0.9, 0, 10, REG.weight_rule("SUPPORTS/1", "space:lin")) - 0.8) < 1e-12
    assert M.current_weight(0.9, 0, 1000, REG.weight_rule("SUPPORTS/1", "space:lin")) == 0.2


def test_revise_keeps_everything_and_bumps_rev():
    a = dict(C.block("note:a", "one"), seq=7)
    b = M.revise(a, body={"text": "two"})
    assert b["rev"] == 2 and "seq" not in b and b["who"] == a["who"] and b["body"] == {"text": "two"}
