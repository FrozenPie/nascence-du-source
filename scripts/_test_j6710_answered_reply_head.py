"""J-6710: the fallback letter is headed as already answered; a fresh reply and the off switch keep the old heading."""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import flow_switch, peers  # noqa: E402  (core before lab_env)
sys.path.insert(1, str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402

ctx = lab_env.isolate(allow_contention=True)   # pure string test, no model
ctx.__enter__()
assert Path(peers.__file__).resolve().is_relative_to(ROOT), peers.__file__
flow_switch._SWITCH_F = Path(tempfile.mkdtemp()) / "flow_switches.json"
os.environ.pop("NASCENCE_FLOW_PEER_ANSWERED_MARK_OFF", None)
letter = "A long letter. " * 200
OLD = "which you are now answering"
for stance in ("challenge", "mixed"):
    u = peers._build_user("thread", "", letter, stance, no_reply=True)
    assert peers._ANSWERED_REPLY_HEAD in u and OLD not in u and letter.strip() in u
u = peers._build_user("thread", "", letter, "challenge")
assert OLD in u and "ALREADY" not in u
assert "ALREADY" not in peers._build_user("thread", "", "", None, no_reply=True)
os.environ["NASCENCE_FLOW_PEER_ANSWERED_MARK_OFF"] = "1"
u = peers._build_user("thread", "", letter, "challenge", no_reply=True)
assert OLD in u and "ALREADY" not in u
ctx.__exit__(None, None, None)
print("PASS")
