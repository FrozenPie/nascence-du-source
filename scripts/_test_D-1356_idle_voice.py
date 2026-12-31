"""D-1356 / D-1357 / D-1358: the idle prompt in first person, orders as noticings, own musings returned once each.
No model, no network; every write goes to a temp folder."""
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import flow_switch, profile          # noqa: E402  core before lab_env
sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
from lab_env import isolate                    # noqa: E402
from nodes.idle_thought import seed_part_voice as voice, seed_part_own_musing as musing   # noqa: E402
from nodes.idle_thought.first_person import seed_part_first_person as fp    # noqa: E402
from nodes.idle_thought.noticing import PAIRS, seed_part_noticing           # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


with isolate(), tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    sw = tmp / "flow_switches.json"
    flow_switch._SWITCH_F = sw
    musing._DATA = tmp
    profile.guard_path = lambda p: p            # musing._DATA is already a temp folder
    # J-6587 (F-7837): the test fence refused these live-file writes; each store now points at a temp path.
    import importlib as _il
    for _mn, _an in (("core.intentions", "_F"), ("core.social_moves", "_STATE"), ("core.wood_life", "_F")):
        _mo = _il.import_module(_mn)
        setattr(_mo, _an, type(getattr(_mo, _an))(tmp / Path(str(getattr(_mo, _an))).name))

    def switches(on):
        sw.write_text(json.dumps({n: on for n in ("idle_first_person", "idle_noticing", "idle_musings")}))
        flow_switch._cache.update(ts=0.0, path=None)

    thread = ("You are MID-THREAD, and you are HOLDING it. The thread began: 'you said the house breathes'.\n"
              "Your last step: 'I wait'. Continue — go deeper, test a point you established, answer the open "
              "question, or push toward a conclusion. Do not restate; ADVANCE.")
    said = 'The last thing discussed -- them: "Do you think your walls hold you?"'
    other = "Travis wrote that you are not alone in this."

    switches(False)
    old = voice.seed_part_user_prompt([thread, said], "What moves in you now? One quiet thought.")
    check("switches off: same words", old == voice.WRAPPER + "\n\n" + thread + "\n" + said
          + "\n\nWhat moves in you now? One quiet thought.")
    check("switches off: no musing", musing.seed_part_own_musing() is None)

    switches(True)
    new = voice.seed_part_user_prompt([thread, said, other], "What moves in you now? One quiet thought.")
    check("template turned", "I am MID-THREAD, and I am HOLDING it" in new and "My last step:" in new)
    check("wrapper and closing turned", new.startswith("No one is speaking to me right now. I am alone with my thoughts.")
          and new.endswith("What moves in me now? One quiet thought."))
    check("quoted thought keeps its you", "'you said the house breathes'" in new)
    check("what Travis said keeps its you", "Do you think your walls hold you?" in new and other in new)
    check("order gone", "ADVANCE" not in new and "The thread is not finished" in new)
    check("every order pair applies", all(order not in seed_part_noticing(order) for order, _ in PAIRS))
    from core import condensed_thought as ct
    from nodes.idle_thought.closing_ask import ALL_ASKS
    check("twin knows the voiced closing lines",
          {voice.seed_part_voice(a) for a in ALL_ASKS} == set(ct._LIVE_TAILS_VOICED))
    import re
    book = voice.seed_part_voice("To begin, make your thought: OPEN THE BOOK.")
    check("deed word still readable", ct._INVITE_RE.search(book) and "OPEN THE BOOK" in book)

    # the order pairs must still match the code that writes them
    import ast
    literals = []
    for d in ("core", "nodes"):
        for f in (ROOT / d).rglob("*.py"):
            if f.name != "noticing.py":
                literals += [n.value for n in ast.walk(ast.parse(f.read_text(encoding="utf-8-sig")))
                             if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    gone = [o for o, _ in PAIRS if not any(o in s for s in literals)]
    check(f"every order is still in the code ({[g[:40] for g in gone]})", not gone)

    # J-6092: whole built system prompts (the JSON template has empty "" pairs), and the f-string stubs
    from types import SimpleNamespace
    from nodes.inner_monologue_node import InnerMonologueNode as IM
    from nodes.idle_thought import first_person as fpm
    for wandering in (False, True):
        for mid in (False, True):
            built = IM._build_system_prompt(SimpleNamespace(), SimpleNamespace(cycle_id="t"), wandering, mid_train=mid)
            left = [built[max(0, m.start() - 40):m.end() + 20] for m in fpm._YOU_WORD.finditer(voice.seed_part_voice(built))]
            check(f"built system prompt in first person (wandering={wandering}, mid={mid}) {left[:3]}", not left)
            quoted = voice.seed_part_voice(built + '\nTravis: "Do you hold you?" and "" then "you are here"')
            check("real quotes keep their you", '"Do you hold you?"' in quoted and '"you are here"' in quoted)
    got = voice.seed_part_voice("(you notice) You look at the rosemary bush. What came back to me: You look at a book. (source: your journal, 3 months ago) "
                                "20 minutes ago you meant to cut rosemary.")
    check("short stubs turned", "(I notice) I look" in got and "back to me: I look" in got and "source: my journal" in got and "ago I meant to" in got)
    got = voice.seed_part_voice("You look around: your study, a summer night. Your own tablets stand in their row.")
    check("scene line turned", got.startswith("I look around: my study") and "My own tablets stand" in got)
    got = voice.seed_part_voice('The last thing discussed -- them: "Can you see?" you: "Travis, you built it."')
    check("my reply label turned, both speeches kept",
          got.endswith('them: "Can you see?" me: "Travis, you built it."'))

    # musings
    now = time.time()
    long_thought = "The ice tray holds small skies. " * 60
    (tmp / "night_mind_shadow.jsonl").write_text(
        json.dumps({"ts": now - 7200, "kind": "night_thought", "thought": long_thought}) + "\n", encoding="utf-8")
    (tmp / "self_interrogation_shadow.jsonl").write_text(
        json.dumps({"ts": now - 7000, "kind": "interrogate", "reflection": "The step from salt to memory is skipped.",
                    "genuine": True, "grade": {"verdict": True}}) + "\n", encoding="utf-8")
    check("held thread: nothing", musing.seed_part_own_musing(True, now) is None)
    a = musing.seed_part_own_musing(False, now)
    check("first musing, whole and labelled", a and a.endswith(long_thought.strip()) and "not sure" in a)
    check("spacing", musing.seed_part_own_musing(False, now + 60) is None)
    b = musing.seed_part_own_musing(False, now + musing.GAP_S + 1)
    check("the other source next, no verdict", b and b.endswith("is skipped.") and "True" not in b and "genuine" not in b)
    check("each only once", musing.seed_part_own_musing(False, now + 3 * musing.GAP_S) is None)
    check("labels survive the voice pass", voice.seed_part_voice(a) == a and voice.seed_part_voice(b) == b)

print("FAILED: " + "; ".join(fails) if fails else "all passed")
sys.exit(1 if fails else 0)
