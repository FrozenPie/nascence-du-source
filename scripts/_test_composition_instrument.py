"""
Composition instrument (docs/staged/composition_learning_loop.md section 4): the grader on planted good and bad tunes, and
the log row that keeps the first try. Hermetic: the drill state and logs point at a temp dir; a hash canary covers the live ones.
  python scripts/_test_composition_instrument.py      # exit 0 = ALL OK
"""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401
from core import music_drill as mu  # noqa: E402

FAILS = 0


def check(c, label):
    global FAILS
    print(("  ok   " if c else "  FAIL ") + label)
    FAILS += 0 if c else 1


def tune(body, key="C", meter="4/4", unit="1/8"):
    return f"X:1\nT:t\nM:{meter}\nL:{unit}\nK:{key}\n{body}\n"


BAR = "CDEF GABc"
FOUR = f"{BAR}|{BAR}|{BAR}|{BAR}|]"

print("-- tunes that must pass")
good = {
    "plain": tune(FOUR),
    "quoted lyric before each bar": tune('"床前明月光"|' + BAR + '|"ab cd"|' + BAR + "|" + BAR + "|]"),
    "chord names": tune(f'"Am"{BAR}|"Gmaj7"{BAR}|{BAR}|{BAR}|]'),
    "w: and W: lines": tune(f"{BAR}|{BAR}|\nw: a bad cab faced a bee\n{BAR}|{BAR}|]\nW: an added verse"),
    "decorations and grace notes": tune(f"!mf!{BAR}|{{ag}}{BAR}|+trill+{BAR}|{BAR}|]"),
    "chords count once": tune(f"[CEG]2 DE FGAB|[C2E2G2] DEFGAB|{BAR}|{BAR}|]"),
    "repeat signs": tune(f"|:{BAR}|{BAR}:|\n{BAR}|{BAR}|]"),
    "pickup bar": tune(f"GA|{BAR}|{BAR}|{BAR}|CDEF GA|]"),
    "mode word on K: line": tune(FOUR, key="C major"),
    "common time M:C": tune(FOUR, meter="C"),
    "3/4": tune("CDEFGA|CDEFGA|CDEFGA|]", meter="3/4"),
    "6/8": tune("CDE FGA|CDE FGA|CDE FGA|]", meter="6/8"),
    "4/4 in sixteenths": tune("CDEFGABcCDEFGABc|CDEFGABcCDEFGABc|]", unit="1/16"),
}
for name, abc in good.items():
    key = "C"
    r = mu.grade_abc(abc, key)
    check(r["ok"], f"{name}: passes {'' if r['ok'] else r['faults']}")
check(mu.grade_abc(tune(FOUR, key="A minor"), "Am")["ok"], "K:A minor satisfies an Am brief")
check(mu.grade_abc(good["plain"], "C")["measures"] == 4, "the closing |] is not counted as a fifth bar")

print("-- tunes that must fail")
bad = {
    "half-filled middle bars": (tune(f"{BAR}|c c d e|c c d e|{BAR}|]"), "C"),
    "short bars behind quoted lyrics": (tune('"abc"|ccc ccc|ccc ccc|ccc ccc|ccc ccc|'), "C"),
    "overfull bar": (tune(f"{BAR}|{BAR} dd|{BAR}|{BAR}|]"), "C"),
    "overfull last bar": (tune(f"{BAR}|{BAR} dd|]"), "C"),
    "lyric words cannot fill a short bar": (tune(f'{BAR}|CDEF "gabc"|{BAR}|{BAR}|]'), "C"),
    "wrong key": (tune(FOUR, key="G"), "C"),
    "asked minor, wrote major": (tune(FOUR, key="A"), "Am"),
    "no meter": ("X:1\nL:1/8\nK:C\n" + FOUR, "C"),
    "4/4 bars in a 3/4 brief header": (tune(FOUR, meter="3/4"), "C"),
    "one bar only": (tune(BAR), "C"),
    "lyrics only, no notes": (tune('"quiet"|"night"|'), "C"),
    "empty text": ("", "C"),
}
for name, (abc, key) in bad.items():
    check(not mu.grade_abc(abc, key)["ok"], f"{name}: fails")

print("-- the log row")
LIVE = ROOT / "data"
CANARY = [LIVE / "music_drill_state.json", LIVE / "compositions_log.jsonl"]
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
before = {p: h(p) for p in CANARY}
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    mu._STATE, mu._COMPOSITIONS, mu._COMP_LOG = td / "state.json", td / "comp", td / "log.jsonl"
    first = tune(f"{BAR}|c c d e|{BAR}|{BAR}|]")
    served = {"model": "m1", "url": "u1"}
    tries = [mu.try_record(first, mu.grade_abc(first, "C"), served),
             mu.try_record(good["plain"], mu.grade_abc(good["plain"], "C"), served)]
    mu.save_composition(good["plain"], {"key": "C", "mood": "m", "brief": "b"}, mu.grade_abc(good["plain"], "C"), tries)
    row = json.loads(mu._COMP_LOG.read_text(encoding="utf-8"))
    check(row["ok"] and row["grader"] == mu.GRADER_VERSION and row["brief"] == "b", "row holds final result, grader, brief")
    check(len(row["tries"]) == 2 and row["tries"][0]["abc"] == first and row["tries"][0]["ok"] is False
          and row["tries"][0]["faults"] and row["tries"][1]["ok"] is True, "row keeps the failed first try and the retry")
    check(row["tries"][0]["model"] == "m1" and row["tries"][0]["temperature"] == mu.COMPOSE_TEMPERATURE,
          "each try says which model and sampler")
    none = mu.try_record(None, None, {})
    check(none["abc"] is None and none["ok"] is None, "a retry that gave no tune is recorded as such")
check(before == {p: h(p) for p in CANARY}, "live music state and composition log untouched (canary)")

print("-- node wiring (real _solve_attempt and _music_lesson exec'd with a stubbed model)")
import ast  # noqa: E402
import asyncio  # noqa: E402
import random  # noqa: E402
import textwrap  # noqa: E402
import time  # noqa: E402
from core import activity_memory  # noqa: E402

SRC = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
REPLIES, PROMPTS = [], []


async def fake_call(urls, sys_prompt, user_prompt, max_tokens=500, temperature=0.1, served=None):
    PROMPTS.append((sys_prompt, temperature, max_tokens))
    if served is not None:
        served.update({"model": "stub-model", "url": "stub"})
    return REPLIES.pop(0) if REPLIES else None


class _Log:
    def info(self, *a, **k): pass
    def warning(self, *a, **k): pass


NS = {"after_thought_marked_tune": lambda *a, **k: None, "time": time, "logger": _Log(), "call_node_json": fake_call,
      "store_fragment": lambda **k: None, "JOY_CROSSING": 0.0, "CognitiveState": object}
for name in ("_solve_attempt", "_music_lesson"):
    node = next(n for n in ast.walk(ast.parse(SRC)) if isinstance(n, ast.AsyncFunctionDef) and n.name == name)
    exec(textwrap.dedent(ast.get_source_segment(SRC, node)), NS)


class Node:
    conscious_urls = ["stub"]
    _solve_attempt = NS["_solve_attempt"]
    _music_lesson = NS["_music_lesson"]

    def _feel_joy(self, *a, **k):
        pass


activity_memory.record = lambda *a, **k: None          # would write the live memory DB
mu.compose_due = lambda: True
mu._load = lambda: {"today_done": 4, "composed_today": 0}
mu._save = lambda d, *a: None
mu.compose_task = lambda: {"key": "C", "mood": "m", "brief": "b"}
random.random = lambda: 0.0
bad_tune = tune(f"{BAR}|c c d e|{BAR}|{BAR}|]")
for label, replies, want in (("fail then fixed", [bad_tune, good["plain"]], [False, True]),
                             ("right first time", [good["plain"]], [True]),
                             ("retry gives nothing", [bad_tune], [False, None])):
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        mu._COMPOSITIONS, mu._COMP_LOG = td / "comp", td / "log.jsonl"
        REPLIES[:] = [{"thinking": "t", "abc": a} for a in replies]
        PROMPTS.clear()
        ran = asyncio.run(Node()._music_lesson(None))
        row = json.loads(mu._COMP_LOG.read_text(encoding="utf-8"))
        check(ran and [t["ok"] for t in row["tries"]] == want and row["tries"][0]["model"] == "stub-model",
              f"{label}: tries logged {want}")
        check(all(p[1] == mu.COMPOSE_TEMPERATURE and p[2] == mu.COMPOSE_MAX_TOKENS for p in PROMPTS),
              f"{label}: the logged sampler is the one the call used")
check(before == {p: h(p) for p in CANARY}, "canary still untouched after the node runs")

print("\nALL OK" if FAILS == 0 else f"\n{FAILS} FAILED")
sys.exit(1 if FAILS else 0)
