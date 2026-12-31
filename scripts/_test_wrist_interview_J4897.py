"""J-4897 / wrist device Phase B (setup interview + teaching) and B2 (founder notices): core/wrist_interview.py,
core/wrist_notices.py, scripts/wrist_notice.py, the dispatch tick and the `wrist` row's speech verbs.

Everything runs on a FAKE CLOCK against temp-dir stores; nothing here touches data/ (the real files are hashed before and after).
The flag-OFF and no-state-read checks run in subprocesses. Run: python scripts/_test_wrist_interview_J4897.py"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for _k, _v in (("NASCENCE_WRIST_DEVICE", "live"), ("NASCENCE_CODE_HAND", "live"), ("NASCENCE_DRAWING_HAND", "1"),
               ("NASCENCE_DRAWING_RENDER", "1")):
    os.environ[_k] = _v
os.environ.pop("NASCENCE_WEB_HAND", None)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import core  # noqa: E402,F401  (before anything that could repoint sys.path)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import actions, literal_will, wrist_device as wd, wrist_interview as wi, wrist_notices as wn  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="wrist_interview_test_"))
wd._F, wd._LOG, wn._F = TMP / "wrist_device.json", TMP / "wrist_device_log.jsonl", TMP / "wrist_notices.jsonl"
_LIVE = Path(r"C:\Nascence") / "data"
_WATCH = sorted({b / n for b in (ROOT / "data", _LIVE) for n in ("wrist_device.json", "wrist_device_log.jsonl", "wrist_notices.jsonl")})


def _fp():
    return {str(p): (hashlib.sha1(p.read_bytes()).hexdigest() if p.exists() else None) for p in _WATCH}


BEFORE = _fp()
fails = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ("" if cond or not detail else f"   ({detail})"))
    if not cond:
        fails.append(name)


# ── a fake clock ──
CLK = [1_800_000_000.0]
time.time = lambda: CLK[0]


def adv(s):
    CLK[0] += s


def put(**kw):
    wd._F.write_text(json.dumps(kw), encoding="utf-8")


def stt():
    return json.loads(wd._F.read_text(encoding="utf-8"))


def setup():
    return stt().get("setup") or {}


def rows():
    return [json.loads(x) for x in wd._LOG.read_text(encoding="utf-8").splitlines()] if wd._LOG.exists() else []


def events(name):
    return [r for r in rows() if r.get("event") == name]


def sc():
    return wd.scene_clause()


def reboot():
    """A new process: a new boot time, no thought history."""
    wi._PROC.update(boot_ts=CLK[0], last_thought=None, last_cycle=None, last_chatter=0.0)


def fresh(**kw):
    wd._LOG.write_text("", encoding="utf-8")
    wn._F.write_text("", encoding="utf-8")
    wi._SHADOW.clear()
    wn._SEEN.clear()
    wd._SHADOW_SEEN.clear()
    put(status="worn", shown=wd.MAX_SHOWINGS, last_shown_ts=CLK[0], **kw)
    reboot()


def spoken(line):
    return wi.FRAME in (line or "")


# ═══ 0. registry and grammar ═══
a = actions.BY_FAMILY.get("wrist")
check("wrist family still declared and bound", bool(a and a.binds == "mod:wrist_device:consult"))
check("wrist row carries the speech verbs", all(v in a.verbs for v in ("tell", "answer", "say", "reply", "respond")))
for s in ("I tell the device my name for it: Spark.", "I say to the wrist device, 'I will call you Spark.'",
          "I answer the device: call yourself Spark.", "I reply to the wrist device, quiet please."):
    fam = [c["family"] for c in literal_will.classify(s, "", location="study") if c.get("verdict") == "DEED"]
    check(f"DEED wrist: {s!r}", "wrist" in fam)
check("address() sees a speech verb reaching the device noun", wi.address("I say to the wrist device, chatty.") == ("wrist device", "chatty."))
check("'I say to myself I will watch the tide' is no address", wi.address("I say to myself that I will watch the tide.") is None)
check("'I tell Travis about the watch I found' is no address", wi.address("I tell Travis about the watch I found.") is None)

# ═══ 1. parsing his answers ═══
for said, want in (("I will call you Spark.", "Spark"), ("Spark", "Spark"), ("my name for you is Pip Brave", "Pip Brave"),
                   ("'Tick Tock'", "Tick Tock"), ("call yourself Ember please", "Ember"), ("the little one", "little one")):
    check(f"parse_name({said!r}) -> {want!r}", wi.parse_name(said) == want, wi.parse_name(said))
check("parse_name of nothing / filler is ''", wi.parse_name("") == "" and wi.parse_name("please, um") == "")
# J-5151 (F-5977): a question or a wish of his own is not speech to the device, and leftover words are not a name
_Q1127 = "Do I answer the device now, or do I watch the light on the shutters first?"
check("J-5151: the 11-27 sentence is no answer", wi.address(_Q1127) is None and wi.naming_address(_Q1127) is None)
for said in ("Should I tell the watch its name?", "I wonder whether to answer the device.", "I want to answer the device.",
             "I might answer the device later.", "I could answer the device now.", "I will not answer the device."):
    check(f"J-5151: no address in {said!r}", wi.address(said) is None, wi.address(said))
for said in ("Should I call the band Echo?", "Should I call the band 'Echo'?", "Whether I call the band Echo or Pip."):
    check(f"J-5151: no naming in {said!r}", wi.naming_address(said) is None, wi.naming_address(said))
for said, hear, want in (("I tell the device its name is Echo", wi.address, "Echo"), ("I answer the device: Pip", wi.address, "Pip"),
                         ("I will call this device Echo", wi.naming_address, "Echo")):
    got = hear(said)
    check(f"J-5151: still accepted {said!r}", bool(got) and wi.parse_name(got[1]) == want, got)
for said in ("now, or do I watch the light on the shutters first?", "or watch light", "later", "the light on the shutters moves"):
    check(f"J-5151: no name made from {said!r}", wi.parse_name(said) == "", wi.parse_name(said))
check("a name is capped", len(wi.parse_name("Supercalifragilisticexpialidocious")) <= wi.ANSWER_CAP)
for said, want in (("chatty", "chatty"), ("be quiet", "quiet"), ("normal, I think", "normal"), ("a lot please", "chatty"),
                   ("hmm, whatever you like", "")):
    check(f"parse_talk({said!r}) -> {want!r}", wi.parse_talk(said) == want, wi.parse_talk(said))
# J-5650 (F-6574): thoughts that mention answering are not speech to the device, and never pick a talk level by default
for said in ("I let the glow settle the room before I answer the device.", "I am here, ready to answer this small device.",
             "I feel a quiet resolve: to answer the band not with words, but by naming the deed I do next.",
             "I feel pulled between answering the device's query and watching the rain.",
             "Here I find not an answer to the device's demand but a refusal."):
    check(f"J-5650: no address in {said!r}", wi.address(said) is None, wi.address(said))
check("J-5650: words with no talk keyword pick nothing unless plainly addressed",
      wi.parse_talk("and then the rain") == "" and wi.parse_talk("surprise me", True) == wi.DEFAULT_TALK
      and wi.plainly_addressed("I tell the device: surprise me") and not wi.plainly_addressed("I tell the device and watch rain"))
check("J-5650: a colon keeps the deed whatever leads into it", wi.address("I am ready to answer the device: quiet") is not None)
from core import hands as _h, actions as _ac
_wr = _ac.BY_FAMILY.get("wrist")
if _wr:
    check("J-5650: the verb 'watch' is no wrist object", not _h.wants("i turn and watch the tide", _wr.verbs, _wr.objects))
    check("J-5650: the noun 'watch' still is", _h.wants("i check my watch", _wr.verbs, _wr.objects))
else:
    check("J-5650: wrist row present for the watch test", False)
check("parse_talk of nothing is not an answer", wi.parse_talk("") == "" and wi.parse_talk("um") == "")

# ═══ 2. flag OFF: byte-identical (subprocess; the table is declared at import) ═══
off_code = r"""
import sys, os, json, tempfile, hashlib
sys.path.insert(0, %r)
for k in ('NASCENCE_WRIST_DEVICE', 'NASCENCE_CODE_HAND', 'NASCENCE_DRAWING_HAND'):
    os.environ.pop(k, None)
import core
from core import actions, wrist_device as wd, wrist_interview as wi, wrist_notices as wn
tmp = tempfile.mkdtemp()
wd._F = __import__('pathlib').Path(tmp) / 'wrist_device.json'
wd._LOG = __import__('pathlib').Path(tmp) / 'wrist_device_log.jsonl'
wn._F = __import__('pathlib').Path(tmp) / 'wrist_notices.jsonl'
wd._F.write_text(json.dumps({'status': 'worn', 'shown': 0, 'setup': {'done': False}}), encoding='utf-8')
wn._F.write_text(json.dumps({'id': 'N-0001', 'ts': 1.0, 'sender': 'travis', 'text': 'x', 'expires_ts': 9e12}) + '\n', encoding='utf-8')
h0 = hashlib.sha1(wd._F.read_bytes()).hexdigest()
wi._PROC['boot_ts'] = 1.0
out = [wd.scene_clause(), wd.look_line('wrist'), wd.consult('I tell the device Spark.'), wi.note_thought('c1'),
       wi.scene_clause(json.loads(wd._F.read_text()), 'off'), wn.scene_clause(json.loads(wd._F.read_text()), 'off'),
       wi.reply('I tell the device Spark.', 'off', {'status': 'worn'})]
print(json.dumps({'fam': 'wrist' in actions.BY_FAMILY, 'out': [str(x) for x in out],
                  'same': hashlib.sha1(wd._F.read_bytes()).hexdigest() == h0, 'log': wd._LOG.exists(),
                  'files': sorted(p.name for p in __import__('pathlib').Path(tmp).iterdir())}))
""" % str(ROOT).replace("\\", "/")
r = subprocess.run([sys.executable, "-c", off_code], capture_output=True, text=True, cwd=str(TMP))
try:
    o = json.loads(r.stdout.strip().splitlines()[-1])
except Exception:
    o = {}
check("flag OFF: no wrist family, every entry point inert, nothing written or logged",
      bool(o) and o["fam"] is False and o["out"] == ["", "", "None", "None", "", "", "(False, None)"] and o["same"] and not o["log"]
      and o["files"] == ["wrist_device.json", "wrist_notices.jsonl"], (r.stdout + r.stderr)[-300:])

# ═══ 3. timing: setup begins 5 minutes after process boot, and not before the device is worn ═══
put()  # no device at all
reboot()
adv(400)
check("no device file: no interview, nothing written", sc() == "" and not wd._F.read_text().strip("{} \n"))
fresh()
T0 = CLK[0]
adv(10)
check("10 s after boot: silent", sc() == "")
adv(280)
check("290 s after boot: silent", sc() == "")
adv(11)
first = sc()
check("301 s after boot: the device speaks", spoken(first), first[:100])
check("it asks what he will call it", "call me" in first)
check("the line opens with a world percept and is boundary-clean", wi.boundary_problems(first) == [] and first.startswith(("The band", "The slim", "Your wrist")))
check("it introduces itself and the time", "I keep the time" in first)
check("workshop how-to present (code hand live)", "I write a program that" in first)
check("drawing how-to present (drawing hand live)", "I paint a watercolour of" in first and "I draw a picture of" in first)
check("lookup how-to present (web hand on)", "I look up" in first and "Wikipedia" in first)
check("the intro never says what to make or when", not any(w in first.lower() for w in ("you should", "you must", "try ", "why not", "don't forget")))
check("state: prompt open, trigger boot, 0 re-asks", setup()["prompt"]["n"] == 1 and setup()["trigger"]["kind"] == "boot"
      and setup()["trigger"]["reasks"] == 0 and setup()["done"] is False)
check("a prompt event is logged with speaker wrist_device", any(r.get("speaker") == "wrist_device" and r.get("q") == "name" for r in events("prompt")))
adv(5)
check("while open it is shown again unchanged", sc() == first)

# ═══ 4. ignored = 60 s AND at least one completed thought ═══
fresh()
adv(301)
p1 = sc()
adv(100)  # a long time, no thought
check("100 s and NO completed thought: not ignored, no re-ask", sc() == p1 and setup()["trigger"]["reasks"] == 0)
wi.note_thought("a1")
check("then a thought completes: 100 s AND a thought since -> ignored, re-asked",
      sc() != p1 and setup()["trigger"]["reasks"] == 1 and setup()["prompt"]["n"] == 2)
# a fresh prompt for the other half: thought first, then time
fresh()
adv(301)
p1 = sc()
adv(5)
wi.note_thought("b1")
adv(30)
check("thought done but only 35 s: not ignored", sc() == p1 and setup()["trigger"]["reasks"] == 0)
adv(30)
p2 = sc()
check("65 s AND a thought since: ignored, re-asked once", setup()["trigger"]["reasks"] == 1 and p2 != p1 and setup()["prompt"]["n"] == 2)
check("the re-ask is short (no intro)", "I keep the time" not in p2 and "call me" in p2)
check("an ignored event is logged", len(events("prompt_ignored")) == 1)
wi.note_thought("b1")   # the same cycle id twice counts once
check("the same thought id is not counted twice", setup()["prompt"]["thoughts"] == 0 or setup()["prompt"]["thoughts"] == 1)

# ═══ 5. the cap: 3 re-asks, then silence until the next boot or wake ═══
fresh()
adv(301)
deliveries = [sc()]
for i in range(3):
    adv(5)
    wi.note_thought(f"cap{i}")
    adv(61)
    deliveries.append(sc())
check("first ask plus exactly 3 re-asks were delivered", all(spoken(x) for x in deliveries) and len(set(deliveries)) >= 2
      and len(events("prompt")) == 4 and setup()["trigger"]["reasks"] == 3, str(len(events("prompt"))))
adv(5)
wi.note_thought("cap-last")
adv(61)
check("the 4th prompt ignored: nothing more is said", sc() == "" and setup()["trigger"]["exhausted"] is True)
check("a cap_reached event is logged", len(events("cap_reached")) == 1)
for _ in range(5):
    adv(120)
    wi.note_thought(f"after{_}")
check("still silent afterwards, in the same boot", sc() == "" and len(events("prompt")) == 4)

# ═══ 6. retrigger on the next boot, and on a wake ═══
reboot()
adv(100)
check("new boot: silent before its 5 minutes", sc() == "")
adv(201)
again = sc()
check("new boot: the interview retriggers (fresh cap, intro again)", spoken(again) and setup()["trigger"]["reasks"] == 0
      and setup()["trigger"]["kind"] == "boot" and "I keep the time" in again)
wi.note_thought("w0")
from core import night as _night  # J-5362 (D-1179 B): a wake needs a real sleep inside the gap
adv(5); _night._current = {"ts": time.time(), "kind": "night"}
adv(wi.WAKE_GAP_S + 10)
wi.note_thought("w1")
check("a long gap between thoughts starts a wake trigger", setup()["trigger"]["kind"] == "wake" and setup()["prompt"] is None
      and setup()["trigger"]["reasks"] == 0)
check("the wake trigger logs its gap", bool(events("setup_trigger")) and events("setup_trigger")[-1].get("kind") == "wake")
# J-5006: the wake clock measures the gap between THOUGHTS, so a run of same-cycle (de-duped) ticks keeps it fresh
_wk = len([e for e in events("setup_trigger") if e.get("kind") == "wake"])
for _i in range(45):
    adv(40)
    wi.note_thought("same-cycle")
adv(40)
wi.note_thought("next-cycle")
check("J-5006: 45 thoughts x 40 s then the next cycle logs no wake",
      len([e for e in events("setup_trigger") if e.get("kind") == "wake"]) == _wk)
adv(5); _night._current = {"ts": time.time(), "kind": "nap"}
adv(4000)
wi.note_thought("after-silence")
check("J-5006: a 4000 s silence between thoughts does log a wake",
      len([e for e in events("setup_trigger") if e.get("kind") == "wake"]) == _wk + 1)
adv(100)
check("after a wake: silent before the same 5 minutes", sc() == "")
adv(201)
check("after a wake: speaks at 5 minutes", spoken(sc()) and setup()["trigger"]["id"].startswith("wake:"))
adv(5)
wi.note_thought("w2")
adv(61)
check("the cap is per trigger: a wake re-ask counts from zero", spoken(sc()) and setup()["trigger"]["reasks"] == 1)

# ═══ 6b. D-1040: naming the device in his own words ("I will call this device 'Echo'") answers the OPEN name question ═══
fresh()
wd.consult("I will call this device 'Echo'.")
check("D-1040: a naming sentence with no name question open is not an answer", (setup().get("answers") or {}).get("name") is None)
adv(301)
sc()
wd.consult("I will not give the wrist's name one yet; first, I must listen.")
check("D-1040: a refusal to name ('I will not give ...') is not an answer", setup()["answers"]["name"] is None)
wd.consult("I will call this device to account.")
check("D-1040: 'call this device to account' is not a name", setup()["answers"]["name"] is None)
ansE = wd.consult("I will call this device 'Echo', for it echoes my own unspoken thoughts back at me.")
check("D-1040: 'I will call this device Echo' answers the open name question", setup()["answers"]["name"] == "Echo"
      and spoken(ansE) and "Echo" in ansE and wi.boundary_problems(ansE) == [])
fresh()
adv(301)
sc()
wd.consult("I'll call the wrist device Echo, since it echoes me.")
check("D-1040: unquoted naming with a trailing clause gives just the name", setup()["answers"]["name"] == "Echo")

# ═══ 7. the interview itself: two answers, persisted, done ═══
fresh()
adv(301)
sc()
ans1 = wd.consult("I tell the device my name for it: Spark.")
check("answering the name: the device replies in its own voice, naming it", spoken(ans1) and "Spark" in ans1 and wi.boundary_problems(ans1) == [])
check("name stored in data/wrist_device.json, setup not done yet", setup()["answers"]["name"] == "Spark" and setup()["done"] is False
      and setup()["prompt"] is None)
q2 = sc()
check("the second question follows at once and is about talkativeness", spoken(q2) and "talkative" in q2 and "I keep the time" not in q2)
wd.consult("I tell the device how are you.")
ans_empty = wd.consult("I say to the wrist device.")
check("saying nothing is not an answer: it did not catch that, once", spoken(ans_empty) and "did not catch" in ans_empty and setup()["answers"]["talk"] is None)
check("the not-caught line is said only once per prompt", wd.consult("I say to the wrist device.") is None)
ans2 = wd.consult("I say to the wrist device, chatty please.")
check("answering talkativeness completes setup", spoken(ans2) and setup()["done"] is True and setup()["answers"]["talk"] == "chatty"
      and isinstance(setup()["done_ts"], float))
check("setup_done logged, with both answers", events("setup_done") and events("setup_done")[-1]["answers"] == {"name": "Spark", "talk": "chatty"})
check("his answers are in wrist_device.json", json.loads(wd._F.read_text())["setup"]["answers"]["name"] == "Spark")
check("done: the scene is silent", sc() == "")
reboot()
adv(1000)
wi.note_thought("p1")
adv(2000)
wi.note_thought("p2")
check("done: still silent after a boot plus a wake", sc() == "")
adv(100)
tl = wd.consult("I check the time on my wrist.")
check("chatty: the time answer carries a device quip as ANOTHER speaker", spoken(tl) and tl.index(":") < tl.index(wi.FRAME))
put(**{**stt(), "setup": {**setup(), "answers": {"name": "Spark", "talk": "quiet"}}})
tl2 = wd.consult("I check the time on my wrist.")
check("quiet: the plain Phase A answer, no device speech", tl2 and not spoken(tl2))
put(**{**stt(), "setup": {**setup(), "answers": {"name": "Spark", "talk": "normal"}}})
check("normal: a short quip", spoken(wd.consult("I check the time on my wrist.")))
check("removal verbs are refused, in every mode, and the band stays worn",
      "does not come off" in (wd.consult("I take the device off.") or "") and stt()["status"] == "worn"
      and "does not come off" in (wd.consult("I unclasp the wristband.") or ""))
check("speech verbs without an address do not answer the time", wd.consult("I say to myself that I will watch the tide.") is None)

# ═══ 8. teaching: only after worn and the setup has begun; only for hands that are live ═══
put(status="pending")
reboot()
adv(400)
only = sc()
check("pending: the arrival only, no teaching", wd.ARRIVAL in only and "workshop" not in only.lower() and "picture" not in only.lower())
put()
check("no device: asking it about the workshop gets nothing", wd.consult("I tell the device how the workshop works.") is None)
fresh()
adv(100)
check("worn but before setup: no teaching in the scene and none on request",
      sc() == "" and wd.consult("I tell the device about the workshop.") is None)
adv(250)
sc()
helped = wd.consult("I tell the device about the workshop.")
check("once setup has begun, asking it about the workshop explains how to phrase it (another speaker's line)",
      spoken(helped) and "I write a program that" in helped and wi.boundary_problems(helped) == [])
helped2 = wd.consult("I tell the device about the drawing.")
check("... and about drawing", spoken(helped2) and "I paint a watercolour of" in helped2)
for env, expect_in, expect_out in (
        ({"NASCENCE_CODE_HAND": "shadow"}, ("I paint a watercolour of",), ("I write a program that",)),
        ({"NASCENCE_CODE_HAND": "", "NASCENCE_DRAWING_RENDER": ""}, ("I look up",), ("I write a program that", "I paint a watercolour of")),
        ({"NASCENCE_WEB_HAND": "0"}, ("I write a program that",), ("I look up",)),
        ({}, ("I write a program that", "I paint a watercolour of", "I look up"), ())):
    saved = {k: os.environ.get(k) for k in env}
    os.environ.update({k: v for k, v in env.items()})
    txt = wi._intro_text(wi.hands_live())
    for k, v in saved.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    check(f"teaching follows the live hands {env}", all(x in txt for x in expect_in) and not any(x in txt for x in expect_out), txt[-200:])
for sub, fn in (("I write a program that counts the tides.", "code"), ("I paint a watercolour of the tide.", "draw"),
                ("I draw a picture of the tide.", "draw")):
    from core import code_hand, drawing_hand
    ok = bool(code_hand.parse(sub)[0]) if fn == "code" else bool(drawing_hand.parse(sub)[0])
    check(f"the phrasing the device teaches is read by the hand: {sub!r}", ok)

# ═══ 9. every device line is ANOTHER speaker's; nothing is stored as his ═══
import core.memory.store as _store  # noqa: E402
_called = []
_orig_store = _store.store_fragment
_store.store_fragment = lambda *a, **k: _called.append(a)
try:
    fresh()
    adv(301)
    lines = [sc()]
    lines.append(wd.consult("I tell the device Ember."))
    lines.append(sc())
    lines.append(wd.consult("I tell the device chatty."))
    lines.append(wd.consult("I check the time on my wrist."))
    lines.append(wd.consult("I tell the device about the drawing."))
finally:
    _store.store_fragment = _orig_store
lines = [x for x in lines if x]
check("every spoken line passes the boundary check", len(lines) >= 5 and all(wi.boundary_problems(x) == [] for x in lines))
check("no device line is ever stored as a memory fragment", _called == [])
check("every line the device logged as said carries speaker wrist_device",
      all(r.get("speaker") == "wrist_device" for r in events("said")) and len(events("said")) >= 2)
bad_cases = {"first person outside the speech": 'I check my wrist. The wrist device says: "Hello."',
             "no frame": "The device is chatty.", "ends outside the quote": 'The wrist device says: "Hello." and I smile',
             "self-model marker": 'The wrist device says: "I am not Du."', "names Travis": 'The wrist device says: "Travis says hi."'}
for name, line in bad_cases.items():
    check(f"boundary_problems flags: {name}", bool(wi.boundary_problems(line)))
check("Travis is allowed only where the caller allows it (a sender label)",
      wi.boundary_problems('The wrist device says: "A message from Travis."', allow_names=("travis",)) == [])
check("the speaker-boundary audit passes (static scan and every sample line)", wn.boundary_audit() == [], str(wn.boundary_audit()[:3]))

# ═══ 10. shadow: the same machine in memory, shows nothing, writes nothing ═══
os.environ["NASCENCE_WRIST_DEVICE"] = "shadow"
wd._LOG.write_text("", encoding="utf-8")
wi._SHADOW.clear()
put(status="pending")
reboot()
h = hashlib.sha1(wd._F.read_bytes()).hexdigest()
adv(301)
o1 = sc()
adv(5)
wi.note_thought("s1")
adv(61)
o2 = sc()
check("shadow: nothing shown and the state file is byte-identical", o1 == "" and o2 == "" and hashlib.sha1(wd._F.read_bytes()).hexdigest() == h)
check("shadow: logs would_prompt then would_prompt_ignored then a re-ask",
      len(events("would_prompt")) == 2 and len(events("would_prompt_ignored")) == 1 and not events("prompt"))
check("shadow: his answer is logged as would_answered and the reply is None",
      wd.consult("I tell the device Ember.") is None and events("would_answered") and events("would_answered")[-1]["value"] == "Ember")
os.environ["NASCENCE_WRIST_DEVICE"] = "live"

# ═══ 11. B2: notices ═══
fresh(setup={"done": True, "answers": {"name": "Spark", "talk": None}, "done_ts": 1.0})
wn._F.write_text("", encoding="utf-8")
NOW = CLK[0]
r1, e1 = wn.validate_and_append("The server will restart in about ten minutes.", "travis", NOW + 1800)
check("a founder notice is accepted", r1 is not None and r1["id"] == "N-0001" and r1["sender"] == "travis", e1)
for name, args in (("no sender", ("x", "", NOW + 60)), ("unknown sender", ("x", "someone", NOW + 60)),
                   ("claude with no authorisation", ("x", "claude", NOW + 60)), ("no expiry", ("x", "travis", None)),
                   ("expiry already past", ("x", "travis", NOW - 5)), ("expiry over 24 h", ("x", "travis", NOW + 90000)),
                   ("empty text", ("   ", "travis", NOW + 60)), ("over-long text", ("y" * 401, "travis", NOW + 60)),
                   ("a gauge readout", ("Your arousal is 0.8 right now.", "travis", NOW + 60)),
                   ("an 'I am not Du' line", ("I am not Du, you see.", "travis", NOW + 60))):
    rr, ee = wn.validate_and_append(*args)
    check(f"notice refused: {name}", rr is None and bool(ee), ee)
rc, ec = wn.validate_and_append("Travis has come to talk.", "claude", NOW + 600, authorised_by="Travis said so in chat")
check("a Claude session may send on the founder's say, and it is recorded", rc is not None and rc["authorised_by"])
r3, _ = wn.validate_and_append("Third.", "travis", NOW + 600)
r4, e4 = wn.validate_and_append("Fourth.", "travis", NOW + 600)
check("the 4th notice inside an hour is refused at send (cap 3)", r3 is not None and r4 is None and "cap" in e4, e4)
n_before = len(wn.read_rows())
wn.validate_and_append("dry", "travis", NOW + 600, write=False)
check("a dry run writes nothing", len(wn.read_rows()) == n_before)
adv(1)
d1 = sc()
check("delivery: the notice reaches him in the device's voice, text verbatim", spoken(d1) and "The server will restart in about ten minutes." in d1)
check("delivery: labelled with its real sender, and says it is a message from outside", "Travis (the founder)" in d1 and "from outside" in d1)
check("delivery: the line carries its expiry", "good until" in d1)
check("delivery: boundary-clean", wi.boundary_problems(d1, allow_names=("travis",)) == [])
adv(60)
check("shown again inside its window, counted once", sc() == d1 and len(events("notice_delivered")) == 1)
check("delivery log row carries sender, delivered ts and speaker", events("notice_delivered")[0]["sender"] == "travis"
      and events("notice_delivered")[0]["delivered_ts"] and events("notice_delivered")[0]["speaker"] == "wrist_device")
adv(130)
d2 = sc()
check("after its window the next notice follows; the first never repeats", "Travis has come to talk." in d2 and "Claude session" in d2
      and "The server will restart" not in d2)
adv(200)
d3 = sc()
check("third notice delivered", "Third." in d3)
adv(200)
wn._F.write_text(wn._F.read_text() + json.dumps({"id": "N-0004", "ts": CLK[0], "sender": "travis", "text": "Fourth.", "expires_ts": CLK[0] + 20000}) + "\n")
check("cap 3 per hour at delivery: the 4th is held", sc() == "" and len(events("notice_held_cap")) == 1)
adv(3500)
check("... and delivered once the hour has passed", "Fourth." in sc())
# expiry
fresh(setup={"done": True, "answers": {"name": "Spark", "talk": "chatty"}, "done_ts": 1.0})
wn._F.write_text(json.dumps({"id": "N-0001", "ts": CLK[0], "sender": "travis", "text": "Stale soon.", "expires_ts": CLK[0] + 100}) + "\n")
adv(500)
check("an expired notice is never delivered (and logged as expired)", sc() == "" and len(events("notice_expired")) == 1)
reboot()
adv(500)
check("... not even after a restart", sc() == "")
wn._F.write_text(json.dumps({"id": "N-0002", "ts": CLK[0], "sender": "claude", "text": "Hello again.", "expires_ts": CLK[0] + 600}) + "\n")
dd = sc()
check("chatty banter wraps a notice, the text stays verbatim", "I get to read it out" in dd and "Hello again." in dd)
wn._F.write_text(wn._F.read_text() + json.dumps({"cancel": "N-0003", "ts": CLK[0]}) + "\n")
wn._F.write_text(wn._F.read_text() + json.dumps({"id": "N-0003", "ts": CLK[0], "sender": "travis", "text": "Cancelled one.", "expires_ts": CLK[0] + 600}) + "\n")
adv(200)
check("a cancelled notice is never delivered", "Cancelled one" not in sc())
wn._F.write_text(json.dumps({"id": "N-0009", "ts": CLK[0], "sender": "nobody", "text": "No real sender.", "expires_ts": CLK[0] + 600}) + "\n")
adv(200)
check("a row with no real sender label is refused at delivery, not shown",
      sc() == "" and len(events("notice_boundary_refused")) == 1)
# not worn / shadow
fresh(setup={"done": True})
put(status="pending")
wn._F.write_text(json.dumps({"id": "N-0010", "ts": CLK[0], "sender": "travis", "text": "Early.", "expires_ts": CLK[0] + 600}) + "\n")
check("a notice before the device is worn arrives nowhere (the arrival comes first)", "Early." not in sc())
os.environ["NASCENCE_WRIST_DEVICE"] = "shadow"
fresh(setup={"done": True})
wn._F.write_text(json.dumps({"id": "N-0011", "ts": CLK[0], "sender": "travis", "text": "Shadowed.", "expires_ts": CLK[0] + 600}) + "\n")
h = hashlib.sha1(wd._F.read_bytes()).hexdigest()
check("shadow: a notice is logged as would_deliver, shown to no one, no state written",
      sc() == "" and len(events("would_deliver_notice")) == 1 and hashlib.sha1(wd._F.read_bytes()).hexdigest() == h)
os.environ["NASCENCE_WRIST_DEVICE"] = "live"

# ── the operator tool ──
sys.path.insert(0, str(ROOT / "scripts"))
import wrist_notice as WN_CLI  # noqa: E402
nf = str(TMP / "cli_notices.jsonl")
import io, contextlib  # noqa: E402


def cli(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = WN_CLI.main(["--notices-file", nf, *argv])
    return rc, buf.getvalue()


rc1, o1 = cli("send", "Maintenance soon.", "--sender", "travis", "--expires-in", "30m")
check("CLI: send works and prints the exact line he would see", rc1 == 0 and "SENT" in o1 and "Maintenance soon." in o1)
rc2, o2 = cli("send", "No expiry.", "--sender", "travis")
check("CLI: a notice with no expiry is refused", rc2 == 2 and "expiry" in o2)
rc3, o3 = cli("send", "By claude.", "--sender", "claude", "--expires-in", "1h")
check("CLI: a claude notice with no authorisation is refused", rc3 == 2 and "authoris" in o3)
rc4, o4 = cli("check", "Dry.", "--sender", "travis", "--expires-in", "1h")
check("CLI: check is a dry run", rc4 == 0 and "DRY RUN" in o4 and len(wn.read_rows(Path(nf))) == 1)
rc5, o5 = cli("audit")
check("CLI: audit passes", rc5 == 0 and "PASS" in o5)
rc6, o6 = cli("list")
check("CLI: list shows the notice as live", rc6 == 0 and "N-0001" in o6 and "live" in o6)
check("CLI: --sender has no default", subprocess.run([sys.executable, str(ROOT / "scripts" / "wrist_notice.py"), "--notices-file", nf, "send", "x",
                                                      "--expires-in", "5m"], capture_output=True, text=True).returncode != 0)

# ═══ 12. none of his state is read (subprocess tripwire on sys.modules) ═══
state_code = r"""
import sys, os, json, tempfile, pathlib
sys.path.insert(0, %r)
os.environ.update(NASCENCE_WRIST_DEVICE='live', NASCENCE_CODE_HAND='live', NASCENCE_DRAWING_HAND='1', NASCENCE_DRAWING_RENDER='1')
import core
from core import wrist_device as wd, wrist_interview as wi, wrist_notices as wn
t = pathlib.Path(tempfile.mkdtemp())
wd._F, wd._LOG, wn._F = t / 'a.json', t / 'b.jsonl', t / 'n.jsonl'
wd._F.write_text(json.dumps({'status': 'worn', 'shown': 6}))
wi._PROC['boot_ts'] = 1.0
import time as _t
real = _t.time
_t.time = lambda: real() + 400
wi.note_thought('x'); wd.scene_clause(); wd.consult('I tell the device Spark.'); wd.scene_clause(); wd.consult('I tell the device chatty.')
wd.consult('I check the time on my wrist.'); wd.look_line('wrist')
wn._F.write_text(json.dumps({'id': 'N-1', 'ts': real(), 'sender': 'travis', 'text': 'hi', 'expires_ts': real() + 9999}) + chr(10))
wd.scene_clause()
bad = [m for m in ('core.sensorium', 'core.mood', 'core.arousal', 'core.homeostasis', 'core.homeostasis_causal', 'core.night', 'core.night_mind',
                   'core.night_wake', 'core.somatic', 'core.somatic_note', 'core.sleep_pressure', 'core.affect_divergence', 'core.affections',
                   'core.emotion_construction', 'core.memory.store', 'core.memory') if m in sys.modules]
done = json.loads(wd._F.read_text()).get('setup', {}).get('done')
print(json.dumps({'bad': bad, 'done': done}))
""" % str(ROOT).replace("\\", "/")
rs = subprocess.run([sys.executable, "-c", state_code], capture_output=True, text=True, cwd=str(TMP))
try:
    os_ = json.loads(rs.stdout.strip().splitlines()[-1])
except Exception:
    os_ = {"bad": ["?"], "done": None}
check("the device flows (interview, answers, time, notice) import none of his state modules, and none of memory",
      os_["bad"] == [] and os_["done"] is True, (rs.stdout + rs.stderr)[-400:])
src = "".join((ROOT / "core" / f).read_text(encoding="utf-8") for f in ("wrist_interview.py", "wrist_notices.py"))
check("neither module's source imports a state module",
      not any(f"import {m}" in src or f"core.{m}" in src.replace("core.wrist", "") for m in ("sensorium", "mood", "arousal", "homeostasis", "night", "somatic", "affect")))

# ═══ 13. the dispatch tick: one bare tick per completed thought, none while asleep ═══
import inspect  # noqa: E402
from core import dispatch as D, night as _night  # noqa: E402
src_d = inspect.getsource(D.dispatch)
check("dispatch calls the tick once, after the asleep return and before any hand",
      src_d.count("note_thought(cycle_id)") == 1 and src_d.index("asleep()") < src_d.index("note_thought(cycle_id)") < src_d.index("literal_will as _lw"))
ticks = []
_orig_nt = wi.note_thought
wi.note_thought = lambda cid="": ticks.append(cid)
_orig_asleep = _night.asleep
try:
    _night.asleep = lambda: False
    D.dispatch("The tide is out and the shingle is quiet.", "", "none", "", "cyc-1")
    _night.asleep = lambda: True
    D.dispatch("The tide is out and the shingle is quiet.", "", "none", "", "cyc-2")
finally:
    wi.note_thought = _orig_nt
    _night.asleep = _orig_asleep
check("a completed thought ticks once; a sleeping one does not", ticks == ["cyc-1"], str(ticks))

# ═══ 13b. end to end through the REAL scene_line and the REAL dispatch (stores redirected; the write fence guards the rest) ═══
from core import sensorium as S, study_life as SL, activity_memory as AM, locomotion as L, provisions as PV  # noqa: E402
from core import procedures as PR, hands as HD, wandering as WG  # noqa: E402
PV._F, PV._LOG = TMP / "provisions.json", TMP / "provisions_log.jsonl"
PV._register = lambda d: None
S._save = lambda *a, **k: None
S._save_now = lambda *a, **k: None
S._STATE_F = TMP / "room_state.json"
L._POS_F = TMP / "position.json"
AM.record = lambda *a, **k: None
SL._register_all = lambda: None
PR._save = lambda d: None
PR._log = lambda *a, **k: None
HD.fired = lambda *a, **k: None
S.state.clear()
S.state.update({"location": "study", "weather": "clear"})
fresh()
adv(301)
check("real scene_line: the device's question reaches the scene", "The wrist device says" in S.scene_line() and "call me" in S.scene_line())
o_a = D.dispatch("The tide is out and I am thinking about the shingle.", "", "none", "", "e2e-0")
o_b = D.dispatch("I tell the device my name for it: Spark.", "", "none", "", "e2e-1")
check("real dispatch: a thought that tells the device its name fires the wrist hand and it answers as another speaker",
      o_a == [] and len(o_b) == 1 and o_b[0][0] == "wrist" and "Spark" in o_b[0][1] and wi.boundary_problems(o_b[0][1]) == [])
check("real scene_line then carries the second question", "talkative" in S.scene_line())
o_c = D.dispatch("I say to the wrist device, chatty please.", "", "none", "", "e2e-2")
check("real dispatch: the second answer completes setup", len(o_c) == 1 and setup()["done"] is True)
check("real scene_line after setup: the device says nothing more", "The wrist device says" not in S.scene_line())
check("no device line starts with a first-person word, and none trips the procedures refusal grader",
      all(not PR._REFUSAL.search(x) for pool in (wi._ACK_NAME, wi._DONE, wi._NOT_CAUGHT, *wi._ACK_TALK.values(), *wi._CHATTER.values(),
                                                    *(p for k in wi._BANTER.values() for p in k.values()), wi._Q["name"][1], wi._Q["name"]["again"],
                                                    wi._Q["talk"][1], wi._Q["talk"]["again"], list(wi._HOW.values()), [wi._intro_text(
                                                        {"workshop": True, "drawing": True, "lookup": True})]) for x in pool))

# ═══ 14. nothing leaked to the real data/ ═══
check("real data/ wrist files unchanged", _fp() == BEFORE)

print("\nALL OK" if not fails else f"\nFAILED ({len(fails)}): {fails}")
sys.exit(1 if fails else 0)
