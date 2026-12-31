"""D-1721 (J-6740): the commitment reader swap. Temp stores only; no model call.
  [1] switch off: old reading, row differs only by `commitment_old`
  [2] switch on: follow-through, no arousal step, no trend; setpoint under 3 resolved
  [3] switch back off: old reading, no arousal step
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core
from core import flow_switch, homeostasis as hs, need_readers_shadow as nrs

assert Path(core.__file__).resolve().is_relative_to(ROOT)
FAIL = []
KEY = "commitment_integrity"


def check(name, ok):
    print(("  ok   " if ok else "  FAIL ") + name)
    if not ok:
        FAIL.append(name)


def switch(value):
    os.environ["NASCENCE_FLOW_COMMITMENT_FOLLOW_THROUGH_LIVE"] = value


with tempfile.TemporaryDirectory() as d:
    tmp = Path(d)
    hs._DATA, hs._STATE, hs._LOG = tmp, tmp / "state.json", tmp / "rows.jsonl"
    nrs._DATA = tmp
    nrs.INTENTIONS_LOG, nrs.FOUNDER_LOG, nrs.LETTERS = tmp / "int.jsonl", tmp / "f.jsonl", tmp / "l.jsonl"
    flow_switch._SWITCH_F = tmp / "flow_switches.json"
    # the other readers are held constant and the side logs are off: only commitment moves in this test
    for k in ("coherence", "relational_warmth", "novelty", "vitality"):
        hs._READERS[k] = lambda: 0.9
    hs.read_vitality_v2 = lambda *a, **k: None
    import core.relational_select as rsel
    rsel.after_beat_relational = lambda *a, **k: None
    (tmp / "commitment_active.json").write_text(json.dumps([{"load_bearing": True}] * 4), encoding="utf-8")
    now = time.time()
    events = ["done"] + ["lapsed"] * 3
    nrs.INTENTIONS_LOG.write_text("".join(json.dumps({"ts": now - 100, "event": e}) + "\n" for e in events),
                                  encoding="utf-8")

    print("[1] switch off")
    switch("0")
    hs.tick()
    off = hs.tick()
    check("old reading, commitment_old beside it", off["variables"][KEY] == 1.0 and off["commitment_old"] == 1.0)
    check("no arousal", off["arousal"] == 0.0)

    print("[2] switch on")
    switch("1")
    on = hs.tick()
    check("follow-through 0.25, old kept", on["variables"][KEY] == 0.25 and on["commitment_old"] == 1.0)
    check("no arousal step, no naive or causal error", on["arousal"] == on["naive_err"] == on["causal_err"] == 0.0)
    check("forecast is the new reading", on["predicted_next"][KEY] == 0.25)
    check("shortfall in the drive", on["per_drive"][KEY] == round(1.1 * 0.2 ** 2, 5))
    again = hs.tick()
    check("second tick stays still", again["arousal"] == 0.0 and again["predicted_next"][KEY] == 0.25)
    nrs.INTENTIONS_LOG.write_text(json.dumps({"ts": time.time() - 5, "event": "done"}) + "\n", encoding="utf-8")
    few = hs.tick()
    check("under 3 resolved: the setpoint", few["variables"][KEY] == 0.45)
    check("a real move after the flip is scored", few["arousal"] > 0)

    print("[3] switch back off")
    switch("0")
    back = hs.tick()
    check("old reading, no arousal step", back["variables"][KEY] == 1.0 and back["arousal"] == 0.0)

print("FAILED: %s" % FAIL if FAIL else "ALL PASS")
sys.exit(1 if FAIL else 0)
