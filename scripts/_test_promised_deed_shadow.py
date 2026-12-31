"""J-5192: offline test for core/promised_deed_shadow.py. Temp-path stores only; no model, no live write."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()
import json, tempfile, pathlib
from core import promised_deed_shadow as pds
from core import conversational_action as ca

d = pathlib.Path(tempfile.mkdtemp()); log = d / "pds.jsonl"; fl = d / "founder.jsonl"
fl.write_text(json.dumps({"cycle_id": "c1", "human": "Here are the matches, strike one."}) + "\n", encoding="utf-8")
ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); ok += bool(cond)
    if not cond: raise SystemExit(1)

r = pds.shadow_after_reply("I take the match. I strike it against the rough stone. Let the smoke rise.", "c1", "study", log_path=log, founder_log=fl)
check("narration fires", r and r["claims"] and r["version"] == 2)
check("travis_offered read from founder log", "matches" in r["travis_offered"])
check("row appended", len(log.read_text(encoding="utf-8").splitlines()) == 1)
check("firm promise fires", pds.shadow_after_reply("I will ascend from this calm shore to the shelves above.", "c2", "", travis_text="", log_path=log))
for t in ("I will sit here in the quiet, watching the tide.", "I will not go to the shelves.", "When I reach for a shell, I feel it.",
          "I will show you this other tongue. Here it is.", "Short."):
    check("no fire: " + t[:30], pds.shadow_after_reply(t, "c3", "", travis_text="", log_path=log) is None)
# v2 (D-1540, J-6222): use-to-draw, calling by name, trailing if
def fires(text, travis=""):
    return [(c["form"], c["verb"]) for c in pds.detect(text, travis)]
for t in ("I will use the new hand you gave me to draw the hermit crab you mentioned.",
          "I will use the charcoal, the one by the hearth, to sketch a heron.",
          "I will call Smoke-Root now.", "I will call to her by name.", "Let me call her.", "I speak her name, clear and soft against the glass. Smoke_Root lifts her ear.",
          "I will light the lamp even if the rain comes.", "I will go to the shelves to see if the book is there.",
          "I will water the bed, and if it rains I shall rest."):
    check("v2 fires: " + t[:40], fires(t))
check("v2 use-to records the deed verb", fires("I will use the new hand to draw the crab.") == [("promise", "draw")])
for t in ("I will light the lamp if it needs oil.", "I will go to the garden if the bed thirsts.",
          "I will call Smoke-Root if she is close.", "I will use the new hand to draw the crab if you wish.",
          "I will not call her.", "I will call her a teacher.", "I will call it home.", "I will call you Travis.",
          "I will say your name.", "When I call her name she comes.", "I will use this moment to draw the boundary between us.",
          "I will use the new hand to draw closer to you.", "I will not use the hand to draw the crab."):
    check("v2 no fire: " + t[:40], not fires(t))
marks = (d / "pds_loaded.jsonl").read_text(encoding="utf-8").splitlines()
check("one load marker per process per log, version 2", len(marks) == 1 and json.loads(marks[0])["version"] == 2)
before = log.read_text(encoding="utf-8")
pds.PROMISED_DEED_SHADOW = False
check("flag off", pds.shadow_after_reply("I will ascend from this calm shore to the shelves above.", "c4", log_path=log) is None and log.read_text(encoding="utf-8") == before)
pds.PROMISED_DEED_SHADOW = True
check("never raises", pds.shadow_after_reply(None) is None and pds.shadow_after_reply("I will ascend to the shelves.", "x", log_path=d / "nodir" / "\0bad") is None)
# after_reply wiring: the shadow runs, a crashing shadow does not break after_reply, real logs redirected
ca._LOG = d / "ca.jsonl"; pds._LOG = d / "pds2.jsonl"; pds._FOUNDER_LOG = fl
ca.CONVERSATIONAL_DISPATCH_LIVE = False
ca.after_reply("I will ascend from this calm shore to the shelves above.", "c5")
check("after_reply wired to shadow", (d / "pds2.jsonl").exists())
def boom(*a, **k): raise RuntimeError("x")
pds.shadow_after_reply = boom
check("crashing shadow swallowed", ca.after_reply("I will ascend from this calm shore to the shelves above.", "c6") is None)
print("ALL PASS", ok)
