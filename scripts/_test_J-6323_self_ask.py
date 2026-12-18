"""J-6323: self-asking S1 record-only rows. Offline, temp files only; run from a throwaway worktree."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core  # noqa: E402,F401
from core import flow_switch, hands, item_recall, profile, self_ask, study_life  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="J-6323_"))
self_ask._LOG = TMP / "self_ask.jsonl"
study_life._LEDGER = TMP / "study_ledger.jsonl"
study_life._LEDGER.write_text(json.dumps({"ts": 100.0, "deed": "lamp_fill"}) + "\n", encoding="utf-8")
profile.guard_path = lambda p: p
ITEMS = [item_recall._row("garden", "seed_tin", {"place": "garden", "history": []}, ("seed tin",), "")]
item_recall.collect_items = lambda *a, **k: ITEMS
FAILS = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ((" :: " + str(detail)) if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def rows():
    return [json.loads(l) for l in self_ask._LOG.read_text(encoding="utf-8").splitlines()] if self_ask._LOG.exists() else []


flow_switch.on = lambda name: False
hands.fired("lamp", "You strike a match. The lamp is dry.", "c1")
check("switch off: nothing written", rows() == [])
flow_switch.on = lambda name: name == "self_ask_record"
hands.fired("lamp", "You turn up the wick and strike a match. The lamp is dry; it wants oil before it will burn.", "c2")
r = rows()
check("lamp refusal: one row, my own fill deed answers", len(r) == 1 and r[0]["known"] and r[0]["answer"][0]["deed"] == "lamp_fill", r)
hands.fired("sow", "You have no seed to hand \u2014 the tin is not here.", "c3")
r = rows()
check("tin never handled: I do not know, current place not read", len(r) == 2 and r[1]["answer"] == "I do not know", r)
ITEMS[0]["history"] = [{"ts": 50.0, "event": "set_down_by_du_at_wood"}]
hands.fired("sow", "You have no seed to hand \u2014 the tin is not here.", "c4")
r = rows()
check("tin handled: the deed and its age", r[-1]["answer"][0]["place"] == "wood" and r[-1]["answer"][0]["source"] == "deed", r[-1])
hands.fired("gather", "You go down the strand.", "c5")
check("an ordinary answer writes nothing", len(rows()) == 3)
print(f"{len(FAILS)} FAILED" if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
