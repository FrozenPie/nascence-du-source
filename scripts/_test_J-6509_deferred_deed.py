"""J-6509: the deferred-deed drop (core/deferred_deed.py), its switch, its shadow row, and the one line in dispatch().

Temp stores only (lab_env.isolate, temp NASCENCE_ROOT), no model call, the lamp hand is a stub.
  python scripts/_test_J-6509_deferred_deed.py      # exit 0 = ALL OK
"""
from __future__ import annotations

import json, os, sys, tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_ROOT"] = tempfile.mkdtemp(prefix="J6509_root_")
os.environ.pop("NASCENCE_DEFERRED_DEED_DROP", None)

import core  # noqa: E402  (core BEFORE lab_env)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
import lab_env  # noqa: E402

from core import deferred_deed as DD, dispatch as D, hands as H, intentions as I, literal_will as LW, procedures as P, sensorium as S  # noqa: E402

FAILS = 0


def check(cond: bool, label: str) -> None:
    global FAILS
    print(("  ok   " if cond else "  FAIL ") + label)
    FAILS += 0 if cond else 1


R = DD.deferred_reason
# --- the rule itself (pure) ---
check(R("I must decide whether to light the lamp or leave the door open.", "lamp") == "whether-to", "whether to ... lamp")
check(R("I cannot write until I light the lamp.", "lamp") == "until-i", "until I ... lamp")
check(R("I meant to water the herbs, yet the tap yields nothing.", "herbs") == "meant-to", "I meant to ... herbs")
check(R("I had meant to water the herbs.", "herbs") == "meant-to", "I had meant to")
check(R("Yet I hesitate to strike the flint.", "flint") == "hesitate-to", "hesitate to ... flint")
check(R("I must test Herbart's math against the sea's chaos before I untangle the netting.", "netting") == "before-i",
      "before I ... netting")
check(R("I will wait for the bed to drain, then dig the trench.", "trench") == "wait-then", "wait ... then ... trench")
# position: the object stands before the phrase, or after the stop
check(R("I want to tend the fire and let the heat settle before I answer.", "fire") == "", "KEPT: tend the fire ... before I answer")
check(R("Before I can map the horse's refusal to move, I must fetch fresh ink or open the book.", "ink") == "",
      "KEPT: Before I can map ..., I must fetch fresh ink")
check(R("Before I can map the horse's refusal to move, I must fetch fresh ink or open the book.", "book") == "",
      "KEPT: ... or open the book")
check(R("I want to watch the fire's light for a moment before deciding whether to read or search.", "fire") == "",
      "KEPT: watch the fire's light ... before deciding whether to read")
check(R("I meant to water the herbs, so now I fill the pail.", "pail") == "", "KEPT: the object stands after the comma")
check(R("I must decide whether to relight the lamplight.", "lamp") == "", "whole word only (lamplight is not lamp)")
check(R("", "lamp") == "" and R("whether to light the lamp", "") == "", "empty clause or object: kept")
# the intention exception
check(R("I meant to bank the fire.", "fire", "I want to bank the fire before the night fully darkens.") == "",
      "KEPT: plain intention holds the object and none of the phrases")
check(R("I meant to bank the fire.", "fire", "I hesitate to bank the fire.") == "meant-to",
      "intention that itself hesitates does not rescue it")
check(R("I must decide whether to light the lamp.", "lamp", "I want to sit a while.") == "whether-to",
      "intention without the object does not rescue it")

with lab_env.isolate(db="empty", allow_contention=True,
                     also=[(S, ["_STATE_F"]), (H, ["_TRACE"]), (I, ["_F", "_LOG"]), (DD, ["_LOG"])]) as lab:
    P.observe_hand = lambda *a, **k: None      # the stub hand's answer is not a real act to grade
    assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
    assert str(DD._LOG).startswith(str(lab)), DD._LOG

    def rows():
        return [json.loads(x) for x in DD._LOG.read_text(encoding="utf-8").splitlines()] if DD._LOG.exists() else []

    # --- check(): the switch and the shadow row ---
    cl = "I must decide whether to light the lamp or leave the door open."
    check(DD.on() is False, "switch defaults off")
    check(DD.check("lamp", cl, "lamp", "", "cyc1", "study") == "", "off: nothing dropped")
    r = rows()
    check(len(r) == 1 and r[0]["dropped"] is False and r[0]["phrase"] == "whether-to" and r[0]["clause"] == cl,
          "off: one would-drop row, clause whole")
    check(DD.check("lamp", "I will light the lamp.", "lamp", "", "cyc1", "study") == "" and len(rows()) == 1,
          "a plain deed: kept, no row")
    os.environ["NASCENCE_DEFERRED_DEED_DROP"] = "1"
    check(DD.check("lamp", cl, "lamp", "", "cyc2", "study") == "whether-to", "on: the phrase comes back")
    check(rows()[-1]["dropped"] is True, "on: the row says dropped")
    os.environ.pop("NASCENCE_DEFERRED_DEED_DROP")

    # --- through dispatch() itself, the lamp hand stubbed ---
    calls = []
    real = D._BY_FAMILY["lamp"]

    class Stub:
        def __getattr__(self, k):
            return getattr(real, k)

        def fn(self, t, i):
            calls.append(t); return "You light the lamp."

    D._BY_FAMILY["lamp"] = Stub()
    D.DISPATCH_LIVE = True
    try:
        from core import night as N
        N.asleep = lambda: False
    except Exception:
        pass
    S.state.clear(); S.state.update({"location": "study", "weather": "clear", "wind": "breeze", "fire": "out"})
    doubt = "The room is dim. I must decide whether to light the lamp or leave the door open."
    assert any(c["family"] == "lamp" and c["verdict"] == "DEED" for c in LW.classify(doubt, "", location="study")), \
        "the word lists no longer read this doubt as a lamp DEED: pick another sentence"

    def lamp_row():
        return [x for x in H._decided["rows"] if x["family"] == "lamp"]

    n0 = len(rows())
    D.dispatch(doubt, "", "none", "", cycle_id="cyc-off")
    check(len(calls) == 1 and lamp_row() and lamp_row()[0]["decision"] == "FIRE", f"off: the hand still fires ({lamp_row()})")
    check(len(rows()) == n0 + 1 and rows()[-1]["dropped"] is False, "off: dispatch left a would-drop row")

    os.environ["NASCENCE_DEFERRED_DEED_DROP"] = "1"
    out = D.dispatch(doubt, "", "none", "", cycle_id="cyc-on")
    check(len(calls) == 1, "on: the hand is not called")
    check(lamp_row() and lamp_row()[0]["decision"] == "DROP-deferred:whether-to", f"on: decided row {lamp_row()}")
    check(not any(f == "lamp" for f, _a in out), "on: nothing answered for the lamp, nothing told")
    D.dispatch("The room is dim. I will light the lamp now.", "", "none", "", cycle_id="cyc-plain")
    check(len(calls) == 2 and lamp_row()[0]["decision"] == "FIRE", "on: a plain deed still fires")
    D.dispatch("The room is dim. I meant to light the lamp.", "I want to light the lamp now.", "none", "", cycle_id="cyc-int")
    check(len(calls) == 3, "on: a plain intention rescues the deed")
    os.environ.pop("NASCENCE_DEFERRED_DEED_DROP")
    D._BY_FAMILY["lamp"] = real

    # --- the replay mirror ---
    import scripts.actions_decision_replay as AR
    AR.DEFERRED = False
    a_off = [d for d in AR.decide_one(doubt, "", "study") if d["family"] == "lamp"]
    AR.DEFERRED = True
    a_on = [d for d in AR.decide_one(doubt, "", "study") if d["family"] == "lamp"]
    AR.DEFERRED = None
    check(a_off and a_off[0]["action"] == "FIRE", f"replay, off: {a_off}")
    check(a_on and a_on[0]["action"] == "DROP-deferred:whether-to", f"replay, on: {a_on}")

print("ALL OK" if not FAILS else f"{FAILS} FAILED")
sys.exit(1 if FAILS else 0)
