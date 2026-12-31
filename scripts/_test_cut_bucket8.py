"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
"""J-4952 (plan docs/staged/cut_everywhere.md): bucket 8/10 -- prompt-bound text no longer hard-sliced mid-word.

Behavioural checks (no live store written: fake call_json raises after capturing the prompt, pure helpers called
directly) at four sites, plus a source check that each changed file calls clip_sentence and the old slice is gone.
Run: python scripts/_test_cut_bucket8.py
"""
import asyncio
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SENT = "The colony argued about the nest for many days, and the older workers slowly gave way. "


def long_text(n):
    return (SENT * (n // len(SENT) + 3)).strip()


def ends_cleanly(shown: str) -> bool:
    """last visible char is sentence punctuation or the clip ellipsis, never a half word"""
    return shown.rstrip()[-1] in ".…!?\"'"


fails = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (("  " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(name)


# 1. journal_rollup._fmt (400 cut per source, prompt text)
from core import journal_rollup as jr
src = [("f1", datetime(2026, 11, 20).timestamp(), long_text(900))]
out = jr._fmt(src)
body = out.split(": ", 1)[1]
check("journal_rollup._fmt not cut mid-word", ends_cleanly(body) and len(body) <= 400, repr(body[-40:]))

# 2. lookup_attach.finding_title (label that returns to him)
from core import lookup_attach as la
t = la.finding_title("web", long_text(200), None)
inner = t.split('"')[1]
check("lookup_attach.finding_title phrase not cut mid-word",
      ends_cleanly(inner) or inner.endswith("…"), repr(inner[-30:]))

# 3. symbolic_reading.read_symbolically (passage 2500 / gist 600 into the model prompt)
from core import symbolic_reading as sr
captured = {}


async def fake_call(urls, sys_p, user, **kw):
    captured["user"] = user
    raise RuntimeError("stop after capture")


asyncio.run(sr.read_symbolically(fake_call, ["http://x"], "J-4952 test title", long_text(4000), long_text(900)))
u = captured.get("user", "")
m = re.search(r"\):\n(.*?)\n\nWhat you grasped \(the factual reading\):\n(.*?)\n\nNow the symbolic", u, re.S)
check("symbolic_reading prompt captured", bool(m))
if m:
    check("symbolic_reading passage not cut mid-word", ends_cleanly(m.group(1)) and len(m.group(1)) <= 2500,
          repr(m.group(1)[-40:]))
    check("symbolic_reading gist not cut mid-word", ends_cleanly(m.group(2)) and len(m.group(2)) <= 600,
          repr(m.group(2)[-40:]))

# 4. narrative_quality.score_llm (passage 1500 to the coder)
from core import narrative_quality as nq
captured.clear()
asyncio.run(nq.score_llm(fake_call, ["http://x"], long_text(3000)))
u = captured.get("user", "")
tail = u.split("The self-narrative passage:\n", 1)[-1] if u else ""
check("narrative_quality passage captured", bool(tail))
check("narrative_quality passage not cut mid-word", bool(tail) and ends_cleanly(tail) and len(tail) <= 1500,
      repr(tail[-40:]))

# 5. source check for the other changed sites (needs live stores/IO to run, so structural)
CHANGED = {
    "core/goal_conflict.py": [r"\[:300\]\}\\n\\nSECOND", r"b\['text'\]\[:300\]"],
    "core/grounding_injection.py": [r'"text": ex\[:300\]'],
    "core/journal_rollup.py": [r"\{text\[:400\]\}", r"\{tx\[:700\]\}"],
    "core/letters.py": [r"\{spark\[:160\]\}", r"\{body\[:1500\]\}"],
    "core/library_hand.py": [r"r\['title'\]\[:60\]"],
    "core/lookup_attach.py": [r"\(title or phrase\)\[:70\]", r"\{phrase\[:60\]\}"],
    "core/narrative_quality.py": [r"\{text\[:1500\]\}"],
    "core/night.py": [r"q\.get\('q',''\)\[:80\]", r"\(q\.get\('finding'\) or ''\)\[:200\]"],
    "core/pursuits.py": [r"item\.get\('thought',''\)\[:400\]"],
    "core/refinery.py": [r"match\[1\]\[:400\]", r"split\(\)\)\[:220\]"],
    "core/spatial.py": [r"\{washed\[:70\]\}"],
    "core/symbolic_reading.py": [r"\[:2500\]", r"\(factual_gist or ''\)\[:600\]"],
    "core/web_research.py": [r"\{extract\[:900\]\}", r"\{body\[:900\]\}"],
}
for rel, olds in CHANGED.items():
    s = (ROOT / rel).read_text(encoding="utf-8")
    gone = all(not re.search(o, s) for o in olds)
    has = ("clip_sentence(" in s) or ("clip_at_sentence(" in s)
    check(f"{rel}: old slice gone, clip call present", gone and has)

print("\nFAILED: %s" % fails if fails else "\nALL OK")
sys.exit(1 if fails else 0)
