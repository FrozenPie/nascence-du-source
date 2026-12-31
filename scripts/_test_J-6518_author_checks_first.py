"""J-6518 (F-7745): with switch `author_checks_first` on, `_author` tests its rest and the topic floor before
`core.study_life.can_write()` spends ink and paper; with it off the old order (spend first) is unchanged.

Hermetic: the real `can_write()` runs against a dict in memory (its `_where`, `_read_light_gate` and `_st` are stubs),
the switch file is in a temp dir, the model call raises if reached. No model call, no live data.
Run: python scripts/_test_J-6518_author_checks_first.py
"""
import asyncio, json, os, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                                            # import core BEFORE anything else of ours
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import flow_switch, study_life, wandering, profile
from nodes.idle_thought import attempt_author_ready as aar
import nodes.inner_monologue_node as imn

assert not profile.LIVE
assert str(Path(imn.__file__).resolve()).startswith(str(ROOT)), imn.__file__
TMP = Path(tempfile.mkdtemp(prefix="J6518_"))
flow_switch._SWITCH_F = TMP / "flow_switches.json"
for k in list(os.environ):
    if k.startswith("NASCENCE_FLOW_"):
        del os.environ[k]

ST = {"ink": 0.5, "paper": 10}
world = {"where": "study", "light_lack": "", "percepts": []}
study_life._where = lambda: world["where"]
study_life._read_light_gate = lambda: world["light_lack"]
study_life._st = lambda: ST
wandering.perceive = lambda text, **kw: world["percepts"].append(text)


async def no_model(*a, **k):
    raise AssertionError("a model call was reached; this test must never get that far")

from core import associative_recall as _ar, memory_edges as _me
_ar.recall_fragments = lambda *a, **k: []          # no recall, no embedding work, no store read
_me.log_co_recall = lambda *a, **k: None
imn.call_node_json = no_model
imn.call_node_prose = no_model


class Node:
    base_urls = ["http://stub"]
    conscious_urls = ["http://stub"]
    _last_author_ts = 0.0


def switch(on):
    if on is None:
        flow_switch._SWITCH_F.unlink(missing_ok=True)
    else:
        flow_switch._SWITCH_F.write_text(json.dumps({aar.SWITCH: on}), encoding="utf-8")
    flow_switch._cache["ts"] = 0.0


def author(node, topic):
    return asyncio.run(imn.InnerMonologueNode._author(node, {}, topic))


def reset(ink=0.5, paper=10):
    ST["ink"], ST["paper"] = ink, paper
    world["percepts"].clear()


def spent():
    return round(0.5 - ST["ink"], 4), 10 - ST["paper"]


TOPIC = "a comparison of the oyster's growth and the earth's"
assert aar.SWITCH in flow_switch.SWITCHES
assert imn.AUTHOR_COOLDOWN == 600.0

# 1. switch absent (default off): inside the rest, the old order still spends first. This is F-7745 as found.
switch(None); reset()
resting = Node(); resting._last_author_ts = time.time() - 60
assert author(resting, TOPIC) is False
assert spent() == (0.02, 1), spent()
assert aar.attempt_author_not_ready(resting, TOPIC, 600.0) is False

# 2. switch explicitly off: same.
switch(False); reset()
assert author(resting, TOPIC) is False
assert spent() == (0.02, 1), spent()

# 3. switch off, topic under the floor: the old order spends first.
reset()
assert author(Node(), "ab") is False
assert spent() == (0.02, 1), spent()

# 4. switch ON, inside the rest: nothing is spent, nothing is told to me.
switch(True); reset()
assert author(resting, TOPIC) is False
assert spent() == (0.0, 0), spent()
assert world["percepts"] == []
assert aar.attempt_author_not_ready(resting, TOPIC, 600.0) is True

# 5. switch ON, topic under the floor (empty, spaces, three letters): nothing is spent.
for t in ("", "   ", "abc", None):
    reset()
    assert author(Node(), t) is False
    assert spent() == (0.0, 0), (t, spent())

# 6. switch ON, rest over and a topic named: the pen is dipped as before. A lack is still told in the world's words.
reset(); world["light_lack"] = "It is too dark to read."
rested = Node(); rested._last_author_ts = time.time() - 601
assert aar.attempt_author_not_ready(rested, TOPIC, 600.0) is False
assert author(rested, TOPIC) is False
assert world["percepts"] == ["It is too dark to write."], world["percepts"]
assert spent() == (0.0, 0)
world["light_lack"] = ""

# 7. switch ON, dry ink, rest over: the dry-bottle line still reaches me (the gate itself is untouched).
reset(ink=0.01)
assert author(rested, TOPIC) is False
assert len(world["percepts"]) == 1 and "ink bottle is dry" in world["percepts"][0]

# 8. switch ON, rest over, ink and paper there: the spend happens (then the stub model stops the work, fail-closed False).
reset()
assert author(rested, TOPIC) is False        # no_model raises inside _author's own try, which returns False
assert spent() == (0.02, 1), spent()
assert rested._last_author_ts < time.time() - 600      # a work that was not filed does not start a rest

# 9. the env line turns it on too; the hot file set to false wins over it.
switch(None); os.environ["NASCENCE_FLOW_AUTHOR_CHECKS_FIRST"] = "1"; reset()
assert author(resting, TOPIC) is False and spent() == (0.0, 0)
switch(False); reset()
assert author(resting, TOPIC) is False and spent() == (0.02, 1)
del os.environ["NASCENCE_FLOW_AUTHOR_CHECKS_FIRST"]

# 10. the helper never raises: a node whose stamp is not a number falls back to the old order.
switch(True)
class Odd:
    _last_author_ts = "not a number"
assert aar.attempt_author_not_ready(Odd(), TOPIC, 600.0) is False

# 11. outside the study the gate spends nothing either way (unchanged world rule).
switch(False); reset(); world["where"] = "shore"
assert author(resting, TOPIC) is False and spent() == (0.0, 0)

print("J-6518 author_checks_first: all checks passed")
