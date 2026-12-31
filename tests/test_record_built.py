"""J-6138: scripts/record_built.py. Every volume is in a temp directory; no model is called."""
import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts import record_built as R                     # noqa: E402
from scripts.dux1n import model as M, open_volume          # noqa: E402
from scripts.dux1n.writer import Writer                    # noqa: E402

INTRO = "I say how {from} bears on {to}."
ENV = {"by": "agent", "who": "m@hot", "via": "test/1", "src": "test:row", "visibility": "lab", "at": 1797000000.0}
RATER, METHOD = "model:m@hot", "pair_read/1"
LONG = "A long passage. " * 4000 + "THE END"


def reg(**kw):
    return M.TypeRegistry([R.bearing_type(**kw)])


def blk(id, text, rev=1):
    return dict({"k": "block", "id": id, "t": "PASSAGE/1", "rev": rev, "body": {"text": text}}, **ENV)


def records(a=None, b=None):
    return [("from", "a passage", a or blk("arr:1", LONG)), ("to", "what I hold", b or blk("hyp:1", "Claim."))]


def test_prompt_is_whole_and_carries_handles_not_ids():
    system, user, h = R.render_prompt(reg(), R.BEARING, INTRO, records())
    assert LONG in user and user.startswith("RECORD A (a passage):\n\n") and "RECORD B (what I hold):" in user
    assert "arr:1" not in system + user and "hyp:1" not in system + user
    assert h.table == {"A": "arr:1", "B": "hyp:1"} and h.revisions == {"arr:1": 1, "hyp:1": 1}
    assert system.startswith("I say how A bears on B.\n\nfor: if A is right, B holds")
    assert "verdict: <one of for, against, partly, does_not_bear, unclear>" in system
    assert "{" not in system and "unreadable" not in system


def test_gloss_is_data_and_swaps_one_line():
    old = R.render_prompt(reg(), R.BEARING, INTRO, records())[0].splitlines()
    new = R.render_prompt(reg(glosses={"against": "{from} denies {to}"}), R.BEARING, INTRO, records())[0].splitlines()
    assert [(x, y) for x, y in zip(old, new) if x != y] == [(next(l for l in old if l.startswith("against:")),
                                                            "against: A denies B")]
    with pytest.raises(ValueError):
        R.bearing_type(glosses={"nope": "x"})


def test_a_word_without_a_gloss_is_refused():
    r = M.TypeRegistry([M.link_type_block("BARE")])
    with pytest.raises(ValueError):
        R.choice_lines(r, "BARE/1", {})


def test_handles_and_whole_bodies():
    h = R.Handles()
    assert [h.add(blk("n:%d" % i, "x")) for i in range(28)][25:] == ["Z", "AA", "AB"]
    assert h.add(blk("n:0", "x")) == "A" and h.id("AA") == "n:26" and h.handle("n:1") == "B"
    with pytest.raises(ValueError):
        h.add(blk("n:0", "y", rev=2))
    rec = dict(blk("n:x", "t"), body={"title": "T", "text": LONG, "tags": ["a"]})
    assert R.record_text(rec) == 'title: T\n\ntext: %s\n\ntags: ["a"]' % LONG
    with pytest.raises(ValueError):
        R.record_text(dict(blk("n:e", "t"), body={}))
    with pytest.raises(ValueError):
        R.render_prompt(reg(), R.BEARING, INTRO, records()[:1])


WORDS = ["for", "against", "partly", "does_not_bear", "unclear"]


@pytest.mark.parametrize("text", [
    "verdict: against\nwhy: it says no.\nSecond line.",
    "**Verdict:** Against.\n**why:** it says no.\nSecond line.",
    '{"verdict": "against", "why": "it says no.\\nSecond line."}',
    '```json\n{"verdict": "against", "why": "it says no.\\nSecond line."}\n```',
])
def test_parse_good(text):
    a = R.parse_answer(text, WORDS)
    assert (a.verdict, a.error, a.raw) == ("against", None, text)
    assert a.why.startswith("it says no.") and a.why.endswith("Second line.")


@pytest.mark.parametrize("text,finish", [
    (None, None), ("I think it supports it.", None), ("verdict: supports\nwhy: x", None),
    ("verdict: against or partly\nwhy: x", None), ("verdict: for\nverdict: against\nwhy: x", None),
    ("verdict: for", None), ('{"verdict": "for", "why": ""}', None), ('{"verdict": "for", "wh', None),
    ('{"verdict": 3, "why": "x"}', None), ("verdict: for\nwhy: the reason bro", "length"),
])
def test_parse_never_guesses(text, finish):
    a = R.parse_answer(text, WORDS, finish)
    assert a.verdict == "unreadable" and a.error and a.raw == (text or "")


def test_round_trip_on_a_temp_volume():
    with tempfile.TemporaryDirectory(prefix="rb_J6138_", ignore_cleanup_errors=True) as d:
        r, path = reg(), os.path.join(d, "v.dux1n")
        recs = records()
        w = Writer(path, create=True, registry=r, proving=False, auto_seal=False)
        for _, _, rec in recs:
            w.append(rec)
        w.commit()
        plain = [rec for _, _, rec in recs]
        with open_volume(path, "lab", registry=r) as v:
            assert not R.read_already(v, plain, RATER, METHOD)
        _, _, h = R.render_prompt(r, R.BEARING, INTRO, recs)
        R.write_call(w, "call:1", METHOD, h, "m", "hot", ENV)
        good = R.parse_answer("verdict: partly\nwhy: " + LONG, R.vocabulary(r, R.BEARING))
        roles = {"from": "A", "to": "B"}
        lid, rid = R.write_answer(w, R.BEARING, roles, h, good, "call:1", RATER, METHOD, ENV)
        # a second rater reads beside the first; the link is written once
        R.write_call(w, "call:2", METHOD, h, "n", "26b", ENV)
        bad = R.parse_answer("no idea", WORDS)
        lid2, rid2 = R.write_answer(w, R.BEARING, roles, h, bad, "call:2", "model:n@26b", METHOD, ENV)
        assert lid2 == lid and rid2 != rid
        w.close(seal=True)
        with open_volume(path, "lab", registry=r) as v:
            first, second = v.fetch([rid, rid2])
            assert first["verdict"] == "partly" and first["body"] == {"call": "call:1", "why": good.why}
            assert second["verdict"] == "unreadable" and second["body"]["raw"] == "no idea"
            assert {e["role"]: e["id"] for e in v.fetch([lid])[0]["ends"]} == {"from": "arr:1", "to": "hyp:1"}
            assert v.fetch(["call:1"])[0]["body"]["handles"] == {"A": "arr:1", "B": "hyp:1"}
            assert R.read_already(v, plain, RATER, METHOD)
            assert not R.read_already(v, plain, "model:other@x", METHOD)
            assert not R.read_already(v, plain, RATER, "pair_read/2")
            assert not R.read_already(v, [plain[0], dict(plain[1], rev=2)], RATER, METHOD)


def test_same_prompt_and_parse_as_the_p0_run():
    """The R form of J-5952 P0, rebuilt from this module, is byte for byte the same, and reads its stored answers
    the same way (an answer that hit the token limit aside)."""
    sys.path.insert(0, str(ROOT / "scripts"))
    P = pytest.importorskip("record_built_p0_j5952")
    a, b = blk("arr:1", LONG), blk("hyp:1", "Claim.")
    intro = ("I am reading two records side by side. Record {from} is a passage I took in from my reading. Record {to} "
             "is one thing I am holding open (a claim or a question of mine). I say how {from} bears on {to}, judging "
             "only from the two texts in front of me. Any of these answers is a good answer.")
    system, user, _ = R.render_prompt(reg(), R.BEARING, intro, [("from", "a passage I took in", a),
                                                                ("to", "what I am holding open", b)])
    assert (system, user) == P.render_prompt(P.registry(), a, b)


def test_reads_the_stored_p0_answers_as_p0_did():
    """J-5952's stored record-built answers (an answer that hit the token limit aside); the rows are not in git."""
    files = sorted((ROOT / "docs" / "lab" / "J-5952_data").glob("raw_R_*.jsonl"))
    if not files:
        pytest.skip("no J-5952 rows in this tree")
    seen = 0
    for f in files:
        for line in f.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if "raw" not in row or row.get("finish") == "length":
                continue
            got = R.parse_answer(row["raw"], WORDS)
            assert (got.verdict, got.why) == (row.get("verdict", "unreadable"), row.get("why", "")), row["pid"]
            seen += 1
    assert seen
