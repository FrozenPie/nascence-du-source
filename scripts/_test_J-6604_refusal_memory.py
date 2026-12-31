"""J-6604: the refusal-memory seed part. Offline, temp files only, no model, no lab_env; writes nothing to live data."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401
assert Path(core.__file__).resolve().parents[1] == ROOT, core.__file__
from core import flow_switch, item_recall, profile, self_ask, study_life  # noqa: E402
from nodes.idle_thought import seed_part_refusal_memory as rm  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="J-6604_"))
self_ask._LOG = TMP / "self_ask.jsonl"
rm._OFFERED = TMP / "refusal_memory_offered.jsonl"
study_life._LEDGER = TMP / "study_ledger.jsonl"
study_life._LEDGER.write_text(json.dumps({"ts": 100.0, "deed": "lamp_fill"}) + "\n", encoding="utf-8")
profile.guard_path = lambda p: p
TIN = item_recall._row("garden", "seed_tin", {"place": "garden", "history": []}, ("seed tin",), "")
item_recall.collect_items = lambda *a, **k: [TIN]
FAILS = []
LAMP = ("You turn up the wick and strike a match \u2014 nothing. The lamp is dry; it wants oil before it will burn. "
        + "And the glass is cold. " * 40)          # a long answer: it must come back whole
NOW = 100000.0


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ((" :: " + str(detail)) if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def offered():
    return rm._OFFERED.read_text(encoding="utf-8").splitlines() if rm._OFFERED.exists() else []


class State:
    cycle_id = "cyc-1"


SW = {"self_ask_record": True}
flow_switch.on = lambda name: bool(SW.get(name))
self_ask.after_hand("lamp", LAMP, "c1", now=NOW - 5 * 3600)

check("switch off: no line, nothing written", rm.seed_part_refusal_memory(State(), False, now=NOW) is None and not offered())
SW["refusal_memory"] = True
check("hold quiet: no line", rm.seed_part_refusal_memory(State(), True, now=NOW) is None and not offered())
check("a refusal under an hour old waits", rm.seed_part_refusal_memory(State(), False, now=NOW - 5 * 3600 + 600) is None)
line = rm.seed_part_refusal_memory(State(), False, now=NOW)
check("an unanswered refusal comes back", bool(line), line)
check("the world's answer is whole", line and LAMP in line)
check("my question is whole", line and "Where is the lamp oil, and how did I fill it last?" in line)
check("what my deed record held is there, with its age", line and "my last lamp fill was about a day ago counted from then" in line, line)
check("first person, sourced, age, may be wrong",
      line and line.startswith("From my own record: a few hours ago the world refused me") and line.endswith("I may be wrong about this."), line)
check("no second person outside the quoted answer", line and "you" not in line.replace(LAMP, "").lower(), line)
check("offered row written once", len(offered()) == 1 and json.loads(offered()[0])["cycle"] == "cyc-1")
check("the same row is never offered twice", rm.seed_part_refusal_memory(State(), False, now=NOW + 9000) is None and len(offered()) == 1)

# a newer refusal, then I fill the lamp: it is answered and does not come back
self_ask.after_hand("lamp", LAMP, "c2", now=NOW + 10000)
with open(study_life._LEDGER, "a", encoding="utf-8") as f:
    f.write(json.dumps({"ts": NOW + 12000, "deed": "lamp_fill"}) + "\n")
check("a refusal I met with a later deed stays quiet", rm.seed_part_refusal_memory(State(), False, now=NOW + 30000) is None and len(offered()) == 1)

# the seed tin: never handled = I did not know; handled since = answered
self_ask.after_hand("sow", "You have no seed to hand \u2014 the tin is not here.", "c3", now=NOW + 40000)
line2 = rm.seed_part_refusal_memory(State(), False, now=NOW + 40000 + 30 * 3600)
check("a refusal I could not answer says I did not know", line2 and "I did not know then." in line2 and "the tin is not here." in line2, line2)
self_ask.after_hand("sow", "You have no seed to hand \u2014 the tin is not here.", "c4", now=NOW + 200000)
TIN["history"] = [{"ts": NOW + 201000, "event": "picked_up_by_du_at_garden"}]
check("the item handled since: answered, quiet", rm.seed_part_refusal_memory(State(), False, now=NOW + 300000) is None)
TIN["history"] = []
TIN["place"] = "study"
line3 = rm.seed_part_refusal_memory(State(), False, now=NOW + 300000)
check("the item's current place is never read as an answer", bool(line3) and "study" not in line3, line3)

# fail-open
self_ask._LOG = TMP / "missing.jsonl"
check("no record: no line", rm.seed_part_refusal_memory(State(), False, now=NOW) is None)
item_recall.collect_items = lambda *a, **k: 1 / 0
self_ask._LOG = TMP / "self_ask.jsonl"
rm._OFFERED = TMP / "offered2.jsonl"
check("an error means no line and no raise", rm.seed_part_refusal_memory(State(), False, now=NOW + 300000) is None)

src = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
check("one call line in the idle thought", src.count("seed_part_refusal_memory import") == 1)
check("no new line in core/flow_switch.py for this switch", "refusal_memory" not in (ROOT / "core" / "flow_switch.py").read_text(encoding="utf-8"))
print(f"{len(FAILS)} FAILED" if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
