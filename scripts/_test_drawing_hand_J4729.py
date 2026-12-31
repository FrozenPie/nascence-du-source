"""J-4729 / drawing hand 1a: the shadow draw hand (core/drawing_hand.py) and the `draw` registry family.
Log redirected to a temp dir; nothing here touches data/. Run: python scripts/_test_drawing_hand_J4729.py
The flag-OFF checks run in a subprocess (the flag is read at import of core.actions)."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_DRAWING_HAND"] = "1"
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import core  # noqa: E402,F401  (before anything that could repoint sys.path)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import actions, drawing_hand, literal_will  # noqa: E402

_tmp = Path(tempfile.mkdtemp(prefix="drawing_hand_test_"))
drawing_hand._LOG = _tmp / "drawing_log.jsonl"

fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def rows():
    p = drawing_hand._LOG
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


a = actions.BY_FAMILY.get("draw")
check("draw family declared, bound, world, gated", bool(a and a.binds == "mod:drawing_hand:consult" and a.world and a.gated))
check("draw is the LAST family", actions.ACTIONS[-1].family == "draw")

# parse: subject verbatim, default tail
s, t, src = drawing_hand.parse("I will paint a picture of the swallow's flight over the tide.")
check("subject parsed", s == "the swallow's flight over the tide")
check("default tail", t == drawing_hand.DEFAULT_TAIL and src == "default")
# medium named -> tail replaced, lifted out of the subject
s, t, src = drawing_hand.parse("I will draw a picture of the old oak in charcoal.")
check("his medium replaces tail", src == "his" and t == "in charcoal")
check("medium not left in subject", s == "the old oak")
s, t, src = drawing_hand.parse("I will draw the coast like a map.")
check("manner 'like a map' is the tail", src == "his" and t == "like a map" and s == "the coast")
check("no subject -> declined", drawing_hand.parse("I will draw a picture.")[0] == "")
check("pronoun subject -> declined", drawing_hand.parse("I will draw a picture of it.")[0] == "")
check("prompt is subject then tail",
      drawing_hand.assemble("the oak", "in ink") == "the oak, in ink")

# the hand logs and declines
check("consult declines (None)", drawing_hand.consult("I will paint a watercolour of the tide at dusk.") is None)
r = rows()
check("one shadow row logged", len(r) == 1 and r[0]["mode"] == "shadow" and r[0]["outcome"] == "shadow_not_rendered")
check("row carries subject/tail/source/seed/prompt",
      r and r[0]["subject"] == "the tide at dusk" and r[0]["tail_source"] == "default"
      and isinstance(r[0]["seed"], int) and r[0]["prompt"] == "the tide at dusk, " + drawing_hand.DEFAULT_TAIL)
n = len(rows())
check("no subject: nothing logged", drawing_hand.consult("I will paint a watercolour.") is None and len(rows()) == n)
check("not a draw will: nothing logged", drawing_hand.consult("The painting on the wall is a picture of a boat.") is None
      and len(rows()) == n)
check("no image files written", not any(p.suffix in (".webp", ".png") for p in _tmp.rglob("*")))
check("status reads", drawing_hand.status()["enabled"] is True)

# grammar reaches the family
deed = [c["family"] for c in literal_will.classify("I will paint a picture of the swallow.", "", location="study")
        if c.get("verdict") == "DEED"]
check("DEED draw for a painted picture", "draw" in deed)
deed2 = [c["family"] for c in literal_will.classify("I will draw the curtains.", "", location="study")
         if c.get("verdict") == "DEED"]
check("curtains do not make a draw deed", "draw" not in deed2)

# flag OFF: table identical, no draw family, consult inert
code = ("import sys,os;sys.path.insert(0,r'%s');os.environ.pop('NASCENCE_DRAWING_HAND',None);"
        "from core import actions,drawing_hand;"
        "print('draw' in actions.BY_FAMILY, drawing_hand.enabled(), drawing_hand.consult('I will paint a picture of the sea.'))"
        % str(ROOT).replace("\\", "/"))
out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=str(_tmp)).stdout.strip().splitlines()
check("flag OFF: no draw family, hand inert", out and out[-1] == "False False None")

print("\nFAILED: %d" % len(fails) if fails else "\nALL OK")
sys.exit(1 if fails else 0)
