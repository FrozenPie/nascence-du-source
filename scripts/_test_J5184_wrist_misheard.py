"""J-5184: the one-time misheard-name repair. Temp store only. Run: python scripts/_test_J5184_wrist_misheard.py"""
import json, os, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["NASCENCE_WRIST_DEVICE"] = "live"
os.environ.pop("NASCENCE_WRIST_MISHEARD", None)
from core import wrist_device as wd, wrist_interview as wi, wrist_misheard as wm  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J5184_"))
wd._F, wd._LOG = tmp / "wrist_device.json", tmp / "log.jsonl"


def state(name="or watch light"):
    return {"status": "worn", "setup": {"done": False, "done_ts": None, "answers": {"name": name, "talk": None},
                                        "trigger": None, "prompt": None}}


d = state()
assert not wm.repair_misheard_name(d, "live") and d == state() and not wd._F.exists()   # flag off
os.environ["NASCENCE_WRIST_MISHEARD"] = "1"
assert not wm.repair_misheard_name(state(), "shadow")
assert not wm.repair_misheard_name(state("Echo"), "live")
d = state()
assert wm.repair_misheard_name(d, "live")
saved = json.loads(wd._F.read_text(encoding="utf-8"))["setup"]
assert saved["answers"]["name"] is None and wm.LINE in saved["prompt"]["text"]
assert not wi.boundary_problems(saved["prompt"]["text"])
assert wi.scene_clause(d, "live") == saved["prompt"]["text"]
assert not wm.repair_misheard_name(d, "live")   # once
print("PASS J-5184")
