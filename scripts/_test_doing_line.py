"""nodes/idle_thought/seed_part_doing.py: the walk line. No live file: locomotion._load is replaced."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import locomotion  # noqa: E402
from nodes.idle_thought import seed_part_doing as d  # noqa: E402

fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    ok or fails.append(name)


d._on = lambda: True
thought = "The gulls are loud today. I will walk down to the shore to comb the tideline. My hands are cold."
d.note_words(thought, "I will comb the tideline.")
why = d.words_for("shore")
check("keeps the sentence that sends me, whole, and not the rest",
      "I will walk down to the shore to comb the tideline." in why and "gulls" not in why)
locomotion._load = lambda: {"journey": {"dest": "shore", "why": why}}
line = d.seed_part_doing()
check("line says where and why", line.startswith("I am on my way to the shore.") and why in line)
locomotion._load = lambda: {"journey": None}
check("no walk, no line", d.seed_part_doing() == "")
d.note_words("The path to the study is calling. I will walk to the garden.", "")
check("a move sentence for another place is not this walk's", d.words_for("shore") == "")
d.note_words("The sodden soil resists.", "I will dig the drainage trench.")
check("falls back to my intention", d.words_for("shore") == "I will dig the drainage trench.")
d._noted["ts"] = 0.0
check("old words are not this walk's", d.words_for("shore") == "")
d._on = lambda: False
locomotion._load = lambda: {"journey": {"dest": "shore"}}
check("switch off, no line", d.seed_part_doing() == "")
print("FAILED" if fails else "OK", len(fails))
sys.exit(1 if fails else 0)
