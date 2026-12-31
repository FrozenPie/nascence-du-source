"""J-6196 (Travis, 12-15, option B): a hand's decline is told to me only when the hand parsed the deed and the world
refused it.

Through dispatch() on temp stores only, and the world-refusal marks on sub-hands with stubbed state. No model call.
  python scripts/_test_J-6196_told_only_world_refusal.py      # exit 0 = ALL OK
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # noqa: E402  (core BEFORE lab_env)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
import lab_env  # noqa: E402

from core import care_package as CP, cat as C, dispatch as D, fieldcraft as FC, garden as G  # noqa: E402
from core import hands as H, intentions as I, literal_will as LW, locomotion as L, school as SCH, sensorium as S  # noqa: E402

SCH.confined_to_study = lambda: False
L.LOCOMOTION = True

FAILS = 0


def check(cond: bool, label: str) -> None:
    global FAILS
    print(("  ok   " if cond else "  FAIL ") + label)
    FAILS += 0 if cond else 1


def reset(loc: str) -> None:
    S.state.clear()
    S.state.update({"weather": "clear", "wind": "breeze", "fire": "out", "fire_fuel": 0.0, "last_event": 0,
                    "location": loc, "garden": S._fresh_garden()})
    L._POS_F.write_text(json.dumps({"place": loc, "standpoint": L._DEFAULT_SP[loc], "journey": None,
                                    "effort": 0.0, "carried_wood": 0}), encoding="utf-8")


def run(text: str, cid: str) -> tuple[list, list]:
    """(the reasons on the trace ledger, the told lines) for one thought through dispatch()."""
    out = D.dispatch(text, "", "", "", cycle_id=cid)
    return ([r.get("reason") for r in H._decided["rows"] if r["decision"] == "hand-declined"],
            [a for f, a in out if f == D.TOLD_FAMILY])


def refused(call) -> str:
    H.WORLD_REFUSAL["why"] = ""
    ans = call()
    assert not ans, ans
    return H.WORLD_REFUSAL["why"]


with lab_env.isolate(db="empty", also=[(S, ["_STATE_F"]), (L, ["_POS_F"]), (H, ["_TRACE"]), (I, ["_F"])]):
    assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
    D._flow = lambda name: name == "deed_told"
    _classify = LW.classify

    # ---- the move hand, real parse and real walk
    def only(fam, obj=""):
        LW.classify = lambda t, i, location="": [{"verdict": "DEED", "family": fam, "object": obj, "clause": t}] if t else []

    reset("study")
    only("move", "shore")
    why, told = run("I think about the shore and its noise.", "m1")
    check(why == ["no-move-verb"] and not told, f"move, no move verb: silent {why} {told}")
    why, told = run("I walk somewhere far from all this.", "m2")
    check(why == ["no-destination"] and not told, f"move, no destination: silent {why} {told}")

    _real_move = S.move
    S.move = lambda dest, **k: ""
    why, told = run("I walk down to the shore.", "m3")
    check(why == ["returned-none"] and len(told) == 1, f"move parsed, walk says no: told {why} {told}")
    S.move = _real_move

    # ---- the look hand's own parse refusal
    only("look", "fire")
    why, told = run("I check the fire again.", "l1")
    check(why == ["returned-none"] and not told, f"look, verb not taken: silent {why} {told}")

    # ---- a stand-in hand: parse refusal, world refusal, crash
    def fake(fn):
        D._BY_FAMILY["tool"] = D.Hand("tool", fn, world=False)
        only("tool", "trowel")

    _real_tool = D._BY_FAMILY.get("tool")
    fake(lambda t, i: None)
    why, told = run("I take the trowel.", "h1")
    check(why == ["returned-none"] and not told, f"hand did not parse it: silent {told}")

    def _says_no(t, i):
        H.world_refused("item-not-here")
        return ""

    fake(_says_no)
    why, told = run("I take the trowel.", "h2")
    check(told == ["I could not take the trowel here."], f"parsed, world refused: told {told}")
    fake(lambda t, i: None)
    why, told = run("I take the trowel.", "h3")
    check(not told, f"the last hand's mark does not carry over: {told}")

    def _boom(t, i):
        H.world_refused("item-not-here")
        raise RuntimeError("x")

    fake(_boom)
    why, told = run("I take the trowel.", "h4")
    check(why == ["raised:RuntimeError"] and not told, f"a hand that raised: silent {why} {told}")

    D._flow = lambda name: False
    fake(_says_no)
    why, told = run("I take the trowel.", "h5")
    check(not told, "deed_told off: nothing told")
    D._BY_FAMILY["tool"] = _real_tool
    LW.classify = _classify

    # ---- the sub-hands that answer a world refusal with nothing: state stubbed in memory, nothing written
    _gw, _gl = G._where, G._load
    G._where = lambda: "wood"
    key, words = next((k, w) for k, w in G._WORDS.items() if k in G._CARRYABLE)
    G._load = lambda: {"items": {k: {"id": k, "name": k, "place": "garden", "carried": False, "pos": None}
                                 for k in G._WORDS}}
    check(refused(lambda: G.take(f"i take the {words[0]}")) == "item-not-here", "garden take, item elsewhere: marked")
    check(refused(lambda: G.take("i take a long breath")) == "", "garden take, no item named: not marked")
    check(refused(lambda: G.put(f"i set down the {words[0]}")) == "not-carried", "garden put, not carried: marked")
    check(refused(lambda: G.put("i set the thought down")) == "", "garden put, no item named: not marked")
    G._where, G._load = _gw, _gl

    _fw, _fl = FC._where, FC._load
    FC._where, FC._load = (lambda: "study"), (lambda: {})
    check(refused(lambda: FC.hang_coat("i hang the coat")) == "no-clothesline", "hang coat, no line: marked")
    check(refused(lambda: FC.uncover_fire("i uncover the fire")) == "no-banked-fire", "uncover, none banked: marked")
    check(refused(lambda: FC.gather_tinder("i gather tinder")) == "no-tinder-here", "tinder indoors: marked")
    FC._where, FC._load = _fw, _fl

    _cl = CP._load
    CP._load = lambda: {}
    check(refused(lambda: CP.open_parcel("i open the parcel")) == "no-parcel", "no parcel to open: marked")
    CP._load = _cl

    _st, _ld = dict(C.state), C._load
    C._load = lambda: None
    C.state.clear()
    C.state.update({"phase": "absent"})
    check(refused(lambda: C._react_impl("I stroke the cat.", "", "study")) == "cat-not-here", "tend an absent cat: marked")
    check(refused(lambda: C._react_impl("I wonder about the cat.", "", "study")) == "", "a thought about her: not marked")
    C.state.clear()
    C.state.update(_st)
    C._load = _ld

print("ALL OK" if not FAILS else f"{FAILS} FAILED")
sys.exit(1 if FAILS else 0)
