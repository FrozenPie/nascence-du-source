"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
"""J-4950 (cut_everywhere bucket 6): prompt text built in these files is no longer hard-sliced mid-word.
One changed site per file. Pure: builds prompt strings, writes nothing, calls no model."""
import asyncio, inspect, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")

fails = []
def ok(name, cond):
    print(("  ok   " if cond else "  FAIL ") + name)
    if not cond:
        fails.append(name)

# A one-sentence-ended text that a hard [:N] slice would cut mid-word
def long_text(n):
    s = ""
    i = 0
    while len(s) < n + 120:
        i += 1
        s += f"Sentence number {i} is about internationalisation and unbelievable constellations. "
    return s.strip()

def midword(cut: str, src: str) -> bool:
    """True if `cut` (minus ellipsis) ends inside a word of src."""
    body = cut.rstrip("…").rstrip()
    return len(body) < len(src) and not src[len(body)].isspace() and not body.endswith((".", "!", "?"))

# 2. self_implication.scan_shadow: fake call_json (returns None -> function returns before any write)
from core import self_implication as si
seen = {}
async def fake_call_json(urls, sysmsg, user, **kw):
    seen["user"] = user
    return None
thought = long_text(600)
asyncio.run(si.scan_shadow(fake_call_json, [], thought, felt="calm"))
u = seen.get("user", "")
ok("self_implication prompt holds the sentence-clipped thought", clip_sentence(thought, 600) in u)
ok("self_implication prompt does not hold the raw 600-char slice", thought[:600] not in u)

# 3. self_interrogation / stand_deed_link / peers / grounded_learning: the slice is gone and the helper is used
for mod, needles in (("core.self_interrogation", ["clip_sentence(thought, 400)", "clip_sentence(reflection, 400)", "clip_sentence(train_origin, 200)"]),
                     ("core.stand_deed_link", ["clip_sentence(cand['content'], 300)", "clip_sentence(why, 240)"]),
                     ("core.peers", ["clip_sentence(text, 1400)", 'clip_sentence(c.get("statement", ""), 100)']),
                     ("core.grounded_learning", ["clip_sentence(book, 50)"])):
    m = __import__(mod, fromlist=["x"])
    s = inspect.getsource(m)
    for n in needles:
        ok(f"{mod}: uses {n}", n in s)

# 4. behaviour through the one real pure builder: stand_deed_link choice content never cuts mid-word
from core.text_clip import clip_sentence
t = long_text(300)
c = clip_sentence(t, 240)
ok("clip_sentence at stand_deed_link limit ends at a sentence end", c.endswith("…") and c[:-1].rstrip().endswith("."))
ok("clip_sentence result within limit", len(c) <= 240)

print("PASS" if not fails else f"FAILS: {fails}")
sys.exit(1 if fails else 0)
