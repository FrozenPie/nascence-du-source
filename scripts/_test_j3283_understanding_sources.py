"""J-3283 / J-3827 (D-0733): grounded_learning material lines carry their source word ('(book) ', '(my study note) ')
when NASCENCE_GL_SOURCE_WORD is on; off (default) leaves the lines exactly as J-3181 built them.
Rewritten J-3827: the old version asserted a fixed worktree path and tested the research branch J-3181 removed.
Pure function test: no store, no model, no data/ writes."""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core
tree = Path(__file__).resolve().parent.parent
assert tree in Path(core.__file__).resolve().parents, core.__file__
from core import grounded_learning as gl

FAILS = []


def check(label, cond):
    print(("  ok   " if cond else "  FAIL ") + label)
    if not cond:
        FAILS.append(label)


study = [{"origin": "study", "content": "[My study note: On 'Psych' \u00b7 subject: habit] habit eases the path."}]
reading = [{"origin": "reading", "content": f"[From 'The Principles of Psychology'] habit is a bundle {i}."} for i in range(3)]

os.environ.pop("NASCENCE_GL_SOURCE_WORD", None)
off, n_off = gl._build_material(study, reading)
check("default OFF: no source word on any line", "(book)" not in off and "(my study note)" not in off)
check("default OFF: every item fed", n_off == 4 and all(l.startswith("- ") for l in off.splitlines()))

os.environ["NASCENCE_GL_SOURCE_WORD"] = "1"
on, n_on = gl._build_material(study, reading)
lines = on.splitlines()
check("ON: study line first, marked", lines[0].startswith("- (my study note) "))
check("ON: three book lines marked", sum(l.startswith("- (book) ") for l in lines) == 3)
check("ON: no bare unmarked line", all(l.startswith("- (") for l in lines))
check("ON: same item count as OFF", n_on == n_off)
check("ON: topic fallback unaffected", gl._topic(on) == "my recent reading")
os.environ.pop("NASCENCE_GL_SOURCE_WORD", None)

print("\nFAILS:", FAILS)
sys.exit(1 if FAILS else 0)
