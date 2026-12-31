"""Factory flow lane 1E (hands): M5 deed_once / deed_told, M3 deed_record pieces, M14 parcel note, C-055, C-070.

Every store is a temp path or a fake. Nothing under data/ is opened for writing and no model is called. The heavy
world modules (sensorium, the memory store, the cat's own state) are replaced by fakes, so the tests exercise the
helper logic of this lane and the dispatcher's loop only.
"""
import json
import sys
import types

import pytest

from core import flow_switch


@pytest.fixture
def switches(tmp_path, monkeypatch):
    """Returns set(**names) that writes the temp switch file. Starts with everything off."""
    import os
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    f = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", f)
    flow_switch._reset_cache()

    def _set(**names):
        f.write_text(json.dumps(names), encoding="utf-8")
        flow_switch._reset_cache()

    yield _set
    flow_switch._reset_cache()


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    from core import percept_ledger
    monkeypatch.setattr(percept_ledger, "_LEDGER_F", tmp_path / "percepts.jsonl")
    percept_ledger._buf.clear()
    yield percept_ledger
    percept_ledger._buf.clear()


@pytest.fixture
def intents(tmp_path, monkeypatch):
    from core import intentions
    monkeypatch.setattr(intentions, "_DATA", tmp_path)
    monkeypatch.setattr(intentions, "_F", tmp_path / "intentions.json")
    monkeypatch.setattr(intentions, "_LOG", tmp_path / "intentions_log.jsonl")
    return intentions


def _log_events(intentions):
    p = intentions._LOG
    return [json.loads(l)["event"] for l in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


# ------------------------------------------------------------------------------------------------ intentions

def test_cap_drop_is_silent_when_off(switches, intents):
    for i in range(14):
        intents.stage("fam%d" % i, "thing", "a thought", "busy:lamp")
    assert len(intents._load()["open"]) == 12
    assert "cap_dropped" not in _log_events(intents)
    assert _log_events(intents).count("staged") == 14


def test_cap_drop_is_logged_when_on(switches, intents):
    switches(deed_record=True)
    for i in range(14):
        intents.stage("fam%d" % i, "thing", "a thought", "busy:lamp")
    d = intents._load()
    assert len(d["open"]) == 12 and d["open"][0]["family"] == "fam2"      # the ledger itself is unchanged
    rows = [json.loads(l) for l in intents._LOG.read_text(encoding="utf-8").splitlines()]
    dropped = [r for r in rows if r["event"] == "cap_dropped"]
    assert [r["family"] for r in dropped] == ["fam0", "fam1"]
    assert dropped[0]["reason"] == "busy:lamp"


def test_resolve_from_latch(switches, intents):
    intents.stage("cat", "the cat", "I will feed the cat", "busy:lamp")
    assert intents.resolve_from_latch("cat") is False                      # off: a latch never resolves, as today
    assert len(intents._load()["open"]) == 1
    switches(deed_once=True)
    assert intents.resolve_from_latch("cat") is True
    assert intents._load()["open"] == []


# ------------------------------------------------------------------------------------------------ dispatch

class _Sens:
    def __init__(self):
        self.state = {"location": "study"}


@pytest.fixture
def disp(monkeypatch, intents):
    """core.dispatch with a fake grammar, two world hands, one look hand and a hand that declines."""
    from core import dispatch, hands, literal_will, night
    calls = []

    def _hand(name, answer):
        def fn(t, i):
            calls.append(name)
            return answer
        return fn

    table = {
        "grate": dispatch.Hand("grate", _hand("grate", "You rake the ash from the grate.")),
        "lamp": dispatch.Hand("lamp", _hand("lamp", "The lamp takes; the room warms.")),
        "look": dispatch.Hand("look", _hand("look", "The sea is flat and grey."), world=False),
        "tea": dispatch.Hand("tea", _hand("tea", None)),
    }
    monkeypatch.setattr(dispatch, "_BY_FAMILY", table)
    monkeypatch.setattr(dispatch, "_sens", lambda: _Sens())
    monkeypatch.setattr(dispatch, "DISPATCH_LIVE", True)
    monkeypatch.setattr(night, "asleep", lambda: False)
    monkeypatch.setattr(dispatch._actions, "claimed_by", lambda cands: {})
    for name in ("core.procedures", "core.wrist_interview", "core.wrist_device"):
        fake = types.ModuleType(name)
        fake.observe_hand = lambda *a, **k: None
        fake.note_thought = lambda *a, **k: None
        fake._tick_error = lambda *a, **k: None
        monkeypatch.setitem(sys.modules, name, fake)
        import core
        monkeypatch.setattr(core, name.split(".")[1], fake, raising=False)
    readings = []
    monkeypatch.setattr(literal_will, "classify", lambda *a, **k: list(readings))
    dispatch._NO_HAND["cycle"], dispatch._NO_HAND["rows"] = "", []
    return types.SimpleNamespace(m=dispatch, hands=hands, calls=calls, readings=readings)


_THOUGHT = "I will light the lamp and then clear the grate of its ash."


def _two_world(disp):
    # table order: grate before lamp; his sentence: lamp before grate
    disp.readings[:] = [
        {"family": "grate", "verdict": "DEED", "object": "grate", "clause": _THOUGHT},
        {"family": "lamp", "verdict": "DEED", "object": "lamp", "clause": _THOUGHT},
    ]


def test_dispatch_off_is_table_order_and_silent(switches, disp, intents):
    _two_world(disp)
    out = disp.m.dispatch(_THOUGHT, "", "", "", "c1")
    assert out == [("grate", "You rake the ash from the grate.")]          # table order wins, nothing told
    assert disp.calls == ["grate"]
    assert [r["decision"] for r in disp.hands._decided["rows"]] == ["FIRE", "STAGE-busy:grate"]
    assert intents._load()["open"][0]["family"] == "lamp"


def test_deed_once_orders_by_his_sentence(switches, disp, intents):
    switches(deed_once=True)
    _two_world(disp)
    out = disp.m.dispatch(_THOUGHT, "", "", "", "c2")
    assert out == [("lamp", "The lamp takes; the room warms.")]            # the deed he said first is the deed done
    assert disp.calls == ["lamp"]
    assert intents._load()["open"][0]["family"] == "grate"


def test_deed_told_busy_line(switches, disp, intents):
    switches(deed_told=True)
    _two_world(disp)
    out = disp.m.dispatch(_THOUGHT, "", "", "", "c3")
    assert out[0] == ("grate", "You rake the ash from the grate.")
    assert out[1] == ("intention", "I meant to light the lamp; my hands were busy with the grate.")
    assert len(out) == 2 and len(intents._load()["open"]) == 1             # still staged exactly as before


def test_declined_is_silent_off_and_told_on(switches, disp):
    disp.readings[:] = [{"family": "tea", "verdict": "DEED", "object": "tea", "clause": "I will make the tea."}]
    assert disp.m.dispatch("I will make the tea.", "", "", "", "c4") == []
    assert disp.hands._decided["rows"][-1]["decision"] == "hand-declined"
    switches(deed_told=True)
    # J-6196 (ruled 12-15, option B): a hand that did not take the words as its deed stays silent
    assert disp.m.dispatch("I will make the tea.", "", "", "", "c4b") == []

    def _world_says_no(t, i):
        disp.hands.world_refused("no-tea")
        return None

    disp.m._BY_FAMILY["tea"] = disp.m.Hand("tea", _world_says_no)
    out = disp.m.dispatch("I will make the tea.", "", "", "", "c5")
    assert out == [("intention", "I could not make the tea here.")]        # parsed, and the world refused it
    assert disp.hands._decided["rows"][-1]["decision"] == "hand-declined"  # the trace row is the same


def test_told_lines_are_whole_and_first_person(switches, disp):
    switches(deed_told=True)
    long_deed = "set the " + "very " * 60 + "old kettle on the hob"
    line = disp.m._told_declined(long_deed, "kettle", "tea", "returned-none")
    assert line == f"I could not {long_deed} here." and "you" not in line.lower().split()
    assert disp.m._told_declined("go to the garden", "garden", "move", "already-there") == ""
    assert disp.m._told_busy("I light the lamp", "lamp", "lamp", "tea_kettle") == \
        "I meant to light the lamp; my hands were busy with the tea kettle."


def test_one_look_when_route_act_already_looked(switches, disp):
    disp.readings[:] = [{"family": "look", "verdict": "DEED", "object": "sea", "clause": "I look at the sea."}]
    # off: `already` changes nothing
    assert disp.m.dispatch("I look at the sea.", "", "", "", "c6", already={"observe"}) == [("look", "The sea is flat and grey.")]
    switches(deed_once=True)
    assert disp.m.dispatch("I look at the sea.", "", "", "", "c7", already={"observe"}) == []
    assert disp.hands._decided["rows"][-1]["decision"] == "DROP-already-looked"
    assert disp.m.dispatch("I look at the sea.", "", "", "", "c8") == [("look", "The sea is flat and grey.")]


def test_deed_note_reaches_the_ledger_only_when_on(switches, disp, ledger):
    _two_world(disp)
    disp.m.dispatch(_THOUGHT, "", "", "", "c9")
    assert list(ledger._buf) == []
    switches(deed_record=True, percept_ledger=True)
    disp.m.dispatch(_THOUGHT, "", "", "", "c10")
    rows = ledger.drain()
    assert len(rows) == 1
    r = rows[0]
    assert (r["family"], r["asked"], r["place"]) == ("hand:grate", True, "study")
    assert r["text"] == "You rake the ash from the grate." and r["engine"] == "deed:clear the grate of its ash"
    disp.m._note_deed("cat", "feed her", "She eats.", "study")              # the cat hand notes itself
    assert ledger.drain() == []


def test_no_hand_deed_is_staged_after_the_latches(switches, disp, intents):
    disp.readings[:] = [{"family": "letter", "verdict": "DEED", "object": "letter", "clause": "I will write a letter to Maren."}]
    disp.m.dispatch("I will write a letter to Maren.", "", "", "", "c11")
    assert disp.m._NO_HAND["rows"] == [] and disp.m.stage_unhanded(set(), "c11") == []     # off: nothing kept
    switches(deed_once=True)
    disp.m.dispatch("I will write a letter to Maren.", "", "", "", "c12")
    assert disp.m.stage_unhanded({"letter"}, "c12") == []                  # a latch wrote it: nothing staged
    assert intents._load()["open"] == []
    disp.m.dispatch("I will write a letter to Maren.", "", "", "", "c13")
    assert disp.m.stage_unhanded(set(), "c13") == ["letter"]
    row = intents._load()["open"][0]
    assert row["family"] == "letter" and row["deed"] == "write a letter to Maren"


# ------------------------------------------------------------------------------------------------ cat

@pytest.fixture
def cat(monkeypatch, intents):
    from core import cat as _cat
    n = {"calls": 0}

    def _impl(thought, intention="", his_location=""):
        n["calls"] += 1
        return "She eats, then winds against your legs."

    monkeypatch.setattr(_cat, "_react_impl", _impl)
    monkeypatch.setattr(_cat, "state", {"name": "Smoke-Root"})
    monkeypatch.setattr(_cat, "_react_seen", {"key": None, "ts": 0.0})
    return types.SimpleNamespace(m=_cat, n=n)


def test_cat_react_off_handles_every_call(switches, cat, ledger):
    a = cat.m.react("I will feed the cat.", "feed her", "study")
    b = cat.m.react("I will feed the cat.", "feed her", "study")
    assert a == b == "She eats, then winds against your legs." and cat.n["calls"] == 2
    assert list(ledger._buf) == []


def test_cat_react_once_per_thought(switches, cat):
    switches(deed_once=True)
    assert cat.m.react("I will feed the cat.", "feed her", "study") == "She eats, then winds against your legs."
    assert cat.m.react("I will feed the cat.", "feed her", "study") is None    # same act: not handled twice
    assert cat.n["calls"] == 1
    assert cat.m.react("I stroke the cat.", "", "study")                       # a different thought is a new act
    assert cat.n["calls"] == 2


def test_cat_repeat_window(cat):
    assert cat.m._react_repeat("t", "i", "study", now=100.0) is False
    assert cat.m._react_repeat("t", "i", "garden", now=101.0) is True
    assert cat.m._react_repeat("t", "i", "study", now=100.0 + cat.m.REACT_ONCE_WINDOW_S + 1) is False


def test_cat_answer_noted_and_intention_resolved(switches, cat, ledger, intents):
    intents.stage("cat", "the cat", "I will feed the cat", "busy:lamp")
    switches(deed_once=True, deed_record=True, percept_ledger=True)
    cat.m.react("The fire is low. I will feed Smoke-Root now. Then I will read.", "", "study")
    rows = ledger.drain()
    assert len(rows) == 1 and rows[0]["family"] == "hand:cat" and rows[0]["asked"] is True
    assert rows[0]["engine"] == "deed:I will feed Smoke-Root now."
    assert rows[0]["text"] == "She eats, then winds against your legs."
    assert intents._load()["open"] == []


# ------------------------------------------------------------------------------------------------ keepsakes

@pytest.fixture
def keeps(monkeypatch):
    from core import keepsakes
    import core
    fake = types.ModuleType("core.sensorium")
    fake.state = {"location": "shore", "weather": "clear"}
    fake._season = lambda: "winter"
    monkeypatch.setitem(sys.modules, "core.sensorium", fake)
    monkeypatch.setattr(core, "sensorium", fake, raising=False)
    seen = []

    def _keep(item, location, weather="", season="", object_id_hint="", trigger="kept", given_by="", **kw):
        seen.append({"item": item, "location": location, **kw})
        return f"You carry the {item} home and set it on the mantel above the fire."

    monkeypatch.setattr(keepsakes, "keep", _keep)
    return types.SimpleNamespace(m=keepsakes, seen=seen)


def test_item_name_cut_only_when_whole_text_off(switches):
    from core import keepsakes
    name = "a  long grey stone " + "with a white band " * 5 + "and a hole."
    joined = " ".join(name.split())
    assert keepsakes._item_name(name) == joined[:60].strip(" .,")          # today's cut, byte for byte
    switches(whole_text=True)
    assert keepsakes._item_name(name) == joined.strip(" .,")


def test_keep_act_off_passes_no_deed(switches, keeps, ledger):
    from core import hands
    hands._decided["rows"] = []
    line = keeps.m.keep_act("The tide is out. I will pocket the grey stone. It is cold.")
    assert line.startswith("You carry the grey stone")
    assert keeps.seen == [{"item": "grey stone", "location": "shore"}]     # no deed keyword, as today
    assert hands._decided["rows"] == [] and list(ledger._buf) == []


def test_keep_act_on_records_the_deed(switches, keeps, ledger):
    from core import hands
    hands._decided["rows"] = []
    switches(deed_record=True, percept_ledger=True)
    line = keeps.m.keep_act("The tide is out. I will pocket the grey stone. It is cold.")
    assert keeps.seen[0]["deed"] == "I will pocket the grey stone."
    assert hands._decided["rows"] == [{"family": "keepsake", "decision": "FIRE", "object": "grey stone"}]
    rows = ledger.drain()
    assert len(rows) == 1 and rows[0]["family"] == "hand:keepsake" and rows[0]["asked"] is True
    assert rows[0]["text"] == line and rows[0]["place"] == "shore"
    assert rows[0]["engine"] == "deed:I will pocket the grey stone."


# ------------------------------------------------------------------------------------------------ parcel

@pytest.fixture
def parcel(tmp_path, monkeypatch):
    from core import care_package
    stored = []
    fake = types.ModuleType("core.memory.store")

    def _store(text, **kw):
        stored.append(text)
        return "fid-1"

    fake.store_founder_utterance = _store
    monkeypatch.setitem(sys.modules, "core.memory.store", fake)
    monkeypatch.setattr(care_package, "_LOG", tmp_path / "care_package_log.jsonl")
    monkeypatch.setattr(care_package.profile, "guard_path", lambda p: p)
    return types.SimpleNamespace(m=care_package, stored=stored)


def test_parcel_note_not_stored_when_off(switches, parcel):
    assert parcel.m._keep_note_as_travis_words("I left this for you.") is None
    assert parcel.stored == [] and not parcel.m._LOG.exists()


def test_parcel_note_stored_whole_through_the_canon_path(switches, parcel):
    switches(canon_whole=True)
    note = "I left this for you. " + "To order more, leave a note in the box at the gate. " * 30
    assert parcel.m._keep_note_as_travis_words(note) == "fid-1"
    assert parcel.stored == [parcel.m.PARCEL_MARK + note.strip()]          # whole, marked as written ahead
    assert json.loads(parcel.m._LOG.read_text(encoding="utf-8").splitlines()[0])["event"] == "note_kept"
    assert parcel.m._keep_note_as_travis_words("   ") is None
