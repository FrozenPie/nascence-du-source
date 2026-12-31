"""J-6329: find/check/search/retrieve/get reach a look when the named thing is present. Temp log; no live writes."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import profile  # noqa: E402,F401  (imported first: the write fence stays on)
from core import flow_switch, look_find_verbs as m  # noqa: E402
from core import dispatch, hands, intentions, look_verb_shadow, procedures, sentence_reader_live  # noqa: E402
from nodes.idle_thought import seed_part_doing  # noqa: E402

hands._voted_no = lambda text, pos: False   # no reader child process in a test

tmp = Path(tempfile.mkdtemp())
m._LOG = tmp / "lfv.jsonl"
m.present_words = lambda here: ("oil can", "lamp", "shelf", "trap", "candle", here)
FAILS = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def thing(t, here="study"):
    return m.willed_thing(t, here, m.present_words(here))[0]


check("find present thing", thing("I will find the oil can.") == "oil can")
check("search shelf", thing("Let me search the shelf for it.") == "shelf")
check("retrieve", thing("I need to retrieve the lamp.") == "lamp")
check("no volition", thing("I check the lamp and it is dry.") == "")
check("figure of speech", thing("I want to find the quiet of the lamp.") == "")
check("preposition between", thing("There is a shift I must find before the candle burns low.") == "")
check("negated", thing("I will not search the shelf.") == "")
check("place as modifier", thing("I want to search my study notes on geology.") == "")
check("place itself", thing("I will search the wood for it.", "wood") == "wood")
check("get the place is gathering", thing("I will get wood.", "wood") == "")
check("absent thing", thing("I will find the kettle.") == "")

other = [("trap", "trap", {"clause": "I will check the trap."}, "x")]
flow_switch.on = lambda n: False
base = []
check("off: unchanged", m.add(base, "I will find the oil can.", "", "", "", "study") is base)
rows = [json.loads(x) for x in m._LOG.read_text(encoding="utf-8").splitlines()]
check("off: shadow row", len(rows) == 1 and rows[0]["thing"] == "oil can" and rows[0]["live"] is False)
flow_switch.on = lambda n: n == m.SWITCH
out = m.add([], "I will find the oil can.", "", "", "", "study")
check("on: one look candidate", len(out) == 1 and out[0][0] == "look" and out[0][2]["find_verb"] == "oil can")
check("another hand has the sentence", m.add(other, "I will check the trap.", "", "", "", "study") is other)
old = [("look", "shelf", {"clause": "I will check the shelf."}, "I will check the shelf.")]
out = m.add(old, "I will check the shelf.", "", "", "", "study")
check("on: declined look replaced, not doubled", len(out) == 1 and out[0][2].get("find_verb") == "shelf")

# J-6720: a study item's own word reaches look() unrewritten; the teapot is not the tin of tea
from core import provisions, sensorium, study_life  # noqa: E402
got_targets = []
_real_look, sensorium.look = sensorium.look, lambda t, raw="": got_targets.append(t) or ""
m.look("oil tin", "")
m.look("tin", "")
check("oil tin not rewritten; a bare tin still is", got_targets == ["oil tin", "dented tin"])
sensorium.look = _real_look
study_life._where = lambda: "study"
study_life._st = lambda: {"pot": None, "dirty_pot": False, "items": {}}
provisions.look_item = lambda t: "You look at the tin of tea." if "tea" in t else ""
check("teapot is the pot", study_life._look_inner("teapot").startswith("You look at the pot:"))
check("tin of tea still the tin", study_life._look_inner("tin of tea") == "You look at the tin of tea.")

# through dispatch itself, every writer stubbed: the marked candidate reaches the look, and only the look
class _Sens:
    state = {"location": "study"}


seen = []
dispatch._sens = lambda: _Sens()
dispatch.DISPATCH_LIVE = True
m.look = lambda t, raw: seen.append(t) or f"You look at the {t}."
seed_part_doing.note_words = lambda *a: None
intentions.drop = lambda *a: None
intentions.resolve = lambda *a: False   # resolve() re-saves data/intentions.json even when nothing matches
intentions.stage = lambda *a, **k: None
procedures.observe_hand = lambda *a: None
hands.fired = lambda *a: None
look_verb_shadow.note = lambda *a: False
sentence_reader_live.combine = lambda t, i, c, h, f, y="": (c, None)
got = dispatch.dispatch("I will find the oil can.", "", "", "", "test")
check("dispatch: one look, nothing else", seen == ["oil can"] and [f for f, _ in got] == ["look"])
print("FAILED " + str(FAILS) if FAILS else "all ok")
sys.exit(1 if FAILS else 0)
