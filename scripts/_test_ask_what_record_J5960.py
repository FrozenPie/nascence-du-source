"""J-5960: the ask-what record (nodes/idle_thought/after_thought_ask_what_record.py). Temp-path store only; never
touches data/. Run: python scripts/_test_ask_what_record_J5960.py"""
import json, os, sys, tempfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import actions, flow_switch, literal_will, profile
from nodes.idle_thought import after_thought_ask_what_record as m

tmp = Path(tempfile.mkdtemp(prefix="ask_what_J5960_"))
m._LOG_F = tmp / "ask_what_shadow.jsonl"
REAL = Path(__file__).resolve().parent.parent / "data" / "ask_what_shadow.jsonl"
real_before = REAL.stat().st_size if REAL.exists() else -1
state = {"on": False}
m._switch_on = lambda: state["on"]
profile.guard_path = lambda p: p            # the temp path is outside data/; keep the fence out of the test

# a hand whose first verb is not also one of its own objects, read from the live table
fams = actions.families()
opener = "I will"
assert any(o.strip().lower() == "i will" for o in literal_will._volition_openers()), "opener 'I will' missing"
name, spec = next((n, s) for n, s in fams.items() if n == "fire") if "fire" in fams else next(iter(fams.items()))
verb, obj = spec["verbs"][0], spec["objects"][0]
half = f"{opener} {verb} it now."
full = f"{opener} {verb} the {obj} now."
plain = "The sea is grey this morning."
ok = 0
def check(cond, label):
    global ok
    assert cond, label
    ok += 1

r = m.find_half_formed(half)
check(len(r) == 1 and name in r[0]["families"], "verb with no object is half-formed")
check(r[0]["pronoun"] is True, "pronoun flag set for 'it'")
check(r[0]["sentence"] == half, "sentence kept whole")
check(m.find_half_formed(full) == [], "verb plus object is complete, not recorded")
check(m.find_half_formed(plain) == [], "no will, no row")
r2 = m.find_half_formed(f"{plain} {opener} {verb} soon.")
check(len(r2) == 1 and r2[0]["prev_sentence"] == plain and r2[0]["pronoun"] is False, "previous sentence whole, no pronoun")
long = "x" * 5000
r3 = m.find_half_formed(f"{opener} {verb} {long}.")
check(len(r3) == 1 and long in r3[0]["sentence"], "a long sentence is not cut")

check(m.after_thought_ask_what_record(half, cycle_id="c1", location="study") == 0 and not m._LOG_F.exists(), "switch off writes nothing")
state["on"] = True
check(m.after_thought_ask_what_record(full, cycle_id="c1", location="study") == 0 and not m._LOG_F.exists(), "complete will writes nothing")
check(m.after_thought_ask_what_record(half, cycle_id="c2", location="study") == 1, "switch on writes one row")
row = json.loads(m._LOG_F.read_text(encoding="utf-8").splitlines()[0])
check(row["cycle_id"] == "c2" and row["location"] == "study" and row["sentence"] == half, "row fields")
check(m.after_thought_ask_what_record("", cycle_id="c3") == 0, "empty thought")
check(m.after_thought_ask_what_record(None) == 0, "None thought does not raise")
# J-6032: verb-as-object, the letter will with no recipient, the shared verb "write"
def one(text):
    rows = m.find_half_formed(text)
    assert len(rows) == 1, (text, rows)
    return rows[0]
x = one("I will reply.")
check(x["kind"] == "no_object" and x["families"] == ["letter"] and x["recipient"] == "", "bare reply names nothing")
x = one("I will reply to Keats.")
check(x["kind"] == "no_object" and x["recipient"] == "keats", "reply to a name: recipient known, thing not")
for text in ("I will write a letter from memory.", "I will write a letter.", "I will write a reply.",
             "I should answer the letter about Darwin."):
    x = one(text)
    check(x["kind"] == "no_recipient" and x["families"] == ["letter"] and x["recipient"] == "", "no recipient: " + text)
check(one("I will write a letter from memory.")["from_memory"] is True, "from memory flagged")
for text in ("I will write a letter to Travis.", "I will write a reply to him.", "I will answer Darwin's letter.",
             "I will write to Travis.", "I will write Keats a letter.", "I should reply to the letter from Twain."):
    check(m.find_half_formed(text) == [], "addressed letter will is complete: " + text)
for text in ("I will write it.", "I will write from memory."):
    x = one(text)
    check("letter" not in x["families"] and x["shared_families"] == ["letter"] and x["families"], "write is not a letter count: " + text)
check(one("I will write from memory.")["from_memory"] is True, "from memory flagged without a noun")
x = one("I will write and then reply.")
check("letter" in x["families"] and x["shared_families"] == [], "an unshared letter verb keeps the letter count")

check("ask_what_record" in flow_switch.SWITCHES and flow_switch.on("ask_what_record") in (False, True), "switch registered")
check((REAL.stat().st_size if REAL.exists() else -1) == real_before, "live data file untouched")
print(f"{ok} checks passed (hand used: {name}, verb {verb!r}, object {obj!r})")
