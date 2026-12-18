"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
"""J-4946 (plan cut_everywhere, bucket 2): prompt text at changed sites is no longer cut mid-word.

One site per file: core/closure.py (_pursuit_prompts), core/essay_lesson.py (_reduce_notes title in the map prompt),
nodes/subconscious_node.py (source check: the census-flagged prompt slices are gone). No live store is touched:
the prompt builders are pure and the model call is a stub.
"""
import asyncio
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import closure, essay_lesson  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


# --- closure: a long, sentence-ended standing is cut at a sentence end, not mid-word -------------------------------
standing = ("I now hold that the colony settles its disputes by shifting who feeds whom. "
            "That answers the question I kept returning to about conflict. "
            "The remaining detail concerns how the workers decide which queen to feed when two are present and "
            "the colony is under stress from a long winter and a shortage of nectar in the valley.")
assert len(standing) > 320
sys_p, user = closure._pursuit_prompts({"question": "How do bees settle conflict?", "standing": standing}, False)
line = next(l for l in user.split("\n") if l.startswith("Where you stand on it:"))
shown = line.split(": ", 1)[1]
check("closure: standing clipped within 320", len(shown) <= 320, str(len(shown)))
check("closure: standing ends at a sentence end + ellipsis", shown.endswith(".…") or shown.endswith("…"), shown[-30:])
check("closure: no mid-word cut", not re.search(r"\w…$", shown) or shown.rstrip("…").endswith((".", "!", "?")), shown[-30:])
check("closure: short text unchanged", closure._pursuit_prompts(
    {"question": "q", "standing": "Short."}, False)[1].count("Short.") == 1)

# --- essay_lesson: a long book title in the map prompt is clipped at a word, not mid-word ---------------------------
title = "An Extended Inquiry Into the Social Organisation of Honey Bee Colonies and Their Methods of Resolving Disputes"
seen = {}


async def _stub(base_urls, sys_prompt, user_prompt, **kw):
    seen["sys"] = sys_prompt
    return {"points": "A fact."}


asyncio.run(essay_lesson._reduce_notes(_stub, ["http://stub"], title, "note one. " * 5000))
m = re.search(r"study notes on '(.*?)' into", seen.get("sys", ""))
shown_t = m.group(1) if m else ""
check("essay_lesson: map prompt title found", bool(m))
check("essay_lesson: title within 60", len(shown_t) <= 60, str(len(shown_t)))
check("essay_lesson: title cut at a word + ellipsis", shown_t.endswith("…") and title.startswith(shown_t[:-1].rstrip()) and
      title[len(shown_t[:-1].rstrip())] == " ", shown_t)

# --- subconscious_node: the prompt slices the census flagged are gone, replaced by clip_sentence ----------------------
src = (ROOT / "nodes" / "subconscious_node.py").read_text(encoding="utf-8")
for frag in ("(w['content'] or '').strip()[:160]", "c[:200].replace(chr(10)", "m['content'][:200].replace(chr(10)",
             "c['content'][:200].replace(chr(10)", "e['impression'][:200]", "a.get('strategy','?')[:80]"):
    check("subconscious: slice gone: " + frag, frag not in src)
check("subconscious: clip_sentence imported", "from core.text_clip import clip_sentence" in src)
check("subconscious: clip_sentence used at 8 prompt sites", src.count("clip_sentence(") >= 8, str(src.count("clip_sentence(")))

print("\nFAILED: %s" % fails if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
