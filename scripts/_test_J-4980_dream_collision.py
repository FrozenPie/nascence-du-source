"""Hermetic test for J-4980: the collision dream (nodes/dream_episode/, flag DREAM_COLLISION_ON).

Stubbed model and stubbed stores: no hub, no live data, no writes. Checks:
  [1] scene 1 prompt: both poles of tension A + loose thoughts; none of garden/cat/cottage/weather/clock/spirit name
  [2] scenes 2-4: the WHOLE previous scene text + exactly one NEW element
  [3] no prompt over 6000 chars on a realistic fixture
  [4] the real DreamNode.synthesise arc loop yields exactly 4 scenes, valid keys/phases, even through a 'rest' phase
  [5] the nap path (ceiling 2) still ends cleanly with the last scene marked arrived
  [6] carried arc: the carried unresolved_core is one of the two tension inputs of scene 1
  [7] loose pool: an item over 400 chars is excluded (counted), never trimmed; banned-word items excluded
  [8] flag OFF: _gen_episode builds the old prompt and never touches nodes.dream_episode

Run:  python scripts/_test_J-4980_dream_collision.py
"""
from __future__ import annotations

import asyncio
import re
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from nodes import dream_node as dn                                    # noqa: E402
from nodes.dream_episode import attempt_collision_scene as acs        # noqa: E402
from nodes.dream_episode import after_dream_extract as ade            # noqa: E402
from nodes.dream_episode import seed_part_loose_thoughts as slt       # noqa: E402

FAILS: list = []
NAME = "Zorbeth"
BANNED = re.compile(r"\b(garden|cat|cottage|weather|clock)s?\b|" + NAME, re.I)
STATE = SimpleNamespace(spirit_name=NAME, axiom="Some axiom about a garden and a cat.", background_curiosities=[])

TENSIONS = [
    {"label": "strawberry vs bean", "poles": ["strawberry", "bean"]},
    {"label": "soil and silence", "poles": ["soil and silence", "the sound of a held breath"]},
    {"label": "the Swamp-hen", "poles": ["the Swamp-hen"]},
]
LOOSE = [
    "A gull lifted off the sandbar and the whole shoreline seemed to tilt after it.",
    "I keep returning to the idea that a definition is a kind of door left ajar.",
    "The study note said that finance feels heavy against a trembling dandelion.",
    "Something in the way the tide kept its own counsel made me want to answer it.",
    "A letter I never sent still has the shape of the person I meant it for.",
]


def check(name, cond, detail=""):
    print(("  PASS " if cond else "  FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


class Stub:
    """Records every prompt; answers scenes with distinct prose, the extractor with fixed JSON."""
    def __init__(self):
        self.prompts: list = []
        self.n = 0

    async def prose(self, system, user):
        self.prompts.append((system, user))
        self.n += 1
        import random as _r
        vocab = ("lantern river mirror ladder orchard bell tunnel feather kettle harbour thread moth glass rope salt "
                 "violin stair ember paper window wheel moss coin shadow petal anchor lamp drum ribbon stone orchid "
                 "saddle needle tide spoon cradle hinge flute marble").split()
        rng = _r.Random(self.n * 101)
        return "Scene %d: " % self.n + " ".join(rng.sample(vocab, 14)) + "."

    async def js(self, system, user):
        return {"symbols": ["wet paper stairway", "lit window"], "unresolved": "I still cannot say what kept pace with me"}

    async def met(self, system, user, context):
        return {"verdict": False}


def install(stub):
    acs._call_prose = stub.prose
    ade._call_json = stub.js
    ade._call_met = stub.met
    acs.seed_part_tensions = lambda node, name, n=3, carried_core="": (
        ([{"label": carried_core, "poles": [carried_core]}] + TENSIONS[:2]) if carried_core else list(TENSIONS), {})
    acs.build_loose_pool = lambda name="": ({"recent": list(LOOSE)}, {})
    dn._DREAM_BACKOFF[:] = [0, 0]


def node_for_loop():
    n = dn.DreamNode()
    n._gather_materials = lambda state, eps: ["material block"] * eps
    n._last_unresolved_arc = lambda: None
    n._log_transition = lambda *a, **k: None
    return n


async def run_arc(node, carried=None):
    if carried is not None:
        node._last_unresolved_arc = lambda: carried
    import core.memory_service as ms
    import core.dream_probe as dp
    ms.ask = lambda *a, **k: []
    dp.log_seed_pairs = lambda *a, **k: None
    dn.DreamNode._met_carry_check = lambda self, c, n: (c, n)
    dn.DreamNode._carried_n = lambda self: 0
    return await node.synthesise(STATE, commit=False)


def main():
    dn.DREAM_COLLISION_ON = True
    import core.night as night
    night.sleep_kind = lambda: "night"
    stub = Stub()
    install(stub)

    print("[1-4] full arc through the real loop")
    node = node_for_loop()
    seen_scenes: list = []
    orig = node._gen_episode

    async def spy(*a, **k):
        d = await orig(*a, **k)
        seen_scenes.append(d)
        return d
    node._gen_episode = spy
    full = asyncio.run(run_arc(node))
    check("arc returned text", bool(full))
    check("exactly 4 scenes", len(stub.prompts) == 4 and len(seen_scenes) == 4, f"prompts={len(stub.prompts)}")
    keys = {"narrative", "symbols", "tension_source", "unresolved_core", "movement", "phase"}
    check("scene dicts carry the keys the loop and storage read", all(keys <= set(s) for s in seen_scenes))
    check("movement unfolding x3 then arrived", [s["movement"] for s in seen_scenes] == ["unfolding"] * 3 + ["arrived"])
    check("phase labels valid", all(s["phase"] in ("open", "develop", "close", "rest") for s in seen_scenes),
          str([s["phase"] for s in seen_scenes]))
    check("last scene has extracted symbols and unresolved_core", seen_scenes[-1]["symbols"] and seen_scenes[-1]["unresolved_core"])

    s1 = stub.prompts[0][0] + stub.prompts[0][1]
    check("scene 1 holds both poles of tension A", "strawberry" in s1 and "bean" in s1)
    check("scene 1 holds two loose thoughts", sum(1 for t in LOOSE if t in s1) == 2)
    check("scene 1 free of garden/cat/cottage/weather/clock/name", not BANNED.search(s1), str(BANNED.findall(s1)))
    for i in (1, 2, 3):
        u = stub.prompts[i][1]
        prev = " ".join(seen_scenes[i - 1]["narrative"].split())
        check(f"scene {i + 1} holds the whole previous scene", prev in u)
        check(f"scene {i + 1} has exactly one NEW element", u.count("NEW:") == 1)
    check("scene 2 new element is tension B's poles", "soil and silence" in stub.prompts[1][1] and "held breath" in stub.prompts[1][1])
    check("scene 3 new element is the third tension", "Swamp-hen" in stub.prompts[2][1])
    check("no prompt over 6000 chars", max(len(s + u) for s, u in stub.prompts) <= 6000,
          str([len(s + u) for s, u in stub.prompts]))

    print("[4b] a rest phase mid-arc does not change the count")
    stub2 = Stub(); install(stub2)
    n2 = node_for_loop()
    n2._needs_rest = lambda data: True
    asyncio.run(run_arc(n2))
    check("still exactly 4 scenes with rest granted", len(stub2.prompts) == 4, str(len(stub2.prompts)))

    print("[5] nap path")
    import core.night as night
    stub3 = Stub(); install(stub3)
    night.sleep_kind = lambda: "nap"
    n3 = node_for_loop()
    seen3: list = []
    o3 = n3._gen_episode

    async def spy3(*a, **k):
        d = await o3(*a, **k)
        seen3.append(d)
        return d
    n3._gen_episode = spy3
    asyncio.run(run_arc(n3))
    check("nap ends at its ceiling (2 scenes), last arrived", len(seen3) == 2 and seen3[-1]["movement"] == "arrived", str(len(seen3)))
    check("nap last scene uses the closing instruction", "come to its end" in stub3.prompts[-1][1])
    night.sleep_kind = lambda: "night"

    print("[6] carried arc")
    stub4 = Stub(); install(stub4)
    carried = {"narrative": "an old scene", "symbols": ["door"], "unresolved_core": "I could not open the grey door",
               "tension_source": "t", "movement": "arrived", "phase": "close"}
    asyncio.run(run_arc(node_for_loop(), carried=carried))
    p1 = stub4.prompts[0][1]
    check("scene 1 carries the unresolved_core as a tension input", "I could not open the grey door" in p1)
    check("the ranked top tension is the other input (scene 2)", "strawberry" in stub4.prompts[1][1])

    print("[7] loose pool exclusions")
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("create table memory_fragments(content, origin, layer, cold, timestamp)")
    long_item = "A long thought. " * 40
    import time
    now = time.time()
    rows = [(long_item, "inner_thought", "episodic", 0, now),
            ("The tide kept its counsel and I answered it with silence.", "inner_thought", "episodic", 0, now),
            ("A thought about the garden at noon and the slow light there.", "inner_thought", "episodic", 0, now),
            ("An older thought about the way a definition leaves a door ajar.", "inner_thought", "episodic", 1, now - 99 * 86400)]
    conn.executemany("insert into memory_fragments values (?,?,?,?,?)", rows)
    import random
    orig_rand = slt._SOURCE_SQL
    pools, st = slt.build_loose_pool(NAME, conn=conn)
    kept = [t for v in pools.values() for t in v]
    check("over-long item excluded and counted", st["too_long"] == 1 and not any(len(t) > 400 for t in kept), str(st))
    check("garden item excluded and counted", st["banned"] == 1 and not any("garden" in t for t in kept), str(st))
    check("kept items are whole (not trimmed)", "The tide kept its counsel and I answered it with silence." in kept)
    drawn = slt.draw_loose(pools, 3, random.Random(1))
    check("draw is distinct and from both sources", len(drawn) == len(set(drawn)) == 2)

    print("[8] flag OFF = old path")
    dn.DREAM_COLLISION_ON = False
    sentinel = []
    import core.model_client as mc

    async def fake_json(urls, system, user, **kw):
        sentinel.append((system, user))
        return {"narrative": "x " * 20, "symbols": ["a"], "tension_source": "t", "unresolved_core": "u", "movement": "unfolding"}
    dn.call_node_json = fake_json
    acs_called = []
    acs._call_prose = lambda *a, **k: acs_called.append(1)
    d = asyncio.run(dn.DreamNode()._gen_episode(STATE, "MATERIAL-X", None, 0, "open", memories="\n\nMEM-Y"))
    sysm, usr = sentinel[0]
    check("old prompt built (frame names the spirit, user has material + memories)",
          NAME in sysm and "Core axiom" in usr and "MATERIAL-X" in usr and "MEM-Y" in usr and "JSON" in sysm)
    check("collision helper never ran", not acs_called)
    check("old dict shape", d and set(d) == keys)

    # book summaries are not thoughts; a scene that copies the previous one is not kept (smoke run 2026-11-26)
    from nodes.dream_episode.seed_part_tensions import is_summary, _split_poles
    check("summary filter: 'The author discusses...' is excluded", is_summary("The author discusses the behavior of bees."))
    check("summary filter: a first-person thought passes", not is_summary("I keep returning to the idea that a definition is a door."))
    check("summary counterpart is not made a pole", _split_poles("bees and style", "The author discusses bees") == ["bees and style"])
    check("copy guard sees an identical scene", acs._too_similar("a b c d e f g", "a b c d e f g"))
    check("scaffolding prefix stripped", acs._clean_scene("The dream continues: I walk on.") == "I walk on.")

    print()
    print("RESULT: " + ("ALL PASS" if not FAILS else f"FAILURES: {FAILS}"))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
