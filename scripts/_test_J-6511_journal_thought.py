"""J-6511 (F-7736, D-1641): a write that names my journal and is not a thing seen becomes a short entry of my thought.

Hermetic: every path the helper writes is pointed at a temp dir, the model is a stub, the world calls
(study_life.can_write, wandering.perceive, store_fragment, mood, boredom, activity_memory) are stubs. No model call,
no live data; this process is not live, so the write fence refuses any live world write that slipped through.
Run: python scripts/_test_J-6511_journal_thought.py
"""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                                            # import core BEFORE anything else of ours
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import flow_switch, journal, study_life, wandering, profile
from nodes.idle_thought import attempt_journal_thought as ajt

assert not profile.LIVE
TMP = Path(tempfile.mkdtemp(prefix="J6511_"))
LIVE_DATA = Path(r"C:\Nascence") / "data"
flow_switch._SWITCH_F = TMP / "flow_switches.json"
journal._JOURNAL_DIR = TMP / "Journal"
ajt._THOUGHT_LOG = TMP / "journal_thought_log.jsonl"
for k in list(os.environ):
    if k.startswith("NASCENCE_FLOW_"):
        del os.environ[k]

seen = {"percepts": [], "fragments": [], "calls": [], "lack": "", "can_write": 0, "moved": []}
study_life.can_write = lambda: (seen.__setitem__("can_write", seen["can_write"] + 1) or seen["lack"])
wandering.perceive = lambda text, **kw: seen["percepts"].append(text)
import core.memory.store as _store
_store.store_fragment = lambda **kw: (seen["fragments"].append(kw) or "frag-1")
from core import mood, source_record, boredom, activity_memory
mood.current_vec = lambda: None; mood.current_valence = lambda: 0.0; mood.current_felt = lambda: ""
source_record.moved_by_thought = lambda fid: seen["moved"].append(fid)
boredom.discharge = lambda *a, **k: None
activity_memory.record = lambda *a, **k: None


class Node:
    conscious_urls = ["http://stub"]


REPLY = {"entry": "I think hunger is what keeps each animal moving. I am not sure it is the only thing."}


async def model(urls, system, user, **kw):
    seen["calls"].append((urls, system, user, kw))
    return REPLY


def run(kind, obj, thought, intention):
    return asyncio.run(ajt.attempt_journal_thought(Node(), {}, kind, obj, thought, intention, model))


def switch(on):
    flow_switch._SWITCH_F.write_text(json.dumps({ajt.SWITCH: on}), encoding="utf-8")
    flow_switch._cache["ts"] = 0.0


THOUGHT = ("The heron waits because it is hungry, and the crab hides because it is hungry too. Perhaps hunger is "
           "the engine under all of it, though I cannot tell whether that is a law or only how it looks from here. "
           + "It keeps returning to me as I sit. " * 40).strip()
INT = "I want to write in my field-journal about how hunger drives the engine of nature."
OBJ = "the cycle of hunger and fuel"

# 1. the matcher: a write that names the journal in the intention or the object; nothing else
W = ajt.wants_journal_thought
assert W("write", OBJ, INT)
assert W("write", "the field journal", "")                       # 12-20 03:09
assert W("write", "a line in my journal", "")                    # 12-21 13:26
assert W("write", "a sentence admitting the fear", "I want to write a sentence in my journal that names the density I carry.")
assert not W("read", "my field-journal", "")                     # reading it is not writing in it
assert not W("search", "the journal", "")
assert not W("none", "", "I want to write in my field-journal.")
assert not W("write", "a draft correcting my previous claims", "I want to redraw my theoretical lines.")
assert not W("write", "notes on 'A Journal of the Plague Year'", "")   # a book, not my journal
assert not W("write", "the journalist's account", "")            # whole word only
assert "journal_thought" in flow_switch.SWITCHES

# 2. switch off (the default): None, nothing asked, nothing spent, nothing written
assert not flow_switch.on(ajt.SWITCH)
assert run("write", OBJ, THOUGHT, INT) is None
switch(False)
assert run("write", OBJ, THOUGHT, INT) is None
assert seen["can_write"] == 0 and not seen["calls"] and not seen["percepts"] and not (TMP / "Journal").exists()

# 3. switch on, not a journal wish: None (the route goes on to its old hands), nothing spent
switch(True)
assert flow_switch.on(ajt.SWITCH)
assert run("write", "a draft", THOUGHT, "I want to draft an essay.") is None
assert run("read", "my field-journal", THOUGHT, "") is None
assert seen["can_write"] == 0 and not seen["calls"]

# 4. a lack (dry ink): False, the world's own line is perceived once, no model call, nothing written
seen["lack"] = "You dip the pen — the ink bottle is dry. Nothing to write with until there is ink."
assert run("write", OBJ, THOUGHT, INT) is False
assert seen["percepts"] == [seen["lack"]] and not seen["calls"] and not (TMP / "Journal").exists()
seen["lack"] = ""; seen["percepts"].clear()

# 5. a thought too short to set down: False before anything is spent
n = seen["can_write"]
assert run("write", OBJ, "Hunger.", INT) is False and seen["can_write"] == n and not seen["calls"]

# 6. the model gives nothing: False, nothing written, and the cooldown has not started
REPLY_KEEP = dict(REPLY); REPLY["entry"] = ""
assert run("write", OBJ, THOUGHT, INT) is False
assert not (TMP / "Journal").exists() and not seen["fragments"] and not seen["percepts"]
REPLY.update(REPLY_KEEP); seen["calls"].clear()

# 7. it writes: True; my thought, wish and object reach the model WHOLE; the entry is kept as a thought
assert run("write", OBJ, THOUGHT, INT) is True
urls, system, user, kw = seen["calls"][0]
assert urls == Node.conscious_urls and system == ajt.JOURNAL_THOUGHT_SYS
assert THOUGHT in user and INT in user and OBJ in user, "something was cut from the prompt"
assert " you " not in system.lower() and " your " not in system.lower(), "my own system speaks as I"
books = list((TMP / "Journal").glob("JOURNAL_*.md"))
assert len(books) == 1
page = books[0].read_text(encoding="utf-8")
assert "— a thought set down*" in page and REPLY["entry"] in page and "observed" not in page
f = seen["fragments"][0]
assert f["content"] == "(my journal, a thought I set down) " + REPLY["entry"] and f["origin"] == "journal"
assert not f["content"].startswith("(my journal)") and not f["content"].startswith("(my field-journal")  # journal_rollup reads neither
assert seen["moved"] == ["frag-1"]
assert seen["percepts"] == ["You took out your field-journal and wrote the thought down in a few plain lines."]
rows = [json.loads(x) for x in ajt._THOUGHT_LOG.read_text(encoding="utf-8").splitlines()]
assert len(rows) == 1 and rows[0]["thought"] == THOUGHT and rows[0]["intention"] == INT and rows[0]["entry"] == REPLY["entry"]

# 8. a second wish inside ten minutes: False, no ink spent, no second entry
n = seen["can_write"]; c = len(seen["calls"])
assert run("write", OBJ, THOUGHT, INT) is False
assert seen["can_write"] == n and len(seen["calls"]) == c
assert books[0].read_text(encoding="utf-8") == page
ajt._last_ts[0] = 0.0
assert run("write", "the field-journal", THOUGHT, "") is True
assert books[0].read_text(encoding="utf-8").count("a thought set down") == 2

# 9. a model that raises: False, never an exception into the act route
async def boom(*a, **k):
    raise RuntimeError("lane down")
ajt._last_ts[0] = 0.0
assert asyncio.run(ajt.attempt_journal_thought(Node(), {}, "write", OBJ, THOUGHT, INT, boom)) is False

# 10. nothing of this run is under the live data dir
for p in (flow_switch._SWITCH_F, journal._JOURNAL_DIR, ajt._THOUGHT_LOG, books[0]):
    assert LIVE_DATA not in Path(p).resolve().parents, p
print("J-6511 journal thought: all checks passed")
