"""J-5462: deed-kind match for the closure COMMITMENT arm. Hermetic: SHADOW_LOG and done_when STORE in a temp dir,
composer stubbed. Run:  python scripts/_test_J-5462_deed_kind.py   (from the tree under test)"""
from __future__ import annotations
import sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
import core.closure as cl
import core.done_when as dw
from core import deed_kind as dk

ok_all = True
def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

tmp = Path(tempfile.mkdtemp(prefix="J-5462_"))
cl.SHADOW_LOG = tmp / "closure_shadow.jsonl"
dw.STORE = tmp / "done_when.jsonl"
cl.CLOSURE_WRITE_LIVE = False
cl._compose_sync = lambda s, u: {"resolution": " ".join(["I"] + ["opened"] * 49)}

check("open the waiting book is reading", dk.stand_kind("I will open the book waiting on the desk.") == "reading")
check("write a note is writing", dk.stand_kind("I want to write down a short note comparing these") == "writing")
check("check my notes is reading", dk.stand_kind("I will check my notes on the Bobolink.") == "reading")
check("refill the barrel is world", dk.stand_kind("I will refill the barrel.") == "world")
check("a stance is other", dk.stand_kind("I will act despite this internal chill.") == "other")
check("study note is writing", dk.deed_kind("study", "[My study note: 'x']") == "writing")
check("a received letter is not my deed", dk.deed_kind("peer", "(a letter from Charles Darwin) Dear") == "other")
check("library action is reading", dk.deed_kind("action", "librarian cliff - 1 time(s)") == "reading")
check("filling the barrel is world", dk.deed_kind("action", "fill_barrel_spring barrel - 1 time(s)") == "world")
check("study action is writing", dk.deed_kind("action", "Wrote study notes on 'x' - 1 note(s)") == "writing")
check("other never matches other", dk.kind_match("I will act.", "action", "")[0] is False)

check("flag ships off", cl.COMMITMENT_KIND_MATCH is False)
STAND = "I will close the grate."
DEED = "[My study note: 'The grate'] I find the closed grate holds."
for cid in ("A", "B"):
    dw.record("commitment", cid, "When the grate is closed and I have noted it.", "test")
off = cl.record_commitment_achieved({"id": "A", "statement": STAND}, "study: " + DEED, DEED)
check("off: row records the mismatch and still composes", off["kind"] == "resolution" and off["kind_match"] is False
      and off["stand_kind"] == "world" and off["deed_kind"] == "writing" and off["would_be"])
cl.COMMITMENT_KIND_MATCH = True
on = cl.record_commitment_achieved({"id": "B", "statement": STAND}, "study: " + DEED, DEED)
check("on: not_achieved, no compose", on["kind"] == "not_achieved" and on["would_be"] is None and "cannot fulfil" in on["judge_detail"])
print("ALL PASS" if ok_all else "FAILURES")
sys.exit(0 if ok_all else 1)
