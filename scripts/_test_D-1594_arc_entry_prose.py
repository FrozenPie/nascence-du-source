"""D-1594: switch `t4_arc_entry_prose` rewords the T4 stage 4 arc_entry line. Pure text, no model, no store."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import core  # noqa: E402,F401
from core import flow_switch, t4_arc_prose as tp  # noqa: E402

FAILS = 0


def check(ok, what):
    global FAILS
    FAILS += 0 if ok else 1
    print(("PASS " if ok else "FAIL ") + what)


flow_switch.on = lambda name: False
check(tp.arc_entry_line() == "arc_entry: one short chapter naming this specific movement (50-120 words).",
      "off: the old line")
flow_switch.on = lambda name: name == tp.SWITCH
check(tp.arc_entry_line() == tp.PROSE and "Not a title" in tp.PROSE, "on: prose line")
check(tp.SWITCH in flow_switch.SWITCHES, "switch registered")
with open(os.path.join(ROOT, "nodes", "subconscious_node.py"), encoding="utf-8") as f:
    src = f.read()
check("arc_entry_line()" in src and tp.OLD not in src, "stage 4 prompt takes the line from the helper")
print("FAILS", FAILS)
sys.exit(1 if FAILS else 0)
