"""J-6195 / F-7260: the move hand says why the walk declined it, and 'already walking there' is silent.

Through dispatch._move() + _told_declined() and through dispatch() itself, on temp stores only. No model call.
  python scripts/_test_J-6195_walk_decline_told.py      # exit 0 = ALL OK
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

from core import dispatch as D, hands as H, intentions as I, locomotion as L, school as SCH, sensorium as S  # noqa: E402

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


def will(text: str) -> tuple[str, str, str]:
    """(the hand's answer, the reason dispatch() would record, the told line)."""
    D._DECLINE["why"] = ""
    ans = D._move(text, "")
    why = "" if ans else (D._DECLINE.get("why") or "returned-none")
    told = "" if ans else D._told_declined(text, "", "move", why)
    return ans, why, told


with lab_env.isolate(db="empty", also=[(S, ["_STATE_F"]), (L, ["_POS_F"]), (H, ["_TRACE"]), (I, ["_F", "_LOG"])]):
    assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
    D._flow = lambda name: name == "deed_told"

    reset("study")
    ans, why, told = will("I walk down to the shore")
    check(bool(ans) and not told, "a free walk starts and nothing is told")

    ans, why, told = will("I walk down to the shore")
    check(ans == "" and why == "same-dest" and told == "", f"already walking there: silent ({why!r}, {told!r})")

    ans, why, told = will("I go up to the garden")
    check(ans == "" and why == "first-leg", f"first leg of another walk: first-leg ({why!r})")
    check(told == "I meant to go up to the garden; I am still setting out for the shore.", f"first-leg line: {told!r}")

    ans, why, told = will("I walk into the study")
    check(why == "already-there" and told == "", f"already there stays silent ({why!r})")

    # an empty answer with no journey pending keeps the old reason and line
    reset("study")
    _real_move = S.move
    S.move = lambda dest, **k: ""
    ans, why, told = will("I walk down to the shore")
    check(why == "returned-none" and told == "I could not walk down to the shore here.", f"other empty answer: {why!r} {told!r}")
    S.move = _real_move

    # the switch off: nothing told, the reason still recorded
    reset("study")
    will("I walk down to the shore")
    D._flow = lambda name: False
    ans, why, told = will("I go up to the garden")
    check(why == "first-leg" and told == "", "deed_told off: reason kept, nothing told")

    # the whole path: dispatch() records the reason on the trace ledger and hands the told line back only for first-leg
    D._flow = lambda name: name == "deed_told"
    reset("study")
    D.dispatch("I walk down to the shore.", "", "", "", cycle_id="c1")
    for cid, text, want_why, want_told in (
            ("c2", "I walk down to the shore.", "same-dest", False),
            ("c3", "I go up to the garden.", "first-leg", True)):
        out = D.dispatch(text, "", "", "", cycle_id=cid)
        rows = [r for r in H._decided["rows"] if r.get("family") == "move"]
        told = [a for f, a in out if f == D.TOLD_FAMILY]
        check([r.get("reason") for r in rows] == [want_why], f"dispatch {cid}: reason {rows}")
        check(bool(told) is want_told, f"dispatch {cid}: told {told}")

print("ALL OK" if not FAILS else f"{FAILS} FAILED")
sys.exit(1 if FAILS else 0)
