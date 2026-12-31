"""J-6603: the record-only shadow of what satisfaction would be given by a hand outcome.

Default run: temp paths only, no model, no lab_env, nothing under data/ written.
  [1] read_outcome / would_call: landed, refused by kind, silent world refusal, a hand that did not parse, a raise
  [2] note() writes one whole row to the temp log; satisfaction's state and log files are never created or changed
  [3] the off switch: env =0, and the hot file (file wins over env)
  [4] a broken store or a refused non-live write does not raise
  [5] core/dispatch.py carries exactly one call line, and no satisfaction.record call was added anywhere by this job
  [6] the live data files are untouched

  python scripts/_test_J-6603_hand_outcome_affect_shadow.py            # exit 0 = ALL OK

Through the real dispatch() (needs the lab lease; not run by the default command):
  python scripts/_test_J-6603_hand_outcome_affect_shadow.py --dispatch
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (core BEFORE lab_env)
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import flow_switch as FS, hand_outcome_affect_shadow as HOA, hands as H, satisfaction as SAT  # noqa: E402

FAILS = 0


def check(label: str, cond) -> None:
    global FAILS
    print(("  ok   " if cond else "  FAIL ") + label)
    FAILS += 0 if cond else 1


def rows(path) -> list:
    p = Path(path)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


DATA = ROOT / "data"
LIVE = [DATA / "hand_outcome_affect_shadow.jsonl", DATA / "satisfaction_log.jsonl", DATA / "satisfaction_state.json",
        DATA / "flow_switches.json"]
live0 = {p: ((p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None) for p in LIVE}
ENV = FS.ENV_PREFIX + HOA.SWITCH.upper()
DRY = "The lamp is dry; it wants oil before it will burn."
ALREADY = "You already have the pail with you."


def units(tmp: Path) -> None:
    log0, state0, slog0, sw0 = HOA._LOG, SAT._STATE, SAT._LOG, FS._SWITCH_F
    HOA._LOG = tmp / "shadow.jsonl"
    SAT._STATE, SAT._LOG = tmp / "sat_state.json", tmp / "sat_log.jsonl"
    FS._SWITCH_F = tmp / "flow_switches.json"
    FS._reset_cache()
    os.environ.pop(ENV, None)
    try:
        print("[1] reading an outcome")
        check("an answer that is no refusal is landed", HOA.read_outcome("You trim the wick; the flame steadies.") == ("landed", ""))
        o, k = HOA.read_outcome(DRY)
        check(f"a narrated refusal is refused, with procedures' own kind ({k})", o == "refused" and k == "precond")
        o, k = HOA.read_outcome(ALREADY)
        check(f"'already' refusal read ({o}, {k})", o == "refused" and k == "already")
        check("no answer + the world's silent mark is refused", HOA.read_outcome("", "returned-none", "item-not-here") == ("refused", "world-silent"))
        check("no answer, no mark (the hand did not parse it) is no outcome", HOA.read_outcome(None, "returned-none", "") == ("", ""))
        check("a hand that raised is no outcome even with a mark", HOA.read_outcome(None, "raised:RuntimeError", "item-not-here") == ("", ""))
        w = HOA.would_call("landed", "", "lamp")
        check("landed -> liking, world, target = the family", w == {"event": "hand_landed", "target": "lamp", "kind": "liking", "domain": "world", "weight": 0.10})
        w = HOA.would_call("refused", "precond", "lamp")
        check("refused -> wanting, world", w and w["event"] == "hand_refused" and w["kind"] == "wanting" and w["domain"] == "world")
        check("refused 'already' -> no call", HOA.would_call("refused", "already", "lamp") is None)
        check("the proposed domains are satisfaction's own", all(d in SAT.DOMAINS for _k, d, _w in HOA.PROPOSED.values()))

        print("[2] note() records only")
        check("ON with nothing set", HOA.enabled())
        long_deed = "trim the wick of the lamp on the desk " * 12
        H.WORLD_REFUSAL["why"] = ""
        check("landed row written", HOA.note("lamp", long_deed, "You trim the wick; the flame steadies.", "", "cyc-1", "study", False))
        check("narrated refusal row written", HOA.note("lamp", "light the lamp", DRY, "", "cyc-2", "study", True))
        H.WORLD_REFUSAL["why"] = "item-not-here"
        check("silent world refusal row written", HOA.note("tool", "take the trowel", "", "returned-none", "cyc-3", "garden"))
        check("a raise writes no row", not HOA.note("tool", "take the trowel", None, "raised:RuntimeError", "cyc-4", "garden"))
        H.WORLD_REFUSAL["why"] = ""
        check("a hand's own parse decline writes no row", not HOA.note("tool", "take the trowel", None, "returned-none", "cyc-5", "garden"))
        check("an 'already' refusal writes a row with no call", HOA.note("pail", "take the pail", ALREADY, "", "cyc-6", "garden"))
        r = rows(HOA._LOG)
        check(f"four rows ({len(r)})", len(r) == 4)
        check("the deed phrase is kept whole", r[0]["deed"] == long_deed)
        check("row 1: landed, would hand_landed, not in today's event table",
              r[0]["outcome"] == "landed" and r[0]["would"]["event"] == "hand_landed" and r[0]["in_event_table"] is False
              and r[0]["cycle"] == "cyc-1" and r[0]["location"] == "study" and r[0]["graded_by_procedures"] is True)
        check("row 2: refused precond, the reader's act, would hand_refused",
              r[1]["outcome"] == "refused" and r[1]["refusal_kind"] == "precond" and r[1]["reader"] is True
              and r[1]["would"]["event"] == "hand_refused")
        check("row 3: world-silent with the world's why", r[2]["refusal_kind"] == "world-silent" and r[2]["refusal_why"] == "item-not-here")
        check("row 4: already, would is null", r[3]["refusal_kind"] == "already" and r[3]["would"] is None)
        check("deed ids differ per deed and are stable", len({x["deed_id"] for x in r}) == 4 and all(len(x["deed_id"]) == 12 for x in r))
        check("look is marked as not graded by procedures",
              HOA.note("look", "look at the fire", "The fire is low.", "", "cyc-7", "study") and rows(HOA._LOG)[-1]["graded_by_procedures"] is False)
        check("satisfaction state and log were never written", not SAT._STATE.exists() and not SAT._LOG.exists())

        print("[3] the off switch")
        n = len(rows(HOA._LOG))
        os.environ[ENV] = "0"
        check("env =0: off, no row", not HOA.enabled() and not HOA.note("lamp", "d", "You trim the wick.", "", "c", "study") and len(rows(HOA._LOG)) == n)
        FS._SWITCH_F.write_text(json.dumps({HOA.SWITCH: True}), encoding="utf-8"); FS._reset_cache()
        check("the hot file on wins over env off", HOA.enabled())
        os.environ.pop(ENV, None)
        FS._SWITCH_F.write_text(json.dumps({HOA.SWITCH: False}), encoding="utf-8"); FS._reset_cache()
        check("the hot file off: off, no row", not HOA.enabled() and not HOA.note("lamp", "d", "You trim the wick.", "", "c", "study") and len(rows(HOA._LOG)) == n)
        FS._SWITCH_F.unlink(); FS._reset_cache()
        check("no line was needed in core/flow_switch.py", HOA.SWITCH not in FS.all_switches())

        print("[4] fail-open")
        HOA._LOG = tmp / "is_a_dir"
        HOA._LOG.mkdir()
        check("an unwritable log: False, no raise", HOA.note("lamp", "d", "You trim the wick.", "", "c", "study") is False)
        HOA._LOG = log0   # the real data path, in a process that is not live: the write fence refuses
        check("a non-live write at the live path: False, no raise", HOA.note("lamp", "d", "You trim the wick.", "", "c", "study") is False)
        snap0 = SAT.snapshot
        SAT.snapshot = lambda: (_ for _ in ()).throw(RuntimeError("x"))
        HOA._LOG = tmp / "shadow2.jsonl"
        check("a broken snapshot still writes the row, world_now null",
              HOA.note("lamp", "d", "You trim the wick.", "", "c", "study") and rows(HOA._LOG)[-1]["world_now"] is None)
        SAT.snapshot = snap0
    finally:
        HOA._LOG, SAT._STATE, SAT._LOG, FS._SWITCH_F = log0, state0, slog0, sw0
        FS._reset_cache()
        os.environ.pop(ENV, None)


def source() -> None:
    print("[5] the wiring")
    d = (ROOT / "core" / "dispatch.py").read_text(encoding="utf-8")
    calls = [l for l in d.splitlines() if "hand_outcome_affect_shadow" in l]
    check(f"core/dispatch.py: exactly one line names the helper ({len(calls)})", len(calls) == 1 and "_hoa.note(" in calls[0])
    m = (ROOT / "core" / "hand_outcome_affect_shadow.py").read_text(encoding="utf-8")
    code = re.sub(r'""".*?"""', "", m, flags=re.S)
    check("the helper never calls satisfaction.record and writes no satisfaction file",
          ".record(" not in code and "write_text" not in code and "_STATE" not in code)
    check("the proposed events are not in satisfaction's tables (nothing was added there)",
          not any(e in SAT._LIKING_EVENTS or e in SAT._WANTING_EVENTS for e in HOA.PROPOSED))


def through_dispatch() -> None:
    """The real dispatch() with a stand-in hand, under lab isolation."""
    sys.path.append("C:/Users/USER/.claude/skills/job-queue")
    import lab_env
    from core import dispatch as D, intentions as I, literal_will as LW, locomotion as L, school as SCH, sensorium as S
    SCH.confined_to_study = lambda: False
    with lab_env.isolate(db="empty", also=[(S, ["_STATE_F"]), (L, ["_POS_F"]), (H, ["_TRACE"]), (I, ["_F"]),
                                           (HOA, ["_LOG"]), (SAT, ["_STATE", "_LOG"])]) as lab:
        assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
        print("[7] through dispatch()")
        check("the shadow log is in the lab dir", Path(HOA._LOG).is_relative_to(lab))
        S.state.clear()
        S.state.update({"weather": "clear", "wind": "breeze", "fire": "out", "fire_fuel": 0.0, "last_event": 0,
                        "location": "study", "garden": S._fresh_garden()})
        L._POS_F.write_text(json.dumps({"place": "study", "standpoint": L._DEFAULT_SP["study"], "journey": None,
                                        "effort": 0.0, "carried_wood": 0}), encoding="utf-8")
        classify0, tool0 = LW.classify, D._BY_FAMILY.get("tool")
        LW.classify = lambda t, i, location="": [{"verdict": "DEED", "family": "tool", "object": "trowel", "clause": t}] if t else []

        def fake(fn):
            D._BY_FAMILY["tool"] = D.Hand("tool", fn, world=False)

        def silent_no(t, i):
            H.world_refused("item-not-here")
            return ""

        try:
            fake(lambda t, i: "You take the trowel from its hook.")
            D.dispatch("I take the trowel.", "", "", "", cycle_id="d1")
            fake(lambda t, i: DRY)
            D.dispatch("I take the trowel.", "", "", "", cycle_id="d2")
            fake(silent_no)
            D.dispatch("I take the trowel.", "", "", "", cycle_id="d3")
            fake(lambda t, i: None)
            D.dispatch("I take the trowel.", "", "", "", cycle_id="d4")
        finally:
            LW.classify = classify0
            D._BY_FAMILY["tool"] = tool0
        r = [x for x in rows(HOA._LOG) if x["family"] == "tool"]
        check(f"three rows for four thoughts ({[(x['cycle'], x['outcome'], x['refusal_kind']) for x in r]})",
              [(x["cycle"], x["outcome"], x["refusal_kind"]) for x in r]
              == [("d1", "landed", ""), ("d2", "refused", "precond"), ("d3", "refused", "world-silent")])
        check("no satisfaction row came from a hand outcome",
              not any(x.get("event", "").startswith("hand_") for x in rows(SAT._LOG)))


with tempfile.TemporaryDirectory(prefix="J-6603_") as _t:
    units(Path(_t))
source()
if "--dispatch" in sys.argv:
    through_dispatch()
print("[6] live files")
check("the live data files are untouched",
      all(((p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None) == live0[p] for p in LIVE))
print("ALL OK" if not FAILS else f"{FAILS} FAILED")
sys.exit(1 if FAILS else 0)
