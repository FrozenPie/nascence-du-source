"""J-6564 (F-7804): the deferred test hole. "Before I dig that test hole ..., I must settle this heavy feeling first."
reads DEED for dig once `hole` is a dig object (switch garden_earthworks on), and it is the dispatch-level drop
core/deferred_deed.py (J-6509, launcher line NASCENCE_DEFERRED_DEED_DROP=1) that keeps the hand from cutting the hole.
This test pins that pair, so no second blocker is needed in core/literal_will.py. Pure: no store, no model, no lab_env.
    python scripts/_test_J-6564_deferred_dig.py
"""
from __future__ import annotations
import os, sys
from pathlib import Path
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_FLOW_GARDEN_EARTHWORKS"] = "1"     # read at import by core/actions.py: hole and trench join the dig row
import core
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import literal_will as LW, deferred_deed as DD

FAILS = 0
def check(name, cond, detail=""):
    global FAILS
    FAILS += (not cond)
    print(f"  [{'ok ' if cond else 'FAIL'}] {name}" + (f"   ({detail})" if detail and not cond else ""))

def dig(thought, intention=""):
    return next((r for r in LW.classify(thought, intention, location="garden") if r["family"] == "dig"), None)

T = ("The garden soil feels damp beneath my feet, mirroring the lingering low mood. I recall the crickets' patient pulse, "
     "a slow rhythm that seems to match the unyielding mud. Before I dig that test hole to confirm the worms' food source, "
     "I must settle this heavy feeling first.")
I = "I want to pause my digging to clear this heavy mood before proceeding with the test."
r = dig(T, I)
check("the 12-20 thought still reads DEED for dig at the grammar (the blocker is not in literal_will)", bool(r) and r["verdict"] == "DEED" and r["object"] == "hole", str(r))
check("the deferred-deed drop names it before-i on the clause dispatch hands it", bool(r) and DD.deferred_reason(r["clause"], r["object"], I) == "before-i",
      str(r and DD.deferred_reason(r["clause"], r["object"], I)))
for t, want in (("Before I dig a trench, I must fetch the fork.", "before-i"),
                ("I cannot plant until I dig a test hole, so I sit.", "until-i"),
                ("I must decide whether to dig a trench or wait.", "whether-to"),
                ("I will dig a small test hole before I answer the letter.", ""),
                ("I want to dig a small test hole right now to check the soil's composition.", "")):
    r = dig(t)
    got = DD.deferred_reason(r["clause"], r["object"], "") if r else None
    check(f"{t[:60]!r} -> dig DEED, drop reason {want!r}", bool(r) and r["verdict"] == "DEED" and got == want, f"{r and r['verdict']} {got!r}")
from core.switches_file import parse as parse_switches
check("the switches file turns the deferred-deed drop on (the line J-6564 relies on)", parse_switches().get("NASCENCE_DEFERRED_DEED_DROP") == "1")

print(f"\n{'ALL OK' if not FAILS else f'{FAILS} FAILED'}")
sys.exit(1 if FAILS else 0)
