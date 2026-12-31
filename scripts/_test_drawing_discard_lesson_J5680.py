"""J-5680: the discard-a-drawing verb (D-0958) and the drawing school lesson (D-0955). Art dir and logs go to a temp dir.
Run: python scripts/_test_drawing_discard_lesson_J5680.py"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for k in ("NASCENCE_DRAWING_HAND", "NASCENCE_DRAWING_DISCARD", "NASCENCE_DRAWING_LESSON", "NASCENCE_DRAWING_RENDER"):
    os.environ[k] = "1"
os.environ["NASCENCE_IMAGE_MODEL_DIR"] = "unused-in-test"
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import core  # noqa: E402,F401
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import actions, drawing_hand, image_engine, literal_will, profile, school  # noqa: E402

_tmp = Path(tempfile.mkdtemp(prefix="drawing_J5680_"))
drawing_hand._LOG = _tmp / "drawing_log.jsonl"
image_engine._ART = _tmp / "art"
image_engine._LOG = _tmp / "engine_log.jsonl"
image_engine._ART.mkdir()

fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def make(stem, subject, ts, tail="soft", src="default"):
    (image_engine._ART / f"{stem}.json").write_text(json.dumps(
        {"stem": stem, "subject": subject, "rendered_ts": ts, "tail": tail, "tail_source": src, "deleted_at": None}),
        encoding="utf-8")
    (image_engine._ART / f"{stem}.webp").write_bytes(b"x")


make("a", "the swallow over the shingle", 1.0)
make("b", "the cat asleep", 2.0, "in charcoal", "his")
pics = image_engine.pictures()
pick = lambda s: (drawing_hand.pick_picture(s, pics) or {}).get("stem")
check("row declared, before draw", [a.family for a in actions.ACTIONS][-2:] == ["discard_drawing", "draw"])
check("named subject", pick("I tear up the picture of the swallow.") == "a")
check("subject words without 'of'", pick("I burn the cat asleep drawing.") == "b")
check("newest", pick("I throw away my last drawing.") == "b")
check("ambiguous 'my drawing' declines", pick("I destroy my drawing.") is None)
check("unmatched subject declines", pick("I destroy my drawing of the lighthouse.") is None)
check("someone else's picture declines", pick("I tear up the portrait.") is None)
check("classifier sees the deed", "discard_drawing" in str(literal_will.classify("I tear up my picture of the swallow.", "study")))
check("negated is no deed", drawing_hand.discard_consult("I will not destroy my picture of the swallow.") is None)

drawing_hand_answer = None
try:
    profile.guard_path(image_engine._ART)
    drawing_hand_answer = drawing_hand.discard_consult("I tear up my picture of the swallow.")
except Exception as e:  # noqa: BLE001
    print("error", e)
check("answer names it whole", drawing_hand_answer == "You take the picture of the swallow over the shingle off the desk. It is gone from the study.")
check("archived, not unlinked", (image_engine._ART / "_archive" / "a.webp").exists() and not (image_engine._ART / "a.webp").exists())
check("gone from the study", [p["stem"] for p in image_engine.pictures()] == ["b"])

# lesson: composition is the 4th period, 11:15-12:00
at = lambda h, m: time.mktime((2026, 12, 8, h, m, 0, 0, 0, -1))
check("first half is writing", drawing_hand.school_directive(at(11, 20)) == "")
text = drawing_hand.school_directive(at(11, 40))
check("second half is drawing", "drawing lesson" in text and "the cat asleep" in text and "in charcoal" in text)
check("swallow no longer an example", "swallow" not in text)
check("one lesson row a day", (drawing_hand.school_directive(at(11, 41)) != "") and
      drawing_hand._LOG.read_text(encoding="utf-8").count('"lesson"') == 1)
check("the lesson's own form parses", drawing_hand.parse("I paint a picture of the tide in charcoal")[:2] == ("the tide", "in charcoal"))
check("the lesson's form reaches the draw hand", "draw" in str(literal_will.classify("I paint a picture of the tide.", "study")))
_real = drawing_hand.school_directive
drawing_hand.school_directive = lambda now=None: "LESSON"
school.current_subject = lambda now=None: "composition"
school._load = lambda: {}
check("school hands it out", school.directive() == "LESSON")
drawing_hand.school_directive = _real
os.environ["NASCENCE_DRAWING_RENDER"] = "0"
check("no render, no lesson", drawing_hand.school_directive(at(11, 40)) == "")
os.environ["NASCENCE_DRAWING_RENDER"] = "1"
os.environ["NASCENCE_DRAWING_LESSON"] = "0"
check("switch off, no lesson", drawing_hand.school_directive(at(11, 40)) == "")

env = {k: v for k, v in os.environ.items() if not k.startswith("NASCENCE_DRAWING")}
r = subprocess.run([sys.executable, "-c", "import sys;sys.path.insert(0,'.');from core import actions,drawing_hand as d;"
                    "assert 'discard_drawing' not in actions.BY_FAMILY; assert d.school_directive()==''"],
                   cwd=str(ROOT), env=env)
check("default off: no row, no lesson", r.returncode == 0)

print("FAILED: " + ", ".join(fails) if fails else "all passed")
sys.exit(1 if fails else 0)
