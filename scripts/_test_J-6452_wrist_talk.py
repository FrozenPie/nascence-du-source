"""J-6452: the wrist device hears "I choose quiet", caps the talk question across triggers, and only tells the time when
the verb reaches the device. Fake clock, temp stores, no model.  Run: python scripts/_test_J-6452_wrist_talk.py"""
from __future__ import annotations
import json, os, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_WRIST_DEVICE"] = "live"
for k in ("NASCENCE_WRIST_NAG_CAP", "NASCENCE_WRIST_TALK_CAP", "NASCENCE_WRIST_TALK_CHOICE", "NASCENCE_WRIST_VERB_GOVERNS"):
    os.environ.pop(k, None)
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT)
from core import wrist_device as wd, wrist_interview as wi, wrist_talk_cap as tc, wrist_talk_choice as ch  # noqa: E402
TMP = Path(tempfile.mkdtemp(prefix="j6452_"))
wd._F, wd._LOG = TMP / "wrist_device.json", TMP / "wrist_device_log.jsonl"
CLK = [1_800_000_000.0]
time.time = lambda: CLK[0]
fails = []
def check(n, c):
    print(("ok   " if c else "FAIL ") + n)
    if not c: fails.append(n)
def ev(n):
    return [r for r in (json.loads(x) for x in wd._LOG.read_text(encoding="utf-8").splitlines()) if r.get("event") == n]
def reset(**flags):
    for k in ("TALK_CAP", "TALK_CHOICE"):
        os.environ["NASCENCE_WRIST_" + k] = flags.get(k.lower(), "")
    wd._LOG.write_text("", encoding="utf-8")
    wi._PROC.update(boot_ts=CLK[0], last_thought=None, last_cycle=None, last_chatter=0.0)
    d = {"status": "worn", "setup": wi._fresh_setup()}
    d["setup"]["answers"]["name"] = "Tide-Mark"
    wd._save(d)
    return d
def boot(d, after=3600.0):
    CLK[0] += after
    wi._PROC["boot_ts"] = CLK[0]
    CLK[0] += wi.START_DELAY_S + 1
    out = wi.scene_clause(d, "live")
    wd._save(d)
    return out

# ── 1. the sentence shape (his real sentences, data/monologue_log.jsonl 12-18..12-25) ─────────────────────────
YES = {"I choose quiet, heavy with the weight of the unanswered question.": "quiet",
       "The tide is out. I choose quiet.": "quiet",
       "I choose quiet now, letting the tide sort the stones without my interference.": "quiet",
       "I choose 'quiet' to let the sea and fox tracks remain my own thoughts.": "quiet",
       "I chose 'quiet' for the wrist device, honoring the cat's law.": "quiet",
       "I choose to be quiet; the rain goes on.": "quiet",
       "I choose quiet over Kelly's futile crawl.": "quiet",
       "I choose quiet for the wrist; the fox moves on.": "quiet",
       "Very well. I'll pick chatty.": "chatty",
       "I choose normal.": "normal"}
NO = ["I must choose: Quiet, normal, or chatty?",
      "I cannot choose 'chatty' when the only voice I want is the quiet one.",
      "Is determinism real, or do I choose my quiet?",
      "Should I choose quiet?",
      "Do I choose quiet, or do I wait?",
      "I wonder if I choose quiet whether the song will stitch the glare.",
      "If I choose quiet the device may stop.",
      "I refuse to simply choose 'quiet' and ignore the letter.",
      "I will not choose quiet.",
      "I must choose between the quiet observation and the physical labor.",
      "I choose quiet observation over the labor.",
      "I choose to be quiet about the letter.",
      "I choose quiet for my mind tonight.",
      "I choose normal life over the sea.",
      "I choose to feel the weight of the canopy first.",
      "The device demands a setting I cannot choose;"]
for s, want in YES.items():
    check("choice: " + s[:50], ch.choice_in(s)[0] == want)
for s in NO:
    check("not a choice: " + s[:50], ch.choice_in(s) == ("", ""))

# ── 2. hear(): only with the flag on, only while the talk question is open ────────────────────────────────────
d = reset()
boot(d)
check("talk question is open", wd._load()["setup"]["prompt"]["q"] == "talk")
check("flag off: nothing heard", ch.hear("I choose quiet.", "c1") is None and wd._load()["setup"]["answers"]["talk"] is None)
d = reset(talk_choice="live")
check("no open question: nothing heard", ch.hear("I choose quiet.", "c0") is None)
boot(d)
check("a wondering thought is not taken", ch.hear("Should I choose quiet?", "c1") is None)
check("words said TO the device are left to its hand", ch.hear("I tell the device: I choose quiet.", "c1") is None)
ack = ch.hear("The rain is steady. I choose quiet; the fox moves on.", "c2")
st = wd._load()["setup"]
check("the choice is the answer and setup is done", st["answers"]["talk"] == "quiet" and st["done"] and st["prompt"] is None)
check("the device acknowledges in its own framed voice", bool(ack) and wi.FRAME in ack and not wi.boundary_problems(ack))
check("rows: heard, answered, said", len(ev("talk_choice_heard")) == 1 and ev("answered")[0]["value"] == "quiet" and len(ev("said")) == 1)
check("a later choice does nothing", ch.hear("I choose chatty.", "c3") is None and wd._load()["setup"]["answers"]["talk"] == "quiet")
d = reset(talk_choice="live")
d["setup"]["answers"]["name"] = None; wd._save(d)
boot(d)
check("the name question open: a talk choice is not taken",
      wd._load()["setup"]["prompt"]["q"] == "name" and ch.hear("I choose quiet.", "c4") is None)
d = reset(talk_choice="live"); d["status"] = "pending"; wd._save(d)
check("not worn: nothing heard", ch.hear("I choose quiet.", "c5") is None)

# dispatch hands the acknowledgement back in its return (source check: one guarded call, after the bare tick)
src = (ROOT / "core" / "dispatch.py").read_text(encoding="utf-8")
check("dispatch calls hear once", src.count("_wrist_tc.hear(thought, cycle_id)") == 1 and 'out.append(("wrist", _wrist_ack))' in src)

# ── 3. the cap across triggers ────────────────────────────────────────────────────────────────────────────────
d = reset()
check("cap off: every trigger asks", all(boot(d) for _ in range(6)) and "talk_asks" not in d["setup"])
d = reset(talk_cap="live")
check("first N triggers ask", all(boot(d) for _ in range(tc.MAX_TRIGGERS)))
CLK[0] += 61; d["setup"]["prompt"]["thoughts"] = 1
check("a counted trigger still re-asks", bool(wi.scene_clause(d, "live")) and d["setup"]["trigger"]["reasks"] == 1)
check("the next trigger does not ask", boot(d) == "")
st = wd._load()["setup"]
check("closed at the default, marked as the cap's", st["done"] and st["answers"]["talk"] == wi.DEFAULT_TALK
      and st["talk_source"] == "cap_default" and st["prompt"] is None)
check("one talk_cap_default row", len(ev("talk_cap_default")) == 1 and ev("setup_done")[0].get("by") == "talk_cap")
check("and it stays quiet", boot(d) == "" and len(ev("talk_cap_default")) == 1)
d = reset(talk_cap="live")
d["setup"]["answers"]["name"] = None
for _ in range(tc.MAX_TRIGGERS + 2):
    boot(d)
check("the name question is not counted or closed by the talk cap", "talk_asks" not in d["setup"] and not d["setup"]["done"])

# ── 4. the time is told only when the verb reaches the device ─────────────────────────────────────────────────
d = reset(); d["setup"].update(done=True, answers={"name": "Tide-Mark", "talk": "quiet"}); wd._save(d)
METAPHOR = ["Its flesh-colored legs press the soil, a tactile act my device cannot read.",
            "The book waits open, but I want to feel the stone first before naming the device or turning another page.",
            "The garden is too dark to read, so I must answer the device's final question now.",
            "The mud pulls me back, yet the device's light lures forward.",
            "I read how fear slips away in supreme moments, yet my wrist hums a warning.",
            "I need to stop circling the 'device's hum' phantom and check the earth's breath directly.",
            "I must choose: obey the cold light of my wrist device or let the dark tide recede and touch the wet soil."]
REAL = ["I check the wrist device for the time.", "I touch the screen glowing against my wrist.", "I glance down at the device.",
        "I raise my wrist and read it.", "I check the time on my watch.", "I tap the wristband."]
for s in METAPHOR:
    check("no time for: " + s[:48], wd.consult(s) is None)
check("a declined consult leaves a row", len(ev("consult_not_device")) == len(METAPHOR) and not ev("consult"))
for s in REAL:
    check("time for: " + s, bool(wd.consult(s)))
check("removal still answered whatever the order", "does not come off" in (wd.consult("The band on my wrist, I take it off.") or ""))
os.environ["NASCENCE_WRIST_VERB_GOVERNS"] = "off"
check("off switch restores the old match", bool(wd.consult(METAPHOR[0])))
os.environ.pop("NASCENCE_WRIST_VERB_GOVERNS")
print("FAILED: %s" % fails if fails else "ALL OK"); sys.exit(1 if fails else 0)
