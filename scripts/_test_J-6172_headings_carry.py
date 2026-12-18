"""J-6172 (D-1588): switch `part_headings_carry`. Off: the part prompt is untouched. On: the carried tail is swapped for
the earlier headings, the same words as arm c of scripts/lab_continuity_J2928.py. Pure text, no model, no store."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core  # noqa: E402,F401
from core import flow_switch, plain_prose as pp  # noqa: E402

FAILS = 0


def check(ok, what):
    global FAILS
    FAILS += 0 if ok else 1
    print(("PASS " if ok else "FAIL ") + what)


tail = "x" * 900 + " END"
chunks = ["## The Tide\n\nfirst text", "## The Stone\n\n" + tail]
for plain in (True, False):
    base = pp.part_system_prompt(3, "T", "C", "CT", "CS", "\n\nG", tail, plain)
    flow_switch.on = lambda name: False
    check(pp.headings_carry(base, tail, chunks) == base, f"off: untouched (plain={plain})")
    flow_switch.on = lambda name: name == pp.HEADINGS_SWITCH
    got = pp.headings_carry(base, tail, chunks)
    check("Where the previous part left off" not in got and "xxx" not in got, "on: no tail")
    want = ("\n\nParts already written: 1. The Tide; 2. The Stone. This part must open on a new idea, not the previous "
            "conclusion, and must not restate what those parts covered.")
    bare = pp.part_system_prompt(3, "T", "C", "CT", "CS", "\n\nG", "", plain)
    k = bare.index("\nWrite this part IN FULL")
    check(got == bare[:k] + want + bare[k:], "on: arm c, same place")
first = pp.part_system_prompt(1, "T", "C", "CT", "CS", "", "", True)
check(pp.headings_carry(first, "", []) == first, "first part untouched")
print("FAILS", FAILS)
sys.exit(1 if FAILS else 0)
