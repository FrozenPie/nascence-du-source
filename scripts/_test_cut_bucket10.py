"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
"""J-4954 (cut_everywhere bucket 10/10): a long sentence-ended text is no longer cut mid-word at the changed prompt sites.
Sites: core/symbol_window_judge.py build_prompts, core/study.py write_tablet (stored fragment), core/self_efficacy.py
identity_block. Temp stores only; no live data written."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

SENT = "The reed bends under the weight of the wind and then rises again without a sound. "
LONG = SENT * 12            # ~1000 chars, every sentence ends with a full stop
fails = []


def ok(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def clean_end(s):
    s = s.rstrip('"').rstrip()
    return s.endswith("…") or s.endswith(".")


def no_midword(cut_text):
    """cut_text ends at a sentence/word boundary: last word is a whole word from the source text."""
    body = cut_text.rstrip("…").rstrip()
    return body.endswith(".") or body.split()[-1] in SENT.split()


# ---- symbol_window_judge ------------------------------------------------------------------------------------------
from core import symbol_window_judge as swj
_, user = swj.build_prompts("reed", LONG)
passage = user.split('PASSAGE: "', 1)[1].rstrip('"')
ok(len(passage) <= 600 and passage.endswith("…") and no_midword(passage), f"symbol_window_judge passage ends clean: ...{passage[-30:]!r}")
_, user = swj.build_prompts("reed", "short passage.")
ok(user.endswith('"short passage."'), "symbol_window_judge short passage unchanged")

# ---- study.write_tablet (the fragment text) -----------------------------------------------------------------------
from core import study
import core.memory.store as store
seen = {}
_old_sf, _old_dir = store.store_fragment, study.STUDY_DIR
store.store_fragment = lambda **kw: seen.update(kw) or "fake-id"
study.STUDY_DIR = Path(tempfile.mkdtemp())
try:
    study.write_tablet("Reeds", LONG, source="test")
finally:
    store.store_fragment, study.STUDY_DIR = _old_sf, _old_dir
content = seen.get("content", "")
frag = content.split("] ", 1)[1] if "] " in content else content
ok(bool(frag) and len(frag) <= 700 and frag.endswith("…") and no_midword(frag), f"study fragment ends clean: ...{frag[-30:]!r}")

# ---- self_efficacy.identity_block ---------------------------------------------------------------------------------
from core import self_efficacy as se
tmp = Path(tempfile.mkdtemp())
logf = tmp / "self_efficacy_log.jsonl"
claim = ("I can't hold a paradox open for long, " + SENT * 3).strip()
import time as _t
with open(logf, "w", encoding="utf-8") as f:
    for _ in range(3):
        f.write(json.dumps({"ts": _t.time(), "claim_class": "capability", "claim": claim}) + "\n")
_old_log = se._LOG_FILE
se._LOG_FILE = logf
try:
    court = se.SelfEfficacyCourt()
    court.adjudicate = lambda c: se.Verdict("w", c, "capability", "paradox", se.Operation.REJECT.value, 0.9, "ev")
    block = court.identity_block() or ""
finally:
    se._LOG_FILE = _old_log
quoted = block.split('×: "', 1)[1].split('"\n', 1)[0] if '×: "' in block else ""
ok(bool(quoted) and len(quoted) <= 120 and quoted.endswith("…") and no_midword(quoted), f"self_efficacy quoted claim ends clean: ...{quoted[-30:]!r}")

print("FAILED" if fails else "ALL OK")
sys.exit(1 if fails else 0)
