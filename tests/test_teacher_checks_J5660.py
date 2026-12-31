"""J-5660: the teacher's defeater checks and the lab read harness. No model call, every store on a temp path."""
import asyncio
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from core import composition, observer_sink, profile, teacher, teacher_challenge   # noqa: E402
import lab_teacher_read   # noqa: E402
import teacher_checks     # noqa: E402


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(observer_sink, "_SINK_F", tmp_path / "observer" / "judge_verdicts.jsonl")
    monkeypatch.setattr(teacher, "_STATE", tmp_path / "teacher_state.json")
    monkeypatch.setattr(profile, "guard_path", lambda p, *a, **k: p)
    monkeypatch.setattr(teacher_challenge, "_QUEUE", tmp_path / "teacher_challenges.jsonl")
    monkeypatch.setattr(teacher, "_store", lambda text, ref: None)
    return tmp_path


async def fake(url, system, user, **kw):
    if system == teacher.PIECE_SYS:
        return {"observation": "You kept to the page.", "question": "Why?",
                "try": "Name the colour of one thing.", "mark": "solid"}
    return {"levels": {"writing": "plain description"}, "summary": "A fair term."}


def test_harness_runs_both_prompts_and_the_checks_read_them(env):
    res = asyncio.run(lab_teacher_read.run(fake))
    assert all(s["usable"] for s in res["samples"])
    queued = teacher_challenge.challenges()
    assert len(queued) == 2
    for c in queued:
        teacher_challenge.answer(c["id"], "travis", "taken back", "You were right.")
    teacher_challenge.deliver(teacher._label, teacher._store, teacher._observe)
    assert any("school report" in line for s in res["samples"] for line in s["lines"])
    got = teacher_checks.collect(env)
    assert got["teacher_pieces"] == len(lab_teacher_read.SAMPLES)
    assert got["D-1225 objections"] == {"disputes": 2, "gave_way_share": 1.0, "disputes_per_piece": 0.4}
    assert got["D-1223 spread and overturn"]["by_confidence_word"]["fairly sure"]["taken_back"] == 2
    assert got["D-1221/D-1222 drift"]["pieces_copying_one_word_for_word"] == 0


def test_drift_counts_only_what_is_not_in_the_material():
    said = ["", "", "name the colour of one thing"]
    p = [{"piece": "x", "said": said, "try": said[2], "material": "", "task": ""},
         {"piece": "I will name the colour of one thing today", "said": [""], "material": "", "task": ""}]
    got = teacher_checks.phrase_drift(p)
    assert got["pieces_copying_one_word_for_word"] == 1 and got["share_from_words_said_before"] > 0
    p[1]["material"] = p[1]["piece"]
    assert teacher_checks.phrase_drift(p)["pieces_copying_one_word_for_word"] == 0


def test_empty_data_dir(tmp_path):
    got = teacher_checks.collect(tmp_path)
    assert got["teacher_pieces"] == 0 and got["D-1225 objections"]["gave_way_share"] is None


def test_rung_move_is_stamped(tmp_path, monkeypatch):
    from core.memory import store
    monkeypatch.setattr(store, "store_fragment", lambda *a, **k: None)
    monkeypatch.setattr(profile, "guard_path", lambda p, *a, **k: p)
    monkeypatch.setattr(composition, "_STATE", tmp_path / "composition_state.json")
    monkeypatch.setattr(composition, "_LOG", tmp_path / "composition_log.jsonl")
    monkeypatch.setattr(composition, "_flow_on", lambda name: name == "teacher_grade")
    for i in range(3):
        composition._record("describe", "t", "p", None, "", rung=0, teacher_score=1.0)
        d = json.loads((tmp_path / "composition_state.json").read_text(encoding="utf-8"))
        assert ("rung_moved_ts" in d) == (i == 2) and d["rung_watch_ts"]
    assert d["rung"] == 1
