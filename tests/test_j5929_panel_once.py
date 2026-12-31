"""J-5929 (D-1453): one model on one URL is asked once; two different seats are still asked twice.

No model, no live store: judge_panel._ask is stubbed and both logs are temp paths. Run: python -m pytest -q
tests/test_j5929_panel_once.py
"""
import asyncio
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from core import judge_panel as jp  # noqa: E402

SAME = "http://127.0.0.1:11440"
OTHER = "http://127.0.0.1:11439"


@pytest.fixture
def panel(monkeypatch, tmp_path):
    """Returns (setup, run): setup(seat urls/models, answers by url) -> list of URLs asked."""
    monkeypatch.setattr(jp, "_DATA", tmp_path)
    monkeypatch.setattr(jp, "_LOG", tmp_path / "panel.jsonl")
    monkeypatch.setattr(jp, "_INPUTS_LOG", tmp_path / "inputs.jsonl")
    monkeypatch.setattr(jp, "JUDGE_INPUT_SAMPLE_EVERY", 1)

    def setup(answers, j2=SAME, m2="falcon3:7b"):
        monkeypatch.setattr(jp, "JUDGE_1", SAME)
        monkeypatch.setattr(jp, "JUDGE_2", j2)
        monkeypatch.setattr(jp, "JUDGE_1_MODEL", "falcon3:7b")
        monkeypatch.setattr(jp, "JUDGE_2_MODEL", m2)
        asked = []
        queue = list(answers)

        async def fake_ask(session, url, system, user, key, timeout=90, num_predict=200):
            asked.append(url)
            return queue.pop(0)

        monkeypatch.setattr(jp, "_ask", fake_ask)
        return asked

    def rows(name="panel.jsonl"):
        return [json.loads(l) for l in (tmp_path / name).read_text(encoding="utf-8").splitlines()]

    return setup, rows


def ans(v, why="w", err=None, secs=1.5):
    return (v, why, err, secs)


@pytest.mark.parametrize("verdict", [True, False])
def test_same_seat_asks_once(panel, verdict):
    setup, rows = panel
    asked = setup([ans(verdict)])
    d = asyncio.run(jp.rule_detail("s", "u", "bears"))
    assert asked == [SAME]
    assert (d["v1"], d["v2"], d["verdict"], d["how"], d["why"], d["one_call"]) == (
        verdict, verdict, verdict, "agreed", "w", True)
    row = rows()[0]
    assert row["one_call"] is True
    assert (row["v2"], row["why2"], row["err2"], row["s2"], row["hub2"]) == (verdict, "w", None, 1.5, "11440")
    assert rows("inputs.jsonl")[0]["one_call"] is True and rows("inputs.jsonl")[0]["split"] is False


def test_rule_wrapper_asks_once(panel):
    setup, _ = panel
    asked = setup([ans(True)])
    assert asyncio.run(jp.rule("s", "u", "cuts")) is True
    assert asked == [SAME]


def test_same_seat_failure_is_unavailable_and_counted_once(panel):
    setup, rows = panel
    asked = setup([ans(None, None, "timeout", 90.0)])
    d = asyncio.run(jp.rule_detail("s", "u", "bears"))
    assert asked == [SAME]
    assert (d["verdict"], d["how"], d["err1"], d["err2"]) == (None, "unavailable", "timeout", "timeout")
    st = jp.status()
    assert st["err_causes"] == {"timeout": 1} and st["one_call"] == 1
    assert st["v1_null_rate"] == st["v2_null_rate"] == 1.0
    assert rows()[0]["one_call"] is True


@pytest.mark.parametrize("j2,m2", [(OTHER, "falcon3:7b"), (OTHER, "gemma4:12b"), (SAME, "gemma4:12b")])
def test_different_seats_ask_twice(panel, j2, m2):
    setup, rows = panel
    asked = setup([ans(True, "a"), ans(True, "b")], j2=j2, m2=m2)
    d = asyncio.run(jp.rule_detail("s", "u", "advances"))
    assert asked == [SAME, j2]
    assert (d["why1"], d["why2"], d["how"], d["one_call"]) == ("a", "b", "agreed", False)
    assert "one_call" not in rows()[0] and "one_call" not in rows("inputs.jsonl")[0]


def test_different_seats_split_still_goes_to_tiebreak(panel):
    setup, _ = panel
    asked = setup([ans(True), ans(False), ans(False, "t")], j2=OTHER, m2="gemma4:12b")
    d = asyncio.run(jp.rule_detail("s", "u", "advances"))
    assert asked == [SAME, OTHER, jp.TIEBREAK]
    assert (d["verdict"], d["how"], d["why"]) == (False, "tiebreak", "t")


def test_trailing_slash_and_case_are_the_same_seat(panel):
    setup, _ = panel
    asked = setup([ans(True)], j2=SAME + "/", m2="Falcon3:7b")
    asyncio.run(jp.rule_detail("s", "u", "x"))
    assert asked == [SAME]
