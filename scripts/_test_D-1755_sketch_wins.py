"""D-1755: "sketch X" goes to the drawing hand while it is live, and stays with the older `sketch` family when it is off.
Drawing log redirected to a temp dir, nothing queued or rendered. Run: python scripts/_test_D-1755_sketch_wins.py"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.update(NASCENCE_DRAWING_HAND="1", NASCENCE_DRAWING_RENDER="1", NASCENCE_IMAGE_MODEL_DIR="stub")

import core  # noqa: E402,F401
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import drawing_hand, image_engine, literal_will  # noqa: E402

drawing_hand._LOG = Path(tempfile.mkdtemp(prefix="d1755_")) / "drawing_log.jsonl"
asked = []
image_engine.attempt_render_request = lambda subject, *a: (asked.append(subject), ("You begin to draw.", "queued"))[1]

fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def cands(t):
    return [(c["family"], c.get("object") or "", c, t)
            for c in literal_will.classify(t, "", location="study") if c.get("verdict") == "DEED"]


def fams(t):
    return [x[0] for x in drawing_hand.take_sketch(cands(t)) if x[0] in ("sketch", "draw")]


for t in ("I will sketch the cat.", "I will sketch a picture of the sea."):
    check(f"older family reads it: {t}", "sketch" in [x[0] for x in cands(t)])
    check(f"drawing hand takes it: {t}", fams(t) == ["draw"])
    check(f"hand answers: {t}", drawing_hand.consult(t) == "You begin to draw.")
check("subject is his", bool(asked) and asked[0] == "the cat")
check("'draw the cat' stays with sketch", fams("I will draw the cat.") == ["sketch"])
for off in ("NASCENCE_DRAWING_RENDER", "NASCENCE_DRAWING_HAND"):
    os.environ[off] = "0"
    check(f"{off}=0: sketch keeps it", fams("I will sketch the cat.") == ["sketch"])
    check(f"{off}=0: hand does not claim it", drawing_hand.consult("I will sketch the cat.") is None)
    os.environ[off] = "1"
print("FAILED" if fails else "ALL OK", fails or "")
sys.exit(1 if fails else 0)
