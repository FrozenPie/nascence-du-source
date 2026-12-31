import os, sys, tempfile, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core
assert str(Path(core.__file__).resolve()).startswith(str(Path(__file__).resolve().parent.parent)), core.__file__
from nodes.idle_thought import after_thought_capture_system_text as m
d = Path(tempfile.mkdtemp()); p = d / "cap.jsonl"
os.environ.pop("NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT", None)
assert m.after_thought_capture_system_text("x", mid_thread=False, wandering=True, path=p) is False and not p.exists()
os.environ["NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT"] = "1"
assert m.after_thought_capture_system_text("x", mid_thread=True, wandering=True, path=p) is False
big = "line\n" * 5000
for i in range(45):
    assert m.after_thought_capture_system_text(big + str(i), mid_thread=False, wandering=False, cycle_id=str(i), path=p)
rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()]
assert len(rows) == 40 and rows[0]["cycle"] == "5" and rows[-1]["system_prompt"] == big + "44", len(rows)
print("OK")
