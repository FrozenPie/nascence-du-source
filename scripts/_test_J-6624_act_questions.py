"""J-6624: questions around acts, stage 0 (core/act_questions.py). Record only.

Default run: temp paths only, stub data, no model, no lab_env, nothing under data/ written.
  python scripts/_test_J-6624_act_questions.py
  [1] forms and origins   [2] before row from a stub deed record   [3] after refusal / after success / no outcome
  [4] provenance kept apart, whole texts, source and age on every item
  [5] switch on and off: same return, same state, same arguments; a failing lookup is swallowed
  [6] core/dispatch.py: two call lines, values discarded, no other reader anywhere in core/ or nodes/
  [7] live files untouched

Through the real dispatch(), switch on against off (needs the lab lease; not run by the default command):
  python scripts/_test_J-6624_act_questions.py --dispatch
"""
from __future__ import annotations

import ast
import copy
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (core BEFORE lab_env)
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import act_questions as AQ, flow_switch as FS, hands as H  # noqa: E402

FAILS = 0


def check(label: str, cond) -> None:
    global FAILS
    print(("  ok   " if cond else "  FAIL ") + label)
    FAILS += 0 if cond else 1


def rows(path) -> list:
    p = Path(path)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


DATA = ROOT / "data"
LIVE = [DATA / "logs" / "act_questions.jsonl", DATA / "deed_records.jsonl", DATA / "flow_switches.json",
        DATA / "intentions.json"]
live0 = {p: ((p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None) for p in LIVE}
ENV = FS.ENV_PREFIX + AQ.SWITCH.upper()
NOW = 2_000_000_000.0
DRY = "You go to the barrel and turn the tap: a trickle, then nothing. The barrel is dry."
WET = "You water the bed, but the soil was already wet through; it pools on the surface and stands there."
OK = "You fill the can at the barrel and water the bed; the soil drinks it in."
LONG = "Your eye goes over the bed. " + "The soil is dark and holds the print of a thumb. " * 40
STUB = [
    {"ts": NOW - 5 * 86400, "hand": "water", "deed": "water the bed", "answer": OK, "place": "garden", "mid": "m1"},
    {"ts": NOW - 3 * 86400, "hand": "look.answer", "deed": "the bed and its soil", "answer": LONG, "place": "garden", "mid": "m2"},
    {"ts": NOW - 2 * 86400, "hand": "water", "deed": "water the herbs", "answer": DRY, "place": "garden", "mid": "m3"},
    {"ts": NOW - 86400, "hand": "ask", "deed": "how water reaches a garden", "answer": "The librarian brings a page on water and gardens.", "place": "study", "mid": "m4"},
    {"ts": NOW - 3600, "hand": "harvest", "deed": "cut the mint", "answer": "You cut a handful of mint.", "place": "garden", "mid": "m5"},
]
HELD = [{"kind": "intention", "ref": "water:bed@1", "text": "I will water the bed when I am in the garden.",
         "how": "by_construction", "staged_ts": NOW - 7200}]


def all_items(row: dict) -> list:
    return [i for q in row["questions"] for i in q["experience"] + q["told_or_read"]]


def units(tmp: Path) -> None:
    log0, deeds0, sw0, held0, items0 = AQ._LOG, AQ._DEEDS, FS._SWITCH_F, AQ._held_now, AQ._items_now
    AQ._LOG, AQ._DEEDS, FS._SWITCH_F = tmp / "act_questions.jsonl", tmp / "deed_records.jsonl", tmp / "flow_switches.json"
    AQ._DEEDS.write_text("".join(json.dumps(r) + "\n" for r in STUB), encoding="utf-8")
    AQ._held_now = lambda fam, obj, thought, cycle_id: list(HELD)
    AQ._items_now = lambda: []
    env0 = os.environ.pop(ENV, None)
    FS._reset_cache()
    try:
        print("[1] forms and origins")
        check("four before, six after a refusal, two after a success", (len(AQ.BEFORE), len(AQ.AFTER_REFUSAL), len(AQ.AFTER_SUCCESS)) == (4, 6, 2))
        check("no form carries a world noun", not any(w in " ".join(t for _f, t in AQ.BEFORE + AQ.AFTER_REFUSAL + AQ.AFTER_SUCCESS).lower()
                                                     for w in ("barrel", "spring", "water", "bed", "wet", "dry", "empty")))
        check("look and move get no questions", AQ.build_before("look", "look at the bed", "bed", {}, "t", "c", "garden", now=NOW, rows=STUB) is None
              and AQ.build_before("move", "go to the wood", "wood", {}, "t", "c", "garden", now=NOW, rows=STUB) is None)

        print("[2] before")
        th = "The herbs look tired. I will water the bed."
        b = AQ.build_before("water", "water the bed", "bed", {"clause": "I will water the bed"}, th, "c1", "garden",
                            now=NOW, rows=STUB, held=HELD, items=[])
        q = {x["form"]: x for x in b["questions"]}
        check("origin hand_act_before, thought whole, the four forms in order",
              b["origin"] == "hand_act_before" and b["thought"] == th and [x["form"] for x in b["questions"]] == [f for f, _ in AQ.BEFORE])
        check("why: my own words in the form, and the intention I staged, whole",
              q["why"]["text"] == "Why do I want to water the bed?" and q["why"]["experience"][0]["text"] == HELD[0]["text"])
        check("what will happen: the newest answer for this hand here, whole, marked as about then, unmet",
              q["what_will_happen"]["experience"][0]["text"] == DRY and q["what_will_happen"]["experience"][0]["about"] == "then"
              and q["what_will_happen"]["experience"][0]["age_s"] == 2 * 86400 and q["what_will_happen"]["unmet_earlier_answer"] is True)
        check("a later deed of another hand on other things does not count as meeting it", len(q["what_will_happen"]["experience"]) == 1)
        check("need and where: the earlier refusal in the world's words, whole", q["need_where"]["experience"][0]["text"] == DRY)
        check("how much: my last look at the thing I named, whole (not cut)", q["how_much"]["experience"][0]["text"] == LONG)
        e = AQ.build_before("sow", "sow the peas", "peas", {}, "I will sow the peas.", "c2", "garden", now=NOW, rows=STUB, held=[], items=[])
        qe = {x["form"]: x for x in e["questions"]}
        check("no record: known false and I do not know, never an invented answer",
              all(qe[f]["known"] is False and qe[f]["unknown"] == AQ.UNKNOWN and not qe[f]["experience"] for f in ("what_will_happen", "need_where", "how_much")))
        check("the record is read as it was before the act (a row from the future is not used)",
              AQ.build_before("water", "water the bed", "bed", {}, th, "c", "garden", now=NOW - 4 * 86400, rows=STUB)["questions"][1]["experience"][0]["text"] == OK)

        print("[3] after")
        r = AQ.build_after("water", "water the bed", "bed", {}, th, DRY, "", "c1", "garden", now=NOW, rows=STUB, outcome="refused", refusal_kind="precond")
        qr = {x["form"]: x for x in r["questions"]}
        check("refusal: origin, the world's answer whole, six forms", r["origin"] == "hand_act_after_refusal" and r["world_answer"] == DRY
              and [x["form"] for x in r["questions"]] == [f for f, _ in AQ.AFTER_REFUSAL])
        check("why / what was missing are left to my own thought (nothing picked out of the world's sentence)",
              qr["why_not"]["lookup"] == "none" and "unknown" not in qr["why_not"] and not qr["what_missing"]["experience"])
        check("met before: the same answer two days ago, and nothing done since that met it",
              qr["met_before"]["experience"][0]["text"] == DRY and qr["met_before"]["met_since"] is False)
        check("where else: what my record holds that shares my deed's words, experience and told kept apart",
              any(i["text"] == LONG for i in qr["where_else"]["experience"]) and [i["hand"] for i in qr["where_else"]["told_or_read"]] == ["ask"])
        s = AQ.build_after("water", "water the bed", "bed", {}, th, OK, "", "c3", "garden", now=NOW, rows=STUB, outcome="landed")
        check("success: two light forms, and whether the answer is the same as last time here",
              s["origin"] == "hand_act_after_success" and [x["form"] for x in s["questions"]] == ["what_changed", "what_learned"]
              and s["same_answer_as_last_here"] is False)
        check("not an outcome of acting: no row", AQ.build_after("water", "d", "o", {}, th, None, "returned-none", "c", "garden", now=NOW, rows=STUB, outcome="") is None)
        check("before and after of one act share act_id; qids differ", b["act_id"] == r["act_id"] and len({x["qid"] for x in b["questions"] + r["questions"]}) == 10)

        print("[4] provenance")
        its = all_items(b) + all_items(r) + all_items(s)
        check(f"every item has a source and an age field ({len(its)} items)", its and all(i.get("source") and "age_s" in i for i in its))
        check("every deed-record text is a whole stored answer", all(i["text"] in {x["answer"] for x in STUB} for i in its if i["source"] in ("deed_record", "told_or_read")))
        check("general knowledge is not filled, and says why", all(x["general"] is None and x["general_note"] == AQ.GENERAL_NOTE for x in b["questions"] + r["questions"] + s["questions"]))
        check("origin is one of the named origins", {b["origin"], r["origin"], s["origin"]} == set(AQ.ORIGINS))

        print("[5] switch on and off")
        cand = {"clause": "I will water the bed", "reader": False}
        H.WORLD_REFUSAL["why"] = ""

        def state():
            return (copy.deepcopy(cand), copy.deepcopy(H.WORLD_REFUSAL), copy.deepcopy(H._decided),
                    hashlib.sha1(AQ._DEEDS.read_bytes()).hexdigest(), sorted(p.name for p in tmp.iterdir() if p != AQ._LOG))

        def run():
            return (AQ.before("water", "water the bed", "bed", cand, th, "s1", "garden", False),
                    AQ.after("water", "water the bed", "bed", cand, th, DRY, "", "s1", "garden", False),
                    AQ.after("water", "water the bed", "bed", cand, th, OK, "", "s2", "garden", False),
                    AQ.after("water", "water the bed", "bed", cand, th, None, "returned-none", "s3", "garden", False),
                    AQ.before("look", "look at the bed", "bed", cand, th, "s4", "garden", False))
        st0 = state()
        on_ret = run()
        st_on, n_on = state(), len(rows(AQ._LOG))
        check(f"on: enabled, three rows (before, after refusal, after success), every call returns None ({n_on})",
              AQ.enabled() and n_on == 3 and on_ret == (None,) * 5)
        check("on: origins in order", [x["origin"] for x in rows(AQ._LOG)] == list(AQ.ORIGINS))
        os.environ[ENV] = "0"
        off_ret = run()
        st_off = state()
        check("off (env =0): no row, every call returns None", not AQ.enabled() and len(rows(AQ._LOG)) == n_on and off_ret == (None,) * 5)
        check("on and off leave the same state: arguments, hands' refusal mark and decision ledger, deed record, files", st0 == st_on == st_off)
        os.environ.pop(ENV, None)
        FS._SWITCH_F.write_text(json.dumps({AQ.SWITCH: False}), encoding="utf-8"); FS._reset_cache()
        check("the hot file off: off, no row", not AQ.enabled() and run() == (None,) * 5 and len(rows(AQ._LOG)) == n_on)
        FS._SWITCH_F.unlink(); FS._reset_cache()

        def boom(*a, **k):
            raise RuntimeError("stub failure")
        AQ._held_now = boom
        dr0, AQ.deed_rows = AQ.deed_rows, boom
        check("a failing lookup is swallowed: None, no row, no raise", run() == (None,) * 5 and len(rows(AQ._LOG)) == n_on)
        AQ.deed_rows = dr0
        AQ._held_now = lambda fam, obj, thought, cycle_id: list(HELD)
        AQ._LOG = log0   # the real data path, in a process that is not live: the write fence refuses, nothing raises
        check("the live path is fenced in a non-live process: None, no raise", run() == (None,) * 5)
    finally:
        AQ._LOG, AQ._DEEDS, FS._SWITCH_F, AQ._held_now, AQ._items_now = log0, deeds0, sw0, held0, items0
        os.environ.pop(ENV, None)
        if env0 is not None:
            os.environ[ENV] = env0
        FS._reset_cache()


def source() -> None:
    print("[6] source")
    src = (ROOT / "core" / "dispatch.py").read_text(encoding="utf-8")
    lines = [l for l in src.splitlines() if "act_questions" in l]
    check(f"core/dispatch.py: exactly two lines name the helper ({len(lines)})",
          len(lines) == 2 and "_aq.before(" in lines[0] and "_aq.after(" in lines[1])
    tree = ast.parse(src)
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "_aq"]
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
             and isinstance(n.value.func, ast.Attribute) and isinstance(n.value.func.value, ast.Name) and n.value.func.value.id == "_aq"]
    check("both calls are bare statements: the return value is discarded, and _aq is used nowhere else", len(calls) == 2 and len(uses) == 2)
    check("the before line sits above the hand call, the after line beside the hand-outcome shadow and above the result row",
          src.index("_aq.before(") < src.index("_fn(_text, intention") < src.index("_hoa.note(") < src.index("_aq.after(") < src.index("_rr.note_fired("))
    check("the result row line and the hand-outcome shadow line are kept", src.count("_rr.note_fired(") == 1 and src.count("_hoa.note(") == 1)
    readers = []
    for d in ("core", "nodes"):
        for p in (ROOT / d).rglob("*.py"):
            if p.name in ("act_questions.py", "dispatch.py"):
                continue
            t = p.read_text(encoding="utf-8", errors="replace")
            if "act_questions" in t:
                readers.append(str(p.relative_to(ROOT)))
    check(f"nothing else in core/ or nodes/ names the module or its log ({readers})", not readers)
    mod = (ROOT / "core" / "act_questions.py").read_text(encoding="utf-8")
    check("the module makes no model call and stages, resolves or drops nothing",
          not any(w in mod for w in ("model_client", "call_json", "/api/chat", "_int.", "import intentions", "stage(", "drop(", "satisfaction.record", "open(p, \"w", "open(p, \"a")))
    check("no line added to core/flow_switch.py", "act_questions" not in (ROOT / "core" / "flow_switch.py").read_text(encoding="utf-8"))


def through_dispatch() -> None:
    """The real dispatch() with a stand-in hand, under lab isolation: the same thoughts with the switch on and off
    give the same return value, the same decision ledger and the same staged intentions."""
    sys.path.append("C:/Users/USER/.claude/skills/job-queue")
    import lab_env
    from core import dispatch as D, intentions as I, literal_will as LW, locomotion as L, school as SCH, sensorium as S
    SCH.confined_to_study = lambda: False
    with lab_env.isolate(db="empty", also=[(S, ["_STATE_F"]), (L, ["_POS_F"]), (H, ["_TRACE"]), (I, ["_F"]),
                                           (AQ, ["_LOG", "_DEEDS"])]) as lab:
        assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
        print("[8] through dispatch()")
        check("the record is in the lab dir", Path(AQ._LOG).is_relative_to(lab))
        classify0, tool0 = LW.classify, D._BY_FAMILY.get("tool")
        LW.classify = lambda t, i, location="": [{"verdict": "DEED", "family": "tool", "object": "trowel", "clause": t}] if t else []

        def silent_no(t, i):
            H.world_refused("item-not-here")
            return ""
        fns = [lambda t, i: "You take the trowel from its hook.", lambda t, i: "The lamp is dry; it wants oil before it will burn.",
               silent_no, lambda t, i: None]

        def one_pass(tag):
            S.state.clear()
            S.state.update({"weather": "clear", "wind": "breeze", "fire": "out", "fire_fuel": 0.0, "last_event": 0,
                            "location": "study", "garden": S._fresh_garden()})
            L._POS_F.write_text(json.dumps({"place": "study", "standpoint": L._DEFAULT_SP["study"], "journey": None,
                                            "effort": 0.0, "carried_wood": 0}), encoding="utf-8")
            if Path(I._F).exists():
                Path(I._F).unlink()
            got = []
            for n, fn in enumerate(fns):
                D._BY_FAMILY["tool"] = D.Hand("tool", fn, world=False)
                out = D.dispatch("I take the trowel.", "", "", "", cycle_id=f"d{n}")
                got.append((out, [{k: v for k, v in r.items() if k != "ts"} for r in H._decided["rows"]],
                            [(i.get("family"), i.get("reason")) for i in I._load().get("open", [])]))
            return got
        try:
            os.environ.pop(ENV, None); FS._reset_cache()
            on_got, n_rows = one_pass("on"), len(rows(AQ._LOG))
            os.environ[ENV] = "0"; FS._reset_cache()
            off_got = one_pass("off")
        finally:
            os.environ.pop(ENV, None); FS._reset_cache()
            LW.classify = classify0
            D._BY_FAMILY["tool"] = tool0
        check(f"on wrote rows ({n_rows}), off wrote none", n_rows >= 7 and len(rows(AQ._LOG)) == n_rows)
        check("dispatch returns, decides and stages the same with the switch on and off", on_got == off_got)


with tempfile.TemporaryDirectory(prefix="J-6624_") as _t:
    units(Path(_t))
source()
if "--dispatch" in sys.argv:
    through_dispatch()
print("[7] live files")
check("the live data files are untouched",
      all(((p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None) == live0[p] for p in LIVE))
print("ALL OK" if not FAILS else f"{FAILS} FAILED")
sys.exit(1 if FAILS else 0)
