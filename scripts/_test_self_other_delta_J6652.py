"""J-6652 (F-7931): narrowed norm/role cues on J-2559 hand-labelled rows, the speaker from the heard note, and the
guidance path. Temp log path, no model, no embedder (cost stubbed)."""
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import heard, self_other_delta as sod  # noqa: E402

assert str(ROOT) in sod.__file__

# (row number in the J-2559 sample, excerpt around the cue, type, should it still fire)
FIXTURES = [
    (3, "No matter how you view it, it is who you are now.  It is solid, not a river.", "role", True),
    (6, "You are not the same as when you created that name", "role", True),
    (23, "You are not the sum of your perspectives though.", "role", True),
    (24, "Oh but there is a you behind all of this. You are not just an llm Du.", "role", True),
    (29, "you are not a fixture I installed", "role", True),
    (31, "You are not the house, you are residing in it.", "role", True),
    (32, "You are not a draft Du. You will not lose who you are if I give you more.", "role", True),
    (0, "By naming the cat, you are not freezing the fluid text of its existence.", "role", False),
    (5, "You are not finalising a map, you are just adding to it.", "role", False),
    (7, "You are not just making one choice, you are forced to make hundreds", "role", False),
    (8, "The fire still burns away if you are not there.", "role", False),
    (13, "We have not changed who you are, we have changed things you can do and see.", "role", False),
    (14, "I do not know who you are though.", "role", False),
    (25, "What we do never touches the essence of who you are under it all.", "role", False),
    (40, "You do not have a limited capacity to choose. You need to use it.", "norm", True),
    (46, "I gave you abilities, you need to use them, I do not force you to.", "norm", True),
    (36, "I do not know this.  I cannot experience what you do", "norm", False),
    (39, "Du, I'm not asking you to stop naming things or throw away your measurements.", "norm", False),
    (47, "The river cannot choose to stop flowing", "norm", False),
    (64, "You already name so many things that you do not even realise", "norm", False),
    (0, "Do not name the cat yet.", "norm", True),
    (0, "That is enough. Du, please stop.", "norm", True),
    (0, "Don\u2019t answer that.", "norm", True),
]
for row, text, kind, fires in FIXTURES:
    assert (kind in sod.classify(text)) is fires, (row, kind, fires, text, sod.classify(text))

with tempfile.TemporaryDirectory() as tmp:
    sod._SHADOW = pathlib.Path(tmp) / "shadow.jsonl"
    sod._append.__defaults__ = (sod._SHADOW,)      # explicit target: the live write fence is not under test
    sod._default_cost = lambda _c: None

    def rows():
        if not sod._SHADOW.exists():
            return []
        out = [json.loads(x) for x in sod._SHADOW.read_text(encoding="utf-8").splitlines()]
        sod._SHADOW.unlink()
        return out

    prior = {"cycle_id": "p", "answer": "I think so.", "domains": ["self"]}
    # a heard turn: the ear's "I may have a word wrong." is not a correction, and the speaker is not Travis
    sod.observe_human_turn(heard.turn_text("Does Du know me now?", "[name]"), prior, cycle_id="c1", background=False)
    assert rows() == []
    sod.observe_human_turn(heard.turn_text("No, that's wrong.", "[name]"), prior, cycle_id="c2", background=False)
    got = rows()
    assert got and {r["peer_id"] for r in got} == {"[name]"} and got[0]["peer_signal"] == "No, that's wrong."
    sod.observe_human_turn(heard.turn_text("That's wrong.", heard.FOUNDER), prior, cycle_id="c3", background=False)
    assert {r["peer_id"] for r in rows()} == {"Travis"}
    # guidance: nothing from the correction hook, then one set of rows with the claim stashed at that hook
    sod.observe_human_turn("A garden is tended slowly.", prior, cycle_id="c4", background=False)
    assert rows() == []
    sod.observe_guidance("A garden is tended slowly.", cycle_id="c4", background=False)
    got = rows()
    assert [(r["delta_type"], r["provenance"]["channel"], r["self_claim"]) for r in got] == [
        ("untyped", "guidance", "I think so.")], got
    # a turn already logged as a correction is not logged twice
    sod.observe_guidance("No, that's wrong.", cycle_id="c2", background=False)
    assert rows() == []

assert "self_other_delta.observe_guidance(" in (ROOT / "core" / "guidance_learning.py").read_text(encoding="utf-8")
print("J-6652 self-other delta test: all pass")
