"""J-5675: the record-only second look. Temp paths only (log, switch file); no model call, no live store."""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import flow_switch, lane2, second_look as sl                       # noqa: E402
from nodes.idle_thought.seed_part_second_look import seed_part_second_look   # noqa: E402

tmp = Path(tempfile.mkdtemp())
flow_switch._SWITCH_F = tmp / "flow_switches.json"
sl._LOG = tmp / "second_look.jsonl"
sl._note_call = lambda user: None
room = {"location": "garden"}
lane2._read_room = lambda: room
os.environ.pop("NASCENCE_FLOW_SECOND_LOOK_RECORD", None)

PERCEPTS = {"world": {"place": "garden", "weather": "clear", "weather_dir": 270, "warmth": 0.78, "sun_az": 263.8,
                      "sounds": ["tui_song"], "cat_at": "garden", "sun_phase": "afternoon", "sun_arc": 0.82,
                      "warmth_band": "warm"},
            "body": {"drive": 0.71}, "somatic": {"energy": 0.01, "fatigue": 0.5}}


def switch(on):
    flow_switch._SWITCH_F.write_text(json.dumps({"second_look_record": on}), encoding="utf-8")
    flow_switch._reset_cache()


def rows():
    return [json.loads(x) for x in sl._LOG.read_text(encoding="utf-8").splitlines()] if sl._LOG.exists() else []


class Untouchable:
    def __getattr__(self, name):
        raise AssertionError(f"read while off: {name}")

    def __iter__(self):
        raise AssertionError("read while off")


def reply(text):
    async def post(url, payload, timeout_s):
        assert url == lane2.BASE_URL and timeout_s == 90
        assert payload["options"] == {"temperature": 0.2, "num_predict": 1400, "num_ctx": 4096}
        return {"message": {"content": text}, "done_reason": "stop"}
    return post


async def look(post):
    sl._post = post
    sl._task = None
    sl.record_after_prediction(PERCEPTS)
    if sl._task:
        await sl._task


async def main():
    # off: nothing read, no task, no file
    switch(False)
    sl.record_after_prediction(Untouchable())
    seed = ["a", "b"]
    assert seed_part_second_look(Untouchable(), seed, False) is None
    assert seed == ["a", "b"] and sl._task is None and not sl._LOG.exists()

    switch(True)
    user = sl.user_prompt(PERCEPTS)
    assert user.startswith("WHAT REACHES ME HERE:\n- place: garden")
    for bad in ("body", "somatic", "drive", "270", "263", "0.78", "0.82", "PERCEPTS", "you"):
        assert bad not in user, bad
    assert "warmth band: warm" in user and "sun phase: afternoon" in user and "tui (a native songbird)" in user
    assert sl.user_prompt({"world": {}, "body": {"drive": 1}}) == ""

    long_note = "The cat is here " + "and stays " * 500 + "END"
    await look(reply(json.dumps({"noticed": long_note, "cannot_tell": "whether it is asleep"})))
    r = rows()[-1]
    assert r["outcome"] == "produced" and r["noticed"] == long_note and r["user_prompt"] == user
    assert r["has_digit"] is False and r["body_words"] == []

    state = NS(recent_inner_thoughts=[{"thought": "I wonder where the cat went."}])
    seed = ["Right now: the garden."]
    assert seed_part_second_look(state, seed, False) is None and seed == ["Right now: the garden."]
    assert rows()[-1]["would_offer"] is True and rows()[-1]["seed_parts"] == seed
    seed_part_second_look(state, seed, False)
    assert rows()[-1]["why_not"] == ["offered_before"]

    await look(reply(json.dumps({"noticed": "The cat is by me", "cannot_tell": ""})))
    room["location"] = "study"
    seed_part_second_look(NS(recent_inner_thoughts=[{"thought": "the fire"}]), seed, True)
    assert rows()[-1]["why_not"] == ["other_place", "topic"] and rows()[-1]["held"] is True
    room["location"] = "garden"
    sl._pending["looked_at"] -= lane2.TICK_S + 1
    seed_part_second_look(state, seed, False)
    assert rows()[-1]["why_not"] == ["stale"] and sl._pending is None
    n = len(rows())
    seed_part_second_look(state, seed, False)
    assert len(rows()) == n

    for text, outcome in (("not json", "bad_reply"), ('{"noticed": "", "cannot_tell": ""}', "empty")):
        await look(reply(text))
        assert rows()[-1]["outcome"] == outcome and sl._pending is None

    async def slow(*a):
        raise asyncio.TimeoutError()

    async def boom(*a):
        raise OSError("down")

    await look(slow)
    assert rows()[-1]["outcome"] == "timeout"
    await look(boom)
    assert rows()[-1]["outcome"] == "error" and sl._pending is None

    # the caller never waits; a second tick while one is in flight is skipped
    gate = asyncio.Event()

    async def hang(*a):
        await gate.wait()
        return {"message": {"content": "{}"}}

    sl._post, sl._task = hang, None
    sl.record_after_prediction(PERCEPTS)
    assert not sl._task.done()
    sl.record_after_prediction(PERCEPTS)
    assert rows()[-1]["outcome"] == "skipped_busy"
    gate.set()
    await sl._task

    sl.record_after_prediction(None)          # never raises
    seed_part_second_look(None, seed, False)
    print("OK J-5675", len(rows()), "rows")


asyncio.run(main())
