"""J-5734: the founder-side drawing grade row. Temp paths and a stubbed grader only; no model is called."""
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
for k in ("NASCENCE_DRAWING_GRADE", "NASCENCE_DRAWING_GRADE_SEAT"):
    os.environ.pop(k, None)

from core import drawing_grade as g  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J5734_"))
g._ART, g._LOG = tmp / "art", tmp / "drawing_log.jsonl"
g._ART.mkdir()
long_text = "a swallow over water " * 100
(g._ART / "p.json").write_text(json.dumps({"stem": "p", "subject": "the swallow", "tail": "in charcoal",
                                           "tail_source": "his"}), encoding="utf-8")
calls = []


async def stub(system, user, url):
    calls.append((user, url))
    return {"subject_present": True, "manner_followed": "yes", "surprising": False, "why": "ok"}, "gemma4:12b"


def rows():
    return [json.loads(x) for x in g._LOG.read_text(encoding="utf-8").splitlines()] if g._LOG.exists() else []


assert g.after_look("p", post=stub) is None and not rows() and not calls            # off: nothing
os.environ["NASCENCE_DRAWING_GRADE"] = "live"
assert g.after_look("p", post=stub)["outcome"] == "no_eye_record" and not calls
(g._ART / "p.eye.json").write_text(json.dumps({"perceptual_record": {"text": long_text, "observer": "qwen3.5:9b"}}),
                                   encoding="utf-8")
os.environ["NASCENCE_DRAWING_GRADE"] = "shadow"
assert g.after_look("p", post=stub)["outcome"] == "would_grade" and not calls
os.environ["NASCENCE_DRAWING_GRADE"] = "1"
r = g.after_look("p", post=stub)
assert r["outcome"] == "graded" and r["subject_present"] is True and r["manner_followed"] is None
assert long_text in calls[0][0] and calls[0][1] == g.DEFAULT_SEAT                   # whole text, default seat
assert rows()[-1]["mode"] == "grade"
os.environ["NASCENCE_DRAWING_GRADE_SEAT"] = "http://127.0.0.1:11433"                # the drawer's own lane
assert g.after_look("p", post=stub)["outcome"] == "refused_same_family" and len(calls) == 1
os.environ.pop("NASCENCE_DRAWING_GRADE_SEAT")


async def boom(system, user, url):
    raise ValueError("down")


assert g.after_look("p", post=boom)["outcome"] == "failed"
print("PASS J-5734 drawing grade")
