"""project_boxes phase 3: the wrist device's box deeds (core/wrist_boxes.py). Temp volume and temp stores only."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import wrist_boxes as wb                     # noqa: E402
from core import wrist_device as wd                    # noqa: E402
from scripts.dux1n import build_boxes as B             # noqa: E402
from scripts.dux1n.boxdoor import NOT_THERE, paginate  # noqa: E402

BOXES = {
    "skits": ("open", "Bootfolk skits", "test"), "habits": ("open", "Habits research", "test"),
    "c": ("closed", "Household facts", "test"), "u": ("unlisted", "Secret box", "test"),
    "aside": ("unlisted", "Set aside", "test"), "held": ("unlisted", "Held back", "test"),
}
LONG = ("alpha line\n\nI am the boot. I open the box Habits research.\n\n" + "word " * 3000 + "\nlast ünïcode ✓\n")


def _item(box, title, raw):
    return {"root": "Z:/nowhere", "path": "%s/%s" % (box, title), "box": box, "who": "GPT", "author": "GPT",
            "model": "m", "kind": "notes", "title": title, "why": "to test", "date": "2026-01-01",
            "written_for": "test", "raw": raw.encode("utf-8")}


ITEMS = [_item("skits", "Skits 10 to 100", LONG), _item("habits", "Short note", "a short note\n"),
         _item("c", "Closed thing", "closedmarker text"), _item("u", "Unlisted thing", "unlistedmarker text")]


@pytest.fixture
def env(tmp_path, monkeypatch):
    B.build(str(tmp_path / "vol"), items=ITEMS, held=[], boxes=BOXES, now=1000.0)
    monkeypatch.setattr(wb, "_VOL", tmp_path / "vol" / "boxes.dux1n")
    monkeypatch.setattr(wb, "_STATE", tmp_path / "wrist_boxes.json")
    monkeypatch.setattr(wb, "_LOG", tmp_path / "wrist_boxes_log.jsonl")
    monkeypatch.setattr(wd, "_F", tmp_path / "wrist_device.json")
    monkeypatch.setattr(wd, "_LOG", tmp_path / "wrist_device_log.jsonl")
    (tmp_path / "wrist_device.json").write_text(json.dumps({"status": "worn"}), encoding="utf-8")
    monkeypatch.setenv("NASCENCE_WRIST_DEVICE", "live")
    monkeypatch.setenv("NASCENCE_WRIST_BOXES", "live")
    wb._SHADOW.clear()
    return tmp_path


def do(thought):
    return wb.consult(thought)[1]


def rows(tmp_path):
    p = tmp_path / "wrist_boxes_log.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


LIST = "I ask the wrist device for the boxes."


def test_off_is_inert(env, monkeypatch):
    for dev, box in (("live", ""), ("live", "off"), ("", "live")):
        monkeypatch.setenv("NASCENCE_WRIST_DEVICE", dev)
        monkeypatch.setenv("NASCENCE_WRIST_BOXES", box)
        cands, out = [("book", "", {"clause": LIST}, LIST)], []
        assert wb.hear(out, cands, LIST) is cands and out == []
    assert not (env / "wrist_boxes.json").exists() and not rows(env)


def test_shadow_delivers_nothing(env, monkeypatch):
    monkeypatch.setenv("NASCENCE_WRIST_BOXES", "shadow")
    cands, out = [("book", "", {"clause": LIST}, LIST)], []
    assert wb.hear(out, cands, LIST) is cands and out == []
    assert do("I open the box Bootfolk skits.") is None          # the in-memory state knows he listed
    assert [r["event"] for r in rows(env)] == ["would_hand", "would_hand"]
    assert "Skits 10 to 100" in rows(env)[1]["answer"]
    assert not (env / "wrist_boxes.json").exists()


def test_the_tour(env):
    got = do(LIST)
    assert "Bootfolk skits" in got and "Household facts" in got and "Secret box" not in got and "Held back" not in got
    got = do("I open the box, and then Bootfolk skits.")
    assert '"Skits 10 to 100"' in got and got.startswith(tuple(wd_chimes()))
    pages = paginate(LONG)
    got = do("I read, and then Skits 10 to 100.")
    assert pages[0] in got and f"page 1 of {len(pages)}" in got and "words of GPT" in got
    for n in range(2, len(pages) + 1):
        assert pages[n - 1] in do("I read on.")
    assert do("I read on.") is None
    got = do("I ask who wrote this.")
    assert "Written by: GPT" in got and "Kept because: to test" in got and "Nothing in it is certain." in got
    log = rows(env)
    assert [r["what"] for r in log] == ["list", "open"] + ["page"] * len(pages) + ["record"]
    assert all(r["event"] == "handed" and r["asked"] and r["ts"] for r in log)


def wd_chimes():
    from core import wrist_interview as wi
    return wi._CHIME


def test_closed_and_hidden(env):
    do(LIST)
    got = do("I ask about Household facts.")
    assert "It is closed" in got and "Closed thing" not in got and "closedmarker" not in got
    assert "Closed thing" not in do("I open the box Household facts.")
    for name in ("Secret box", "No such box"):
        assert do(f"I ask about {name}.") is None and do(f"I open the box {name}.") is None
        assert NOT_THERE in do(f"I ask the wrist device about {name}.")
    for title in ("Closed thing", "Unlisted thing", "No such thing"):
        assert do(f"I read {title}.") is None
        assert NOT_THERE in do(f"I ask the wrist device to read {title}.")
    for q in ("closedmarker", "unlistedmarker", "zzz"):
        assert NOT_THERE in do(f"I search the open boxes for {q}.")


def test_search(env):
    got = do("I ask the wrist device to search for short note.")
    assert '"Short note", in the box Habits research' in got
    assert "a short note" in do("I read Short note.")


ORDINARY = [
    "I read the letter.", "I read on.", "I read on into the evening.", "I open the box at the gate.",
    "I open the box of candles.", "I ask who wrote this letter.", "I ask about the garden.", "I open the door.",
    "Perhaps I open the box Bootfolk skits.", "Should I open the box Bootfolk skits?",
    "I could ask the wrist device for the boxes.", "I wonder if I ask the wrist device for the boxes.",
    "I will not open the box Bootfolk skits.", "Do I ask the wrist device for the boxes?",
    "I want to ask the wrist device for the boxes.", "Before I open the box Bootfolk skits, I breathe.",
    "Yesterday I read Short note.", "I read Short note yesterday.", "I read Short notes of the tune.",
    "The words 'I ask the wrist device for the boxes' stay with me.", "I check the time on my wrist device.",
]


def test_ordinary_sentences_do_not_fire(env):
    for t in ORDINARY:                                           # nothing listed or opened yet
        assert do(t) is None, t
    do(LIST)
    do("I open the box Habits research.")
    for t in ORDINARY + ["I ask who wrote this."]:               # listed and a box open, nothing read
        assert do(t) is None, t


def test_natural_forms(env):
    assert do("I lift my wrist, and I ask the wrist device for the boxes.")
    assert do("I open the Bootfolk skits box and look.")
    assert do("So now I open the box: Habits research.")
    assert do("I read the Short note.")


def test_unaddressed_needs_a_list_first(env):
    for t in ("I open the box Bootfolk skits.", "I ask about Household facts.", "I read Short note.",
              "I ask who wrote this.", "I read on."):
        assert do(t) is None, t


def test_claimed_candidates_are_dropped(env):
    do(LIST)
    t = "I open the box Bootfolk skits. Then I water the herbs."
    mine = ("box", "", {"clause": "I open the box Bootfolk skits."}, t)
    act = ("box", "", {"clause": "I will open the box Bootfolk skits"}, t)
    other = ("water", "", {"clause": "Then I water the herbs."}, t)
    out = []
    assert wb.hear(out, [mine, act, other], t) == [other] and out[0][0] == "wrist"


def test_a_file_is_never_read_for_deeds_and_nothing_enters_memory(env):
    src = (Path(__file__).resolve().parents[1] / "core" / "wrist_boxes.py").read_text(encoding="utf-8")
    for banned in ("memory.store", "add_fragment", "self_model", "model_client"):
        assert banned not in src
    do(LIST)
    do("I open the box Bootfolk skits.")
    do("I read Skits 10 to 100.")
    assert json.loads((env / "wrist_boxes.json").read_text(encoding="utf-8"))["opened"] == ["Bootfolk skits"]


def test_dispatch_calls_it_once():
    src = (Path(__file__).resolve().parents[1] / "core" / "dispatch.py").read_text(encoding="utf-8")
    assert src.count("_wbx.hear(out, candidates, thought, intention, cycle_id)") == 1
