"""J-6531 / J-6620 / J-6621 (D-1670): the result row written on the deed record. Temp paths and stub data only:
no model call, no live store, no lab_env."""
import asyncio
import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

import core
assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__

from core import flow_switch, percept_ledger, result_row as rr, intentions, locomotion
from nodes.idle_thought import after_thought_bind as bind
from nodes.idle_thought import after_thought_ask_back as ab

fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


d = Path(tempfile.mkdtemp(prefix="J-6531_"))
flow_switch._SWITCH_F = d / "flow_switches.json"
bind._DEED_F = d / "deed_records.jsonl"
percept_ledger._LEDGER_F = d / "percepts_by_moment.jsonl"
for k in ("RESULT_ROW", "DEED_MEMORY_STAGED", "DEED_RECORD", "DEED_MEMORY", "PERCEPT_LEDGER"):
    os.environ.pop("NASCENCE_FLOW_" + k, None)

OPEN = {"open": [], "done": []}
intentions._load = lambda: OPEN                       # read-only stub: nothing touches data/intentions.json
JOURNEY = {}
locomotion._load = lambda: JOURNEY
stored = []
bind._store_fragment = lambda: (lambda text, **kw: stored.append((text, kw)))


def switch(**kw):
    base = {"deed_record": True, "deed_memory": True, "percept_ledger": False}
    base.update(kw)
    flow_switch._SWITCH_F.write_text(json.dumps(base), encoding="utf-8")
    flow_switch._reset_cache()


def rows():
    if not bind._DEED_F.exists():
        return []
    return [json.loads(x) for x in bind._DEED_F.read_text(encoding="utf-8").splitlines() if x.strip()]


def fresh():
    rr._reset(); ab._reset(); percept_ledger.drain(); stored.clear()
    OPEN["open"] = []; JOURNEY.clear()
    if bind._DEED_F.exists():
        bind._DEED_F.unlink()


run = lambda coro: asyncio.new_event_loop().run_until_complete(coro)
OLD_KEYS = ["ts", "bound_ts", "mid", "fid", "cycle_id", "thought", "hand", "deed", "answer", "place", "engine",
            "asked_basis", "source_class"]
THOUGHT = "The bed looks dry. I will water the lettuces from the barrel, and then look at the gate."
CLAUSE = "I will water the lettuces from the barrel, and then look at the gate."
ANSWER = "You tip the can over the lettuces; the soil darkens. " + ("The water runs between the rows. " * 60)
STAGED = ("I meant to water the lettuces when I was next in the garden, since the bed had gone pale. " * 50).strip()


def act(answer=ANSWER, fam="garden", obj="lettuces", cand=None, from_thought=True, cycle="c1", wander_first=False):
    """What the live path does for one fired hand: the hand's own percept, the dispatcher's two notes."""
    if wander_first:
        percept_ledger.note("act.answer", answer, earned=True, asked=True, place="garden")
    percept_ledger.note("hand:" + fam, answer, earned=True, asked=True, place="garden", engine="deed:water the lettuces")
    rr.note_fired(fam, obj, "water the lettuces", answer, "garden", cand or {"clause": CLAUSE}, True, cycle, THOUGHT,
                  from_thought)


# ── switch off: the row is what it was ────────────────────────────────────────────────────────────────────────
switch(result_row=False)
fresh()
check("registered, described in first person", "result_row" in flow_switch.all_switches()
      and " I " in flow_switch.all_switches()["result_row"])
check("off: on() is False", rr.on() is False)
act()
check("off: nothing is noted", len(rr._pending) == 0)
same = [{"a": 1}]
check("off: rows_for_write hands back the very same list", rr.rows_for_write(same) is same)
run(bind.after_thought_bind(THOUGHT, "f1", "m1", None, None, {"cycle_id": "c1"}))
off_rows = rows()
check("off: one row with exactly the old keys in the old order", len(off_rows) == 1 and list(off_rows[0]) == OLD_KEYS)
off_line = bind._DEED_F.read_text(encoding="utf-8")
off_mem = list(stored)

# ── switch absent: on by default (D-1670) ─────────────────────────────────────────────────────────────────────
switch()
fresh()
check("absent from the switch file: on", rr.on() is True)
OPEN["open"] = [{"key": "garden|lettuces", "family": "garden", "object": "lettuces", "deed": "water the lettuces",
                 "thought": STAGED, "reason": "place:the garden", "ts": 1000.0},
                {"key": "tea|kettle", "family": "tea", "object": "kettle", "deed": "", "thought": "tea later", "ts": 5.0}]
JOURNEY["journey"] = {"dest": "shore", "why": "I want to see what the tide left.", "started": time.time() - 300}
ab._state["pending"] = {"id": "q7", "ask": "How do I know the bed is dry?", "shown_ts": 12.0}
act(wander_first=True)
run(bind.after_thought_bind(THOUGHT, "f1", "m1", None, None, {"cycle_id": "c1"}))
on_rows = rows()
r = on_rows[0] if on_rows else {}
check("on: one row, the old keys first and unchanged", len(on_rows) == 1 and list(r)[:len(OLD_KEYS)] == OLD_KEYS
      and all(r[k] == off_rows[0][k] for k in OLD_KEYS if k not in ("ts", "bound_ts", "hand")))
check("on: the percept name is kept and the family names the hand", r.get("hand") == "act.answer" and r.get("family") == "garden")
check("on: clause is the sentence dispatched, whole", r.get("clause") == CLAUSE)
check("on: answer whole", r.get("answer") == ANSWER and len(ANSWER) > 1500)
check("on: hand_by, hand_world, decision, row_v, rid", (r.get("hand_by"), r.get("hand_world"), r.get("decision"),
                                                         r.get("row_v")) == ("words", True, "FIRE", 2) and bool(r.get("rid")))
held = {h["kind"]: h for h in r.get("held") or []}
check("on: held intention is the staging thought, whole, by construction",
      held.get("intention", {}).get("text") == STAGED and held["intention"]["how"] == "by_construction"
      and len(STAGED) > 4000 and held["intention"]["same_thought"] is False)
check("on: only the matching intention is held", sum(1 for h in r["held"] if h["kind"] == "intention") == 1)
check("on: held walk with the words I set out with", held.get("walk", {}).get("text") == "I want to see what the tide left.")
check("on: held question shown with this thought", held.get("question_shown", {}).get("text") == "How do I know the bed is dry?"
      and ab._state["pending"]["id"] == "q7")
check("on: no answer_class, rate or tally on the stored row",
      not ({"answer_class", "could_be_no", "rate", "after"} & set(r)))
check("on: the deed memory is word for word what it was with the switch off (deed_memory_staged unset)",
      [t for t, _ in stored] == [t for t, _ in off_mem] and len(stored) == 1)
check("on: the memory holds none of the row's labels",
      not any(w in stored[0][0] for w in ("hand_by", "by_construction", "FIRE", "row_v", STAGED[:40])))

# ── who chose the hand ────────────────────────────────────────────────────────────────────────────────────────
for name, cand, ft, want in (("reader", {"clause": "x", "reader": True}, True, "reader"),
                             ("vote", {"clause": "x", "reader": True, "vote": True}, True, "vote"),
                             ("find_verb", {"clause": "x", "find_verb": "kettle"}, True, "find_verb"),
                             ("voice act", {"clause": "x"}, False, "voice_act")):
    fresh()
    act(answer="A " + name, cand=cand, from_thought=ft)
    run(bind.after_thought_bind(THOUGHT, "f2", "m2", None, None, {"cycle_id": "c1"}))
    check("hand_by " + name, rows()[0].get("hand_by") == want)

# ── a deed that came from a reply ─────────────────────────────────────────────────────────────────────────────
fresh()
rr.note_reply("conv9", "I will put the kettle on for you.")
act(answer="The kettle goes on.", fam="tea", obj="kettle", cycle="conv9")
run(bind.after_thought_bind(THOUGHT, "f3", "m3", None, None, {}))
check("held reply, ref is the reply's cycle", [(h["kind"], h["ref"], h["text"]) for h in rows()[0]["held"]]
      == [("reply", "conv9", "I will put the kettle on for you.")])
fresh()
act(answer="The kettle goes on.", fam="tea", obj="kettle", cycle="idle1")
run(bind.after_thought_bind(THOUGHT, "f3", "m3", None, None, {}))
check("no reply held for another cycle", rows()[0]["held"] == [])

# ── a percept row no hand of the dispatcher answered for: still a v2 row, nothing invented ────────────────────
fresh()
percept_ledger.note("look.answer", "You look at the gate.", earned=True, asked=True, place="garden")
run(bind.after_thought_bind(THOUGHT, "f4", "m4", None, None, {}))
r4 = rows()[0]
check("unmatched row: rid, row_v, empty held, no family or clause", r4["row_v"] == 2 and r4["held"] == []
      and "family" not in r4 and "clause" not in r4)

# ── J-6620: a hand graded outside the dispatcher ──────────────────────────────────────────────────────────────
fresh()
WH = "You sit with the knife and a piece of dry wood and work at it. " * 30
percept_ledger.note("hand:fieldcraft", WH, earned=True, asked=True, place="shore", engine="deed:whittle a peg")
rr.note_graded("whittling", WH, "shore")
rr.note_fired("fieldcraft", "peg", "whittle a peg", WH, "shore", {"clause": "I will whittle a peg."}, True, "c5", THOUGHT)
run(bind.after_thought_bind(THOUGHT, "f5", "m5", None, None, {"cycle_id": "c5"}))
r5 = rows()
check("graded hand: one row, family from the dispatcher, graded_as from the grader",
      len(r5) == 1 and (r5[0]["hand"], r5[0]["family"], r5[0]["graded_as"]) == ("fieldcraft", "fieldcraft", "whittling"))
fresh()
rr.note_graded("douse_fire", "You pour the pail over the embers; they hiss and go black.", "study")
percept_ledger.note("look.answer", "You look at the grate.", earned=True, asked=True, place="study")
run(bind.after_thought_bind(THOUGHT, "f6", "m6", None, None, {"cycle_id": "c6"}))
r6 = rows()
g = [x for x in r6 if x.get("graded_as")]
check("graded hand with no percept row: a row is written through the same writer",
      len(r6) == 2 and len(g) == 1 and g[0]["hand"] == "douse_fire" and g[0]["asked_basis"] == "graded"
      and g[0]["answer"].startswith("You pour the pail") and g[0]["fid"] == "f6" and list(g[0])[:len(OLD_KEYS)] == OLD_KEYS)
check("graded hand with no percept row: no deed memory is made of the added row",
      [t for t, _ in stored if "pour the pail" in t] == [])
switch(result_row=False)
fresh()
rr.note_graded("douse_fire", "x", "study")
check("off: a graded note is dropped", len(rr._pending) == 0)

# ── J-6621: the deed memory may say what I had staged (own switch, off unless set on) ─────────────────────────
def staged_run(**sw):
    switch(**sw)
    fresh()
    OPEN["open"] = [{"key": "garden|lettuces", "family": "garden", "object": "lettuces", "deed": "water the lettuces",
                     "thought": STAGED, "reason": "place:the garden", "ts": 1000.0}]
    act()
    run(bind.after_thought_bind(THOUGHT, "f7", "m7", None, None, {"cycle_id": "c1"}))
    return [t for t, _ in stored]

base = bind.deed_memory_text(THOUGHT, "garden", "water the lettuces", ANSWER)
m_off = staged_run()
check("deed_memory_staged unset: the memory text is unchanged", m_off == [base])
m_on = staged_run(deed_memory_staged=True)
check("deed_memory_staged on: the memory adds the staging thought, whole, in my own words",
      m_on == [base + " I had staged this earlier, when I thought: " + STAGED])
check("on: nothing but my words is added (no class, rate, count or label)",
      not any(w in m_on[0][len(base):] for w in ("by_construction", "place:", "FIRE", "refused", "%", "times")))
m_rr_off = staged_run(deed_memory_staged=True, result_row=False)
check("deed_memory_staged on but result_row off: unchanged", m_rr_off == [base])
switch(deed_memory_staged=True)
fresh()
OPEN["open"] = [{"key": "garden|lettuces", "family": "garden", "object": "lettuces", "deed": "", "thought": THOUGHT, "ts": 1.0}]
act()
run(bind.after_thought_bind(THOUGHT, "f8", "m8", None, None, {"cycle_id": "c1"}))
check("an intention staged by this very thought adds nothing", [t for t, _ in stored] == [base])
fresh()
act()
run(bind.after_thought_bind(THOUGHT, "f9", "m9", None, None, {"cycle_id": "c1"}))
check("no staged intention: nothing added", [t for t, _ in stored] == [base])
check("deed_memory_staged is registered, first person", "deed_memory_staged" in flow_switch.all_switches()
      and " I " in flow_switch.all_switches()["deed_memory_staged"])

# ── J-6751: acts done outside the dispatcher (ACT and latch paths) ────────────────────────────────────────────
from nodes.inner_monologue_node import InnerMonologueNode as _IM

_node = _IM.__new__(_IM)
_node._flow_on = lambda n: True
MOVE = "You walk out into the garden."


def _meta(fam, ans, target):
    return _node._flow_deed_meta(fam, ans, target)


def _route_act(ans):
    """Named so the row reads voice_act: the order of the live _route_act (percept, then the resolve)."""
    m = _node._flow_deed_meta("move", ans, "garden")        # called directly, as the live _route_act does
    percept_ledger.note(m["family"], ans, earned=True, asked=True, place="garden", engine="deed:garden")
    _node._flow_resolve("move", "garden")


def _open_move():
    OPEN["open"] = [{"key": intentions._key("move", "garden"), "family": "move", "object": "garden", "deed": "",
                     "thought": STAGED, "reason": "", "ts": 3.0}]


_saved, intentions._save, intentions._log = intentions._save, lambda d: None, lambda e: None
switch(deed_once=True, percept_ledger=True)
fresh()
_open_move()
_route_act(MOVE)
run(bind.after_thought_bind(THOUGHT, "g1", "m1", None, None, {"cycle_id": "c2"}))
r = rows()
check("ACT move: family, hand_by, decision on the row",
      len(r) == 1 and (r[0]["family"], r[0]["hand_by"], r[0]["decision"], r[0]["other_hands"]) == ("move", "voice_act", "FIRE", []))
check("ACT move: the intention it ended is held, whole, not this thought",
      [(h["kind"], h["text"], h["same_thought"]) for h in r[0]["held"]] == [("intention", STAGED, False)])
check("ACT move: the intention did end", OPEN["open"] == [])
fresh()
_open_move()
m = _meta("move", MOVE, "garden")
percept_ledger.note(m["family"], MOVE, earned=True, asked=True, place="garden")
run(bind.after_thought_bind(THOUGHT, "g2", "m2", None, None, {"cycle_id": "c2"}))
check("a latch that ends nothing: hand_by latch, nothing held", (rows()[0]["hand_by"], rows()[0]["held"]) == ("latch", []))
fresh()
OPEN["open"] = [{"key": intentions._key("cat", ""), "family": "cat", "object": "", "deed": "", "thought": STAGED, "ts": 4.0}]
intentions.resolve_from_latch("cat")                  # cat.react ends it before anything else notes the act
act(answer="She purrs.", fam="cat", obj="", cycle="c3")
_meta("cat", "She purrs.", "")
run(bind.after_thought_bind(THOUGHT, "g3", "m3", None, None, {"cycle_id": "c3"}))
r = rows()
check("cat through the dispatcher: one row, dispatcher's note stands, intention held",
      len(r) == 1 and r[0]["hand_by"] == "words" and r[0]["clause"] == CLAUSE and [h["text"] for h in r[0]["held"]] == [STAGED])
switch(result_row=False, deed_once=True)
fresh()
_open_move()
_route_act(MOVE)
check("off: nothing is noted outside either", len(rr._pending) == 0 and OPEN["open"] == [])
intentions._save = _saved

# ── nothing else reads the row: only the known call sites name the module ─────────────────────────────────────
users = sorted(str(p.relative_to(ROOT)).replace("\\", "/") for folder in ("core", "nodes") for p in (ROOT / folder).rglob("*.py")
               if "import result_row" in p.read_text(encoding="utf-8", errors="replace"))
check("call sites: " + ", ".join(users), users == ["core/act_questions.py",   # J-6624: reads the held readers only (record only, shows nothing)
                                                  "core/conversational_action.py", "core/dispatch.py", "core/fieldcraft.py", "core/intentions.py",
                                                  "core/study_life.py",
                                                  "nodes/idle_thought/after_thought_bind.py",
                                                  "nodes/inner_monologue_node.py"])
src = (ROOT / "core" / "dispatch.py").read_text(encoding="utf-8")
check("dispatch notes the row before the intention is resolved, and keeps the J-6603 call",
      0 < src.find("_rr.note_fired(") < src.find("_int.resolve(fam, obj)") and "_hoa.note(fam, _deed, ans" in src)

print("\n%d failed" % len(fails) if fails else "\nall passed")
sys.exit(1 if fails else 0)
