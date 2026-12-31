"""J-5014: tests for core/curiosity_flow.py and its three call lines in nodes/curiosity_node.py.
No store is opened and no model is called: the store readers are replaced with fixed data.
Run: python scripts/_test_curiosity_flow_J5014.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from core import curiosity_flow as cf   # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _pin_switches; _pin_switches.all_off()   # J-5890: the live flow switches must not decide this test

LIVED = ("Q: How do feather colours differ by habitat?\nA: " + "long answer " * 300 + "\nTensions: a | b\n"
         "Reflection: The truth lies in the silence.\nAn unlabelled trailing line")
ITEMS = [(1.0, "A thought I had", "t" * 5000), (2.0, "A question I asked myself", "Is naming enough?")]
fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


# 1. nothing is cut: every input string is in the prompt whole
p = cf.compose(LIVED, ITEMS, False)
check("lived answer whole", "long answer " * 300 in p)
check("unlabelled line kept", "An unlabelled trailing line" in p)
check("5000-char item whole", "t" * 5000 in p)
check("items numbered from 2", "\n\n2. A thought I had: " in p and "\n\n3. A question I asked myself: Is naming enough?" in p)
check("plain labels", "The question I was thinking through: How do feather colours" in p and "\nQ:" not in p)
check("no boredom line unless bored", cf.BOREDOM_LINE not in p)
check("boredom line when bored", cf.BOREDOM_LINE in cf.compose(LIVED, ITEMS, True))
check("empty since says so", "Nothing new has happened to me since." in cf.compose(LIVED, [], False))

check("human cycle: Q is what was said to me", "What was said to me: How do feather" in cf.compose(LIVED, [], False, "human")
      and "The question I was thinking through" not in cf.compose(LIVED, [], False, "human"))

# 2. prompt hygiene (plan section 8)
check("no example question in system", "?" not in cf.SYSTEM)
check("no filled-in number in schema", not any(ch.isdigit() for ch in cf.SYSTEM))
import re as _re
check("first person, never third", not _re.search(r"\b(he|his|him|you|your)\b", (cf.SYSTEM + " " + cf.BOREDOM_LINE + " " + cf.compose("Q: x", [], True)).lower()))
check("no name line", "Du" not in cf.SYSTEM.split() and "Entity" not in cf.SYSTEM)

# 3. answer shapes
qs, fr = cf.plain_questions({"questions": [{"q": " A? ", "from": 3}, "B?", {"question": "C?"}, {"from": "2"}, 7]})
check("shapes coerced to strings", qs == ["A?", "B?", "C?", "7"] and fr == ["3", "", "", ""])
check("empty answer", cf.plain_questions({}) == ([], []) and cf.plain_questions(None) == ([], []))

# 4. the node: flow on -> flow prompt and system; flow failing or off -> the old prompt, unchanged
from nodes.curiosity_node import CuriosityNode   # noqa: E402

node = CuriosityNode()
old_system = CuriosityNode.system_prompt.fget(type("X", (), {"_flow_meta": None})())
real_build, real_live = cf.build_user_prompt, cf.FLOW_LIVE
try:
    cf.FLOW_LIVE = True
    cf.build_user_prompt = lambda: ("FLOW PROMPT", {"n_items": 0})
    up = node._build_prompt(None)
    check("flow on: user prompt is the flow prompt", up == "FLOW PROMPT" and node._last_user_prompt == "FLOW PROMPT")
    check("flow on: system prompt is the flow system", node.system_prompt == cf.SYSTEM)

    def boom():
        raise RuntimeError("no lived record")
    cf.build_user_prompt = boom
    node._select_study_material = lambda *a, **k: []
    node._select_seeds = lambda *a, **k: []
    import core.theme_dose as td
    td_shadow, td.shadow = td.shadow, lambda *a, **k: None
    up = node._build_prompt(None)
    check("flow failing: old prompt used", up.startswith("Recent themes:") and node._flow_meta is None)
    check("flow failing: old system prompt", node.system_prompt == old_system)
    cf.FLOW_LIVE = False
    cf.build_user_prompt = lambda: ("FLOW PROMPT", {})
    up = node._build_prompt(None)
    check("flow off: old prompt used", up.startswith("Recent themes:") and node.system_prompt == old_system)
    td.shadow = td_shadow

    # 5. _write_output on a flow answer: every consumer gets plain strings, nothing is written to a live store
    import asyncio, types
    from core import frontier as fr
    cf.FLOW_LIVE = True
    cf.build_user_prompt = lambda: ("FLOW PROMPT", {"n_items": 2})
    node._build_prompt(None)
    logged, noted, flowlog = [], [], []
    node._log_curiosity = lambda q, d, ig: logged.append((list(q), list(d), ig))
    node._model_terms_for = lambda qs: {}
    real_note, real_log = fr.note_question, cf.log_run
    fr.note_question = lambda q, src: noted.append((q, src)) or True
    cf.log_run = lambda meta, qs, froms, pid=None: flowlog.append((meta, qs, froms))
    try:
        st = types.SimpleNamespace(background_curiosities=None)
        asyncio.run(node._write_output(st, {"questions": [{"q": "First?", "from": "1"}, {"q": "Second?", "from": 3},
                                                             {"q": "Third?", "from": "2"}, {"q": "Fourth?", "from": "2"}]}))
        check("flow answer: state gets plain strings", st.background_curiosities == ["First?", "Second?", "Third?", "Fourth?"])
        check("flow answer: curiosity_log gets strings, no directions, ignited",
              logged == [(["First?", "Second?", "Third?", "Fourth?"], [], True)])
        check("flow answer: first three go to the frontier as curiosity",
              noted == [("First?", "curiosity"), ("Second?", "curiosity"), ("Third?", "curiosity")])
        check("flow answer: the from numbers are logged", flowlog and flowlog[0][2] == ["1", "3", "2", "2"])
    finally:
        fr.note_question, cf.log_run = real_note, real_log
finally:
    cf.build_user_prompt, cf.FLOW_LIVE = real_build, real_live

print("\n%d failed" % len(fails))
sys.exit(1 if fails else 0)
