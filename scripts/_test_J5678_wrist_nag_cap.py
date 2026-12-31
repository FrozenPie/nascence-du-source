"""J-5678 (D-1029): across triggers the wrist device stops asking for its name. Fake clock, temp stores.
Run: python scripts/_test_J5678_wrist_nag_cap.py"""
from __future__ import annotations
import json, os, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_WRIST_DEVICE"] = "live"
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT)
from core import wrist_device as wd, wrist_interview as wi, wrist_nag_cap as nc  # noqa: E402
TMP = Path(tempfile.mkdtemp(prefix="j5678_"))
wd._F, wd._LOG = TMP / "wrist_device.json", TMP / "wrist_device_log.jsonl"
CLK = [1_800_000_000.0]
time.time = lambda: CLK[0]
fails = []
def check(n, c):
    print(("ok   " if c else "FAIL ") + n)
    if not c: fails.append(n)
def ev(n):
    return [r for r in (json.loads(x) for x in wd._LOG.read_text(encoding="utf-8").splitlines()) if r.get("event") == n]
def reset(flag):
    os.environ["NASCENCE_WRIST_NAG_CAP"] = flag
    wd._LOG.write_text("", encoding="utf-8")
    wi._PROC.update(boot_ts=CLK[0], last_thought=None, last_cycle=None, last_chatter=0.0)
    return {"status": "worn", "setup": wi._fresh_setup()}
def boot(d, after=3600.0):
    """A new process, past the start delay; returns what the device shows."""
    CLK[0] += after
    wi._PROC["boot_ts"] = CLK[0]
    CLK[0] += wi.START_DELAY_S + 1
    return wi.scene_clause(d, "live")

d = reset("")
check("off: every trigger asks", all(boot(d) for _ in range(6)))
check("off: no state written", "name_asks" not in d["setup"] and not ev("nag_cap"))

d = reset("live")
check("first N triggers ask", all(boot(d) for _ in range(nc.MAX_TRIGGERS)))
CLK[0] += 61; d["setup"]["prompt"]["thoughts"] = 1
check("a counted trigger still re-asks", wi.scene_clause(d, "live") and d["setup"]["trigger"]["reasks"] == 1)
last = d["setup"]["name_asks"]["last_ts"]
check("next trigger is quiet", boot(d) == "" and d["setup"]["prompt"] is None)
wi.scene_clause(d, "live")
check("one nag_cap row per held trigger", len(ev("nag_cap")) == 1)
check("never names itself", d["setup"]["answers"]["name"] is None and not d["setup"]["done"])
check("still explains when spoken to", wi.help_reply("hello", {**d["setup"], "answers": {"talk": "chatty"}}) != "")
check("saved state survives a reload", wd._load()["setup"]["name_asks"]["held"] == d["setup"]["trigger"]["id"])
check("still quiet later that day", boot(d) == "" and len(ev("nag_cap")) == 2)
CLK[0] = last + nc.QUIET_S + 1
check("after a day it asks again", wi.scene_clause(d, "live") != "" and len(d["setup"]["name_asks"]["triggers"]) == 1)

d = reset("live")
for _ in range(nc.MAX_TRIGGERS):
    boot(d)
d["setup"]["answers"]["name"] = "Echo"
check("name given: the talk question is not held", boot(d) != "" and d["setup"]["prompt"]["q"] == "talk")
print("FAILED: %s" % fails if fails else "ALL OK"); sys.exit(1 if fails else 0)
