"""J-6269 / D-1565 (a): per-stand cap on achievement-judge asks, offline. Stub judge = the night queue itself (files in a temp
dir); no model call, no write under data/. Synthetic state: 39 stands x 21 deeds (816 items, as the live queue)."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401  (before lab_env)
from core import achieved_ask_cap as cap, achieved_night as an, commitment_ledger as cl  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="J-6269_"))
an.NIGHT_DIR = TMP / "night"
cap.STATE_PATH = TMP / "ask_cap.json"
FAILS: list = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ((" :: " + str(detail)) if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def waiting() -> int:
    return len(list(an.NIGHT_DIR.glob("*.wait.json"))) if an.NIGHT_DIR.exists() else 0


def gate(sid, n, origin="study", now=1000.0):
    c = {"id": sid, "statement": f"stand {sid}", "scope": "", "scans": 3}
    return cl._achievement_judge_gate(c, "ev", {"deed": f"deed {n} for {sid}", "origin": origin, "overlap": ["a", "b"]}, "cyc", now)


def run(stands=39, deeds=21, origins=("study",)):
    for d in range(deeds):
        for s in range(stands):
            gate(f"S{s}", d, origin=origins[d % len(origins)], now=1000.0 + d)


# flag off: old behaviour, every deed queued
os.environ.pop("NASCENCE_ACHIEVED_ASK_CAP", None)
run()
off = waiting()
check("flag off: queue grows to 39*21=819", off == 819, off)
check("flag off: no state file", not cap.STATE_PATH.exists())

# flag on: one origin -> capped at 5 per stand
for f in an.NIGHT_DIR.glob("*.json"):
    f.unlink()
os.environ["NASCENCE_ACHIEVED_ASK_CAP"] = "1"
run()
on = waiting()
check("cap on: 39 stands x 5 = 195 queued, not 819", on == 195, on)
before = on
for d in range(21, 60):                      # 39 more deeds per stand, same origin: queue must stop growing
    for s in range(39):
        gate(f"S{s}", d, now=2000.0 + d)
check("cap on: queue stops growing under more deeds", waiting() == before, waiting())
check("cap on: capped gate holds (False)", gate("S0", 999, now=3000.0) is False)
check("already-queued deed still handled (pending -> False, not re-queued)", gate("S0", 0, now=3000.0) is False and waiting() == before)

# new deed origin reopens for that stand only
check("new origin is asked", gate("S0", 1000, origin="garden", now=3100.0) is False and waiting() == before + 1)
check("other capped stand not reopened", gate("S1", 1001, now=3100.0) is False and waiting() == before + 1)

# 168 h: window reopens
check("after 168h a capped stand is asked again", gate("S1", 1002, now=1000.0 + cap.WINDOW_S + 5000) is False and waiting() == before + 2)
check("held count recorded", cap._load(cap.STATE_PATH)["S2"]["held"] > 0)

# failure fail-open: unreadable state
cap.STATE_PATH.write_text("{not json", encoding="utf-8")
check("unreadable state -> starts empty, asks", gate("S50", 1, now=5000.0) is False and waiting() == before + 3)

print("FAILED: %s" % FAILS if FAILS else "ALL OK")
sys.exit(1 if FAILS else 0)
