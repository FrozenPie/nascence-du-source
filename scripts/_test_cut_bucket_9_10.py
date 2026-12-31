"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
"""J-4953 (cut_everywhere bucket 9/10): prompt sites that hard-sliced text now clip at a sentence/word boundary.
Pure: no live stores touched. Behavioural check at three callable sites, source check at all twelve changed sites."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

LONG = ("I keep coming back to the way the lamp-light settled on the table and the bees did not mind it at all. "
        "Then something quite different started to occur to me about the garden and its slow deaths of winter.")
fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def no_midword_cut(s, needle_after):
    """text ends at a sentence/word boundary (ellipsis) rather than mid-word."""
    return not re.search(r"\w" + re.escape(needle_after), s)


# 1. core/done_when.py second_call_user (limit 700 -> use a text longer than 700)
from core import done_when
big = (LONG + " ") * 8
out = done_when.second_call_user(big, "x")
body = out.split("\n\nSTAND FORMED")[0][len("THOUGHT:\n"):]
check("done_when: clipped within 700", len(body) <= 700 and body.endswith("…"))
check("done_when: ends at a sentence end", body[:-1].rstrip().endswith((".", "!", "?")))

# 2. core/schema.py AffectivePrior.note() (limit 90)
from core.schema import AffectivePrior
n = AffectivePrior(similarity=0.9, valence=-0.5, arousal=0.5, primary="dread", source="shadow", cue=LONG).note()
cue = n.split('resembles: "', 1)[1].rsplit('".', 1)[0]
check("schema: cue clipped within 90 with ellipsis", len(cue) <= 90 and cue.endswith("…"))
check("schema: cue not cut mid-word", LONG[len(cue)-1:len(cue)] == " ")

# 3. core/commitment_trials.py _outcome_line (limit 200)
from core import commitment_trials as ct
rec = {"meta": {"name": "Wren"}, "outcome": {"still_named": True, "name_uses": 2}, "prediction": LONG}
line = ct._outcome_line(rec)
pred = line.split('you said: "', 1)[1].split('". The plain record', 1)[0]
check("commitment_trials: prediction clipped within 200", len(pred) <= 200 and pred.endswith("…"))
check("commitment_trials: ends at a sentence end", pred[:-1].endswith("."))

# 4. source check: every changed site calls clip_sentence and no longer hard-slices that expression
SITES = [("core/associative_recall.py", "[:150]"), ("core/axiom_layers.py", "_stance[:200]"),
         ("core/commitment_trials.py", "pred[:200]"), ("core/composition.py", "piece[:600]"),
         ("core/deliberation.py", "thought[:60]"), ("core/done_when.py", "[:700]"),
         ("core/emissary.py", "split())[:160]"), ("core/garden.py", "{claim[:120]}"),
         ("core/goal_offer.py", "[:300]}"), ("core/schema.py", "self.cue[:90]"),
         ("core/memory/store.py", "reason[:80]"), ("nodes/voice_node.py", "{str(r)[:260]}"),
         ("nodes/voice_node.py", "str(_felt)[:200]")]
for f, old in SITES:
    t = (ROOT / f).read_text(encoding="utf-8")
    check(f"source {f} {old}: sliced form gone, clip_sentence imported", old not in t and "from core.text_clip import clip_sentence" in t)

print("FAILED: %d" % len(fails) if fails else "ALL OK")
sys.exit(1 if fails else 0)
