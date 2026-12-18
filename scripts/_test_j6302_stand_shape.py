"""J-6302: stand shape tags, record only. Isolated empty db, no model. Run: python scripts/_test_j6302_stand_shape.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import creation_facts_detail as cfd, flow_switch  # noqa: E402  (core BEFORE lab_env)
from core.memory import store  # noqa: E402
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402

with lab_env.isolate(db="empty"):
    flow_switch.on = lambda n: False
    cfd.stand_shape("s0", "I will mend the net.", "I will mend the net.")
    assert cfd.read("stand", "s0") == {}, "off must write nothing"
    flow_switch.on = lambda n: n == "creation_facts"
    cfd.stand_shape("s1", "I will mend the net.", "The tide turns. I will  mend the net, then rest.")
    assert cfd.read("stand", "s1") == {"made_by": "idle_scan", "claim_status": "said_untested",
                                        "form": "first_person_plan", "words": "own_verbatim"}, cfd.read("stand", "s1")
    cfd.stand_shape("s2", "Patience is a form of care", "I keep waiting and that is how I care.")
    got = cfd.read("stand", "s2")
    assert got["words"] == "scanner_wording" and got["form"] == "no_first_person", got
    cfd.stand_shape("s3", "The sea is my teacher", "")
    got = cfd.read("stand", "s3")
    assert got["form"] == "first_person_other" and "words" not in got, got
print("ALL PASS")
