"""J-5578: the teacher's word. No model call (fake callable), every store on a temp path."""
import asyncio
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import composition, flow_switch, observer_sink, profile, teacher, teacher_challenge   # noqa: E402


@pytest.fixture
def env(tmp_path, monkeypatch):
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    sw = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", sw)
    monkeypatch.setattr(observer_sink, "_SINK_F", tmp_path / "observer.jsonl")
    monkeypatch.setattr(teacher, "_STATE", tmp_path / "teacher_state.json")
    monkeypatch.setattr(teacher_challenge, "_QUEUE", tmp_path / "teacher_challenges.jsonl")
    monkeypatch.setattr(profile, "guard_path", lambda p, *a, **k: p)
    stored = []
    monkeypatch.setattr(teacher, "_store", lambda text, ref: stored.append(text))

    def switch(**names):
        sw.write_text(json.dumps(names), encoding="utf-8")
        flow_switch._reset_cache()
    switch()
    yield switch, stored
    flow_switch._reset_cache()


def fake(*answers):
    seq, seen = list(answers), []

    async def call(url, system, user, **kw):
        seen.append((system, user))
        return seq.pop(0)
    call.seen = seen
    return call


def word(mark, obs="You kept to the page."):
    return {"observation": obs, "question": "Why the tide?", "try": "Name one colour.", "mark": mark}


def visit(call, piece="P" * 3000):
    return asyncio.run(teacher.visit(call, "writing", "task", "material", piece))


def test_off_calls_and_writes_nothing(env):
    call = fake()
    assert visit(call) == {"lines": [], "rung_score": None}
    assert teacher.note_answer("To my teacher: no.") == ""
    assert not call.seen and not teacher._STATE.exists()


def test_two_reads_set_confidence_lower_mark_wins_text_whole(env):
    switch, stored = env
    switch(teacher_grade=True)
    long = "x" * 900
    call = fake(word("solid"), word("getting there", long))
    got = visit(call)
    assert got["rung_score"] == teacher._RUNG_SCORE[1]
    line = got["lines"][0]
    assert line.startswith("(my teacher told me, through a model that was not recorded; may be wrong; somewhat sure)") and long in line
    assert "Mark: getting there." in line and "P" * 3000 in call.seen[0][1] and len(stored) == 1


def test_unusable_read_gives_no_word(env):
    switch, stored = env
    switch(teacher_grade=True)
    assert visit(fake(word("solid"), word("A+")))["lines"] == [] and not stored


def test_too_big_is_not_sent_and_not_cut(env):
    switch, _ = env
    switch(teacher_grade=True)
    call = fake()
    assert visit(call, piece="y" * 100000)["lines"] == [] and not call.seen


def test_challenge_goes_to_a_person_and_the_answer_is_heard_once(env, monkeypatch):
    switch, stored = env
    switch(teacher_grade=True)
    visit(fake(word("solid"), word("solid")))
    assert teacher.note_answer("A thought about tea.") == ""
    heard = []
    from core import wandering
    monkeypatch.setattr(wandering, "perceive", lambda text, **k: heard.append(text))
    from nodes.idle_thought.after_thought_teacher_answer import after_thought_teacher_answer
    words = "To my teacher: the page did say it. " + "z" * 3000
    after_thought_teacher_answer(words)
    assert heard == ["What I said to my teacher about my writing piece has been passed on to be looked at."]
    assert teacher.note_answer("To my teacher: again.") == ""
    c, = teacher_challenge.challenges()
    assert (c["words"], c["piece"], c["material"], c["mark"]) == (words, "P" * 3000, "material", "solid")
    assert "You kept to the page." in c["remark"] and c["answer"] is None
    call = fake(word("solid"), word("solid"))
    assert len(visit(call)["lines"]) == 1 and len(call.seen) == 2          # no model reads the challenge
    teacher_challenge.answer(c["id"], "claude", "stands", "The page does not say it.")
    with pytest.raises(ValueError):
        teacher_challenge.answer(c["id"], "travis", "neither", "Again.")
    first = visit(fake(word("solid"), word("solid")))["lines"][0]
    assert first.startswith("(Claude told me; may be wrong; somewhat sure)") and "The page does not say it." in first
    assert not any("Claude told me" in x for x in visit(fake(word("solid"), word("solid")))["lines"])
    assert any(words in s and "Claude told me" in s for s in stored)


def test_script_lists_shows_and_answers(env, capsys):
    switch, _ = env
    switch(teacher_grade=True)
    visit(fake(word("solid"), word("solid")))
    teacher.note_answer("To my teacher: no.")
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import teacher_challenges as script
    cid = teacher_challenge.challenges()[0]["id"]
    assert script.main(["list"]) == 0 and "1 open, 1 in all" in capsys.readouterr().out
    assert script.main(["show", cid]) == 0
    assert script.main(["answer", cid, "--by", "Mara", "--verdict", "taken-back", "--text", "You are right."]) == 0
    assert script.main(["answer", "t0", "--by", "Mara", "--verdict", "stands", "--text", "x"]) == 2
    assert teacher_challenge.challenges()[0]["answer"]["verdict"] == "taken back"


def test_term_report_tallies_in_words(env, monkeypatch):
    switch, _ = env
    switch(teacher_grade=True)
    monkeypatch.setattr(teacher, "TERM_PIECES", 2)
    visit(fake(word("solid"), word("solid")))
    got = visit(fake(word("solid"), word("solid"), {"levels": {"writing": "plain description"}, "summary": "Steady."}))
    report = got["lines"][-1]
    assert "'solid' twice" in report and "Level: plain description" in report
    assert not any(c.isdigit() for c in report)


def test_rung_follows_teacher_mark_only(env):
    switch, _ = env
    old = [{"rung": 0, "score": 1.0}] * 3
    assert composition._step(0, old) == 1
    switch(teacher_grade=True)
    assert composition._step(0, old) == 0
    assert composition._step(0, [{"rung": 0, "score": None, "teacher_score": 0.85}] * 3) == 1
    assert composition._step(1, [{"rung": 1, "score": None, "teacher_score": 0.6}] * 3) == 1


def test_judge_hidden_but_drills_untouched(env):
    switch, _ = env
    from nodes.idle_thought.after_thought_lesson_record import after_thought_lesson_record as rec
    switch(teacher_grade=True)
    assert rec("essay", {"title": "T", "measured": 0.8}) == "I finished 'T' and wrote what I understood of it."
    assert rec("arithmetic", {"results": []}) is None
