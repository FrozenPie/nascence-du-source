"""Factory flow lane 1D (senses): M2 percept-ledger note calls, M16 earned_only, C-101 letter label.

Every store is a temp path. The switch file is a temp file. No model call, no write under data/ (core.sensorium keeps its
state in a module dict that is only loaded from disk when empty, so each test hands it a filled dict and never saves).
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import flow_switch, percept_ledger   # noqa: E402
from core import sensorium as S                # noqa: E402  (import does no I/O: state stays {} until _load())


@pytest.fixture
def switches(tmp_path, monkeypatch):
    """Returns set(**names) that writes the temp switch file. Off by default; cache reset on both sides."""
    import os
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    f = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", f)
    monkeypatch.setattr(percept_ledger, "_LEDGER_F", tmp_path / "percepts_by_moment.jsonl")
    flow_switch._reset_cache()
    percept_ledger.drain()
    with percept_ledger._lock:
        percept_ledger._buf.clear()

    def _set(**names):
        f.write_text(json.dumps(names), encoding="utf-8")
        flow_switch._reset_cache()
    yield _set
    flow_switch._reset_cache()
    with percept_ledger._lock:
        percept_ledger._buf.clear()


@pytest.fixture
def room(monkeypatch):
    """A filled in-memory room so nothing calls _load(); _save/_save_now are stubbed so nothing is written."""
    st = {"location": "study", "weather": "clear", "fire": "burning", "wind": "", "woodpile": 9,
          "study": {"_init": True, "curtains_open": True, "clock_running": True}, "milestones": {}}
    monkeypatch.setattr(S, "state", st)
    monkeypatch.setattr(S, "_save", lambda *a, **k: None)
    monkeypatch.setattr(S, "_save_now", lambda *a, **k: None)
    return st


def _rows():
    return percept_ledger.drain()


# ── M2: the helper and the decorator ─────────────────────────────────────────────────────────────────────────────
def test_pl_off_is_noop_and_returns_same_object(switches, room):
    t = "the fire shifts in the grate"
    assert S._pl("tick.fire", t) is t
    assert S._pl("tick.fire", "") == ""
    assert S._pl("tick.fire", None) is None
    switches(percept_ledger=True)
    assert _rows() == []            # nothing was buffered while off


def test_pl_on_buffers_family_place_engine(switches, room):
    switches(percept_ledger=True)
    t = "rain ticks on the glass"
    assert S._pl("tick.weather", t, earned=True) is t
    S._pl("scene.extra", "", earned=False)          # empty text is never a row
    rows = _rows()
    assert len(rows) == 1
    r = rows[0]
    assert (r["family"], r["text"], r["place"], r["engine"], r["earned"], r["asked"]) == \
           ("tick.weather", t, "study", "sensorium", True, False)


def test_decorator_passes_every_return_type_through(switches, room):
    switches(percept_ledger=True)

    @S._pl_returns("look.answer", asked=True)
    def f(x):
        return x

    d = {"a": 1}
    assert f(d) is d and f(None) is None and f("") == ""
    s = "You look at the window."
    assert f(s) is s
    rows = _rows()
    assert [(r["family"], r["asked"]) for r in rows] == [("look.answer", True)]
    assert f.__name__ == "f"


def test_decorator_callable_flags_and_exceptions_propagate(switches, room):
    switches(percept_ledger=True)

    @S._pl_returns("move.answer", asked=lambda a, k: not k.get("system"))
    def mv(dest, *, system=False):
        if dest == "boom":
            raise ValueError("x")
        return "You walk to the " + dest + "."

    mv("garden")
    mv("study", system=True)
    with pytest.raises(ValueError):
        mv("boom")
    assert [r["asked"] for r in _rows()] == [True, False]


def test_renderers_are_wrapped_and_keep_their_names():
    for name in ("look", "act", "move", "world_calls", "world_steer", "comfort_call", "gate_glimpse_line",
                 "standpoint_move", "human_present", "_woodpile_phrase", "_warmth_phrase", "_study_state_phrase"):
        fn = getattr(S, name)
        assert fn.__name__ == name and hasattr(fn, "__wrapped__"), name
    assert len(S._TICK_FAMILIES) == 7


def test_woodpile_phrase_identical_off_and_noted_on(switches, room):
    room["woodpile"] = 1
    want = " The woodpile by the door is running low — 1 load left."
    assert S._woodpile_phrase() == want == S._woodpile_phrase.__wrapped__()
    switches(percept_ledger=True)
    assert S._woodpile_phrase() == want
    r = _rows()
    assert len(r) == 1 and r[0]["family"] == "scene.woodpile" and r[0]["earned"] is False   # study: the pile is by the door
    room["location"] = "garden"
    S._woodpile_phrase()
    assert _rows()[0]["earned"] is True


# ── M16 earned_only ──────────────────────────────────────────────────────────────────────────────────────────────
def test_earned_scene_parts(switches, room):
    w, m = ", clear beyond the window", " (Your piece on 'X' is not on the shelf where you left it — you would have to look for it.)"
    assert S._earned_scene_parts(w, m) == (w, m)                 # off
    room["study"]["curtains_open"] = False
    assert S._earned_scene_parts(w, m) == (w, m)                 # off, curtains drawn: still today's line
    switches(earned_only=True)
    assert S._earned_scene_parts(w, m) == ("", "")               # on, curtains drawn
    room["study"]["curtains_open"] = True
    assert S._earned_scene_parts(w, m) == (w, "")                # on, curtains open: weather seen, note held
    room["study"] = {}                                           # study state never initialised: do not guess
    assert S._earned_scene_parts(w, m) == (w, "")


def test_view_and_arrival_held(switches, room):
    room["study"]["curtains_open"] = False
    assert not S._view_held("study") and not S._arrival_held("garden") and not S._arrival_held("outdoors")
    switches(earned_only=True)
    assert S._view_held("study") and not S._view_held("garden")
    assert S._arrival_held("garden") and S._arrival_held("shore") and S._arrival_held("outdoors")
    room["location"] = "garden"
    assert not S._arrival_held("garden") and S._arrival_held("shore") and not S._arrival_held("outdoors")


def _arrival_env(monkeypatch, milestone="the sunflowers have opened at last", season="summer", phase="day"):
    from core import care_package
    monkeypatch.setattr(care_package, "arrival_line", lambda: "")
    monkeypatch.setattr(S, "_garden_milestone", lambda: milestone)
    monkeypatch.setattr(S, "_season", lambda: season)
    monkeypatch.setattr(S, "_daylight", lambda: phase)


def test_world_arrival_garden_milestone(switches, room, monkeypatch):
    _arrival_env(monkeypatch)
    room["_prev_weather"] = "clear"
    assert S._world_arrival(0) == "the sunflowers have opened at last"       # off: reaches him in the study, as today
    assert room["milestones"]["garden_last"] == "the sunflowers have opened at last"
    room["milestones"].clear()
    switches(earned_only=True)
    assert S._world_arrival(0) is None                                        # on, indoors: held
    assert "garden_last" not in room["milestones"]                            # and not marked as said
    room["location"] = "garden"
    assert S._world_arrival(0) == "the sunflowers have opened at last"       # lands once he is there
    assert S._world_arrival(0) is None                                        # once


def test_world_arrival_frost(switches, room, monkeypatch):
    _arrival_env(monkeypatch, milestone="", season="winter", phase="night")
    off = S._world_arrival(0)
    assert off and off.startswith("a hard frost is settling in tonight")
    room["milestones"].clear()
    switches(earned_only=True)
    assert S._world_arrival(0) is None and not room["milestones"]
    room["location"] = "shore"
    assert S._world_arrival(0) == off


def test_world_arrival_storm_washup(switches, room, monkeypatch):
    _arrival_env(monkeypatch, milestone="")
    from core import world_substrate
    monkeypatch.setattr(world_substrate, "spawn_from_mention", lambda *a, **k: [])
    line = "the storm has blown itself out — down on the shore the sea will have thrown things up the strand"
    room["_prev_weather"] = "thunderstorm"
    assert S._world_arrival(0) == line                                        # off
    switches(earned_only=True)
    room["_prev_weather"] = "thunderstorm"
    room["shore"] = S._fresh_shore()
    assert S._world_arrival(0) is None                                        # on, in the study: held
    assert room["shore"]["washed_up"]                                         # the world still changed; it waits on the shore
    room["_prev_weather"] = "thunderstorm"
    room["location"] = "shore"
    assert S._world_arrival(0) == line


def test_world_calls(switches, room, monkeypatch):
    monkeypatch.setattr(S, "_daylight", lambda: "day")
    monkeypatch.setattr(S, "_season", lambda: "winter")
    monkeypatch.setattr(S, "_garden_milestone", lambda: "")
    room["weather"] = "thunderstorm"
    storm = "the storm is loose over the bay — you can feel it through the glass; you could go out into it"
    assert S.world_calls() == storm                                           # off
    room.pop("_call_moment"); room.pop("_call_ts")
    switches(earned_only=True)
    assert S.world_calls() == ""                                              # on: outdoor state not told indoors
    assert "_call_moment" not in room                                         # the rate limiter was not spent
    room["woodpile"] = 1                                                      # the pile by the door still speaks
    assert S.world_calls().startswith("the woodpile by the door is down to its last log or two")
    room["woodpile"] = 9
    room["weather"] = "overcast"
    monkeypatch.setattr(S, "_garden_milestone", lambda: "the mint has come on lush and full in the bed, ready to cut")
    assert S.world_calls() == ""                                              # garden milestone held
    switches(earned_only=False)
    room.pop("_call_moment", None); room.pop("_call_ts", None)
    assert S.world_calls() == "the mint has come on lush and full in the bed, ready to cut — you could go out and see"


# ── scene_line: off path byte-identical; peek; on path ───────────────────────────────────────────────────────────
@pytest.fixture
def scene(room, monkeypatch):
    """scene_line with every neighbour stubbed: fixed returns, and a count of the consume-once calls."""
    from core import locomotion, care_package, image_engine, night_wake, wrist_device, thermal, cat, world_detail
    from core import reading, study
    calls = {"transit": 0, "parcel": 0, "picture": 0, "wrist": 0, "extra": 0, "distant": 0}

    def _c(k, v):
        def f(*a, **kw):
            calls[k] += 1
            return v
        return f
    monkeypatch.setattr(S, "_sync_presence_with_companion", lambda: None)
    monkeypatch.setattr(S, "_was_present", False)
    monkeypatch.setattr(S, "_daylight", lambda: "day")
    monkeypatch.setattr(S, "_season", lambda: "summer")
    monkeypatch.setattr(S, "_study_depth_clauses", lambda fire: ("", ""))
    monkeypatch.setattr(locomotion, "pending_line", _c("transit", "You come in from the garden."))
    monkeypatch.setattr(care_package, "scene_clause", _c("parcel", "A parcel sits tied on the desk."))
    monkeypatch.setattr(image_engine, "scene_clause", _c("picture", "A picture lies on the desk."))
    monkeypatch.setattr(night_wake, "scene_lead", lambda: "")
    monkeypatch.setattr(wrist_device, "scene_clause", _c("wrist", "The band sits on your wrist."))
    monkeypatch.setattr(thermal, "DELIVER", True)
    monkeypatch.setattr(cat, "presence_line", lambda loc: "The cat sleeps by the hearth.")
    monkeypatch.setattr(cat, "distant_line", _c("distant", "Out in the garden another cat crosses the wall."))
    monkeypatch.setattr(world_detail, "scene_extra", _c("extra", "The coats hang on the door."))
    monkeypatch.setattr(reading, "current_book", lambda: "b")
    monkeypatch.setattr(reading, "display_title", lambda b: "Walden")
    monkeypatch.setattr(study, "shelf", lambda: [1, 2, 3])
    monkeypatch.setattr(study, "misplaced_title", lambda: "Tides")
    return calls


_LEGACY = ("You come in from the garden. Where you are: your study, a summer day, clear beyond the window, "
           "the fire burning warm in the grate, its light moving on the walls. 'Walden' lies open on the desk; your shelf "
           "holds 3 of your own written works and the library beyond it. (Your piece on 'Tides' is not on the shelf "
           "where you left it — you would have to look for it.) The curtains drawn. A parcel sits tied on the desk. "
           "A picture lies on the desk. The band sits on your wrist. The cat sleeps by the hearth. "
           "Out in the garden another cat crosses the wall. The coats hang on the door.")


def test_scene_line_off_is_legacy(switches, room, scene):
    room["study"]["curtains_open"] = False
    assert S.scene_line() == _LEGACY
    assert S.scene_line(presence=False) == _LEGACY
    switches(percept_ledger=True)
    assert S.scene_line() == _LEGACY                               # the ledger records and changes nothing
    fams = [r["family"] for r in _rows()]
    for want in ("scene.study.state", "scene.study.misplaced_title", "scene.study.base", "scene.study.parcel",
                 "scene.study.picture", "scene.transit", "scene.wrist", "scene.cat", "scene.cat_distant", "scene.extra"):
        assert want in fams, want


def test_scene_line_peek_spends_nothing(switches, room, scene):
    room["study"]["curtains_open"] = False
    out = S.scene_line(peek=True)
    assert scene["transit"] == scene["parcel"] == scene["picture"] == scene["wrist"] == scene["extra"] == 0
    assert out == ("Where you are: your study, a summer day, clear beyond the window, "
                   "the fire burning warm in the grate, its light moving on the walls. 'Walden' lies open on the desk; "
                   "your shelf holds 3 of your own written works and the library beyond it. (Your piece on 'Tides' is "
                   "not on the shelf where you left it — you would have to look for it.) The curtains drawn. "
                   "The cat sleeps by the hearth. Out in the garden another cat crosses the wall.")
    S.scene_line()
    assert scene["transit"] == scene["parcel"] == scene["extra"] == 1


def test_scene_line_earned_only_on(switches, room, scene):
    room["study"]["curtains_open"] = False
    switches(earned_only=True)
    out = S.scene_line()
    assert "beyond the window" not in out and "Tides" not in out and "another cat" not in out
    assert scene["distant"] == 0
    assert out.startswith("You come in from the garden. Where you are: your study, a summer day, the fire burning warm")
    room["study"]["curtains_open"] = True
    out2 = S.scene_line()
    assert "clear beyond the window" in out2 and "another cat" in out2 and "Tides" not in out2


# ── C-101: the letter label ──────────────────────────────────────────────────────────────────────────────────────
def test_peer_letter_text(switches, room):
    t = "Dear friend,\n\nThe finches have changed again."
    assert S._peer_letter_text("Darwin", t) is t                   # off: the same object
    switches(label_seed=True)
    out = S._peer_letter_text("Darwin", t)
    assert out == "(Darwin told me, through a model that was not recorded; may be wrong) " + t            # whole letter, labelled from the provenance table


def test_fetch_act_letter_line(switches, room, monkeypatch):
    room["location"] = "garden"
    room["garden"] = {"bed": {}}
    monkeypatch.setattr(S, "fetch_letter", lambda: {"sender": "Darwin", "text": "The finches."})
    legacy = ("You walk to the gate, put the flag down, and take out the letter. It is from Darwin. "
              "You open it and read it standing there in the garden:\n\nThe finches.")
    assert S._garden_act("fetch") == legacy
    switches(label_seed=True)
    assert S._garden_act("fetch") == legacy.replace("\n\nThe finches.", "\n\n(Darwin told me, through a model that was not recorded; may be wrong) The finches.")


# ── the four sense modules ───────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("modname", ["soundscape", "thermal", "light", "smell"])
def test_sense_pl(switches, modname):
    import importlib
    m = importlib.import_module("core." + modname)
    m.take_percept_fids()
    t = "A line."
    assert m._pl(modname, t, fid="f1", place="study") is t and m._pl(modname, None) is None
    assert m.take_percept_fids() == [] and _rows() == []           # off: nothing held, nothing recorded
    switches(percept_ledger=True)
    assert m._pl(modname, t, fid="f1", place="study") is t
    assert m._pl(modname, t, place="study") is t                   # no fragment id: a row, no fid
    rows = _rows()
    assert len(rows) == 2 and rows[0]["engine"] == "core." + modname and rows[0]["place"] == "study"
    assert m.take_percept_fids() == ["f1"] and m.take_percept_fids() == []


def test_sound_ambience_identical(switches, monkeypatch):
    from core import soundscape as snd
    monkeypatch.setattr(snd, "_read_json", lambda name: {"location": "shore"})
    monkeypatch.setattr(snd, "shore_ambience", lambda: "The surf comes in long and slow.")
    assert snd.ambience() == "The surf comes in long and slow."
    switches(percept_ledger=True)
    assert snd.ambience() == "The surf comes in long and slow."
    r = _rows()
    assert len(r) == 1 and (r[0]["family"], r[0]["place"]) == ("sound.ambience", "shore")
    monkeypatch.setattr(snd, "shore_ambience", lambda: None)
    assert snd.ambience() is None and _rows() == []
