"""2026-11-23: core/text_clip.clip_sentence and its use in the curiosity prompt (themes 200, study snippets 320).
Pure checks; no model call, no live store written.   python scripts/_test_text_clip_curiosity.py"""
"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, 2026-11-24) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import text_clip as T, letters as L
from nodes import curiosity_node as C

bad = []
def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        bad.append(name)

THEME = "I am asking how internal conflicts within a bee colony affect their ability to keep the hive running through a cold spring."
check("[1] within limit: unchanged", T.clip_sentence(THEME, 200) == THEME)
check("[2] empty / None safe", T.clip_sentence("", 50) == "" and T.clip_sentence(None, 50) == "")
long_txt = "First sentence is short. Second sentence runs a little longer than the first one. Third sentence goes past the cap and should be dropped whole."
out = T.clip_sentence(long_txt, 90)
check("[3] cut lands on a sentence end with an ellipsis", out.endswith(".…") and len(out) <= 90 and "Third" not in out)
check("[4] never longer than the limit, many limits",
      all(len(T.clip_sentence(long_txt, n)) <= n for n in range(2, len(long_txt) + 5)))
words = "word " * 80
o = T.clip_sentence(words, 60)
check("[5] no sentence end -> word boundary, never mid-word", o.endswith("…") and o[:-1].split()[-1] == "word")
cjk = "渡" * 300
check("[6] unspaced run is hard-cut at the limit", len(T.clip_sentence(cjk, 100)) == 100)
check("[7] identical to the letters helper it was moved from",
      all(T.clip_sentence(s, n) == L.clip_at_sentence(s, n) for s in (long_txt, words, cjk, THEME) for n in (30, 60, 90, 200)))
check("[8] curiosity caps raised", C._THEME_LINE_CHARS == 200 and C._STUDY_SNIPPET == 320)
# the exact stub Travis saw: 74 chars of a longer one-sentence theme must now arrive whole
stub = "I am asking how the Bluebird's arrival in '渡' symbolizes personal growth, and what that says about leaving a familiar place."
check("[9] a 125-char theme is no longer cut", C._clip_sentence(stub, C._THEME_LINE_CHARS) == stub)
check("[10] an over-long study passage ends at a whole sentence",
      C._clip_sentence("Napoleon wrote little. " * 30, C._STUDY_SNIPPET).endswith("little.…"))

print("\nFAILED:" if bad else "\nall passed", bad if bad else "")
sys.exit(1 if bad else 0)
